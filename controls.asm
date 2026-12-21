; Schemes 0..4 select keyboard, Kempston, Cursor and Sinclair ports 1/2.
; Keyboard matrix mappings contain (row select, active-low key mask) pairs
; in the order up, down, left, right, fire.

read_input:
    call ctrl_buttons
    ld de,0
    bit 3,a
    jr z,ctrl_down
    dec d
ctrl_down:
    bit 2,a
    jr z,ctrl_left
    inc d
ctrl_left:
    bit 1,a
    jr z,ctrl_right
    dec e
ctrl_right:
    bit 0,a
    jr z,ctrl_store_dir
    inc e
ctrl_store_dir:
    ld (input_dir),de
    ld a,d
    or e
    ret z
    ld (aim),de
    ret

fire_down:
    push hl
    push de
    call ctrl_buttons
    and 16
    pop de
    pop hl
    ret

; The ending and the menu can also be operated with the physical space bar.
controls_start_down:
    call ctrl_space
    ret nz
    jp fire_down

ctrl_space:
    ld bc,0x7ffe
    in a,(c)
    cpl
    and 1
    ret

ctrl_caps:
    ld bc,0xfefe
    in a,(c)
    cpl
    and 1
    ret

ctrl_buttons:
    ld a,(controls_mode)
    ld hl,ctrl_keyboard
    or a
    jr z,ctrl_matrix
    dec a
    jr z,ctrl_kempston
    dec a
    jr z,ctrl_cursor
    ld hl,ctrl_sinclair1
    dec a
    jr z,ctrl_matrix
    ld hl,ctrl_sinclair2
    jr ctrl_matrix

ctrl_cursor:
    call ctrl_caps
    ld hl,ctrl_cursor_keys
    jr nz,ctrl_cursor_all
    ; Cursor 0 works with or without CAPS SHIFT.
    ld bc,0xeffe
    in a,(c)
    cpl
    and 1
    ld e,0
    jr z,ctrl_cursor_space
    ld e,16
    jr ctrl_cursor_space
ctrl_cursor_all:
    call ctrl_matrix
    ld e,a
ctrl_cursor_space:
    call ctrl_space
    ld a,e
    ret z
    or 16
    ret

ctrl_matrix:
    ld de,0x0400
    ld c,0xfe
ctrl_matrix_key:
    sla e
    ld b,(hl)
    inc hl
    in a,(c)
    cpl
    and (hl)
    jr z,ctrl_matrix_next
    inc e
ctrl_matrix_next:
    inc hl
    dec d
    jr nz,ctrl_matrix_key
    ld b,(hl)
    inc hl
    in a,(c)
    cpl
    and (hl)
    ld a,e
    ret z
    or 16
    ret

ctrl_kempston:
    ; Ten samples span more than one ULA scanline. An undriven port
    ; floats to 0xff during the border, even when it echoes display data.
    ld bc,0x001f
    in a,(c)
    and 31
    cp 31
    jr z,ctrl_no_buttons
    ld e,a
    ld d,10
ctrl_kempston_stable:
    in a,(c)
    and 31
    cp e
    jr nz,ctrl_no_buttons
    dec d
    jr nz,ctrl_kempston_stable
    ret
ctrl_no_buttons:
    xor a
    ret

; Start events are encoded as mode+1, with 6 reserved for the setup screen.
title_input:
    call ctrl_title_action
ctrl_title_wait:
    push af
    call ctrl_title_frame
    call ctrl_title_action
    pop bc
    cp b
    jr z,ctrl_title_wait
    or a
    jr z,ctrl_title_wait
    cp 6
    jr z,ctrl_title_setup
    dec a
    ld (controls_mode),a
    jr ctrl_start_release
ctrl_title_setup:
    call study_begin
    call controls_menu
ctrl_start_release:
    halt
    call controls_start_down
    jr nz,ctrl_start_release
    ret

ctrl_title_frame:
    halt
    ld hl,tick
    inc (hl)
    jp title_fx

ctrl_title_action:
    ld bc,0xbffe
    in a,(c)
    bit 0,a
    ld a,6
    ret z
    call ctrl_space
    ret nz
    ld bc,0xf7fe
    in a,(c)
    bit 4,a
    ld a,5
    ret z
    ld b,0xef
    in a,(c)
    bit 0,a
    jr nz,ctrl_title_kempston
    ; Cursor and Sinclair 1 share FIRE on 0. CAPS selects Cursor explicitly.
    call ctrl_caps
    ld a,3
    ret nz
    ld a,(controls_mode)
    cp 2
    ld a,3
    ret z
    inc a
    ret
ctrl_title_kempston:
    call ctrl_kempston
    and 16
    ret z
    ld a,2
    ret

controls_menu:
    call study_draw_menu
ctrl_menu_release:
    call ctrl_release_keys
    xor a
    ld (ctrl_armed),a
ctrl_menu_loop:
    call ctrl_frame
    call ctrl_space
    ret nz
    call ctrl_menu_key
    ld (ctrl_action),a
    or a
    jr z,ctrl_menu_fire
    ; A redefined fire key may also be R or a menu digit.
    ; Holding CAPS forces the menu command in that case.
    call ctrl_caps
    jr nz,ctrl_menu_command
ctrl_menu_fire:
    call fire_down
    jr z,ctrl_arm_fire
    ld a,(ctrl_armed)
    or a
    ret nz
    jr ctrl_menu_command
ctrl_arm_fire:
    ld a,1
    ld (ctrl_armed),a
ctrl_menu_command:
    ld a,(ctrl_action)
    or a
    jr z,ctrl_menu_loop
    cp 6
    jr z,ctrl_menu_remap
    dec a
    ld (controls_mode),a
    jr controls_menu
ctrl_menu_remap:
    call ctrl_remap
    jr controls_menu

ctrl_frame:
    halt
    ld hl,tick
    inc (hl)
    jp settings_fx

ctrl_release_keys:
    call ctrl_frame
    ld bc,0x00fe
    in a,(c)
    cpl
    and 31
    jr nz,ctrl_release_keys
    ret

; 0 means no command, 1..5 select a scheme and 6 redefines keys.
ctrl_menu_key:
    ld bc,0xfbfe
    in a,(c)
    bit 3,a
    ld a,6
    ret z
    ld b,0xf7
    in a,(c)
    cpl
    and 31
    ret z
    ld d,1
ctrl_menu_digit:
    rra
    ld e,a
    ld a,d
    ret c
    ld a,e
    inc d
    jr ctrl_menu_digit

ctrl_clear_panel:
    ld d,remap_first_row
    ld c,0x47
ctrl_clear_row:
    call clear_text_row
    inc d
    ld a,d
    cp 22
    jr nz,ctrl_clear_row
    ret

ctrl_remap:
    xor a
    ld (ctrl_stage),a
    call ctrl_clear_panel
    ld hl,ctrl_remap_title
    ld de,remap_heading_pos
    ld c,0x4f
    call put_text
    ld hl,ctrl_remap_cancel
    ld de,remap_cancel_pos
    ld c,0x45
    call put_text
ctrl_remap_stage:
    ld de,remap_prompt_pos
    ld c,0x47
    call clear_text_row
    ld a,(ctrl_stage)
    add a,a
    ld e,a
    ld d,0
    ld hl,ctrl_actions
    add hl,de
    ld a,(hl)
    inc hl
    ld h,(hl)
    ld l,a
    ld de,remap_prompt_pos
    ld c,0x47
    call put_text
    ld hl,ctrl_ready_text
    ld c,0x46
ctrl_remap_note:
    ld de,remap_note_pos
    push hl
    call clear_text_row
    pop hl
    call put_text
    call ctrl_release_keys
ctrl_remap_wait:
    call ctrl_frame
    call ctrl_single_key
    cp 255
    jr z,ctrl_remap_wait
    cp 30
    ret z
    cp 254
    jr z,ctrl_bad_key
    or a
    jr z,ctrl_bad_key
    ld e,a
    ld a,(ctrl_stage)
    ld b,a
    ld hl,ctrl_new_ids
    or a
    jr z,ctrl_accept_key
ctrl_check_used:
    ld a,(hl)
    cp e
    jr z,ctrl_duplicate
    inc hl
    djnz ctrl_check_used
ctrl_accept_key:
    ld (hl),e
    ld hl,ctrl_stage
    inc (hl)
    ld a,(hl)
    cp 5
    jr nz,ctrl_remap_stage
    ; Commit the entire map only after the fifth distinct key.
    ld hl,ctrl_new_ids
    ld de,ctrl_bound_ids
    ld bc,5
    ldir
    ld hl,ctrl_new_ids
    ld de,ctrl_keyboard
    ld b,5
ctrl_install_key:
    ld a,(hl)
    inc hl
    push hl
    ld h,0xfe
ctrl_find_row:
    cp 5
    jr c,ctrl_find_bit
    sub 5
    rlc h
    jr ctrl_find_row
ctrl_find_bit:
    ld l,1
    or a
    jr z,ctrl_key_mask
ctrl_rotate_mask:
    sla l
    dec a
    jr nz,ctrl_rotate_mask
ctrl_key_mask:
    ld a,h
    ld (de),a
    inc de
    ld a,l
    ld (de),a
    inc de
    pop hl
    djnz ctrl_install_key
    xor a
    ld (controls_mode),a
    ret
ctrl_duplicate:
    ld hl,ctrl_duplicate_text
    jr ctrl_retry
ctrl_bad_key:
    ld hl,ctrl_bad_text
ctrl_retry:
    ld c,0x43
    jp ctrl_remap_note

; Physical key index 0..39, 254 for a chord or 255 for an idle matrix.
ctrl_single_key:
    ld bc,0xfefe
    ld de,0x00ff
ctrl_scan_row:
    in a,(c)
    cpl
    and 31
    ld l,a
    ld h,5
ctrl_scan_bit:
    srl l
    jr nc,ctrl_scan_next
    ld a,e
    cp 255
    ld a,254
    ret nz
    ld e,d
ctrl_scan_next:
    inc d
    dec h
    jr nz,ctrl_scan_bit
    rlc b
    ld a,d
    cp 40
    jr nz,ctrl_scan_row
    ld a,e
    ret

controls_mode: db 0
ctrl_armed: db 0
ctrl_action: db 0
ctrl_stage: db 0
ctrl_new_ids: ds 5
ctrl_bound_ids: db 10,5,26,25,35
ctrl_keyboard: db 0xfb,1, 0xfd,1, 0xdf,2, 0xdf,1, 0x7f,1
ctrl_cursor_keys: db 0xef,8, 0xef,16, 0xf7,16, 0xef,4, 0xef,1
ctrl_sinclair1: db 0xef,2, 0xef,4, 0xef,16, 0xef,8, 0xef,1
ctrl_sinclair2: db 0xf7,8, 0xf7,4, 0xf7,1, 0xf7,2, 0xf7,16
ctrl_letters: db "!ZXCVASDFGQWERT1234509876POIUY!LKJH $MNB"
ctrl_symbol_name: db "SYM",0
ctrl_remap_title: db "REDEFINE KEYBOARD",0
ctrl_remap_cancel: db "ENTER CANCELS",0
ctrl_actions: dw ctrl_stage_up,ctrl_stage_down,ctrl_stage_left,ctrl_stage_right,ctrl_stage_fire
ctrl_stage_up: db "1/5  MOVE UP",0
ctrl_stage_down: db "2/5  MOVE DOWN",0
ctrl_stage_left: db "3/5  MOVE LEFT",0
ctrl_stage_right: db "4/5  MOVE RIGHT",0
ctrl_stage_fire: db "5/5  FIRE",0
ctrl_ready_text: db "PRESS ONE KEY",0
ctrl_duplicate_text: db "KEY ALREADY USED / RETRY",0
ctrl_bad_text: db "SINGLE KEY / CAPS RESERVED",0

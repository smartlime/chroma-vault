; System shortcuts always use the physical Spectrum keyboard. system_edges
; returns newly pressed combinations in A and caches the current level.
; Bits: 0 life, 1 immunity, 2 freeze, 3 pause, 4 quit, 5 map (while paused), 6 warp to core.
system_edges:
    ld e,0
    ld bc,0xbffe                 ; ENTER L K J H
    in d,(c)
    bit 0,d
    jr nz,system_shift
    set 3,e
system_shift:
    ld b,0x7f                    ; SPACE SYM M N B
    in a,(c)
    bit 2,a
    jr nz,system_caps
    set 5,e
system_caps:
    ld b,0xfe
    in a,(c)
    rra
    jr c,system_compare
    bit 1,d
    jr nz,system_no_life
    set 0,e
system_no_life:
    ld b,0xdf                    ; P O I U Y
    in a,(c)
    bit 2,a
    jr nz,system_no_immunity
    set 1,e
system_no_immunity:
    bit 4,a
    jr nz,system_no_warp
    set 6,e
system_no_warp:
    ld b,0xfd                    ; A S D F G
    in a,(c)
    bit 1,a
    jr nz,system_no_freeze
    set 2,e
system_no_freeze:
    ld b,0xfe                    ; CAPS Z X C V
    in a,(c)
    bit 2,a
    jr nz,system_compare
    set 4,e
system_compare:
    ld hl,system_held
    ld a,(hl)
    ld (hl),e
    cpl
    and e
    ret

; Carry requests the title, NZ resumes on the next video interrupt.
system_controls:
    and 31                       ; M is an ordinary gameplay/remap key.
    ret z
    bit 4,a
    jp nz,quit_from_game
    bit 3,a
    jp nz,pause_from_game
    ld b,a
    bit 0,b
    jr z,system_toggle_immunity
    ld hl,lives
    ld a,(hl)
    cp 99
    jr nc,system_toggle_immunity
    inc (hl)
    push bc
    call hud_lives
    pop bc
system_toggle_immunity:
    bit 1,b
    jr z,system_toggle_freeze
    ld a,(invincible)
    xor 1
    ld (invincible),a
system_toggle_freeze:
    bit 2,b
    jr z,system_redraw
    ld a,(freeze_monsters)
    xor 1
    ld (freeze_monsters),a
system_redraw:
    call hud_cheats
    xor a
    ret

hud_cheats:
    ld de,0x000e
    ld c,0x45
    ld a,(invincible)
    or a
    ld a,' '
    jr z,hud_immunity_icon
    ld a,'I'
hud_immunity_icon:
    call put_char
    inc e
    ld c,0x46
    ld a,(freeze_monsters)
    or a
    ld a,' '
    jr z,hud_freeze_icon
    ld a,'S'
hud_freeze_icon:
    jp put_char

hud_lives:
    ld a,(lives)
    ld b,0
hud_life_tens:
    cp 10
    jr c,hud_life_digits
    sub 10
    inc b
    jr hud_life_tens
hud_life_digits:
    ld de,0x001e
    ld c,0x47
    add a,'0'
    push af
    ld a,b
    or a
    jr z,hud_one_life_digit
    add a,'0'
    call put_char
    inc e
    pop af
    jp put_char
hud_one_life_digit:
    pop af
    call put_char
    inc e
    ld a,' '
    jp put_char

; The panel covers rows 8..15, exactly the middle bitmap third and its
; attributes. Save both so cancel restores the interrupted frame verbatim.
save_panel:
    ld hl,0x4800
    ld de,0x7200
    ld bc,2048
    ldir
    ld hl,0x5900
    ld bc,256
    ldir
    ret

restore_panel:
    ld hl,0x7200
    ld de,0x4800
    ld bc,2048
    ldir
    ld de,0x5900
    ld bc,256
    ldir
    xor a
    out (0xfe),a
    ld a,1
    or a
    ret

; Exclusive right and bottom bounds are also used to clip the victory waves.
panel_left: equ 3
panel_right: equ 29
panel_top: equ 8
panel_bottom: equ 16
paint_panel:
    ld d,panel_top
panel_row:
    ld e,panel_left
panel_cell:
    push de
    ld c,0x08
    ld a,36
    call draw_raw
    pop de
    inc e
    ld a,e
    cp panel_right
    jr nz,panel_cell
    inc d
    ld a,d
    cp panel_bottom
    jr nz,panel_row
    ld de,0x0803
    call end_rule
    ld de,0x0f03
    jp end_rule

pause_from_game:
    call save_panel
draw_pause:
    ld a,1
    ld (quit_origin),a
    call paint_panel
    ld de,0x0a0e
    ld hl,pause_title
    ld c,0x4f
    call put_text
    ld de,0x0c0c
    ld hl,pause_resume_text
    ld c,0x4d
    call put_text
    ld de,0x0d0d
    ld hl,pause_menu_text
    ld c,0x4d
    call put_text
pause_frame:
    halt
    call pause_border
    call system_edges
    bit 4,a
    jp nz,draw_quit
    bit 3,a
    jp nz,restore_panel
    bit 5,a
    jr z,pause_frame

show_atlas:
    ; The full frozen screen fits over the unpacked scenery and panel buffer.
    ; First put the untouched playfield back so all 6912 bytes can be restored.
    call restore_panel
    ld hl,0x4000
    ld de,0x6000
    ld bc,6912
    ldir
    call atlas_draw
pause_atlas_frame:
    halt
    call atlas_pulse
    call pause_border
    call system_edges
    and 0x38
    jr z,pause_atlas_frame
    push af
    ld hl,0x6000
    ld de,0x4000
    ld bc,6912
    ldir
    call load_scenery
    xor a
    out (0xfe),a
    pop af
    bit 4,a
    jr nz,atlas_quit
    bit 3,a
    ret nz                       ; Enter resumes on the next game frame.
    call save_panel
    jp draw_pause
atlas_quit:
    call save_panel
    ld a,2
    ld (quit_origin),a
    jr draw_quit

quit_from_game:
    call save_panel
    xor a
    ld (quit_origin),a
draw_quit:
    xor a
    out (0xfe),a
    call paint_panel
    ld de,0x0a0a
    ld hl,quit_title
    ld c,0x4f
    call put_text
    ld de,0x0d0b
    ld hl,quit_choices
    ld c,0x4e
    call put_text
    call answer_keys
    ld (answer_held),a
quit_wait:
    halt
    ; Consume shortcut edges in the dialog, including a held exit chord.
    call system_edges
    call answer_keys
    ld e,a
    ld hl,answer_held
    ld a,(hl)
    ld (hl),e
    cpl
    and e
    jr z,quit_wait
    bit 1,a                      ; N wins if Y and N arrive together.
    jr nz,quit_cancel
    scf
    ret
quit_cancel:
    ld a,(quit_origin)
    cp 2
    jp z,show_atlas
    or a
    jp nz,draw_pause
    jp restore_panel

answer_keys:
    ld e,0
    ld bc,0xdffe                 ; Y
    in a,(c)
    bit 4,a
    jr nz,answer_no
    inc e
answer_no:
    ld b,0x7f                    ; N
    in a,(c)
    bit 3,a
    jr nz,answer_ready
    set 1,e
answer_ready:
    ld a,e
    ret

; IM 2 synchronises the sweep to the 48K video frame. Each step lasts
; about two scanlines; sixteen steps make one broad horizontal band.
pause_border:
    ld hl,border_phase
    inc (hl)
    ld d,(hl)
    ld e,156
border_slice:
    ld a,d
    rrca
    rrca
    rrca
    rrca
    and 7
    ld c,a
    ld b,0
    ld hl,border_colours
    add hl,bc
    ld a,(hl)
    out (0xfe),a
    ld b,25
border_delay:
    djnz border_delay
    inc d
    dec e
    jr nz,border_slice
    ret

border_colours: db 1,5,4,6,2,3,1,0
pause_title: db "PAUSED",0
pause_resume_text: db "ENTER: RESUME",0
pause_menu_text: db "CS + X: MENU",0
quit_title: db "RETURN TO MAIN MENU?",0
quit_choices: db "Y: LEAVE     N: STAY",0
system_held: db 0
answer_held: db 0
quit_origin: db 0                 ; 0: play, 1: pause, 2: map
border_phase: db 0
invincible: db 0
freeze_monsters: db 0
monster_tick: db 0

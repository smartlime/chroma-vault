; The settings screen borrows gameplay scratch while the arena is inactive.
study_patchbuf: equ 0x5d00
study_back: equ 0x6400

study_begin:
    ld a,1
    ld (study_first),a
    ret

; The eight little-endian resource offsets address the base screen, four
; change lists, and the ticker's start, end and initial next column.
study_asset:
    add a,a
    ld e,a
    ld d,0
    ld hl,study_resources
    add hl,de
    ld e,(hl)
    inc hl
    ld d,(hl)
    ld hl,study_resources
    add hl,de
    ret

study_draw_menu:
    xor a
    call study_asset
    ld de,study_back
    call unpack_asset
    ld a,(controls_mode)
    or a
    jr z,study_composed
    call study_asset
    ld de,study_patchbuf
    call unpack_asset
    ld hl,study_patchbuf
study_patch:
    ld a,(hl)
    inc hl
    or a
    jr z,study_composed
    ld c,a
    ld b,0
    ld e,(hl)
    inc hl
    ld d,(hl)
    inc hl
    ldir
    jr study_patch

study_composed:
    ld a,(study_first)
    or a
    jr z,study_keep_ticker
    xor a
    ld (study_first),a
    ld a,5
    call study_asset
    ld (scroll_start),hl
    ld a,6
    call study_asset
    ld (scroll_end),hl
    ld a,7
    call study_asset
    ld (scroll_next),hl
    jr study_present
study_keep_ticker:
    ld hl,0x50e1
    ld de,study_back+0x10e1
    ld b,8
study_keep_row:
    push bc
    ld bc,30
    ldir
    pop bc
    ld l,0xe1
    ld e,l
    inc h
    inc d
    djnz study_keep_row
study_present:
    ld hl,study_back
    ld de,0x4000
    ld bc,6912
    ldir
    ld a,(controls_mode)
    or a
    ret nz
    ld ix,study_slots
    ld iy,ctrl_bound_ids
    ld b,5
study_binding:
    push bc
    ld l,(ix+0)
    ld h,(ix+1)
    ld (study_dst),hl
    ld a,2
    ld hl,study_space
    ld c,b
    dec c
    jr nz,study_choose
    ld a,5
    ld hl,study_space_full
study_choose:
    ld (study_cells),a
    ld a,(iy+0)
    cp 35
    jr z,study_label
    ld hl,study_symbol
    ld a,(study_cells)
    cp 2
    jr z,study_check_symbol
    ld hl,ctrl_symbol_name
study_check_symbol:
    ld a,(iy+0)
    cp 36
    jr z,study_label
    ld hl,ctrl_letters
    call index_a
    ld a,(hl)
    ld (study_one),a
    ld hl,study_one
study_label:
    call study_write_label
    inc ix
    inc ix
    inc iy
    pop bc
    djnz study_binding
    ret

; Center the proportional key name within its own cleared field. The
; arrow and border are in neighbouring cells, including for SP and SY.
study_write_label:
    push hl
    ld b,0
study_measure:
    ld a,(hl)
    or a
    jr z,study_measured
    inc hl
    push hl
    sub 32
    ld hl,game_widths
    call index_a
    ld a,(hl)
    inc a
    add a,b
    ld b,a
    pop hl
    jr study_measure
study_measured:
    dec b
    ld a,(study_cells)
    add a,a
    add a,a
    add a,a
    sub b
    srl a
    ld (study_pen),a
    ld hl,(study_dst)
    ld e,l
    ld b,8
study_clear_label_row:
    ld a,(study_cells)
study_clear_label_byte:
    ld (hl),0
    inc l
    dec a
    jr nz,study_clear_label_byte
    ld l,e
    inc h
    djnz study_clear_label_row
    pop hl
study_label_char:
    ld a,(hl)
    or a
    ret z
    inc hl
    push hl
    sub 32
    ld e,a
    ld d,0
    ld hl,game_widths
    add hl,de
    ld a,(study_pen)
    ld c,a
    add a,(hl)
    inc a
    ld (study_pen),a
    ex de,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld de,game_font
    add hl,de
    ld de,(study_dst)
    ld a,c
    srl a
    srl a
    srl a
    add a,e
    ld e,a
    ld a,c
    and 7
    ld c,a
    ld b,8
study_glyph_row:
    ld a,(hl)
    inc hl
    push bc
    ld b,c
    ld c,0
    inc b
    jr study_shift_test
study_shift_bits:
    srl a
    rr c
study_shift_test:
    djnz study_shift_bits
    ld b,a
    ld a,(de)
    or b
    ld (de),a
    ld a,c
    or a
    jr z,study_row_done
    inc e
    ld a,(de)
    or c
    ld (de),a
    dec e
study_row_done:
    inc d
    pop bc
    djnz study_glyph_row
    pop hl
    jr study_label_char

; One byte per proportional ticker column. Its least-significant bit is
; the top pixel. Shift the 240-pixel window every second interrupt.
scroll_credits:
    ld a,(tick)
    and 1
    ret nz
    ld hl,(scroll_next)
    ld b,(hl)
    inc hl
    ld de,(scroll_end)
    ld a,h
    cp d
    jr nz,scroll_save
    ld a,l
    cp e
    jr nz,scroll_save
    ld hl,(scroll_start)
scroll_save:
    ld (scroll_next),hl
    ld hl,0x50fe
    ld d,8
scroll_scanline:
    rr b
    ld c,30
scroll_byte:
    rl (hl)
    dec l
    dec c
    jr nz,scroll_byte
    ld l,0xfe
    inc h
    dec d
    jr nz,scroll_scanline
    ret

study_slots: dw 0x4857,0x48b7,0x48b2,0x48bc,0x5018
study_one: db 0,0
study_space: db "SP",0
study_symbol: db "SY",0
study_space_full: db "SPACE",0
study_first: db 1
study_cells: db 0
study_dst: dw 0
study_pen: db 0
scroll_start: dw 0
scroll_end: dw 0
scroll_next: dw 0
study_resources: incbin "design/menu/menu.pack"

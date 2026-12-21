; The pause screen is drawn directly from the live graph. All coordinates
; use the top-left cell of a 3x2 node on a grid with a 4x3 stride.
atlas_draw:
    call clear_screen
    xor a
    ld (atlas_clock),a
    ld (atlas_id),a
    ld de,0x0302
atlas_row:
    ld bc,0x0704
atlas_cell:
    push bc
    push de
    ld a,(atlas_id)
    ld hl,visited
    call index_a
    ld a,(hl)
    or a
    jr z,atlas_hidden
    call atlas_node
    jr atlas_step
atlas_hidden:
    ld c,0x41
    ld hl,atlas_outline
    call atlas_strip
    dec e
    dec e
    inc d
    call atlas_strip
atlas_step:
    ld hl,atlas_id
    inc (hl)
    pop de
    pop bc
    ld a,e
    add a,c
    ld e,a
    djnz atlas_cell
    ld a,(atlas_id)
    cp 42
    jr z,atlas_legend
    inc d
    inc d
    inc d
    ld e,2
    ld a,(atlas_id)
    cp 14
    jr c,atlas_row
    cp 28
    jr nc,atlas_row
    ld e,26
    ld bc,0x07fc                ; The middle two rows run right to left.
    jr atlas_cell

atlas_legend:
    ld de,0x0102
    ld hl,atlas_caption
    ld c,0x45
    call put_text
    ld a,(seen_count)
    ld de,0x0117
    ld c,0x47
    call atlas_number
    inc e
    ld hl,atlas_total
    call put_text
    ld de,0x1502
    ld c,0x70
    ld hl,atlas_here
    call put_text
    ld de,0x1507
    ld c,0x46
    ld hl,atlas_lock
    call blit
    ld de,0x1509
    ld c,0x46
    ld hl,atlas_gate
    call put_text
    ld de,0x150e
    ld c,0x58
    ld a,'A'
    call put_char
    ld e,16
    ld c,0x43
    ld hl,atlas_fold
    call put_text
    ld de,0x1516
    ld hl,atlas_diamond
    ld c,0x47
    call blit
    ld de,0x1518
    ld hl,atlas_goal
    ld c,0x47
    call put_text
    ld de,0x1702
    ld hl,atlas_back
    ld c,5
    call put_text
    ld de,0x1715
    ld hl,atlas_resume
    ld c,5
    call put_text
    jp atlas_pulse

; HL advances through three adjacent glyphs.
atlas_strip:
    call atlas_glyph
    inc e
    call atlas_glyph
    inc e
atlas_glyph:
    push de
    call blit
    pop de
    ret

atlas_node:
    ld a,(atlas_id)
    ld hl,room_stage
    call index_a
    ld a,(hl)
    ld hl,key_inks
    push af
    call index_a
    ld a,(hl)
    ld (atlas_ink),a
    pop af
    ld hl,masks
    call index_a
    ld a,(keys)
    and (hl)
    ld (atlas_unlocked),a
    ld a,(atlas_id)
    ld hl,room
    cp (hl)
    jr nz,atlas_label
    call map_offset
    ld bc,0x5800
    add hl,bc
    ld (atlas_cursor),hl
atlas_label:
    push de
    ld a,(atlas_id)
    inc a
    ld c,0x4d
    call atlas_number
    inc e
    ld a,(atlas_id)
    cp 41
    jr nz,atlas_check_key
    call map_offset
    ld bc,0x5800
    add hl,bc
    ld (atlas_core_ink),hl
    ld hl,atlas_diamond
    ld c,0x47
    jr atlas_icon
atlas_check_key:
    ld hl,room_prize
    call index_a
    ld a,(hl)
    or a
    jr z,atlas_plain
    ld a,(atlas_unlocked)
    or a
    jr nz,atlas_plain
    ld a,(atlas_ink)
    ld c,a
    ld a,10
    call draw_raw
    jr atlas_base
atlas_plain:
    ld c,0x4d
    ld hl,atlas_corner
atlas_icon:
    call blit
atlas_base:
    pop de
    push de
    inc d
    ld hl,atlas_line
    ld a,(atlas_ink)
    ld c,a
    call atlas_strip
    ld a,(atlas_id)
    ld hl,rift_ends
    ld b,5
    ld c,'A'
atlas_pair:
    cp (hl)
    jr z,atlas_found
    inc hl
    cp (hl)
    jr z,atlas_found
    inc hl
    inc c
    djnz atlas_pair
    jr atlas_edges
atlas_found:
    ld a,c
    sub 'A'
    ld hl,masks
    call index_a
    ld a,(warps_seen)
    and (hl)
    jr z,atlas_edges
    ld a,c
    ld c,0x58
    call put_char
atlas_edges:
    pop de
    ld a,(atlas_id)
    add a,a
    add a,a
    ld hl,links
    call index_a
    ld b,4
atlas_edge:
    ld a,(hl)
    bit 7,a                     ; Missing links and folds are not passages.
    jr nz,atlas_skip
    push hl
    push bc
    push de
    push af
    ld hl,atlas_horizontal
    ld a,b
    cp 3
    jr nc,atlas_axis
    ld hl,atlas_vertical
atlas_axis:
    pop af
    ld c,0x45
    bit 6,a
    jr z,atlas_place
    ld a,(atlas_unlocked)
    or a
    jr nz,atlas_place
    ld a,(atlas_ink)
    ld c,a
    ld hl,atlas_lock
atlas_place:
    ld a,b
    cp 4
    jr nz,atlas_east
    dec e
    jr atlas_plot
atlas_east:
    inc e
    cp 3
    jr nz,atlas_vertical_edge
    inc e
    inc e
    jr atlas_plot
atlas_vertical_edge:
    dec d
    cp 2
    jr z,atlas_north
    inc d
    inc d
    inc d
atlas_north:
atlas_plot:
    call blit
    pop de
    pop bc
    pop hl
atlas_skip:
    inc hl
    djnz atlas_edge
    ret

atlas_number:
    ld b,0
atlas_tens:
    cp 10
    jr c,atlas_digits
    sub 10
    inc b
    jr atlas_tens
atlas_digits:
    push af
    ld a,b
    call atlas_digit
    inc e
    pop af
    add a,10
atlas_digit:
    add a,a
    add a,a
    add a,a
    ld hl,atlas_digit_table
    call index_a
    jp atlas_glyph

atlas_digit_table: incbin "atlas-digits.bin"

atlas_pulse:
    ld hl,atlas_clock
    inc (hl)
    ld a,(hl)
    and 16
    ld a,0x70
    jr z,atlas_flash
    ld a,0x60
atlas_flash:
    ld hl,(atlas_cursor)
    ld (hl),a
    inc hl
    ld (hl),a
    ld a,(visited+41)
    or a
    ret z
    ld a,(atlas_clock)
    rrca
    rrca
    and 7
    ld hl,spectrum_inks
    call index_a
    ld a,(hl)
    ld hl,(atlas_core_ink)
    ld (hl),a
    ret

atlas_id: db 0
atlas_clock: db 0
atlas_ink: db 0
atlas_unlocked: db 0
atlas_cursor: dw 0
atlas_core_ink: dw 0
atlas_caption: db "CHROMA VAULT / AUTOMAP",0
atlas_total: db "/42",0
atlas_here: db "YOU",0
atlas_gate: db "LOCK",0
atlas_fold: db "FOLD",0
atlas_goal: db "CORE",0
atlas_back: db "M: PAUSE",0
atlas_resume: db "ENTER: RESUME",0
include "atlas_sprites.asm"

; Four 2x2 signs per byte, low pair first. Expand only the active room.
decode_room:
    ld hl,arena
    ld de,arena+1
    ld bc,575
    ld (hl),0
    ldir
    ld hl,arena
    ld de,arena+544
    ld a,4
    ld b,32
decode_caps:
    ld (hl),a
    ld (de),a
    inc hl
    inc de
    djnz decode_caps
    ld de,31
    ld b,16
decode_sides:
    ld (hl),5
    add hl,de
    ld (hl),5
    inc hl
    djnz decode_sides

    ld hl,room_layouts
    ld de,30
    ld a,(room)
    or a
    jr z,decode_first
    ld b,a
decode_offset:
    add hl,de
    djnz decode_offset
decode_first:
    ld de,arena+33
    ld b,8
    ld c,1
decode_row:
    push bc
    ld b,15
decode_sign:
    dec c
    jr nz,decode_pair
    ld a,(hl)
    inc hl
    ld c,4
decode_pair:
    rrca
    rrca
    push af
    and 192
    jr z,decode_next
    cp 192
    jr nz,decode_block
    inc de
    ld a,7
    ld (de),a
    dec de
    jr decode_next
decode_block:
    cp 128
    ld a,6
    jr z,decode_rail
    ld a,4
    ld (de),a
    inc de
    ld (de),a
    dec de
decode_rail:
    push hl
    ld hl,32
    add hl,de
    ld (hl),a
    inc hl
    ld (hl),a
    pop hl
decode_next:
    pop af
    inc de
    inc de
    djnz decode_sign
    ex (sp),hl
    ld b,h
    ld hl,34
    add hl,de
    ex de,hl
    pop hl
    djnz decode_row

    ld a,(room)
    ld l,a
    ld h,0
    ld de,room_prize
    add hl,de
    ld a,(hl)
    or a
    jr z,decode_doors
    ld l,a
    ld h,0
    add hl,hl
    ld de,arena
    add hl,de
    ld (hl),10
    ld a,(room)
    cp 41
    jr nz,decode_doors
    inc (hl)

decode_doors:
    ld a,(room)
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    ld de,links
    add hl,de
    ld de,arena+288
    call decode_door
    ld de,arena+319
    call decode_door
    ld de,arena+16
    call decode_door
    ld de,arena+560
decode_door:
    ld a,(hl)
    inc hl
    cp 255
    ret z
    bit 6,a
    ld a,8
    jr z,decode_open
    inc a
decode_open:
    ld (de),a
    ret

room_layouts: incbin "world/layout.bin"
room_prize: incbin "world/prizes.bin"
room_stage: incbin "world/stages.bin"

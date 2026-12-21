; The last death ends the signal, not the expedition.
signal_lost:
    ld hl,(player)
    ld (burst_pos),hl
    ld b,12
signal_shatter:
    push bc
    halt
    ld a,b
    ld (burst_time),a
    ld a,1
    call burst_shards
    call play_fx
    pop bc
    djnz signal_shatter
    ld hl,0x5860
    ld b,18
signal_drain:
    halt
    push bc
    push hl
    ld a,20
    sub b
    add a,a
    add a,a
    add a,18
    call fx_tone
    pop hl
    ld b,32
signal_line:
    ld (hl),7
    inc hl
    djnz signal_line
    pop bc
    djnz signal_drain
    call paint_panel
    ld hl,fail_text
    ld de,0x090d
    ld c,0x4f
    call put_text
    ld a,(checkpoint_room)
    inc a
    ld hl,signal_digits
    call two_digits
    ld hl,signal_checkpoint
    ld de,0x0a09
    ld c,0x4d
    call put_text
    ld hl,hud_keys_label
    ld de,0x0a12
    ld c,0x4e
    call put_text
    ld hl,signal_right
    ld de,0x0c0b
    ld c,0x4c
    call put_text
    ld hl,signal_left
    ld de,0x0d0b
    ld c,0x4f
    call put_text
signal_release:
    halt
    call ctrl_buttons
    and 31
    jr nz,signal_release
signal_reset:
    ld hl,0x59cb
    ld b,10
signal_clear:
    ld (hl),8
    inc hl
    djnz signal_clear
    xor a
    ld (signal_hold),a
signal_wait:
    halt
    call ctrl_buttons
    and 15
    cp 1
    jr z,signal_resume
    cp 2
    jr nz,signal_reset
    ld hl,signal_hold
    inc (hl)
    ld a,(hl)
    cp 50
    jp z,title
    ld b,0
signal_divide:
    sub 5
    jr c,signal_progress
    inc b
    jr signal_divide
signal_progress:
    ld a,b
    ld hl,0x59cb
    call index_a
    ld (hl),0x50
    jr signal_wait

signal_resume:
    ld a,full_lives
    ld (lives),a
    ld a,(checkpoint_room)
    ld (room),a
    ld hl,(checkpoint_entry)
    ld (entry_pos),hl
    ld hl,(checkpoint_pos)
    ld (player),hl
    call load_room_at_player
    ; Keep the bitmap in place and unfold the attribute plane from the centre.
    ld hl,0x5860
    ld de,0x7200
    ld bc,576
    ldir
    ld hl,0x5860
    ld de,0x5861
    ld (hl),7
    ld bc,575
    ldir
    ld hl,signal_back
    ld de,0x1701
    ld c,0x44
    push hl
    call clear_text_row
    pop hl
    call put_text
    ld b,16
signal_expand:
    halt
    halt
    push bc
    ld a,b
    add a,a
    add a,a
    add a,20
    call fx_tone
    pop bc
    ld a,b
    dec a
    call signal_column
    ld a,32
    sub b
    call signal_column
    djnz signal_expand
    call show_objective
    ld a,100
    ld (shield),a
    xor a
    ld (fx_left),a
    jp game_loop
signal_column:
    push bc
    ld hl,0x7200
    call index_a
    push hl
    ld de,0x19a0
    or a
    sbc hl,de
    ex de,hl
    pop hl
    ld bc,32
    ld a,18
signal_copy:
    push af
    ld a,(hl)
    ld (de),a
    add hl,bc
    ex de,hl
    add hl,bc
    ex de,hl
    pop af
    dec a
    jr nz,signal_copy
    pop bc
    ret

signal_hold: db 0
signal_checkpoint: db "CHECKPOINT "
signal_digits: db "00",0
signal_left: db "< HOLD LEFT: MENU",0
signal_right: db "> RIGHT: CONTINUE",0
signal_back: db "SIGNAL RESTORED",0

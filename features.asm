; Portals occupy three cells of rim. Only the middle one is traversable.
; The halo is drawn after the scanner and before all actors.
init_features:
    xor a
    ld (halo_radius),a
    ld a,(stage_index)
    ld hl,key_inks
    call index_a
    ld a,(hl)
    ld (prize_colour),a
    ld a,(room)
    ld hl,room_prize
    call index_a
    ld a,(hl)
    ld (prize_kind),a
    or a
    jr z,animate_features
    and 15
    add a,a
    ld e,a
    ld a,(hl)
    rrca
    rrca
    rrca
    rrca
    and 15
    ld d,a
    ld (prize_pos),de
    call tile_at
    cp 10
    jr nc,prize_found
    xor a
prize_found:
    ld (prize_kind),a

animate_features:
    ld hl,lock_flash
    ld a,(hl)
    or a
    jr z,portal_start
    dec (hl)
portal_start:
    ld a,(room)
    add a,a
    add a,a
    ld hl,links
    call index_a
    ld ix,portal_table
    ld b,4
portal_loop:
    ld a,(hl)
    cp 255
    jr z,portal_skip
    push hl
    push bc
    ld e,(ix+0)
    ld d,(ix+1)
    call portal_draw
    pop bc
    pop hl
portal_skip:
    ld de,7
    add ix,de
    inc hl
    djnz portal_loop

    ld a,(prize_kind)
    or a
    ret z
    ld de,(prize_pos)
    call foreground_cell
    jr nz,prize_halo
    ld a,(prize_kind)
    cp 11
    jr z,core_gem
    ld a,(prize_colour)
    ld c,a
    ld a,10
    call draw_actor
    jr prize_halo
core_gem:
    ld c,0x47
    ld a,(tick)
    and 4
    ld a,11
    jr z,core_frame
    ld hl,core_spin
    call feature_blit
    jr prize_halo
core_frame:
    call draw_actor

prize_halo:
    ld a,(keys)
    cp 63
    ld a,(tick)
    jr z,halo_speed
    rrca
halo_speed:
    and 7
    ld (halo_phase),a
    call halo_erase_wave
    ld a,1
    call halo_show
    ld a,(tick)
    and 63
    cp 4
    ret nc
    add a,2
    ld (halo_radius),a
halo_show:
    ld c,a
    xor a
    jr halo_ring
halo_erase_wave:
    ld a,(halo_radius)
    or a
    ret z
    ld c,a
    xor a
    ld (halo_radius),a
    inc a
halo_ring:
    ld (halo_mode),a
    ld ix,orbit_offsets
    ld b,8
halo_cell:
    push bc
    ld hl,(prize_pos)
    ld e,(ix+0)
    ld d,(ix+1)
    ld b,c
halo_distance:
    add hl,de
    djnz halo_distance
    ex de,hl
    ld a,e
    cp 32
    jr nc,halo_next
    ld a,d
    cp 18
    jr nc,halo_next
    call tile_at
    cp 4
    jr nc,halo_next
    ld a,(halo_mode)
    or a
    jr nz,halo_clean
    ld a,(prize_kind)
    cp 11
    jr z,halo_core
    ld a,(halo_phase)
    and 3
    ld c,0x47
    ld hl,prize_flash
    jr z,halo_draw
    ld hl,prize_glint
    cp 2
    jr z,halo_draw
    ld hl,prize_dot
    ld a,(prize_colour)
    ld c,a
    ld a,(tick)
    and 60
    jr nz,halo_draw
    ld hl,prize_flash
    jr halo_draw
halo_core:
    ld a,(halo_phase)
    and 7
    ld hl,spectrum_inks
    call index_a
    ld c,(hl)
    ld a,(keys)
    cp 63
    jr z,halo_live
    res 6,c
halo_live:
    ld a,(halo_radius)
    or a
    ld hl,prize_glint
    jr nz,halo_draw
    ld hl,ring_tiles
    ld a,(ix+2)
    call index_a
halo_draw:
    call feature_blit
    jr halo_next
halo_clean:
    call foreground_cell
    call z,restore_cell
halo_next:
    ld hl,halo_phase
    inc (hl)
    ld de,3
    add ix,de
    pop bc
    dec b
    jp nz,halo_cell
    ret

portal_draw:
    ld c,0x45
    bit 7,a
    jr z,portal_regular
    ld c,0x43
portal_regular:
    push bc
    call tile_at
    pop bc
    ld (portal_kind),a
    cp 9
    jr z,portal_lock
    ld l,(ix+3)
    ld h,(ix+4)
    ld a,(tick)
    and 4
    jr z,portal_centre
    ld a,8
    call index_a
    jr portal_centre
portal_lock:
    ld a,(lock_flash)
    or a
    ld c,0x70
    jr nz,portal_padlock
    ld a,(prize_colour)
    ld c,a
    ld a,(tick)
    and 8
    jr z,portal_padlock
    ld a,c
    and 7
    rlca
    rlca
    rlca
    or 0x40
    ld c,a
portal_padlock:
    ld hl,gate_lock
portal_centre:
    push de
    push bc
    call feature_blit
    pop bc
    pop de
    ld a,c
    and 7
    jr nz,portal_pulse
    ld a,(prize_colour)
    and 7
portal_pulse:
    ld c,a
    ld a,(tick)
    and 4
    jr z,portal_edges
    set 6,c
portal_edges:
    ld a,(ix+2)
    or a
    jr z,portal_horizontal
    dec d
    call portal_flank
    inc d
    inc d
    jr portal_flank
portal_horizontal:
    dec e
    call portal_flank
    inc e
    inc e
portal_flank:
    push de
    push bc
    ld l,(ix+5)
    ld h,(ix+6)
    ld a,(portal_kind)
    cp 9
    jr nz,portal_blit
    ; A striped barrier remains distinct from an open gate in monochrome.
    ld hl,gate_barrier
    ld a,(tick)
    and 4
    jr z,portal_blit
    ld a,8
    call index_a
portal_blit:
    call feature_blit
    pop bc
    pop de
    ret
feature_blit:
    push hl
    call foreground_cell
    pop hl
    ret nz
    inc d
    inc d
    inc d
    jp blit

; Clear the entire orbit before unlock_tiles removes the centre.
key_sparkle:
    call halo_erase_wave
    ld a,1
pickup_frame:
    push af
    ld (halo_radius),a
    ld (halo_phase),a
    call halo_show
    halt
    halt
    call halo_erase_wave
    pop af
    inc a
    cp 5
    jr nz,pickup_frame
    ret

; Skew alternating pixel lines of the middle display third.
warp_effect:
    ld b,8
warp_scan:
    halt
    push bc
    ld a,b
    and 1
    add a,2
    out (0xfe),a
    ld hl,0x4800
    ld d,h
    ld e,1
    ld b,4
warp_pair:
    push bc
    ld bc,255
    ex de,hl
    ldir
    inc d
    ld l,254
    ld bc,255
    lddr
    ld h,d
    inc h
    ld l,0
    ld d,h
    ld e,1
    pop bc
    djnz warp_pair
    pop bc
    djnz warp_scan
    ret

portal_kind: db 0
lock_flash: db 0
prize_pos: dw 0
prize_colour: db 0
prize_kind: db 0
halo_phase: db 0
halo_mode: db 0
halo_radius: db 0
orbit_offsets:
    dw -257
    db 0
    dw -256
    db 8
    dw -255
    db 16
    dw 1
    db 24
    dw 257
    db 32
    dw 256
    db 40
    dw 255
    db 48
    dw -1
    db 56
portal_table:
    db 0,9,1
    dw gate_w,gate_side
    db 31,9,1
    dw gate_e,gate_side
    db 16,0,0
    dw gate_n,gate_rim
    db 16,17,0
    dw gate_s,gate_rim
include "features_sprites.asm"

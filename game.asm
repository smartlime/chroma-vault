; Chroma Vault - ZX Spectrum 48K. Coordinates use 8x8 character cells.
; The arena occupies screen rows 3..20; the HUD never overlaps the map.
include "menu_config.asm"
include "build_flags.asm"
org 0x8000
full_lives: equ 4
start:
    di
    ld sp,0xff00
    ; All possible interrupt bus values resolve to FDFD. The handler
    ; touches no registers, so the complete register file is ours.
    ld hl,0xfc00
    ld (hl),0xfd
    ld de,0xfc01
    ld bc,256
    ldir
    ld hl,0xedfb
    ld (0xfdfd),hl
    ld a,0x4d
    ld (0xfdff),a
    ld a,0xfc
    ld i,a
    im 2
    xor a
    out (0xfe),a
    ld (tick),a
    ei
    ; Both the tape loader and the snapshot install the same SCREEN$ first.
    ld b,100
loading_hold:
    halt
    djnz loading_hold
title:
if settings_preview
    call study_begin
    call controls_menu
    jr new_game
endif
    ld hl,title_image
    ld de,0x4000
    call unpack_asset
    call title_bindings
    call title_input
new_game:
    ld a,r
    ld (patrol_seed),a
    xor a
    ld (room),a
    ld (checkpoint_room),a
    ld (keys),a
    ld (warps_seen),a
    ld (seen_count),a
    ld hl,visited
    ld (hl),a
    ld de,visited+1
    ld bc,41
    ldir
    ld (tick),a
    ld (state),a
    ld (invincible),a
    ld (freeze_monsters),a
    ld (system_held),a
    ld (monster_tick),a
    ld (gait),a
    ld a,full_lives
    ld (lives),a
    ld de,0x0904
    ld (entry_pos),de
    ld (checkpoint_pos),de
    ld (checkpoint_entry),de
    call load_room
game_loop:
    call system_edges
    bit 6,a
    jp nz,warp_to_core
    call system_controls
    jp c,title
    jr nz,game_loop
    ld hl,tick
    inc (hl)
    call begin_movers
    ld a,(system_held)
    and 0x17
    jr z,game_read_input
    ld hl,0
    ld (input_dir),hl
    jr game_direction
game_read_input:
    call read_input
game_direction:
    call move_player
    ld a,(state)
    or a
    jr nz,handle_state
    call update_shots
    call tick_shield
    call update_enemies
    call update_plasma
    ld a,(state)
    or a
    jr nz,handle_state
    ; Finish AI, sprite priority and address calculations before the interrupt.
    ld hl,frame_cells
    ld (frame_write),hl
    call draw_movers
    call clean_vacated
    ld hl,(frame_write)
    ld (hl),0
    xor a
    ld (frame_write+1),a
frame_ready:
    halt
    call present_cells
    call scan_arena
    call animate_features
    call pulse_rails
    call update_radar
    call play_fx
    jp game_loop
handle_state:
    cp 1
    jr z,next_room
    cp 2
    jr z,lose_life
    jp ending
next_room:
    call load_room
    ld a,20
    ld (shield),a
    jp game_loop
lose_life:
    ld a,5
    call set_fx
    ld b,13
death_frames:
    push bc
    halt
    ld a,b
    and 3
    add a,20
    ld c,0x46
    ld de,(player)
    call draw_actor
    call play_fx
    pop bc
    djnz death_frames
    ld hl,lives
    dec (hl)
    jp z,ending
    call load_room
    jp game_loop

warp_to_core:
    ld a,41                     ; Chroma Heart
    ld (room),a
    ld a,63
    ld (keys),a
    ld hl,0x0a10                ; Immediately south of the core at (16,9).
    ld (entry_pos),hl
    call load_room
    ld hl,0xff00                ; Take the same final step as a player.
    ld (input_dir),hl
    jp game_direction

include "controls.asm"
include "system.asm"

move_player:
    ld hl,move_wait
    ld a,(hl)
    or a
    jr z,player_ready
    dec (hl)
    ret
player_ready:
    ld de,(input_dir)
    ld a,d
    or e
    ret z
    ld (hl),3
    ld hl,(player)
    ld a,h
    add a,d
    ld d,a
    ld a,l
    add a,e
    ld e,a
    call tile_at
    cp 4
    jr c,player_step
    cp 8
    jr c,hit_player
    jr z,passage
    cp 9
    jr z,locked
    cp 10
    jr z,take_key
    cp 11
    jr nz,player_step
    ld a,(keys)
    cp 63
    jr nz,locked
    ld a,3
    ld (state),a
    ret
take_key:
    ld hl,keys
    ld a,(key_mask)
    or (hl)
    ld (hl),a
    ld (player),de
    ld (checkpoint_pos),de
    ld a,(room)
    ld (checkpoint_room),a
    ld hl,(entry_pos)
    ld (checkpoint_entry),hl
    ld a,(lives)
    cp full_lives
    jr nc,key_unlock
    ld a,full_lives
    ld (lives),a
    call hud_lives
key_unlock:
    call key_sparkle
    call unlock_tiles
    call init_features
    call hud_keys
    call show_objective
    ld a,4
    jp set_fx
locked:
    ld a,4
    ld (lock_flash),a
    call show_objective
    ld a,2
    jp set_fx
player_step:
    ld (player),de
    ret
hit_player:
    ld a,(invincible)
    or a
    ret nz
    ld a,(shield)
    or a
    ret nz
    ld a,2
    ld (state),a
    ret

passage:
    ; Exit links are ordered west, east, north, south.
    ld c,0
    ld a,e
    or a
    jr z,from_west
    inc c
    cp 31
    jr z,from_east
    inc c
    ld a,d
    or a
    jr z,from_north
    inc c
    ld d,1
    jr passage_dest
from_west:
    ld e,30
    jr passage_dest
from_east:
    ld e,1
    jr passage_dest
from_north:
    ld d,16
passage_dest:
    ld a,(room)
    add a,a
    add a,a
    add a,c
    ld hl,links
    call index_a
    ld a,(hl)
    cp 255
    ret z
    bit 7,a
    jr z,normal_exit
    push af
    push de
    and 63
    ld hl,rift_ends
    ld b,1
rift_search:
    cp (hl)
    jr z,rift_found
    inc hl
    cp (hl)
    jr z,rift_found
    inc hl
    sla b
    bit 5,b
    jr z,rift_search
    ld b,0
rift_found:
    ld hl,warps_seen
    ld a,(hl)
    or b
    ld (hl),a
    call warp_effect
    pop de
    pop af
normal_exit:
    and 63
    ld (room),a
    ld (entry_pos),de
    ld a,1
    ld (state),a
    ret

load_room:
    ld hl,(entry_pos)
    ld (player),hl
load_room_at_player:
    xor a
    ld (sprite_bytes),a
    ld (state),a
    ld (cooldown),a
    ld (lock_flash),a
    ld (burst_time),a
    ld (shot_a+4),a
    ld (shot_b+4),a
    ld (age),a
    ld (age+1),a
    ld (wraith+3),a
    ld (stun),a
    ld (plasma_active),a
    ld (move_wait),a
    dec a
    ld (radar_drawn),a
    ld a,64
    ld (plasma_clock),a
    ld hl,1
    ld (aim),hl
    ld a,64
    ld (shield),a
    ld a,(room)
    ld hl,visited
    call index_a
    ld a,(hl)
    or a
    jr nz,room_known
    inc (hl)
    ld hl,seen_count
    inc (hl)
    ld a,(room)
    cp 14
    jr z,save_arrival
    cp 28
    jr nz,room_known
save_arrival:
    ld (checkpoint_room),a
    ld hl,(entry_pos)
    ld (checkpoint_entry),hl
    ld (checkpoint_pos),hl
room_known:
    ld a,(room)
    ld hl,room_stage
    call index_a
    ld a,(hl)
    ld (stage_index),a
    srl a
    ld (depth),a
    ld a,(stage_index)
    ld hl,masks
    call index_a
    ld a,(hl)
    ld (key_mask),a
    ld a,(room)
palette_wrap:
    cp 12
    jr c,palette_ready
    sub 12
    jr palette_wrap
palette_ready:
    ld (palette_id),a
    ld hl,room_scanner
    call index_a
    ld a,(hl)
    ld (scanner_ink),a
    call clear_screen
    call decode_room
    call load_scenery
    call unlock_tiles
    call spawn_enemies
    call paint_room
    call init_features
    call draw_hud
    call draw_movers
    ld a,3
    jp set_fx
spawn_enemies:
    ; Use the high two bits: the low bits repeat every four rolls.
    ld a,(patrol_seed)
    ld b,a
    add a,a
    add a,a
    add a,b
    add a,1
    ld (patrol_seed),a
    rlca
    rlca
    and 3
    add a,2
    ld b,a
    inc a
    ld (actor_count),a
    ld a,(room)
    ld l,a
    ld h,0
    add hl,hl
    ld d,h
    ld e,l
    add hl,hl
    add hl,hl
    add hl,de                 ; 10 bytes of safe spawn coordinates per room
    ld de,spawns
    add hl,de
    ld ix,enemies
    ld de,4
spawn_loop:
    ld a,(hl)
    ld (ix+0),a
    inc hl
    ld a,(hl)
    ld (ix+1),a
    inc hl
    ld (ix+2),14
    ld (ix+3),1
    add ix,de
    djnz spawn_loop
    ld a,16
    ld (enemies+6),a           ; the second slot fires plasma
    ld a,25
    ld (enemy_clock),a
    ld a,15
    ld (wraith_clock),a
    ret
unlock_tiles:
    ld a,(key_mask)
    ld hl,keys
    and (hl)
    ret z
    ld de,0
unlock_row:
    call tile_at
    cp 9
    jr z,open_gate
    cp 10
    jr nz,unlock_next
    xor a
    jr change_tile
open_gate:
    ld a,8
change_tile:
    ld (hl),a
    push de
    call paint_cell
    pop de
unlock_next:
    inc e
    ld a,e
    cp 32
    jr nz,unlock_row
    ld e,0
    inc d
    ld a,d
    cp 18
    jr nz,unlock_row
    ret

; Each projectile stores x, y, dx, dy, active. Two can fly together.
update_shots:
    ld hl,cooldown
    ld a,(hl)
    or a
    jr z,try_fire
    dec (hl)
    jr step_shots
try_fire:
    ld a,(system_held)
    and 0x17
    jr nz,step_shots
    call fire_down
    jr z,step_shots
    ld ix,shot_a
    bit 0,(ix+4)
    jr z,launch
    ld ix,shot_b
    bit 0,(ix+4)
    jr nz,step_shots
launch:
    ld de,(player)
    ld (ix+0),e
    ld (ix+1),d
    ld de,(aim)
    ld (ix+2),e
    ld (ix+3),d
    ld (ix+4),1
    ld a,9
    ld (cooldown),a
    ld a,1
    call set_fx
step_shots:
    ld a,(tick)
    and 1
    ret nz
    ld ix,shot_a
    call step_shot
    ld ix,shot_b
step_shot:
    bit 0,(ix+4)
    ret z
    ld a,(ix+0)
    add a,(ix+2)
    ld e,a
    ld a,(ix+1)
    add a,(ix+3)
    ld d,a
    call tile_at
    cp 4
    jr c,shot_moves
    cp 10
    jr nc,shot_moves
    ld (ix+4),0
    ret
shot_moves:
    ld (ix+0),e
    ld (ix+1),d
    ld iy,wraith
    ld a,(actor_count)
    ld b,a
shot_collide:
    bit 0,(iy+3)
    jr z,test_next
    ld a,(iy+0)
    cp e
    jr nz,test_next
    ld a,(iy+1)
    cp d
    jr nz,test_next
    ld (ix+4),0
    ld a,(iy+2)
    cp 18
    jr z,stun_wraith
    ld (iy+3),0
    jr start_burst
stun_wraith:
    ld a,65
    ld (stun),a
start_burst:
    ld (burst_pos),de
    ld a,9
    ld (burst_time),a
    ld a,6
    jp set_fx
test_next:
    push de
    ld de,4
    add iy,de
    pop de
    djnz shot_collide
    ret

tick_shield:
    ld hl,shield
    ld a,(hl)
    or a
    ret z
    dec (hl)
    ret
update_enemies:
    ld a,(freeze_monsters)
    or a
    jp nz,touch_enemies
    ld hl,monster_tick
    inc (hl)
    ld hl,(age)
    inc hl
    ld a,h
    cp 4
    jr nc,age_done
    ld (age),hl
age_done:
    ; In deeper rooms, advance the threat clock one extra step every 8/4 ticks.
    ld a,(depth)
    or a
    jr z,age_ready
    ld b,7
    dec a
    jr z,age_rate
    ld b,3
age_rate:
    ld a,(monster_tick)
    and b
    jr nz,age_ready
    ld a,l
    and 63
    jr z,age_ready
    inc hl
    ld (age),hl
age_ready:
    ld a,h
    cp 2
    jr nz,robot_tick
    ld a,l
    or a
    jr z,siren
    cp 128
    jr nz,robot_tick
    ld a,(wraith+3)
    or a
    jr nz,robot_tick
    ld a,1
    ld (wraith+3),a
    ld de,(player)
    ld a,31
    sub e
    ld (wraith),a
    ld a,17
    sub d
    ld (wraith+1),a
siren:
    ld a,7
    call set_fx
robot_tick:
    ld a,(age+1)
    cp 2
    jr c,alarm_done
    ld a,(age)
    and 63
    jr nz,alarm_done
    ld a,(fx_left)
    or a
    jr nz,alarm_done
    ld a,7
    call set_fx
alarm_done:
    ; Detect a player walking into a robot before either moves again.
    call touch_enemies
    ld a,(state)
    or a
    ret nz
    ld hl,enemy_clock
    dec (hl)
    jr nz,wraith_tick
    ld a,(depth)
    add a,a
    ld b,a
    ld a,18
    sub b
    ld (hl),a
    ld hl,gait
    inc (hl)
    ld ix,enemies
    ld a,(actor_count)
    dec a
    ld b,a
patrol_move:
    ld a,(ix+2)
    cp 16
    jr nz,patrol_step
    ld a,(gait)
    and 1
    jr nz,patrol_next
patrol_step:
    push bc
    call track_enemy
    pop bc
patrol_next:
    ld de,4
    add ix,de
    djnz patrol_move
wraith_tick:
    ld hl,stun
    ld a,(hl)
    or a
    jr z,wraith_awake
    dec (hl)
    jr touch_enemies
wraith_awake:
    ld hl,wraith_clock
    dec (hl)
    jr nz,touch_enemies
    ld (hl),13
    ld ix,wraith
    call track_enemy
touch_enemies:
    ld ix,wraith
    ld de,(player)
    ld a,(actor_count)
    ld b,a
touch_loop:
    bit 0,(ix+3)
    jr z,touch_next
    ld a,(ix+0)
    cp e
    jr nz,touch_next
    ld a,(ix+1)
    cp d
    jr nz,touch_next
    ld a,(ix+2)
    cp 18
    jp nz,hit_player
    ld a,(stun)
    or a
    jp z,hit_player
touch_next:
    push de
    ld de,4
    add ix,de
    pop de
    djnz touch_loop
    ret
track_enemy:
    bit 0,(ix+3)
    ret z
    ld hl,(player)
    ld a,l
    sub (ix+0)
    call sign
    ld e,a
    ld a,h
    sub (ix+1)
    call sign
    ld d,a
    ld a,(gait)
    xor (ix+0)
    xor (ix+1)
    and 1
    jr nz,y_first
    ld c,d
    ld d,0
    push bc
    call enemy_step
    pop bc
    ret c
    ld d,c
    ld e,0
    jr enemy_step
y_first:
    ld c,e
    ld e,0
    push bc
    call enemy_step
    pop bc
    ret c
    ld e,c
    ld d,0
enemy_step:
    ld a,d
    or e
    ret z
    ld a,(ix+0)
    add a,e
    ld e,a
    ld a,(ix+1)
    add a,d
    ld d,a
    ld a,(ix+2)
    cp 18
    jr z,enemy_commit
    call tile_at
    cp 4
    jr c,enemy_clearance
    cp 10
    jr nc,enemy_clearance
    or a
    ret
enemy_clearance:
    ; A group in a corridor must queue rather than merge into one sprite.
    ld hl,enemies
    ld a,(actor_count)
    dec a
    ld b,a
    ld c,4
enemy_occupied:
    ld a,(hl)
    cp e
    jr nz,enemy_next
    inc hl
    ld a,(hl)
    dec hl
    cp d
    jr nz,enemy_next
    push hl
    inc hl
    inc hl
    inc hl
    ld a,(hl)
    pop hl
    or a
    ret nz
enemy_next:
    ld a,c
    call index_a
    djnz enemy_occupied
enemy_commit:
    ld (ix+0),e
    ld (ix+1),d
    scf
    ret
sign:
    ret z
    ld a,1
    ret p
    neg
    ret

; Map lookups preserve DE (x in E, y in D).
map_offset:
    ld l,d
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    add hl,hl
    ld a,e
index_a:
    add a,l
    ld l,a
    ret nc
    inc h
    ret
tile_at:
    call map_offset
    ld bc,arena
    add hl,bc
    ld a,(hl)
    ret
clear_screen:
    xor a
    out (0xfe),a
    ld hl,0x4000
    ld (hl),a
    ld de,0x4001
    ld bc,6911
    ldir
    ret
paint_room:
    ld de,0
paint_room_cell:
    push de
    call paint_cell
    pop de
    inc e
    ld a,e
    cp 32
    jr nz,paint_room_cell
    ld e,0
    inc d
    ld a,d
    cp 18
    jr nz,paint_room_cell
    ret
paint_cell:
    call tile_at
    push af
    call cell_ink
    ld c,a
    pop af
    push af
    push bc
    call map_offset
    ld bc,base_ink
    add hl,bc
    pop bc
    ld (hl),c
    pop af
    jp draw_terrain

; Long runs of the same colour keep wall geometry visible under the scanner.
cell_ink:
    cp 4
    jr nc,ink_structure
    ld a,e
    rrca
    rrca
    rrca
    and 3
    ld b,a
    ld a,d
    srl a
    srl a
    add a,b
    ld b,a
    ld a,(palette_id)
    add a,b
    and 7
    ld b,a
    ld a,(palette_id)
    add a,a
    add a,a
    add a,a
    add a,b
    ld hl,floor_inks
    jr lookup_ink
ink_structure:
    cp 8
    jr nc,ink_feature
    ld a,d
    add a,e
    rrca
    rrca
    and 3
    ld b,a
    ld a,(palette_id)
    add a,a
    add a,a
    add a,b
    ld hl,wall_inks
    jr lookup_ink
ink_feature:
    cp 8
    ld a,0x45
    ret z
    call tile_at
    cp 11
    jr nz,ink_key
    ld a,(keys)
    cp 63
    ld a,0x0f                 ; Dormant core: silver on dark blue.
    ret nz
    ld a,0x4e                 ; Unlocked core: bright gold on blue.
    ret
ink_key:
    ld a,(stage_index)
    ld hl,key_inks
lookup_ink:
    call index_a
    ld a,(hl)
    ret

restore_cell:
    call tile_at
    push af
    call map_offset
    ld bc,base_ink
    add hl,bc
    ld c,(hl)
    pop af
draw_terrain:
    cp 4
    jr nc,draw_actor
    push bc
    call map_offset
    add hl,hl
    add hl,hl
    add hl,hl
    ld bc,0x6000
    add hl,bc
    pop bc
    inc d
    inc d
    inc d
    jp blit
draw_actor:
    inc d
    inc d
    inc d
; A = tile, DE = physical screen cell, C = attribute.
draw_raw:
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    push de
    ld de,tiles
    add hl,de
    pop de
blit:
    push hl
    call map_offset
    ld a,h
    add a,0x58
    ld h,a
    ld a,(frame_write+1)
    or a
    jp nz,queue_cell
    ld (hl),c
    ; Spectrum bitmap address for the first scan line in a character.
    ld a,d
    and 0x18
    or 0x40
    ld h,a
    ex de,hl
    pop hl
blit_rows:
    ld b,8
blit_loop:
    ld a,(hl)
    ld (de),a
    inc hl
    inc d
    djnz blit_loop
    ret

; At most 15 sprites and 15 vacated cells. The low byte of a cell's
; bitmap address is the same as the low byte of its attribute address.
frame_cells: ds 30*6+1
frame_write: dw 0
queue_cell:
    ld a,d
    and 0x18
    or 0x40
    ld b,a
    ex de,hl
    ld hl,(frame_write)
    ld (hl),d
    inc hl
    ld (hl),e
    inc hl
    ld (hl),c
    inc hl
    ld (hl),b
    inc hl
    pop de
    ld (hl),e
    inc hl
    ld (hl),d
    inc hl
    ld (frame_write),hl
    ret

present_cells:
    ld hl,frame_cells
present_next:
    ld a,(hl)
    or a
    ret z
    ld d,a
    inc hl
    ld e,(hl)
    inc hl
    ld a,(hl)
    ld (de),a
    inc hl
    ld d,(hl)
    inc hl
    ld c,(hl)
    inc hl
    ld b,(hl)
    inc hl
    push hl
    ld h,b
    ld l,c
    call blit_rows
    pop hl
    jr present_next

; Up to 15 occupied cells: player, 6 enemies, 3 shots, burst and 4 shards.
; Bit 7 is unused in the terrain colours and is never copied to video RAM.
sprite_bytes: db 0
sprite_cells: ds 30
old_bytes: db 0
old_cells: ds 30

begin_movers:
    ld hl,burst_time
    ld a,(hl)
    or a
    jr z,save_cells
    dec (hl)
save_cells:
    ld a,(sprite_bytes)
    ld (old_bytes),a
    or a
    ret z
    ld c,a
    ld b,0
    ld hl,sprite_cells
    ld de,old_cells
    ldir
    srl a
    ld b,a
    ld ix,old_cells
unmark_cell:
    ld e,(ix+0)
    ld d,(ix+1)
    call foreground_cell
    res 7,(hl)
    inc ix
    inc ix
    djnz unmark_cell
    xor a
    ld (sprite_bytes),a
    ret

clean_vacated:
    ld a,(old_bytes)
    srl a
    ret z
    ld b,a
    ld ix,old_cells
clean_cell:
    push bc
    ld e,(ix+0)
    ld d,(ix+1)
    call foreground_cell
    call z,restore_cell
    pop bc
    inc ix
    inc ix
    djnz clean_cell
    ret

foreground_cell:
    call map_offset
    push bc
    ld bc,base_ink
    add hl,bc
    pop bc
    bit 7,(hl)
    ret

; Front to back: never let a fragment or background effect hide an actor.
draw_sprite:
    push af
    call foreground_cell
    jr nz,sprite_covered
    set 7,(hl)
    ld hl,sprite_cells
    ld a,(sprite_bytes)
    call index_a
    ld (hl),e
    inc hl
    ld (hl),d
    ld hl,sprite_bytes
    inc (hl)
    inc (hl)
    pop af
    jp draw_actor
sprite_covered:
    pop af
    ret

draw_movers:
    call draw_player
    call draw_shots
    call draw_plasma
    ld ix,wraith
    ld a,(actor_count)
    ld b,a
draw_robot:
    push bc
    bit 0,(ix+3)
    jr z,draw_skip
    ld e,(ix+0)
    ld d,(ix+1)
    ld a,(monster_tick)
    rrca
    rrca
    rrca
    xor e
    and 1
    add a,(ix+2)
    ld b,a
    ld a,(ix+2)
    ld c,0x43
    cp 14
    jr z,robot_ink
    ld c,0x46
    cp 16
    jr z,robot_ink
    ld c,0x57
    ld a,(stun)
    or a
    jr z,robot_ink
    ld c,0x41
robot_ink:
    ld a,b
    call draw_sprite
draw_skip:
    ld de,4
    add ix,de
    pop bc
    djnz draw_robot
    ld a,(burst_time)
    or a
    ret z
    xor a
    call burst_shards
    ld a,(burst_time)
    srl a
    srl a
    add a,21
    ld de,(burst_pos)
    ld c,0x56
    jp draw_sprite
draw_player:
    ld a,(shield)
    and 2
    ret nz
    ld de,(player)
    ld a,(tick)
    rrca
    rrca
    rrca
    and 1
    add a,12
    ld c,0x47
    jp draw_sprite
draw_shots:
    ld ix,shot_a
    call draw_shot
    ld ix,shot_b
draw_shot:
    bit 0,(ix+4)
    ret z
    ld e,(ix+0)
    ld d,(ix+1)
    ld a,20
    ld c,0x47
    jp draw_sprite

; A moving wave changes only local wall/feature attributes. Bitmap detail stays put.
scan_arena:
    ld a,(tick)
    and 31
    ld e,a
    ld d,0
    ld hl,base_ink
    call index_a
    ld a,e
    add a,0x60
    ld e,a
    ld d,0x58
    ld b,18
scan_column:
    bit 7,(hl)
    jr nz,scan_advance
    ld a,(hl)
    ld (de),a
scan_advance:
    ld a,l
    add a,32
    ld l,a
    jr nc,scan_base_ok
    inc h
scan_base_ok:
    ld a,e
    add a,32
    ld e,a
    jr nc,scan_video_ok
    inc d
scan_video_ok:
    djnz scan_column
    ld a,(tick)
    inc a
    and 31
    ld e,a
    ld d,0
scan_light:
    push de
    call foreground_cell
    jr nz,scan_next
    call tile_at
    cp 4
    jr nc,scan_solid
    call map_offset
    ld bc,0x5860
    add hl,bc
    ld a,(scanner_ink)
    ld (hl),a
    ld a,d
    add a,e
    and 7
    jr nz,scan_next
    ld (hl),0x43
    jr scan_next
scan_solid:
    cp 8
    jr nc,scan_next             ; Features own their colours.
    call map_offset
    ld bc,0x5860
    add hl,bc
    ld (hl),0x47
scan_next:
    pop de
    inc d
    ld a,d
    cp 18
    jr nz,scan_light
    ret

; The signed font base makes the printable ASCII value the direct glyph index.
put_char:
    push de
    push bc
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    ld bc,game_font-32*8
    add hl,bc
    pop bc
    push bc
    call blit
    pop bc
    pop de
    ret
; Strings start at a screen cell. Accumulate proportional glyphs across the
; cell boundary, then flush each completed eight-pixel column to the ULA.
put_text:
    ld b,255
put_text_n:
    push ix
    push hl
    ld hl,text_pair
    push bc
    ld b,16
    xor a
text_init:
    ld (hl),a
    inc hl
    djnz text_init
    ld (text_phase),a
    pop bc
    pop hl
text_read:
    ld a,e
    cp 32
    jp nc,text_done
    ld a,(hl)
    or a
    jr z,text_tail
    inc hl
    push hl
    push de
    push bc
    sub 32
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    add hl,hl
    ld bc,game_font+1
    add hl,bc
    ld ix,text_pair+1
    ex af,af'
    ld a,(text_phase)
    ld c,a
    ld a,5
text_glyph_row:
    push af
    ld d,(hl)
    ld e,0
    ld a,c
    or a
    jr z,text_insert_bits
    ld b,a
text_align:
    srl d
    rr e
    djnz text_align
text_insert_bits:
    ld a,(ix+0)
    or d
    ld (ix+0),a
    ld a,(ix+8)
    or e
    ld (ix+8),a
    inc hl
    inc ix
    pop af
    dec a
    jr nz,text_glyph_row
    ex af,af'
    ld hl,game_widths
    call index_a
    ld a,(hl)
    inc a
    add a,c
    ld (text_phase),a
    pop bc
    pop de
    cp 8
    jr c,text_next
    sub 8
    ld (text_phase),a
    call text_emit
    push bc
    push de
    ld hl,text_pair+8
    ld de,text_pair
    ld b,8
text_carry:
    ld a,(hl)
    ld (de),a
    ld (hl),0
    inc de
    inc hl
    djnz text_carry
    pop de
    pop bc
text_next:
    pop hl
    djnz text_read_jump
    jr text_tail
text_read_jump:
    jp text_read
text_tail:
    ld a,(text_phase)
    or a
    jr z,text_done
    ld a,e
    cp 32
    call c,text_emit
text_done:
    pop ix
    ret
text_emit:
    push bc
    push de
    ld hl,text_pair
    call blit
    pop de
    pop bc
    inc e
    ret

; Clear a full row, including attributes, before replacing variable-length text.
clear_text_row:
    push de
    push bc
    ld e,0
clear_text_cell:
    ld a,' '
    call put_char
    inc e
    ld a,e
    cp 32
    jr nz,clear_text_cell
    pop bc
    pop de
    ret
text_pair: ds 16
text_phase: db 0

draw_hud:
    ld de,0x0001
    ld hl,hud_title
    ld c,0x47
    call put_text
    ld a,(seen_count)
    ld hl,seen_digits
    call two_digits
    ld de,0x0013
    ld hl,hud_seen
    ld c,0x45
    call put_text
    ld de,0x001d
    ld a,12
    ld c,0x47
    call draw_raw
    call hud_lives
    call hud_cheats
    ld de,0x0101
    ld a,(room)
    inc a
    ld hl,room_digits
    call two_digits
    ld hl,room_digits
    ld c,0x46
    call put_text
    ; The 42 names span 504 bytes, so their offsets need a full word.
    ld a,(room)
    ld l,a
    ld h,0
    add hl,hl
    add hl,hl
    ld b,h
    ld c,l
    add hl,hl
    add hl,bc
    ld bc,room_names
    add hl,bc
    ld e,4
    ld b,12
    ld c,0x47
    call put_text_n
    call hud_keys
    ld de,0x1601
    ld hl,hud_threat
    ld c,0x43
    call put_text
    ld de,0x161a
    ld hl,hud_hunt
    ld c,0x43
    call put_text
    call show_objective
    jp draw_rails
two_digits:
    ld b,'0'
digit_loop:
    cp 10
    jr c,digit_done
    sub 10
    inc b
    jr digit_loop
digit_done:
    ld (hl),b
    inc hl
    add a,'0'
    ld (hl),a
    ret

show_objective:
    ld a,(keys)
    cp 63
    jr z,hint_final
    ld a,(room)
    cp 41
    jr z,hint_missing
    ld a,(key_mask)
    ld hl,keys
    and (hl)
    ld hl,hint_gate
    jr nz,hint_colour
    ld a,(stage_index)
    add a,a
    ld hl,hint_keys
    call index_a
    ld e,(hl)
    inc hl
    ld d,(hl)
    ex de,hl
hint_colour:
    push hl
    call ink_key
    ld c,a
    pop hl
    jr hint_draw
hint_missing:
    ld hl,hint_all
    ld c,0x47
    jr hint_draw
hint_final:
    ld c,0x46
    ld hl,hint_core_room
    ld a,(room)
    cp 41
    jr nz,hint_draw
    ld hl,hint_core
hint_draw:
    ld de,0x1701
    push hl
    call clear_text_row
    pop hl
    jp put_text
hud_keys:
    ld de,0x0119
    ld hl,key_inks
    ld b,1
    ld a,'0'
    ld (held_count),a
hud_key_loop:
    ld a,(keys)
    and b
    ld c,7
    ld a,37
    jr z,hud_key_dim
    push hl
    ld hl,held_count
    inc (hl)
    pop hl
    ld c,(hl)
    ld a,10
hud_key_dim:
    push hl
    push de
    push bc
    call draw_raw
    pop bc
    pop de
    pop hl
    inc hl
    inc e
    sla b
    ld a,b
    cp 64
    jr nz,hud_key_loop
    ld de,0x0113
    ld hl,hud_keys_label
    ld c,0x47
    jp put_text
draw_rails:
    ld e,0
rail_loop:
    push de
    ld d,2
    ld a,e
    and 7
    ld hl,spectrum_inks
    call index_a
    ld c,(hl)
    ld a,32
    call draw_raw
    pop de
    push de
    ld d,21
    ld a,e
    cpl
    and 7
    ld hl,spectrum_inks
    call index_a
    ld c,(hl)
    ld a,33
    call draw_raw
    pop de
    inc e
    ld a,e
    cp 32
    jr nz,rail_loop
    ret

pulse_rails:
    ; Counter-running comets trace the top and bottom bezel.
    ld a,(tick)
    and 31
    ld b,a
    ld hl,0x5840
    call rail_comet
    ld a,b
    cpl
    and 31
    ld hl,0x5800+21*32
    ld e,a
    and 7
    ld d,a
    ld a,7
    sub d
    push hl
    ld hl,spectrum_inks
    call index_a
    ld c,(hl)
    pop hl
    ld a,e
    call index_a
    ld (hl),c
    ld a,e
    or a
    jr nz,rail_back
    ld de,32
    add hl,de
rail_back:
    dec hl
    ld (hl),0x47
    ret
rail_comet:
    ld e,a
    and 7
rail_trail:
    push hl
    ld hl,spectrum_inks
    call index_a
    ld c,(hl)
    pop hl
    ld a,e
    call index_a
    ld (hl),c
    ld a,e
    cp 31
    jr nz,rail_head
    ld de,32
    or a
    sbc hl,de
rail_head:
    inc hl
    ld (hl),0x47
    ret

update_radar:
    ld a,(tick)
    and 7
    ret nz
    ; Ten pips fill at 64-frame intervals. The last pip marks its arrival.
    ld hl,(age)
    add hl,hl
    add hl,hl
    ld a,h
    cp 10
    jr c,radar_len
    ld a,10
radar_len:
    ld hl,radar_drawn
    cp (hl)
    ret z
    ld (hl),a
    ld b,a
    ld de,0x160d
    ld h,10
radar_bar:
    push hl
    push bc
    push de
    ld a,b
    or a
    ld a,34
    ld c,1
    jr z,radar_draw
    ld c,0x42
    ld a,e
    cp 20
    ld a,35
    jr nc,radar_draw
    ld c,0x46
radar_draw:
    call draw_raw
    pop de
    pop bc
    pop hl
    ld a,b
    or a
    jr z,radar_empty
    dec b
radar_empty:
    inc e
    dec h
    jr nz,radar_bar
    ld a,(wraith+3)
    or a
    ret z
    ld de,0x161a
    ld hl,hud_alert
    ld c,0x56
    jp put_text

; Short one-bit envelopes. Each tick emits a bounded group of speaker pulses.
set_fx:
    ; A shot never interrupts a pickup, impact or alarm already sounding.
    cp 1
    jr nz,fx_replace
    ld hl,fx_left
    ld a,(hl)
    cp 2
    ret nc
    ld a,1
fx_replace:
    ld (fx_id),a
    ld hl,fx_lengths
    call index_a
    ld a,(hl)
    ld (fx_left),a
    ret
play_fx:
    ld hl,fx_left
    ld a,(hl)
    or a
    jr nz,fx_sound
    out (0xfe),a
    ret
fx_sound:
    dec (hl)
    ld d,a
    ld a,(fx_id)
    ld hl,fx_pitch
    call index_a
    ld a,(hl)
    ld e,a
    ld a,(fx_id)
    cp 4
    jr z,fx_rise
    cp 3
    jr z,fx_rise
    cp 7
    jr z,fx_wobble
    cp 6
    jr nc,fx_noise
    cp 5
    jr z,fx_noise
    ld a,110
    sub d
    sub d
    sub d
    sub d
    sub d
    sub d
    sub d
    jr fx_tone
fx_rise:
    ld a,d
    add a,a
    add a,a
    add a,e
    jr fx_tone
fx_wobble:
    ld a,d
    and 4
    add a,a
    add a,a
    add a,a
    add a,e
    jr fx_tone
fx_noise:
    ld a,r
    and 63
    add a,10
fx_tone:
    ld e,a
    ld a,(fx_id)
    ld hl,fx_border
    call index_a
    ld a,(hl)
    ld c,12
speaker_cycle:
    xor 16
    out (0xfe),a
    ld b,e
speaker_delay:
    djnz speaker_delay
    dec c
    jr nz,speaker_cycle
    xor a
    out (0xfe),a
    ret

; The original footer stays in the artwork for QAOP. Reflect a changed
; movement layout when the player returns to the title in this session.
title_bindings:
    ld hl,ctrl_bound_ids
    ld de,title_keys
    ld b,4
title_key_read:
    ld a,(hl)
    inc hl
    cp 35
    jr z,title_special_keys
    cp 36
    jr z,title_special_keys
    push hl
    ld hl,ctrl_letters
    call index_a
    ld a,(hl)
    pop hl
    ld (de),a
    inc de
    djnz title_key_read
    ld hl,(title_keys)
    ld de,'A'*256+'Q'
    or a
    sbc hl,de
    jr nz,title_custom_keys
    ld hl,(title_keys+2)
    ld de,'P'*256+'O'
    or a
    sbc hl,de
    ret z
title_custom_keys:
    ld hl,title_caption
    jr title_draw_caption
title_special_keys:
    ld hl,title_special_caption
title_draw_caption:
    push hl
    ld hl,0x50e0
    ld (study_dst),hl
    ld a,32
    ld (study_cells),a
    pop hl
    jp study_write_label
title_caption: db "SPACE: "
title_keys: db "QAOP    /    ENTER: CONTROLS",0
title_special_caption: db "SPACE: CUSTOM    /    ENTER: CONTROLS",0

settings_fx:
    call scroll_credits
    jr title_music
title_fx:
    ld a,(tick)
    and 7
    call z,title_palette
title_music:
    ; A 16-step arpeggio. Each note starts with an octave accent and
    ; decays into silence; rests give the single-bit speaker a rhythm.
    ld a,(tick)
    and 7
    cp 6
    ret nc
    ld d,a
    ld a,(tick)
    rrca
    rrca
    rrca
    and 15
    ld hl,title_notes
    call index_a
    ld a,(hl)
    or a
    ret z
    ld e,a
    ld a,d
    or a
    jr nz,title_note_body
    srl e
title_note_body:
    ld a,20
    sub d
    sub d
    ld c,a
    xor a
    jp speaker_cycle
title_palette:
    ld a,(tick)
    rrca
    rrca
    rrca
    and 31
    ld e,a
    ld d,0
    call title_column
    ld a,e
    inc a
    and 31
    ld e,a
    ld d,1
    call title_column
    ld a,(tick)
    rrca
    rrca
    rrca
    and 7
    ld hl,iris_inks
    call index_a
    ld c,(hl)
    ld hl,0x5800+11*32+23
    call tint_iris
    ld hl,0x5800+12*32+22
    call tint_iris
    ld hl,0x5800+12*32+24
    call tint_iris
    ld hl,0x5800+13*32+23
tint_iris:
    ld a,(hl)
    and 0xf8
    or c
    ld (hl),a
    ret
title_column:
    ld hl,title_inks
    ld a,e
    call index_a
    push de
    ld a,d
    ld d,0x58
    ld b,4
title_column_cell:
    push af
    or a
    ld a,(hl)
    jr z,title_store
    and 7
    jr z,title_column_next
    ld a,(hl)
    or 7
title_store:
    ld (de),a
title_column_next:
    ld a,e
    add a,32
    ld e,a
    ld a,l
    add a,32
    ld l,a
    jr nc,title_src_ok
    inc h
title_src_ok:
    pop af
    djnz title_column_cell
    pop de
    ret
iris_inks: db 5,5,4,6,7,6,3,3

ending:
    ld a,(state)
    cp 3
    jr z,core_victory
    call hud_lives
    ld a,5
    call set_fx
    jp signal_lost
core_victory:
    call core_fanfare
    ld a,rainbow_rest_frames
    ld (theme_delay),a
    neg                         ; The theme starts on the downbeat at phase zero.
    ld (wave_phase),a
    ld hl,win_text
end_text:
    push hl
    call paint_panel
    pop hl
    ld de,0x0a06
    ld c,0x4f
    call put_text
    ld de,0x0d07
    ld hl,again_text
    ld c,0x4d
    call put_text
end_release:
    halt
    call ending_frame
    call controls_start_down
    jr nz,end_release
end_wait:
    halt
    call ending_frame
    call controls_start_down
    jr z,end_wait
    jp title
ending_frame:
    ld hl,theme_delay
    ld a,(hl)
    or a
    jr z,end_advance_wave
    dec (hl)
end_advance_wave:
    ld hl,wave_phase
    inc (hl)
    ld a,(hl)
    and 3
    jr nz,rainbow_music
    ld a,(hl)
    rrca
    rrca
    and 7
    ld c,a                      ; Outward shift of the original diamond rings.
    ld hl,0x5860                ; First attribute of the 32x18 arena.
    ld d,0
end_wave_row:
    push bc
    ld a,d
    sub 9
    jr nc,end_wave_y
    neg
end_wave_y:
    sub c
    ld c,a                      ; abs(y - 9) minus the animation phase.
    ld e,0
    ld b,32
    ld a,d
    add a,3                     ; Arena y to physical screen row.
    cp panel_top
    jr c,end_wave_draw
    cp panel_bottom
    jr nc,end_wave_draw
    ld b,panel_left
    call end_wave_span
    ld a,l
    add a,panel_right-panel_left
    ld l,a                      ; The skipped cells stay within this row.
    ld e,panel_right
    ld b,32-panel_right
end_wave_draw:
    call end_wave_span
    pop bc
    inc d
    ld a,d
    cp 18
    jr nz,end_wave_row
    ret

; The 32-note phrase shares the rainbow clock. The beeper plays between
; redraws so even the longest bass pulse fits within a video frame.
rainbow_music:
    ld a,(theme_delay)
    or a
    ret nz
    ld a,(wave_phase)
    ld d,a
    rrca
    rrca
    rrca
    and 31
    ld hl,rainbow_notes
    call index_a
    ld a,(hl)
    or a
    ret z
    ld e,a
    ld a,d
    and 7
    cp 7
    ret z
    ld c,16
    cp 5
    jr c,rainbow_tone
    srl e                       ; Short octave echo after the main note.
    ld c,8
rainbow_tone:
    xor a
    jp speaker_cycle

rainbow_notes:
    db 254,201,169,134,112,134,169,0     ; Cmaj9
    db 150,126,100,83,100,126,150,0      ; Am7
    db 190,150,126,100,83,100,126,150    ; Fmaj9
    db 169,134,112,74,83,112,134,0       ; Gadd9

end_wave_span:
    ld a,e
    sub 16
    jr nc,end_wave_x
    neg
end_wave_x:
    add a,c
    and 7
    push hl
    ld hl,spectrum_inks
    call index_a
    ld a,(hl)
    pop hl
    ld (hl),a
    inc hl
    inc e
    djnz end_wave_span
    ret

core_fanfare:
    ; The vault discharges from its centre, leaving successive coloured rings.
    ld b,24
core_wave:
    push bc
    halt
    ld a,24
    sub b
    ld (wave_phase),a
    and 7
    ld hl,spectrum_inks
    call index_a
    ld c,(hl)
    ld e,0
wave_col:
    ld a,e
    sub 16
    jp p,wave_abs
    neg
wave_abs:
    ld b,a
    ld a,(wave_phase)
    sub b
    jr c,wave_next
    cp 10
    jr nc,wave_next
    ld b,a
    ld a,9
    sub b
    ld d,a
    call wave_pixel
    ld a,b
    add a,9
    cp 18
    jr nc,wave_next
    ld d,a
    call wave_pixel
wave_next:
    inc e
    ld a,e
    cp 32
    jr nz,wave_col
    ld a,(wave_phase)
    and 7
    ld hl,win_notes
    call index_a
    ld e,(hl)
    ; Hold this ring for three video frames. Shorter pulse trains let
    ; each note decay into the next while keeping its original pitch.
    ld c,32
    xor a
    call speaker_cycle
    halt
    ld c,24
    xor a
    call speaker_cycle
    halt
    ld c,12
    xor a
    call speaker_cycle
    pop bc
    djnz core_wave
    ret
wave_pixel:
    call map_offset
    push de
    ld de,0x5860
    add hl,de
    pop de
    ld (hl),c
    ret
wave_phase: db 0
rainbow_rest_frames: equ 16
theme_delay: db 0
win_notes: db 85,68,57,43,38,34,29,21

end_rule:
    ld b,26
end_rule_cell:
    push de
    push bc
    ld a,e
    and 7
    ld hl,spectrum_inks
    call index_a
    ld c,(hl)
    ld a,33
    call draw_raw
    pop bc
    pop de
    inc e
    djnz end_rule_cell
    ret

; The middle robot fires a slow disruptor bolt. It can be dodged or
; absorbed by a wall. It stays dangerous while the emitter is destroyed.
update_plasma:
    ld a,(freeze_monsters)
    or a
    jr z,plasma_running
    ld a,(plasma_active)
    or a
    jp nz,plasma_touch
    ret
plasma_running:
    ld a,(state)
    or a
    ret nz
    ld a,(plasma_active)
    or a
    jr nz,plasma_flight
    ld hl,plasma_clock
    dec (hl)
    ret nz
    ld (hl),72
    ld a,(enemies+7)
    or a
    ret z
    ld de,(enemies+4)
    ld (plasma_pos),de
    ld hl,(player)
    ld a,l
    sub e
    call sign
    ld c,a
    ld a,h
    sub d
    call sign
    ld b,a
    or c
    ret z
    ld (plasma_dir),bc
    ld a,1
    ld (plasma_active),a
    ret
plasma_flight:
    call plasma_touch
    ld a,(tick)
    and 3
    ret nz
    ld hl,(plasma_pos)
    ld de,(plasma_dir)
    ld a,l
    add a,e
    ld e,a
    ld a,h
    add a,d
    ld d,a
    call tile_at
    cp 4
    jr c,plasma_advance
    cp 10
    jr nc,plasma_advance
    xor a
    ld (plasma_active),a
    ret
plasma_advance:
    ld (plasma_pos),de
plasma_touch:
    ld hl,(player)
    ld de,(plasma_pos)
    or a
    sbc hl,de
    jp z,hit_player
    ret
draw_plasma:
    ld a,(plasma_active)
    or a
    ret z
    ld a,(monster_tick)
    rrca
    and 1
    add a,24
    ld de,(plasma_pos)
    ld c,0x53
    jp draw_sprite

; Four hot fragments spread out from the impact, with clipping at the room edge.
burst_shards:
    ld (shard_direct),a
    ld a,(burst_time)
    cp 7
    ld b,1
    jr nc,shard_radius
    inc b
shard_radius:
    ld de,(burst_pos)
    ld a,e
    sub b
    ld e,a
    call shard
    ld de,(burst_pos)
    ld a,e
    add a,b
    ld e,a
    call shard
    ld de,(burst_pos)
    ld a,d
    sub b
    ld d,a
    call shard
    ld de,(burst_pos)
    ld a,d
    add a,b
    ld d,a
shard:
    ld a,e
    cp 32
    ret nc
    ld a,d
    cp 18
    ret nc
    push bc
    ld a,(shard_direct)
    or a
    jr nz,shard_signal
    call tile_at
    cp 4
    jr nc,shard_done
    ld a,25
    ld c,0x46
    call draw_sprite
    jr shard_done
shard_signal:
    ld a,25
    ld c,0x46
    call draw_actor
shard_done:
    pop bc
    ret
shard_direct: db 0

; HL points to packed data. DE advances through the output in display RAM
; or the room buffer. Backward copies can overlap, including repeated bytes.
unpack_asset:
    ld a,(hl)
    inc hl
    or a
    ret z
    ld b,0
    bit 7,a
    jr nz,unpack_match
    ld c,a
    ldir
    jr unpack_asset
unpack_match:
    and 127
    add a,3
    ld c,(hl)
    inc hl
    ld b,(hl)
    inc hl
    push hl
    ld h,d
    ld l,e
    or a
    sbc hl,bc
    ld c,a
    ld b,0
    ldir
    pop hl
    jr unpack_asset

; Every 14 rooms share a 256x144 underlay. RAM below the machine code
; is available once the BASIC loader hands over control.
load_scenery:
    ld a,(depth)
    add a,a
    ld hl,scenery_index
    call index_a
    ld e,(hl)
    inc hl
    ld d,(hl)
    ex de,hl
    ld de,0x6000
    jp unpack_asset
scenery_index: dw scenery_0,scenery_1,scenery_2
include "art/scenery.asm"

hud_title: db "CHROMA VAULT",0
room_digits: db "00",0
hud_seen: db "SEEN "
seen_digits: db "00/42",0
hud_keys_label: db "KEYS "
held_count: db "0/6",0
hud_threat: db "WRAITH",0
hud_hunt: db "TRACE",0
hud_alert: db "HUNT! ",0
hint_keys: dw hint_cyan,hint_green,hint_gold,hint_pink,hint_red,hint_white
hint_cyan: db "NEED CYAN KEY",0
hint_green: db "NEED GREEN KEY",0
hint_gold: db "NEED YELLOW KEY",0
hint_pink: db "NEED MAGENTA KEY",0
hint_red: db "NEED RED KEY",0
hint_white: db "NEED WHITE KEY",0
hint_gate: db "KEY ONLINE / FIND THE GATE",0
hint_all: db "CORE LOCKED / NEED ALL SIX KEYS",0
hint_core_room: db "FIND THE CORE IN ROOM 42",0
hint_core: db "TOUCH THE RAINBOW CORE",0
fail_text: db "SIGNAL LOST",0
win_text: db "VAULT CORE LIBERATED",0
again_text: db "FIRE / SPACE: MENU",0
masks: db 1,2,4,8,16,32
rift_ends: db 5,10,15,23,19,24,29,37,32,41
visited: ds 42
seen_count: db 0
warps_seen: db 0
palette_id: db 0
stage_index: db 0
floor_inks:
    db 1,1,65,1,5,1,3,1    ; Relay Dock: cyan and ultraviolet
    db 2,1,2,2,6,2,3,2    ; Twin Forks: amber and copper
    db 3,1,3,1,5,1,3,1    ; Split Prism: violet and ice
    db 1,1,5,1,65,1,5,1   ; Iris Lock: electric blue and silver
    db 4,1,4,1,5,4,1,4    ; Echo Basin: malachite
    db 1,5,1,1,4,1,5,1    ; Glass Comb: turquoise glass
    db 4,2,4,1,6,1,4,2    ; Phase Well: sulphur
    db 3,1,3,1,4,3,1,4    ; Delay Line: ultraviolet and lime
    db 2,1,2,2,3,1,2,3    ; Afterimage: crimson
    db 2,1,6,2,2,6,2,1    ; Ion Loom: copper and gold
    db 1,3,1,3,5,1,3,1    ; Night Bloom: magenta and cobalt
    db 2,1,2,6,1,2,1,6    ; Chroma Heart: white-hot gold
wall_inks:
    db 0x45,0x4d,0x43,0x4b,  0x46,0x56,0x42,0x72
    db 0x43,0x5f,0x45,0x4b,  0x4f,0x45,0x4d,0x47
    db 0x44,0x65,0x46,0x60,  0x45,0x6f,0x44,0x4d
    db 0x46,0x66,0x44,0x74,  0x43,0x5c,0x44,0x63
    db 0x42,0x53,0x43,0x5a,  0x46,0x56,0x47,0x72
    db 0x43,0x4b,0x45,0x5f,  0x47,0x77,0x46,0x56
room_scanner: db 69,70,67,71,68,69,70,68,66,70,67,71
scanner_ink: db 69
key_inks: db 0x45,0x44,0x46,0x43,0x42,0x47
spectrum_inks: db 0x42,0x43,0x41,0x45,0x44,0x46,0x47,0x46
fx_lengths: db 0,3,4,10,14,13,7,17
fx_pitch: db 0,30,70,25,11,45,20,110
fx_border: db 0,1,2,1,5,2,3,2
title_notes: db 80,0,53,40,67,0,53,0,80,40,0,45,60,0,53,67

tick: db 0
room: db 0
depth: db 0
key_mask: db 1
keys: db 0
lives: db full_lives
state: db 0
entry_pos: dw 0
checkpoint_room: db 0
checkpoint_pos: dw 0
checkpoint_entry: dw 0
player: dw 0
input_dir: dw 0
aim: dw 1
age: dw 0
radar_drawn: db 255
shield: db 0
move_wait: db 0
gait: db 0
enemy_clock: db 0
wraith_clock: db 0
stun: db 0
cooldown: db 0
shot_a: ds 5
shot_b: ds 5
plasma_active: db 0
plasma_clock: db 0
plasma_pos: dw 0
plasma_dir: dw 0
burst_pos: dw 0
burst_time: db 0
patrol_seed: db 0
actor_count: db 0
; One reserved Wraith slot followed by the active prefix of the patrol.
wraith: db 0,0,18,0
enemies: defs 5*4
fx_id: db 0
fx_left: db 0

game_font: incbin "design/type/font.bin"
game_widths: incbin "design/type/widths.bin"
tiles: incbin "art/tiles.bin"
include "world_decode.asm"
include "features.asm"
include "signal.asm"
links: incbin "world/links.bin"
room_names: incbin "world/names.bin"
spawns: incbin "world/spawns.bin"
include "design/menu/display.asm"
include "atlas.asm"
title_image: incbin "title.packed"
title_inks: incbin "title-inks.bin"
; Unpacked scenery uses 6000..71FF and the modal scratch uses 7200..7AFF.
arena: equ 0x7b00
base_ink: equ arena+576

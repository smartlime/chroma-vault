"""Play the assembled 48K image with the original QAOP bindings (SkoolKit 10.2)."""
import re
import subprocess
import tempfile
from pathlib import Path

from skoolkit import CCMIOSimulator
from skoolkit.simutils import PC, T, from_snapshot
from skoolkit.snapshot import Snapshot

import build
import world


class Keyboard:
    border = 0
    pressed = ""
    matrix = {" ": (0x7f, 1), "p": (0xdf, 1), "o": (0xdf, 2), "q": (0xfb, 1),
              "a": (0xfd, 1), "enter": (0xbf, 1), "m": (0x7f, 4)}

    def read_port(self, registers, port):
        if port & 255 == 31:
            return 0
        value = 255
        for key in self.pressed:
            row, mask = self.matrix[key]
            if port >> 8 == row:
                value &= ~mask
        return value

    def write_port(self, *args):
        pass


def test_game(check_raster=False):
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp)
        build.prepare_assets(folder)
        binary = folder / 'game.bin'
        result = subprocess.run(['z80asm', '-L', '-I', temp, '-o', str(binary), 'game.asm'],
                                cwd=build.ROOT, capture_output=True, text=True, check=True)
        code = binary.read_bytes()
    labels = {key: int(address, 16) for key, address in
              re.findall(r'^(\w+):\s+equ \$(\w+)', result.stderr, re.M)}
    loading = (build.ROOT / 'art/loading.scr').read_bytes()
    assert build.tape(code, loading) == (build.ROOT / 'ChromaVault.tap').read_bytes()
    image = build.ROOT / 'ChromaVault.sna'
    assert build.snapshot(code, loading) == image.read_bytes()
    snapshot = Snapshot.get(str(image))
    snapshot.sp += 2  # Snapshot.get already read the stacked PC.
    sim = from_snapshot(CCMIOSimulator, snapshot)
    pad = Keyboard()
    sim.set_tracer(pad)
    regs, mem = sim.registers, sim.memory

    def read(name):
        return mem[labels[name]]

    def trace(address, frames):
        return sim.trace(regs[PC], address, 0, regs[T] + 69888 * frames,
                         1, None, None, None, None, None)[0] == 3

    def until(label, *buttons, frames=400):
        pad.pressed = buttons
        address = labels[label]
        # HALT repeats at the same address until the next display interrupt.
        if regs[PC] == address and mem[address] == 0x76:
            assert trace(address + 1, 4)
        return trace(address, frames)

    assert until('ctrl_title_wait')
    assert until('ctrl_start_release', ' ')
    if check_raster:
        assert until('load_room')
        mem[labels['room']] = 2  # room 03
        assert until('spawn_enemies')
        mem[labels['patrol_seed']] = 39  # maximum patrol on the next roll
    assert until('game_loop')
    if check_raster:
        assert read('actor_count') == 6  # five robots plus the dormant Wraith
        pos = labels['enemies']
        assert len({tuple(mem[i:i+2]) for i in range(pos, pos+20, 4)}) == 5

        def place(name, x, y, offset=0):
            p = labels[name] + offset
            mem[p], mem[p+1] = x, y

        def raster(cells):
            # Sample at the 48K display fetches, not after the CPU finishes.
            assert trace(labels['frame_ready'] + 1, 4)
            start = regs[T] - regs[T] % 69888
            pixels = sorted(((y+3)*8+line, x) for x, y in cells for line in range(8))
            for row, col in pixels:
                fetch = start + 14335 + row * 224 + (col // 2) * 8
                if regs[T] < fetch:
                    sim.trace(regs[PC], -1, 0, fetch, 1, None, None, None, None, None)
                addr = 0x4000 + (row//64)*2048 + (row%8)*256 + (row//8%8)*32 + col
                ink = mem[0x5800 + (row//8)*32 + col]
                yield (col, row//8-3), row%8, mem[addr], ink

        def check_row(sprites, cleared=()):
            cells = {(x, 1): (labels['tiles'] + tile*8, ink) for x, tile, ink in sprites}
            for x in cleared:
                cells[x, 1] = (0x6000 + (32+x)*8, None)
            for cell, line, byte, ink in raster(cells):
                glyph, colour = cells[cell]
                assert byte == mem[glyph + line], (read('tick'), cell, line, glyph)
                assert colour is None or ink == colour, (read('tick'), cell, ink)

        place('player', 12, 1)
        mem[labels['shield']] = 0
        for frame in range(1, 33):
            assert until('frame_ready', ' ')
            sprites = [(12, 12 + ((read('tick') >> 3) & 1), 0x47)]
            # With fire held, two shots travel right at one cell per two frames.
            for launch in (1, 11):
                if frame > launch:
                    sprites.append((12 + frame // 2 - launch // 2, 20, 0x47))
            check_row(sprites)
            assert until('game_loop', ' ')

        # A patrol and Wraith step during a plasma flight and an explosion.
        place('player', 29, 1)
        for i, col in enumerate((2, 6, 10, 14, 18)):
            place('enemies', col, 1, i*4)
        place('wraith', 21, 1)
        place('plasma_pos', 24, 1)
        place('plasma_dir', 1, 0)
        place('burst_pos', 12, 1)
        mem[labels['wraith']+3] = 1
        mem[labels['shot_a']+4] = mem[labels['shot_b']+4] = 0
        for key, value in [('plasma_active', 1), ('burst_time', 9),
                           ('enemy_clock', 2), ('wraith_clock', 2),
                           ('monster_tick', 1), ('gait', 1)]:
            mem[labels[key]] = value
        assert until('game_loop')
        assert until('frame_ready')
        # The left shard overlaps a drone at x=11; the drone must win.
        check_row([(3, 15, 0x43), (7, 17, 0x46), (11, 15, 0x43),
                   (12, 22, 0x56), (13, 25, 0x46), (15, 15, 0x43),
                   (19, 15, 0x43), (22, 18, 0x57), (24, 25, 0x53)],
                  cleared=(2, 6, 10, 14, 18, 21))
        assert until('game_loop')
        assert until('game_loop')
        assert until('frame_ready')
        check_row([(25, 24, 0x53)], cleared=(24,))

        # Use the normal room loader, checking the actual fetches for every
        # portal (including both flanks), all six keys, and the core.
        assert until('game_loop')
        links = world.make_links()
        for room, (_, plan) in enumerate(world.BLUEPRINTS):
            field, _, _ = world.make_room(room, plan, links[room])
            cells = {}
            for side, (cx, cy) in enumerate(world.DOORS):
                kind = field[cy*32 + cx]
                if kind not in (8, 9):
                    continue
                gate = 'gate_lock' if kind == 9 else 'gate_' + 'wens'[side]
                edge = 'gate_barrier' if kind == 9 else ('gate_side' if side < 2 else 'gate_rim')
                cells[cx, cy] = [labels[gate]] + ([] if kind == 9 else [labels[gate]+8])
                for delta in (-1, 1):
                    pos = (cx, cy+delta) if side < 2 else (cx+delta, cy)
                    cells[pos] = [labels[edge]] + ([labels[edge]+8] if kind == 9 else [])
            for i, kind in enumerate(field):
                if kind in (10, 11):
                    cells[i%32, i//32] = [labels['tiles'] + kind*8]
                    if kind == 11:
                        cells[i%32, i//32].append(labels['core_spin'])
            mem[labels['room']] = room
            mem[labels['keys']] = 63 if room == 41 else 0
            place('entry_pos', 1, 1)
            regs[PC] = labels['next_room']
            assert until('game_loop')
            for _ in range(8):
                for cell, line, byte, ink in raster(cells):
                    assert (ink & 7) != ((ink >> 3) & 7), (room+1, cell, ink)
                    assert any(byte == mem[a+line] for a in cells[cell]), (room+1, cell, line)
            assert until('game_loop')
        return

    before = bytes(mem[0x4000:0x5b00])
    assert until('pause_frame', 'enter')
    assert until('pause_atlas_frame', 'm')
    assert until('game_loop', 'enter')
    assert before == bytes(mem[0x4000:0x5b00])

    links = world.make_links()
    fields = [world.make_room(i, plan, links[i])[0]
              for i, (_, plan) in enumerate(world.BLUEPRINTS)]
    for attempt in range(32):
        start = read('room'), read('player'), mem[labels['player']+1], read('keys')
        path = world.route(fields, links, start)
        for (n, x, y, _), (dest, dx, dy, keys) in zip(path, path[1:]):
            if n == dest:
                side = world.STEPS.index((dx - x, dy - y))
            else:
                side = next(i for i, to in enumerate(links[n]) if to & 63 == dest)
            lives = read('lives')
            while True:
                ready = read('move_wait') == 0
                returned = until('game_loop', 'opqa'[side], ' ', frames=100)
                assert 3 <= read('actor_count') <= 6
                assert not read('invincible') and not read('freeze_monsters')
                if not returned:
                    if read('state') == 3:
                        assert read('keys') == 63 and read('room') == 41
                        assert until('end_wait')
                        return
                    assert not read('lives')
                    assert until('signal_wait')
                    assert until('signal_wait', ' ')
                    assert until('game_loop', 'p')
                    assert read('lives') == 4 and read('room') == read('checkpoint_room')
                    break
                if ready or read('lives') < lives:
                    break
            if not returned or read('lives') < lives:
                break  # Recompute the route from the actual respawn position.
            assert (read('room'), read('player'), mem[labels['player']+1], read('keys')) == (
                dest, dx, dy, keys)
    raise AssertionError('Could not reach the core in 32 attempts')


if __name__ == '__main__':
    test_game(check_raster=True)
    test_game()
    print('48K playthrough passed without cheats.')

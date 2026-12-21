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


def test_game():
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
    assert until('game_loop')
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
    test_game()
    print('48K playthrough passed without cheats.')

"""Check the pause atlas against the compiled maze, without generating a SCREEN$."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from world import FOLD, FOLDS, KEYS, LOCK, MISSING, OUT, STEPS, position


def check_atlas():
    links = (OUT / 'links.bin').read_bytes()
    stages = (OUT / 'stages.bin').read_bytes()
    prizes = (OUT / 'prizes.bin').read_bytes()
    assert len(links) == 42 * 4 and len(stages) == len(prizes) == 42
    source = (ROOT / 'game.asm').read_text()
    table = re.search(r'^rift_ends: db ([0-9, ]+)$', source, re.M)
    assert table and tuple(map(int, table[1].split(','))) == tuple(
        n - 1 for pair in FOLDS for n in pair
    ), 'Fold labels A-E must follow the order of warps_seen bits'
    for i, n in enumerate(KEYS):
        assert prizes[n - 1] and stages[n - 1] == i
    assert prizes[41] and sum(bool(p) for p in prizes) == 7

    # An ordinary passage occupies exactly one cell between adjacent nodes.
    folds = set()
    for room in range(42):
        x, y = position(room)
        for side, (dx, dy) in enumerate(STEPS):
            link = links[4 * room + side]
            if link == MISSING:
                continue
            other = link & 63
            if link & FOLD:
                folds.add(tuple(sorted((room + 1, other + 1))))
                continue
            assert position(other) == (x + dx, y + dy), (room, other)
            if link & LOCK:
                assert stages[other] == stages[room] + 1
    assert folds == set(FOLDS)


if __name__ == '__main__':
    check_atlas()
    print('Automap verified: 42 rooms, six key markers, five fold pairs and the core.')

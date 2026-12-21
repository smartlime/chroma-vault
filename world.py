"""Build and validate the cell maps for the 48K game.

In rooms.txt every symbol describes a 2x2 cell:
    . floor, # solid block, = lower rail, o upper-right coil,
    k key, x core. Prizes occupy the upper-right tile of their cell.

The binary layout packs four cells low pair first. Prizes are separate:
the even x coordinate lets one byte hold half the linear screen offset.
Room numbers in KEYS and FOLDS are player-facing (1..42); links use 0..41.
"""

from collections import deque
from pathlib import Path

OUT = Path(__file__).resolve().parent / "world"
WIDTH, HEIGHT = 32, 18
WEST, EAST, NORTH, SOUTH = range(4)
DOORS = ((0, 9), (31, 9), (16, 0), (16, 17))
STEPS = ((-1, 0), (1, 0), (0, -1), (0, 1))
OPPOSITE = (EAST, WEST, SOUTH, NORTH)
MISSING = 255
START = (4, 9)

LOCK, FOLD = 64, 128
KEYS = (9, 11, 24, 21, 36, 35)
COLOURS = ('CYAN', 'GREEN', 'YELLOW', 'MAGENTA', 'RED', 'WHITE')
FOLDS = ((6, 11), (16, 24), (20, 25), (30, 38), (33, 42))
# The key guarding the next lock is not necessarily on the same row.
STAGES = bytes(base + offset for base in (0, 2, 4)
               for offset in (0,0,0,0,1,1,1,0,0,0,1,1,1,1))
BLUEPRINTS = tuple(block.split('\n', 1) for block in
                   (OUT / 'rooms.txt').read_text().strip().split('\n\n'))


def position(room):
    row, col = divmod(room, 7)
    return (6 - col if row in (2, 3) else col), row


def make_links():
    links = [bytearray([MISSING] * 4) for _ in BLUEPRINTS]

    def connect(a, b, flag=0):
        ax, ay = position(a - 1)
        bx, by = position(b - 1)
        side = NORTH if flag == FOLD else STEPS.index((bx - ax, by - ay))
        reverse = OPPOSITE[side]
        assert links[a-1][side] == links[b-1][reverse] == MISSING
        links[a-1][side] = (b-1) | flag
        links[b-1][reverse] = (a-1) | (flag & FOLD)

    for base in (0, 14, 28):
        for a,b in ((1,2), (2,3), (3,4), (1,8), (8,9), (9,10), (3,10),
                    (5,6), (6,7), (5,12), (12,11), (12,13), (13,14), (7,14)):
            connect(base+a, base+b)
        connect(base+4, base+5, LOCK)
        if base < 28:
            connect(base+14, base+15, LOCK)
    for a,b in FOLDS:
        connect(a,b,FOLD)
    return links


def index(x, y):
    return y * WIDTH + x


def make_room(number, blueprint, neighbours):
    field = bytearray(WIDTH * HEIGHT)
    for i in range(len(field)):
        x, y = i % WIDTH, i // WIDTH
        if y in (0,17):
            field[i] = 4
        elif x in (0,31):
            field[i] = 5
    rows = blueprint.splitlines()
    assert len(rows) == 8 and all(len(row) == 15 for row in rows)
    layout = bytearray(30)
    prize = 0
    for i, symbol in enumerate(''.join(rows)):
        x, y = 1 + i % 15 * 2, 1 + i // 15 * 2
        if symbol in 'kx':
            assert not prize
            prize = index(x+1,y)//2
            field[index(x+1,y)] = 10 if symbol == 'k' else 11
        else:
            layout[i//4] |= '.#=o'.index(symbol) << (2*(i%4))
            if symbol == '#':
                for dy in (0,1):
                    for dx in (0,1):
                        field[index(x+dx,y+dy)] = 4
            elif symbol == '=':
                field[index(x,y+1):index(x,y+1)+2] = bytes([6,6])
            elif symbol == 'o':
                field[index(x+1,y)] = 7
    for side, dest in enumerate(neighbours):
        if dest != MISSING:
            field[index(*DOORS[side])] = 9 if dest & LOCK else 8
    return field, layout, prize


def berths(room, field):
    # Farthest-point placement keeps robots away from every possible entrance.
    anchors = [i for i,t in enumerate(field) if t >= 8]
    if room == 0:
        anchors.append(index(*START))
    result = []
    def clearance(i):
        return min(abs(i%32-j%32)+abs(i//32-j//32) for j in anchors)
    candidates = [i for i,t in enumerate(field) if t == 0 and clearance(i) >= 7
                  and 4 <= i%32 <= 27 and 3 <= i//32 <= 14]
    for _ in range(5):
        point = max(candidates, key=lambda i: (clearance(i), (i*37+room*71)%577))
        assert clearance(point) >= 4, room
        anchors.append(point)
        result.extend((point%32, point//32))
    return bytes(result)


def route(maps, links, start=(0, *START, 0)):
    queue = deque([start])
    prev = {start: None}
    solved = None
    while queue:
        state = queue.popleft()
        room, x, y, keys = state
        stage = STAGES[room]
        required = (1 << stage) - 1
        assert keys & required == required
        for dx, dy in STEPS:
            nx, ny = x+dx, y+dy
            tile = maps[room][index(nx, ny)]
            target, new_keys = room, keys
            if 4 <= tile <= 7:
                continue
            if tile in (8,9):
                if tile == 9 and not keys & (1 << stage):
                    continue
                side = DOORS.index((nx,ny))
                target = links[room][side] & 63
                edge_x, edge_y = DOORS[OPPOSITE[side]]
                nx, ny = edge_x+dx, edge_y+dy
            elif tile == 10:
                new_keys |= 1 << stage
            elif tile == 11:
                if keys == 63 and solved is None:
                    solved = (room,nx,ny,keys)
                    prev[solved] = state
                continue
            dest = target,nx,ny,new_keys
            if dest not in prev:
                prev[dest] = state
                queue.append(dest)
    assert solved
    assert {r for r,x,y,k in prev if k == 63} == set(range(42))
    path = []
    while solved:
        path.append(solved)
        solved = prev[solved]
    return path[::-1]


def main():
    links = make_links()
    assert sum(dest != MISSING and bool(dest & FOLD) for row in links for dest in row) == 10
    assert [STAGES[n] for n,row in enumerate(links)
            for dest in row if dest != MISSING and dest & LOCK] == list(range(5))
    assert len(BLUEPRINTS) == len(set(name for name,plan in BLUEPRINTS)) == 42
    built = [make_room(n, plan, links[n]) for n, (_, plan) in enumerate(BLUEPRINTS)]
    maps, layouts, prizes = zip(*built)
    assert len(set(map(bytes, layouts))) == 42
    assert maps[0][index(*START)] == maps[41][index(16,10)] == 0
    assert maps[41][index(16,9)] == 11
    for n, field in enumerate(maps):
        assert field.count(10) == int(n+1 in KEYS)
        assert field.count(11) == int(n == 41)
        if max(field) >= 10:
            center = field.index(max(field))
            assert all(field[center+dy*WIDTH+dx] == 0
                       for dx in (-1,0,1) for dy in (-1,0,1) if dx or dy)
        if n+1 in KEYS:
            assert STAGES[n] == KEYS.index(n+1)
        for side, dest in enumerate(links[n]):
            if dest != MISSING:
                x,y = DOORS[side]
                dx,dy = STEPS[side]
                assert field[index(x-dx,y-dy)] == 0
                assert links[dest&63][OPPOSITE[side]] & 63 == n
        walkable = {i for i,t in enumerate(field) if not 4 <= t <= 7}
        todo = [walkable.pop()]
        while todo:
            i = todo.pop()
            for dx,dy in STEPS:
                j = i + dx + dy*WIDTH
                if 0 <= i%WIDTH + dx < WIDTH and j in walkable:
                    walkable.remove(j)
                    todo.append(j)
        assert not walkable, (n+1, walkable)
    path = route(maps, links)
    names = [name.encode('ascii') for name, _ in BLUEPRINTS]
    assert all(len(name)<=12 for name in names)
    data = dict(maps=b''.join(maps), layout=b''.join(layouts),
                links=b''.join(links), names=b''.join(n.ljust(12) for n in names),
                stages=STAGES, prizes=bytes(prizes),
                spawns=b''.join(berths(n,field) for n,field in enumerate(maps)))
    for name, binary in data.items():
        (OUT / (name+'.bin')).write_bytes(binary)
    print(f'Verified 42 rooms, six keys, five folds, return paths; shortest route: {len(path)-1} steps.')


if __name__ == '__main__':
    main()

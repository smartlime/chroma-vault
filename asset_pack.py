"""Minimum-size sequence of literal runs and overlapping copies for unpack_asset."""
from struct import pack


def pack_asset(data):
    n = len(data)
    cost = [0] * (n + 1)
    runs = [None] * n
    for pos in reversed(range(n)):
        end = min(range(pos + 1, min(pos + 127, n) + 1),
                  key=lambda p: p + cost[p])
        cost[pos] = end - pos + 1 + cost[end]
        runs[pos] = end, 0
        # A match may overlap the output: Z80 LDIR copies one byte at a time.
        for end in range(pos + 3, min(pos + 130, n) + 1):
            match = data.rfind(data[pos:end], 0, end - 1)
            if match < 0:
                break
            if 3 + cost[end] < cost[pos]:
                cost[pos] = 3 + cost[end]
                runs[pos] = end, pos - match
    result = bytearray()
    pos = 0
    while pos < n:
        end, offset = runs[pos]
        size = end - pos
        if offset:
            result.extend(pack('<BH', 128 + size - 3, offset))
        else:
            result.append(size)
            result.extend(data[pos:end])
        pos = end
    result.append(0)
    return bytes(result)

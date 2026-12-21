"""Assemble Chroma Vault and package the same program for tape and snapshots."""

from pathlib import Path
from struct import pack
import subprocess
import tempfile

from asset_pack import pack_asset


ROOT = Path(__file__).resolve().parent
ENTRY = 0x8000
INTERRUPT_TABLE = 0xFC00
STACK = 0xFF00


def number(value):
    # BASIC stores both the printable digits and the machine-readable value.
    return str(value).encode('ascii') + b'\x0e\x00\x00' + pack('<H', value) + b'\x00'


def basic_line(line, tokens):
    body = tokens + b'\r'
    return pack('>H', line) + pack('<H', len(body)) + body


def tape_block(flag, payload):
    checksum = flag
    for byte in payload:
        checksum ^= byte
    return pack('<HB', len(payload) + 2, flag) + payload + bytes([checksum])


def tape_file(kind, name, data, param1, param2):
    header = pack('<B10sHHH', kind, name.ljust(10, b' '), len(data), param1, param2)
    return tape_block(0, header) + tape_block(255, data)


def tape(program, loading):
    # Silence channel S before the CODE header. Otherwise the ROM prints
    # its filename over the illustration. The 48K channel table follows CHANS.
    peek = b'\xbe '
    channels = b'(' + peek + number(23631) + b'+' + number(256) + b'*' + peek + number(23632) + b')'
    # The low byte 111 points the output routine at a RET at 0x096F.
    mute_status = b'\xf4 ' + channels + b'+' + number(5) + b',' + number(111)
    loader = b''.join([
        basic_line(10, b'\xfd ' + number(ENTRY - 1)),  # CLEAR
        basic_line(20, b'\xef "" \xaa'),               # LOAD "" SCREEN$
        basic_line(30, mute_status),
        basic_line(40, b'\xef "" \xaf'),               # LOAD "" CODE
        basic_line(50, b'\xf9 \xc0 ' + number(ENTRY)), # RANDOMIZE USR
    ])
    return (tape_file(0, b'ChromaVlt', loader, 10, len(loader))
            + tape_file(3, b'CHROMA.SCR', loading, 0x4000, 0x8000)
            + tape_file(3, b'VAULT.CODE', program, ENTRY, 0x8000))


def snapshot(program, loading):
    header = bytearray(27)
    header[0] = 0x3F                          # I
    header[15:17] = pack('<H', 0x5C3A)         # IY for the ROM interrupt routine
    header[19] = 4                            # IFF2 enabled
    header[23:25] = pack('<H', STACK - 2)      # 48K SNA pops the initial PC
    header[25] = 1                            # IM 1
    ram = bytearray(0xC000)
    ram[:len(loading)] = loading
    ram[ENTRY - 0x4000:ENTRY - 0x4000 + len(program)] = program
    ram[STACK - 0x4002:STACK - 0x4000] = pack('<H', ENTRY)
    return header + ram


def sprite_source(name):
    """Compile labelled 8x8 cells without asking the assembler to parse pixels."""
    result = []
    for block in (ROOT / 'art' / (name + '.txt')).read_text().strip().split('\n\n'):
        rows = block.splitlines()
        if rows[0].endswith(':'):
            result.append(rows.pop(0))
        if len(rows) != 8 or any(len(row) != 8 or set(row) - set('.X') for row in rows):
            raise ValueError(f'Invalid cell in {name}: {block}')
        result.append('    db ' + ','.join('%' + row.translate(str.maketrans('.X', '01')) for row in rows))
    return '\n'.join(result) + '\n'


def atlas_digits():
    # Two 6-pixel columns centred in the 16 pixels before the room icon.
    folder = ROOT / 'design/type'
    font = (folder / 'font.bin').read_bytes()
    widths = (folder / 'widths.bin').read_bytes()
    digits = bytearray()
    for left in (2, 0):
        for char in '0123456789':
            i = ord(char) - 32
            shift = left + (6 - widths[i]) // 2
            digits.extend(row >> shift for row in font[i * 8:i * 8 + 8])
    return digits


def prepare_assets(folder, settings_preview=False):
    (folder / 'atlas-digits.bin').write_bytes(atlas_digits())
    for sheet in ('features', 'atlas'):
        (folder / (sheet + '_sprites.asm')).write_text(sprite_source(sheet))
    screen = (ROOT / 'art/title.scr').read_bytes()
    if len(screen) != 6912:
        raise ValueError('Expected one Spectrum screen.')
    for asset, stride in dict(names=12, links=4, layout=30, stages=1, prizes=1, spawns=10).items():
        if (ROOT / 'world' / (asset + '.bin')).stat().st_size != 42 * stride:
            raise ValueError(f'Expected 42 rooms in {asset}.bin')
    (folder / 'title.packed').write_bytes(pack_asset(screen))
    # The title highlight restores the four top attribute rows as it moves.
    (folder / 'title-inks.bin').write_bytes(screen[6144:6272])
    (folder / 'build_flags.asm').write_text(f'settings_preview: equ {int(settings_preview)}\n')


def assemble(settings_preview=False):
    with tempfile.TemporaryDirectory() as scratch:
        folder = Path(scratch)
        prepare_assets(folder, settings_preview)
        binary = folder / 'game.bin'
        subprocess.run(['z80asm', '-I', scratch, '-o', str(binary), 'game.asm'],
                       cwd=ROOT, check=True)
        program = binary.read_bytes()
    if not program or ENTRY + len(program) > INTERRUPT_TABLE:
        raise ValueError('Program must fit below the interrupt vectors at 0xFC00.')
    return program


def main():
    program = assemble()
    loading = (ROOT / 'art/loading.scr').read_bytes()
    if len(loading) != 6912:
        raise ValueError('The loading screen must contain 6912 bytes.')
    (ROOT / 'ChromaVault.tap').write_bytes(tape(program, loading))
    (ROOT / 'ChromaVault.sna').write_bytes(snapshot(program, loading))
    print(f'Chroma Vault: {len(program)} code/data bytes, '
          f'{INTERRUPT_TABLE - ENTRY - len(program)} free bytes before interrupt vectors.')


if __name__ == '__main__':
    main()

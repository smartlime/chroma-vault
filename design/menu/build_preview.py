"""Build the settings preview from the same machine code as the game."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
sys.path.insert(0,str(PROJECT))
sys.dont_write_bytecode = True
from build import assemble, snapshot


def main():
    program = assemble(settings_preview=True)
    loading = (PROJECT / 'art/loading.scr').read_bytes()
    (HERE / 'ChromaVault-menu.sna').write_bytes(snapshot(program, loading))
    print(f'Playable settings preview: {len(program)} program bytes.')


if __name__ == '__main__':
    main()

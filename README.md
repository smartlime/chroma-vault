# Chroma Vault 0.2

A maze shooter for the ZX Spectrum 48K by Evgeny Varnakov.

[Download the game](https://github.com/smartlime/chroma-vault/releases/tag/v0.2) · [Game page](https://badfloppy.com/en/releases/zx-spectrum/chroma-vault/) · [Telegram](https://t.me/varnakov_ru)

Your brother calls at three in the morning. He’s trapped in the control room. Between you and him lie 42 rooms, six coloured keys and a Wraith that can walk through walls.

<p align="center">
  <img src="docs/screenshots/title.png" width="512" alt="Chroma Vault title screen with a detective facing a mechanical eye">
  <br>
  <em>The title screen, just after loading.</em>
</p>

## Getting started

Open `ChromaVault.sna` in a 48K emulator, or load `ChromaVault.tap` with `LOAD ""` and start tape playback.

Press **Space** to start with the keyboard or **Fire** to play with a joystick. **Enter** opens the controls menu.

The game uses flashing colours and moving patterns.

## Inside the Vault

Find all six keys and touch the rainbow core. The first five keys open matching locks. The sixth activates the core. You keep every key you find.

<p align="center">
  <img src="docs/screenshots/game.png" width="512" alt="Relay Dock with three patrol robots, a city skyline and exits to the east and south">
  <br>
  <em>Room 01: Relay Dock. Head east or south to look for the cyan key.</em>
</p>

- **Cyan chevrons** mark open doors. Aim for the centre of the doorway.
- **Flashing locks** show which colour key you need.
- **Purple portals** connect distant rooms. Step back through the same portal to return.
- **SEEN** counts the rooms you’ve visited. **KEYS** shows your collection. Empty slots have grey outlines.

Each time you enter a room, you face two to five robots. The slower android fires plasma. Walls block its shots, but live walls can kill you.

Watch the **WRAITH** gauge. While it reads **TRACE**, the Wraith is tracking you. An alarm sounds at eight bars. At ten, **HUNT!** appears and the Wraith comes through the walls. Shoot it to stun it briefly, or leave the room to reset the gauge.

### Lives and checkpoints

You start with four lives. Lose one and you return to the room entrance. Your character blinks while protected.

Each key saves your position and restores your four lives. Entering rooms 15 and 29 for the first time also sets a checkpoint.

At **SIGNAL LOST**, release the controls. Move **right** to resume from your last checkpoint with four lives and all your keys, or hold **left** for a second to return to the title screen. You can continue as often as you like.

## Controls

Move and shoot in eight directions. Hold **Fire** to keep shooting in the last direction you moved. You can have two shots in flight at once.

In setup, press **1–5** to choose a layout, then **Space** or **Fire** to start.

| Key | Layout | Left / right | Up / down | Fire |
|---|---|---|---|---|
| 1 | Keyboard | O / P | Q / A | Space |
| 2 | Kempston | Stick | Stick | Fire button |
| 3 | Cursor | Caps Shift + 5 / 8 | Caps Shift + 7 / 6 | 0 or Space |
| 4 | Sinclair 1 | 6 / 7 | 9 / 8 | 0 |
| 5 | Sinclair 2 | 1 / 2 | 4 / 3 | 5 |

Cursor and Sinclair 1 share the same fire key. On the title screen, **Caps Shift + 0** selects Cursor explicitly. In Cursor mode, **Space** fires even with **Caps Shift** held.

Press **R** in setup to redefine up, down, left, right and fire, in that order. **Enter** cancels. If you assign a menu key to fire, hold **Caps Shift** with that key to select its menu command. Your settings last until you reload the game.

<p align="center">
  <img src="design/menu/menu-motion.gif" width="512" alt="Chroma Vault controls menu in action">
</p>

## Graphics and sound

The lettering along the bottom of the original title screen grew into **Vault Micro**, a proportional pixel font designed specifically for Chroma Vault. At just five pixels tall, it fits the room name, key collection and visit counter into two rows above the maze.

<p align="center">
  <img src="design/type/type-specimen.png" width="512" alt="Vault Micro: alphabet, numerals, punctuation and in-game text">
</p>

A scanner sweeps the room one column at a time. As you explore, the scenery shifts from a city skyline to an oscilloscope trace between coils and a face rising from a wireframe grid.

The Spectrum’s one-bit beeper plays everything from the opening arpeggio to the victory theme, where a short echo answers the melody an octave higher.

## Building from source

You need Python 3 and z80asm 1.8. The repository includes the compiled assets, so a normal build takes one command from the project root:

```sh
python3 build.py
```

This produces `ChromaVault.tap` and `ChromaVault.sna`. To run the raster checks and automated playthrough, install SkoolKit 10.2 with `CCMIOSimulator` and run `python3 test_game.py`.

### Editing the game

The main loop lives in `game.asm`. Input handling is in `controls.asm`, room decoding in `world_decode.asm` and the map display in `atlas.asm`.

The sprite, portal, map and font sources use `X` for a lit pixel and `.` for the background. See `art.py`, `art/features.txt`, `art/atlas.txt` and `design/type/make_type.py`.

Each room in `world/rooms.txt` uses a 15 × 8 grid of blocks. The symbols are `.` for floor, `#` for wall, `=` for rail, `o` for coil, `k` for key and `x` for core. The layout takes 30 bytes. The game expands it into a 32 × 18 playfield, including the outer walls and doors.

To regenerate the assets and previews, install Pillow and run:

```sh
python3 design/type/make_type.py
python3 art.py
python3 design/menu/render.py
python3 world.py
python3 art/map.py
python3 world/render_map.py
python3 build.py
python3 design/menu/build_preview.py
```

The world generator checks that the keys and core are reachable. The last command builds `design/menu/ChromaVault-menu.sna`, which opens the controls menu after the loading screen.

## Inspiration

Chroma Vault draws inspiration from early 1980s maze shooters, especially William Mataga’s *Shamus*.

## License

The [Chroma Vault Noncommercial License 1.0](LICENSE) allows noncommercial use, modification and distribution.

When sharing the game or a modified version, credit Evgeny Varnakov as the original author, link to his Telegram channel [@varnakov_ru](https://t.me/varnakov_ru), retain the copyright notice and include the full license text.

Clearly mark modified versions, describe your changes and distribute them under the same license. Commercial use requires prior written permission from the author.

"""Generate the five-pixel caption alphabet and its native Spectrum specimen."""
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent

# X is ink. Dots preserve the design width, including the two-pixel space.
RASTER = {
    'A': (
        ".XX.",
        "X..X",
        "XXXX",
        "X..X",
        "X..X",
    ),
    'B': (
        "XXX.",
        "X..X",
        "XXX.",
        "X..X",
        "XXX.",
    ),
    'C': (
        ".XXX",
        "X...",
        "X...",
        "X...",
        ".XXX",
    ),
    'D': (
        "XXX.",
        "X..X",
        "X..X",
        "X..X",
        "XXX.",
    ),
    'E': (
        "XXXX",
        "X...",
        "XXX.",
        "X...",
        "XXXX",
    ),
    'F': (
        "XXXX",
        "X...",
        "XXX.",
        "X...",
        "X...",
    ),
    'G': (
        ".XXX",
        "X...",
        "X.XX",
        "X..X",
        ".XXX",
    ),
    'H': (
        "X..X",
        "X..X",
        "XXXX",
        "X..X",
        "X..X",
    ),
    'I': (
        "XXX",
        ".X.",
        ".X.",
        ".X.",
        "XXX",
    ),
    'J': (
        "..XX",
        "...X",
        "...X",
        "X..X",
        ".XX.",
    ),
    'K': (
        "X..X",
        "X.X.",
        "XX..",
        "X.X.",
        "X..X",
    ),
    'L': (
        "X...",
        "X...",
        "X...",
        "X...",
        "XXXX",
    ),
    'M': (
        "X...X",
        "XX.XX",
        "X.X.X",
        "X...X",
        "X...X",
    ),
    'N': (
        "X...X",
        "XX..X",
        "X.X.X",
        "X..XX",
        "X...X",
    ),
    'O': (
        ".XX.",
        "X..X",
        "X..X",
        "X..X",
        ".XX.",
    ),
    'P': (
        "XXX.",
        "X..X",
        "XXX.",
        "X...",
        "X...",
    ),
    'Q': (
        ".XX.",
        "X..X",
        "X..X",
        "X.XX",
        ".XXX",
    ),
    'R': (
        "XXX.",
        "X..X",
        "XXX.",
        "X.X.",
        "X..X",
    ),
    'S': (
        ".XXX",
        "X...",
        ".XX.",
        "...X",
        "XXX.",
    ),
    'T': (
        "XXXXX",
        "..X..",
        "..X..",
        "..X..",
        "..X..",
    ),
    'U': (
        "X..X",
        "X..X",
        "X..X",
        "X..X",
        ".XX.",
    ),
    'V': (
        "X...X",
        "X...X",
        ".X.X.",
        ".X.X.",
        "..X..",
    ),
    'W': (
        "X...X",
        "X...X",
        "X.X.X",
        "XX.XX",
        "X...X",
    ),
    'X': (
        "X...X",
        ".X.X.",
        "..X..",
        ".X.X.",
        "X...X",
    ),
    'Y': (
        "X...X",
        ".X.X.",
        "..X..",
        "..X..",
        "..X..",
    ),
    'Z': (
        "XXXX",
        "..X.",
        ".X..",
        "X...",
        "XXXX",
    ),
    'a': (
        "....",
        "...X",
        ".XXX",
        "X..X",
        ".XXX",
    ),
    'b': (
        "X...",
        "X...",
        "XXX.",
        "X..X",
        "XXX.",
    ),
    'c': (
        "....",
        ".XXX",
        "X...",
        "X...",
        ".XXX",
    ),
    'd': (
        "...X",
        "...X",
        ".XXX",
        "X..X",
        ".XXX",
    ),
    'e': (
        "....",
        ".XX.",
        "X..X",
        "XXXX",
        ".XXX",
    ),
    'f': (
        ".XX",
        "X..",
        "XX.",
        "X..",
        "X..",
    ),
    'g': (
        "....",
        ".XXX",
        "X..X",
        ".XXX",
        "XXX.",
    ),
    'h': (
        "X...",
        "X...",
        "XXX.",
        "X..X",
        "X..X",
    ),
    'i': (
        "X",
        ".",
        "X",
        "X",
        "X",
    ),
    'j': (
        ".X",
        "..",
        ".X",
        ".X",
        "X.",
    ),
    'k': (
        "X...",
        "X..X",
        "X.X.",
        "XX..",
        "X.X.",
    ),
    'l': (
        "X.",
        "X.",
        "X.",
        "X.",
        ".X",
    ),
    'm': (
        ".....",
        "XX.X.",
        "X.X.X",
        "X.X.X",
        "X.X.X",
    ),
    'n': (
        "....",
        "XXX.",
        "X..X",
        "X..X",
        "X..X",
    ),
    'o': (
        "....",
        ".XX.",
        "X..X",
        "X..X",
        ".XX.",
    ),
    'p': (
        "....",
        "XXX.",
        "X..X",
        "XXX.",
        "X...",
    ),
    'q': (
        "....",
        ".XXX",
        "X..X",
        ".XXX",
        "...X",
    ),
    'r': (
        "...",
        "X.X",
        "XX.",
        "X..",
        "X..",
    ),
    's': (
        "...",
        ".XX",
        "XX.",
        ".XX",
        "XX.",
    ),
    't': (
        ".X.",
        "XXX",
        ".X.",
        ".X.",
        ".XX",
    ),
    'u': (
        "....",
        "X..X",
        "X..X",
        "X..X",
        ".XXX",
    ),
    'v': (
        "...",
        "X.X",
        "X.X",
        "X.X",
        ".X.",
    ),
    'w': (
        ".....",
        "X...X",
        "X.X.X",
        "X.X.X",
        ".X.X.",
    ),
    'x': (
        "...",
        "X.X",
        ".X.",
        ".X.",
        "X.X",
    ),
    'y': (
        "....",
        "X..X",
        "X..X",
        ".XXX",
        "XXX.",
    ),
    'z': (
        "....",
        "XXXX",
        "..X.",
        ".X..",
        "XXXX",
    ),
    '0': (
        ".XXX.",
        "X..XX",
        "X.X.X",
        "XX..X",
        ".XXX.",
    ),
    '1': (
        ".X.",
        "XX.",
        ".X.",
        ".X.",
        "XXX",
    ),
    '2': (
        "XXX.",
        "...X",
        ".XX.",
        "X...",
        "XXXX",
    ),
    '3': (
        "XXX.",
        "...X",
        ".XX.",
        "...X",
        "XXX.",
    ),
    '4': (
        "X..X",
        "X..X",
        "XXXX",
        "...X",
        "...X",
    ),
    '5': (
        "XXXX",
        "X...",
        "XXX.",
        "...X",
        "XXX.",
    ),
    '6': (
        ".XXX",
        "X...",
        "XXX.",
        "X..X",
        ".XX.",
    ),
    '7': (
        "XXXX",
        "...X",
        "..X.",
        ".X..",
        ".X..",
    ),
    '8': (
        ".XX.",
        "X..X",
        ".XX.",
        "X..X",
        ".XX.",
    ),
    '9': (
        ".XX.",
        "X..X",
        ".XXX",
        "...X",
        "XXX.",
    ),
    ' ': (
        "..",
        "..",
        "..",
        "..",
        "..",
    ),
    '!': (
        "X",
        "X",
        "X",
        ".",
        "X",
    ),
    '"': (
        "X.X",
        "X.X",
        "...",
        "...",
        "...",
    ),
    '#': (
        ".X.X.",
        "XXXXX",
        ".X.X.",
        "XXXXX",
        ".X.X.",
    ),
    '$': (
        ".X.",
        "XXX",
        "XX.",
        ".XX",
        ".X.",
    ),
    '%': (
        "X...X",
        "...X.",
        "..X..",
        ".X...",
        "X...X",
    ),
    '&': (
        ".X..",
        "X.X.",
        ".X..",
        "X.X.",
        ".X.X",
    ),
    "'": (
        "X",
        "X",
        ".",
        ".",
        ".",
    ),
    '(': (
        ".X",
        "X.",
        "X.",
        "X.",
        ".X",
    ),
    ')': (
        "X.",
        ".X",
        ".X",
        ".X",
        "X.",
    ),
    '*': (
        "...",
        "X.X",
        ".X.",
        "X.X",
        "...",
    ),
    '+': (
        "...",
        ".X.",
        "XXX",
        ".X.",
        "...",
    ),
    ',': (
        "..",
        "..",
        "..",
        ".X",
        "X.",
    ),
    '-': (
        "...",
        "...",
        "XXX",
        "...",
        "...",
    ),
    '.': (
        ".",
        ".",
        ".",
        ".",
        "X",
    ),
    '/': (
        "..X",
        "..X",
        ".X.",
        "X..",
        "X..",
    ),
    ':': (
        ".",
        "X",
        ".",
        "X",
        ".",
    ),
    ';': (
        "..",
        ".X",
        "..",
        ".X",
        "X.",
    ),
    '<': (
        "..X",
        ".X.",
        "X..",
        ".X.",
        "..X",
    ),
    '=': (
        "...",
        "XXX",
        "...",
        "XXX",
        "...",
    ),
    '>': (
        "X..",
        ".X.",
        "..X",
        ".X.",
        "X..",
    ),
    '?': (
        "XXX.",
        "...X",
        ".XX.",
        "....",
        ".X..",
    ),
    '@': (
        ".XXX.",
        "X...X",
        "X.XXX",
        "X.X..",
        ".XXX.",
    ),
    '[': (
        "XX",
        "X.",
        "X.",
        "X.",
        "XX",
    ),
    '\\': (
        "X..",
        "X..",
        ".X.",
        "..X",
        "..X",
    ),
    ']': (
        "XX",
        ".X",
        ".X",
        ".X",
        "XX",
    ),
    '^': (
        ".X.",
        "X.X",
        "...",
        "...",
        "...",
    ),
    '_': (
        "...",
        "...",
        "...",
        "...",
        "XXX",
    ),
    '`': (
        "X.",
        ".X",
        "..",
        "..",
        "..",
    ),
    '{': (
        ".XX",
        ".X.",
        "X..",
        ".X.",
        ".XX",
    ),
    '|': (
        "X",
        "X",
        "X",
        "X",
        "X",
    ),
    '}': (
        "XX.",
        ".X.",
        "..X",
        ".X.",
        "XX.",
    ),
    '~': (
        "....",
        "....",
        ".X.X",
        "X.X.",
        "....",
    ),
    '\x7f': (
        "..X..",
        ".XXX.",
        "XX.XX",
        ".XXX.",
        "..X..",
    ),
}
WIDTH = {ch: len(rows[0]) for ch, rows in RASTER.items()}


def text_width(text):
    """Width of the ink boxes with one pixel between consecutive glyphs."""
    return sum(WIDTH[ch] for ch in text) + max(0,len(text)-1)


def draw_text(image, x, y, text, colour):
    """Draw at the top left of the five-pixel glyphs without clearing the paper."""
    pen = ImageDraw.Draw(image)
    for ch in text:
        for dy, row in enumerate(RASTER[ch]):
            for dx, pixel in enumerate(row):
                if pixel == 'X':
                    pen.point((x+dx,y+dy),fill=colour)
        x += WIDTH[ch]+1


def binaries():
    font = bytearray()
    widths = bytearray()
    for code in range(32,128):
        ch = chr(code)
        rows = RASTER[ch]
        w = WIDTH[ch]
        assert len(rows)==5 and all(len(row)==w for row in rows)
        assert ch==' ' or (any(row[0]=='X' for row in rows) and any(row[-1]=='X' for row in rows))
        font.extend([0, *(int(row.translate(str.maketrans(".X","01")),2) << (8-w) for row in rows), 0, 0])
        widths.append(w)
    return bytes(font), bytes(widths)


def specimen():
    palette = [(0,0,0),(0,0,255),(255,0,0),(255,0,255),
               (0,255,0),(0,255,255),(255,255,0),(255,255,255)]
    image = Image.new("P",(256,192))
    image.putpalette([v for colour in palette for v in colour])
    pen = ImageDraw.Draw(image)

    def enlarged(x,y,text,colour,scale=2):
        layer = Image.new("1",(text_width(text),5))
        draw_text(layer,0,0,text,1)
        mask = layer.resize((layer.width*scale,5*scale),Image.Resampling.NEAREST)
        image.paste(colour,(x,y,x+mask.width,y+mask.height),mask)

    def centered(y,text,colour):
        draw_text(image,(256-text_width(text))//2,y,text,colour)

    enlarged(8,7,"VAULT MICRO",7,3)
    draw_text(image,203,8,"5 PX",5)
    draw_text(image,203,17,"ASCII 96",5)
    pen.line((8,27,247,27),fill=3)

    enlarged(8,34,"ABCDEFGHIJKLM",7)
    enlarged(8,46,"NOPQRSTUVWXYZ",7)
    enlarged(8,64,"abcdefghijklm",5)
    enlarged(8,76,"nopqrstuvwxyz",5)
    enlarged(168,40,"Aa",6,7)
    draw_text(image,168,80,"7x DETAIL",6)

    enlarged(8,96,"0123456789",7)
    enlarged(140,96,"O0Q 1Il 5S",6)
    left=''.join(chr(k) for k in range(32,48))
    right=''.join(chr(k) for k in (*range(58,65),*range(91,97),*range(123,128)))
    draw_text(image,8,116,left,7)
    draw_text(image,108,116,right,7)
    pen.line((8,128,247,128),fill=3)

    draw_text(image,8,138,"Created by Evgeny Varnakov '26",5)
    draw_text(image,8,148,"http://varnakov.ru",5)
    pen.polygon([(42,162),(213,162),(207,172),(36,172)],fill=6)
    centered(165,"SPACE TO START",0)
    centered(182,"QAOP  MOVE   /   SPACE  FIRE",7)
    return image


def spectrum_bytes(image):
    bits = bytearray(6144)
    attr = bytearray(768)
    for cy in range(24):
        for cx in range(32):
            tile=image.crop((8*cx,8*cy,8*cx+8,8*cy+8))
            colours=sorted(value for _,value in tile.getcolors())
            assert len(colours)<=2,(cx,cy,colours)
            paper,ink=colours[0],colours[-1]
            attr[32*cy+cx]=64+8*paper+ink
            for r in range(8):
                y=8*cy+r
                pos=(y&192)*32+(y&7)*256+(y&56)*4+cx
                bits[pos]=sum((tile.getpixel((x,r))!=paper) << (7-x) for x in range(8))
    return bytes(bits+attr)


if __name__ == "__main__":
    font,widths=binaries()
    (OUT/"font.bin").write_bytes(font)
    (OUT/"widths.bin").write_bytes(widths)
    image=specimen()
    (OUT/"type-specimen.scr").write_bytes(spectrum_bytes(image))
    image.resize((768,576),Image.Resampling.NEAREST).save(OUT/"type-specimen.png")

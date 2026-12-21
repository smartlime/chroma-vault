"""Render the standalone Spectrum menu. Run with Python 3 and Pillow."""

from math import cos, sin, tau
from struct import pack
from pathlib import Path
import sys

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
sys.path.insert(0, str(PROJECT))
sys.dont_write_bytecode = True
from art import BLACK, BLUE, CYAN, GOLD, PINK, WHITE, encode, lettering
from build import pack_asset


sys.path.insert(0,str(HERE.parent/"type"))
from make_type import binaries, draw_text, text_width


def glyphs(image, font, x, y, string, colour):
    assert 0 <= x and x+text_width(string) <= 256
    draw_text(image,x,y+1,string,colour)


def centered(image, font, x, y, width, string, colour):
    glyphs(image,font,x+(width-text_width(string))//2,y,string,colour)


def masthead(image, pen):
    # Reuse the game's bevel-cut wordmark. Its three chrome bands meet on
    # attribute boundaries, preserving a hard scanline through the letters.
    mask = lettering("CHROMA", 5, 3, 144, 20)
    for y in range(3, 24):
        colour = (WHITE, CYAN, PINK)[y // 8]
        if y != 15:
            image.paste(colour, (0, y, 152, y+1), mask.crop((0, y, 152, y+1)))
    mask = lettering("VAULT", 47, 28, 100, 19)
    image.paste(GOLD, mask=mask)
    for n, colour in enumerate((BLUE, PINK, CYAN, WHITE)):
        x = 8 + n*8
        pen.polygon([(x,43),(x+1,37),(x+7,32),(x+6,38)], fill=colour)

    # Draw the aperture as one-bit geometry. Each cell has a single
    # assigned phosphor, including the light rays behind the eye.
    iris = Image.new("1", image.size)
    draw = ImageDraw.Draw(iris)
    cx, cy = 203, 26
    for n in range(54):
        angle = tau*n/54
        sx, sy = cos(angle), sin(angle)
        reach = 4+n%4
        draw.line((cx+round(41*sx), cy+round(20*sy),
                   cx+round((41+reach)*sx), cy+round((20+reach)*sy)), fill=1)
    for k in range(4):
        draw.arc((155, 1, 251, 51), 12+k*90, 67+k*90, fill=1)
    eye = [(154,26),(165,19),(181,13),(195,10),(210,10),(225,13),
           (240,20),(252,26),(240,32),(224,39),(209,42),(194,42),
           (180,39),(165,33)]
    draw.polygon(eye, fill=1)
    draw.line(eye+[eye[0]], fill=0, width=2)
    for sign in (-1, 1):
        for i in range(4):
            x = cx + sign*(28+4*i)
            draw.line((x,cy+4,x+sign*7,cy), fill=0)
    for radius, ink in ((18,0),(15,1),(12,0),(7,1)):
        draw.ellipse((cx-radius,cy-radius,cx+radius,cy+radius),fill=ink)
    for i in range(18):
        a = tau*i/18
        draw.line((cx+round(cos(a)*8),cy+round(sin(a)*8),
                   cx+round(cos(a)*11),cy+round(sin(a)*11)), fill=1)
    draw.polygon([(203,18),(206,26),(203,34),(200,26)], fill=0)
    draw.rectangle((195,17,198,19), fill=1)
    for v in range(7):
        for u in range(19,32):
            x, y = u*8, v*8
            dx, dy = abs(x+4-cx), abs(y+4-cy)
            distance = dx*dx+dy*dy
            if distance < 145:
                ink = PINK
            elif distance < 345:
                ink = CYAN
            elif dy+dx*.32 < 23:
                ink = GOLD
            else:
                ink = PINK if (v+u)%3 else BLUE
            box = x,y,x+8,y+8
            image.paste(ink, box, iris.crop(box))



def keycap(image, pen, font, x, y, label, direction):
    # Arrow and letter share one ink on the same cap, so simultaneous
    # directions could be highlighted by changing attributes alone.
    outline = [(x+2,y),(x+29,y),(x+31,y+2),(x+31,y+20),
               (x+29,y+22),(x+2,y+22),(x,y+20),(x,y+2)]
    pen.polygon(outline, outline=CYAN)
    centered(image, font, x+8, y+8, 16, label, CYAN)
    ax, ay = x+4, y+11
    dx, dy = direction
    end = ax+dx*3, ay+dy*3
    pen.line((ax-dx*2,ay-dy*2,*end), fill=CYAN)
    for side in (-1,1):
        pen.line((*end, ax+dx+side*dy*2, ay+dy+side*dx*2), fill=CYAN)


TICKER = "Created by Evgeny Varnakov '26  /  http://varnakov.ru  /  Telegram: @varnakov_ru  /  "
SCHEMES = ("KEYS", "KEMPSTON", "CURSOR", "SINCLAIR 1", "SINCLAIR 2")
# Up, left, down, right, fire.
BINDINGS = (("Q","O","A","P","SPACE"), None, ("7","5","6","8","0 / SPACE"),
            ("9","6","8","7","0"), ("4","1","3","2","5"))


def joystick(pen):
    # A ball-top stick on a low, chamfered plinth, rendered like a manual
    # illustration. The socket and direction ticks share a single colour.
    pen.polygon([(159,104),(169,99),(214,99),(224,104),(224,112),
                 (216,116),(166,116),(159,112)], outline=CYAN)
    pen.line([(159,105),(167,109),(215,109),(224,105)], fill=CYAN)
    pen.ellipse((174,99,196,105), outline=CYAN)
    pen.polygon([(181,101),(194,78),(198,81),(187,102)],fill=CYAN)
    pen.ellipse((190,69,205,84), fill=CYAN)
    pen.line((193,75,196,72), fill=BLACK)
    pen.ellipse((205,101,214,105), fill=CYAN)
    for dx in (0,5,10):
        pen.line((169+dx,112,171+dx,112),fill=CYAN)


def compose(font, mode=0):
    assert font == binaries()[0], "Regenerate the machine font before rendering the menu."
    image = Image.new("P", (256, 192), BLACK)
    pen = ImageDraw.Draw(image)
    masthead(image, pen)
    glyphs(image, font, 8, 59, "CONTROLS", CYAN)
    glyphs(image, font, 136, 59, "CAPS + MOVE" if mode == 2 else "MOVE", CYAN)
    pen.line((131,73,131,148), fill=BLUE)

    for n, label in enumerate(SCHEMES):
        y = 72+16*n
        selected = n == mode
        if selected:
            pen.polygon([(4,y),(115,y),(123,y+7),(115,y+15),(4,y+15)],fill=GOLD)
        else:
            pen.rectangle((5,y+2,19,y+13), outline=CYAN)
        centered(image,font,5,y+4,15,str(n+1),BLACK if selected else CYAN)
        glyphs(image,font,30,y+4,label,BLACK if selected else WHITE)

    if mode == 1:
        joystick(pen)
        fire = "BUTTON"
    else:
        up, left, down, right, fire = BINDINGS[mode]
        keycap(image,pen,font,176,72,up,(0,-1))
        keycap(image,pen,font,136,96,left,(-1,0))
        keycap(image,pen,font,176,96,down,(0,1))
        keycap(image,pen,font,216,96,right,(1,0))
    glyphs(image,font,136,128,"FIRE",CYAN)
    pen.rounded_rectangle((183,122,246,141), radius=3, outline=WHITE)
    centered(image,font,192,128,40,fire,WHITE)

    pen.rectangle((8,157,22,171), outline=CYAN)
    centered(image,font,8,161,15,"R",CYAN)
    glyphs(image,font,28,161,"REMAP",WHITE)
    pen.polygon([(91,157),(244,157),(248,161),(248,168),(244,172),(91,172)],
                fill=CYAN)
    centered(image,font,91,161,158,"SPACE/FIRE START",BLACK)
    columns = ticker_columns()
    for x in range(240):
        for y in range(8):
            if columns[x%len(columns)] & (1<<y):
                image.putpixel((8+x,184+y),CYAN)
    return image


def make_scr(font, mode=0):
    image = compose(font,mode)
    for row in range(24):
        for col in range(32):
            cell = image.crop((col*8,row*8,col*8+8,row*8+8))
            assert len(cell.getcolors()) <= 2, (mode,row,col)
    data = bytearray(encode(image))
    # Stable attributes for the hardware scroller and redefinable key slots.
    data[6144+23*32+1:6144+23*32+31] = bytes([0x05])*30
    if mode == 0:
        for row,col in ((10,23),(13,18),(13,23),(13,28)):
            data[6144+row*32+col:6144+row*32+col+2]=bytes([0x45])*2
        data[6144+16*32+24:6144+16*32+29]=bytes([0x47])*5
    return bytes(data)



def ticker_columns():
    strip = Image.new("1",(text_width(TICKER)+1,8))
    draw_text(strip,0,1,TICKER,1)
    return bytes(sum(bool(strip.getpixel((x,y))) << y for y in range(8))
                 for x in range(strip.width))


def differences(base, variant):
    # Store changed spans in screen memory order. Short unchanged gaps
    # cost fewer bytes than a new address and length.
    spans = bytearray()
    diffs = [i for i in range(len(base)) if base[i]!=variant[i]]
    i = 0
    while i < len(diffs):
        start = end = diffs[i]
        i += 1
        while i<len(diffs) and diffs[i]-end<=4 and diffs[i]-start<255:
            end = diffs[i]
            i += 1
        spans.append(end-start+1)
        spans.extend(pack("<H",0x6400+start))
        spans.extend(variant[start:end+1])
    spans.append(0)
    assert len(spans)<=0x700, "Menu change list overlaps the back screen."
    return bytes(spans)


def make_pack(font):
    variants = [make_scr(font,n) for n in range(5)]
    blocks = [pack_asset(variants[0])]
    blocks.extend(pack_asset(differences(variants[0],v)) for v in variants[1:])
    offsets, cursor = [], 16
    for block in blocks:
        offsets.append(cursor)
        cursor += len(block)
    ticker = ticker_columns()
    offsets.extend((cursor,cursor+len(ticker),cursor+240%len(ticker)))
    return pack("<8H",*offsets)+b"".join(blocks)+ticker


def decode(scr):
    # The preview comes from the machine bytes: exactly one ink/paper pair
    # and one shared BRIGHT bit per 8x8, in the Spectrum's actual line order.
    result = Image.new("RGB", (256, 192))
    for y in range(192):
        start = (y & 192)*32 + (y & 7)*256 + (y & 56)*4
        for col in range(32):
            attr = scr[6144 + (y//8)*32 + col]
            level = 255 if attr & 64 else 192
            ink, paper = attr & 7, (attr >> 3) & 7
            for b in range(8):
                idx = ink if scr[start+col] & (128 >> b) else paper
                rgb = tuple(level if idx & mask else 0 for mask in (2, 4, 1))
                result.putpixel((8*col+b, y), rgb)
    return result


if __name__ == "__main__":
    font = (HERE.parent / "type" / "font.bin").read_bytes()
    assert len(font) == 768
    data = make_scr(font)
    assert len(data) == 6912
    (HERE / "menu.scr").write_bytes(data)
    (HERE / "menu.pack").write_bytes(make_pack(font))
    decode(data).resize((768, 576), Image.Resampling.NEAREST).save(HERE / "menu.png")

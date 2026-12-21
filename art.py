"""Draw the CHROMA VAULT title and machine tiles. Regenerating needs Pillow."""
from asset_pack import pack_asset
from math import cos, sin, tau, pi
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw
from design.type.make_type import draw_text, text_width

ART = Path(__file__).resolve().parent / "art"
BLACK, BLUE, RED, PINK, GREEN, CYAN, GOLD, WHITE = range(8)
# The index of each RGB triple matches the ULA's GRB bit order.
PALETTE = [(0,0,0), (0,0,255), (255,0,0), (255,0,255), (0,255,0),
           (0,255,255), (255,255,0), (255,255,255)]

# Straight-sided capitals with bevelled counters. Coordinates are normalized
# so the same lettering can be cut at different sizes into the title plate.
GLYPHS = {
    'C': [[(4,0),(17,0),(21,4),(21,9),(15,9),(15,6),(7,6),(6,7),(6,20),(7,21),(15,21),(15,18),(21,18),(21,23),(17,27),(4,27),(0,23),(0,4)]],
    'H': [[(0,0),(6,0),(6,10),(15,10),(15,0),(21,0),(21,27),(15,27),(15,16),(6,16),(6,27),(0,27)]],
    'R': [[(0,0),(17,0),(21,4),(21,12),(17,16),(22,27),(15,27),(10,17),(6,17),(6,27),(0,27)],[(6,6),(14,6),(15,7),(15,10),(14,11),(6,11)]],
    'O': [[(4,0),(17,0),(21,4),(21,23),(17,27),(4,27),(0,23),(0,4)],[(7,6),(14,6),(15,7),(15,20),(14,21),(7,21),(6,20),(6,7)]],
    'M': [[(0,0),(6,0),(11,10),(16,0),(22,0),(22,27),(16,27),(16,13),(11,21),(6,13),(6,27),(0,27)]],
    'A': [[(5,0),(16,0),(21,6),(21,27),(15,27),(15,18),(6,18),(6,27),(0,27),(0,6)],[(8,6),(13,6),(15,9),(15,12),(6,12),(6,9)]],
    'V': [[(0,0),(6,0),(11,19),(16,0),(22,0),(15,27),(7,27)]],
    'U': [[(0,0),(6,0),(6,20),(7,21),(14,21),(15,20),(15,0),(21,0),(21,23),(17,27),(4,27),(0,23)]],
    'L': [[(0,0),(6,0),(6,21),(20,21),(20,27),(0,27)]],
    'T': [[(0,0),(21,0),(21,6),(14,6),(14,27),(7,27),(7,6),(0,6)]],
}

def lettering(word, x, y, width, height):
    mask = Image.new("1", (256,192))
    pen = ImageDraw.Draw(mask)
    advance = 25
    span = len(word)*advance - 3 + 6
    for i, char in enumerate(word):
        for j, shape in enumerate(GLYPHS[char]):
            points = [(round(x+(i*advance+px+(27-py)*0.22)*width/span),
                       round(y+py*height/27)) for px,py in shape]
            pen.polygon(points, fill=1 if j == 0 else 0)
    return mask

def skyline(d, rng):
    for x in range(0,256,2):
        top = rng.randrange(102,136)
        if x % 8:
            top += 8
        d.line((x,top,x,151),fill=BLUE)
        for y in range(top+2,148,4):
            if rng.randrange(4)==0:
                d.point((x,y),fill=CYAN)
    for x in range(0,256,3):
        y = rng.randrange(136,153)
        d.line((x,y,x,154),fill=BLACK)
        if x % 4:
            d.point((x,y),fill=PINK)
    # Oblique vanishing grid runs under both foreground subjects.
    for x in range(-130,410,15):
        d.line((177,121,x,161),fill=BLUE)
    for y in (138,144,153,161):
        d.line((0,y,255,y),fill=BLUE)

def portal(d):
    cx, cy = 186, 98
    for i in range(84):
        a = i*tau/84
        r = 51 + (i*37%16)
        d.line((cx+int(cos(a)*r),cy+int(sin(a)*r*.77),
                cx+int(cos(a)*(r+9)),cy+int(sin(a)*(r+9)*.77)),
               fill=(BLUE,PINK,BLUE,CYAN)[i%4])
    for n,r in enumerate((58,54,51,48,44)):
        bounds=(cx-r,cy-r*.74,cx+r,cy+r*.74)
        for k in range(4):
            start=k*90+n*13
            d.arc(bounds,start,start+64,fill=(PINK,BLUE,CYAN,BLUE,PINK)[n])
    # Angular engraved frame with circuit traces running out of the lid.
    top = [(128,100),(145,87),(159,81),(174,78),(192,77),(210,81),(230,91),(242,98)]
    bottom = [(228,106),(209,118),(192,122),(176,122),(157,117),(140,109)]
    d.polygon(top+bottom,fill=BLACK,outline=PINK)
    d.line([(130,97),(151,80),(175,73),(197,73),(217,79),(241,95)],fill=CYAN,width=2)
    d.line([(132,103),(153,118),(180,126),(201,124),(220,116),(243,100)],fill=PINK,width=2)
    d.polygon([(139,99),(155,90),(173,84),(193,83),(211,88),(234,98),
               (210,111),(193,117),(174,116),(154,109)],fill=GOLD)
    for x,y in [(146,99),(150,97),(153,102),(158,92),(215,99),(220,95),(220,103),(226,98)]:
        d.line((x,y,x+3,y),fill=BLACK)
    d.ellipse((164,80,208,119),fill=BLACK)
    d.ellipse((167,81,205,118),fill=CYAN)
    d.ellipse((170,83,202,116),fill=BLACK)
    for i in range(36):
        a=i*tau/36
        d.line((186+int(cos(a)*12),99+int(sin(a)*12),
                186+int(cos(a)*16),99+int(sin(a)*16)),fill=PINK if i%3 else WHITE)
    d.ellipse((176,89,196,109),fill=PINK)
    d.polygon([(186,88),(191,99),(185,111),(181,100)],fill=BLACK)
    d.rectangle((176,87,180,90),fill=WHITE)
    d.point((197,106),fill=WHITE)

def portrait(d):
    # The receiver wears a split visor, a large side transducer and a collar
    # coupled to four thick cables. Silhouettes remain solid after ULA encoding.
    shape=lambda pts,c: d.polygon(pts,fill=c)
    stroke=lambda pts,c,w=1: d.line(pts,fill=c,width=w)
    # Antennas and shoulder cable loop.
    for dx in (0,5):
        stroke([(74+dx,95),(70+dx,77),(58+dx,63),(55+dx,47)],BLACK,4)
        stroke([(74+dx,95),(70+dx,77),(58+dx,63),(55+dx,47)],CYAN)
    d.rectangle((52,44,58,48),fill=PINK)
    for j in range(4):
        box=(18-j*3,104-j*2,76+j,154+j)
        d.arc(box,70,287,fill=BLACK,width=4)
        d.arc(box,70,287,fill=(PINK,CYAN,PINK,BLUE)[j],width=1)
    # Coat.
    shape([(0,166),(8,151),(30,139),(47,133),(55,124),(78,121),(98,130),(117,139),(138,159),(143,165)],BLACK)
    shape([(0,164),(12,151),(45,137),(49,140),(22,154),(16,164)],PINK)
    shape([(21,163),(31,153),(48,145),(45,152),(37,164)],BLUE)
    shape([(33,146),(49,129),(68,119),(99,129),(115,144),(95,139),(73,159)],CYAN)
    shape([(44,143),(61,131),(70,130),(88,136),(73,151)],BLUE)
    shape([(93,141),(106,142),(125,156),(132,164),(119,164),(109,154)],PINK)
    stroke([(60,161),(74,151),(87,153),(101,141),(111,144)],CYAN)
    for k in range(4):
        stroke([(27+k*5,163),(36+k*5,153)],CYAN)
        stroke([(91+k*4,160),(98+k*4,153)],PINK)
    # Asymmetric shell with faceted highlights.
    shell=[(49,113),(44,95),(47,75),(57,59),(73,52),(91,51),
           (108,57),(120,72),(123,87),(119,101),(111,110),
           (109,121),(95,137),(78,134),(65,126)]
    shape(shell,BLACK)
    stroke(shell+[shell[0]],CYAN,2)
    shape([(48,86),(51,72),(63,60),(77,55),(93,55),(103,59),(81,60),(65,65)],CYAN)
    shape([(49,91),(56,74),(66,66),(79,62),(93,61),(82,64),(70,71),(61,86)],BLUE)
    shape([(69,78),(79,66),(94,60),(104,62),(112,69),(90,68)],PINK)
    stroke([(73,77),(85,68),(104,65)],WHITE)
    # Sloped brow and optical display.
    shape([(63,88),(79,79),(101,71),(117,71),(121,78),(119,86),(104,92),(81,103),(68,104)],CYAN)
    shape([(67,90),(80,83),(103,76),(118,74),(117,81),(102,86),(79,98),(69,99)],BLACK)
    stroke([(73,92),(88,84),(105,80),(114,78)],GOLD,3)
    stroke([(99,84),(108,81),(113,81)],PINK)
    for t in (0,4,8):
        stroke([(78+t,92),(82+t,86)],BLACK)
    # Respirator and joint in front of the ear cup.
    shape([(84,102),(105,91),(117,88),(114,99),(105,108),(104,120),(94,131),(80,128)],BLUE)
    shape([(93,105),(106,97),(116,91),(114,98),(106,107),(105,118),(101,123)],CYAN)
    shape([(80,107),(93,99),(99,102),(98,113),(91,122),(79,118)],BLACK)
    stroke([(80,107),(91,100),(99,101)],PINK,2)
    for j in range(3):
        stroke([(84+j*4,111),(89+j*4,106)],PINK)
    stroke([(79,122),(90,126),(96,123)],CYAN,2)
    # Annular side transducer, studs and comms boom.
    d.ellipse((38,83,72,118),fill=BLACK,outline=CYAN,width=2)
    d.ellipse((42,86,69,115),fill=PINK)
    d.ellipse((46,90,66,111),fill=BLACK)
    d.ellipse((50,93,62,107),fill=BLUE,outline=CYAN)
    d.line((53,103,59,96),fill=WHITE,width=2)
    for j in range(5):
        stroke([(42+j,111+j//2),(44+j,109+j//2)],BLACK)
    stroke([(58,113),(67,124),(81,129),(93,129)],BLACK,4)
    stroke([(58,113),(67,124),(81,129),(93,129)],PINK,2)
    d.rectangle((91,127,97,129),fill=WHITE)

def render_title():
    image=Image.new("P",(256,192),BLACK)
    d=ImageDraw.Draw(image)
    rng=Random(708)
    for _ in range(245):
        x,y=rng.randrange(256),rng.randrange(40,151)
        d.point((x,y),fill=rng.choice((BLUE,BLUE,PINK,CYAN)))
    for x,y in [(16,58),(145,69),(246,58),(27,96),(234,128),(136,115)]:
        d.line((x-2,y,x+2,y),fill=CYAN)
        d.line((x,y-2,x,y+2),fill=CYAN)
    skyline(d,rng)
    portal(d)
    portrait(d)
    # Chrome bands begin exactly at ULA attribute row boundaries.
    headline=lettering("CHROMA",3,2,247,32)
    image.paste(CYAN,mask=headline)
    for y in range(2,35):
        ink=(WHITE,CYAN,PINK,PINK,BLUE)[y//8]
        if y in (16,30):
            ink=BLACK
        for x in range(256):
            if headline.getpixel((x,y)):
                image.putpixel((x,y),ink)
    sub=lettering("VAULT",116,41,134,19)
    d.polygon([(116,39),(255,39),(255,63),(109,63)],fill=BLACK)
    image.paste(GOLD,mask=sub)
    # A thin engineering-rule motif leads into the second line.
    for x in range(4,101,5):
        d.line((x,41,x+7,36),fill=PINK if x<54 else BLUE)
    d.line((1,163,254,163),fill=PINK)
    d.rectangle((0,164,255,191),fill=BLACK)
    d.polygon([(42,168),(213,168),(207,178),(36,178)],fill=GOLD)
    for x in (11,18,25,218,225,232):
        d.polygon([(x+5,168),(x+8,168),(x+2,178),(x-1,178)],
                  fill=CYAN if x<36 else PINK)
    for caption,y,ink in [("FIRE TO START",171,BLACK),
                          ("SPACE: QAOP    /    ENTER: CONTROLS",184,WHITE)]:
        draw_text(image,(256-text_width(caption))//2,y,caption,ink)
    return image

def encode(screen):
    bits = bytearray(6144)
    attrs = bytearray(768)
    # Use the dominant nonblack pixel as ink. Black stays paper wherever a
    # cell includes an outline; solid two-colour tiles use both colour slots.
    for row in range(24):
        for col in range(32):
            src=screen.crop((col*8,row*8,col*8+8,row*8+8))
            counts=dict((index,count) for count,index in src.getcolors())
            ranked=sorted(counts,key=counts.get,reverse=True)
            if BLACK in counts or len(ranked)==1:
                paper=BLACK
                ink=next((v for v in ranked if v!=BLACK),WHITE)
            else:
                paper=ranked[1]
                ink=ranked[0]
            attrs[row*32+col]=64+8*paper+ink
            for y in range(8):
                out=0
                for x in range(8):
                    out=(out<<1) | (src.getpixel((x,y))!=paper)
                py=row*8+y
                bits[(py&192)*32+(py&7)*256+(py&56)*4+col]=out
    return bytes(bits+attrs)

def bitmap(*rows):
    if len(rows) != 8 or any(len(row) != 8 or set(row) - set(".X") for row in rows):
        raise ValueError(f"Expected an 8x8 sprite: {rows}")
    return bytes(int(row.translate(str.maketrans(".X", "01")), 2) for row in rows)


TILES = (
    bitmap(  # 00 floor dot
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
        ".......X",
    ),
    bitmap(  # 01 floor glint
        "........",
        "........",
        "........",
        "...X....",
        "........",
        "........",
        "........",
        "........",
    ),
    bitmap(  # 02 floor trace
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
        "..XX....",
        "..X.....",
    ),
    bitmap(  # 03 floor star
        "........",
        "........",
        "........",
        "........",
        "........",
        ".....X..",
        "........",
        "........",
    ),
    bitmap(  # 04 metal
        "XXXXXXXX",
        "X......X",
        "X.XXXX.X",
        "X.X..X.X",
        "X.X..X.X",
        "X.XXXX.X",
        "X......X",
        "XXXXXXXX",
    ),
    bitmap(  # 05 coil
        "XXXXXXXX",
        "X......X",
        "X.XX.XXX",
        "X.X.XXX.",
        "X..XXX.X",
        "X.XXX.XX",
        "X......X",
        "XXXXXXXX",
    ),
    bitmap(  # 06 rail
        "XXXXXXXX",
        "........",
        "XXX.XXX.",
        "..X...X.",
        "XXX.XXX.",
        "........",
        "XXXXXXXX",
        ".X.X.X.X",
    ),
    bitmap(  # 07 panel
        "X.X.X.X.",
        "XXXXXXXX",
        "........",
        ".XXXXXX.",
        ".X....X.",
        ".X.XX.X.",
        ".X....X.",
        ".XXXXXX.",
    ),
    bitmap(  # 08 passage
        "........",
        "X......X",
        ".X....X.",
        "..X..X..",
        "..X..X..",
        ".X....X.",
        "X......X",
        "........",
    ),
    bitmap(  # 09 gate
        "XXXXXXXX",
        "X......X",
        "X..XX..X",
        "X.X..X.X",
        "X.XXXX.X",
        "X.XXXX.X",
        "X......X",
        "XXXXXXXX",
    ),
    bitmap(  # 10 key
        "..XXX...",
        ".X...X..",
        ".X...X..",
        "..XXX...",
        "...XX...",
        "...XXXX.",
        "...XX...",
        "...XXXX.",
    ),
    bitmap(  # 11 core
        "...XX...",
        "..XXXX..",
        ".XX..XX.",
        "XX.XX.XX",
        "XX.XX.XX",
        ".XX..XX.",
        "..XXXX..",
        "...XX...",
    ),
    bitmap(  # 12 runner 1
        "...XXX..",
        "..XXXXX.",
        ".XX.XXXX",
        "..XXXX..",
        ".X.XX.X.",
        "..XXXX..",
        "..X..X..",
        ".XX..XX.",
    ),
    bitmap(  # 13 runner 2
        "...XXX..",
        "..XXXXX.",
        ".XX.XXXX",
        "..XXXX..",
        ".XXXX.X.",
        "..XXXX..",
        "..XX..X.",
        ".X...XX.",
    ),
    bitmap(  # 14 drone 1
        "X......X",
        ".X....X.",
        ".XXXXXX.",
        "X.XXXX.X",
        "XXXXXXXX",
        ".XX..XX.",
        "..X..X..",
        ".X....X.",
    ),
    bitmap(  # 15 drone 2
        "..X..X..",
        ".X....X.",
        ".XXXXXX.",
        "XX.XX.XX",
        "XXXXXXXX",
        ".XX..XX.",
        ".X....X.",
        "X......X",
    ),
    bitmap(  # 16 guard 1
        ".X.XX.X.",
        ".XXXXXX.",
        "XX.XX.XX",
        "XXXXXXXX",
        "..XXXX..",
        ".XXXXXX.",
        ".X.XX.X.",
        "XX....XX",
    ),
    bitmap(  # 17 guard 2
        ".X.XX.X.",
        ".XXXXXX.",
        "XX.XX.XX",
        "XXXXXXXX",
        "..XXXX..",
        ".XXXXXX.",
        ".XX.XX..",
        "..XX.XX.",
    ),
    bitmap(  # 18 wraith 1
        "...XX...",
        "..XXXX..",
        ".XXXXXX.",
        "XX.XX.XX",
        "XXXXXXXX",
        ".XX..XX.",
        ".XXXXXX.",
        "X......X",
    ),
    bitmap(  # 19 wraith 2
        "...XX...",
        "..XXXX..",
        ".XXXXXX.",
        "XX.XX.XX",
        "XXXXXXXX",
        ".XX..XX.",
        "XX.XX.XX",
        "..X..X..",
    ),
    bitmap(  # 20 burst 1
        "........",
        "........",
        "....X...",
        "...XXX..",
        "..XXX...",
        "...X....",
        "........",
        "........",
    ),
    bitmap(  # 21 burst 2
        "........",
        "........",
        "..X..X..",
        "...XX...",
        "...XX...",
        "..X..X..",
        "........",
        "........",
    ),
    bitmap(  # 22 burst 3
        "........",
        ".X....X.",
        "..X..X..",
        "...XX...",
        "...XX...",
        "..X..X..",
        ".X....X.",
        "........",
    ),
    bitmap(  # 23 burst 4
        "X......X",
        "........",
        "..X..X..",
        "........",
        "........",
        "..X..X..",
        "........",
        "X......X",
    ),
    bitmap(  # 24 shot
        "........",
        "........",
        "...XX...",
        "..X..X..",
        "..X..X..",
        "...XX...",
        "........",
        "........",
    ),
    bitmap(  # 25 plasma
        "........",
        "....X...",
        "....X...",
        "..XX.XX.",
        "....X...",
        "....X...",
        "........",
        "........",
    ),
    bitmap(  # 26 switch
        "XXXXXXXX",
        "X......X",
        "X..XX..X",
        "X.XXXX.X",
        "X.XXXX.X",
        "X..XX..X",
        "X......X",
        "XXXXXXXX",
    ),
    bitmap(  # 27 corners
        ".X....X.",
        "X......X",
        "........",
        "........",
        "........",
        "........",
        "X......X",
        ".X....X.",
    ),
    bitmap(  # 28 grid
        "XXX.XXX.",
        ".X...X..",
        ".X...X..",
        "XXXXXXXX",
        ".X...X..",
        ".X...X..",
        "XXX.XXX.",
        "........",
    ),
    bitmap(  # 29 lens
        ".XXXXXX.",
        "XX....XX",
        "X..XX..X",
        "X.X..X.X",
        "X.X..X.X",
        "X..XX..X",
        "XX....XX",
        ".XXXXXX.",
    ),
    bitmap(  # 30 slash left
        "........",
        "X.......",
        "XX......",
        "XXX.....",
        ".XXX....",
        "..XXX...",
        "...XXX..",
        "....XXX.",
    ),
    bitmap(  # 31 slash right
        "........",
        ".......X",
        "......XX",
        ".....XXX",
        "....XXX.",
        "...XXX..",
        "..XXX...",
        ".XXX....",
    ),
    bitmap(  # 32 upper rail
        "........",
        "........",
        "XXXXXXXX",
        "X.X.X.X.",
        "........",
        "........",
        "........",
        "........",
    ),
    bitmap(  # 33 lower rail
        "........",
        "........",
        "........",
        "........",
        ".X.X.X.X",
        "XXXXXXXX",
        "........",
        "........",
    ),
    bitmap(  # 34 empty pip
        "........",
        "........",
        "..XXXX..",
        ".X....X.",
        ".X....X.",
        "..XXXX..",
        "........",
        "........",
    ),
    bitmap(  # 35 full pip
        "........",
        "........",
        "..XXXX..",
        ".XXXXXX.",
        ".XXXXXX.",
        "..XXXX..",
        "........",
        "........",
    ),
    bitmap(  # 36 blank
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
        "........",
    ),
    bitmap(  # 37 empty key slot
        "........",
        ".XX..XX.",
        ".X....X.",
        "........",
        "........",
        ".X....X.",
        ".XX..XX.",
        "........",
    ),
)


def dash(draw, start, end, on=3, period=7):
    x, y = start
    dx, dy = end[0]-x, end[1]-y
    steps = max(abs(dx), abs(dy), 1)
    for i in range(steps+1):
        if i % period < on:
            draw.point((round(x + dx*i/steps), round(y + dy*i/steps)), fill=1)


def scanner_scene(draw):
    # A surveillance lens floats above the densely wired roofscape.
    cx, cy = 97, 63
    for radius, ys, portions in (
        (53, 44, [(6, 73), (84, 146), (161, 225), (248, 337)]),
        (49, 41, [(20, 98), (122, 172), (195, 265), (289, 346)]),
        (45, 37, [(0, 360)]),
        (29, 24, [(0, 360)]),
        (26, 21, [(26, 142), (182, 291)]),
        (12, 10, [(0, 360)]),
    ):
        for start, end in portions:
            draw.arc((cx-radius, cy-ys, cx+radius, cy+ys), start, end, fill=1)
    for i in range(12):
        angle = i*tau/12
        draw.line([(cx+cos(angle)*44, cy+sin(angle)*36),
                   (cx+cos(angle+.36)*32, cy+sin(angle+.36)*26),
                   (cx+cos(angle+.49)*29, cy+sin(angle+.49)*23)], fill=1)
    for i in range(36):
        angle = i*tau/36
        if i%6 == 3:
            continue
        length = 4 if i%3==0 else 1
        draw.line((cx+cos(angle)*57,cy+sin(angle)*47,
                   cx+cos(angle)*(57+length),cy+sin(angle)*(47+length)),fill=1)
    dash(draw, (12,63), (182,63), 2,7)
    dash(draw, (97,5), (97,130), 1,4)
    for x,y,side in [(42,19,1),(151,20,-1),(42,106,1),(151,105,-1)]:
        draw.line((x,y,x+7*side,y),fill=1)
        draw.line((x,y,x,y+(4 if y<50 else -4)),fill=1)
    # Looms branch into traces on the right, with plated terminals.
    for j in range(5):
        y=33+j*7
        draw.line([(154,y),(172+j*3,y),(188+j*3,y-15),(228+j*2,y-15)],fill=1)
        draw.rectangle((227+j*2,y-16,230+j*2,y-14),outline=1)
    rng=Random(138)
    x=0
    while x<256:
        width=rng.randrange(6,16)
        top=rng.randrange(85,120)
        if x>157:
            top-=12
        draw.line([(x,132),(x,top+3),(x+3,top),(x+width-1,top),(x+width-1,132)],fill=1)
        if width>10:
            draw.line((x+4,top-5,x+4,top),fill=1)
        for floor in range(top+7,130,6):
            if rng.randrange(3):
                draw.line((x+2,floor,x+3+rng.randrange(3),floor),fill=1)
        x+=width+1
    for x in range(-130,420,32):
        dash(draw,(143,122),(x,149),2,5)
    for y in (134,140):
        dash(draw,(0,y),(255,y),6,9)


def wave_scene(draw):
    # Two opposed helical field coils around a three-channel spectrum scope.
    for cx,top,bottom,width in [(48,22,123,24),(206,15,113,19)]:
        for i in range(2):
            off=pi*i
            points=[]
            for y in range(top,bottom+1):
                a=(y-top)*tau/26+off
                points.append((round(cx+width*sin(a)),y))
            draw.line(points,fill=1)
        for y in range(top+2,bottom,6):
            offset=abs(round(width*sin((y-top)*tau/26)))
            if offset>5:
                dash(draw,(cx-offset+2,y),(cx+offset-2,y),1,4)
        for y in (top-3,bottom+3):
            draw.ellipse((cx-width-4,y-4,cx+width+4,y+4),outline=1)
            draw.line((cx-width-2,y+5,cx+width+2,y+5),fill=1)
        dash(draw,(cx,0),(cx,143),1,5)
    # The panels are cut on the corners like scopes built into the vault door.
    draw.line([(76,34),(81,29),(173,29),(179,35),(179,99),(173,105),(81,105),(76,100),(76,34)],fill=1)
    for y in (46,68,88):
        dash(draw,(79,y),(176,y),1,4)
    for x in range(86,177,12):
        dash(draw,(x,32),(x,102),1,8)
    for idx,baseline in enumerate((46,68,88)):
        points=[]
        for x in range(81,175):
            phase=(x-81)/10
            if idx==0:
                value=sin(phase*1.65)*sin(phase*.49)*10
            elif idx==1:
                value=max(0,1-abs(((x+2)%22)-10)/3)*-11 + (2 if x%22>15 else 0)
            else:
                value=5*(1 if x%23<10 else -1)
            points.append((x,round(baseline+value)))
        draw.line(points,fill=1)
    for side in (-1,1):
        for j in range(3):
            x=124+side*(4+j*9)
            draw.line([(x,27),(x,16-j*3),(x+side*9,8-j*2),(x+side*24,8-j*2)],fill=1)
            x=125+side*(j*5)
            draw.line([(x,108),(x,119+j*3),(x+side*13,132+j*3),(x+side*53,132+j*3)],fill=1)
    for x in (4,243):
        for y in range(18,122,8):
            w=5 if y%16==2 else 2
            draw.line((x,y,x+w,y),fill=1)


def mask_scene(draw):
    # A segmented, bilateral death mask suspended above a perspective lattice.
    cx=129
    def wings(points):
        for side in (-1,1):
            draw.line([(cx+x*side,y) for x,y in points],fill=1)
    wings([(0,17),(17,18),(33,23),(44,35),(50,53),(48,68),
           (42,76),(42,87),(35,90),(30,106),(16,116),(0,119)])
    wings([(1,23),(17,23),(30,27),(40,37),(43,46),(35,52)])
    wings([(3,50),(17,48),(28,43),(38,45),(34,55),(17,62),(8,60),(3,50)])
    wings([(9,52),(18,52),(29,47),(26,53),(18,57),(12,57),(9,52)])
    wings([(4,62),(2,66),(7,75),(12,77),(11,69),(5,63)])
    wings([(44,61),(38,64),(31,64),(24,68),(18,73),(15,82),(22,83),(31,77)])
    wings([(42,73),(36,78),(31,85),(25,87),(22,99),(13,107)])
    wings([(24,88),(16,87),(12,81),(6,84),(0,83)])
    wings([(0,97),(11,97),(16,92),(21,92)])
    wings([(0,103),(11,103),(17,98)])
    for distance in (4,10,16):
        wings([(distance,87),(distance-1,93)])
    wings([(0,112),(9,111),(17,108)])
    wings([(0,41),(5,37),(8,30),(17,26)])
    wings([(1,43),(10,39),(19,34)])
    for x,y in [(31,31),(38,37),(45,57),(36,70),(26,90)]:
        for side in (-1,1):
            draw.rectangle((cx+x*side-1,y-1,cx+x*side+1,y+1),outline=1)
    for r in (55,61):
        draw.arc((cx-r,10,cx+r,134),190,257,fill=1)
        draw.arc((cx-r,10,cx+r,134),283,348,fill=1)
    for i in range(9):
        x=4+i*8
        for side in (-1,1):
            dx=x if side==1 else 255-x
            y=58-abs(i-4)*6
            dash(draw,(dx,y),(dx,93+abs(i-3)*3),1,5)
    for side in (-1,1):
        for i in range(4):
            x=cx+side*(50+i*3)
            y=64+i*7
            draw.line([(x,y),(x+side*17,y),(x+side*26,y-10),(x+side*47,y-10)],fill=1)
    for x in range(-160,430,23):
        dash(draw,(129,114),(x,148),3,5)
    for y in (122,126,133,142):
        dash(draw,(0,y),(255,y),5,7)


def cell_bitmap(image):
    data = bytearray()
    for cy in range(18):
        for cx in range(32):
            for dy in range(8):
                data.append(sum(image.getpixel((cx*8+dx,cy*8+dy)) << (7-dx)
                                for dx in range(8)))
    return bytes(data)


def scenery():
    files = []
    for i, painter in enumerate((scanner_scene, wave_scene, mask_scene)):
        scene = Image.new("1", (256,144))
        painter(ImageDraw.Draw(scene))
        name = f"scenery{i}.bin"
        (ART/name).write_bytes(pack_asset(cell_bitmap(scene)))
        files.append(f'scenery_{i}: incbin "art/{name}"')
    (ART/"scenery.asm").write_text("\n".join(files)+"\n", encoding="ascii")


def credit_plate(pen):
    # The 3-pixel glyphs have a 6-pixel cap height and a shared baseline.
    letters = {
        'T': '722222', 'l': '622223', '_': '000007',
        'C': '344443', 'E': '744647', 'V': '555552', '2': '251247', '6': '344656',
        'a': '021353', 'b': '446556', 'd': '113553', 'e': '025743', 'g': '0035536',
        'h': '446555', 'k': '445655', 'n': '006555', 'o': '002552', 'p': '0065564',
        'r': '006544', 't': '272223', 'u': '005553', 'v': '005552', 'y': '0055536',
        "'": '220000', ':': '002020', '/': '112244', '.': '000002', ' ': '000000',
    }
    # Separate baselines by eight pixels to align the inks with ULA cells.
    plate = [(155,156),(159,152),(246,152),(251,157),
             (251,184),(247,188),(155,188)]
    pen.polygon(plate, fill=BLACK, outline=CYAN)
    pen.line((157,189,247,189,252,184,252,159), fill=BLUE)
    pen.line((235,156,244,156), fill=CYAN)
    pen.point((247,157), fill=CYAN)
    for y, line, ink in [(154, "Created by", CYAN),
                         (162, "Evgeny Varnakov '26", WHITE),
                         (170, "http://varnakov.ru", CYAN),
                         (178, "Telegram: @varnakov_ru", CYAN)]:
        x = 159
        for char in line:
            if char == '@':
                rows, width = (14,17,23,21,23,16,14), 5
            elif char == 'm':
                rows, width = (0,0,26,21,21,21), 5
            else:
                rows, width = map(int, letters[char]), 3
            for dy, row in enumerate(rows):
                for dx in range(width):
                    if row & (1 << (width-1-dx)):
                        pen.point((x+dx,y+dy),fill=ink)
            x += width+1


def loading_city(pen, rng):
    # Tapered towers on the sides leave the vanishing point visible.
    buildings = [
        (-9,39,22,78), (8,58,16,63), (20,70,19,49), (32,50,12,65),
        (44,66,21,56), (58,79,12,40), (70,74,10,46),
        (176,73,11,45), (186,67,13,51), (199,56,17,62),
        (212,63,12,57), (225,39,19,83), (240,54,23,71),
    ]
    for n,(x,y,w,h) in enumerate(buildings):
        side = 4 if x<128 else -4
        colour = (CYAN,BLUE,PINK,BLUE)[n%4]
        pen.polygon([(x,y+4),(x+w-5,y),(x+w,y+4),(x+w,y+h),
                     (x,y+h)],fill=BLACK,outline=colour)
        pen.line((x+w-5,y,x+w-5,y+h),fill=colour)
        pen.line((x+w//2,y-5,x+w//2,y+2),fill=colour)
        if n%3==0:
            pen.line((x+w//2+2,y-10,x+w//2+2,y+1),fill=CYAN)
        for floor in range(y+10,y+h-2,5):
            if n%3==1:
                pen.line((x+1,floor,x+w-5,floor-1),fill=colour)
            else:
                for window in range(x+2,x+w-5,4):
                    if rng.randrange(3):
                        pen.line((window,floor,window+1,floor),fill=colour)
        pen.line((x,y+h,x+side*2,y+h+4),fill=colour)


def loading_screen():
    image = Image.new("P",(256,192),BLACK)
    d = ImageDraw.Draw(image)
    rng = Random(966)
    for _ in range(310):
        x,y = rng.randrange(256),rng.randrange(27,123)
        d.point((x,y),fill=rng.choice([CYAN,BLUE,BLUE,PINK]))
    for x,y in [(15,34),(52,38),(161,32),(198,51),(245,32),(195,96)]:
        d.line((x-2,y,x+2,y),fill=CYAN)
        d.line((x,y-2,x,y+2),fill=CYAN)
    # A striped, broken solar disc is behind the physical gate.
    cx,cy,r = 129,65,41
    for y in range(cy-r,cy+r+1):
        radius = int((r*r-(y-cy)**2)**.5)
        if y < 46 or (y%8>1 and (y<70 or y%4<3)):
            colour = GOLD if y<48 else (PINK if y<80 else BLUE)
            d.line((cx-radius,y,cx+radius,y),fill=colour)
    for band in (46,50):
        d.arc((cx-band,cy-band,cx+band,cy+band),193,272,fill=BLUE)
        d.arc((cx-band,cy-band,cx+band,cy+band),285,342,fill=PINK)
    for n in range(24):
        a = n*tau/24
        d.line((cx+int(cos(a)*52),cy+int(sin(a)*52),
                cx+int(cos(a)*56),cy+int(sin(a)*56)),fill=CYAN if n%3==0 else BLUE)
    loading_city(d,rng)
    # Perspective paving: alternating lit edges and ribbed conduits.
    d.rectangle((0,120,255,191),fill=BLACK)
    for x in range(-280,540,24):
        d.line((128,109,x,162),fill=BLUE)
        d.line((x,162,128+round((x-128)*82/53),191),fill=BLUE)
    for y in (122,126,133,145,160,181):
        d.line((0,y,255,y),fill=BLUE)
    for side in (-1,1):
        for j in (0,3,7):
            start_x = 128+side*(4+j//3)
            mid_x = 128+side*(61+j)
            near_x = mid_x+round((mid_x-start_x)*29/48)
            d.line([(start_x,114),(mid_x,162),(near_x,191)],fill=PINK if j!=3 else CYAN)
    # A symmetrical gate with deep recessed triangular cornices.
    for side in (-1,1):
        def project(points):
            return [(128+side*x,y) for x,y in points]
        shape = [(3,37),(51,101),(55,119),(49,124),(23,120),(23,105),
                 (2,74),(2,65),(32,103),(37,105),(3,56)]
        d.polygon(project(shape),fill=BLACK,outline=CYAN)
        d.polygon(project([(4,39),(48,101),(42,102),(4,50)]),fill=PINK)
        d.line(project([(6,55),(45,108),(51,110),(51,116),(46,118),(40,115),(39,108)]),fill=GOLD)
        d.line(project([(6,62),(38,106),(38,116),(28,114),(28,105)]),fill=CYAN)
        for j in (0,4,8):
            d.line(project([(26+j,113),(26+j,119)]),fill=PINK)
        for i in range(8):
            x=9+i*4
            y=48+i*5
            d.line(project([(x,y),(x+2,y+2)]),fill=BLACK)
        # Three hinge bolts and a voltage crown.
        for x,y in [(43,106),(49,114),(27,109)]:
            px=128+side*x
            d.rectangle((px-1,y-1,px+1,y+1),outline=WHITE)
        d.line(project([(14,49),(23,53),(48,86),(46,88)]),fill=BLUE)
    # A tiny traveller seen from behind establishes the scale of the arch.
    d.ellipse((123,109,130,117),fill=BLACK,outline=GOLD)
    d.polygon([(126,116),(130,117),(133,123),(132,130),(130,128),
               (130,138),(126,138),(125,131),(123,138),(120,138),
               (123,127),(121,128),(121,123)],fill=BLACK,outline=GOLD)
    d.line((123,119,128,119),fill=WHITE)
    d.line((125,139,112,154),fill=BLUE,width=2)
    # Foreground duct banks frame the plane in coarse comic-book hatching.
    for side in (-1,1):
        def edge(distance):
            return distance if side==1 else 255-distance
        def duct(points, colour):
            d.polygon([(edge(x),y) for x,y in points],fill=BLACK,outline=colour)
        duct([(-2,101),(20,110),(22,119),(46,130),(49,138),(68,149),
              (69,156),(83,164),(85,173),(116,191),(-2,191)],PINK)
        for j in range(4):
            d.line([(edge(x+j*3),y-j) for x,y in
                    [(-3,110),(14,118),(16,123),(41,137),(44,144),(67,159),
                     (76,165),(78,175),(104,191)]],fill=CYAN if j==2 else BLUE)
        for j in range(5):
            x=j*10
            d.line((edge(x),138+j*4,edge(x+7),139+j*4),fill=PINK)
    # Give the header its own ULA attribute rows.
    d.rectangle((0,0,255,22),fill=BLACK)
    for word,x,w,colour in [('CHROMA',4,136,CYAN),('VAULT',145,107,GOLD)]:
        mask=lettering(word,x,2,w,17)
        image.paste(colour,mask=mask)
    d.line((0,23,255,23),fill=BLUE)
    credit_plate(d)
    return image


if __name__=="__main__":
    ART.mkdir(exist_ok=True)
    (ART/"title.scr").write_bytes(encode(render_title()))
    (ART/"tiles.bin").write_bytes(b"".join(TILES))
    scenery()
    (ART/"loading.scr").write_bytes(encode(loading_screen()))

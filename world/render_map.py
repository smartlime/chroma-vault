"""Draw the player atlas from the same binary rooms and links used by the game.

Run with Python 3 and Pillow. The map uses Verdana or its DejaVu Sans fallback.
"""
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from world import (DOORS, STEPS, OPPOSITE, STAGES, FOLDS, LOCK, FOLD, MISSING,
                   START, COLOURS, position, route)
CELL = 10

BG = '#101823'
FLOOR = '#111d2a'
GRID = '#1c2a38'
PANEL = '#152331'
LINE = '#354554'
TEXT = '#f1f3ea'
MUTED = '#afbdc8'
PATH = '#d1dce3'
CYAN, GREEN, GOLD = '#4fe1f0', '#7ce5aa', '#ffd265'
PINK = '#ff91bc'
ACCENTS = (CYAN, GREEN, GOLD, '#f586f4', '#ff685f', '#ffffff')
WALLS = ('#386174', '#3c675a', '#706344')
EDGES = ('#588798', '#62927c', '#9c8a60')
FOLD_INK = '#c391ff'


@lru_cache(maxsize=None)
def font(size, bold=False):
    for name in (('Verdana Bold.ttf', 'DejaVuSans-Bold.ttf') if bold
                 else ('Verdana.ttf', 'DejaVuSans.ttf')):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    raise OSError('Install Verdana or DejaVu Sans with Cyrillic support.')


def label(pen, xy, text, size, colour=TEXT, bold=False, anchor='lm'):
    pen.text(xy,text,font=font(size,bold),fill=colour,anchor=anchor)


def center(origin,x,y):
    return origin[0]+x*CELL+CELL//2, origin[1]+y*CELL+CELL//2


def key_icon(pen, x, y, colour, scale=1):
    r = 4*scale
    pen.ellipse((x-r*2,y-r,x,y+r),outline=colour,width=2*scale)
    pen.line((x,y,x+8*scale,y),fill=colour,width=2*scale)
    for dx in (5,8):
        pen.line((x+dx*scale,y,x+dx*scale,y+3*scale),fill=colour,width=2*scale)


def core_icon(pen,x,y,r):
    pen.polygon([(x,y-r),(x+r,y),(x,y+r),(x-r,y)],fill=PINK)
    pen.polygon([(x,y-r//2),(x+r//2,y),(x,y+r//2),(x-r//2,y)],fill=BG)
    pen.ellipse((x-2,y-2,x+2,y+2),fill=TEXT)


def lock_icon(pen,x,y,colour):
    pen.rounded_rectangle((x-4,y-8,x+4,y+2),radius=4,outline=colour,width=2)
    pen.rounded_rectangle((x-7,y-2,x+7,y+8),radius=2,fill=colour)
    pen.line((x,y,x,y+4),fill=BG,width=2)


def arrows(pen,mx,my,dx,dy,reach=12):
    for sign in (-1,1):
        tx,ty = mx+dx*sign*reach, my+dy*sign*reach
        for edge in (-1,1):
            pen.line((tx,ty,tx-6*dx*sign+4*dy*edge,ty-6*dy*sign+4*dx*edge),
                     fill=PATH,width=2)


def passages(pen,links,origins):
    for r,ports in enumerate(links):
        for side,link in enumerate(ports):
            if link == MISSING:
                continue
            dest = link & 63
            a = center(origins[r],*DOORS[side])
            dx,dy = STEPS[side]
            if link & FOLD:
                letter = next(chr(65+i) for i,pair in enumerate(FOLDS) if r+1 in pair)
                x,y = a[0], a[1]+dy*21
                pen.line((*a,x,y),fill=FOLD_INK,width=3)
                pen.ellipse((x-13,y-13,x+13,y+13),fill=FOLD_INK)
                label(pen,(x,y),letter,17,BG,True,'mm')
                continue
            if dest < r:
                continue
            b = center(origins[dest],*DOORS[OPPOSITE[side]])
            mx,my = (a[0]+b[0])//2,(a[1]+b[1])//2
            pen.line((*a,*b),fill=PATH,width=2)
            arrows(pen,mx,my,dx,dy,reach=22 if link & LOCK else 12)
            if link & LOCK:
                pen.rounded_rectangle((mx-12,my-13,mx+12,my+12),radius=5,fill=BG)
                lock_icon(pen,mx,my,ACCENTS[STAGES[r]])


def field(pen,room,origin,scale,sector,crop=(0,0,32,18)):
    ox,oy = origin
    left,top,right,bottom = crop
    wall,edge = WALLS[sector],EDGES[sector]
    for y in range(top,bottom):
        for x in range(left,right):
            t = room[y*32+x]
            px,py = ox+(x-left)*scale,oy+(y-top)*scale
            rect = px,py,px+scale-1,py+scale-1
            if 4<=t<=7:
                pen.rectangle(rect,fill=wall)
                # Rim light outlines the exact room geometry. Tile patterns
                # inside a block do not create false navigable gaps.
                if y==0 or not 4<=room[(y-1)*32+x]<=7:
                    pen.line((px,py,px+scale-1,py),fill=edge)
                if x==0 or not 4<=room[y*32+x-1]<=7:
                    pen.line((px,py,px,py+scale-1),fill=edge)
            else:
                pen.rectangle(rect,fill=FLOOR)
                pen.point((px,py),fill=GRID)
                if scale>12:
                    pen.line((px,py,px+scale-1,py),fill=GRID)
                    pen.line((px,py,px,py+scale-1),fill=GRID)


def room_panel(pen,id,room,origin,name):
    x,y=origin
    sector=STAGES[id]
    label(pen,(x,y-19),f'{id+1:02}',24,ACCENTS[sector],True)
    label(pen,(x+320,y-18),name,14,TEXT,True,'rm')
    field(pen,room,origin,CELL,id//14)
    for i,t in enumerate(room):
        col,row=i%32,i//32
        cx,cy=center(origin,col,row)
        if t in (8,9):
            c=TEXT if t==8 else ACCENTS[sector]
            if col in (0,31):
                pen.line((cx-5,cy,cx+4,cy),fill=c,width=3)
                for k in (-4,4):
                    pen.line((cx-4,cy+k,cx+3,cy+k),fill=c)
            else:
                pen.line((cx,cy-5,cx,cy+4),fill=c,width=3)
                for k in (-4,4):
                    pen.line((cx+k,cy-4,cx+k,cy+3),fill=c)
        elif t==10:
            pen.ellipse((cx-14,cy-14,cx+14,cy+14),fill=FLOOR,outline=ACCENTS[sector],width=1)
            key_icon(pen,cx,cy,ACCENTS[sector])
        elif t==11:
            core_icon(pen,cx,cy,10)
    if id==0:
        cx,cy=center(origin,*START)
        pen.polygon([(cx-6,cy-7),(cx+8,cy),(cx-6,cy+7)],fill=TEXT)


def records(name, size):
    raw = (HERE / (name+'.bin')).read_bytes()
    assert len(raw) == 42 * size
    return [raw[i:i+size] for i in range(0,len(raw),size)]


def main():
    rooms = records('maps',576)
    links = records('links',4)
    names = records('names',12)
    path = route(rooms, links)
    stops = [1] + [b[0]+1 for a,b in zip(path,path[1:]) if b[0]!=a[0]]
    img = Image.new('RGB',(2752,1904),BG)
    pen = ImageDraw.Draw(img)
    label(pen,(64,66),'CHROMA VAULT',62,TEXT,True)
    label(pen,(2688,67),'FIELD ATLAS    /    ZX SPECTRUM 48K',26,CYAN,True,'rm')
    pen.line((64,125,2688,125),fill=LINE,width=2)
    for i,(name,ink) in enumerate(zip(COLOURS, ACCENTS)):
        x = 86+i*212
        key_icon(pen,x,171,ink,2)
        label(pen,(x+40,171),name,20,ink,True)
    lock_icon(pen,1420,171,GOLD)
    label(pen,(1445,171),'MATCH KEY',19,TEXT,True)
    label(pen,(1700,171),'A-E   PAIRED FOLDS',19,FOLD_INK,True)
    core_icon(pen,2100,171,14)
    label(pen,(2130,171),'CORE   /   ALL SIX KEYS REQUIRED',19,PINK,True)
    origins = []
    for i,room in enumerate(rooms):
        x,y = position(i)
        origin = 64+x*384,262+y*264
        origins.append(origin)
        room_panel(pen,i,room,origin,names[i].decode().strip())
    passages(pen,links,origins)
    pen.line((64,1808,2688,1808),fill=LINE,width=2)
    label(pen,(64,1854),'SHORTEST ROUTE',22,CYAN,True)
    label(pen,(360,1854),'  /  '.join(f'{r:02}' for r in stops),21,TEXT,True)
    label(pen,(2688,1854),f'{len(path)-1} STEPS',21,CYAN,True,'rm')
    img.save(HERE/'vault-map.png')


if __name__ == '__main__':
    main()

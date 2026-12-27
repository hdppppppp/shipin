"""A cutaway of six classrooms around an open staircase, on a 720 x 1280 stage."""
from functools import lru_cache
from math import cos, sin, pi, tau
from PIL import Image, ImageDraw
import numpy as np

from sets import _Paint, _fiber

_WINDOWS = [(x, y) for y in (166, 300, 434) for x in (68, 408)]
_LAST = 3
_ORDER = (.64, .34, .52, 2., .81, .43)


def _ramp(u, start, end):
    f = min(1., max(0., (u-start)/(end-start)))
    return f*f*(3-2*f)


@lru_cache(maxsize=1)
def _school():
    p = _Paint('#b8d8d4')
    for j, colour in enumerate(('#c5dbce', '#dfe0bd', '#f5ddad')):
        p.box(0, 67+j*103, 720, 191+j*103, colour)
    for x,y in ((39,81),(195,45),(576,88),(697,36)):
        for dx,r in ((-35,17),(-9,27),(20,21),(48,13)):
            p.dot(x+dx,y,r,'#fff3d4')
        p.line([(x-61,y+13),(x+66,y+13)], '#fff3d4', 5)
    for x in range(-10,720,41):
        y = p.r.randrange(164,280)
        p.box(x,y,x+42,609,'#95b1a5')
        for yy in range(y+12,480,21):
            p.box(x+9,yy,x+16,yy+10,'#779991')
            p.box(x+25,yy,x+32,yy+10,'#779991')
    p.box(0,532,720,1280,'#b79472')
    p.box(0,597,720,1280,'#cbad80')
    for y in (600,627,680,761,889,1082):
        p.line([(0,y),(720,y)],(109,70,54,47),2)
    for x in range(-75,900,82):
        p.line([(x,594),(x+(x-360)*2.8,1280)],(109,70,54,47),2)
    # Running track bends around a patch of grass towards the near edge.
    p.dot(137,1137,1212,'#b45f48',426)
    p.dot(137,1151,854,'#96a05e',241)
    for k in range(6):
        p.d.ellipse(tuple(v*2 for v in (137-1203+68*k,716+38*k,137+1203-68*k,1558-38*k)),
                    outline=(255,235,194,166),width=4)
    p.poly([(68,582),(635,582),(742,658),(172,659)],(77,61,52,58))
    # Recessed rooms, projecting cornices, and a red brick plinth.
    p.box(41,137,680,589,'#b75c42')
    p.box(44,152,676,563,'#eac389')
    p.box(55,153,665,553,'#96523e')
    for k in range(3):
        y=166+k*134
        for x in (68,408):
            p.box(x-9,y-7,x+252,y+116,'#733e33')
            p.box(x-3,y-3,x+246,y+112,'#a7714d')
            p.box(x,y,x+243,y+109,'#36464a')
            p.poly([(x-5,y+110),(x+249,y+110),(x+255,y+116),(x-12,y+116)],'#ffe1a5')
        p.box(37,y+119,684,y+128,'#91503b')
        p.box(31,y+115,688,y+123,'#fee3af')
        p.box(31,y+121,688,y+124,'#d89563')
    for x in (39,318,388,666):
        p.box(x,145,x+13,563,'#f4cd92')
        p.box(x+10,145,x+14,563,'#d69267')
    # The staircase turns in opposite directions at successive landings.
    p.box(333,145,386,561,'#6e6b54')
    for level in range(6):
        y = 557-67*level
        a,b = (335,384) if level%2 else (384,335)
        for k in range(8):
            x = a+(b-a)*k/8
            p.box(x-4,y-k*7,x+4,y-k*7+5,'#d5a776')
            p.line([(x,y-k*7),(x,y-k*7-11)],'#f0d8a6',1)
        p.line([(a,y-11),(b,y-67)],'#f1d6a1',2)
    p.box(316,549,403,584,'#494337')
    p.box(306,544,412,553,'#efbe79')
    for k in range(4):
        p.box(313-6*k,582+5*k,406+6*k,586+5*k,'#926545')
        p.box(313-6*k,581+5*k,406+6*k,583+5*k,'#f4d5a0')
    p.box(26,136,693,149,'#863e32')
    p.poly([(23,137),(53,114),(668,114),(696,137)],'#bf5441')
    for x in range(58,672,15):
        p.line([(x,116),(x+(x-360)*.065,135)],'#dd7653',2)
    p.box(20,134,698,140,'#f0ae72')
    p.poly([(299,153),(299,103),(360,63),(421,103),(421,153)],'#ffda9a')
    p.line([(286,108),(360,58),(434,108)],'#8e4536',12)
    p.line([(286,104),(360,54),(434,104)],'#c66145',6)
    p.dot(360,119,33,'#5a4735')
    p.dot(360,119,28,'#fff5d3')
    for i in range(12):
        p.dot(360+24*sin(i*pi/6),119-24*cos(i*pi/6),1.45,'#80614a')
    for x in (20,700):
        p.line([(x,597),(x,401)],'#654735',16)
        p.line([(x,526),(x+33,482)],'#654735',6)
        for dx,dy,r,c in ((0,0,46,'#5e7450'),(-17,-38,45,'#829150'),
                          (10,-69,52,'#99a559'),(33,-32,32,'#a8b260')):
            p.dot(x+dx,444+dy,r,c)
    for x in (0,497):
        for k in range(14):
            p.dot(x+k*17,577+p.r.randrange(-6,6),p.r.randint(14,25),
                  p.r.choice(('#637744','#8e9647','#b0ac5c')))
        p.box(x,585,x+222,603,'#a85e49')
        p.box(x,582,x+222,589,'#ffe1a0')
    for _ in range(42):
        x,y=p.r.randrange(720),p.r.randrange(626,1190)
        p.leaf(x,y,p.r.randrange(4,9),'#d69955','#af6c40',p.r.random()*tau)
    base=p.im.resize((720,1280),Image.Resampling.LANCZOS)
    return Image.fromarray(np.clip(np.asarray(base,dtype=np.int16)+_fiber(),0,255).astype('uint8'))


@lru_cache(maxsize=5)
def _light(name):
    base=_school()
    if name=='day':
        return base
    tone,degree={'night':('#17294b',.76),'rain':('#597988',.46),
                 'evening':('#cd643c',.30),'morning':('#f3c581',.19)}[name]
    im=Image.blend(base,Image.new('RGB',base.size,tone),degree)
    d=ImageDraw.Draw(im,'RGBA')
    if name=='night':
        for i in range(26):
            x,y=(67*i+12)%711,(43*i+9)%109
            d.ellipse((x-1,y-1,x+1,y+1),(255,231,168,146))
        d.ellipse((570,14,623,67),'#ffe8b2')
        d.ellipse((583,9,629,59),'#48546c')
    return im


@lru_cache(maxsize=48)
def _room(index, mode, phase=0):
    """The last desk is close enough to follow one little blue writing sleeve."""
    p=_Paint.__new__(_Paint)
    p.im=Image.new('RGB',(488,220),('#efc788','#f2dcaa','#ebcc97')[index%3])
    p.d=ImageDraw.Draw(p.im,'RGBA')
    p.box(0,58,244,110,'#b8875d')
    p.poly([(0,0),(17,9),(17,57),(0,83)],'#ce976b')
    p.poly([(244,0),(226,9),(226,57),(244,83)],'#ce976b')
    p.box(28,15,153,52,'#a96d48')
    p.box(31,18,150,49,'#325e52')
    p.line([(39,28),(59,28),(69,37),(81,35)],'#d7d9ac',1.5)
    p.line([(38,40),(58,40)],'#dedfb7',1)
    p.line([(133,41),(138,26),(145,41),(133,41)],'#dec590',1)
    p.box(176,15,213,58,'#ab7046')
    p.box(182,21,207,40,'#eccb87')
    p.dot(205,47,1.5,'#5b4534')
    p.box(0,0,244,7,'#9c6543')
    for x in (56,172):
        p.poly([(x-22,9),(x+22,9),(x+69,108),(x-67,108)],(255,244,171,46))
        p.box(x-21,7,x+21,10,'#fffacd')
    for row in range(2):
        for col in range(5):
            x=26+col*47+(6 if row==0 else -2)
            y=70+row*30
            p.box(x-15,y-7,x+15,y+5,'#82604c')
            main=(index==_LAST and row==1 and col==2)
            if mode=='full' or (mode=='alone' and main):
                colour='#437595' if main else ('#956481','#667e57','#ae4e37','#54766c','#c4833d')[(index+col+2*row)%5]
                shift=1.5*sin(phase*tau/12) if main else 0
                p.box(x-9,y-18,x+9,y-3,colour)
                p.dot(x+shift,y-24+shift/2,9,'#f6c293')
                p.dot(x+shift,y-28+shift/2,9.4,'#47362d',6.3)
                p.dot(x+shift-4,y-22,1,'#412d22')
                p.dot(x+shift+4,y-22,1,'#412d22')
                if (col+index+row)%3==0 and not main:
                    for dx in (-9,9):
                        p.dot(x+dx,y-26,4,'#48352c')
            p.box(x-18,y-6,x+17,y+6,'#975c3c')
            p.box(x-18,y-8,x+17,y-5,'#ebad68')
            if mode=='full' or (mode=='alone' and main):
                p.box(x-9,y-10,x+8,y-7,'#fff5d8')
                if main:
                    pen=3.3*cos(phase*tau/12)
                    p.line([(x+9,y-15),(x+pen,y-9)],colour,5)
                    p.line([(x+pen+5,y-17),(x+pen,y-9)],'#48382d',1.8)
                    p.dot(x+pen+1,y-11,2.4,'#f1bc8d')
    tile=p.im.resize((244,110),Image.Resampling.LANCZOS)
    if mode=='empty':
        tile=Image.blend(tile,Image.new('RGB',tile.size,'#10213c'),.82)
    return tile


def panorama(time,t,u,state='normal'):
    """Day, evening, rain or night, with optional late, dark, early and study cues."""
    if state=='late':
        night=_ramp(u,.32,.93)
        base=Image.blend(_light('day'),_light('evening'),_ramp(u,.02,.38))
        im=Image.blend(base,_light('night'),night)
        hour=16+4*u
    elif state=='early':
        night=1-_ramp(u,0,.65)
        im=Image.blend(_light('morning'),_light('night'),night)
        hour=6+2*u
    else:
        night=float(time=='night' or state in ('dark','study'))
        im=_light('night' if night else time).copy()
        hour=19+59/60 if state=='study' else 20 if night else 17.5 if time=='evening' else 10
    d=ImageDraw.Draw(im,'RGBA')
    for w,angle,length in ((3,hour*pi/6,14),(2,hour*tau,22)):
        d.line([(360,119),(360+length*sin(angle),119-length*cos(angle))],
               '#fce4a7' if night>.54 else '#6d4333',w)
    d.ellipse((357,116,363,122),'#b54a2b')
    # An oblique patch of sunlight travels across the paving before dusk.
    x=160+u*365 if state in ('late','early') else 305+26*sin(.28*t)
    if time!='rain':
        d.polygon([(x-118,605),(x+111,605),(x+475,1197),(x+205,1197)],
                  (255,239,166,round(42*(1-night))))
    for j,xy in enumerate(_WINDOWS):
        if state=='early':
            off=1-_ramp(u,.14+.10*j,.22+.10*j)
        elif state=='late':
            off=_ramp(u,_ORDER[j],_ORDER[j]+.047)
        else:
            off=night if j!=_LAST else 0
        phase=int(t*12)%12 if j==_LAST else 0
        if off>=1:
            tile=_room(j,'empty')
        else:
            tile=_room(j,'full',phase)
            if j==_LAST and state in ('late','dark'):
                weight=_ramp(u,.44,.54) if state=='late' else 1.
                tile=Image.blend(tile,_room(j,'alone',phase),weight)
            if off>0:
                tile=Image.blend(tile,_room(j,'empty'),off)
            if night>.05:
                x,y=xy
                d.rectangle((x-6,y-5,x+250,y+117),(255,205,93,round(66*night*(1-off))))
        im.paste(tile,xy)
    return im.convert('RGBA')

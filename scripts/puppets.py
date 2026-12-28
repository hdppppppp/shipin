"""Cut-paper school cast. All coordinates refer to the centre between the feet.

Use an RGBA Pillow canvas. The caller animates phase from 0 through 1 (wraps)
and moves the foot anchor for walking. At s=1, a child's eyes are at y-210,
chest at (+18,-145), and head at -254 (-276 including a bun).
Teacher, mom, and guard are 1.22 times as tall. The umbrella extends to +/-134, -349.

For classroom scenes draw chair, person, desk in this order, at the same x,y,s.
Use pose='sit' for elbows at the table, or write/read/raise/sleep/talk. The
tabletop spans x +/-84, y -122 to -102. For a pupil writing, prop='paper'
on the desk places a sheet under the pencil. The desktop accepts 'none',
'book', 'red', 'paper', 'papers', 'bread', 'ball', 'money', 'flower',
'bottle', 'bag' and 'stack'. The final four are placed off centre.

person pose names: stand, sit, walk, run, raise, wave, point, talk, read,
write, cry, clap, sleep, shrug, back, umbrella, bag, raincoat, hold,
give, reach, bow, nod. For give/reach, place two actors 186*s apart and
mirror the receiver. Swap prop ownership at full extension.
Use pose='hold' with prop='paper', 'book', 'money', 'bread', 'mic', 'broom',
'ball', 'bottle', 'bag', or 'flower'. Use badge=True for the gold medal.
flip=True mirrors the whole figure (default points to the right).
Moods: neutral, happy, sad, angry, shy, surprise, shut, left, right, worry.
"""
from functools import lru_cache
from math import cos, sin, pi, hypot, floor, ceil
from PIL import Image, ImageDraw, ImageFilter

TAU = 2*pi
INK = '#291d1c'
PAPER = '#fff2d9'
NAVY = '#33405b'
GOLD = '#f4bd41'
# skin, hair, top, haircut
CAST = {
    'principal': ('#e7ae80','#68605c','#425a55','part'),
    'cook':    ('#e6ab7e','#413239','#c65d4a','lowbun'),
    'me':      ('#f0ae7d','#392226','#d99922','wave'),
    'fat':     ('#efb587','#402726','#b66b3f','bowl'),
    'girl':    ('#f1bc95','#332225','#328672','braids'),
    'boy':     ('#deb08c','#352422','#497b9b','part'),
    'red':     ('#e6a278','#2c1d23','#ba493d','bob'),
    'violet':  ('#e8ad88','#281d23','#87608f','bun'),
    'mint':    ('#f1bc91','#553329','#7aa86f','crop'),
    'teacher': ('#e5ab83','#462b28','#f5e3c2','teacher'),
    'mom':     ('#efb284','#46272b','#447b78','lowbun'),
    'dad':     ('#dda274','#342627','#476680','part'),
    'uncle':   ('#d39a70','#35282c','#605a52','crop'),
    'aunt':    ('#eeb28a','#443039','#9c5942','lowbun'),
    'nan':     ('#e6ae87','#786f69','#777a5a','bob'),
    'gran':    ('#e5b48b','#928583','#9a5961','lowbun'),
    'guard':   ('#d4986e','#322629','#466079','cap'),
    'pink':    ('#d99471','#4b2e25','#d57c71','braids'),
    'white':   ('#df986c','#271f1d','#ebd9bd','tuft'),
    'brown':   ('#f2be93','#52332a','#96573a','bob'),
}


@lru_cache(maxsize=256)
def _tone(c, n):
    return tuple(max(0, min(255, int(c[i:i+2], 16)+n)) for i in (1, 3, 5))


def _bezier(a, b, c, steps=12):
    return [tuple(((1-t)**2*u + 2*t*(1-t)*v + t*t*w)
                  for u, v, w in zip(a, b, c)) for t in (i/steps for i in range(steps+1))]


class _Cut:
    """A local coordinate system, with a high-resolution working surface."""
    def __init__(self, half, height, scale):
        self.k = 3 if scale < 1.15 else (4 if scale < 2.0 else 5)
        self.width_factor=1.
        self.mirror=None
        self.im = Image.new('RGBA', (2*half*self.k, (height+12)*self.k))
        self.d = ImageDraw.Draw(self.im)
        self.half, self.height, self.scale = half, height, scale
        self.ox = self.oy = 0
        self.c,self.sn,self.tx,self.ty=1,0,0,0

    def joint(self,x=0,y=0,dx=0,dy=0,angle=0):
        """Clockwise rigid rotation about a hinge. Offsets are in stage space."""
        self.c,self.sn=cos(angle*pi/180),sin(angle*pi/180)
        self.tx=x+dx-x*self.c+y*self.sn
        self.ty=y+dy-x*self.sn-y*self.c

    def world(self,x,y):
        return self.tx+self.c*x-self.sn*y,self.ty+self.sn*x+self.c*y

    def pt(self, x, y):
        x,y=x+self.ox,y+self.oy
        xx=(self.tx+self.c*x-self.sn*y)*self.width_factor
        if self.mirror is not None:
            xx=2*self.mirror-xx
        return (round((self.half+xx)*self.k),
                round((self.height+self.ty+self.sn*x+self.c*y)*self.k))

    def poly(self, points, col):
        self.d.polygon([self.pt(x,y) for x,y in points], col)

    def rect(self, x, y, right, bottom, col, radius=0):
        if self.sn or self.mirror is not None:
            r=min(radius*.66,(right-x)*.48,(bottom-y)*.48)
            if r>0:
                self.poly([(x+r,y),(right-r,y),(right,y+r),(right,bottom-r),
                           (right-r,bottom),(x+r,bottom),(x,bottom-r),(x,y+r)],col)
            else:
                self.poly([(x,y),(right,y),(right,bottom),(x,bottom)],col)
            return
        box = [self.pt(x,y), self.pt(right,bottom)]
        if radius:
            self.d.rounded_rectangle(box, round(self.k*radius), col)
        else:
            self.d.rectangle(box, col)

    def dot(self, x, y, r, col, ry=None):
        ry = ry if ry is not None else r
        cx,cy=self.pt(x,y)
        rx,ry=round(r*self.k*self.width_factor),round(ry*self.k)
        self.d.ellipse((cx-rx,cy-ry,cx+rx,cy+ry),col)

    def line(self, points, col, width, caps=False):
        self.d.line([self.pt(x,y) for x,y in points],col,max(1,round(width*self.k)),joint='curve')
        if caps:
            for x,y in (points[0], points[-1]):
                self.dot(x,y,width/2,col)

    def finish(self, flip=False, sub=(0.,0.)):
        # Lock the raster grid to the feet. A moving hand changes the bounding
        # box, never the effective scale or the sampling phase of the face.
        k,z=self.k,self.scale
        fx,fy=sub
        if flip:fx=-fx
        left,top,right,bottom=self.im.getbbox()
        ox,oy=self.half*k,self.height*k
        x0=floor((left-ox)*z/k+fx)-5
        y0=floor((top-oy)*z/k+fy)-5
        x1=ceil((right-ox)*z/k+fx)+ceil(7*z)
        y1=ceil((bottom-oy)*z/k+fy)+ceil(9*z)
        size=(x1-x0,y1-y0)
        x=ox+(x0-fx)*k/z
        y=oy+(y0-fy)*k/z
        ix,iy=floor(x),floor(y)
        endx,endy=x+size[0]*k/z,y+size[1]*k/z
        art=self.im.crop((ix,iy,ceil(endx)+1,ceil(endy)+1))
        art=art.resize(size,Image.Resampling.BICUBIC,box=(x-ix,y-iy,endx-ix,endy-iy))
        anchor=(-x0,-y0)
        if flip:
            art = art.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            anchor = (size[0]-anchor[0],anchor[1])
        shadow = Image.new('RGBA',size,(62,35,23,0))
        mask = art.getchannel('A').filter(ImageFilter.GaussianBlur(max(.35,z*1.7))).point(lambda a: a*.24)
        alpha = Image.new('L',size)
        alpha.paste(mask,(round(1.7*z),round(3.1*z)))
        shadow.putalpha(alpha)
        shadow.alpha_composite(art)
        return shadow, *anchor


def _stamp(im,x,y,layer):
    art,ax,ay=layer
    dest=(round(x)-ax, round(y)-ay)
    if im.mode == 'RGBA':
        im.alpha_composite(art,dest)
    else:
        im.paste(art,dest,art)


def _flower(p,x,y,r):
    for i in range(5):
        a = TAU*i/5-pi/2
        p.dot(x+r*cos(a)*.65,y+r*sin(a)*.65,.47*r,'#d64c3b')
    p.dot(x,y,r*.39,'#ffda75')


def _star(p,x,y,r,col):
    p.poly([(x+cos(a)*r*t, y+sin(a)*r*t) for a,t in
            ((i*pi/5-pi/2,1 if i%2==0 else .46) for i in range(10))], col)


def _object(p, prop, x, y):
    """Small objects, centred on their grip."""
    old=p.ox,p.oy
    p.ox+=x
    p.oy+=y
    if prop=='eraser':
        p.rect(-17,-10,17,10,'#b44a40',4)
        p.rect(-17,-10,5,10,'#fff3d0',3)
        p.rect(0,-9,6,9,'#dc7061')
    elif prop=='badge':
        p.poly([(-10,0),(10,0),(13,23),(0,17),(-13,23)],'#b74332')
        p.dot(0,0,15,'#f9ce62')
        p.dot(0,0,12,'#d98519')
        _star(p,0,0,10,'#fff8af')
    elif prop=='folded':
        p.line([(0,-12),(0,115)],'#655448',5,True)
        p.line(_bezier((0,-12),(0,-34),(14,-25))+
               _bezier((14,-25),(20,-20),(15,-15)),'#864835',6,True)
        p.poly([(-19,13),(18,13),(4,108),(-4,108)],'#416899')
        p.poly([(-19,13),(-5,7),(3,103),(-5,103)],'#629bcb')
        p.poly([(5,8),(15,15),(3,102)],'#89b9df')
        p.rect(-15,40,15,52,'#345278',2)
        p.dot(5,46,3,'#f4c66c')
    elif prop == 'flower':
        _flower(p,0,0,16)
    elif prop == 'ball':
        p.dot(0,0,22,'#b54b26')
        p.dot(-1,-2,20.5,'#e4863e')
        p.line([(-21,0),(21,0)],'#763c28',2)
        p.line([(0,-21),(0,21)],'#763c28',2)
        for i in (-1,1):
            p.line(_bezier((i*12,-17),(i*3,0),(i*12,17)),'#763c28',2)
    elif prop == 'bread':
        p.dot(0,1,23,'#b57639',14)
        p.dot(0,-2,23,'#eab971',14)
        p.dot(-1,-3,20,'#f9d79e',11)
        for i in range(-1,2):
            p.line([(10*i+2,-12),(10*i-2,-5)],'#d69853',3,True)
    elif prop == 'mic':
        p.rect(-5,-10,5,24,'#495260',3)
        p.dot(0,-14,12,'#353336')
        p.line([(-10,-13),(10,-13)],'#787878',3)
        p.rect(-5,-4,5,0,'#d9543a')
    elif prop == 'pencil':
        p.rect(-2.5,-31,2.5,27,'#b74437')
        p.rect(-2.5,-31,-.4,27,'#efa959')
        p.rect(-3,-34,3,-28,'#e5cc96')
        p.poly([(-2.5,27),(0,36),(2.5,27)],'#eac387')
        p.dot(0,35,1.4,'#403536')
    elif prop == 'mop':
        p.rect(-3,-56,3,122,'#446d74')
        p.rect(-2,-47,0,116,'#9ac3ba')
        p.rect(-5,-58,5,-43,'#b8543a',3)
        for j in range(-5,6):
            p.line([(j*1.2,119),(j*3.7,132),(j*5.7,140-abs(j)*.8)],
                   '#d0c4a2' if j%2 else '#f4e3c2',5,True)
        p.rect(-10,113,10,122,'#b65c44',2)
    elif prop == 'broom':
        p.rect(-3,-68,3,102,'#97643f')
        p.rect(-1,-68,2,102,'#c9925c')
        p.poly([(-9,96),(9,96),(21,138),(-21,138)],'#c5944e')
        for i in range(-2,3):
            p.line([(i*3,100),(i*8,136)],'#f4cc77',3)
        p.rect(-12,101,12,108,'#bd5039')
    elif prop == 'bottle':
        p.rect(-8,-27,8,-17,'#355271',2)
        p.rect(-13,-20,13,25,'#497d9c',5)
        p.rect(-13,-14,13,-9,'#7bb0ba')
        p.rect(-9,-6,-6,16,'#6798ad',1)
        p.rect(-11,21,11,25,'#325870',2)
    elif prop == 'bag':
        p.rect(-10,-28,10,-10,'#653727',5)
        p.rect(-27,-21,27,27,'#773a26',6)
        p.rect(-25,-22,25,23,'#a95135',6)
        p.rect(-25,-22,25,-3,'#c76d45',5)
        p.rect(-16,2,16,17,'#c76d45',3)
        for i in (-1,1):
            p.rect(15*i-3,-8,15*i+3,2,GOLD,1)
    elif prop == 'money':
        p.rect(-28,-15,28,16,'#407e65',1)
        p.rect(-26,-13,26,14,'#9cc6a0')
        p.rect(-23,-10,23,11,'#659f80')
        p.dot(0,0,11,'#dbeaab')
        p.line([(-4,-6),(0,-1),(4,-6)],'#34694e',2)
        p.line([(0,-1),(0,6)],'#34694e',2)
        for j in (0,4):
            p.line([(-5,j),(5,j)],'#34694e',2)
    elif prop == 'book':
        p.poly([(-32,-20),(0,-14),(32,-20),(32,14),(0,21),(-32,14)],'#993a31')
        p.poly([(-31,-21),(0,-16),(31,-21),(31,-17),(0,-12),(-31,-17)],PAPER)
        p.poly([(0,-12),(32,-18),(32,13),(0,20)],'#c7553d')
        p.rect(8,-10,24,-3,PAPER)
    else:
        p.rect(-27,-17,27,18,'#b4906c')
        p.rect(-27,-19,27,16,PAPER)
        for i,w in enumerate((19,21,14)):
            p.line([(-20,-10+i*8),(w,-10+i*8)],'#776a58',2)
        p.poly([(18,16),(27,7),(27,16)],'#e5cbac')
    p.ox,p.oy=old


def _swept_hair(p,hair,pose,ph):
    """Large asymmetric overlapping curls and a smaller curl at the part."""
    lift = (3.2 if pose=='run' else 1.8)*sin(2*ph-1.3) if pose in ('run','walk','wave','umbrella','raincoat') else .6*sin(ph-.7)
    dark = _tone(hair,-6)
    p.dot(-1,-232,43,dark,21)
    for x,y,r,ry in [(-37,-224,9,16),(-30,-239,15,15),
                     (-15,-246,17,16),(3,-248,17,18),
                     (23,-241,16,16),(35,-229,10,16)]:
        p.dot(x,y,r,hair,ry)
    # A single long sweep gives the forehead room for expressive brows.
    p.poly(_bezier((-45,-231),(-47,-255+lift),(-21,-257+lift))+
           _bezier((-21,-257+lift),(6,-275+lift),(18,-243))+
           _bezier((18,-243),(17,-222),(-5,-222))+
           _bezier((-5,-222),(1,-225),(2,-230))+
           _bezier((2,-230),(-15,-209),(-38,-222)),_tone(hair,5))
    p.line(_bezier((-34,-242),(-27,-251),(-17,-251)),_tone(hair,28),3.2,True)
    p.line(_bezier((-12,-254),(-7,-257),(-1,-256)),_tone(hair,22),2.6,True)
    p.line(_bezier((25,-246),(34,-243),(36,-234)),_tone(hair,20),2.7,True)
    p.poly(_bezier((17,-247),(29,-247),(40,-224))+
           _bezier((40,-224),(28,-214),(17,-240)),hair)


def _face(p,person,skin,hair,cut,mood,pose,ph,look,blink,jaw,down,turn=0,perf=None):
    """Hair and face are offset as one head by the caller."""
    if cut in ('bob','teacher'):
        if pose=='back':
            p.rect(-45,-225,45,-155,hair,6)
        else:
            p.rect(-44,-223,44,-188,hair,5)
            for side in (-1,1):
                p.poly([(30*side,-215),(45*side,-221),(45*side,-155),
                        (32*side,-159),(30*side,-187)],hair)
    if cut == 'braids':
        trail=(5.6 if pose=='run' else 3.5 if pose in ('walk','wave') else 1.5)*sin(ph-1.08)
        for side in (-1,1):
            for j in range(3):
                p.dot(side*(39+3*j)+trail*j*.5,-190+j*14+side*trail*j*.18,12-j,hair)
            ribbon = '#d9563e' if person=='girl' else '#f4c65f'
            for d in (-1,1):
                x=side*45+trail*.6
                p.poly([(x,-174),(x+d*12,-180),(x+d*12,-167)],ribbon)
            p.dot(side*45+trail*.6,-174,4,'#f9c76a')
    if cut == 'teacher':
        p.dot(25,-247,19,hair)
        p.line([(19,-239),(41,-257)],'#bb684c',4,True)
        p.dot(41,-257,4,'#e8b870')
    if cut=='lowbun':
        p.dot(-34,-197,19,hair)
        p.dot(-41,-194,13,_tone(hair,5))
        p.line(_bezier((-48,-199),(-52,-191),(-43,-187)),_tone(hair,18),2.5,True)
    if cut == 'bun':
        p.dot(0,-257,19,hair)
        p.rect(-17,-249,17,-245,'#c85a42',2)
    for side in (-1,1):
        p.dot(side*39,-206,7,_tone(skin,-9))
    p.dot(0,-212,41,skin)
    p.dot(-1,-213,40,_tone(skin,4))
    if pose == 'back':
        p.dot(0,-212,42,hair)
        cut='back' if cut in ('bob','teacher') else cut
    if cut == 'tuft':
        p.line(_bezier((1,-247),(6+3*sin(ph),-274),(20+2*sin(ph),-271)),hair,6,True)
    if cut=='wave':
        _swept_hair(p,hair,pose,ph)
    elif cut=='lowbun':
        p.poly(_bezier((-42,-207),(-51,-249),(-13,-254))+
               _bezier((-13,-254),(42,-264),(43,-206))+
               _bezier((43,-206),(31,-209),(21,-236))+
               _bezier((21,-236),(-2,-212),(-36,-216)),hair)
        p.line(_bezier((-32,-233),(-17,-236),(-10,-245)),_tone(hair,19),3,True)
        for i in (-1,1):
            p.dot(40*i,-199,3.6,'#f8e8c2')
    elif cut in ('crop','part','teacher','braids'):
        p.poly(_bezier((-42,-213),(-35,-260),(0,-254))+
               _bezier((0,-254),(37,-257),(42,-212))+
               [(30,-217),(16,-234),(6,-221),(-10,-216),(-6,-223),(-30,-215)],hair)
        p.line(_bezier((-27,-234),(-17,-246),(-6,-244)),_tone(hair,13),3,True)
        if cut=='crop':
            p.poly([(-17,-246),(-28,-262),(-10,-254),(0,-264),(5,-250)],hair)
        if cut=='part':
            p.poly(_bezier((-40,-225),(-43,-253),(-5,-251))+
                   _bezier((-5,-251),(-22,-238),(-40,-225)),_tone(hair,10))
            p.line([(-39,-229),(-29,-234)],_tone(hair,29),3,True)
    else:
        p.poly([(42*cos(a),-217-37*sin(a)) for a in (i*pi/32 for i in range(33))],hair)
        p.line(_bezier((-30,-232),(-20,-245),(-7,-245)),_tone(hair,12),3,True)
        if cut=='bob':
            p.poly([(-20,-216),(-16,-222),(-13,-216)],skin)
            p.poly([(8,-216),(10,-221),(14,-216)],skin)
            if person=='red':
                p.line([(21,-237),(34,-230)],'#efbd64',3.8,True)
                p.line([(20,-230),(31,-224)],'#f7d9a3',3,True)
        if cut=='bun':
            p.dot(-16,-245,5,'#fabd6d')
            p.dot(-9,-249,4,'#e98565')
    if person=='cook':
        p.rect(-43,-249,43,-222,'#fff8dc',6)
        for j in (-1,0,1):p.dot(26*j,-248,20,'#fff9e6')
        p.rect(-41,-230,41,-227,'#e3d2ab')
    if cut=='cap':
        p.rect(-43,-255,43,-225,'#3d5472',10)
        p.rect(-46,-232,46,-221,'#2a3448',5)
        _star(p,0,-242,9,'#e6b146')
    if pose == 'back':
        return
    if pose == 'cry':
        mood='sad'
    if pose == 'sleep':
        mood='shut'
    # The visible cheek narrows as the head turns. Hair travels around
    # the skull, covering the far eye before the near eye.
    profile=_ease(turn/.83)
    yaw=perf.yaw if perf else 0.
    # Offset the nose line about the skull before narrowing the far cheek.
    sh = (5.5*look+8.3*yaw)*(1-profile)+29*profile
    sh=max(-15.2,min(29 if profile else 15.2,sh))
    lower = min(4.1,3.1*down+(1 if mood=='shy' else 0))
    # Frames of the glasses follow the head. The pupils can still dart inside.
    p.ox+=sh*.73
    if person in ('fat','principal','gran'):
        for d in (-1,1):
            p.dot(d*16,-207,14,'#64412d')
            p.dot(d*16,-207,11,skin)
        p.line([(-3,-207),(3,-207)],'#65402e',3)
    if person=='teacher':
        for i in (-1,1):
            p.rect(i*16-14,-217,i*16+14,-197,'#644139',7)
            p.rect(i*16-11.4,-215,i*16+11.4,-199,skin,5)
        p.line([(-3,-209),(3,-209)],'#644139',2.7)
    p.ox-=sh*.73
    for i in (-1,1):
        x = i*15*(1-.56*profile-.11*abs(yaw))+sh
        y = -208+lower
        p.dot(i*25*(1-.38*profile-.14*abs(yaw))+profile*10+yaw*7,-196,6, '#e68e75' if mood in ('shy','happy') else _tone(skin,-15), 2.6)
        if person=='me':
            for dx,dy in [(19,-198),(24,-195),(29,-199)]:
                p.dot(i*dx*(1-.13*abs(yaw))+yaw*7,dy,1.5,'#b7664c')
        if pose=='cry' or mood in ('shut','closed','eyes shut','sleep') or blink>.84:
            p.line(_bezier((x-5,y),(x,y+4),(x+5,y)),INK,3,True)
        elif mood=='happy':
            joy=perf.smile if perf else .8
            # A smile can start with open eyes, then rise into a squint.
            f=_ease((joy-.08)/.6)
            if f<.48:
                p.dot(x,y,4.7,INK,max(1.7,(4.9-5*f)*(1-blink)))
                if f<.28 and blink<.38:p.dot(x-1.3,y-1.3,1.2,PAPER)
            else:
                p.line(_bezier((x-5,y+1),(x,y-7*f*(1-blink)),(x+5,y+1)),INK,3.6,True)
        else:
            p.dot(x,y+blink,4.9,INK,max(1.6,(5.8 if mood=='surprise' else 5.2)*(1-blink)))
            if blink<.48:p.dot(x-1.3,y-1.3,1.2,PAPER)
        if mood in ('sad','angry','worry','surprise'):
            d = 1 if mood=='angry' else -1 if mood in ('sad','worry') else 0
            yb=y-9-(perf.lift*(2.8+.8*i) if perf else 0.)
            p.line([(x-i*4,yb+d*3),(x+i*5,yb-d*2)],hair,2.8,True)
        elif perf and perf.lift>.23 and mood in ('neutral','left','right','shy'):
            grow=_ease((perf.lift-.23)/.62)
            p.line(_bezier((x-4*grow,y-8),(x,y-8-3*grow),(x+4*grow,y-8)),hair,2*grow)
        if pose=='cry':
            p.dot(x,y+6+((ph/TAU+i*.24)%1)*21,3.1,'#9ac5d7',6)
    mouth=sh*(.7+.27*profile)
    if jaw>.05:
        width=(6.5 if mood!='surprise' else 4.5)+2*cos(ph*2)*jaw
        p.dot(mouth,-189+jaw,width,INK,1.5+5.9*jaw)
        if jaw>.46:
            p.dot(mouth,-187+3*jaw,width*.66,'#c56556',2*jaw)
        if mood=='happy' and jaw>.25:
            p.line([(mouth-width*.55,-191),(mouth+width*.55,-191)],PAPER,1.7)
    elif mood=='happy':
        joy=perf.smile if perf else 1.
        p.line(_bezier((mouth-8-joy,-191-2*joy),(mouth,-185+4*joy),
                       (mouth+8+joy,-191-2*joy)),INK,3.4,True)
    elif mood in ('sad','angry','worry'):
        p.line(_bezier((mouth-7,-186),(mouth,-193),(mouth+7,-186)),INK,3,True)
    elif mood=='surprise':
        p.dot(mouth,-189,4.5,INK,6)
    else:
        tense=perf.palm if perf and mood=='shy' else 0.
        p.line(_bezier((mouth-6+tense,-189),(mouth,-189-4*tense),
                       (mouth+6-tense,-189)),INK,3.4,True)


    if turn>0:
        # Trace both edges along the head ellipse, including the hairline.
        sweep=2*_ease((turn-.04)/.91)-1
        edge=[(42*sweep*cos(a*pi/32),-212+42*sin(a*pi/32)) for a in range(-16,17)]
        p.poly(edge+[(-42*cos(a*pi/32),-212+42*sin(a*pi/32)) for a in range(16,-17,-1)],hair)


def _umbrella(p,bob):
    p.oy += bob
    p.line([(51,-284),(51,-125)],'#66513d',5)
    p.line(_bezier((51,-125),(51,-107),(64,-116)),'#754a2e',6,True)
    p.line([(0,-347),(0,-330)],'#5a432f',5,True)
    p.poly([(-134,-282)]+_bezier((-134,-282),(-104,-341),(0,-340))+
           _bezier((0,-340),(104,-341),(134,-282))+
           [(68,-274),(0,-278),(-68,-274)],'#365577')
    for x0,x1,c in [(-134,-70,'#497fb1'),(-70,0,'#649bc8'),(0,70,'#4e89bc'),(70,134,'#3d729e')]:
        p.poly(_bezier((0,-340),(x0*.8,-337),(x0,-280))+
               _bezier((x0,-280),((x0+x1)/2,-304),(x1,-280))+
               _bezier((x1,-280),(x1*.8,-337),(0,-340)),c)
    for x in (-134,-70,0,70,134):
        p.dot(x,-280,2.5,'#2e4c6c')
    p.oy -= bob


def _limb(p, shoulder, elbow, hand, colour, skin, stripe=None):
    # Two hinged paper pieces and a sleeve cuff.
    sx,sy=shoulder
    ex,ey=elbow
    hx,hy=hand
    p.line([shoulder,elbow,hand],_tone(skin,-14),18,True)
    p.line([(sx,sy),(ex,ey-1),(hx,hy-1)],skin,16,True)
    p.line([shoulder,elbow],colour,25,True)
    dx,dy=ex-sx,ey-sy
    scale=11/max(1,hypot(dx,dy))
    p.line([(ex-dy*scale,ey+dx*scale),(ex+dy*scale,ey-dx*scale)],_tone(colour,-16),4)
    if stripe:
        for t in (.18,.65):
            cx,cy=sx+t*dx,sy+t*dy
            p.line([(cx-dy*scale,cy+dx*scale),(cx+dy*scale,cy-dx*scale)],stripe,5)


def _hand(p,x,y,skin):
    p.dot(x,y+1,10.6,_tone(skin,-16))
    p.dot(x,y-1,10,skin)
    p.dot(x+(7 if x<0 else -7),y-5,4.5,skin)


def _dungarees(p,back,turn=0.):
    # Cotton knit below an indigo bib, with brass buttons and a stitched pocket.
    for y in (-157,-142,-127,-112):
        p.rect(-35,y,33,y+5,'#ffe3a0')
    p.rect(-36,-107,36,-84,'#263955',6)
    p.rect(-36,-110,36,-89,'#324a67',4)
    for i in (-1,1):
        p.line([(i*22,-174),(i*(18-35*turn),-135)],'#293e59',11)
        p.line([(i*21,-172),(i*(17-34*turn),-135)],'#455c74',3)
    p.rect(-25,-146,25,-104,'#304964',4)
    p.line([(-23,-142),(23,-142)],'#526983',2)
    p.rect(-35,-106,35,-100,'#253b53')
    if back:
        return
    for i in (-1,1):
        p.dot(i*18,-140,4.8,'#172d45')
        p.dot(i*18,-141,3.8,'#f6c56e')
        p.dot(i*18-1,-142,1.1,PAPER)
    p.poly([(-13,-132),(13,-132),(13,-118),(0,-113),(-13,-118)],'#456382')
    p.line([(-12,-130),(12,-130)],'#a1abb0',1.7)
    p.rect(4,-132,10,-126,'#bd573e')


def _uniform(p,who,top,pose,turn=0.):
    if pose=='raincoat':
        p.line([(0,-164),(0,-62)],'#c78620',2)
        for yb in range(-145,-65,24):
            p.dot(6,yb,2.8,'#f6e8bc')
        p.rect(-44,-72,44,-66,'#ffdf86')
        for i in (-1,1):
            p.line([(i*15,-105),(i*30,-110)],'#bb801c',4,True)
        return
    if who=='me':
        _dungarees(p,pose=='back',turn)
        return
    if pose=='back':
        return
    if who in ('guard','teacher','girl','boy','mint','red','violet','dad'):
        for i in (-1,1):
            p.poly([(i*3,-164),(i*19,-176),(i*24,-168),(i*13,-153)],PAPER)
    if who=='teacher':
        p.poly([(-4,-164),(-14,-140),(-5,-136),(3,-159),(13,-141),(19,-148),(6,-165)],'#2f7371')
        p.dot(1,-163,6,'#3c8880')
        p.rect(-34,-102,33,-93,'#94604b')
        p.rect(-6,-103,6,-92,'#e2b564',2)
        p.rect(-3,-101,3,-94,'#996049')
        for y in [-129,-113]:
            p.dot(0,y,2.5,'#967664')
    elif who=='dad':
        p.line([(0,-164),(0,-88)],'#304967',2)
        p.rect(11,-147,30,-128,'#36536e',2)
        p.rect(12,-146,29,-142,'#809aab',2)
        for y in (-150,-126,-102):
            p.dot(-3,y,2,'#d9d1bd')
    elif who=='aunt':
        p.poly([(-18,-171),(0,-143),(18,-171)],'#f6dfb7')
        p.line([(0,-143),(0,-88)],'#744432',2)
        for y in (-136,-115,-97):p.dot(5,y,2.5,'#f2c58a')
        _flower(p,-19,-128,8)
    elif who=='gran':
        p.line([(-13,-172),(0,-159),(17,-174)],'#edc388',6)
        p.line([(0,-158),(13,-142),(13,-89)],'#663841',3)
        for y in (-140,-120,-100):
            p.line([(7,y),(18,y)],'#ffda9c',3,True)
        _flower(p,-20,-134,9)
    elif who=='mom':
        p.poly([(-19,-173),(0,-164),(19,-173),(10,-89),(-10,-89)],'#efdaad')
        for i in (-1,1):
            p.poly([(18*i,-172),(25*i,-149),(17*i,-145),(22*i,-139),(10*i,-116)],'#73a196')
        p.line([(-18,-170),(2,-158),(17,-171)],'#bc533a',10)
        p.poly([(0,-158),(11,-163),(25,-142),(12,-144)],'#dc744b')
        p.dot(5,-159,5,'#db6c44')
    elif who=='principal':
        p.poly([(-20,-175),(0,-164),(20,-175),(0,-111)],'#f4e7c5')
        p.poly([(-4,-165),(4,-165),(6,-128),(0,-118),(-6,-128)],'#a84c3d')
        p.dot(0,-105,3,'#d5ad69')
        p.rect(17,-133,31,-130,'#ece7ce')
    elif who=='cook':
        for i in [-1,1]:p.line([(i*22,-173),(i*20,-135)],'#f8e8cb',8)
        p.rect(-31,-153,31,-85,'#fff2cd',5)
        p.rect(-15,-126,15,-105,'#ce7754',2)
    elif who=='guard':
        p.poly([(-6,-164),(6,-164),(8,-124),(0,-115),(-8,-124)],'#2c354e')
        p.rect(-35,-99,35,-88,'#39363b')
        p.rect(-7,-97,7,-89,GOLD)
    elif who=='boy':
        p.line([(-29,-156),(0,-135),(29,-156)],'#274b6b',5)
        p.line([(-29,-149),(0,-128),(29,-149)],'#bad4de',3)
        p.rect(-35,-99,33,-94,'#345a7d')
    elif who=='fat':
        for x,col in [(-23,'#e2a35e'),(0,'#f0ce84'),(23,'#e2a35e')]:
            p.poly([(x,-155),(x+12,-139),(x,-123),(x-12,-139)],col)
        p.line([(-36,-152),(-12,-124),(12,-152),(36,-124)],'#8c472e',1.5)
        p.rect(-44,-99,42,-94,'#94482f')
    elif who=='girl':
        p.line([(-15,-164),(0,-155),(15,-164)],'#d25d42',5)
        p.dot(0,-155,5,'#f08b55')
        for y in (-142,-128,-114):
            p.dot(0,y,2.4,'#efe1b8')
        p.rect(-34,-103,32,-98,'#26665c')
    elif who=='mint':
        p.line([(-35,-133),(31,-154)],'#def0b8',8)
        p.line([(-35,-123),(31,-144)],'#49734b',4)
    elif who=='violet':
        p.line([(0,-155),(0,-92)],'#704874',3)
        for y in (-149,-130,-111):
            p.dot(0,y,3,'#fff1c0')
    elif who=='red':
        p.rect(-35,-114,33,-108,'#e6936d')
        p.dot(0,-161,4,'#dbab55')
    else:
        p.rect(8,-150,27,-131,_tone(top,-19),2)
        p.rect(8,-150,27,-146,_tone(top,-36))
        p.rect(10,-144,24,-133,_tone(top,-12))


def _ease(u):
    u=max(0,min(1,u))
    return u*u*(3-2*u)


def _sweep(u,lag=0):
    """Anticipation, the main stroke, then an overshoot and a soft return."""
    u=(u-lag)/(1-lag)
    return -.085*_ease(u/.17)+1.15*_ease((u-.15)/.57)-.065*_ease((u-.72)/.28)


def _mix(a,b,t):
    return (a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)


def _foot(cycle,run,stride):
    """Displacement relative to the pelvis, lift and shoe rotation.

    During stance the heel cancels the travelled distance. During swing the
    cubic return hits the next mark at matching velocity without a skid.
    """
    contact=.38 if run else .54
    q=(cycle-contact)/(1-contact)
    bend=_ease(q)
    arc=sin(pi*max(0,q))
    progress=contact*.5-cycle+bend
    lift=(28 if run else 14)*arc**1.65
    pitch=(23 if run else 15)*sin(2*pi*max(0,q))*arc
    return stride[0]*progress,stride[1]*progress,lift,pitch


def _steps(p,who,ph,walking,run,dx,dy,stride=(43.,0.),weight=1.,*,
           sock=0,crouch=0.,direction=1,pivot=None):
    for i in (-1,1):
        offset=16 if who=='fat' else 13
        cycle=(ph/TAU+(.5 if i>0 else 0))%1
        step,depth,lift,tilt=_foot(cycle,run,stride) if walking else (0.,)*4
        step,depth,lift,tilt=(v*weight for v in (step,depth,lift,tilt))
        if pivot is not None:
            # First load the left shoe, then plant the right one for the turn.
            q=_ease((pivot-(.31 if i==1 else .49))/.23)
            lift+=12*sin(pi*q)
            tilt+=i*17*sin(pi*q)
            step+=i*5*sin(pi*q)
            depth+=i*3*sin(pi*q)
        # Offset the two foot lanes in depth for oblique crossings.
        if walking:depth+=i*min(5.,abs(stride[0])*.065)*weight
        hip=(i*offset+dx,-91+dy)
        shoe=(i*(offset+3)+step,-8-lift+depth)
        knee=(hip[0]+(shoe[0]-hip[0])*.49+direction*lift*.63+i*(2.7+lift*.1+.37*crouch),
              -48+(dy+depth)*.5-lift*.60)
        # End the trouser cuff at the ankle, above the shoe's sole.
        ankle=(shoe[0],shoe[1]-9)
        p.line([hip,knee,ankle],NAVY if i==1 else '#2c3850',21,True)
        p.line([knee,ankle],'#33445d' if i==1 else '#2c394e',19,True)
        p.line([(shoe[0],shoe[1]-13),(shoe[0],shoe[1]-2)],'#f5e6c7',16)
        p.joint(*shoe,0,-abs(tilt)*.1,direction*tilt)
        if i==sock:
            p.rect(shoe[0]-10,shoe[1]-4,shoe[0]+12,shoe[1]+7,'#f5e6c7',5)
            p.joint()
            continue
        p.rect(shoe[0]-11,shoe[1]-4,shoe[0]+13,shoe[1]+7,'#a74231' if who=='me' else '#302832',3)
        p.rect(shoe[0]-11,shoe[1]+5,shoe[0]+13,shoe[1]+7,'#f3dfbb' if who=='me' else '#1f2029')
        p.joint()


def _swing_arm(sx,sy,i,ph,running):
    swing=i*cos(ph-.18)
    upper=.16*i+(.67 if running else .39)*swing
    lower=.12*i+(.69 if running else .48)*i*cos(ph-.56)+(1.32 if running else .29)
    # The near palm rises as the opposite shoulder recedes.
    lower+=.08*sin(2*ph-.3)
    mid=(sx+34*sin(upper),sy+34*cos(upper))
    depth=.5+.5*i*cos(ph-.38)
    tip=(mid[0]+(31 if running else 35)*sin(lower),mid[1]+37*cos(lower)-6*depth)
    return mid,tip



def _gesture(perf, seated, i, w, shoulder, elbow, hand, dx, dy, pose, a, clock):
    """Local targets for the working hand, supporting hand and resting arm."""
    if not perf:return elbow,hand
    f=perf.palm
    side=perf.side
    active=i==side
    kind=perf.variant
    sx,sy=shoulder
    if kind=='study':
        if pose=='write' and i==1:
            # Do not replace a writing hand with an empty hand during a glance.
            hand=_mix(hand,(24+dx,-146+dy*.36),perf.pen)
            elbow=_mix(elbow,(51+dx,-134+dy*.56),perf.pen)
        return elbow,hand
    if kind=='pass':
        if i==-1:
            hand=_mix((sx-4,sy+66),(-7+dx,-123+dy),perf.palm)
            elbow=_mix((sx-7,sy+33),(-46+dx,-123+dy),perf.palm)
        return elbow,hand
    if kind=='signal':
        if i<0 and pose in ('wave','raise','point'):
            hand=_mix(hand,(-26+dx,-130) if seated else (sx-8,sy+61),.88*f)
        return elbow,hand
    # Keep both wrists above the edge of the desk. Forearms project forward.
    if seated:
        elbow=(sx+i*7,sy+28)
        hand=(i*(w-10)+1.9*sin(clock-.34*i),-129)
    elbow0=(sx+8*i,sy+31)
    def to(tip,bend,q):
        return _mix(elbow,bend,q),_mix(hand,tip,q)
    if kind in ('explain','confide','offer','insist'):
        if active:
            if kind=='confide':
                tip=(i*12+dx,-150+dy)
                bend=(sx+3*i,sy+34)
            elif kind=='insist':
                tip=(i*76+dx,-184+dy)
                bend=(sx+25*i,sy+16)
            elif kind=='offer':
                tip=(i*88+dx,-155+dy)
                bend=(sx+20*i,sy+25)
            else:
                tip=(i*60+dx,-178+dy)
                bend=(sx+24*i,sy+18)
            mid,end=to(tip,bend,f)
            return mid,(end[0]+i*12*sin(pi*f),end[1]-6*sin(pi*f))
        return to((i*(18 if seated else 25)+dx,-133+dy*.26),elbow0,perf.second)
    if kind in ('withdraw','clasp'):
        q=f if active else perf.second
        y=(-132 if seated else -112)+(-2 if active else 8)
        tip=(dx+i*(9 if seated else 6),y+dy*.33)
        mid,end=to(tip,(i*(w+2)+dx,sy+36),q)
        return mid,(end[0],end[1]-8*sin(pi*q))
    if kind=='collar' and active:
        mid,end=to((i*15+dx,-152+dy),(sx+8*i,sy+33),f)
        return mid,(end[0]+i*6*sin(pi*f),end[1]-7*sin(pi*f))
    if kind=='phone' and active:
        return to((i*75+dx,-102+dy),(sx+26*i,sy+26),f)
    if kind=='greet' and active:
        # Return a wave after seeing it. First the elbow, then the wrist.
        q=_ease((f-.14)/.82)
        end=(i*(73+12*sin(clock*3.6))+dx,-201+dy+4*sin(clock*3))
        return _mix(elbow,(i*64+dx,sy-4),f),_mix(hand,end,q)
    if kind=='startle':
        return to((i*57+dx,-150+dy),(sx+i*16,sy+27),f if active else perf.second)
    if active and kind=='listen':
        if seated:
            return to((i*17+dx,-138+dy*.3),(sx+5*i,sy+31),f)
        return to((i*23+dx,-129+dy),elbow0,f)
    if not seated:
        return to((sx+i*17,sy+66),(sx+i*13,sy+33),.72*f)
    return elbow,hand


def _act(p,who,w,top,skin,pose,mood,prop,ph,a,seated,b,pulse,dx,dy,lean,weight,clock,perf,pivot,blend=None,measure=False):
    """Pose shoulder, elbow, wrist and grasp in sequence, then return the front layers."""
    e,h=_sweep(a),_sweep(a,.12)
    hands=[]
    item=None
    for side in (-1,1):
        i=side
        sx,sy=p.world(i*(w+3),-159)
        shoulder=(sx,sy)
        base=(sx+i*5,sy+29)
        rest=(i*(w+4)+dx*.45,-130) if seated else (sx+i*7,sy+72)
        elbow=(base[0]+i*1.6*b,base[1])
        hand=(rest[0]+i*2.7*b,rest[1]+(0 if seated else 2*sin(ph-.4)))
        if pose in ('run','walk','raincoat','bag','umbrella'):
            # Arms oppose the stepping leg. Forearm trails the shoulder,
            # with the elbow kept flexed through the running backswing.
            running=pose=='run'
            mid,tip=_swing_arm(sx,sy,i,ph,running)
            elbow=_mix(elbow,mid,weight)
            hand=_mix(hand,tip,weight)
        if pose=='run' and prop=='shelter':
            elbow=(i*66+dx,-205+dy+3*sin(ph+i))
            hand=(i*28+dx+9,-259+dy+3*sin(ph-.4))
        elif pose in ('raise','wave') and i==1:
            # The elbow leads the palm, which unfolds in an outward arc.
            e=-.045*_ease(a/.12)+1.085*_ease((a-.11)/.74)-.04*_ease((a-.85)/.15)
            h=-.035*_ease(a/.17)+1.059*_ease((a-.16)/.76)-.024*_ease((a-.92)/.08)
            upper=.12+2.60*e+.095*sin(ph-.53)*e
            lower=.04+(2.94+.61*sin(ph-.55) if pose=='wave' else 2.95+.09*sin(ph))*h
            length=34+13*e
            elbow=(sx+length*sin(upper),sy+length*cos(upper))
            length=14+35*h if seated else 38+11*h
            hand=(elbow[0]+length*sin(lower),elbow[1]+length*cos(lower))
        elif pose in ('point','give','reach') and i==1:
            transfer=pose!='point'
            x,y=(93,-144) if transfer else (101+2*sin(clock-.6),-163+5*b)
            if transfer:rest=(22+dx,-142+dy)
            elbow=_mix(base,(68,-129 if transfer else -155+2*b),e)
            if transfer:
                # Share one endpoint and avoid wrist recoil through a partner.
                e=_ease(a)
                h=_ease((a-.065)/.935)
                elbow=_mix(base,(68,-129),e)
            hand=_mix(rest,(x,y),h)
            hand=(hand[0]+(0 if transfer else 9)*sin(pi*h),hand[1]-(11 if transfer else 16)*sin(pi*h))
            if transfer and prop:
                item=(prop,hand[0],hand[1]-2,0)
        elif pose in ('give','reach') and i==-1:
            hand=_mix((-20+dx,-137+dy),rest,h)
        elif pose=='bow':
            hand=_mix(rest,(73,-53) if i==1 else (-12,-77),h)
            elbow=_mix(base,(64,-91) if i==1 else (-28,-111),e)
        elif pose=='cry':
            elbow=_mix(base,(i*51+dx,-159+dy),e)
            hand=_mix(rest,(i*23+dx,-185+dy+5*sin(2*ph+i)),h)
        elif pose=='clap':
            distance=1-abs(cos(ph/2))**5
            elbow=_mix(base,(i*(36+14*distance)+dx,-125+dy+3*sin(ph)),e)
            hand=_mix(rest,(i*(8+33*distance)+dx,-147+dy+3*cos(ph)+i*3),h)
        elif pose=='shrug':
            elbow=_mix(base,(i*61,-133+dy),e)
            hand=_mix(rest,(i*82,-162+4*b+3*i),h)
        elif pose=='talk' and i==1 and not perf:
            emphasis=(.38+.18*b+.13*sin(clock*2.35-.7)+.34*pulse)*h
            elbow=_mix(base,(58+7*pulse,-131+dy-8*pulse),e*.85)
            hand=_mix(rest,(77+5*sin(clock*2),-159+5*sin(clock*2.35-.8)),emphasis)
            hand=(hand[0]+7*sin(pi*emphasis),hand[1])
        elif pose=='sleep':
            elbow=_mix(base,(i*45,-136),e)
            hand=_mix(rest,(i*12,-130),h)
        elif pose=='write':
            elbow=(i*45+dx*.5+2*sin(ph),-130)
            pen=ph*3.0
            hand=(15+10*sin(ph-.2)+2.4*sin(pen),-133+3*cos(pen*2)) if i==1 else (-30,-128)
        elif pose in ('hold','read'):
            y0=-124 if seated else -97
            y=y0+(-147-y0)*h+dy*.6+2*b
            reach={'bottle':13,'flower':15,'bread':20,'money':24,'book':28}.get(prop,25)
            elbow=(i*(w+9)+dx,-129+dy+4*sin(ph+.25))
            hand=(i*reach+dx,y+2)
            if perf and pose=='read':
                angle=2.2*b+8*(perf.palm-.45)
                x=dx+perf.side*8*perf.palm
                y+=4-10*perf.palm
                hand=(x+i*reach,y+2+i*reach*sin(angle*pi/180))
                item=(prop or 'book',x,y,angle)
            else:
                item=(prop or 'paper',dx,y,2.5*b)
            if prop in ('mic','broom','mop'):
                hand=rest
                if i==1:
                    if prop in ('broom','mop'):
                        ang=11*sin(ph-.33)
                        hand=(48+10*sin(ph)+dx,-138+3*abs(sin(ph)))
                        item=(prop,*hand,ang)
                    else:
                        hand=_mix((46,-107),(22+dx,-157+2*b+dy),h)
                        item=(prop,*hand,-22)
            elif prop=='bread' and mood=='shut':
                # The right hand brings a piece to the mouth, then returns.
                take=_ease((a-.32)/.68)*(.5-.5*cos(ph))
                item=(prop,dx-8*take,y,2.5*b)
                if i==1:hand=_mix(hand,(8+dx,-182+dy),take)
        if pose=='umbrella' and i==1:
            elbow=(56+dx,-138+dy)
            hand=(51+dx,-154+dy)
        if pose=='bag':
            elbow=(61*i+dx,-202+dy)
            hand=(49*i+dx,-268+dy+2*sin(ph-.4))
        elbow,hand=_gesture(perf,seated,i,w,shoulder,elbow,hand,dx,dy,pose,a,clock)
        if pivot is not None:
            twist=sin(pi*_ease((pivot-.3)/.41))
            elbow=(elbow[0]+i*9*twist,elbow[1]-4*twist)
            hand=(hand[0]+i*15*twist,hand[1]-(11+5*i)*twist)
        if measure:
            hands.append((elbow,hand))
            continue
        if blend:
            previous,q=blend
            old_elbow,old_hand=previous[(i+1)//2]
            elbow=_mix(old_elbow,elbow,_ease(q*1.17))
            hq=_ease(q)
            hand=_mix(old_hand,hand,hq)
            if pose=='hold' and item and i==1:
                name,ox,oy,angle=item
                ox+=(previous[0][1][0]+old_hand[0])*.5*(1-hq)
                oy+=((previous[0][1][1]+old_hand[1])*.5-oy)*(1-hq)
                item=(name,ox,oy,angle)
        # The body transform was consumed by the shoulders. Arm paths are in
        # stage coordinates, so the handoff and writing points stay precise.
        p.joint()
        if pose=='point' and i==1:
            p.line([hand,(hand[0]+16*h,hand[1]-2)],skin,7,True)
        _limb(p,shoulder,elbow,hand,top,skin,'#ffe3a0' if who=='me' and pose!='raincoat' else None)
        hands.append(hand)
        p.joint(0,-92,dx,dy,lean)
    return hands,item



def _stance(pose,mood,ph,clock,a,gaze,weight,pulse,perf,pivot):
    walking=pose in ('walk','run','bag','umbrella','raincoat')
    run=pose=='run'
    b=sin(clock)
    e=_sweep(a)
    # Hip weight shifts onto the planted leg. The vertical compression on
    # contact is followed by a lift at toe-off, twice per gait cycle.
    shift=sin(clock*.5-.72)
    dx,dy,lean=2.2*b+1.05*shift,2.2*cos(clock-.45),1.65*sin(clock-.3)+.74*shift
    if pose in ('stand','sit','back','read','hold','nod'):
        lean+=1.15*sin(1.7*clock-.94)
        dy+=.7*cos(2*clock-.75)
    if walking:
        dx+=weight*(-(5.5 if run else 4.1)*sin(ph-.12)-dx)
        dy+=weight*((7.1 if run else 3.6)*cos(2*ph-(1.7 if run else .38))-(4 if run else 0)-dy)
        lean+=weight*((7.2 if run else 2.5)+2.1*sin(ph-.52)-lean)
    elif pose in ('give','reach','point'):
        lean+=4*e
    elif pose in ('raise','wave','shrug'):
        dy-=5*e
        lean-=3.2*e
    elif pose=='cry':
        dy+=4+2.2*sin(2*ph)
        lean-=2+2*b
    elif pose=='bow':
        dy+=27*e
        lean+=22*e
        dx+=6*e
    elif pose=='sleep':
        dy+=15*e
        lean-=7*e
    elif pose=='talk':
        dy+=1.4*sin(clock*2.7)+pulse*2.2
        lean+=1.8*sin(clock*2)+2.4*pulse
    elif pose=='clap':
        dy+=2.2*cos(ph)
        lean+=1.3*sin(ph)
    elif pose=='nod':
        dy+=7*sin(pi*a)**2
    elif pose=='write':
        lean+=3+1.2*sin(ph-.34)
    if perf:
        dx=.56*dx+perf.pelvis
        dy=.65*dy+perf.compress
        lean=(.42*lean if pose in ('stand','sit','talk') else .8*lean)+perf.lean
    if pivot is not None:
        load=sin(pi*_ease((pivot-.2)/.35))
        push=sin(pi*_ease((pivot-.43)/.34))
        dx+=-8*load+9*push
        dy+=5*load+4*push
        lean+=-4*load+6*push
    # Eyes move first. The head follows and settles after the arm has moved.
    dart=_ease((sin(clock*2.0-.4)+.18)*3.7)
    look=gaze if gaze is not None else {'left':-1,'right':1}.get(mood)
    if look is None:
        if walking:look=.63*weight+(dart-.49)*.71*(1-weight)
        elif pose in ('point','give','reach'):look=.85*e
        elif pose in ('write','read'):look=.46*sin(ph-.4)
        else:look=(dart-.49)*.71
    tilt=lean*.5+4.8*look+2.1*sin(clock-.78)
    down=1 if mood in ('sad','shy','worry') or pose in ('read','write','cry') else 0
    dip=3.2*down
    if walking:
        tilt+=weight*2.4*sin(ph-.85)+(1-weight)*1.6*sin(1.43*clock-1.2)
        dip+=weight*(2.0 if run else 1.2)*sin(2*ph-1.33)+(1-weight)*1.75*sin(1.65*clock-.85)
    elif pose in ('stand','sit','back','hold','read'):
        dip+=1.75*sin(1.65*clock-.85)
        tilt+=1.6*sin(1.43*clock-1.2)
    if pose=='talk':
        dip+=2.6*sin(clock*2.6-.44)+2.4*pulse
        tilt+=3.3*sin(clock*2-.57)
    elif pose=='write':dip+=2+1.9*cos(ph)
    elif pose in ('raise','wave'):tilt-=6*e
    elif pose=='sleep':
        dip+=21*e
        tilt-=20*e
    elif pose=='bow':
        dip+=18*e
        tilt+=9*e
    elif pose=='nod':
        dip+=13*sin(pi*a)**2
        tilt+=5*sin(pi*a)
    elif pose=='shrug':tilt+=9*e
    elif pose=='cry':tilt+=4*sin(ph+.6)
    elif mood=='surprise':dip-=5*e
    blink=1-_ease((abs((clock+.33)%TAU-pi)-.055)/.19)
    if perf:
        tilt+=perf.cant
        dip+=perf.chin
        blink=max(blink,perf.blink)
    if pivot is not None:
        dip+=6*sin(pi*_ease((pivot-.21)/.39))
        tilt+=5.2*sin(pi*_ease((pivot-.31)/.37))
    return dx,dy,lean,look,tilt,dip,down,blink


@lru_cache(maxsize=24)
def _sprite(who,s,pose,mood,ph,flip,badge,prop,clock,a,jaw,gaze,seated,sub,stride,weight,pulse,turn,perf,pivot,transition):
    skin,hair,top,cut=CAST.get(who,CAST['boy'])
    if who in ('teacher','guard','mom','principal','cook','dad','gran','uncle','nan','aunt'):s*=1.22
    half=153 if pose in ('umbrella','raise','wave','give','reach') else 135
    p=_Cut(half,369 if pose=='umbrella' else 324,s)
    torso=1-_ease((pivot-.34)/.34) if pivot is not None else turn
    p.width_factor=1-.32*sin(pi*torso)**2
    walking=pose in ('walk','run','bag','umbrella','raincoat')
    run=pose=='run'
    w=46 if who=='fat' else 36
    b=sin(clock)
    values=_stance(pose,mood,ph,clock,a,gaze,weight,pulse,perf,pivot)
    blend=None
    if transition:
        (before,expression,mirror,phase,held,amount,eyes,strength,previous),q=transition
        if eyes is not None and mirror:eyes=-eyes
        if amount is None:amount=1.
        rhythm=clock if before in ('sit','stand','back','nod','sleep','bow','give','reach') else TAU*phase
        old=_stance(before,expression,rhythm,clock,amount,eyes,strength,pulse,previous,None)
        p.joint(0,-92,*old[:3])
        arms,_=_act(p,who,w,top,skin,before,expression,held,rhythm,amount,seated,
                    b,pulse,*old[:3],strength,clock,previous,None,measure=True)
        p.joint()
        blend=(arms,q)
        # Move the eyes first. The arms can finish after the torso has settled.
        values=tuple(v+(z-v)*_ease(q*rate) for v,z,rate in zip(
            old,values,(1.09,1.09,1.07,1.8,1.28,1.18,1.3,1.6)))
    dx,dy,lean,look,tilt,dip,down,blink=values
    if pose=='raincoat':top='#eeb92d'
    if pose=='umbrella':
        p.joint(51,-154,dx,dy,1.4*sin(ph-.6))
        _umbrella(p,0)
        p.joint()
    p.width_factor=1.
    _steps(p,who,ph,walking,run,dx,dy,stride,weight,pivot=pivot)
    p.width_factor=1-.32*sin(pi*torso)**2
    p.joint(0,-92,dx,dy,lean)
    if run and prop=='satchel':
        bounce=5*sin(2*ph-1.6)
        p.rect(-56,-164+bounce,38,-76+bounce,'#763921',12)
        p.rect(-54,-163+bounce,-25,-80+bounce,'#bc5733',9)
        p.rect(-55,-129+bounce,-37,-99+bounce,'#ed9d54',5)
    if pose=='raincoat':
        p.rect(-52,-276,52,-148,'#c88f27',46)
        p.rect(-50,-274,50,-164,'#ffd44e',45)
    if who in ('teacher','mom','gran','nan','aunt') or pose=='raincoat':
        skirt={'teacher':'#455765','mom':'#77483e','gran':'#544157','nan':'#574038','aunt':'#563c43'}.get(who,top)
        hem=-4.4*sin(ph-1.1)*weight if walking else 1.2*sin(clock-1.1)
        p.poly([(-32,-122),(32,-122),(49+hem,-57),(-49+hem,-57)],skirt)
        if who in ('teacher','mom','gran','nan','aunt'):
            for i in (-1,1):
                p.poly([(i*17,-96),(i*27+hem,-57),(i*17+hem,-57)],_tone(skirt,-13))
    p.rect(-w,-173,w,-85,_tone(top,-19),9)
    p.rect(-w,-175,w-2,-89,top,8)
    p.rect(-w+2,-97,w-3,-92,_tone(top,6))
    p.rect(-13,-184,13,-164,_tone(skin,-17),5)
    _uniform(p,who,top,'back' if torso>=.5 else 'stand' if pose=='back' else pose,torso)
    if run and prop=='satchel':
        for sign in (-1,1):
            p.line([(sign*29,-171),(sign*21,-143),(sign*26,-110)],'#96432b',9)
            p.rect(sign*23-6,-136,sign*23+6,-130,'#f3c565',2)
    if badge and pose!='back':
        p.poly([(6,-148),(27,-148),(31,-122),(19,-129),(7,-122)],'#a63f30')
        p.dot(17,-146,14,'#9d632a')
        p.dot(17,-147,13,'#ffda70')
        p.dot(17,-147,10,'#dd9420')
        _star(p,17,-147,9,'#fff5aa')
    hands,item=_act(p,who,w,top,skin,pose,mood,prop,ph,a,seated,b,pulse,dx,dy,lean,weight,clock,perf,pivot,blend)
    neckx,necky=p.world(0,-174)
    p.joint(0,-174,neckx,necky+174+dip,tilt)
    p.width_factor=1-.12*sin(pi*turn)**2
    face_pose='back' if turn>=1 else 'stand' if pose=='back' else pose
    _face(p,who,skin,hair,cut,mood,face_pose,ph,look,blink,jaw,down,turn,perf)
    p.width_factor=1-.32*sin(pi*turn)**2
    p.joint()
    if item:
        name,x,y,angle=item
        p.joint(x,y,0,0,angle)
        # A transferred object's handedness is independent of its owner.
        if flip and pose in ('give','reach'):p.mirror=x
        _object(p,name,x,y)
        p.mirror=None
        p.joint()
    if pose=='write':
        hx,hy=hands[1]
        p.line([(hx-12,hy+14),(hx+16,hy-20)],'#eca73c',5)
        p.line([(hx+14,hy-18),(hx+18,hy-23)],'#b65340',5)
        p.line([(hx-12,hy+14),(hx-9,hy+10)],'#433230',3)
    if pose=='bag':
        p.joint(0,-270,dx,dy+2*sin(ph-.4),2*sin(ph-.4))
        p.rect(-59,-301,59,-266,'#763728',8)
        p.rect(-58,-306,58,-273,'#ad5438',7)
        p.rect(-22,-311,22,-303,'#743e29',4)
        p.rect(-56,-291,56,-279,'#d17b51',2)
        for i in (-1,1):
            p.rect(i*31-5,-306,i*31+5,-267,'#763c26',1)
            p.rect(i*31-5,-285,i*31+5,-279,GOLD)
        p.joint()
    for hx,hy in hands:_hand(p,hx,hy,skin)
    if pose=='hold' and prop=='bread' and mood=='shut':
        hx,hy=hands[1]
        p.dot(hx-6,hy-7,4,'#f9d79e')
    return p.finish(flip,sub)


def person(im,x,y,who='me',s=1,pose='stand',mood='neutral',phase=0,flip=False,
           badge=False,prop=None,*,t=None,action=1.0,voice=None,gaze=None,seated=False,
           stride=None,weight=1.,pulse=0.,turn=None,perf=None,pivot=None,transition=None):
    """Draw a puppet at t seconds. phase is a cyclic turn; action is the
    un-eased progress of a single gesture (0..1). voice is 0..1 mouth opening,
    or None for automatic speech on talk poses. gaze is screen-relative -1..1.
    """
    if s<=0:return
    seed=sum((j+1)*ord(c) for j,c in enumerate(who))%113
    # Use continuous time, even in an idle pose. Keep independent breathing,
    # gesture and articulation tracks at the native exposure rate.
    clock=TAU*((phase if t is None else t/(2.65+(seed%7)*.13))+seed/113)
    ph=TAU*phase
    if pose in ('sit','stand','back','nod','sleep','bow','give','reach'):
        ph=clock
    if voice is None:voice=.78*sin(TAU*phase)**2 if pose=='talk' else 0
    a=1 if action is None else max(0,min(1,action))
    jaw=max(0,min(1,voice))
    look=None if gaze is None else max(-1,min(1,gaze))*(-1 if flip else 1)
    sub=(x-round(x),y-round(y))
    stride=stride or ((79.,0.) if pose=='run' else (43.,0.))
    turn=float(pose=='back') if turn is None else turn
    _stamp(im,x,y,_sprite(who,float(s),pose,mood,ph,bool(flip),bool(badge),
                          prop,clock,a,jaw,look,seated or pose=='sit',sub,stride,weight,pulse,turn,perf,pivot,transition))


@lru_cache(maxsize=64)
def _furniture(s,prop,seat=False):
    p=_Cut(115,186,s)
    if seat:
        for i in (-1,1):
            p.rect(i*37-4,-155,i*37+4,-4,'#714930')
            p.rect(i*37-4,-155,i*37-2,-4,'#956541')
        p.rect(-45,-165,45,-149,'#785035',1)
        p.rect(-45,-165,45,-162,'#966343')
        p.rect(-43,-89,43,-78,'#875932')
    else:
        for i in (-1,1):
            p.rect(i*72-4,-85,i*72+4,0,'#78492d')
            p.rect(i*72-4,-31,i*72-2,0,'#94603c')
        p.rect(-82,-107,82,-24,'#855535')
        p.rect(-82,-102,82,-30,'#b68050')
        p.rect(-82,-101,82,-96,'#a67043')
        p.poly([(-84,-102),(-80,-122),(80,-122),(84,-102)],'#d6a36c')
        p.line([(-83,-103),(83,-103)],'#e4b67e',2)
        p.rect(-36,-114,36,-110,'#593a25')
        p.rect(-35,-114,35,-112,'#35251d')
        for xx,yy,ll in [(-73,-82,21),(11,-77,15),(53,-41,17),(-26,-53,24)]:
            p.line([(xx,yy),(xx+ll,yy)],'#b07a49',1)
        if prop in ('book','red','stack'):
            for j in range(3 if prop=='stack' else 1):
                y=-105-6*j
                c=('#a83f2f','#3c6980','#e1aa44')[j]
                p.rect(-74,y-5,-29,y,c)
                p.rect(-72,y-5,-29,y-1,PAPER)
                p.poly([(-74,y-5),(-72,y-16),(-29,y-16),(-29,y-5)],c)
                p.rect(-68,y-13,-51,y-10,'#f1ce98')
        elif prop=='paper':
            p.poly([(-32,-121),(31,-121),(35,-105),(-36,-105)],PAPER)
            for j in range(3):
                p.line([(-24,-118+j*4),(12,-118+j*4)],'#ae9e86',1)
        elif prop=='papers':
            for j in range(4):
                x=-46+j*30
                t=2*(2*(j%2)-1)
                p.poly([(x-12,-109),(x-12+t,-129),(x+11+t,-129),(x+12,-109)],PAPER)
                p.line([(x-8,-123),(x+6,-123)],'#a79681',1)
                p.line([(x-8,-118),(x+8,-118)],'#a79681',1)
        elif prop in ('bottle','money','bag','bread','flower','ball'):
            if prop=='bag':
                _object(p,prop,80,-69)
            else:
                h={'bottle':25,'bread':15,'ball':22,'money':16,'flower':15}[prop]
                _object(p,prop,-55,-108-h)
    return p.finish()


def chair(im,x,y,s=1):
    if s>0:
        _stamp(im,x,y,_furniture(round(float(s),3),None,True))


def desk(im,x,y,s=1,prop='book'):
    if s>0:
        _stamp(im,x,y,_furniture(round(float(s),3),prop))

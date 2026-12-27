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
write, cry, clap, sleep, shrug, back, umbrella, bag, raincoat, hold.
Use pose='hold' with prop='paper', 'book', 'money', 'bread', 'mic', 'broom',
'ball', 'bottle', 'bag', or 'flower'. Use badge=True for the gold medal.
flip=True mirrors the whole figure (default points to the right).
Moods: neutral, happy, sad, angry, shy, surprise, shut, left, right, worry.
"""
from functools import lru_cache
from math import cos, sin, pi, hypot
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
        self.k = 2 if scale < .72 else (3 if scale < 1.8 else 4)
        self.im = Image.new('RGBA', (2*half*self.k, (height+12)*self.k))
        self.d = ImageDraw.Draw(self.im)
        self.half, self.height, self.scale = half, height, scale
        self.ox = self.oy = 0

    def pt(self, x, y):
        return round((self.half+self.ox+x)*self.k), round((self.height+self.oy+y)*self.k)

    def poly(self, points, col):
        self.d.polygon([self.pt(x,y) for x,y in points], col)

    def rect(self, x, y, right, bottom, col, radius=0):
        box = [self.pt(x,y), self.pt(right,bottom)]
        if radius:
            self.d.rounded_rectangle(box, round(self.k*radius), col)
        else:
            self.d.rectangle(box, col)

    def dot(self, x, y, r, col, ry=None):
        ry = ry if ry is not None else r
        self.d.ellipse([self.pt(x-r,y-ry),self.pt(x+r,y+ry)],col)

    def line(self, points, col, width, caps=False):
        self.d.line([self.pt(x,y) for x,y in points],col,max(1,round(width*self.k)),joint='curve')
        if caps:
            for x,y in (points[0], points[-1]):
                self.dot(x,y,width/2,col)

    def finish(self, flip=False):
        # Trim before downsampling to bound cost when composing entire classrooms.
        bounds = self.im.getbbox()
        k = self.k
        x0,y0 = max(0, bounds[0]//k-6), max(0,bounds[1]//k-6)
        x1,y1 = min(self.im.width//k,bounds[2]//k+9),min(self.im.height//k,bounds[3]//k+10)
        art = self.im.crop((x0*k,y0*k,x1*k,y1*k))
        z = self.scale
        size = (max(1, round((x1-x0)*z)), max(1, round((y1-y0)*z)))
        art = art.resize(size, Image.Resampling.LANCZOS)
        anchor = (round((self.half-x0)*z),round((self.height-y0)*z))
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
    if prop == 'flower':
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
    lift = (1.3*sin(ph)) if pose in ('run','walk','wave') else 0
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


def _face(p,person,skin,hair,cut,mood,pose,ph):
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
        for side in (-1,1):
            for j in range(3):
                p.dot(side*(39+3*j),-190+j*14,12-j,hair)
            ribbon = '#d9563e' if person=='girl' else '#f4c65f'
            for d in (-1,1):
                x=side*45
                p.poly([(x,-174),(x+d*12,-180),(x+d*12,-167)],ribbon)
            p.dot(side*45,-174,4,'#f9c76a')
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
    sh = {'left':-5,'right':5}.get(mood,0)
    lower = 4 if mood in ('sad','shy','worry') or pose in ('read','write') else 0
    if person in ('fat','principal'):
        for d in (-1,1):
            p.dot(d*16,-207,14,'#64412d')
            p.dot(d*16,-207,11,skin)
        p.line([(-3,-207),(3,-207)],'#65402e',3)
    if person=='teacher':
        for i in (-1,1):
            p.rect(i*16-14,-217,i*16+14,-197,'#644139',7)
            p.rect(i*16-11.4,-215,i*16+11.4,-199,skin,5)
        p.line([(-3,-209),(3,-209)],'#644139',2.7)
    for i in (-1,1):
        x = i*15+sh
        y = -208+lower
        p.dot(i*25,-196,6, '#e68e75' if mood in ('shy','happy') else _tone(skin,-15), 2.6)
        if person=='me':
            for dx,dy in [(19,-198),(24,-195),(29,-199)]:
                p.dot(i*dx,dy,1.5,'#b7664c')
        if pose=='cry' or mood in ('shut','closed','eyes shut','sleep') or (pose!='talk' and .82<=ph/TAU<.90):
            p.line(_bezier((x-5,y),(x,y+4),(x+5,y)),INK,3,True)
        elif mood=='happy':
            p.line(_bezier((x-5,y+1),(x,y-7),(x+5,y+1)),INK,3.6,True)
        else:
            p.dot(x,y,4.9,INK,5.2)
            p.dot(x-1.3,y-1.3,1.2,PAPER)
        if mood in ('sad','angry','worry','surprise'):
            d = 1 if mood=='angry' else -1 if mood in ('sad','worry') else 0
            p.line([(x-i*4,y-9+d*3),(x+i*5,y-9-d*2)],hair,2.8,True)
        if pose=='cry':
            p.dot(x,y+8+abs(sin(ph))*13,3.1,'#9ac5d7',6)
    mouth=sh*.7
    if pose=='talk':
        p.dot(mouth,-189,7,INK,2+abs(sin(ph))*5)
    elif mood=='happy':
        p.line(_bezier((mouth-9,-193),(mouth,-181),(mouth+9,-193)),INK,3.4,True)
    elif mood in ('sad','angry','worry'):
        p.line(_bezier((mouth-7,-186),(mouth,-193),(mouth+7,-186)),INK,3,True)
    elif mood=='surprise':
        p.dot(mouth,-189,4.5,INK,6)
    else:
        p.line([(mouth-7,-189),(mouth+7,-189)],INK,3.8)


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


def _dungarees(p,back):
    # Cotton knit below an indigo bib, with brass buttons and a stitched pocket.
    for y in (-157,-142,-127,-112):
        p.rect(-35,y,33,y+5,'#ffe3a0')
    p.rect(-36,-107,36,-84,'#263955',6)
    p.rect(-36,-110,36,-89,'#324a67',4)
    for i in (-1,1):
        p.line([(i*22,-174),(i*(-17 if back else 18),-135)],'#293e59',11)
        p.line([(i*21,-172),(i*(-17 if back else 17),-135)],'#455c74',3)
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


def _uniform(p,who,top,pose):
    if pose=='raincoat':
        p.line([(0,-164),(0,-62)],'#c78620',2)
        for yb in range(-145,-65,24):
            p.dot(6,yb,2.8,'#f6e8bc')
        p.rect(-44,-72,44,-66,'#ffdf86')
        for i in (-1,1):
            p.line([(i*15,-105),(i*30,-110)],'#bb801c',4,True)
        return
    if who=='me':
        _dungarees(p,pose=='back')
        return
    if pose=='back':
        return
    if who in ('guard','teacher','girl','boy','mint','red','violet'):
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


@lru_cache(maxsize=180)
def _sprite(who,s,pose,mood,frame,flip,badge,prop):
    skin,hair,top,cut=CAST.get(who,CAST['boy'])
    adult=who in ('teacher','guard','mom','principal','cook')
    if adult:
        s*=1.22
    p=_Cut(149 if pose=='umbrella' else 131,362 if pose=='umbrella' else 323,s)
    ph=TAU*frame/16
    motion=sin(ph)
    walking=pose in ('walk','run','bag','umbrella','raincoat')
    run=pose=='run'
    cycle=(32 if run else 15)*motion if walking else 0
    bob=-(9 if run else 3.5)*abs(motion) if walking else 1.5*motion
    w=46 if who=='fat' else 36
    if pose=='raincoat':
        top='#eeb92d'
    if pose == 'umbrella':
        _umbrella(p,bob)
    # Boots meet the baseline at heel strike.
    for i in (-1,1):
        hip=(i*(16 if who=='fat' else 13),-91+bob)
        # Shorten the trailing step in this almost frontal view. The cutouts
        # should never cross through each other, even at a full sprint.
        lead=i*abs(cycle)*(.62+.38*i*motion)
        lift=(21 if run else 10)*max(0,motion*i) if walking else 0
        shoe=(hip[0]+lead,-8-lift)
        knee=(hip[0]+lead*.5+lift*.7,-48-lift*.5+bob*.3)
        p.line([hip,knee,shoe],NAVY if i==1 else '#2c3850',21,True)
        p.line([(shoe[0],shoe[1]-13),(shoe[0],shoe[1]-5)],'#f5e6c7',16)
        p.rect(shoe[0]-11,shoe[1]-4,shoe[0]+13,shoe[1]+7,'#a74231' if who=='me' else '#302832',3)
        p.rect(shoe[0]-11,shoe[1]+5,shoe[0]+13,shoe[1]+7,'#f3dfbb' if who=='me' else '#1f2029')
    p.oy=bob
    if pose=='raincoat':
        p.rect(-52,-276,52,-148,'#c88f27',46)
        p.rect(-50,-274,50,-164,'#ffd44e',45)
    if who in ('teacher','mom') or pose=='raincoat':
        skirt={'teacher':'#455765','mom':'#77483e'}.get(who,top)
        p.poly([(-32,-122),(32,-122),(49,-57),(-49,-57)],skirt)
        if who in ('teacher','mom'):
            for i in (-1,1):
                p.poly([(i*17,-96),(i*27,-57),(i*17,-57)],_tone(skirt,-13))
    p.rect(-w,-173,w,-85,_tone(top,-19),9)
    p.rect(-w,-175,w-2,-89,top,8)
    p.rect(-w+2,-97,w-3,-92,_tone(top,6))
    p.rect(-13,-184,13,-164,_tone(skin,-17),5)
    _uniform(p,who,top,pose)
    if badge and pose!='back':
        p.poly([(6,-148),(27,-148),(31,-122),(19,-129),(7,-122)],'#a63f30')
        p.dot(17,-146,14,'#9d632a')
        p.dot(17,-147,13,'#ffda70')
        p.dot(17,-147,10,'#dd9420')
        _star(p,17,-147,9,'#fff5aa')
    # Hands follow the forearm endpoints. A centred object is painted
    # between arms and fingers so it really looks grasped.
    hands=[]
    for i in (-1,1):
        sx=i*(w+3)
        elbow=(i*(w+8),-130)
        hand=(i*(w+9),-87)
        if pose=='sit':
            hand=(i*(w+4),-123)
        if walking:
            elbow=(i*(w+10)-i*cycle*.38,-134)
            hand=(i*(w+14)-i*cycle,-92-abs(cycle)*.65)
        if pose=='run':
            elbow=(i*(w+17),-134+motion*9*i)
            hand=(i*(w+24)-cycle*.7*i,-123+motion*35*i)
        if pose in ('raise','wave') and i==1:
            elbow=(58,-206)
            hand=(69+(18 if pose=='wave' else 4)*motion,-264+motion*2)
        if pose=='point' and i==1:
            elbow=(70,-155)
            hand=(101,-164+5*motion)
            p.line([hand,(115,hand[1]-2)],skin,8,True)
        if pose=='cry':
            elbow=(i*50,-164)
            hand=(i*23,-191+4*motion)
        if pose=='clap':
            elbow=(i*43,-127)
            hand=(i*(9+22*abs(motion)),-151+2*motion)
        if pose=='shrug':
            elbow=(i*60,-133)
            hand=(i*81,-161+6*motion)
        if pose=='sleep':
            elbow=(i*40,-135)
            hand=(i*13,-130)
        if pose=='write':
            elbow=(i*47,-134)
            hand=(18+7*motion,-133+2*cos(ph*2)) if i==1 else (-31,-125)
        if pose in ('hold','read'):
            elbow=(i*(w+9),-131)
            hand=(i*25,-137+2*motion)
            if prop in ('bottle','flower'):
                hand=(i*15,-137+2*motion)
            if prop in ('mic','broom'):
                hand=(43,-139+2*motion) if i==1 else (-45,-87)
        if pose=='umbrella' and i==1:
            elbow=(56,-138)
            hand=(51,-154)
        if pose=='bag':
            elbow=(61*i,-202)
            hand=(49*i,-264)
        _limb(p,(sx,-159),elbow,hand,top,skin,'#ffe3a0' if who=='me' and pose!='raincoat' else None)
        hands.append(hand)
    if pose=='write':
        hx,hy=hands[1]
        p.line([(hx-12,hy+14),(hx+16,hy-20)],'#eca73c',5)
        p.line([(hx+14,hy-18),(hx+18,hy-23)],'#b65340',5)
        p.line([(hx-12,hy+14),(hx-9,hy+10)],'#433230',3)
    p.ox = 5 if run else 0
    p.oy += 38 if pose=='sleep' else (4 if pose in ('read','write') else 0)
    _face(p,who,skin,hair,cut,mood,pose,ph)
    p.ox=0
    p.oy=bob
    if pose in ('read','hold'):
        _object(p,prop or 'paper',43 if prop in ('broom','mic') else 0,-139+2*motion)
    if pose=='bag':
        p.rect(-59,-293,59,-258,'#763728',8)
        p.rect(-58,-298,58,-265,'#ad5438',7)
        p.rect(-22,-303,22,-295,'#743e29',4)
        p.rect(-56,-283,56,-271,'#d17b51',2)
        for i in (-1,1):
            p.rect(i*31-5,-298,i*31+5,-259,'#763c26',1)
            p.rect(i*31-5,-277,i*31+5,-271,GOLD)
    for hx,hy in hands:
        _hand(p,hx,hy,skin)
    return p.finish(flip)


def person(im,x,y,who='me',s=1,pose='stand',mood='neutral',phase=0,flip=False,
           badge=False,prop=None):
    """Stamp a character. An entire cycle has sixteen distinct cut-paper poses."""
    if s<=0:
        return
    frame=round(float(phase)*16)%16
    _stamp(im,x,y,_sprite(who,round(float(s),3),pose,mood,frame,bool(flip),bool(badge),prop))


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

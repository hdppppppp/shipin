"""Cut-paper school backdrops, seeded and cached. Every call returns its own RGBA canvas.

The classroom floor begins at 535. The board occupies (40,95)-(475,322) and
the window begins at x=575. The hall has a chalk writing area (242,196)-(620,338).
The schoolyard, park, assembly deck and lunch line accept actors from y=500 down.
"""
from functools import lru_cache
import os
from pathlib import Path
from math import sin, cos, pi, tau
import random
from PIL import Image, ImageFont, ImageDraw
import numpy as np
from locations import ANIMATED, paint as paint_location
from neighborhood import HOUSE_SETS, paint as paint_house

W,H=720,1280
AA=2

@lru_cache(maxsize=48)
def _font(size):
    fonts = [os.getenv("CAMPUS_KAI",""), "C:/Windows/Fonts/simkai.ttf",
             "C:/Windows/Fonts/STKAITI.TTF","/System/Library/Fonts/STKaiti.ttc",
             "/usr/share/fonts/truetype/arphic/ukai.ttc",
             "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
             "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
             "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"]
    for f in fonts:
        if f and Path(f).is_file():
            idx=2 if "noto" in f.lower() and "cjk" in f.lower() and f.lower().endswith(".ttc") else 0
            return ImageFont.truetype(f,size*AA,index=idx)
    raise FileNotFoundError("Set CAMPUS_KAI to a font file with Chinese support, e.g. Kaiti.")

def _q(v):return round(v*AA)
def _path(points):return [(_q(x),_q(y)) for x,y in points]
def _polar(x,y,r,a):return x+r*cos(a), y+r*sin(a)

class _Paint:
    def __init__(self,color):
        self.im=Image.new("RGB",(W*AA,H*AA),color)
        self.d=ImageDraw.Draw(self.im,"RGBA")
        self.r=random.Random(78281)
    def box(self,l,t,r,b,c):
        self.d.rectangle((_q(l),_q(t),_q(r),_q(b)),fill=c)
    def dot(self,x,y,r,c,ry=None):
        ry=r if ry is None else ry
        self.d.ellipse((_q(x-r),_q(y-ry),_q(x+r),_q(y+ry)),fill=c)
    def ring(self,x,y,r,c,w=1):
        self.d.ellipse((_q(x-r),_q(y-r),_q(x+r),_q(y+r)),outline=c,width=_q(w))
    def line(self,pts,c,w=1):
        self.d.line(_path(pts),c,width=_q(w),joint='curve')
    def poly(self,pts,c):self.d.polygon(_path(pts),fill=c)
    def label(self,x,y,v,size,color,width=430):
        if not v:return
        size=min(size,max(10, int(width/max(len(v),1))))
        f=_font(size)
        l,t,r,b=self.d.textbbox((0,0),v,font=f)
        self.d.text((_q(x)-(l+r)/2,_q(y)-(b+t)/2),v,fill=color,font=f)
    def shade(self,l,t,r,b,a=28):
        for i,o in [(0,1),(2,2),(4,3)]:
            self.box(l-i-3,t-i+6,r+i-3,b+i+6,(62,37,23,a//o))
    def star(self,x,y,r,c):
        self.poly([_polar(x,y,r*(.46 if j%2 else 1),j*pi/5-pi/2) for j in range(10)],c)
    def leaf(self,x,y,r,ink,veins,angle=0,outline=False):
        """The school mark, a broad five-lobed Chinese parasol tree leaf."""
        def at(u,v):
            return x+r*(u*cos(angle)-v*sin(angle)), y+r*(v*cos(angle)+u*sin(angle))
        half=[(0,-1),(.19,-.62),(.29,-.32),(.58,-.45),(.96,-.53),
              (.86,-.18),(.53,.16),(.8,.32),(.49,.52),(.16,.52),(0,.42)]
        path=[at(u,v) for u,v in half]+[at(-u,v) for u,v in half[-2::-1]]
        if outline:self.line(path,ink,1.9)
        else:self.poly(path,ink)
        self.line([at(0,-.72),at(0,.47),at(-.06,.79),at(-.19,.93)],veins,max(1.4,.06*r))
        for d in (-1,1):
            self.line([at(0,.4),at(d*.68,-.27)],veins,max(1,.05*r))
            if r>15:self.line([at(0,.42),at(d*.51,.36)],veins,1.2)
    def flower(self,x,y,r,c):
        self.line([(x,y),(x,y+2.45*r)],'#9da879',2)
        for j in range(5):
            self.dot(*_polar(x,y,r*.57,j*tau/5-pi/2),r*.46,c)
        self.dot(x,y,r*.31, '#f5ead0')

@lru_cache(maxsize=1)
def _fiber():
    """Neutral uncoated paper, variance at three scales plus torn fibres."""
    rng=np.random.default_rng(791)
    f=rng.normal(0,2.75,(H,W)).astype(np.float32)
    for s,a in ((4,1.2),(19,1.0),(56,1.5)):
        low=rng.normal(0,a,(H//s,W//s)).astype(np.float32)
        f+=np.asarray(Image.fromarray(low).resize((W,H),Image.Resampling.BICUBIC))
    flecks=rng.random((H,W))
    f[flecks<.002]-=24
    f[flecks>.998]+=18
    a=Image.fromarray(f)
    pen=ImageDraw.Draw(a)
    r=random.Random(522)
    for i in range(1350):
        x,y=r.randrange(W),r.randrange(H)
        pen.line((x,y,x+r.randint(-3,3),y+r.randint(-3,3)),r.choice((-10,7,-6)))
    return np.asarray(a).round().astype(np.int16)[:,:,None]

@lru_cache(maxsize=1)
def _paper_rgb():
    return np.repeat(_fiber(),3,axis=2)

def _finish(p,animated=False):
    if animated:
        import cv2
        base=cv2.resize(np.asarray(p.im),(W,H),interpolation=cv2.INTER_AREA)
        return Image.fromarray(cv2.add(base,_paper_rgb(),dtype=cv2.CV_8U)).convert('RGBA')
    base=np.asarray(p.im.resize((W,H),Image.Resampling.LANCZOS),dtype=np.int16)
    return Image.fromarray(np.clip(base+_fiber(),0,255).astype(np.uint8)).convert("RGBA")

def _floor(p,top=535):
    p.box(0,0,W,top,"#e5d5bb")
    p.box(0,top-146,W,top,"#b4c3a6")
    p.box(0,top-146,W,top-142,"#91a184")
    p.box(0,top-11,W,top,"#ae9372")
    p.box(0,top,W,H,"#ceaf89")
    p.box(0,top,W,top+9,(97,62,40,18))
    y=top+60
    for k in range(9):
        p.box(0,y,W,y+2,(113,77,46,37))
        p.box(0,y+2,W,y+3,(255,243,211,30))
        if k%2==0:
            x=p.r.randrange(90,660)
            p.line([(x,y),(x,y+84+4*k)],(107,76,48,18),1)
        y+=84+4*k
    for _ in range(72):
        x=p.r.randrange(W);y=p.r.randrange(top,H)
        p.line([(x,y),(x+p.r.randint(3,47),y)],(119,79,50,12))
    # The rear wall picks up a soft haze from the glazing.
    p.poly([(0,0),(590,0),(100,top),(0,top)],(126,94,60,7))

def _beam(p,out=False):
    p.box(0,0,720,37,"#afa88e")
    p.box(0,36,720,66,"#8d7762")
    p.box(0,65,720,72,(111,75,51,46))
    for x in (6,567):
        for k in (x+10,x+138):p.line([(k,35),(k,71)],"#705945",2)
        p.box(x,67,x+148,80,"#bcaf96")
        p.box(x+2,69,x+146,75,"#ebe0cb")
        p.box(x+7,75,x+141,82,"#898376" if out and x==6 else "#fff7dd")
        if out and x==6:
            p.line([(x+73,68),(x+70,75),(x+76,81)],"#645950",2)
            p.poly([(x+78,67),(x+86,72),(x+83,82),(x+75,82)],"#615849")

def _board(p,l,t,r,b):
    p.shade(l,t,r,b)
    p.box(l,t,r,b,"#71533c")
    p.box(l+2,t+1,r-2,t+3,"#967556")
    p.box(l+10,t+10,r-10,b-11,"#324d42")
    p.box(l+10,t+10,r-10,t+16,(13,22,22,30))
    p.box(l+10,t+10,l+13,b-11,(13,22,22,36))
    # Eraser marks
    for j in range(57):
        x=p.r.uniform(l+13,r-68);y=p.r.uniform(t+17,b-18)
        p.line([(x,y),(x+p.r.randrange(11,53),y+p.r.uniform(-3,4))],(240,235,188,4),p.r.uniform(.7,4))
    p.box(l-4,b-5,r+4,b+1,"#8e694b")
    p.box(l-4,b-5,r+4,b-4,"#aa825e")
    p.box(r-112,b-9,r-94,b-6,"#f2e9cd")
    p.box(r-129,b-9,r-117,b-6,"#e3a48c")
    p.box(r-79,b-17,r-41,b-6,"#d6a368")
    p.box(r-79,b-11,r-41,b-6,"#433932")

def _chalk(p,title,side,l=40,t=95,r=475,b=322):
    _board(p,l,t,r,b)
    p.label((l+r)/2, t+58, title,37,"#f5e9cf",r-l-35)
    # Child's chalk flight path curls once between a leaf and a paper glider.
    if side not in ('fan','twofans'):
        p.leaf(l+68,b-84,32,"#e8b26f","#efc07d",-.37,True)
        p.leaf(l+110,b-58,13,"#bdd097","#bdd097",.52,True)
    start=l+(240 if side=='twofans' else 137)
    def curl(f):
        return (start+(r-87-start)*f+22*sin(tau*f),b-62+23*cos(tau*f)-15*f)
    for i in range(0,72,5):
        p.line([curl(j/72) for j in range(i,i+3)],"#e0dbb7",1.5)
    tip=(r-34,b-123)
    p.poly([(r-114,b-98),tip,(r-67,b-54),(r-80,b-81)],(221,237,222,30))
    p.line([(r-114,b-98),tip,(r-67,b-54),(r-80,b-81),(r-114,b-98)],"#d9e9dd",2.2)
    p.line([(r-80,b-81),tip,(r-89,b-74),(r-82,b-70),(r-80,b-81)],"#d9e9dd",1.7)
    p.star(r-133,b-111,6,"#f7d996")
    p.star(r-41,b-65,4,"#f7d996")
    if side=='dim':
        p.poly([(l+108,t+12),(r-22,t+12),(r-180,b-12),(l+11,b-12),(l+11,t+129)],(255,246,193,105))
        p.poly([(r-78,t+12),(r-57,t+12),(r-216,b-12),(r-240,b-12)],(255,255,224,60))

def _clock(p,x,y,h,m):
    p.dot(x-2,y+4,29,(88,60,37,51))
    p.dot(x,y,28,"#664a37")
    p.dot(x,y,23.4,"#f0e8d0")
    for i in range(12):
        a=i*tau/12
        p.line([_polar(x,y,18 if i%3==0 else 20,a),_polar(x,y,22,a)],"#907058",1)
    p.line([(x,y),_polar(x,y,11,(h+m/60)*tau/12-pi/2)],"#382d26",3)
    p.line([(x,y),_polar(x,y,17,m*tau/60-pi/2)],"#382d26",2.5)
    p.dot(x,y,2.5,"#a1503c")

def _fan(p,x,y,phase):
    p.box(x-10,y+34,x+7,y+82,"#728579")
    p.box(x-25,y+73,x+17,y+80,"#526e68")
    p.dot(x-3,y+4,54,(36,46,42,80))
    p.dot(x,y,52,"#c0cbbb")
    for n in range(3):
        a=n*tau/3+phase*tau
        p.poly([_polar(x,y,r,a+offset) for r,offset in
            [(6,0),(18,-.13),(32,-.38),(41,-.32),(46,-.15),(47,.06),(44,.31),(39,.58),(26,.67),(15,.99),(6,1)]],"#628b85")
    for i in range(12):
        p.line([(x,y),_polar(x,y,51,i*pi/6)],"#e1d9b9",1)
    p.ring(x,y,53,"#496461",3)
    p.ring(x,y,50,"#ebe6ca")
    p.ring(x,y,32,"#e1d9b9")
    p.dot(x,y,12,"#496461")
    p.dot(x,y,8,"#dfb571")

def _window(p,time,broken):
    p.shade(575,96,730,370)
    p.box(575,96,730,369,"#805d42")
    sky=dict(day="#acd0d3",rain="#91acb6",evening="#f1b587",night="#39485f")[time]
    p.box(585,106,730,360,sky)
    if time=='night':
        p.dot(665,146,20,"#ffe6a9")
        p.dot(675,139,18,sky)
        for j in range(15):p.dot(p.r.randint(598,718),p.r.randint(117,230),p.r.choice([1,1.5]),"#efefd2")
    elif time=='evening':
        p.dot(690,245,22,"#ffdd99")
    elif time=='day':
        for x,y,r in [(663,168,12),(681,160,21),(703,170,15)]:
            p.dot(x,y,r,(255,251,223,134))
        p.box(650,177,720,189,sky)
    for j in range(3):
        x,y=610+j*60,300-j*14
        p.box(x-4,y,x+4,360,"#866444")
        p.dot(x,y,24,"#819969" if time in ('day','evening') else '#4c6862',42)
        p.dot(x+7,y-10,17,"#9eaf75" if time in ('day','evening') else '#57766e',29)
    p.poly([(588,222),(695,108),(720,108),(720,134),(585,276)],(255,250,224,37))
    p.poly([(590,297),(716,162),(720,169),(590,310)],(255,250,224,32))
    if time=='rain':
        for i in range(44):
            x=p.r.randint(591,721);y=p.r.randint(107,348)
            p.line([(x,y),(x-4,y+p.r.randint(5,11))],(230,245,241,121),1.4)
    if broken:
        p.poly([(585,220),(624,220),(608,271),(646,284),(610,304),(625,360),(585,360)],(46,68,76,91))
        p.line([(624,218),(608,271),(646,284),(610,304),(625,360)],'#ebf1df',2)
        p.line([(608,271),(640,249),(650,220)],'#eff1dc',1.4)
        p.line([(610,304),(641,315),(662,348)],'#eff1dc',1.5)
    p.box(585,211,730,219,"#836243")
    p.box(664,106,672,360,"#856547")
    p.box(565,368,730,374,"#ba9064")
    p.box(565,374,730,377,"#8e6745")
    if broken:
        for x,y in [(595,376),(638,356),(623,388)]:
            p.line([(x,y),(x,y+9)],"#7f9fac",1.7)
            p.dot(x,y+11,2.5,"#7397a2",4)

def _ambience(p,time,reverse=False):
    if time=='day':
        if reverse:
            p.poly([(8,383),(154,383),(558,773),(342,773)],(255,241,199,28))
        else:
            p.poly([(571,384),(720,384),(467,705),(242,705)],(255,241,199,28))
            p.poly([(720,405),(720,480),(395,903),(325,903)],(255,241,199,16))
    elif time=='rain':p.box(0,0,W,H,(62,90,107,47))
    elif time=='evening':
        p.box(0,0,W,H,(153,64,34,51))
        p.poly([(577,378),(720,378),(143,873),(0,873),(0,704)],(255,197,99,67))
        p.poly([(663,376),(672,376),(0,867),(0,856)],(95,62,37,36))
    elif time=='night':
        p.box(0,0,W,H,(24,37,66,127))
        p.poly([(25,76),(145,76),(731,1280),(-80,1280)],(250,216,151,19))
        p.poly([(576,76),(700,76),(862,1280),(0,1280)],(250,216,151,24))
        for x in (7,570):p.box(x,75,x+135,81,"#f3dbab")

def _classroom(p,time,side,title,clock,phase):
    _floor(p)
    _beam(p,side=='dim')
    broken=side=='broken' or (time=='rain' and side=='twofans')
    _window(p,time,broken)
    rev=side=='reverse'
    if rev:
        p.im=p.im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        p.d=ImageDraw.Draw(p.im,'RGBA')
        _chalk(p,title,side,l=245,r=680)
    else:_chalk(p,title,side)
    _clock(p,196 if rev else 524,177,*clock)
    if side in ('fan','twofans'):_fan(p,90,285,phase)
    if side=='twofans':_fan(p,210,285,phase+.1)
    if time=='rain' and broken:
        p.dot(685,566,152,(94,137,146,99),21)
        p.dot(570,573,51,(109,149,156,69),10)
        p.line([(603,563),(658,563)],(250,250,230,121),1.5)
    _ambience(p,time,rev)
    if side=='dim':p.box(0,0,W,H,(42,42,55,61))

def _hall(p,time,title):
    _floor(p)
    _beam(p)
    # Door and transom
    p.shade(-10,99,168,533)
    p.box(-10,99,168,535,"#765239")
    p.box(-10,108,157,531,"#a77c54")
    p.box(-2,124,141,296,"#735237")
    p.box(-2,131,134,289,"#a0b4ad")
    p.poly([(0,214),(92,131),(134,131),(0,261)],(255,247,203,61))
    p.box(42,131,50,289,"#75553d")
    p.box(-2,196,134,204,"#75553d")
    p.box(-1,335,119,503,"#8e6543")
    p.box(-1,342,112,500,"#a2774d")
    p.dot(134,333,9,"#574338")
    p.dot(133,330,7,"#c5a66c")
    p.box(8,88,146,118,"#dac899")
    p.label(77,102,"三年二班",22,"#445442")
    _board(p,220,123,638,363)
    if title:
        txt="公示栏" if title=="我们班" else title
        p.label(429,161,txt,31,"#eedcb2",350)
        if len(txt)<9:p.leaf(257,159,14,"#d2b06d","#46634e",-.25)
        p.line([(244,186),(614,186)],(221,210,171,151),1.7)
    p.box(675,155,720,258,"#eddba8")
    p.box(681,179,713,182,"#ad5546")
    for y in range(192,242,10):p.line([(681,y),(p.r.randint(700,720),y)],"#9f8866",1)
    p.dot(703,160,3,"#b55544")
    _ambience(p,time)

def _office(p,time,title):
    _floor(p)
    _beam(p)
    # Twin oak doors with frosted panes and the silhouettes of filing shelves.
    p.shade(188,112,532,535)
    p.box(188,112,532,535,"#61452e")
    for x in (199,362):
        p.box(x,124,x+159,529,"#996b46")
        p.box(x+14,139,x+145,316,"#68482f")
        p.box(x+20,145,x+139,310,"#aabab0")
        p.box(x+20,221,x+139,226,"#82948c")
        for yy in (221,310):
            for z in range(x+23,x+126,16):
                hh=p.r.randint(18,52)
                p.box(z,yy-hh,z+12,yy-2,p.r.choice(["#879289","#8d9e96","#929e91"]))
                p.box(z+2,yy-hh+5,z+10,yy-hh+11,(221,219,190,60))
        p.poly([(x+20,247),(x+110,145),(x+139,145),(x+139,158),(x+20,284)],(255,250,218,42))
        p.box(x+13,379,x+146,509,"#84603f")
        p.box(x+19,384,x+141,503,"#976d4a")
        for yy in range(407,490,14):p.line([(x+34,yy),(x+124,yy)],"#855c3b",2)
    for x in (338,382):
        p.box(x-7,321,x+7,363,"#5a4233")
        p.dot(x,337,10,"#bb9255")
        p.dot(x-2,335,6,"#d8b777")
    # Enamel door plate.
    p.shade(238,89,482,145)
    p.box(238,89,482,145,"#3f675f")
    p.box(243,94,477,140,"#d2caa2")
    p.box(245,96,475,138,"#3a5c51")
    p.leaf(268,117,15,"#ebc67c","#3a5c51")
    p.label(374,116,"教师办公室" if title=="我们班" else title,30,"#f6ecd2",173)
    # Staff rota and ceramic planter.
    p.shade(-20,156,149,335)
    p.box(-20,156,149,335,"#966b47")
    p.box(-17,163,142,326,"#f1e5c7")
    p.label(66,188,"值班表",24,"#9f4e39",120)
    for y in range(210,322,21):p.line([(0,y),(131,y)],"#ab9474",1.2)
    for x in (7,43,129):p.line([(x,210),(x,315)],"#ab9474",1.2)
    for y in range(221,310,21):
        p.line([(16,y),(31,y)],"#8e7556",2)
        p.line([(53,y),(p.r.randint(72,118),y)],"#8e7556",1.8)
    p.dot(621,542,73,(86,60,35,38),10)
    for x,y,s in [(584,378,24),(662,355,33),(692,405,25),(620,298,35),(566,332,22),(601,402,24),(649,390,28)]:
        p.line([(627,474),(x,y)],"#4e6d49",4)
        p.leaf(x,y,s,p.r.choice(["#688556","#718e62","#58714f"]),"#a3ad72",(x-622)/87)
    p.poly([(573,454),(677,454),(662,540),(588,540)],"#577e73")
    p.box(567,443,682,464,"#365c56")
    p.box(569,447,680,450,"#afbf99")
    p.box(588,483,662,488,"#b9c8a4")
    p.box(590,492,660,494,"#b9c8a4")
    _ambience(p,time)

def _canteen(p,time,title):
    _floor(p)
    for y in range(94,539,50):
        p.box(0,y,W,y+48,"#ccd1b7")
        for x in range(38,720,100):p.line([(x,y),(x,y+48)],"#e8ddc4",1.8)
    p.shade(82,104,646,470)
    p.box(82,104,646,467,"#815f43")
    p.box(92,131,636,390,"#9f9c7e")
    p.box(94,138,634,153,"#77765e")
    p.box(94,156,634,177,(64,53,35,45))
    # Backsplash, shelves and bowls
    p.box(94,247,634,260,"#68553f")
    p.box(94,247,634,250,"#c39d70")
    for x,n in ((163,4),(229,2),(294,3)):
        for i in range(n):
            y=247-9*i
            p.poly([(x-29,y-17),(x+29,y-17),(x+16,y),(x-15,y)],"#d5c8a9")
            p.box(x-28,y-16,x+28,y-13,"#708d8a")
    for x,h in ((492,38),(523,52),(566,30)):
        p.box(x-12,247-h,x+12,246,"#c19056")
        p.box(x-12,247-h+10,x+12,239,"#ddc697")
        p.box(x-13,243-h,x+13,249-h,"#944334")
    # Steam, rice and trays
    for x in [156,189,460,550]:
        p.line([(x+sin(k*.9)*4,342-k*5) for k in range(12)],(254,244,218,105),2.5)
    p.box(117,335,250,386,"#b2afa0")
    p.box(110,333,257,344,"#d9d5c2")
    p.box(165,324,205,334,"#685440")
    p.box(157,354,209,382,"#d7d4bd")
    for x,col in [(333,"#759059"),(441,"#cd7843"),(555,"#f1d393")]:
        for i in range(21):
            p.dot(x+p.r.randrange(-34,35),p.r.randint(354,366),p.r.randrange(4,11),col)
        p.poly([(x-55,361),(x+55,361),(x+42,392),(x-42,392)],"#8e9486")
        p.box(x-55,361,x+55,368,"#c7c7ad")
    p.box(67,390,658,474,"#936846")
    p.box(66,381,659,396,"#d0af7a")
    p.box(69,396,655,403,"#764f36")
    p.box(0,0,W,112,"#ddc6a0")
    p.box(0,109,W,127,"#79563f")
    p.box(196,33,524,111,"#994937")
    p.box(205,41,515,103,"#ac5943")
    p.label(360,73,"学校食堂" if title=="我们班" else title,43,"#f9e9bd",289)
    for x in (82,642):
        p.line([(x,0),(x,50)],"#664f40",2)
        p.dot(x,57,30,"#b75945",14)
        p.dot(x,65,29,"#f5d296",6)
    _ambience(p,time)

def _stage(p,time,title):
    p.box(0,0,W,H,"#ceb18b")
    p.box(0,0,W,465,"#e5ce9d")
    p.box(0,0,W,88,"#8c3d33")
    for x in range(-30,780,65):
        p.dot(x,78,49,"#a54b3c",25)
        p.dot(x,70,49,"#b35542",25)
    for mirror in (False,True):
        for k,col in enumerate(("#924334","#af5541","#9f4939","#bd6247")):
            a=[(0,0),(186-k*35,0),(144-k*29,131),(99-k*18,240),
               (78-k*17,277),(116-k*22,465),(0,465)]
            p.poly([(W-x if mirror else x,y) for x,y in a],col)
        p.box(636 if mirror else 0,268,720 if mirror else 85,289,"#dfb45e")
    p.shade(116,108,604,191)
    p.box(116,108,604,191,"#ab4435")
    for y in [113,185]:p.box(118,y,602,y+2,"#d88850")
    p.label(360,150,"全校大会" if title=="我们班" else title,48,"#fae4a5",430)
    p.dot(360,262,48,"#ba7e3e")
    p.dot(360,258,48,"#9a4735")
    p.ring(360,258,43,"#e2b658",2)
    p.leaf(360,258,36,"#ebc36a","#a95332")
    for k in [-1,1]:
        p.star(360+k*80,271,20,"#dba945")
        p.star(360+k*134,282,12,"#dba945")
    p.box(0,458,720,467,"#a37850")
    for y in range(514,1280,94):p.box(0,y,720,y+2,(130,81,32,47))
    p.box(0,903,W,912,"#986c45")
    p.box(0,912,W,928,"#805937")
    p.box(0,928,W,946,"#ba8552")
    p.box(0,946,W,954,"#895a34")
    if time!='day':_ambience(p,time)

def _yard(p,time,title):
    wet=time=='rain'
    p.box(0,0,W,502,"#9cb0b6" if wet else "#aac9cd")
    # Paper clouds with a shared straight base
    for x,y in [(185,53),(0,87),(595,116)]:
        for k in range(6):
            r=p.r.randrange(17,40)
            p.dot(x+27*k,y,r,"#cad2cc" if wet else "#f4ead1")
        p.box(x-46,y,x+180,y+40,"#9cb0b6" if wet else "#aac9cd")
    # A distant academic block
    p.box(93,158,633,435,"#e3c69d")
    for y in [191,278,365]:
        p.box(93,y-32,633,y-18,(153,92,47,36))
        for x in range(114,627,66):
            p.box(x,y-10,x+46,y+41,"#fbdfb6")
            p.box(x+4,y-6,x+42,y+37,"#758b89")
            p.box(x+22,y-6,x+25,y+37,"#d3c493")
            p.box(x+4,y+6,x+42,y+9,"#d3c493")
        p.box(88,y+45,638,y+57,"#bb7956")
    p.box(88,138,638,156,"#af5f48")
    p.box(81,136,645,144,"#c87955")
    p.box(275,115,445,429,"#d6ad82")
    p.poly([(262,115),(360,66),(458,115)],"#b96548")
    p.box(264,111,456,121,"#9b513b")
    _clock(p,360,154,4,0)
    p.box(305,229,415,437,"#695645")
    p.box(316,239,404,437,"#8e9f94")
    p.box(357,239,363,437,"#745b40")
    # Fence
    for x in list(range(0,224,17))+list(range(507,720,17)):
        p.box(x,321,x+5,479,"#676c5e")
        p.poly([(x-2,321),(x+2,311),(x+7,321)],"#676c5e")
    for x1,x2 in ((0,225),(495,720)):
        p.box(x1,344,x2,351,"#676c5e")
        p.box(x1,407,x2,493,"#d8ba92")
        p.box(x1,405,x2,417,"#a67553")
    p.box(0,437,720,518,"#94a071" if not wet else "#788975")
    p.poly([(310,414),(410,414),(506,495),(214,495)],"#cdb896")
    # Gate posts and cross-beam
    for x in (178,497):
        p.box(x,258,x+45,497,"#bf845d")
        p.box(x,261,x+12,497,"#d6a07a")
        p.box(x-7,246,x+53,261,"#91553b")
        p.box(x-7,475,x+53,497,"#ac734c")
    p.box(166,203,555,253,"#944d3b")
    p.box(158,192,563,205,"#c5764e")
    if title and title not in ("我们班","实验小学","梧桐小学"):
        p.leaf(360-min(121,17*len(title))-17,228,20,"#efcb79","#974e36")
        p.label(379,228,title,34,"#f5dfb3",242)
    else:
        p.leaf(360,228,23,"#efcb79","#974e36")
        for side in (-1,1):
            p.line([(360+side*40,228),(360+side*147,228)],"#d9ac71",2)
            p.star(360+side*157,228,6,"#efcb79")
    for x,y,s in [(631,422,.72),(112,432,.68),(27,484,1.02),(691,498,.95)]:
        p.box(x-10*s,y-168*s,x+11*s,y,"#806047")
        p.line([(x,y-69*s),(x-45*s,y-151*s)],"#806047",7*s)
        p.line([(x,y-77*s),(x+39*s,y-115*s)],"#806047",6*s)
        for dx,dy,r,col in [(0,-212,94,"#69835e"),(-36,-167,66,"#7d9359"),(42,-167,58,"#89a165"),(-18,-245,70,"#92a965")]:
            p.dot(x+dx*s,y+dy*s,r*s,col)
    p.box(0,498,W,H,"#b9b79f" if wet else "#d7bf96")
    p.box(0,498,W,507,"#ab9e7e")
    for y in [595,714,881,1096]:
        p.line([(0,y),(720,y)],(114,87,64,34),1.7)
    if wet:
        for x,y,r in [(120,551,73),(475,598,130),(20,745,230),(658,850,140),(358,1038,116),(35,1172,94)]:
            p.dot(x,y,r,"#a2b3ad",r*.14)
            p.dot(x+r*.6,y+r*.07,r*.64,"#a2b3ad",r*.08)
            for j in range(3):
                xx=x+p.r.randrange(-r,r);yy=y+p.r.randint(-6,7)
                p.line([(xx,yy),(xx+p.r.randint(14,45),yy)],(245,241,223,125),1.8)
    else:
        for x,y,rot in ((138,560,1.1),(665,723,-.2),(92,989,-1.1)):
            p.leaf(x,y,12,"#bc8b4b","#916643",rot)
        for i in range(23):
            x=p.r.choice([p.r.randrange(102),p.r.randrange(611,720)])
            y=p.r.randrange(535,1230)
            p.poly([(x,y),(x+6,y+1),(x+11,y+6),(x+4,y+5)],p.r.choice(["#b3975e","#b89056","#b9864e"]))
    if time!='day':_ambience(p,time)

def _park(p,time,title,phase):
    """A spring excursion beside the lake. Only water and sails change frame."""
    p.box(0,0,W,494,"#b1ced0")
    p.dot(506,91,44,"#f4db95")
    for x,y in ((222,99),(570,139)):
        for dx,h in ((-39,17),(-15,23),(13,28),(42,14)):
            p.dot(x+dx,y,h,"#f6ecce")
        p.box(x-60,y,x+65,y+32,"#b1ced0")
    for x,y,r in ((344,64,11),(387,47,8),(423,69,6)):
        p.line([(x-r,y),(x-r*.35,y+r*.13),(x,y+r*.5),(x+r*.37,y),(x+r,y-r*.15)],"#627d75",2)
    # Layered paper hills.
    for level,amp,r,offset,col in [(176,38,.019,.2,"#94b2a3"),(206,26,.024,1.65,"#729889")]:
        rim=[(x,level+amp*sin(x*r+offset)+9*sin(x*.04)) for x in range(0,721,9)]
        p.poly(rim+[(720,274),(0,274)],col)
    p.box(0,256,W,483,"#79afa9")
    p.box(0,256,W,265,"#9bc7b6")
    # Willow island and pavilion on the far bank.
    p.dot(276,259,148,"#718d5e",15)
    p.dot(275,269,137,"#507958",5)
    for x in (183,206,370,389,409):
        p.box(x-3,207,x+3,257,"#664d39")
        p.dot(x,219,p.r.randint(12,22),"#8aa15c",p.r.randint(13,31))
    for x in (240,274,308):p.box(x,205,x+7,251,"#974c38")
    p.box(228,246,328,256,"#c39667")
    p.box(230,202,324,212,"#904a37")
    p.poly([(212,190),(232,196),(253,187),(277,164),(301,187),(322,196),(342,190),
            (325,205),(229,205)],"#405d57")
    p.line([(215,191),(232,196),(253,187),(277,164),(301,187),(322,196),(339,191)],"#698773",3)
    p.dot(277,163,5,"#c6814c")
    a=tau*phase
    for i in range(65):
        x=p.r.randrange(0,W)+4*sin(a+i)
        y=p.r.randrange(270,461)+1.8*sin(2*a+i)
        p.line([(x,y),(x+p.r.randint(6,50),y)],p.r.choice([(233,240,205,134),(69,129,126,77)]),p.r.choice([1.5,2.5]))
    for x,y,r,col in [(491,354,1.0,"#c46342"),(350,386,.61,"#e3aa4f")]:
        x+=4*sin(a);y+=2.5*cos(a+x*.01)
        p.dot(x,y+9*r,61*r,(42,99,98,80),4*r)
        p.line([(x,y),(x,y-82*r)],"#6a5841",3*r)
        p.poly([(x+4*r,y-77*r),(x+4*r,y-14*r),(x+50*r,y-14*r)],"#f4e4b9")
        p.poly([(x-5*r,y-57*r),(x-5*r,y-14*r),(x-36*r,y-14*r)],col)
        p.poly([(x-54*r,y-8*r),(x+60*r,y-8*r),(x+41*r,y+6*r),(x-39*r,y+6*r)],"#714d37")
        p.line([(x-54*r,y-8*r),(x+60*r,y-8*r)],"#db9966",4*r)
    # Near grassy bank; the centre remains clear for actors.
    p.poly([(0,414),(191,453),(445,464),(720,404),(720,H),(0,H)],"#98ab69")
    p.poly([(0,472),(186,492),(425,502),(720,456),(720,H),(0,H)],"#c5c789")
    p.poly([(0,535),(186,544),(480,530),(720,552),(720,H),(0,H)],"#d2c294")
    for x,y,s in [(17,462,1),(704,443,.73)]:
        d=1 if x<360 else -1
        p.line([(x,y),(x+d*11*s,y-230*s),(x+d*75*s,y-318*s)],"#71533e",30*s)
        for j in range(14):
            dx=j*12*s
            px=x+d*dx
            py=y-380*s+j*3*s
            h=p.r.randrange(70,194)*s
            shade=p.r.choice(["#7c9851","#9aac60","#66894e"])
            p.line([(px,py),(px+d*9*s,py+h*.74),(px+d*4*s,py+h)],shade,1.8*s)
            for k in range(11):
                p.dot(px+d*(6+3*(-1)**k)*s,py+k*h/11,3.4*s,shade,6*s)
        for dx,dy,rr,col in ((74,-382,67,"#63864e"),(126,-362,45,"#8ea65c"),(19,-372,88,"#8aa65f"),(91,-410,61,"#a3b765")):
            p.dot(x+d*dx*s,y+dy*s,rr*s,col)
    # Wooden wayfinding sign, tucked against the left trunk.
    p.box(86,341,105,503,"#835d40")
    p.poly([(18,313),(188,313),(218,345),(188,377),(18,377)],"#825736")
    p.poly([(18,308),(188,308),(218,340),(188,372),(18,372)],"#ad774a")
    p.dot(30,340,3,"#6f5034")
    p.label(113,340,"湖心公园" if title=="我们班" else title,33,"#fff0c9",148)
    for x,y in ((45,484),(81,497),(130,475),(614,451),(675,472),(698,439),(584,472)):
        p.flower(x,y,p.r.randrange(7,13),p.r.choice(["#f7dfac","#cf806c","#f7ecda"]))
    for i in range(31):
        x=p.r.choice([p.r.randrange(105),p.r.randrange(610,720)])
        y=p.r.randint(574,1220)
        p.dot(x,y,p.r.randrange(2,6),p.r.choice(["#beb784","#b9af7e","#e5d49f"]),1.7)
    if time!='day':_ambience(p,time)

def _wood(p):
    p.box(0,0,W,H,"#c58c58")
    for y in range(-28,1280,223):
        p.box(0,y,W,y+222,p.r.choice([(109,64,26,5),(255,212,148,9),(250,222,153,9)]))
        p.line([(0,y),(720,y+1)],(96,54,32,51),1.8)
        p.line([(0,y+2),(720,y+3)],(247,217,149,52),1)
        for _ in range(24):
            x=p.r.randrange(-330,600)
            yy=y+p.r.uniform(6,216)
            n=p.r.randint(8,47)
            off=p.r.uniform(.01,.12)
            p.line([(x+j*16,yy+sin(j*off*3)*1.8+p.r.random()) for j in range(n)],
                    (99,58,31,p.r.randint(6,25)),p.r.choice([.6,.9,1,1.5]))
    for x,y in [(179,155),(645,859),(529,413),(64,1109)]:
        for i in range(7):
            p.line([(x+k*10,y+(6+i*1.4)*sin(k*.18+i*.36)+p.r.random()) for k in range(-18,20)],(100,51,28,20))
        p.dot(x,y,19,(103,55,30,22),3.6)

@lru_cache(maxsize=20)
def _scene(place,time,side,title,clock,phase):
    p=_Paint("#e3d1b8")
    if place=='class':_classroom(p,time,side,title,clock,phase)
    elif place=='hall':_hall(p,time,title)
    elif place=='office':_office(p,time,title)
    elif place=='park':_park(p,time,title,phase)
    elif place=='yard':_yard(p,time,title)
    elif place=='stage':_stage(p,time,title)
    elif place=='canteen':_canteen(p,time,title)
    elif place=='wood':_wood(p)
    elif place in HOUSE_SETS:paint_house(p,place,time)
    else:paint_location(p,place,time,title,phase)
    return _finish(p,place in ANIMATED or place=='park' or side in ('fan','twofans'))

def background(place='class',time='day',side='normal',title='我们班',clock=(10,10),fan_phase=0.0):
    """Return an independent 720 × 1280 RGBA image.

    Use day/evening/night/rain. Classroom sides are normal, reverse, broken,
    dim, fan or twofans. clock is (hour, minute); fan_phase is measured in turns.
    In the park, fan_phase animates the ripples and boats once per turn.
    Other animated backgrounds include track, grove, stop and lunch.
    The hall, office, stage, canteen, yard and wood scenes ignore classroom controls.
    """
    if time not in ('day','evening','night','rain'):
        raise ValueError("Unknown school lighting: "+str(time))
    if place!='class':side,clock='normal',(10,10)
    if place=='wood':time,title='day',''
    if place=='park' or place in ANIMATED:phase=fan_phase%1
    else:phase=fan_phase%(1/3) if side in ('fan','twofans') else 0
    return _scene(place,time,side,str(title),tuple(clock),phase).copy()

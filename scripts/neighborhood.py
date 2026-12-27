"""Neighbourhood sets for Wutong. Coordinates share the school stage baseline."""
from math import cos, sin, pi
from locations import _sky

HOUSE_SETS={'home','bedroom','kitchen','blocks','noodle'}

def _floor(p,place,time):
    kitchen=place in ('noodle','kitchen')
    p.box(0,0,720,558,'#e0ccc0' if kitchen else '#f2dfbd')
    p.box(0,0,720,36,'#b38d73')
    p.box(0,36,720,45,'#d1b198')
    for x in range(-25,750,47):
        if kitchen:
            p.line([(x,45),(x,542)],'#d4bfb2',1.6)
        else:
            p.line([(x,45),(x,542)],(175,115,66,18),3)
            for y in range(73,526,95):
                p.dot(x,y,5,(147,100,71,26))
    if kitchen:
        for y in range(52,548,48):p.line([(0,y),(720,y)],'#d1baaa',1.7)
    p.box(0,542,720,560,'#846044')
    p.box(0,560,720,1280,'#d3aa80' if not kitchen else '#c6b49e')
    y=560
    for j in range(9):
        next_y=y+40+12*j
        p.line([(0,y),(720,y)],'#b1916e',1.7)
        p.line([(0,y+2),(720,y+2)],(254,231,191,111),1.5)
        step=204 if kitchen else 336
        for x in range(-600,1334,step):
            dx=x+(67*(j%4) if not kitchen else 0)
            xx=360+(dx-360)*((y-50)/840)
            p.line([(xx,y),(360+(dx-360)*((next_y-50)/840),next_y)],'#b09478',1.5)
        y=next_y
    if not kitchen:
        for j in range(92):
            x,y=p.r.uniform(-100,720),p.r.uniform(561,1260)
            p.line([(x,y),(x+p.r.uniform(15,140),y+1)],(128,78,43,29),1.5)

def _window(p,x,y,w,h,time,curtain=True):
    p.shade(x-14,y-14,x+w+14,y+h+14)
    p.box(x-12,y-12,x+w+12,y+h+12,'#935f42')
    night=time=='night'
    p.box(x,y,x+w,y+h,{'night':'#384667','evening':'#f4c28d','day':'#aacfd1','rain':'#9baeb1'}[time])
    p.dot(x+w*.62,y+55,26,'#fcdfa2')
    if night:p.dot(x+w*.62-11,y+47,23,'#384667')
    for k in range(7):
        a=x+w*k/7
        top=y+h*(.43+.22*sin(3.8*k))
        p.box(a,top,a+w/7,y+h,('#56627b' if k%2 else '#45516a') if night else ('#989f9c' if k%2 else '#bac2b0'))
        p.box(a+2,top-4,a+w/7-2,top+1,'#676e73' if night else '#8b908d')
        for j in range(7):
            yy=top+12+j*21
            if yy+12>y+h:continue
            for xx in (a+5,a+w/14):
                p.box(xx,yy,xx+7,yy+11,'#edba76' if night and p.r.random()<.35 else '#63787d' if not night else '#34425a')
    for k in range(45 if time=='rain' else 0):
        a,b=p.r.uniform(x+4,x+w),p.r.uniform(y,y+h-26)
        p.line([(a,b),(a-4,b+25)],(240,244,235,100),1.7)
    p.box(x+w/2-4,y,x+w/2+4,y+h,'#b58b68')
    p.box(x,y+h*.39,x+w,y+h*.39+7,'#b58b68')
    p.box(x-25,y+h+10,x+w+25,y+h+23,'#a06e50')
    if not curtain:return
    p.line([(x-31,y-20),(x+w+31,y-20)],'#5e4841',7)
    for a,sgn in ((x,1),(x+w,-1)):
        for j,col in enumerate(('#446f72','#598984','#7ba092')):
            b=a+sgn*(59-15*j)
            p.poly([(a-sgn*16,y-18),(b,y-18),(b-sgn*21,y+83),(a+sgn*6,y+h*.71),
                    (b-sgn*11,y+h+46),(a-sgn*24,y+h+39)],col)
        p.line([(a-sgn*18,y+h*.7),(a+sgn*9,y+h*.71)],'#e9bd69',7)

def _fern(p,x,y,s=1):
    for k in range(-3,4):
        a=k*.49
        xx=x+sin(a)*76*s
        yy=y-(35+77*cos(a))*s
        p.line([(x,y),(xx,yy)],'#526d51',3*s)
        p.poly([(x,y-14*s),(xx-12*s,yy+29*s),(xx,yy-10*s),(xx+13*s,yy+20*s)],'#638159' if k%2 else '#7a984f')
        p.line([(x,y-12*s),(xx,yy)],'#4f7651',1.5*s)
    p.poly([(x-37*s,y),(x+37*s,y),(x+25*s,y+54*s),(x-25*s,y+54*s)],'#af5b3d')
    p.box(x-42*s,y-6*s,x+42*s,y+8*s,'#c9764b')
    p.box(x-27*s,y+42*s,x+27*s,y+45*s,'#e39764')

def _flat(p,place,time):
    _floor(p,place,time)
    if place=='home':
        _window(p,361,104,278,244,time)
        p.shade(49,118,260,300)
        p.box(49,118,260,300,'#81563b')
        p.box(58,127,251,291,'#fff0cd')
        p.box(70,138,239,278,'#acc2b2')
        p.dot(183,179,25,'#f6cf8f')
        p.poly([(70,259),(126,161),(184,244),(213,191),(239,250),(239,278),(70,278)],'#59807b')
        p.poly([(70,235),(117,212),(175,265),(208,222),(239,248),(239,278),(70,278)],'#44645d')
        p.dot(301,590,299,(91,48,26,49),32)
        for x in (72,514):p.box(x,541,x+23,596,'#6c4736')
        p.box(53,374,550,568,'#a15a46')
        for j in range(3):
            x=61+j*162
            p.box(x,376,x+157,503,'#c37850')
            p.box(x,377,x+157,386,'#d2895c')
            p.dot(x+80,429,5,'#a45a43')
        p.box(44,492,563,539,'#d78e65')
        p.box(44,501,563,509,'#df9c72')
        for x in (32,518):p.box(x,453,x+55,558,'#b36847')
        p.poly([(95,435),(179,412),(211,476),(123,493)],'#e6c272')
        p.poly([(107,441),(173,423),(198,471),(134,482)],'#9f6252')
        p.leaf(154,452,27,'#ebc781','#af8250')
        _fern(p,635,490,1.22)
        p.dot(328,743,386,'#9e6251',124)
        p.dot(328,743,373,'#efca8e',114)
        p.dot(328,743,366,'#b16b5d',108)
        for j in range(5):p.leaf(121+j*103,726,39,'#cd8e6f','#a95d53',.35*(-1)**j)
    elif place=='bedroom':
        _window(p,71,103,307,239,time)
        p.box(502,153,693,553,'#906349')
        for j in range(3):
            y=167+j*120
            p.box(513,y,682,y+104,'#5f4d45')
            for k in range(9):
                x=518+k*18
                h=p.r.randint(56,100)
                p.box(x,y+103-h,x+15,y+103,p.r.choice(('#a9513e','#bb9b5a','#587877','#486676','#dfc994')))
                p.box(x,y+116-h,x+15,y+120-h,'#f5dbab')
        p.box(0,355,53,646,'#8b573a')
        p.box(0,472,476,604,'#956242')
        p.box(444,517,474,645,'#815039')
        p.box(0,443,467,524,'#f5dfb9')
        p.dot(100,435,82,'#fff2cc',25)
        p.box(144,433,479,563,'#5e858a')
        for x in range(155,472,46):p.line([(x,437),(x+4,559)],'#89a39d',3.6)
        for y in range(452,561,36):p.line([(144,y),(475,y)],'#b7c3a7',2)
        p.box(135,429,168,569,'#d9ce9e')
        p.line([(437,45),(437,132)],'#675446',4)
        p.dot(437,149,18,'#ffde89')
        p.poly([(420,112),(454,112),(487,158),(387,158)],'#cc7348')
    else:
        _window(p,105,95,264,192,time,False)
        p.box(0,353,456,560,'#738f80')
        for x in (8,154,300):
            p.box(x,365,x+137,550,'#8fa592')
            p.box(x+48,377,x+89,387,'#486662')
        p.box(0,341,462,361,'#e9ce9e')
        _fern(p,80,295,.78)
        p.dot(266,329,73,'#4d5856',9)
        p.box(221,276,311,328,'#b74d39')
        p.box(206,289,327,296,'#604233')
        p.dot(266,276,45,'#dc8a55',9)
        p.dot(266,264,9,'#604233')
        p.shade(481,128,690,571)
        p.box(481,128,690,571,'#b8c5ba')
        p.box(486,132,683,302,'#e9dfc8')
        p.box(486,313,683,556,'#e3dcc6')
        p.box(495,228,507,292,'#758681')
        p.box(495,327,507,407,'#758681')
        p.leaf(584,186,32,'#cc8050','#9c5c45')
        p.star(641,245,20,'#657f78')
        p.dot(590,446,13,'#b75448')
    if time=='night':
        p.box(0,0,720,1280,(35,35,67,88))
        for k in range(8):
            p.dot(398,370,315-24*k,(255,184,96,10),458-33*k)
    elif time=='evening':
        p.poly([(356,267),(720,352),(720,1004),(169,1165)],(255,188,88,33))
    elif time=='rain':p.box(0,0,720,1280,(54,86,100,43))

def _blocks(p,time):
    _sky(p,time)
    p.box(0,552,720,1280,'#b8ae99')
    for y in (604,675,766,884,1043,1262):p.line([(0,y),(720,y)],'#a39785',2)
    for x in range(-620,1510,192):p.line([(360+(x-360)*.39,552),(x,1280)],'#a39785',2)
    p.box(0,0,720,550,'#d7b494')
    for j in range(11):
        y=j*52
        p.line([(0,y),(720,y)],'#caa786',1)
        for x in range(-42+(j%2)*60,724,120):p.line([(x,y),(x,y+52)],'#cda785',1.2)
    p.box(0,471,720,561,'#84796c')
    for x in (-48,547):
        p.box(x,120,x+200,396,'#f4d2a7')
        p.box(x+10,130,x+190,387,'#63797c')
        p.box(x+15,134,x+185,382,'#41585a')
        for k in range(2):
            p.box(x+20+83*k,137,x+95+83*k,372,'#c9d6c7' if time=='day' else '#d9a471' if time=='evening' else '#636e82')
        p.box(x+10,217,x+190,227,'#63797c')
        p.box(x-7,390,x+207,410,'#e7cbb1')
    p.box(212,133,509,564,'#68574b')
    p.box(225,153,497,550,'#344343')
    p.box(232,161,488,546,'#222f35')
    for k in range(6):
        y=543-31*k
        p.box(239+k*14,y-27,482-k*14,y,'#72685c')
        p.box(239+k*14,y-27,482-k*14,y-18,'#a59982')
    p.line([(238,444),(318,263)],'#b37d49',8)
    p.box(182,101,538,143,'#a78868')
    p.box(177,97,543,112,'#e4c79f')
    p.box(294,134,425,179,'#427369')
    p.label(360,155,'三单元',31,'#f7e8c0')
    for k in range(3):
        x=36+50*k
        p.box(x,422,x+46,488,'#446966')
        p.box(x+6,436,x+41,442,'#273d3c')
        p.box(x+15,461,x+28,473,'#ead5aa')
    _fern(p,608,487,1.39)
    for x in (39,133,592,677):
        p.dot(x,578,18,'#87914e',9)
        p.dot(x+15,577,8,'#697c4e',15)
    for x,y in ((90,689),(549,619),(176,854),(499,882),(630,1123)):
        p.leaf(x,y,16,'#ca9441','#9b6141',.4*x)
    if time!='day':p.box(0,0,720,1280,{'rain':(64,92,106,63),'evening':(240,142,66,26),'night':(30,39,68,104)}[time])

def _noodle(p,time):
    _floor(p,'noodle',time)
    _window(p,373,128,282,289,time,False)
    p.box(0,47,720,99,'#75362f')
    for j in range(6):
        x=j*121
        p.poly([(x,76),(x+117,76),(x+111,184),(x+1,180)],'#ac4637')
        p.label(x+58,130,'巷口牛肉面馆'[j],49,'#f3dab0')
        p.line([(x,166),(x+110,169)],'#daa677',3)
    for j,line in enumerate(('牛肉面','阳春面','拌面','馄饨')):
        x=23+78*j
        p.shade(x,216,x+65,403)
        p.box(x,216,x+65,403,'#e7c08c')
        for k,ch in enumerate(line):p.label(x+31,265+k*47,ch,39,'#65332b')
    p.box(0,465,720,548,'#9b5c39')
    p.box(0,464,720,475,'#d29055')
    for x in (59,316,562):
        p.box(x-12,410,x+12,460,'#813628')
        p.box(x-7,390,x+7,415,'#ba5133')
        p.box(x-12,426,x+12,447,'#f4ca94')
        for j in range(4):p.line([(x+37+j*6,441),(x+30+j*11,375+6*(j%2))],'#70412b',4)
        p.box(x+30,420,x+68,463,'#496e69')
    if time!='day':p.box(0,0,720,1280,(99,45,41,24))

def paint(p,place,time):
    if place=='blocks':_blocks(p,time)
    elif place=='noodle':_noodle(p,time)
    else:_flat(p,place,time)

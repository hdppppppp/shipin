"""Handmade inserts for episodes 09 to 16, in 720 by 1280 stage units.

All motion is evaluated at the supplied time. The proof sheet and a full
render therefore see identical staging regardless of frame order.
"""
from functools import lru_cache
from math import cos, sin, pi, tau
from PIL import Image, ImageDraw, ImageFont
from puppets import person, chair, desk

CUTS = {
    'terminal', 'couple', 'perfect', 'station', 'bend', 'tin', 'plan',
    'next_week', 'nine_weeks', 'blanks', 'filled', 'correction', 'blur', 'station_out',
    'counter', 'stopwatch', 'threshold', 'candy', 'tutor', 'tutor_next',
    'hen', 'rub', 'count_hens', 'flock', 'last_hen',
    'friends', 'match', 'chain', 'clay', 'boat', 'waves', 'chain_all', 'pair',
    'marbles', 'rolling', 'away', 'new_friend', 'lent_pencil',
    'three_checks', 'question', 'stash', 'trade', 'fraction', 'two_more',
    'quarters', 'slices', 'crumb', 'flip', 'backs', 'prize', 'ribbon', 'one_question',
}

INK, PAPER, RED, GOLD, BLUE = '#364246', '#fff1d2', '#bb493a', '#e8ad45', '#40747c'


def ease(u,a=0,b=1):
    q=min(1.,max(0.,(u-a)/(b-a)))
    return q*q*(3-2*q)


def dot(d,x,y,r,c,ry=None):
    h=r if ry is None else ry
    d.ellipse((x-r,y-h,x+r,y+h),c)


@lru_cache(maxsize=64)
def font(s):
    return ImageFont.truetype('/usr/share/fonts/truetype/arphic/ukai.ttc',s)


def text(d,x,y,s,n=42,c=INK):
    f=font(n)
    a,b,r,z=d.textbbox((0,0),s,font=f)
    d.text((round(x-(a+r)/2),round(y-(b+z)/2)),s,c,font=f)


def card(d,l,t,r,b,col=PAPER):
    d.polygon([(l+6,t+10),(r+8,t+11),(r+8,b+12),(l+4,b+10)],'#73523c')
    d.polygon([(l,t),(r,t-2),(r-2,b),(l+1,b-1)],col)
    d.polygon([(r-37,b-2),(r-2,b-37),(r-2,b)],'#d0b685')


def frame(d,l,t,r,b,fill):
    for k,c in ((0,'#674128'),(5,'#c58b52'),(17,'#795737'),(22,fill)):
        d.rectangle((l+k,t+k,r-k,b-k),c)


def star(d,x,y,r,c):
    d.polygon([(x+sin(k*pi/5)*r*(.42 if k%2 else 1),
                y-cos(k*pi/5)*r*(.42 if k%2 else 1)) for k in range(10)],c)


def pencil(d,x,y,c=GOLD,s=1):
    # Tip at (x,y). The shaft points away from the reader's hand.
    def point(a,b):
        return (x+(.74*a-.67*b)*s,y+(.67*a+.74*b)*s)
    def section(a,b,w,col):
        d.polygon([point(a,-w),point(a,w),point(b,w),point(b,-w)],col)
    d.polygon([point(0,0),point(38,-14),point(38,14)],'#e9ba79')
    d.polygon([point(0,0),point(11,-4),point(11,4)],INK)
    section(37,285,14,c)
    d.line([point(37,8),point(282,8)],'#a55d37',max(1,round(3*s)))
    section(279,300,14,'#b3b7aa')
    section(300,325,13,'#da7662')


@lru_cache(maxsize=4)
def tabletop(shade):
    cols=('#ba8659','#57756b','#776054','#c29469')
    wood=Image.new('RGBA',(720,1280),cols[shade])
    d=ImageDraw.Draw(wood,'RGBA')
    for y in range(12,1280,16):
        x=(19*y)%631
        d.line((x,y,x+53+22*sin(y),y+2),('#784c30','#47695f','#665147','#b3835d')[shade],1)
        if (y-12)%160==0:
            d.line((0,y,720,y),('#955c3c','#435954','#634835','#986848')[shade],3)
    return wood


def surface(im,shade=0):
    im.paste(tabletop(shade))
    return ImageDraw.Draw(im)


def circle(d,x,y,rx,ry,u):
    q=round(81*ease(u,.08,.84))
    if q:
        d.line([(x+cos(.087*i-1.3)*(rx+3*sin(i*.089)),
                 y+sin(.087*i-1.3)*(ry+5*i/81)) for i in range(q+1)],RED,5)


def train(d,x,y,col,engine=False,turn=False):
    # Cardboard centres run around a U bend drawn on the classroom wall.
    def p(a,b):
        return (x-a,y+b) if turn else (x+a,y+b)
    def box(l,t,r,b,c):
        d.rectangle((*p(r if turn else l,t),*p(l if turn else r,b)),c)
    box(-44,-12,43,-5,'#633b30')
    box(-38,-39,36,-9,col)
    box(-38,-16,36,-12,'#e9b84d')
    if engine:
        box(-36,-65,5,-39,col)
        box(-40,-70,8,-65,'#2c3e44')
        box(-28,-59,-4,-39,'#fff5c4')
        box(16,-54,29,-38,'#343c40')
        box(12,-59,33,-53,'#343c40')
        dot(d,*p(34,-32),5,'#fff5bd')
    else:
        box(-41,-47,39,-39,'#354448')
        for left in (-31,-9,13):
            box(left,-36,left+15,-22,'#fff0ac')
    for dx in (-25,22):
        dot(d,*p(dx,0),12,'#2c383b')
        dot(d,*p(dx,0),7,'#bb9255')
        dot(d,*p(dx,0),3,INK)


def rails(d,y):
    for x in range(82,636,21):
        d.line((x,y+3,x+6,y+23),'#96764d',7)
    d.line((74,y+9,645,y+9),'#423e35',4)
    d.line((74,y+15,645,y+15),'#423e35',4)


def _railway(im,k,t,u):
    d=ImageDraw.Draw(im)
    frame(d,21,295,700,879,'#f0d695')
    text(d,360,366,'小火车  ·  进步榜',44,'#864130')
    for x in (59,661):
        dot(d,x,339,8,RED)
        dot(d,x-2,337,3,PAPER)
    for y in (531,661,791):
        rails(d,y)
    for a,s in ((412,'小满'),(552,'阿木')):
        d.rectangle((72,a+4,166,a+44),BLUE)
        text(d,119,a+24,s,28,PAPER)
    engine_x=118+30*(ease(u,.2,.48)-ease(u,.48,.9)) if k=='terminal' else 118
    train(d,engine_x,531,RED,True)
    if k=='station_out':
        # The paper cloud vanishes while the wheels stay fixed.
        for j in range(3):
            q=ease(u,.04+.13*j,.54+.09*j)
            dot(d,engine_x+22-62*q,462-57*q,11*(1-q),'#ffefd4')
    if k=='couple':
        q=ease(u,.26,.78)
        x=118+89*q
        train(d,x,661,BLUE,True)
        train(d,x-88,661-291*(1-q)+9*sin(pi*q*2),RED)
        return
    # One switchback,two pinned tracks. The carriage line climbs to the
    # lower track behind the engine, in contrast with the empty upper row.
    d.arc((579,670,693,800),270,450,'#423e35',4)
    d.arc((579,676,686,793),270,450,'#423e35',4)
    z=round(3+5*ease(u,.03,.8)) if k=='bend' else 8 if k=='terminal' else 6
    for i in range(z):
        x=117+85*i if i<6 else 573-85*(i-6)
        y=661 if i<6 else 791
        if k=='bend' and i==z-1:
            y-=7*sin(5*pi*u)
        train(d,x,y,(BLUE,'#ad5541','#71865d')[i%3],i==z-1,i>=6)
    if z>6:
        dot(d,634,730,18,'#8e6b44')
        dot(d,631,725,13,'#f4c654')
        dot(d,631,725,6,RED)


def _dictation(im,k,t,u):
    if k in ('terminal','station','station_out','couple','bend'):
        return _railway(im,k,t,u)
    d=surface(im)
    if k=='perfect':
        for j in range(5):
            q=ease(u,.12*j,.26+.12*j)
            left=69+38*j
            top=143+122*j-980*(1-q)
            card(d,left,top,left+409,top+260)
            text(d,left+125,top+52,'周五听写',39)
            text(d,left+328,top+51,'100',65,RED)
            d.line((left+28,top+96,left+380,top+96),BLUE,3)
        return
    if k in ('tin','plan','next_week'):
        for l,r,y,h,c in ((61,672,596,300,'#4d4236'),(64,662,580,296,'#3d6467'),
                           (83,646,595,258,'#b7c89d')):
            d.rounded_rectangle((l,y,r,y+h),23,c)
        for j,col in enumerate((RED,GOLD,BLUE)):
            y=642+j*70
            d.rectangle((177+j*12,y-17,588,y+17),col)
            d.rectangle((565,y-17,589,y+17),'#9d9d94')
            d.polygon([(178+12*j,y-17),(178+12*j,y+17),(129+12*j,y)],'#edcf9a')
            d.polygon([(142+12*j,y-5),(142+12*j,y+5),(129+12*j,y)],INK)
        lid=Image.new('RGBA',(600,380))
        face=ImageDraw.Draw(lid)
        f=ease(u,.04,.88) if k=='tin' else 1.
        face.rounded_rectangle((0,0,598,379),27,'#406869')
        face.rounded_rectangle((14,15,584,360),24,'#aac5ae')
        if f>.5:
            card(face,83,29,511,331)
            for j,(month,day) in enumerate(((10,11),(10,18),(10,25),(11,1))):
                text(face,233,77+65*j,f'{month}月{day}日',40)
                text(face,417,77+65*j,str(86+j),47,BLUE)
            if k=='next_week':
                for j in range(2):
                    z=ease(u,.04+.41*j,.33+.41*j)
                    face.line((161,104+j*65,161+296*z,104+j*65),RED,4)
        else:
            text(face,302,173,'梧 桐 小 学',52)
        h=round(380*cos(pi*f))
        if abs(h)>1:
            im.alpha_composite(lid.resize((600,abs(h)),Image.Resampling.BILINEAR),(63,582+min(0,h)))
        for x in (156,514):
            d.rounded_rectangle((x,572,x+57,600),4,'#99774d')
        return
    card(d,73,173,648,888)
    text(d,362,249,'离放寒假还有' if k=='nine_weeks' else '周五听写',49)
    d.line((120,309,592,309),BLUE,3)
    if k=='nine_weeks':
        for j in range(9):
            x=181+178*(j%3)
            y=418+172*(j//3)
            q=ease(u,.068*j,.068*j+.19)
            d.rounded_rectangle((x-67,y-56,x+67,y+56),11,'#dbc391')
            if q>.01:
                train(d,x,y+16-457*(1-q),BLUE if j<8 else RED,j==8)
                text(d,x,y-73,str(j+1),30)
        return
    if k in ('blanks','filled'):
        for j,s in enumerate(('火车','花朵','朋友','天空','春雨','大树','书包','车站','前进')):
            x=182+175*(j%3)
            y=410+168*(j//3)
            d.rectangle((x-71,y-52,x+70,y+52),outline='#c8ad78',width=3)
            d.line((x,y-52,x,y+52),'#dac69d',2)
            if k=='filled':
                for b,letter in enumerate(s):
                    if u>.032*(j*2+b):
                        text(d,x-33+66*b,y,letter,54,INK)
            else:
                q=ease(u,.052*j,.052*j+.12)
                d.line((x-60,y+38,x-60+q*120,y+38),RED,5)
        return
    text(d,235,429,'91',114,RED)
    q=1 if k=='blur' else ease(u,.08,.27)
    d.line((164,474,164+146*q,474-98*q),RED,6)
    q=1 if k=='blur' else ease(u,.31,.65)
    if q>0:
        text(d,454,528,'100'[:round(3*q)],121,RED)
    text(d,353,733,'火车   车站   前进',47)
    v=1 if k=='blur' else (u-.41)*1.86
    circle(d,451,527,133,91,v)
    if k=='correction':
        x=165+146*ease(u,.08,.27)+212*ease(u,.30,.6)
        y=472-96*ease(u,.08,.27)+183*ease(u,.27,.53)
        if v>.08:
            a=7.047*ease(v,.08,.84)-1.3
            x,y=451+cos(a)*133,527+sin(a)*91
        pencil(d,x,y,RED)
    else:
        for j,(x,y) in enumerate(((530,595),(403,608),(333,555))):
            q=(u-.11-j*.204)/.24
            if 0<q<1:
                dot(d,x,y*q*q,10,'#89aba8',17)
            elif q>=1:
                r=24+18*ease(q,1,1.8)
                dot(d,x,y,r,'#d2c5aa',r*.8)
                dot(d,x-3,y+3,r*.62,'#d69785',r*.5)
                d.arc((x-r,y-r,x+r,y+r),189,261,PAPER,3)



def _watch(d,x,y,seconds,u,steel='#526e70'):
    d.rounded_rectangle((x-27,y-202+round(u*15),x+27,y-141+round(u*15)),9,'#374c53')
    for r,c in ((173,'#77513a'),(167,steel),(148,'#364d51'),(144,PAPER)):
        dot(d,x,y,r,c)
    for j in range(60):
        a=j*tau/60
        big=j%5==0
        r=114 if big else 124
        d.line((x+sin(a)*r,y-cos(a)*r,x+sin(a)*134,y-cos(a)*134),INK,5 if big else 2)
    text(d,x,y+46,f'{int(seconds)//60:02d}:{int(seconds)%60:02d}',52)
    a=seconds*tau/60
    d.line((x,y,x+112*sin(a),y-112*cos(a)),RED,5)
    dot(d,x,y,10,RED)


def _hen(d,x,y,r,u):
    def path(coords,c,w):
        points=[(x+a*r,y+b*r) for a,b in coords]
        d.line(points,c,max(2,round(w*r)),joint='curve')
    path([(-.9,-.31),(-.74,.21),(-.42,.47),(.13,.5),(.56,.24),(.61,-.28),
          (.51,-.55),(.31,-.58),(.16,-.47),(.1,-.23),(-.24,-.12),(-.9,-.31)],INK,.058)
    path([(-.51,0),(-.19,.28),(.05,.15)],BLUE,.055)
    path([(.23,-.54),(.16,-.74),(.33,-.7),(.39,-.89),(.48,-.71),(.62,-.7),(.54,-.51)],RED,.055)
    path([(.61,-.32),(.85,-.2),(.61,-.13)],'#b56f2f',.057)
    dot(d,x+.44*r,y-.33*r,.058*r,INK)
    for i in (-.25,.21):
        z=.15*u if i<0 else -.15*u
        path([(i,.48),(i+z,.79),(i+z+.14,.79)],INK,.052)


def _math(im,k,t,u):
    if k in ('tutor','tutor_next'):
        q=ease(u,.07,.8)
        moving=k=='tutor_next'
        x=round(274+148*q if moving else 681-266*q)
        y=round(714-27*sin(q*pi))
        chair(im,x,y,1.08)
        person(im,x,748,'teacher',1.04,'walk' if q<.98 else 'nod','happy',t*1.4,not moving,t=t)
        for x,who in ([(136,'me'),(582,'mint')] if moving else [(198,'me')]):
            chair(im,x,836,1.22)
            person(im,x,836,who,1.22,'sit' if moving and who=='me' else 'write',
                   'right' if moving and who=='me' else 'shy',t*.83,t=t,seated=True)
            desk(im,x,836,1.22,'paper')
        return
    d=surface(im,1 if k in ('threshold','counter','stopwatch') else 0)
    if k in ('threshold','counter','stopwatch'):
        if k=='stopwatch':
            f=ease(u,.18,.48)
            _watch(d,360,519,1196+2*f,f)
            return
        frame(d,35,153,686,887,'#34534b')
        text(d,360,238,'自 习 课',56,PAPER)
        count=int(20*ease(u,0,.62)) if k=='counter' else 20+int(u>.3)
        for j in range(41):
            row,col=divmod(j if j<20 else j+9 if j==20 else j+9,10)
            x=112+55*col if j!=20 else 360
            y=361+77*row+(44 if j>20 else 0)
            if j==20:
                dot(d,x,y+12,40,'#7f994e' if count>20 else '#806759')
            dot(d,x,y,14,GOLD if j<count else '#aeb29a')
            d.rounded_rectangle((x-18,y+19,x+18,y+36),5,
                                GOLD if j<count else '#aeb29a')
        text(d,360,803,f'交卷   {count} / 41',46,GOLD if count>20 else PAPER)
        return
    if k=='candy':
        card(d,72,246,635,829)
        text(d,360,311,'数学练习',41)
        for n in range(6):
            y=401+66*n
            d.line((124,y,576,y),'#9fbdad',2)
        for j,(x,y,col) in enumerate(((243,569,RED),(474,437,BLUE),(407,703,'#e8a838'))):
            v=ease(u,.12*j,.35+.12*j)
            y-=350*(1-v)+18*sin(v*tau)
            for sign in (-1,1):
                z=x+91*sign
                d.polygon([(x+32*sign,y),(z,y-40),(z-5*sign,y),(z,y+40)],col)
                d.line((x+46*sign,y,z-9*sign,y+19),PAPER,3)
            dot(d,x,y,52,col,39)
            star(d,x,y,24,PAPER)
            dot(d,x-26,y-21,12,PAPER,4)
        return
    card(d,68,157,650,893)
    text(d,360,218,'鸡 兔 同 笼',48)
    for j in range(7):
        d.line((105,291+92*j,598,291+92*j),'#adc3af',2)
    if k in ('hen','rub'):
        _hen(d,345,521,158,0)
        if k=='hen':
            pencil(d,372,558-56*abs(sin(t*6)),RED)
        else:
            q=ease(u,.12,.74)
            x=124+423*q
            d.rectangle((136,352,max(136,x),679),PAPER)
            for yy in (383,475,567,659):
                d.line((136,yy,max(136,x),yy),'#adc3af',2)
            y=520+115*sin(5*tau*q)
            d.rounded_rectangle((x-70,y-59,x+59,y+64),18,'#c97e6b')
            d.rectangle((x-70,y-18,x+59,y+37),'#589083')
            text(d,x-6,y+9,'橡皮',32,PAPER)
        return
    count=round(5+22*ease(u,.03,.96)) if k=='count_hens' else 27
    for j in range(count):
        row,col=divmod(j,6)
        x=143+86*col+6*sin(42*j)
        y=354+105*row+6*sin(97*j)
        _hen(d,x,y,38+3*sin(j),sin(t*11) if j==26 and k=='last_hen' else 0)
    if k=='count_hens':
        pencil(d,x,y+32,GOLD,.76)
    if k=='last_hen':
        # A fresh line starts, then hesitates at another empty box.
        q=ease(u,.17,.56)
        x=354+67*q
        y=757+9*sin(q*pi*2)
        d.line((354,757,x,y),INK,3)
        pencil(d,x,y-22*ease(u,.55,.72),GOLD,.81)


def _marble(d,x,y,r,c,u):
    dot(d,x+3,y+6,r,'#876844')
    dot(d,x,y,r,c)
    dot(d,x-4,y-5,r*.56,'#dbc8a7')
    a=pi*.5+u
    dx,dy=cos(a)*r*.75,sin(a)*r*.75
    d.line([(x-dx,y-dy),(x-dy*.35,y+dx*.35),(x+dx,y+dy)],'#f3dca0',4)
    dot(d,x-r*.38,y-r*.48,r*.22,PAPER)


def _play(im,k,t,u):
    if k=='clay':
        person(im,180,812,'teacher',1.48,'give','happy',t*.4,t=t,action=ease(u,0,.45))
        person(im,532,818,'me',1.54,'reach','shy',t*.31,True,t=t,action=ease(u,.16,.58))
        d=ImageDraw.Draw(im)
        d.polygon([(25,619),(685,619),(726,755),(-8,755)],'#c38d53')
        d.rectangle((0,755,720,792),'#89553a')
        dot(d,365,721,103,'#90633c',19)
        x=239+133*ease(u,.07,.61)
        y=526+150*ease(u,.08,.63)-12*sin(pi*ease(u,.63,.78))
        dot(d,x,y,66,'#3d7fa4',49)
        dot(d,x-16,y-19,32,'#6fb0c8',15)
        return
    if k in ('boat','waves'):
        d=surface(im,3)
        d.rounded_rectangle((38,162,681,901),36,'#a16341')
        d.rounded_rectangle((38,143,681,882),34,'#ebd6a8')
        q=ease(u,.1,.7) if k=='boat' else 1.
        x=357+16*sin(2*t) if k=='waves' else 357
        y=574+(12*sin(3*t) if k=='waves' else 0)
        dot(d,363,630,195,'#b78c66',30)
        dot(d,x,y+4,62+65*q,'#326683',64-17*q)
        if q>0:
            d.polygon([(x-179*q,y-34),(x+179*q,y-34),(x+93*q,y+56),(x-92*q,y+56)],'#387b9c')
            d.line((x-170*q,y-27,x+169*q,y-27),'#69acc2',14)
            d.line((x,y-15,x,y-15-q*214),'#8b613e',11)
            d.polygon([(x-5,y-48),(x-13,y-51-177*q),(x-13-115*q,y-48)],'#6db1c8')
            d.polygon([(x+12,y-48),(x+12,y-51-134*q),(x+14+81*q,y-48)],'#407b9a')
            d.polygon([(x,y-12-q*216),(x+61*q,y+5-q*216),(x,y+22-q*216)],RED)
        if k=='waves':
            # Each new rope of clay carries a wave from left to right.
            for row,c in enumerate(('#58a6bf','#327eae','#76b9c5')):
                end=round(556*ease(u,.17*row,.51+.17*row))
                if end<5:
                    continue
                pts=[(82+i,604+51*row+13*sin(i*.041-3*t+row)) for i in range(0,end,3)]
                d.line([(a,b+10) for a,b in pts],'#2b6281',39,joint='curve')
                d.line(pts,c,38,joint='curve')
                d.line([(a,b-9) for a,b in pts],'#a7d5da',5,joint='curve')
                dot(d,*pts[-1],19,c)
        return
    d=surface(im,2 if k=='rolling' else 0)
    if k in ('marbles','rolling'):
        # Six small camps surround an empty lane. A solitary ball stops
        # short of its opposite camp in the second shot.
        dot(d,360,529,323,'#593c37')
        dot(d,360,521,320,'#e9c584')
        dot(d,360,521,304,'#c9a467')
        for row in range(-4,5):
            size=8-abs(row)
            for n in range(size+1):
                x=360+(n-size/2)*58
                y=521+51*row
                dot(d,x,y,19,'#efd49a')
                dot(d,x,y-3,17,'#846443')
        for j,c in enumerate((BLUE,RED,'#596881','#e1bd3f','#6a8d4c','#944f67')):
            a=j*pi/3+pi/6
            for m in range(3):
                x=360+cos(a)*(262-38*(m>0))+sin(a)*24*((-1)**m)*(m>0)
                y=521+sin(a)*(262-38*(m>0))-cos(a)*24*((-1)**m)*(m>0)
                _marble(d,x,y,22,c,0)
        if k=='marbles':
            for j in range(4):
                q=ease(u,.18*j,.32+.18*j)
                x=184+58*j+116*q
                y=418+102*q-69*sin(pi*q)
                _marble(d,x,y,24,BLUE if j%2 else RED,q*tau)
        else:
            x=360-147*cos(4*pi*ease(u,.01,.91))
            _marble(d,x,521,29,BLUE,x/29)
        return
    if k in ('new_friend','lent_pencil'):
        x=365
        card(d,124,219,595,677)
        text(d,x,306,'我最好的朋友',48)
        d.line((172,529,545,529),'#649694',3)
        text(d,x,450,'小北' if k=='lent_pencil' or u>.22 else '小',101,BLUE)
        if k=='lent_pencil':
            y=566+42*ease(u,.2,.61)
            pencil(d,265,y,GOLD,1.22)
            # Memory of a clay boat on the corner of the paper.
            q=ease(u,.4,.76)
            x=211
            d.polygon([(x-52*q,613),(x+53*q,613),(x+24*q,636),(x-32*q,636)],BLUE)
            d.polygon([(x-3,608),(x-3,608-58*q),(x-41*q,608)],'#6596ba')
            if q>0:
                d.line([(x-60+i,638+q*5*sin(t*3+.14*i)) for i in range(122)],'#337fa3',4)
        return
    if k=='friends':
        d=ImageDraw.Draw(im)
        frame(d,19,313,700,866,'#44665d')
        for j,s in enumerate(('小葵','小北','阿木','小满','小新','小谭')):
            x=67+202*(j%3)
            y=383+221*(j//3)-94*(1-ease(u,.085*j,.33+.085*j))
            card(d,x,y,x+174,y+144)
            text(d,x+88,y+81,s,48)
            dot(d,x+85,y+8,10,RED)
        return
    names={'match':[('小葵','阿木'),('阿木','小葵')],
           'chain':[('小满','小北'),('小北','班长')],
           'chain_all':[('小满','小北'),('小北','班长'),('班长','体委')],
           'pair':[('小满','小北'),('小北','小满')], 'away':[('小满','小葵')]}[k]
    for i,(a,b) in enumerate(names):
        y=514+(i-(len(names)-1)*.5)*228+85*(1-ease(u,.17*i,.32+.17*i))
        card(d,91,y-87,626,y+90)
        text(d,207,y,a,51)
        text(d,504,y,b,51,BLUE)
        z=ease(u,.18*i,.33+.18*i)
        x=291+133*z
        d.line((282,y,x,y),RED,6)
        d.polygon([(x-20,y-15),(x,y),(x-20,y+15)],RED)
    if k=='away':
        pencil(d,492,584-15*sin(u*6),GOLD)


def _ticket(d,x,y,back=False,w=1):
    for dx,dy,color in ((5,7,'#654736'),(0,0,'#f6cd81' if not back else '#f8e6b9')):
        d.rounded_rectangle((x-124*w+dx,y-69+dy,x+124*w+dx,y+69+dy),8,color)
    if w<.28:
        return
    d.rectangle((x-114*w,y-59,x+114*w,y+59),outline=RED,width=2)
    for j in range(-4,5):
        d.line((x+61*w,y+12*j,x+61*w,y+12*j+6),RED,2)
    for sign in (-1,1):
        dot(d,x+sign*121*w,y,8*w,'#896242')
    if w>.63:
        text(d,x-25,y,'林小满' if back else '？',38 if back else 82,RED)
        text(d,x+87,y-19,'问',24)
        text(d,x+87,y+16,'号',24)


def _apple(d,k,t,u):
    dot(d,360,574,304,'#946944',252)
    dot(d,360,558,302,'#f4e5c5',250)
    dot(d,360,558,273,'#87afaa',225)
    dot(d,360,558,265,'#f7f0d6',217)
    # A cut side of the fruit, divided radially around the core.
    sections=4 if k=='quarters' else 16
    for j in range(sections):
        a=tau*(j+.5)/sections
        if k=='crumb':
            continue
        q=ease(u,.14,.62) if k=='quarters' else 1.
        z=ease(u,.06+.021*j,.49+.022*j) if k=='slices' else 0
        drift=32*q+32*z
        x=360+drift*cos(a)
        y=549+drift*sin(a)
        for r,col in ((149,RED),(135,'#ffdd8b'),(130,'#fff0ba')):
            d.pieslice((x-r,y-r,x+r,y+r),j*360/sections,(j+1)*360/sections,col)
        if j%(sections//4)==0:
            dot(d,x+57*cos(a),y+57*sin(a),5,'#6a4635',10)
    if k=='crumb':
        for j in range(71):
            a=j*2.399
            r=(22+8*(j%19))*(1-.29*ease(u,.0,.66))
            x=371+r*cos(a)
            y=562+.64*r*sin(a)
            size=8+4*sin(3*j)
            dot(d,x+1,y+3,size,'#b68c55',size*.65)
            dot(d,x,y,size,RED if j%7==0 else '#f0c87a',size*.68)
    for j in range(1 if k=='quarters' else 3 if k=='slices' else 5):
        z=ease(u,.06*j,.28+.06*j)
        _ticket(d,132+j*103,172+21*(j%2)-282*(1-z))


def _questions(im,k,t,u):
    if k=='three_checks':
        d=ImageDraw.Draw(im)
        frame(d,27,283,694,853,'#3a5c52')
        for j in range(3):
            q=ease(u,.139*j,.29+.139*j)
            x=173+187*j
            dot(d,x,468,69,'#f6dfad')
            d.line([(x-41,467),(x-41+29*min(1,q*3),467+36*min(1,q*3)),
                    (x-12+58*max(0,(q-.333)*1.5),503-80*max(0,(q-.333)*1.5))] if q>.333
                   else [(x-41,467),(x-41+29*min(1,q*3),467+36*min(1,q*3))],RED,11)
        if u>.48:
            _ticket(d,360,695+221*(1-ease(u,.48,.79)))
        return
    d=surface(im,1 if k in ('trade','two_more') else 0)
    if k in ('quarters','slices','crumb'):
        return _apple(d,k,t,u)
    if k in ('prize','ribbon','one_question'):
        card(d,60,202,661,853,'#f7dfa8')
        d.rectangle((81,224,639,825),outline=RED,width=6)
        d.rectangle((94,237,626,812),outline=RED,width=2)
        text(d,360,340,'奖  状',82,RED)
        text(d,360,485,'林小满',56)
        text(d,360,593,'爱动脑筋的小问号',47,RED)
        circle(d,531,731,51,51,1 if k!='prize' else u)
        star(d,531,731,29,RED)
        if k=='ribbon':
            d.line((154,642,154+411*ease(u,.04,.6),642),RED,3)
        if k=='one_question':
            _ticket(d,235,732+639*(1-ease(u,.1,.5)))
        return
    if k=='fraction':
        card(d,92,185,628,880)
        text(d,360,358,'1',128)
        text(d,360,674,'4',128)
        d.line((235,515,478,515),INK,11)
        q=ease(u,.13,.62)
        d.line((235,515,235+243*q,515),RED,9)
        pencil(d,231+245*q,524+12*sin(t*6))
        return
    if k in ('flip','backs'):
        for j in range(8):
            x=209+302*(j%2)
            y=246+170*(j//2)
            v=1 if k=='backs' else ease(u,.053*j,.38+.053*j)
            _ticket(d,x,y,v>.5,max(.02,abs(cos(v*pi))))
        return
    if k in ('trade','two_more'):
        if k=='trade':
            _ticket(d,355,729-82*ease(u,.2,.75))
        for j in range(2):
            x=222+277*j
            y=353+81*j+74*ease(u,.1,.63)
            dot(d,x+7,y+9,104,INK)
            dot(d,x,y,105,PAPER)
            dot(d,x,y,94,BLUE if j else RED)
            star(d,x,y,75,GOLD)
            star(d,x+45,y-44,19+12*sin(t*6+j),PAPER)
        return
    if k=='stash':
        card(d,104,251,592,841,BLUE)
        d.line((138,258,138,832),'#b7d0ba',6)
        text(d,355,378,'数  学',83,PAPER)
        for j in range(9):
            _ticket(d,309+11*j,719-28*j*ease(u,.06,.74))
    else:
        frame(d,71,185,649,871,'#40685e')
        text(d,360,326,'提 问 角',57,PAPER)
        _ticket(d,360,551+271*(1-ease(u,.1,.45)))
        if u>.43:
            dot(d,360,490,13,RED)
            dot(d,357,486,5,PAPER)


def paint(im,shot,t,u):
    key=shot['opts']['cut']
    if key in {'terminal','station','station_out','couple','bend','tin','plan','next_week',
               'perfect','nine_weeks','blanks','filled','correction','blur'}:
        return _dictation(im,key,t,u)
    if key in {'counter','stopwatch','threshold','candy','tutor','tutor_next',
               'hen','rub','count_hens','flock','last_hen'}:
        return _math(im,key,t,u)
    if key in {'friends','match','chain','clay','boat','waves','chain_all','pair',
               'marbles','rolling','away','new_friend','lent_pencil'}:
        return _play(im,key,t,u)
    if key in {'three_checks','question','stash','trade','fraction','two_more',
               'quarters','slices','crumb','flip','backs','prize','ribbon','one_question'}:
        return _questions(im,key,t,u)
    raise ValueError('Unknown insert '+key)

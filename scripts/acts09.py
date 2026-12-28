"""Handmade inserts for episodes 09 to 16, in 720 by 1280 stage units.

All motion is evaluated at the supplied time. The proof sheet and a full
render therefore see identical staging regardless of frame order.
"""
from functools import lru_cache
from math import cos, sin, pi, tau
from PIL import Image, ImageDraw, ImageFont
from puppets import person, chair, desk

CUTS = {
    'lean_close', 'terminal', 'couple', 'perfect', 'station', 'bend', 'tin', 'plan',
    'next_week', 'nine_weeks', 'blanks', 'filled', 'correction', 'blur', 'station_out',
    'counter', 'stopwatch', 'threshold', 'candy', 'tutor', 'tutor_next',
    'hen', 'rub', 'count_hens', 'flock', 'last_hen',
    'friends', 'match', 'chain', 'clay', 'boat', 'waves', 'chain_all', 'pair',
    'marbles', 'rolling', 'away', 'new_friend', 'lent_pencil',
    'post_it', 'three_checks', 'question', 'stash', 'trade', 'fraction', 'two_more',
    'quarters', 'slices', 'crumb', 'flip', 'backs', 'ribbon', 'one_question',
    'two_names', 'ignored', 'pages', 'real_name', 'ponies', 'first_steps',
    'step_marks', 'nine_calls', 'lost_eighteen', 'underline', 'renamed', 'cycle',
    'fish', 'exercise', 'practice', 'circles', 'point_name', 'brother',
    'blank_name',
    'paw', 'volcano', 'puppy', 'seaside', 'plate', 'nuts',
    'price', 'seven_buses', 'button', 'reading', 'delighted', 'glasses',
    'listen', 'answers', 'laugh', 'why_sea', 'seek', 'unread',
    'nestle', 'quiet_sea', 'two_pages',
    'seven_letters', 'mailbox', 'ball_game', 'plum', 'shoe', 'new_plane',
    'first_letter', 'blue_letter', 'rooftop', 'flight', 'peg', 'long_letter',
    'old_school', 'sandpit', 'my_answer', 'doorway', 'blank_line',
    'debt', 'borrow', 'bag', 'ledger', 'waiting', 'palms', 'return_slip',
    'recess', 'extract', 'tuesday', 'pocket', 'doorclock',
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
            dot(d,engine_x+22+70*q,462-57*q,11*(1-q),'#ffefd4')
    if k=='couple':
        q=ease(u,.19,.67)
        x=118+89*q
        train(d,x,661,BLUE,True)
        slide=ease(u,.23,.68)
        train(d,117-174*(1-slide),661-4*sin(pi*slide),RED)
        if .68<u<.94:
            for dx in (-1,0,1):
                z=sin(pi*(u-.68)/.26)
                d.line((160+6*dx,606,160+18*dx*z,606-22*z),RED,3)
        return
    # Start and finish on exactly the same board. Only the two extra
    # carriages at the end of the bend move during this close-up.
    d.arc((579,670,693,800),270,450,'#423e35',4)
    d.arc((579,676,686,793),270,450,'#423e35',4)
    z=8 if k in ('terminal','station_out') else 6
    if k=='bend':
        z+=int(u>.14)+int(u>.47)
    for i in range(z):
        x=117+85*i if i<6 else 573-85*(i-6)
        y=661 if i<6 else 791
        if k=='bend' and i>=6:
            q=ease(u,.14 if i==6 else .47,.46 if i==6 else .79)
            x+=(635-x)*(1-q)
            y-=68*(1-q)+6*sin(pi*q)
        if i==z-1 and k=='station_out':
            y-=4*sin(5*pi*u)*(1-u)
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
            face.line((93,207,511,207),'#446961',6)
            for x in range(106,510,32):
                face.line((x,207,x,179 if (x-106)%128==0 else 192),'#446961',5)
            for x in (161,302,443):
                face.polygon([(x,108),(x+11,130),(x+35,133),(x+17,151),(x+21,176),(x,164),
                              (x-21,176),(x-17,151),(x-35,133),(x-11,130)],'#f7d586')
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
        pencil(d,x,y,RED,.68)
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
        from stage41 import pose,grip
        d=ImageDraw.Draw(im)
        def bench(a,b):
            d.rectangle((a,620,b,755),'#c38d53')
            d.rectangle((a,755,b,792),'#89553a')
        a=ease(u,.045,.60)
        let_go=ease(u,.63,.89)
        reach=ease(u,.19,.56)
        press=sin(pi*ease(u,.60,.79))
        x=285+80*a
        y=560+110*a+6*press
        left=(x-52-56*let_go,y-9-59*let_go)
        right=(492-68*reach,y+43*(1-reach)-9)
        pose(im,196,849,'teacher',1.79,t,mood='happy',eyes=.78,lookdown=.7,
             bend=4*a,hands={1:((left[0]-196)/1.79,(left[1]-849)/1.79),-1:(-42,-116)},
             table=lambda:bench(0,360))
        pose(im,522,834,'me',1.49,t,eyes=-.91,lookdown=.89,bend=-6*reach,
             hands={-1:((right[0]-522)/1.49,(right[1]-834)/1.49),1:(43,-119)},
             table=lambda:bench(361,720))
        dot(d,365,716,56+15*a,'#90633c',9+4*a)
        dot(d,x,y,66+6*press,'#3d7fa4',49-6*press)
        dot(d,x-16,y-19,32,'#6fb0c8',15)
        grip(d,*left,1.79,'teacher',1)
        grip(d,*right,1.49,'me',-1)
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
    if k=='post_it':
        d=ImageDraw.Draw(im)
        # Three notes settle onto the classroom board.
        for j,(x,col) in enumerate(((132,'#ffe69a'),(265,'#f0c8a4'),(382,'#e8dfac'))):
            q=ease(u,.13*j,.39+.13*j)
            if q<=.03:
                continue
            y=243+141*(1-q)
            d.rectangle((x-49,y-36,x+50,y+40),'#233c3c')
            d.rectangle((x-52,y-42,x+47,y+34),col)
            text(d,x,y,'？',56,RED)
            dot(d,x-5,y-37,6,RED)
        return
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
        if u>.36:
            q=ease(u,.36,.61)
            _ticket(d,360,696+21*(1-q),w=max(.08,q))
        return
    d=surface(im,1 if k in ('trade','two_more') else 0)
    if k in ('quarters','slices','crumb'):
        return _apple(d,k,t,u)
    if k in ('ribbon','one_question'):
        card(d,60,202,661,853,'#f7dfa8')
        d.rectangle((81,224,639,825),outline=RED,width=6)
        d.rectangle((94,237,626,812),outline=RED,width=2)
        text(d,360,340,'奖  状',82,RED)
        text(d,360,485,'林小满',56)
        text(d,360,593,'爱动脑筋的小问号',47,RED)
        circle(d,531,731,51,51,1)
        star(d,531,731,29,RED)
        if k=='ribbon':
            d.line((154,642,154+411*ease(u,.04,.6),642),RED,3)
        if k=='one_question':
            # The ticket, bearing the name on the award, turns over.
            v=ease(u,.14,.62)
            _ticket(d,242,731-11*sin(v*pi),v>.5,max(.04,abs(cos(v*pi))))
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
    if key=='lean_close':
        q=ease(u,.03,.71)
        person(im,155+99*q,808,'teacher',1.28,'bow','happy',t*.38,
               t=t,action=.91*q,gaze=.71)
        person(im,472,833,'me',1.55,'stand','left',t*.36,t=t,gaze=-.82)
        return
    if key in {'terminal','station','station_out','couple','bend','tin','plan','next_week',
               'perfect','nine_weeks','blanks','filled','correction','blur'}:
        return _dictation(im,key,t,u)
    if key in {'counter','stopwatch','threshold','candy','tutor','tutor_next',
               'hen','rub','count_hens','flock','last_hen'}:
        return _math(im,key,t,u)
    if key in {'friends','match','chain','clay','boat','waves','chain_all','pair',
               'marbles','rolling','away','new_friend','lent_pencil'}:
        return _play(im,key,t,u)
    if key in {'post_it','three_checks','question','stash','trade','fraction','two_more',
               'quarters','slices','crumb','flip','backs','ribbon','one_question'}:
        return _questions(im,key,t,u)
    if key in {
            'two_names', 'ignored', 'pages', 'real_name', 'ponies', 'first_steps',
            'step_marks', 'nine_calls', 'lost_eighteen', 'underline', 'renamed', 'cycle',
            'fish', 'exercise', 'practice', 'circles', 'point_name', 'brother',
            'blank_name',
    }:
        return _brother(im,key,t,u)
    if key in {
            'paw', 'volcano', 'puppy', 'seaside', 'plate', 'nuts',
            'price', 'seven_buses', 'button', 'reading', 'delighted', 'glasses',
            'listen', 'answers', 'laugh', 'why_sea', 'seek', 'unread',
            'nestle', 'quiet_sea', 'two_pages',
    }:
        return _reader(im,key,t,u)
    if key in {
            'seven_letters', 'mailbox', 'ball_game', 'plum', 'shoe', 'new_plane',
            'first_letter', 'blue_letter', 'rooftop', 'flight', 'peg', 'long_letter',
            'old_school', 'sandpit', 'my_answer', 'doorway', 'blank_line',
    }:
        return _letters(im,key,t,u)
    if key in {
            'debt', 'borrow', 'bag', 'ledger', 'waiting', 'palms', 'return_slip',
            'recess', 'extract', 'tuesday', 'pocket', 'doorclock',
    }:
        return _recess(im,key,t,u)
    raise ValueError('Unknown insert '+key)

# 13. The same living room seen at two ages, and the two characters whose
# space is reserved in the final composition.
def _home(im,t,night=False):
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,720,1280),'#745945' if night else '#cea27a')
    d.rectangle((0,0,720,581),'#917359' if night else '#efdab1')
    d.rectangle((0,560,720,581),'#6d5141')
    for y in range(675,1280,117):
        d.line((0,y,720,y),'#775744' if night else '#ad7a58',3)
    frame(d,252,18,686,396,'#233c56' if night else '#9ccaca')
    if night:
        dot(d,572,130,39,PAPER)
        dot(d,588,117,38,'#233c56')
    for i in range(9):
        x=275+43*i
        top=209+31*sin(2*i)
        d.rectangle((x,top,x+42,374),'#405366' if night else '#80958d')
        for y in range(3):
            d.rectangle((x+9,top+19+y*39,x+24,top+34+y*39),
                        '#e6b565' if night and (i+y)%3==2 else '#667776')
    d.line((450,38,450,371),'#826043',11)
    d.line((231,393,696,393),'#563927',11)
    for x in (230,648):
        for j,c in enumerate(('#885339','#be7644','#d89558','#b4714c')):
            d.polygon([(x+16*j,0),(x+16*j+27,0),(x+18*j+16,440),(x+18*j,445)],c)
    d.line((112,220,112,644),'#654335',13)
    dot(d,112,641,57,'#6e4d3e',13)
    dot(d,112,252,58,'#f7cd72',27)
    d.polygon([(63,122),(161,122),(198,250),(26,250)],'#df9d46' if night else '#cc7948')
    d.line((27,249,197,249),PAPER,7)
    for x in (139,576):
        d.rectangle((x,686,x+30,760),'#654438')
    dot(d,367,835,360,'#744939' if night else '#b47250',114)
    dot(d,367,835,334,'#a45f45' if night else '#e0a156',101)
    d.rounded_rectangle((97,373,624,721),48,'#345450')
    for x in (110,369):
        d.rounded_rectangle((x,382,x+244,624),32,'#588378')
        dot(d,x+122,485,9,'#365e55')
    d.rounded_rectangle((83,600,635,701),33,'#70917e')
    for x in (54,582):
        d.rounded_rectangle((x,508,x+83,728),35,'#45675a')
    return d


def _pony(d,x,y,t,col):
    y-=8*abs(sin(6*t))
    for j in range(4):
        p=(1 if j%2==0 else -1)
        dx=22*cos(10*t+j*pi)
        a=x+32*p
        d.line([(a,y),(a+dx,y+37),(a+1.5*dx,y+62)],col,12,joint='curve')
        d.line((a+1.5*dx-4,y+62,a+1.5*dx+9,y+62),INK,8)
    d.polygon([(x-44,y-15),(x-88,y-27),(x-99,y+16),(x-72,y+12),(x-64,y-6),(x-45,y+8)],INK)
    dot(d,x,y,54,col,27)
    d.polygon([(x+13,y-17),(x+33,y-75),(x+48,y-76),(x+57,y+12)],INK)
    d.line((x+27,y,x+55,y-65),col,32)
    d.polygon([(x+44,y-69),(x+41,y-99),(x+57,y-79)],col)
    dot(d,x+66,y-65,28,col,22)
    dot(d,x+83,y-52,17,'#efbd85',12)
    dot(d,x+64,y-70,4,INK)
    d.rectangle((x-21,y-26,x+14,y+2),RED)
    d.line((x-15,y,x+11,y),GOLD,4)


def _ride(im,t,u):
    # Spokes and crank advance by distance, independently of render fps.
    x=115+490*u
    y=701-19*u
    d=ImageDraw.Draw(im)
    dot(d,x+10,y+78,198,'#884c39',14)
    for dx in (-107,107):
        for r,c,w in ((76,INK,10),(64,PAPER,4)):
            a=x+dx
            d.ellipse((a-r,y-r,a+r,y+r),outline=c,width=w)
        for j in range(8):
            b=j*tau/8+x/76
            d.line((a,y,a+64*cos(b),y+64*sin(b)),'#f5dca7',2)
        dot(d,a,y,9,INK)
    d.line([(x-107,y),(x-29,y-92),(x+6,y-1),(x-107,y),
            (x+6,y-1),(x+81,y-110),(x-29,y-92)],'#e5b235',10,joint='curve')
    d.line([(x+107,y),(x+70,y-182),(x+45,y-175)],'#374c58',10)
    d.line((x-33,y-124,x-29,y-92),INK,9)
    d.line((x-69,y-116,x-6,y-116),INK,19)
    for i in (0,1):
        angle=x/66+i*pi
        p=(x+4+34*cos(angle),y-8+34*sin(angle))
        knee=(x+32+16*cos(angle-.6),y-71+22*sin(angle-.6))
        d.line([(x+4,y-8),p],INK,7)
        d.line([(x-35,y-111),knee,p],('#474e64','#636982')[i],20,joint='curve')
        d.line((p[0]-6,p[1],p[0]+22,p[1]),'#482e27',15)
    sy=round(y-26+3*sin(x/66))
    rider=Image.new('RGBA',(300,311))
    person(rider,131,291,'white',1.06,'reach','happy',t,t=t,gaze=.9)
    im.alpha_composite(rider.crop((0,0,300,200)),(round(x-165),sy-291))


def _brother(im,k,t,u):
    if k=='cycle':
        return _ride(im,t,u)
    if k in ('ignored','first_steps','point_name','brother'):
        d=_home(im,t)
        if k=='first_steps':
            q=4.5*u
            x=138+435*u+3*sin(q*tau)
            for j in range(int(u*9)):
                dot(d,133+j*48,831+11*(-1)**j,16,'#804a3e',8)
            person(im,x,824+8*sin(q*tau*2),'white',.73,'walk','happy',q,t=t)
        elif k=='ignored':
            person(im,182,866,'me',1.47,'wave','happy',t*.93,t=t,action=ease(u,.07,.47))
            person(im,482+73*ease(u,.1,.92),795,'white',1.18,'back','neutral',t*.4,t=t)
        elif k=='brother':
            person(im,370,851,'white',1.96,'talk','shy',t*2,t=t,gaze=-.47)
        else:
            person(im,182,857,'me',1.52,'read','shy',t*.5,prop='book',t=t)
            person(im,472,824,'white',1.27,'point','happy',t,True,t=t,action=ease(u,.08,.66))
        return
    d=surface(im,3)
    if k=='fish':
        d.rectangle((0,0,720,519),'#dbcca2')
        dot(d,360,809,247,'#855843',36)
        d.ellipse((94,281,626,844),fill='#589ca8',outline='#d4f4ea',width=15)
        d.ellipse((123,312,599,818),fill='#73b9ba')
        d.ellipse((154,240,566,363),fill='#78acaa',outline='#e7fff0',width=11)
        for j in range(27):
            dot(d,230+(j*43)%256,780-18*(j%4),18,('#dda554','#9d7762','#e4bf78')[j%3],13)
        for j in range(7):
            a=(t*.47+.13*j)%1
            dot(d,494+13*sin(t*3+j),512-182*a,10*(1-a),'#d9f5d9')
        x=344+36*sin(t*2)
        y=533+22*cos(t*3)
        d.polygon([(x-70,y),(x-155,y-77+24*sin(8*t)),(x-128,y+4),(x-162,y+74)],'#d55c39')
        dot(d,x,y,96,'#e57a31',67)
        dot(d,x-8,y+23,36,'#f0ac53',25)
        dot(d,x+50,y-26,20,PAPER)
        dot(d,x+55,y-26,12,INK)
        for p in (-1,1):
            dot(d,x+95,y+7*p+4*p*sin(t*5),22,'#c22948',9)
        d.arc((99,284,623,832),188,222,'#d7f7e7',12)
        d.rectangle((72,672,125,831),'#723746')
        d.rectangle((75,663,122,716),GOLD)
        d.polygon([(81,664),(81,612),(116,598),(116,664)],'#c22948')
        return
    if k in ('pages','real_name','ponies'):
        d.rounded_rectangle((30,226,686,823),14,'#753633')
        for x in (58,367):
            card(d,x,245,x+294,780)
        for col in range(2):
            for j in range(12):
                y=320+34*j
                d.line((95+col*311,y,311+col*311-(j%3)*7,y),'#b7ab92',4)
        if k=='pages':
            for j in range(3):
                q=ease(u,.22*j,.44+.22*j)
                x=362+287*cos(q*pi)
                d.polygon([(360,245),(x,245-70*sin(q*pi)),(x,778-70*sin(q*pi)),(360,778)],PAPER)
                if abs(x-362)>120:
                    text(d,(x+360)*.5,484,'字典',49,RED)
        else:
            for x in (207,521):
                dot(d,x,451,125,PAPER)
                text(d,x,451,'骁',174,BLUE)
            if k=='ponies':
                for i,c in enumerate(('#975136','#bb7e47')):
                    _pony(d,-66+648*u+178*i,665,t+.31*i,c)
        return
    if k=='step_marks':
        d=_home(im,t)
        for i in range(9):
            x=135+i*55
            y=831+11*(-1)**i
            dot(d,x,y,17,'#844c39',9)
            if i<9*ease(u,.03,.86):
                text(d,x,775,str(i+1),43,'#542e23')
        return
    y0=137+720*(1-ease(u,.05,.7)) if k=='exercise' else 137
    card(d,67,y0,647,y0+738)
    if k in ('exercise','practice','circles'):
        for i in range(25):
            col=i%5
            row=i//5
            x=155+102*col
            y=y0+121+103*row
            d.rectangle((x-51,y-51,x+51,y+51),outline='#b27058',width=2)
            for off in range(-46,50,12):
                d.line((x+off,y,x+off+7,y),'#da9c83',1)
                d.line((x,y+off,x,y+off+7),'#da9c83',1)
            text(d,x+4*sin(i),y+5*cos(3*i),'骁',int(78+8*sin(12*i)),INK)
        if k=='circles':
            circle(d,461,670,50,48,u*1.82)
            circle(d,563,670,50,48,(u-.43)*1.95)
        return
    if k in ('nine_calls','lost_eighteen'):
        text(d,360,234,'弟弟学走路',45)
        for j in range(9):
            x=180+175*(j%3)
            y=376+142*(j//3)
            if k=='nine_calls' and j>10*u:
                continue
            # The child used the easy homophone, not the given name.
            text(d,x,y,'消消',51)
            if k=='lost_eighteen':
                for off in (-27,27):
                    z=ease(u,.05*j,.05*j+.14)
                    d.line((x+off-22,y+30,x+off-22+44*z,y+30-61*z),RED,4)
        if k=='lost_eighteen' and u>.57:
            text(d,515,783,'－18',88,RED)
        return
    text(d,360,321,'我的弟弟',62,BLUE)
    d.line((103,393,612,393),BLUE,3)
    if k=='underline':
        for j,s in enumerate(('弟弟走了一步。','弟弟又走了一步。')):
            y=504+122*j
            text(d,321+21*j,y,s,47)
            q=ease(u,.39*j,.38+.39*j)
            if q>.02:
                d.line([(155+b,y+34+5*sin(b*.24)) for b in range(int(130*q)+1)],RED,4)
        return
    text(d,197,518,'他叫',54)
    for j in range(2):
        x=317+103*j
        d.rectangle((x-50,468,x+50,568),outline='#b57466',width=3)
        if k!='blank_name' and u>.18+.154*j:
            text(d,x,517,'小明'[j],79,BLUE)
    text(d,506,536,'。',61)
    if k=='blank_name':
        pencil(d,461-113*ease(u,.08,.67),664-75*ease(u,.44,.87),RED)
    else:
        pencil(d,282+197*ease(u,.09,.61),569+13*sin(t*9))


# 14. Through the book, a red circle gets smaller and smaller as the
# unmarked sea grows larger. Grandfather has his own seated paper rig.
def _grandfather(d,x,y,t,talk=False,laugh=False):
    bob=(5 if not laugh else 11)*sin(t*(3 if not laugh else 9))
    d.rounded_rectangle((x-71,y+57,x+71,y+238),30,'#704b3b')
    d.rounded_rectangle((x-66,y+55,x+66,y+221),21,'#a46142')
    d.polygon([(x-45,y+64),(x+41,y+64),(x+2,y+124)],'#e8cba0')
    for p in (-1,1):
        d.line((x+p*38,y+218,x+p*46,y+307),'#4c504b',48)
        d.rounded_rectangle((x+p*46-40,y+296,x+p*46+28,y+329),15,'#44322d')
        a=x+p*62
        d.line([(a,y+83),(a+p*13,y+158),(a-p*40,y+171+bob)],'#914d32',41,joint='curve')
        dot(d,a-p*40,y+171+bob,23,'#e4ad86')
    y+=bob
    for p in (-1,1):
        dot(d,x+p*72,y+11,17,'#d69a74')
    d.rounded_rectangle((x-70,y-66,x+70,y+75),51,'#f2bd8d')
    d.polygon([(x-68,y+14),(x-77,y-46),(x-46,y-82),(x+45,y-82),
               (x+76,y-46),(x+70,y+20),(x+60,y+17),(x+47,y-37),
               (x+17,y-47),(x-47,y-36),(x-58,y+13)],'#b8b8a7')
    for j in range(5):
        dot(d,x-51+26*j,y-58-13*sin(j*pi/4),24,'#d7d7c7')
    d.line((x-9,y+1,x+9,y+1),INK,5)
    for p in (-1,1):
        a=x+p*33
        d.ellipse((a-24,y-24,a+24,y+23),outline=INK,width=5)
        d.line((a-14,y-32,a+11,y-35),'#837a72',5)
        if laugh or sin(3*t)>.988:
            d.arc((a-11,y-3,a+10,y+11),189,350,INK,4)
        else:
            dot(d,a-5,y+5,6,INK)
    dot(d,x-6,y+47,18,'#6d3429',4+11*abs(sin(11*t)) if talk else 5)
    for p in (-1,1):
        dot(d,x-6+p*16,y+33,20,'#dfd5ba',9)


def _shore(d,t,u,night=False):
    d.rectangle((0,0,720,1280),'#49617a' if night else '#f6c18c')
    dot(d,484,310,116,'#f9e6b5')
    if night:
        for i in range(26):
            dot(d,25+(i*149)%671,75+(i*47)%226,1.6+1.2*sin(t*3+i),PAPER)
    for j,(y,c) in enumerate(((361,'#9bb3a6'),(403,'#608d8b'),(455,'#386c76'))):
        d.polygon([(0,y),(120,y-35),(216,y+16),(555,y-12),(720,y-72),
                   (720,660),(0,660)],c)
    d.rectangle((0,452,720,1280),'#3a6979' if night else '#568f99')
    for n in range(14):
        y=465+25*n
        x=477+43*sin(n*29+t*2)
        d.line((x-59+n*2,y,x+18+n*2,y),'#efd8a0',5)
    for j in range(5):
        points=[(i,540+j*58+8*sin(i*.021-2*t+j)+.074*i) for i in range(-4,730,7)]
        d.line(points,'#c3d6bf',4+j)
        if j==4:
            d.polygon(points+[(720,1280),(0,1280)],'#c69c72')
    for n in range(3):
        x=144+42*n+22*t
        y=214+26*sin(n*3.8)
        a=12*cos(6*t+n)
        d.line([(x-19,y-a),(x,y+4),(x+22,y-a)],INK,3)


def _bus(d,x,y,s,a):
    def r(l,t,rr,b,c):
        d.rectangle((x+l*s,y+t*s,x+rr*s,y+b*s),c)
    for j in (-1,1):
        dot(d,x+145*j*s,y+126*s,32*s,INK)
        dot(d,x+145*j*s,y+126*s,16*s,'#b68855')
    d.rounded_rectangle((x-198*s,y-147*s,x+198*s,y+122*s),round(43*s),'#b6513e')
    r(-183,-99,183,11,'#334f56')
    r(-177,-92,177,5,'#8bb1b8')
    r(-6,-94,6,9,'#334f56')
    r(-196,16,196,55,'#f9e9b7')
    r(-89,56,89,112,'#34526f')
    text(d,x,y+85*s,'B7069',max(12,round(52*s)),PAPER)
    for p in (-1,1):
        dot(d,x+p*144*s,y+78*s,22*s,'#ffdd86')
    if s>1:
        circle(d,x,y+85*s,124,51,a)


def _reader(im,k,t,u):
    if k=='paw':
        d=ImageDraw.Draw(im)
        for j in range(7):
            q=ease(u,.06*j,.25+.06*j)
            if q<.01:
                continue
            x=60+j*98
            y=817-32*(j%2)
            dot(d,x,y,21*q,'#825839',16*q)
            for i in range(3):
                dot(d,x-17+16*i,y-22-8*(i%2),8*q,'#825839')
        return
    if k in ('reading','delighted','listen','laugh','why_sea','nestle'):
        d=_home(im,t,True)
        _grandfather(d,487,399,t,k in ('laugh','why_sea'),k=='laugh')
        scoot=(ease(u,.13,.41)+ease(u,.49,.79)) if k=='nestle' else 0
        child_x=224+49*scoot
        child_pose='talk' if k=='delighted' else 'read' if k in ('reading','listen') else 'sit'
        person(im,child_x,725-8*sin(pi*scoot)**2,'me',1.22,child_pose,
               'happy' if k in ('reading','delighted','listen') else 'right',
               t*1.91 if child_pose=='talk' else t*.42,t=t,seated=True,
               prop='book' if child_pose=='read' else None,gaze=.77 if child_pose!='read' else .13)
        d.rounded_rectangle((102,717,628,814),23,'#6e4330')
        d.rounded_rectangle((92,678,619,785),23,'#b37842')
        if child_pose!='read':
            d.polygon([(165,688),(274,698),(365,679),(380,741),(277,763),(165,748)],PAPER)
            d.line((274,698,278,761),'#a86e4d',3)
        return
    d=ImageDraw.Draw(im)
    if k in ('seaside','quiet_sea','two_pages','unread'):
        _shore(d,t,u,k!='seaside')
        if k in ('seaside','quiet_sea'):
            # Two silhouettes face a sea beyond the next line of print.
            for p,z,h in ((-1,306,203),(1,409,303)):
                y=835
                x=z+4*sin(t*2)
                d.line((x-16,y-h*.41,x-19,y),INK,22)
                d.line((x+14,y-h*.41,x+18,y),INK,22)
                d.rounded_rectangle((x-36,y-h*.75,x+36,y-h*.26),21,RED if p<0 else BLUE)
                dot(d,x,y-h*.84,42,'#ded2ab' if p>0 else '#442d2d')
                d.line([(x-28*p,y-h*.63),(358,y-103)],'#d7a477',16)
        else:
            # The gutter and edges close over the moving water, not the people.
            q=ease(u,.03,.54) if k=='unread' else 1.
            for x in (0,720):
                edge=30*q
                d.rectangle((min(x,x+edge if x==0 else x-edge),0,max(x,x+edge if x==0 else x-edge),1280),PAPER)
            d.rectangle((0,0,720,179*q),PAPER)
            d.rectangle((0,1280-421*q,720,1280),PAPER)
            d.line((360,0,360,1280),'#b29a76',6)
            for x,s in ((161,'二十一'),(549,'二十二')):
                text(d,x,820,s,27,PAPER)
        return
    if k=='volcano':
        d.rectangle((0,0,720,1280),'#214857')
        for j in range(17):
            y=54*j
            d.line([(x,y+10*sin(.021*x+t*2+.41*j)) for x in range(-4,726,7)],'#2e6471',3)
        for j in range(33):
            q=(t*.32+j*.11)%1
            x=348+(27+106*q)*sin(j*62)+13*cos(t*3+j)
            y=567-q*440
            dot(d,x,y,3+8*(1-q),'#dfa34f' if j%3 else '#e7c477')
        d.polygon([(0,801),(228,636),(284,507),(419,505),(487,662),(720,793),(720,1280),(0,1280)],'#3d3737')
        dot(d,351,512,70,'#b84c36',19)
        d.line([(302,511),(272,651),(166,761),(152,781)],'#dd7040',14)
        d.line([(404,511),(416,548),(448,571),(453,616)],'#f0a74c',10)
        text(d,360,222,'海底火山',71,PAPER)
        return
    if k=='puppy':
        _shore(d,t,u)
        d.polygon([(0,568),(720,512),(720,1280),(0,1280)],'#93a870')
        d.polygon([(0,636),(720,563),(720,775),(0,887)],'#d5b48c')
        d.rectangle((104,240,125,760),'#574735')
        d.rectangle((47,266,203,361),'#4a7564')
        text(d,128,315,'车站',37,PAPER)
        x=362
        d.line([(x-40,684),(x-79,672),(x-108,633+28*sin(12*t))],'#9d5737',22)
        dot(d,x,678,59,'#af6842',72)
        dot(d,x+18,571,65,'#bb7043')
        for p in (-1,1):
            dot(d,x+18+p*55,564,25,'#76402d',46)
            dot(d,x+18+24*p,567,7,INK)
            dot(d,x+23*p,741,25,'#f5d199',16)
        dot(d,x+18,602,28,'#fff0ba',22)
        dot(d,x+18,591,12,INK,9)
        d.line((x-32,639,x+54,639),RED,13)
        return
    if k in ('plate','seven_buses'):
        _shore(d,t,u)
        d.rectangle((0,480,720,1280),'#958777')
        if k=='plate':
            _bus(d,360,548,1.19,u)
        else:
            for j in range(7):
                r,c=divmod(j,3)
                q=ease(u,.061*j,.061*j+.29)
                _bus(d,(145+213*c if j<6 else 360)+689*(1-q),398+193*r,.46,0)
        return
    d=surface(im,2)
    if k in ('price','nuts'):
        d.polygon([(120,311),(616,311),(555,821),(178,829)],'#be864c')
        dot(d,368,332,251,'#7e482e',105)
        for j in range(35):
            x=175+(137*j)%373
            y=242+(j*43)%139-212*(1-ease(u,.012*j,.012*j+.27)) if k=='nuts' else 242+(j*43)%139
            for z in (-1,1):
                dot(d,x+z*13,y+6*z,22,'#e3ae68')
                d.line((x+z*13-7,y+6*z-4,x+z*13+7,y+6*z+4),'#be8d50',2)
        card(d,190,468,531,726)
        text(d,360,536,'花生  半斤',43)
        text(d,360,640,'三元五角',53)
        if k=='price':
            circle(d,360,640,151,53,u)
        return
    if k=='button':
        d.rectangle((104,77,624,898),'#9fc1bb')
        d.rectangle((315,77,413,898),'#82a9a2')
        for i in range(5):
            y=180+i*151
            x=364
            if i==2:
                q=ease(u,.06,.67)
                for j in range(3):
                    d.line((359,478,335+17*j,439+11*j),PAPER,3)
                y+=312*q*q-53*sin(q*pi)
                x+=174*q
            dot(d,x+3,y+6,45,'#55736f')
            dot(d,x,y,44,PAPER)
            dot(d,x,y,32,'#e0d0a7')
            for sign in (-1,1):
                dot(d,x+11*sign,y,6,INK)
        circle(d,364,480,76,74,(u-.4)*1.89)
        return
    card(d,58,165,652,893)
    if k=='glasses':
        for j in range(14):
            y=265+39*j
            text(d,356,y,'小姑娘和爷爷去看海。',28,'#787162')
        y=357+237*ease(u,.03,.78)
        d.line((321,y,397,y),INK,13)
        for x in (223,497):
            d.ellipse((x-115,y-98,x+115,y+98),outline=INK,width=12)
        return
    if k=='answers':
        for j,s in enumerate(('B7069','三元五角','第三颗')):
            y=315+179*j
            text(d,357,y,s,62)
            circle(d,357,y,173,69,(u-j*.23)*3)
        return
    for j in range(6):
        v=ease(u,.135*j,.26+.135*j)
        x=362+280*cos(pi*v)
        d.polygon([(364,184),(x,184-83*sin(pi*v)),(x,856-83*sin(pi*v)),(364,856)],'#fae7bc')
        if abs(x-364)>155:
            for n in range(7):
                y=265+n*78
                d.line((377 if x>364 else x+15,y,x-15 if x>364 else 346,y),'#c9b08b',5)
            circle(d,(364+x)*.5,340+j*62,59,32,1)


# 15. A blue aeroplane moves between the children, a neighbour's balcony
# and the space where a signature was supposed to go.
def _plane(d,x,y,s=1,angle=0):
    def z(a,b):
        return (x+s*(a*cos(angle)-b*sin(angle)),y+s*(a*sin(angle)+b*cos(angle)))
    tip=z(108,0)
    d.polygon([z(-95,-47),tip,z(-36,7)],'#9ecbe1')
    d.polygon([z(-36,7),tip,z(-61,56)],'#325679')
    d.polygon([z(-92,27),tip,z(-38,9)],'#6ca4c2')
    d.line([z(-92,27),tip],'#bfd9db',3)


def _balcony(im,k,t,u):
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,720,1280),'#9bcbd2')
    dot(d,187,191,68,'#ffe6a3')
    for j in range(4):
        x=-120+214*j+7*t
        for dx in (-37,0,39):
            dot(d,x+dx,271+66*(j%2),44,'#faeecb',42-abs(dx)*.57)
    for j in range(8):
        x=93*j
        y=449+95*sin(42*j)
        d.rectangle((x,y,x+99,1050),'#9aa9a1')
        for n in range(6):
            d.rectangle((x+27,y+22+n*54,x+58,y+47+n*54),'#7f938b')
    if k=='rooftop':
        d.rectangle((0,518,720,1280),'#cdb58b')
        d.rectangle((0,383,720,594),'#b69573')
        d.rectangle((0,371,720,396),'#f8d897')
        for x in range(0,720,99):
            d.line((x,410,x,591),'#966e4f',2)
        person(im,241,816,'me',1.15,'wave','happy',t*.8,t=t,action=ease(u,0,.41))
        person(im,454,761,'boy',1.17,'give','happy',t*.6,t=t,action=ease(u,.03,.34))
        q=ease(u,.27,.94)
        _plane(d,517+283*q,589-309*q-57*sin(pi*q),.51,-.81+.68*q)
        return
    # The same shirts hang on the line the following morning.
    x0=140 if k=='flight' else -8
    d.rectangle((x0+59,114,761,1280),'#dfbd8e')
    d.rectangle((x0+102,211,x0+542,736),'#795645')
    d.rectangle((x0+115,224,x0+529,720),'#718b87')
    d.rectangle((x0+310,216,x0+325,721),'#725141')
    d.rectangle((x0+168,219,x0+267,715),'#b8c1a3')
    for j in range(10):
        d.line((x0+72+64*j,677,x0+72+64*j,916),'#415e5c',12)
    d.rectangle((x0+40,666,720,689),'#37555a')
    d.rectangle((x0+18,881,720,968),'#bd895c')
    def line_y(x):
        return 292+57*sin((x-50)*pi/682)
    d.line([(x0+x,line_y(x)) for x in range(50,737,6)],INK,4)
    for x,col in ((203,'#e5bb65'),(611,'#e1d4ad')):
        y=line_y(x)
        x+=x0
        f=11*sin(t*2)
        d.polygon([(x-51,y),(x+44,y),(x+118,y+90),(x+67,y+122),(x+55,y+85),
                   (x+56+f,y+183),(x-61+f,y+184),(x-61,y+77),(x-82,y+123),(x-121,y+89)],col)
        d.line((x-32,y+8,x+24,y+7),PAPER,9)
        for p in (-1,1):
            d.line((x+40*p,y-22,x+40*p+4,y+23),'#986533',12)
    if k=='flight':
        v=ease(u,.02,.9)
        _plane(d,-79+582*v,461-174*sin(pi*v)+143*v,.36+.11*(1-v),-.56+1.27*v)
    else:
        q=.17*sin(t*2.37)
        _plane(d,406+14*sin(q),401,.94,-.08+q)
        d.line((365,324,367,401),'#6d4228',20)
        d.line((361,324,365,388),'#e0a34b',11)
        dot(d,366,364,6,INK)


def _envelope(d,x,y,w=1):
    r=92*w
    h=58*w
    d.rectangle((x-r+3,y-h+8,x+r+3,y+h+8),'#6f5035')
    d.rectangle((x-r,y-h,x+r,y+h),'#fae4b5')
    d.line([(x-r,y+h),(x,y-h*.35),(x+r,y+h)],'#d6af72',4)
    d.polygon([(x-r,y-h),(x,y+h*.38),(x+r,y-h)],'#e1bc79')
    d.line([(x-r,y-h),(x,y+h*.38),(x+r,y-h)],PAPER,3)
    dot(d,x,y+5,12*w,RED)


def _letters(im,k,t,u):
    if k in ('flight','rooftop','peg'):
        return _balcony(im,k,t,u)
    d=ImageDraw.Draw(im)
    if k=='seven_letters':
        frame(d,27,285,686,858,'#40645b')
        for j in range(7):
            x=155+j%3*203 if j<6 else 359
            y=406+j//3*176
            if j==6:
                for a in range(8):
                    for p in (-1,1):
                        d.line((x-84+22*a,y+49*p,x-75+22*a,y+49*p),PAPER,2)
                d.line((x-84,y-49,x-84,y+49),PAPER,2)
                d.line((x+81,y-49,x+81,y+49),PAPER,2)
                text(d,x,y,'七',43,PAPER)
            else:
                _envelope(d,x,y-488*(1-ease(u,.082*j,.29+.082*j)),.87)
        return
    if k=='ball_game':
        for j,who in enumerate(('white','boy','mint')):
            x=290+143*j+26*sin(t*3+j)
            person(im,x,641+31*j,who,.91,'run','happy',t*1.6,True,t=t)
        x=488+128*sin(t*4.4)
        dot(d,x,711,37,'#743f32',10)
        y=676-112*abs(sin(t*4.4))
        dot(d,x,y,34,PAPER)
        dot(d,x+12*sin(t*6),y,13,INK)
        person(im,111,874,'me',1.38,'back','neutral',t*.27,t=t)
        return
    if k=='new_plane':
        q=ease(u,.12,.76)
        person(im,228,822,'me',1.41,'reach','shy',t,t=t,action=ease(u,.12,.57))
        person(im,492,822,'boy',1.41,'give','shy',t,True,t=t,action=ease(u,0,.48))
        _plane(d,428-135*q,617-21*sin(q*pi),.61,.11-.2*q)
        return
    if k=='doorway':
        d.rectangle((400,0,720,905),'#704f3c')
        d.rectangle((437,28,720,820),'#d6b690')
        d.rectangle((473,93,720,412),'#74978e')
        d.rectangle((448,429,720,454),'#95633e')
        dot(d,463,524,21,'#7f613d')
        person(im,145+149*ease(u,0,.48),837,'me',1.52,'walk' if u<.41 else 'hold',
               'happy' if u<.41 else 'surprise',t*1.3,t=t,prop=None if u<.41 else 'paper',gaze=.83)
        return
    d=surface(im,2 if k in ('plum','my_answer') else 3)
    if k=='mailbox':
        d.rectangle((0,0,720,1280),'#afbd95')
        for y in range(14,1280,99):
            d.line((0,y,720,y),'#81947b',3)
        frame(d,80,204,639,854,'#33594f')
        text(d,360,318,'信 箱',69,PAPER)
        d.rectangle((139,420,581,489),'#243d34')
        d.rectangle((124,408,596,429),'#608275')
        d.rectangle((131,550,585,799),'#446c60')
        dot(d,525,683,22,'#c4b997')
        d.line((525,674,525,691),INK,6)
        # The envelope slides up through a slit and never comes back.
        q=ease(u,.15,.68)
        lay=Image.new('RGBA',(420,302))
        _envelope(ImageDraw.Draw(lay),210,127-274*q,1.53)
        im.alpha_composite(lay,(151,432))
        return
    if k=='shoe':
        for j in range(9):
            d.rectangle((0,j*152,720,j*152+7),'#855d3d')
        y=438+265*ease(u,.15,.52)-59*ease(u,.62,.93)
        _plane(d,329,684,1.31,.14)
        d.rounded_rectangle((286,y-782,448,y-85),38,'#465f76')
        d.rectangle((292,y-162,439,y-86),PAPER)
        d.rounded_rectangle((260,y-120,595,y+26),53,'#334864')
        d.rounded_rectangle((265,y-9,601,y+35),19,'#e7d8b6')
        for j in range(3):
            x=429+j*36
            d.line((x,y-102,x-13,y-46),PAPER,10)
        if u>.52:
            d.line([(257,654),(243,690),(283,697),(262,736)],'#3c6d81',6)
        return
    if k=='plum':
        d.rounded_rectangle((83,186,638,844),81,'#83553e')
        d.rounded_rectangle((128,233,587,794),47,'#54353b')
        d.rounded_rectangle((161,334,557,701),32,'#efd188')
        text(d,360,416,'酸 梅 糖',56,'#963d38')
        q=ease(u,.1,.89)
        for j in range(4):
            x=249+71*j
            y=545+69*q+38*sin(j*2)
            dot(d,x,y,43+23*q,'#9a4538',43-21*q)
            dot(d,x-9,y-8,11,'#d18050',5)
        d.line((389,635,390,641+103*q),'#9a4538',13)
        dot(d,390,641+103*q,12,'#9a4538')
        return
    if k=='sandpit':
        d.rectangle((0,0,720,1280),'#d6ac72')
        for j in range(113):
            x=(j*117)%717
            y=(j*79)%1002
            dot(d,x,y,2+j%7,'#ba8b56',2+j%4)
        dot(d,360,606,237,'#9c6c43',189)
        d.rounded_rectangle((226,377,495,768),59,'#6a8270')
        d.rounded_rectangle((240,390,479,744),48,'#b2c0a2')
        for j in range(12):
            _marble(d,282+76*(j%3),479+71*(j//3),32,(BLUE,GOLD,RED,'#6c8452')[j%4],j)
        d.rounded_rectangle((233,351,490,420),13,RED)
        d.line((238,389,484,389),'#843d34',9)
        y=382+324*ease(u,.16,.92)
        d.polygon([(0,y),(213,y+13),(395,y-52),(601,y+36),(720,y),(720,1280),(0,1280)],'#d4a66d')
        return
    if k in ('my_answer','long_letter'):
        for j in range(3 if k=='my_answer' else 2):
            q=ease(u,.14*j,.34+.14*j)
            x=67+j*70
            y=167+98*j-823*(1-q)
            card(d,x,y,x+444,y+494)
            text(d,x+143,y+64,'小川：' if k=='my_answer' else '小满：',41)
            for a in range(7):
                d.line((x+50,y+123+a*43,x+378-27*(a%3),y+123+a*43),'#8c8470',5)
            if k=='my_answer' and j==2:
                pencil(d,302+169*ease(u,.59,.94),y+379+9*sin(t*11))
        return
    card(d,65,169,654,869)
    for i in range(7):
        d.line((109,317+i*75,585,317+i*75),'#a2b7a7',2)
    if k=='old_school':
        for j in range(3):
            x=161+j*136
            d.rectangle((x,398,x+117,644),outline=BLUE,width=5)
            for b in range(3):
                for a in range(2):
                    l=x+16+a*53
                    y=419+69*b
                    d.rectangle((l,y,l+32,y+36),outline=BLUE,width=3)
        d.line([(128,391),(357,257),(575,391)],RED,6)
        pencil(d,175+382*ease(u,.03,.83),682+18*sin(t*4),RED)
    elif k=='blank_line':
        text(d,354,277,'道歉信',58)
        _plane(d,353,481,1.36,.06*sin(2*t))
        text(d,180,724,'签名',45)
        d.line((258,749,547,749),INK,4)
        pencil(d,289,728-127*ease(u,.12,.66),GOLD)
    else:
        s='对不起，我没看见。' if k=='first_letter' else '你的飞机是蓝色的。'
        text(d,353,414,s[:int(1+len(s)*ease(u,.01,.6))],47,BLUE)
        text(d,511,643,'小川',45)
        text(d,184,799,'签名',36)


# 16. Accounting for minutes. The eight-minute IOU is the first slip
# planted in the bag and the one taken home after the debt is repaid.
def _slip(d,x,y,n,day,small=False):
    if small:
        d.rectangle((x-150,y-33,x+150,y+33),'#e8d49d')
        text(d,x-74,y,day,27)
        text(d,x+64,y,str(n)+'分钟',34,RED)
    else:
        card(d,x-237,y-138,x+237,y+140)
        text(d,x,y-83,'欠 条',57)
        d.line((x-205,y-39,x+207,y-39),BLUE,2)
        text(d,x,y+11,day+'   课间',41)
        text(d,x,y+85,'借用 '+str(n)+' 分钟',50,RED)


def _pouch(im,k,u):
    d=ImageDraw.Draw(im)
    if k=='ledger':
        d.line((388,132,448,206),'#ad8a64',3)
        d.line((388,132,328,206),'#ad8a64',3)
        d.rounded_rectangle((314,203,465,373),12,'#8ca99b')
        for j in range(4):
            d.rectangle((326,226+j*31,451,254+j*31),PAPER)
            d.line((337,242+j*31,417,242+j*31),RED,2)
        d.rectangle((310,202,471,216),RED)
        return
    frame(d,-10,-10,729,1289,'#315a54')
    text(d,314,126,'课 间',53,PAPER)
    x=355+round(18*sin(pi*3*u)*(1-u)) if k=='bag' else 355
    d.line([(x-207,310),(356,180),(x+208,310)],'#d8b16d',7)
    dot(d,356,180,11,GOLD)
    d.rounded_rectangle((x-221,287,x+221,853),38,'#799a8a')
    d.rounded_rectangle((x-204,296,x+204,835),28,'#578679')
    mins=(8,5,9,4,7,6)
    days=('星期二','星期三','星期一','星期五','星期四','星期一')
    for i,n in enumerate(mins):
        if k=='extract' and i==0:
            continue
        q=ease(u,.09*i,.27+.09*i) if k=='bag' else 1
        if q>0:
            _slip(d,x,399+72*i-196*(1-q),n,days[i],True)
    layer=Image.new('RGBA',im.size)
    v=ImageDraw.Draw(layer)
    v.rounded_rectangle((x-220,336,x+220,852),32,(178,216,202,54),outline='#a4cdbd',width=5)
    v.polygon([(x-209,387),(x-155,346),(x+21,346),(x-209,579)],(246,255,228,43))
    v.polygon([(x+204,621),(x+204,688),(x+68,848),(x+11,848)],(246,255,228,35))
    im.alpha_composite(layer)
    d.rounded_rectangle((x-230,303,x+230,346),12,RED)
    for i in range(33):
        l=x-214+13*i
        d.line((l,318,l+7,333),PAPER,3)
    d.rounded_rectangle((x+135,319,x+174,384),8,'#e3b154')
    if k=='extract':
        q=ease(u,.02,.63)
        _slip(d,x+57*q,396-197*q,8,'星期二',True)
    elif k=='waiting':
        q=ease(u,.01,.37)
        d.rectangle((165,218,555,286),'#34564e')
        text(d,359,247,str(round(39*q))+' / 40 分钟',46,'#ffdc7c')
    elif k=='debt':
        d.line((168,397,170,397+361*ease(u,.01,.76)),GOLD,5)


def _hand(d,x,y,dx,c,shirt):
    # Side view. The inner edge of the palm is the contact plane.
    edge=x-18*dx
    def stroke(a,b,c0,d0,col,width):
        d.line((a,b,c0,d0),col,width)
        for xx,yy in ((a,b),(c0,d0)):dot(d,xx,yy,width/2,col)
    stroke(x+420*dx,y+134,x+98*dx,y+82,shirt,77)
    stroke(x+98*dx,y+82,x+12*dx,y+26,c,51)
    stroke(x+110*dx,y+85,x+72*dx,y+62,shirt,74)
    stroke(x+100*dx,y+43,x+70*dx,y+96,PAPER,8)
    stroke(x,y+27,x,y-34,c,37)
    stroke(x,y-21,x+4*dx,y-104,c,28)
    stroke(x+11*dx,y-14,x+19*dx,y-93,c,21)
    stroke(x+8*dx,y+8,x+43*dx,y-31,c,21)
    d.line((edge+dx*4,y+1,edge+dx*15,y-4),'#c58156',3)


def _recess(im,k,t,u):
    if k in ('bag','debt','ledger','extract','waiting'):
        return _pouch(im,k,u)
    d=ImageDraw.Draw(im)
    if k=='palms':
        d.rectangle((0,0,720,1280),'#a27b56')
        for x in (42,570):
            d.rectangle((x,188,x+106,850),'#764634')
            d.rectangle((x+7,207,x+29,833),'#935b3a')
        d.rectangle((0,0,720,316),'#925738')
        d.rectangle((0,253,720,310),'#b27844')
        for j,col in enumerate((BLUE,'#709954',RED)):
            z=(u-.33*j)/.33
            if 0<z<1:
                arrive=ease(z,.02,.44)
                recoil=ease(z,.47,.63)
                exit=ease(z,.61,.99)
                x=-64+406*arrive-38*recoil-368*exit
                y=591+22*j+57*(1-arrive)+33*exit-18*sin(pi*arrive)
                _hand(d,x,y,-1,'#dca373',col)
                _hand(d,720-x,y,1,'#f2b683',GOLD)
                if .42<z<.57:
                    for a in (-1,0,1):
                        d.line((360+a*17,y-144,360+a*47,y-202+15*abs(a)),PAPER,7)
        return
    if k=='return_slip':
        # The latest IOU stays visible while he walks back to his seat.
        x=129+446*(.55*u+.45*ease(u))
        y=801+23*u
        phase=t*1.13
        # The upper body grips the paper. Below the hips the normal
        # walking cycle still plants each foot independently.
        upper=Image.new('RGBA',(330,430))
        legs=Image.new('RGBA',upper.size)
        person(legs,165,417,'me',1.42,'walk','happy',phase,t=t)
        bob=round(3*sin(phase*2*tau))
        person(upper,165,417+bob,'me',1.42,'hold','happy',phase,t=t,prop='paper')
        waist=308+bob
        im.alpha_composite(legs.crop((0,waist,330,430)),(round(x)-165,round(y)-417+waist))
        im.alpha_composite(upper.crop((0,0,330,waist)),(round(x)-165,round(y)-417))
        text(d,x,y-209+bob,'两分钟',20,RED)
        return
    if k=='recess':
        person(im,190,823,'boy',1.40,'hold','happy',t,prop='ball',t=t)
        x=190+1.6*sin(t*2)
        y=618+2*sin(t*2)
        dot(d,x,y,37,'#453e35')
        dot(d,x,y,34,PAPER)
        for j in range(5):
            a=-pi/2+j*tau/5+.10*sin(t*3)
            d.line((x+10*cos(a),y+10*sin(a),x+28*cos(a),y+28*sin(a)),INK,2)
            for r,b in ((0,13),(27,7)):
                d.polygon([(x+r*cos(a)+b*cos(a+i*tau/5),
                            y+r*sin(a)+b*sin(a+i*tau/5)) for i in range(5)],INK)
        for sign in (-1,1):
            dot(d,x+sign*37,y+5,11,'#deb08c')
        person(im,507,818,'girl',1.38,'wave','happy',t,t=t,action=ease(u,.09,.62))
        # A coil of skipping rope comes unwound beside the raised hand.
        for j in range(3):
            x=453+4*j+4*sin(4*t)
            y=707+4*j
            r=54+28*ease(u,.07,.7)
            d.ellipse((x-29,y-r,x+29,y+r),outline=RED,width=6)
        d.line((469,664,432,606),GOLD,12)
        return
    if k=='doorclock':
        d.rectangle((0,0,720,1280),'#c1b09b')
        d.rectangle((0,0,720,327),'#e0cbac')
        d.rectangle((0,327,720,661),'#74998a')
        for x in range(-42,750,132):
            d.line((x,662,x+(x-360)*1.55,1280),'#9a8a78',3)
        for y in (662,742,853,999,1218):
            d.line((0,y,720,y),'#a2927d',3)
        frame(d,61,105,399,680,'#6a6254')
        d.rectangle((86,126,374,648),'#b88c58')
        d.rectangle((116,172,343,316),'#74918d')
        d.rectangle((142,427,311,487),'#385d5a')
        text(d,227,456,'洗手间',36,PAPER)
        dot(d,343,528,15,'#d7b35a')
        dot(d,556,209,121,INK)
        dot(d,556,209,112,PAPER)
        for j in range(12):
            a=j*tau/12
            dot(d,556+94*sin(a),209-94*cos(a),5,INK)
        a=tau*48/60
        b=tau*10.8/12
        d.line((556+84*sin(a),209-84*cos(a),556,209,556+58*sin(b),209-58*cos(b)),INK,7)
        a=tau*(57+3*ease(u,.06,.83))/60
        d.line((556,209,556+81*sin(a),209-81*cos(a)),RED,4)
        dot(d,556,209,7,RED)
        # The bell is close. Her first two steps are quick, then stop.
        q=ease(u,.02,.51)
        person(im,654-226*q,818-35*q,'pink',1.21,'run' if q<.98 else 'stand',
               'worry',t*1.74,True,t=t,gaze=-.81)
        return
    d=surface(im)
    if k=='pocket':
        d.rectangle((0,0,720,1280),'#d47d74')
        d.rectangle((0,313,720,1280),'#44536b')
        d.rectangle((0,322,720,401),'#324154')
        for x in (91,533):
            d.rectangle((x,305,x+41,428),'#687887')
        q=ease(u,.08,.43)
        v=ease(u,.44,.84)
        x=363
        y=314+446*v
        a=234-113*q
        h=131-37*q
        card(d,x-a,y-h,x+a,y+h)
        d.line((x-a+7,y,x+a-7,y),'#c6bc95',3)
        text(d,x,y+42,'八分钟',42,RED)
        d.polygon([(124,551),(588,551),(526,879),(199,879)],'#52627c')
        d.line((125,555,587,555),'#d3c1a1',5)
        for i in range(25):
            d.line((135+i*18,573,144+i*18,573),'#dcc398',2)
        return
    _slip(d,360,492,8 if k=='tuesday' else 3,'星期二' if k=='tuesday' else '星期三')
    if k=='borrow':
        pencil(d,279+229*ease(u,.04,.68),609+8*sin(t*14),RED)
    else:
        circle(d,363,567,78,47,u)


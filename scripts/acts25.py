"""Wutong School, 25–32. Close-ups tell the stories alongside the puppets.

All prop motion is a function of normalized shot time. Surface detail uses
the same fixed paper grain as the rest of the film. Layout is in 720 x 1280.
"""
from functools import lru_cache
from math import cos, sin, pi, tau
from PIL import Image, ImageDraw, ImageFont
from puppets import person, chair

CUTS = {
    'lockers', 'shared', 'spare', 'weigh', 'pair', 'dicts', 'tear', 'dropbrick', 'unlock', 'lastbrick', 'shut', 'measure', 'insoles', 'stackshoe', 'centimetre',
    'bookcase', 'lonelybook', 'screen', 'dino', 'jokes', 'fullshelf', 'cardfront', 'cardmany', 'reading', 'swing', 'cardturn', 'promise', 'firststar', 'twostars',
    'boiler', 'meter', 'leak', 'drops', 'spanner', 'washer', 'fixed', 'praise', 'dry', 'stopmop', 'kettles', 'doorhead', 'found', 'envelope', 'again',
    'socktest', 'sockwalk', 'specks', 'mopping', 'muddy', 'slippers', 'gone', 'hanging', 'repair', 'lift', 'knocks', 'peek', 'handshoes', 'bare',
}

PAPER = '#fff0ce'
INK = '#3d3432'
RUST = '#aa4835'
PINE = '#34625d'
GOLD = '#efb13d'
SKIN = '#f0af7a'
GREEN = '#689587'
SPINES = (RUST, '#547f8b', '#6f967a', '#d89a4e', '#8b6972')


def ease(u, a=0, b=1):
    x = min(1, max(0, (u-a)/(b-a)))
    return x*x*(3-2*x)


def dot(d, x, y, r, col, h=None):
    h = r if h is None else h
    d.ellipse((x-r, y-h, x+r, y+h), col)


def box(d, x, y, w, h, col, r=0):
    d.rounded_rectangle((x, y, x+w, y+h), radius=r, fill=col)


def line(d, points, col, width=3):
    d.line(points, col, width, joint='curve')


def step(d, x, y, r, color):
    d.polygon([(x+sin(k*pi/5)*r*(.46 if k%2 else 1),
                y-cos(k*pi/5)*r*(.46 if k%2 else 1)) for k in range(10)], color)


@lru_cache(maxsize=64)
def font(size, hand):
    if hand:
        return ImageFont.truetype('/usr/share/fonts/truetype/arphic/ukai.ttc',size)
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',size,index=2)


def word(d, x, y, text, size=30, col=INK, hand=False):
    f=font(size,hand)
    l,top,r,b=d.textbbox((0,0),text,font=f)
    d.text((round(x-(l+r)*.5),round(y-(top+b)*.5)),text,font=f,fill=col)


def mount(im, sprite, x, y, angle=0, scale=1):
    if scale!=1:
        sprite=sprite.resize(tuple(max(1,round(n*scale)) for n in sprite.size),Image.Resampling.LANCZOS)
    if angle:
        sprite=sprite.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)
    im.alpha_composite(sprite,(round(x-sprite.width/2),round(y-sprite.height/2)))


def wood(d, night=False):
    c=('#785049','#70493e','#5b403a','#876153') if night else ('#cb9461','#c88e5b','#a96e45','#dca879')
    for k in range(10):
        y=136*k-29
        box(d,0,y,720,136,c[k%2])
        box(d,0,y,720,3,c[2])
        box(d,0,y+3,720,2,c[3])
        for j in range(8):
            x=(113*j+29*k)%746-60
            line(d,[(x,y+21+j*13),(x+54+8*sin(k+j),y+20+j*13)],c[3],1)
        dot(d,(k*103)%620+40,y+80,18,c[2],4)
        dot(d,(k*103)%620+40,y+80,14,c[k%2],3)


def tiles(d, night=False):
    a,b,c=('#384958','#465c68','#53656c') if night else ('#86aaa1','#c3d7c4','#d0e0cc')
    box(d,0,0,720,1280,a)
    for j in range(9):
        for k in range(5):
            box(d,k*160-31,j*160-30,157,157,b if (j+k)%2 else c,3)
            box(d,k*160-28,j*160-27,151,3,c)


def standing(im,x,y,s,who,pose,mood,t,*,flip=False,prop=None,action=1):
    dot(ImageDraw.Draw(im),x+5,y,63*s,'#766655',9*s)
    person(im,x,y,who,s,pose,mood,t*(1 if pose=='walk' else .57),
           flip=flip,prop=prop,t=t,action=action)


# 25. A brick drops through a torn seam. The last shot measures the
# extra strip of shelf the shoes need, against the still-empty right half.
def _brick(d,x,y):
    box(d,x-97,y-32,194,70,'#a54733',2)
    d.polygon([(x-97,y-32),(x-72,y-55),(x+119,y-55),(x+97,y-32)],'#dd7951')
    d.polygon([(x+97,y-32),(x+119,y-55),(x+119,y+15),(x+97,y+38)],'#76382b')
    for k in range(6):
        dot(d,x-64+29*k,y-44,10,'#954632',4)
    for k in range(16):
        dot(d,x+((k*47)%171)-83,y-25+(k*29)%56,2+(k%2),'#cd6441',1.7)


def _lockers(im,d,key,t,u):
    if key=='lockers':
        box(d,0,0,720,1280,'#c5c2a3')
        box(d,0,874,720,410,'#b09675')
        box(d,0,271,720,604,'#335a57')
        for j in range(21):
            row,col=divmod(j,7)
            x,y=11+100*col,280+195*row
            box(d,x,y,96,191,GREEN if j<20 else '#d29544',3)
            box(d,x+3,y+3,90,3,'#b6c4a1')
            for k in range(3):
                box(d,x+29,y+12+k*9,40,5,PINE,2)
            box(d,x+23,y+46,50,31,PAPER,3)
            word(d,x+48,y+61,str(j+1),20)
            box(d,x+81,y+90,7,38,PINE,2)
            for offset in ((32,62) if j<20 else (47,)):
                q=ease(u,.019*j+.03,.019*j+.26)
                if q>0:
                    yy=y+152-22*(1-q)
                    dot(d,x+offset,yy,11,PAPER,13)
                    box(d,x+offset-12,yy-2,24,15,PAPER,2)
        if u>.53:
            x,y=658,759
            for j in range(7):
                a=-pi+j*pi/6
                v=ease(u,.53,.81)
                line(d,[(x+cos(a)*46,y+sin(a)*46),
                        (x+cos(a)*(46+21*v),y+sin(a)*(46+21*v))],PAPER,5)
        return
    box(d,0,0,720,1280,'#6c9789')
    for y in (-12,185,906,1119):
        box(d,0,y,720,14,PINE)
        box(d,0,y+15,720,4,'#9fbaa2')
    box(d,60,218,600,660,'#254341',14)
    box(d,92,266,536,538,'#456a63')
    d.polygon([(60,878),(92,804),(628,804),(660,878)],'#8eb19d')
    for j in range(4):
        box(d,257,319+22*j,206,8,'#264240',3)
    if key in ('shared','spare'):
        for k,name in enumerate((['小满','阿哲'] if key=='shared' else ['一人用'])):
            q=ease(u,.07+.23*k,.36+.23*k)
            x=360 if key=='spare' else 230+260*k
            y=548-42*(1-q)
            if q>0:
                box(d,x-80,y,160,74,'#2f534e')
                box(d,x-80,y-6,160,74,PAPER)
                box(d,x-28,y-17,56,21,'#d5ba80')
                word(d,x,y+30,name,45,INK,True)
        if key=='shared':
            line(d,[(360,310),(360,310+526*ease(u,.03,.51))],'#ead29d',6)
        return
    if key not in ('shut','open'):
        _brick(d,351,779)
    q=ease(u,.09,.85) if key=='unlock' else 1-ease(u,.12,.74) if key=='shut' else 1
    width=round(606*cos(1.57*q))
    if width<3:return
    x=56+width
    d.polygon([(56,208),(x,208-22*q),(x,884+33*q),(56,884)],'#cd8f42')
    box(d,x-2,208-22*q,12,675+54*q,'#8f613c')
    for k in range(3):
        box(d,56+width*.34,292+k*29,width*.32,12,'#734c36',4)
    if width>226:
        box(d,56+width*.5-94,450,188,80,PAPER,4)
        word(d,56+width*.5,490,'小东',45,INK,True)
    if width>38:
        box(d,x-34,536,16,93,'#704630',8)
        if key=='shut' and u>.71:
            h=23*(1-ease(u,.71,.9))
            d.arc((x-65,590-h,x-24,641-h),180,360,'#ccd4be',7)
            box(d,x-76,617,64,52,'#614129',6)
            box(d,x-71,618,52,43,'#efbe60',5)
            dot(d,x-44,635,7,INK)
            line(d,[(x-44,635),(x-44,651)],INK,6)


def _satchel(d,key,t,u):
    wood(d)
    x=360
    y=465
    if key=='weigh':
        box(d,139,460,442,446,'#436463',36)
        box(d,132,451,442,444,'#7ca39b',36)
        dot(d,360,720,157,PINE)
        dot(d,360,720,144,PAPER)
        for j in range(-12,13):
            a=j*pi/16
            b=114 if j%3 else 101
            line(d,[(360+b*sin(a),720-b*cos(a)),(360+132*sin(a),720-132*cos(a))],INK,4)
        a=ease(u,.23,.62)*1.67+.21*sin(26*u)*sin(pi*ease(u,.23,.79))
        line(d,[(360,720),(360+110*sin(a),720-110*cos(a))],RUST,9)
        dot(d,360,720,16,INK)
        y=354-122*(1-ease(u,.05,.38))+8*sin(18*u)*sin(pi*ease(u,.20,.7))
    if key in ('tear','dropbrick'):
        y=368
        x+=5*sin(54*u)*(1-u)
        if key=='dropbrick':
            v=min(1,u/.53)
            yo=472+340*v*v-42*sin(ease(u,.53,.73)*pi)-10*sin(ease(u,.73,.91)*pi)
            dot(d,362,854,58+59*v,'#916342',12)
            _brick(d,355+12*v,yo)
            for k in range(7):
                z=ease(u,.52,.86)
                if .02<z<.97:
                    dot(d,352+(-1)**k*(90+15*k*z),846-(48+6*k)*sin(pi*z),5*(1-z),'#f2cd96')
    dot(d,x,y-108,68,'#693428',74)
    dot(d,x,y-108,48,'#c58958',58)
    box(d,x-178,y-121,356,281,'#793828',44)
    if key=='dicts':
        for j,c in enumerate((PINE,RUST)):
            p=ease(u,.06+j*.31,.5+j*.31)
            xx=x-139+143*j
            yy=32+310*p
            box(d,xx,yy,136,218,c,3)
            box(d,xx+5,yy+5,126,9,PAPER)
            word(d,xx+66,yy+51,'字典',36,PAPER)
    else:
        box(d,x-170,y-120,340,279,'#b9583b',44)
        box(d,x-139,y-98,278,82,'#c9764f',28)
        box(d,x-68,y-78,136,41,PAPER,5)
        word(d,x,y-58,'书 包',25,INK,True)
    box(d,x-169,y-10,338,158,'#9e432f',31)
    box(d,x-125,y+9,250,126,'#ca6644',20)
    box(d,x-111,y+41,222,8,'#753627',3)
    box(d,x+55,y+44,16,33,'#edc36b',3)
    if key in ('tear','dropbrick'):
        z=1 if key=='dropbrick' else ease(u,.1,.85)
        for j in range(13):
            left=x-126+20*j
            extra=max(0,min(1,z*14-j))
            line(d,[(left,y+148),(left+9,y+148+21*extra)],PAPER,3)
        line(d,[(x-126,y+154),(x-125+250*z,y+154)],INK,6)


@lru_cache(maxsize=2)
def _shoe(laces):
    sp=Image.new('RGBA',(288,161))
    p=ImageDraw.Draw(sp)
    p.polygon([(6,125),(9,20),(96,10),(129,53),(208,83),(264,90),(279,121)],'#77462e')
    box(p,3,109,281,45,'#372c28',13)
    box(p,3,106,281,34,'#e8dbb9',13)
    box(p,13,6,83,88,'#9d5732',12)
    p.polygon([(10,113),(24,34),(97,19),(165,70),(241,85),(275,108),(266,120),(42,120)],'#ba774c')
    box(p,9,14,51,105,'#8c4d33',8)
    line(p,[(76,105),(87,74),(139,84),(190,104)],'#f1ce89',6)
    for j in range(4):
        x,y=95+j*23,41+j*12
        dot(p,x,y,7,'#62352b')
        if laces:line(p,[(x,y),(x+14,y-18)],PAPER,6)
    for j in range(12):
        box(p,18+22*j,146,13,14,INK)
    return sp


def _ruler(d,y):
    box(d,98,y,510,63,'#d69e46',4)
    box(d,98,y,510,55,'#f5c477',4)
    for j in range(31):
        x=105+j*17
        line(d,[(x,y+1),(x,y+(9 if j%5 else 23))],INK,2)
        if not j%5:word(d,x+(7 if j==0 else -6 if j==30 else 0),y+36,str(j),19)


def _shoes(im,d,key,t,u):
    if key=='centimetre':
        _lockers(im,d,'open',t,u)
        box(d,156,449,136,49,PAPER)
        box(d,429,449,136,49,PAPER)
        word(d,224,472,'阿哲',32,INK,True)
        word(d,497,472,'小满',32,INK,True)
        for j in range(15):
            box(d,358,419+28*j,5,13,PAPER)
        _ruler(d,827)
        mount(im,_shoe(False),235,734)
        mount(im,_shoe(False),235,595,180)
        q=ease(u,.09,.52)
        line(d,[(360,819),(360+17*q,819)],RUST,9)
        line(d,[(377,818),(377,812-56*q)],RUST,4)
        if q>.2:
            word(d,469,745,'一厘米',34,PAPER,True)
            line(d,[(420,779),(384,790),(392,778)],PAPER,4)
        return
    wood(d)
    if key=='pair':
        for j in range(2):
            mount(im,_shoe(True),315+112*j,444+j*225+30*(1-ease(u,.04+.2*j,.58+.2*j)),8,1.43)
        return
    q=ease(u,.04,.86) if key=='stackshoe' else 0
    mount(im,_shoe(key=='measure' or key=='insoles' and u<.23),275,700)
    mount(im,_shoe(key=='measure' or key=='insoles' and u<.33),
          439-164*q,438+123*q-129*sin(pi*q),180*q)
    if key=='measure':
        _ruler(d,812+82*(1-ease(u,.06,.62)))
    if key=='insoles':
        for j in range(2):
            v=ease(u,.18+.1*j,.58+.07*j)
            if v:
                x,y=211+164*j,662-262*j
                line(d,[(x+329*v+sin(n*.5+v*7)*13,y+10-n*11*v) for n in range(23)],PAPER,6)
            v=ease(u,.41+.12*j,.93+.07*j)
            if v:
                box(d,175+169*j+340*v,724-262*j-100*v,213,13,PAPER,6)


# 26. The dinosaur moves at its reader's pace. The library counts
# impressions on the recto, but his mother counts stars on the verso.
def _shelf(d,key,t,u):
    wood(d)
    for n in range(4):
        top=32+n*300
        box(d,11,top,698,272,'#70492f',4)
        box(d,21,top,681,258,'#563629',4)
        box(d,0,top+266,720,12,'#e5b672')
        box(d,0,top+278,720,9,'#825333')
        if key=='lonelybook' and n in (1,2):
            if n==1:
                x=283+47*ease(u)
                box(d,x,top+24,101,241,'#285b53',6)
                box(d,x+7,top+38,86,6,'#ffcd64')
                box(d,x+7,top+234,86,6,'#ffcd64')
                for i,c in enumerate('恐龙上册'):
                    word(d,x+50,top+75+41*i,c,32,PAPER)
                box(d,250,top+296,220,61,PAPER)
                word(d,360,top+326,'自然科学',38,PINE,True)
            continue
        for j in range(13):
            x=33+50*j
            series=n in (1,2) and key=='fullshelf'
            h=(229 if series else 172+round(39*(1+sin(j*2.7+n))))
            if series:
                v=ease(u,.025*(j+(n-1)*13),.22+.025*(j+(n-1)*13))
                h*=v
                if h<27:continue
            y=top+264-h
            color=(RUST if n==1 else '#d69542') if series else SPINES[(j*3+n)%5]
            if key=='bookcase':
                lift=44*sin(pi*ease(u,.011*(j+n*13),.33+.011*(j+n*13)))
                y-=lift
            box(d,x,y,48,h,color,3)
            box(d,x+3,y+9,42,4,PAPER,2)
            box(d,x+5,y+h-26,38,16,PAPER)
            if series and h>121:
                word(d,x+24,y+60,'笑',29,PAPER)
                word(d,x+24,y+94,'话',29,PAPER)
                if h>190:word(d,x+24,y+149,str(n*13-12+j),21,PAPER)


def _dino(d,t,u,screen=False):
    x=(224 if not screen else 207)+289*(.46*u+.54*ease(u))
    ph=t*2*tau
    y=(608 if not screen else 392)-11*abs(cos(ph))
    for j,sign in enumerate((-1,1)):
        a=ph+j*pi
        ex,ey=x+sign*33+28*sin(a),y+76-13*max(0,cos(a))
        c='#315754' if j==0 else PINE
        line(d,[(x+sign*26,y),(ex-5,ey-28),(ex,ey),(ex+17,ey)],c,17)
    d.polygon([(x-37,y-15),(x-157,y-50+13*sin(ph)),(x-103,y+2),(x-22,y+30)],'#498468')
    for j in range(5):
        a=x-60+j*29
        b=y-36-11*sin(j*.69)
        d.polygon([(a-12,b+14),(a,b-16),(a+15,b+14)],'#e8ad45')
    dot(d,x,y,85,'#498468',49)
    dot(d,x+22,y+20,55,'#8ba461',20)
    line(d,[(x+42,y+2),(x+74,y-44),(x+79,y-95)],'#498468',42)
    dot(d,x+82,y-92,31,'#498468')
    dot(d,x+111,y-87,36,'#498468',22)
    dot(d,x+89,y-103,8,PAPER)
    dot(d,x+91,y-103,5,INK)
    line(d,[(x+108,y-83),(x+126,y-80),(x+139,y-83)],PINE,4)
    for j in range(3):dot(d,x-44+26*j,y-21+4*sin(j*3),7,'#8bae68')


def _books(im,d,key,t,u):
    if key in ('bookcase','lonelybook','fullshelf'):
        _shelf(d,key,t,u)
        return
    if key=='screen':
        box(d,0,0,720,1280,'#283944')
        for j in range(23):
            dot(d,(j*137)%720,(j*79)%170,2,'#ffe29e')
        box(d,38,170,644,376,'#182629')
        box(d,51,185,618,345,'#efe1b4')
        box(d,51,411,618,118,'#c6b572')
        _dino(d,t,u,True)
        for j in range(8):
            box(d,242+30*j,484,23,8,'#443731')
        for x,h in ((-14,837),(148,867),(351,839),(563,836),(733,850)):
            dot(d,x,h-120,97,'#172831',116)
            dot(d,x,h+95,120,'#172831',181)
        q=ease(u,.09,.67)
        box(d,211,905,293,140,'#234840',8)
        box(d,207,899,293,140,PINE,8)
        box(d,216,918,279,100,'#dac196')
        for j in range(9):line(d,[(219,922+11*j),(490,922+11*j)],'#a88256',2)
        person(im,356,1026+104*(1-q),'me',1.65,'back','neutral',t*.6,t=t)
        return
    wood(d)
    box(d,41,301,638,551,PINE,8)
    for j in range(5):
        box(d,56,295+11*j,609,484,'#b8a68b',6)
        box(d,56,291+11*j,609,484,'#e1d3ab',6)
    box(d,55,272,606,499,PAPER,6)
    box(d,347,273,23,498,'#efdbb1')
    line(d,[(360,274),(360,773)],'#d8ba87',4)
    if key=='dino':
        word(d,211,354,'恐龙的脚印',42,PINE,True)
        for j in range(4):box(d,411,336+j*26,181,5,'#b1a586',2)
        line(d,[(69,705),(642,705)],'#ad985f',4)
        for j in range(11):
            if j<2+10*u:dot(d,98+j*46,725+12*sin(j*4),13,'#bb965b',6)
        _dino(d,t,u)
    else:
        for j in range(8):
            col,row=divmod(j,4)
            x,y=89+299*col,302+115*row
            box(d,x,y,225,98,'#dfc787',5)
            q=ease(u,.083*j,.19+.083*j)
            if q>0:
                dot(d,x+49,y+49,35*q,'#f4b73e')
                if q>.75:
                    for s in (-1,1):dot(d,x+49+s*12,y+38,4,INK)
                    d.arc((x+28,y+28,x+70,y+69),10,170,INK,4)
                word(d,x+155,y+48,'第'+str(j+1)+'则',25,PINE,True)


def _reader(im,d,key,t,u):
    s=1.58 if key=='reading' else 2.31
    x,y=351,752 if key=='reading' else 758
    dot(d,360,862,197,'#986945',26)
    chair(im,x,851,1.94)
    box(d,239,579,222,62,'#a67346',7)
    kid=Image.new('RGBA',im.size)
    person(kid,x,y,'white',s,'read','happy',t*.58,prop='book',t=t,seated=True)
    hip=y-round(s*82)
    box(d,x-67*s,hip,134*s,26,'#86552e',7)
    box(d,x-67*s,hip,134*s,9,'#cf985b',4)
    im.alpha_composite(kid.crop((0,0,720,hip+6)))
    for i in (-1,1):
        phase=t*4.2+i*pi/2
        knee=x+i*25*s
        foot=knee+28*sin(phase)
        yy=hip+88-21*cos(phase)
        line(d,[(knee,hip-9),(foot,yy)],'#343e54',round(s*20))
        dot(d,knee,hip-6,11*s,'#343e54')
        box(d,foot-13*s,yy-19,26*s,19,PAPER)
        box(d,foot-16*s,yy-5,32*s,24,'#864935',11)
        box(d,foot-16*s,yy+11,32*s,8,PAPER,4)


def _card(im,d,key,t,u):
    wood(d)
    box(d,65,277,604,605,'#27524e',7)
    box(d,59,261,604,607,PINE,7)
    box(d,82,282,560,566,'#60947c',5)
    word(d,360,347,'恐龙的故事',54,PAPER,True)
    q=ease(u,.08,.84) if key=='cardturn' else 0
    front=key in ('cardfront','cardmany') or key=='cardturn' and q<.5
    card=Image.new('RGBA',(468,407),PAPER)
    p=ImageDraw.Draw(card)
    for j in range(6):box(p,21,100+j*52,421,2,'#9cbea8')
    if front:
        word(p,234,58,'借 书 卡',34,PINE)
        line(p,[(175,102),(175,360)],'#9cbea8',2)
        for j in range(5):
            if j==0 or key=='cardmany' and u>j*.14:
                word(p,98,127+52*j,'三月一日' if j==0 else '五月'+str(j)+'日',24,INK,True)
                word(p,294,127+52*j,'林小满',30,'#36586d',True)
    else:
        word(p,234,74,'认完一页，奖一颗星',36,'#555651',True)
        for j in range(2):
            v=1 if j==0 and key=='twostars' else ease(u,.19,.50) if (j==0 and key=='firststar') or (j==1 and key=='twostars') else 0
            if v:
                r=39*(v+.21*sin(v*pi))
                step(p,111+117*j,171,r+2,RUST)
                step(p,111+117*j,171,r-1 if r>2 else 1,GOLD)
                if key=='twostars' and j==1:
                    for k in range(5):
                        a=k*tau/5
                        z=sin(pi*v)
                        line(p,[(228+48*sin(a),171-48*cos(a)),
                                (228+(48+17*z)*sin(a),171-(48+17*z)*cos(a))],RUST,4)
    w=max(2,round(468*abs(cos(q*pi))))
    y=615-66*sin(q*pi)+28*(1-ease(u,.1,.63))*(key=='cardfront')
    box(d,366-w/2,y-194,w,408,'#497963',2)
    mount(im,card.resize((w,407),Image.Resampling.BICUBIC),360,y)
    if key=='twostars':
        x=515-109*ease(u,.15,.57)
        y=901-259*ease(u,.11,.55)
        line(d,[(749,958),(x+80,y+112),(x,y)],SKIN,43)
        dot(d,x,y,21,SKIN)
        dot(d,x+90,y+112,60,SKIN)
        box(d,x-11,y-10,21,17,'#f6c19a',8)


# 27. A fixed camera returns three times to the tap. Progress on
# the meter and the diminishing light mark a longer passage of time.
def _ring(d,x,y,r,background):
    dot(d,x,y+5,r,'#293536')
    dot(d,x,y,r,'#364b4e')
    dot(d,x,y,r*.72,background)
    d.arc((x-r+4,y-r+4,x+r-4,y+r-4),201,294,'#778489',3)


def _tap(d,key,t,u):
    night=key in ('drops','again')
    tiles(d,night)
    light='#91a2a3' if night else '#dfdfcb'
    shade='#35444f' if night else '#72948d'
    dark='#263d47' if night else PINE
    bright='#c3cfce' if night else PAPER
    box(d,61,67,601,588,dark,35)
    box(d,70,50,578,575,shade,31)
    box(d,83,61,551,520,light,25)
    box(d,94,69,530,8,bright,3)
    box(d,110,118,491,92,dark,5)
    word(d,355,162,'三楼  ·  饮水处',39,bright)
    for j in range(3):
        box(d,115,295+j*34,101,8,shade,4)
    dot(d,542,327,33,shade)
    dot(d,542,327,24,dark if key=='dry' else '#d67b49')
    if key=='dry':word(d,542,409,'已用完',26,dark)
    box(d,48,767,625,392,shade,27)
    box(d,32,755,654,118,light,22)
    box(d,68,780,587,61,dark,21)
    for j in range(18):box(d,86+j*31,779,13,61,shade,5)
    dot(d,355,428,99,shade)
    dot(d,355,428,81,dark)
    box(d,302,380,105,219,shade,19)
    box(d,308,381,63,219,light,19)
    box(d,323,381,12,217,bright,5)
    box(d,287,313,134,74,dark,13)
    box(d,312,288,82,69,shade,13)
    box(d,259,264,190,42,'#9e4636',14)
    box(d,270,271,166,9,'#db774c',4)
    box(d,297,567,111,50,dark,9)
    box(d,302,572,101,25,shade,7)
    box(d,307,575,53,8,light,4)
    if key=='washer':
        q=ease(u,.05,.78)
        _ring(d,360+185*(1-q),743-109*q,54,light if q>.95 else '#c3d7c4')
        if q>.72:
            box(d,302,670-24*q,110,30,shade,6)
    if key=='dry':
        yy=687-47*ease(u,.05,.47)
        box(d,381,yy+18,100,103,PINE,18)
        box(d,401,yy+36,63,67,'#c3d7c4',14)
        box(d,268,yy,151,156,GOLD,10)
        box(d,268,yy,151,19,PAPER,5)
        box(d,281,yy+29,14,100,'#f0c361',5)
        return
    if key=='fixed':
        for j in range(3):
            a=-.7+j*.7
            f=sin(ease(u,.08,.76)*pi)
            line(d,[(354+66*sin(a),602+66*cos(a)),
                    (354+(66+31*f)*sin(a),602+(66+31*f)*cos(a))],PAPER,6)
        return
    if key in ('leak','drops','again'):
        q=(t*(1.12 if key!='leak' else 1.6))%1
        x,y=352,626+178*q*q
        dot(d,x,y,9,'#73bbca',13)
        d.polygon([(x-7,y-6),(x,y-20),(x+8,y-6)],'#73bbca')
        dot(d,x-3,y+4,3,'#def3e9')
        dot(d,x,620,6*q,'#83c4d8',15*q)
        d.ellipse((x-62*q,810-15*q,x+62*q,810+15*q),outline='#b4dbdd',width=3)
    elif key=='boiler':
        for j in (-1,1):
            x=352+270*j*(1-ease(u,.05,.4))
            if j==-1:
                line(d,[(353,613),(353,815)],'#63aeb6',21)
                for k in range(4):
                    yy=623+178*((t*2+k*.25)%1)
                    box(d,349,yy,4,11,bright,2)
                box(d,x-76,715,152,112,'#c85a3a',13)
                box(d,x-78,714,156,21,PAPER,6)
                for k in range(16):
                    if k%2:continue
                    a=t*4+k
                    line(d,[(x-59+k*8+6*sin(a+r*.38),705-4*r) for r in range(14)],bright,2)
            else:
                box(d,544,681,137,145,GOLD,13)
                box(d,543,680,139,19,PAPER,5)


def _meter(d,t,u):
    tiles(d)
    box(d,0,468,720,142,PINE,8)
    box(d,0,481,720,28,'#698c86')
    dot(d,360,549,288,PINE)
    dot(d,360,543,278,'#759889')
    dot(d,360,543,252,'#315352')
    dot(d,360,543,236,PAPER)
    for j in range(60):
        a=tau*j/60
        r=193 if j%5 else 180
        line(d,[(360+209*sin(a),543-209*cos(a)),(360+r*sin(a),543-r*cos(a))],PINE,4)
    word(d,360,412,'三 楼',36,PINE)
    v=ease(u,.04,.9)
    for j,k in enumerate(f'{361+round(555*v):04d}'):
        box(d,210+76*j,459,71,84,INK if j!=3 else RUST,4)
        word(d,245+76*j,501,k,54,PAPER)
    dot(d,360,636,63,GREEN)
    a=tau*3*v
    for j in range(4):
        b=a+j*pi/2
        line(d,[(360,636),(360+47*sin(b),636+47*cos(b))],PAPER,13)
    dot(d,360,636,19,RUST)


@lru_cache(maxsize=1)
def _spanner():
    sp=Image.new('RGBA',(390,139))
    d=ImageDraw.Draw(sp)
    dot(d,56,69,48,'#587077')
    box(d,50,39,263,61,'#788e91',20)
    box(d,73,57,175,23,'#506265',9)
    dot(d,56,69,24,'#c6965e')
    dot(d,308,69,68,'#7e9696')
    d.polygon([(295,70),(318,29),(388,29),(388,109),(318,109)],'#c6965e')
    line(d,[(47,31),(106,42),(255,42),(295,11),(343,16)],'#d1dfd7',6)
    return sp


def _tool(im,d,key,t,u):
    wood(d)
    if key=='found':
        box(d,78,239,561,607,'#b85238',67)
        box(d,108,288,501,493,'#602f28',45)
        mount(im,_spanner(),357,600-145*ease(u,.17,.74),28)
        box(d,66,671,586,201,'#af4b38',31)
        box(d,78,679,564,156,'#c36a43',27)
        box(d,128,705,455,17,'#743529',6)
        box(d,286,706,44,84,GOLD,7)
        return
    if key=='spanner':
        mount(im,_spanner(),368-49*ease(u,.12,.74),578-15*ease(u),12+17*ease(u),1.31)
        _ring(d,501,760,54,'#cb9461')
        return
    box(d,73,612,590,303,'#785136')
    box(d,63,599,590,297,'#c18848')
    q=ease(u,.16,.91)
    yy=248+291*q if key=='praise' else 365
    box(d,113,yy,485,502,PAPER)
    box(d,131,yy+18,449,463,'#cb9271')
    box(d,134,yy+21,443,457,PAPER)
    word(d,355,yy+83,'表 扬 信',54,RUST,True)
    word(d,355,yy+172,'林小满同学',35,PINE,True)
    word(d,355,yy+230,'节约用水',35,PINE,True)
    if key=='envelope':
        q=ease(u,.06,.81)
        _ring(d,398+107*(1-q),238+522*q*q,66,PAPER)
    d.polygon([(63,600),(358,714),(653,600),(653,896),(63,896)],'#e3ae63')
    d.polygon([(63,896),(350,704),(653,896)],'#eabb71')
    line(d,[(63,606),(358,715),(652,606)],'#c88d47',5)
    for j in range(6):
        d.rectangle((87+34*j,665,114+34*j,695),outline=RUST,width=2)


def _carry(im,d,key,t,u):
    if key=='stopmop':
        standing(im,359,842,1.68,'boy','stand','angry',t)
        q=ease(u,.08,.6)
        a=1.23*(1-q)
        x,y=360-269*cos(a),633-269*sin(a)
        line(d,[(x,y),(360+285*cos(a),633+285*sin(a))],'#68442a',18)
        line(d,[(x,y-3),(360+285*cos(a),630+285*sin(a))],'#c6934e',6)
        for j in range(-5,6):
            line(d,[(x,y+4*j),(x-35+j*j*.6,y+12*j+9*sin(u*9)*(1-q))],
                 '#c4c3a8' if j%2 else '#849a8a',10)
        for i in (-1,1):dot(d,360+68*i,633+68*i*sin(a),17,'#deb08c')
        return
    q=ease(u,.06,.89)
    x=225+273*q if key=='kettles' else 339+50*q
    y=830
    if key=='doorhead':
        box(d,421,18,58,872,'#6c4d3d')
        box(d,443,48,310,831,'#384750')
        width=286-183*ease(u,.36,.94)
        box(d,735-width,38,width,848,'#975f3c')
        box(d,758-width,68,width-47,319,'#88a6a0')
        box(d,761-width,411,width-57,423,'#b98454')
        dot(d,790-width,490,21,GOLD)
        x=353+185*ease(u,.36,.94)
        y-=16*sin(pi*q)
    standing(im,x,y,1.51,'me','walk','worry',t)
    for i in (-1,1):
        xx=x+i*115+9*sin(t*tau+i)
        yy=y-117+5*cos(t*tau+i)
        d.arc((xx-46,yy-47,xx+46,yy+67),180,360,INK,7)
        box(d,xx-63,yy,126,157,PINE if i<0 else RUST,20)
        box(d,xx-68,yy-6,136,21,PAPER,9)
        box(d,xx-46,yy+33,16,86,'#e5b473',7)
        dot(d,xx,yy-42,17,SKIN)


# 28. Follow traces on pale tiles. The same mud-red spots survive
# each attempted cleanup and come back in a pair of small hands.
def _sole(d,x,y,s,col,points):
    dot(d,x,y,68*s,'#87a399',133*s)
    dot(d,x,y-31*s,66*s,col,111*s)
    dot(d,x,y+63*s,57*s,col,80*s)
    for j in range(5):
        dx=(j-2)*21*s
        dot(d,x+dx,y-113*s+j*4*s,(20-j)*s,col,23*s)
    for j in range(points):
        dx=(31*sin(j*3.7))*s
        dy=(j*73%179-97)*s
        dot(d,x+dx,y+dy,7*s,INK)


def _sock(d,key,t,u):
    tiles(d)
    if key=='sockwalk':
        box(d,-221,113,457,659,'#618e88',77)
        box(d,-231,98,456,631,PAPER,72)
        box(d,-257,146,418,543,'#99b8ae',62)
        box(d,-273,158,421,523,'#bfd0bf',62)
        dot(d,61,421,30,'#6b8c87')
        dot(d,61,421,22,'#395657')
        for j in range(5):
            x,y=172+14*j,-81+211*j
            x+=205*sin(j*pi/4)+52*(-1)**j
            q=ease(u,.16*j,.16*j+.29)
            if q>0:
                _sole(d,x,y,.53*q,'#f8f8e9',0)
        return
    for j in range(2):
        y=571+19*sin(t*2+j*pi)
        x=237+246*j
        box(d,x-71,-16,142,472,'#e4a779')
        box(d,x-84,306,168,180,'#efedda',35)
        box(d,x-85,346,170,9,'#6a92a2')
        n=0 if key=='socktest' else min(j+1,int(u*4))
        _sole(d,x,y,1.43,'#fffbed',n)
    if key=='specks':
        n=min(3,int(4*u))
        word(d,362,867,'扣 '+str(n)+' 分',46,RUST)


def _floor(d,key,t,u):
    tiles(d)
    if key=='mopping':
        for j in range(6):
            y=267+105*j
            q=ease(u,.137*j,.137*j+.26)
            x=72+581*(q if j%2==0 else 1-q)
            for k in range(9):
                a=97+(k*63+j*43)%540
                if (a>x if j%2==0 else a<x):
                    dot(d,a,y+17*sin(j*k),7,'#a58d72',4)
            if j==min(5,int(u/.137)):
                line(d,[(x,y),(x+235,20)],'#965c3d',18)
                for k in range(20):
                    line(d,[(x-18+k*2,y),(x-48+k*5,y+52+13*sin(k+u*25))],
                         ('#688985','#8da79b','#f2e0b8')[k%3],10)
                box(d,x-37,y-23,74,35,PINE,6)
        return
    if key=='muddy':
        for j in range(7):
            x=112+77*j+45*(-1)**j
            y=915-109*j
            if u<=.104*j:continue
            for k in range(6):
                box(d,x-25,y-51+k*15,49 if k<3 else 41,11,RUST,5)
            for k in range(12):
                dot(d,x+47*sin(24*j+k),y+36*cos(11*k+j),3+k%4,'#bd6841')
        return
    for j in range(8):
        col,row=j%4,j//4
        x,y=139+147*col,442+253*row
        if key=='gone':
            q=ease(u,(j%3)*.25,(j%3)*.25+.28) if j in (0,2,3,5,6) else 0
            y-=690*q
            x+=(1 if j%2 else -1)*420*q
        else:
            y+=390*(1-ease(u,j*.075,j*.075+.33))
        for i in (-1,1):
            xx=x+i*32
            box(d,xx-27,y-76,56,151,'#6b8a7f',24)
            box(d,xx-27,y-82,55,151,SPINES[j%5],24)
            box(d,xx-18,y-68,37,122,'#c1c49a',16)
            box(d,xx-29,y-46,59,58,SPINES[j%5],13)
            box(d,xx-22,y-35,45,5,PAPER,2)


@lru_cache(maxsize=1)
def _sign():
    plate=Image.new('RGBA',(316,126))
    p=ImageDraw.Draw(plate)
    box(p,7,12,306,111,'#5e3c2b',7)
    box(p,2,4,306,111,'#f4cc71',7)
    box(p,10,12,290,95,INK,5)
    box(p,14,16,282,87,'#f8d687',5)
    word(p,155,59,'正在维修',52,'#7b3725')
    for x in (28,282):dot(p,x,28,6,'#794334')
    return plate


def _smallshoes(d,x,y):
    for i in (-1,1):
        xx=x+46*i
        box(d,xx-38,y-99,76,185,'#66372a',33)
        box(d,xx-35,y-94,70,175,'#efe1ba',32)
        for j in range(7):
            box(d,xx-26,y-66+21*j,52,14,RUST if j in (0,2,3,6) else '#cf7243',5)
        for j in range(8):
            dot(d,xx+26*sin(j*41+i),y+58*cos(j*12),7,'#a74e2f')


def _door(im,d,key,t,u):
    tiles(d)
    box(d,31,48,667,1142,'#574936')
    box(d,51,66,625,1106,'#415755')
    box(d,51,792,625,373,'#94a497')
    opened=key in ('peek','handshoes','bare')
    q=ease(u,.09,.79) if key=='peek' else int(opened)
    x=619-277*q
    if opened:
        standing(im,519,848,1.53,'pink','stand','worry',t)
        # Keep the lower part inside the door and show the socks,
        # while the muddy soles are passed across the sill.
        for j in (-1,1):
            box(d,519+j*36-27,805,54,50,'#f1e5c5',18)
        if key in ('handshoes','bare'):
            v=1 if key=='bare' else ease(u,.06,.73)
            xx=516-28*v
            yy=678+13*sin(t*3)-71*v
            _smallshoes(d,xx,yy)
            for j in (-1,1):dot(d,xx+j*78,yy+8,15,'#d99471')
    wobble=0
    if key=='knocks':
        for b in (.18,.52):
            a=ease(u,b,b+.26)
            if 0<a<1:
                wobble+=10*sin(tau*a)*(1-a)
                for k in range(3):
                    line(d,[(630+26*a,445+27*k),(644+51*a,424+35*k)],PAPER,5)
    x+=wobble
    box(d,47,68,x-45,1086,'#4a776d',5)
    box(d,62,90,x-77,1043,'#679385',6)
    box(d,88,151,x-136,180,'#406c62',3)
    word(d,(x+41)*.5,242,'洗手间',39,PAPER)
    for j in range(4):box(d,87,884+j*40,x-129,14,'#3d6d67',6)
    xx=x-135
    dot(d,xx,455,40,'#39645f')
    dot(d,xx,451,35,'#d8cca9')
    line(d,[(xx,449),(xx-113,449)],'#947a54',23)
    line(d,[(xx,443),(xx-113,443)],PAPER,12)
    if opened:return
    q=ease(u,.05,.65) if key=='hanging' else 1-ease(u,.08,.87) if key=='lift' else 0 if key=='knocks' else 1
    h=428-358*(1-q)
    dx=-620*(1-q)
    ang=13*sin(t*5)*(.33+1-q) if key!='knocks' else 0
    cx=xx-96+dx-2*ang
    cy=h+227
    line(d,[(cx-129,cy-29),(xx-58+dx,h),(cx+126,cy-33)],'#6f5334',6)
    mount(im,_sign(),cx,cy,ang)


def paint(im,shot,t,u):
    key=shot['opts']['cut']
    d=ImageDraw.Draw(im)
    if key in ('lockers','shared','spare','unlock','lastbrick','shut'):
        _lockers(im,d,key,t,u)
    elif key in ('weigh','dicts','tear','dropbrick'):
        _satchel(d,key,t,u)
    elif key in ('pair','measure','insoles','stackshoe','centimetre'):
        _shoes(im,d,key,t,u)
    elif key in ('bookcase','lonelybook','screen','dino','jokes','fullshelf'):
        _books(im,d,key,t,u)
    elif key in ('reading','swing'):
        _reader(im,d,key,t,u)
    elif key in ('cardfront','cardmany','cardturn','promise','firststar','twostars'):
        _card(im,d,key,t,u)
    elif key in ('boiler','leak','drops','washer','fixed','dry','again'):
        _tap(d,key,t,u)
    elif key=='meter':
        _meter(d,t,u)
    elif key in ('spanner','praise','found','envelope'):
        _tool(im,d,key,t,u)
    elif key in ('stopmop','kettles','doorhead'):
        _carry(im,d,key,t,u)
    elif key in ('socktest','sockwalk','specks'):
        _sock(d,key,t,u)
    elif key in ('mopping','muddy','slippers','gone'):
        _floor(d,key,t,u)
    elif key in ('hanging','repair','lift','knocks','peek','handshoes','bare'):
        _door(im,d,key,t,u)
    else:
        raise ValueError(f'Unknown shot insert {key}')

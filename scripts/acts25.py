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
    'chairline', 'wobble', 'threelegs', 'missing', 'hook', 'penciltrail', 'repairslip', 'fray', 'toolbox', 'drag', 'rummage', 'onescrew', 'fasten', 'stumble', 'register', 'aisle', 'seatfour',
    'curtain', 'lostdesk', 'embroider', 'scarf', 'knitting', 'learning', 'sixscarves', 'busride', 'fringe', 'stitches', 'buslook', 'hole', 'asking', 'replying', 'turnscarf', 'mended', 'whitethread', 'liang',
    'binscale', 'binparade', 'lightest', 'oranges', 'peels', 'rainpane', 'mould', 'heaviest', 'hiddenorange', 'closedcase', 'sendfruit', 'photo', 'nextdoor', 'againfruit', 'foldedhands', 'barefruit', 'leftovers',
    'ten', 'plant', 'hangtag', 'saplings', 'tinybucket', 'little', 'water', 'storm', 'brace', 'taller', 'grown', 'counting', 'green', 'oldtag', 'bucketdown', 'treeend',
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
        for k,name in enumerate((['阿哲','小满'] if key=='shared' else ['一人用'])):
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
        q=ease(u,.04,.32)
        mount(im,_shoe(False),235,734)
        mount(im,_shoe(False),235,595-24*(1-q),180)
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
          439-164*q,438+186*q-129*sin(pi*q)+4*sin(pi*ease(u,.86,.98)),180*q)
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
        box(d,211,782,293,112,'#234840',8)
        box(d,207,776,293,113,PINE,8)
        box(d,216,794,279,85,'#dac196')
        for j in range(7):line(d,[(219,797+11*j),(490,797+11*j)],'#a88256',2)
        person(im,356,867+95*(1-q),'me',1.24,'back','neutral',t*.6,t=t)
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
            v=1 if j==0 and key=='twostars' else ease(u,.12,.36) if (j==0 and key=='firststar') or (j==1 and key=='twostars') else 0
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
    y=615-20*sin(q*pi)+28*(1-ease(u,.1,.63))*(key=='cardfront')
    box(d,366-w/2,y-194,w,408,'#497963',2)
    mount(im,card.resize((w,407),Image.Resampling.BICUBIC),360,y)
    if key=='twostars':
        x=515-109*ease(u,.15,.57)
        y=901-259*ease(u,.11,.55)
        line(d,[(782,1140),(x+80,y+112)],'#e1ba8e',100)
        line(d,[(x+80,y+112),(x,y)],SKIN,43)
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
    dot(d,56,69,24,(0,0,0,0))
    dot(d,308,69,68,'#7e9696')
    d.polygon([(295,70),(318,29),(388,29),(388,109),(318,109)],(0,0,0,0))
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
        x,y=398+107*(1-q),238+522*q*q
        d.ellipse((x-66,y-62,x+66,y+70),outline='#243537',width=18)
        d.ellipse((x-66,y-66,x+66,y+66),outline='#374d4e',width=18)
        d.arc((x-62,y-62,x+62,y+62),201,305,'#778489',4)
    d.polygon([(63,600),(358,714),(653,600),(653,896),(63,896)],'#e3ae63')
    d.polygon([(63,896),(350,704),(653,896)],'#eabb71')
    line(d,[(63,606),(358,715),(652,606)],'#c88d47',5)
    for j in range(6):
        d.rectangle((87+34*j,665,114+34*j,695),outline=RUST,width=2)


def _carry(im,d,key,t,u):
    if key=='stopmop':
        dot(d,360,842,106,'#766655',13)
        boy=Image.new('RGBA',im.size)
        person(boy,359,842,'boy',1.68,'stand','angry',t*.35,t=t)
        pd=ImageDraw.Draw(boy)
        for x0 in (207,413):
            box(pd,x0,617,97,147,(0,0,0,0))
        im.alpha_composite(boy)
        q=ease(u,.08,.6)
        a=.52*(1-q)
        x,y=360-269*cos(a),633-269*sin(a)
        for i in (-1,1):
            line(d,[(360+67*i,574),(360+84*i,621),
                    (360+68*i*cos(a),633+68*i*sin(a))],'#497b9b',35)
            dot(d,360+84*i,621,17,'#497b9b')
        line(d,[(x,y),(360+285*cos(a),633+285*sin(a))],'#68442a',18)
        line(d,[(x,y-3),(360+285*cos(a),630+285*sin(a))],'#c6934e',6)
        for j in range(-5,6):
            line(d,[(x,y+4*j),(x-35+j*j*.6,y+12*j+9*sin(u*9)*(1-q))],
                 '#c4c3a8' if j%2 else '#849a8a',10)
        for i in (-1,1):dot(d,360+68*i*cos(a),633+68*i*sin(a),17,'#deb08c')
        return
    q=ease(u,.06,.89)
    x=225+273*q if key=='kettles' else 339+50*q
    y=830
    if key=='doorhead':
        box(d,421,18,58,872,'#6c4d3d')
        box(d,443,48,310,831,'#384750')
        width=286-162*ease(u,.36,.94)
        box(d,735-width,38,width,848,'#975f3c')
        box(d,758-width,68,width-47,319,'#88a6a0')
        box(d,761-width,411,width-57,423,'#b98454')
        dot(d,790-width,490,21,GOLD)
        x=353+139*ease(u,.36,.94)
        y-=5*sin(pi*q)
    dot(d,x,y,96,'#766655',13)
    from stage41 import pose,grip
    s=1.51
    hit=ease(u,.11,.36)*(1-ease(u,.46,.79)) if key=='doorhead' else 0
    dist=x-(353 if key=='doorhead' else 225)
    phase=dist/(s*63.)
    amp=ease(q,0,.09)*(1-ease(q,.92,1)) if key=='kettles' else ease(u,.35,.53)*(1-ease(u,.87,.99))
    hands={i:(i*75+4*amp*sin(phase*tau-.72+i*.3),-105+2*amp*cos(phase*tau*2-.55)) for i in (-1,1)}
    palms=pose(im,x,y,'me',s,t,eyes=.88,mood='worry',bend=10*hit,tilt=6*hit,
               step=phase,stride=(63.,0.),weight=amp,hands=hands,closed=hit>.91)
    for i in (-1,1):
        xx,hy=palms[i]
        yy=hy+47
        d.arc((xx-46,yy-47,xx+46,yy+67),180,360,INK,7)
        box(d,xx-63,yy,126,157,PINE if i<0 else RUST,20)
        box(d,xx-68,yy-6,136,21,PAPER,9)
        box(d,xx-46,yy+33,16,86,'#e5b473',7)
        grip(d,xx,hy,s,'me',i)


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
        n=0 if key=='socktest' else min(j+1,max(0,int(u*4)-j))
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


def _smallshoes(d,x,y,s):
    for i in (-1,1):
        xx=x+46*i*s
        box(d,xx-38*s,y-99*s,76*s,185*s,'#66372a',33*s)
        box(d,xx-35*s,y-94*s,70*s,175*s,'#efe1ba',32*s)
        for j in range(7):
            box(d,xx-26*s,y+(-66+21*j)*s,52*s,14*s,RUST if j in (0,2,3,6) else '#cf7243',4)
        for j in range(8):
            dot(d,xx+26*s*sin(j*41+i),y+58*s*cos(j*12),5,'#a74e2f')


def _door(im,d,key,t,u):
    tiles(d)
    box(d,31,48,667,1142,'#574936')
    box(d,51,66,625,1106,'#415755')
    box(d,51,792,625,373,'#94a497')
    opened=key in ('peek','handshoes','bare')
    q=ease(u,.09,.79) if key=='peek' else int(opened)
    x=619-277*q
    if opened:
        from stage41 import pose,grip
        v=1 if key=='bare' else ease(u,.08,.79) if key=='handshoes' else 0
        px=519-80*v
        xx,yy=px-114*v,711-40*v-12*sin(pi*v)+2*sin(t*3)
        size=.63+.22*v
        hands=None
        if key!='peek':
            hands={i:((xx+i*65*size-px)/1.56,(yy+9-848)/1.56) for i in (-1,1)}
        dot(d,px,847,89,'#706450',10)
        palms=pose(im,px,848,'pink',1.56,t,mood='worry',eyes=-.64,
                   step=-v,stride=(51.,0.),weight=sin(pi*v),
                   tilt=-5*v,bend=-6*v,hands=hands,jaw=.4+.3*sin(14*t) if key=='bare' else 0)
        # Stocking feet follow the same short shuffle as her hips.
        from puppets import _foot
        for j in (-1,1):
            dx,dy,h,_=_foot((-v+(.5 if j>0 else 0))%1,False,(51.,0.))
            box(d,px+j*25+dx*1.56*sin(pi*v)-25,818-h*1.56*sin(pi*v),50,37,'#f1e5c5',15)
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
    if opened:
        if key!='peek':
            # Only the far forearm crosses the edge of the leaf. Restore
            # its hidden part behind the shoes, never draw a second elbow.
            hx,hy=palms[-1]
            if hx<x:
                line(d,[(x+2,hy+12),(hx,hy)],'#e7ac82',23)
            _smallshoes(d,px-114*v,yy,size)
            for side in (-1,1):grip(d,*palms[side],1.48,'pink',side)
        return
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
    elif key in ('chairline','wobble','threelegs','drag'):
        _chairqueue(im,d,key,t,u)
    elif key in ('missing','hook','fasten'):
        _joint(im,d,key,t,u)
    elif key in ('penciltrail','repairslip','fray','register'):
        _letter(d,key,t,u)
    elif key in ('toolbox','rummage','onescrew'):
        _tools(d,key,t,u)
    elif key=='stumble':
        _run(d,t,u)
    elif key in ('aisle','seatfour'):
        _seatmap(d,key,t,u)
    elif key in ('curtain','lostdesk','sixscarves'):
        _lost(im,d,key,t,u)
    elif key in ('embroider','scarf','knitting','learning'):
        _knit(d,key,t,u)
    elif key in ('busride','fringe','buslook','asking','replying'):
        _bus(im,d,key,t,u)
    elif key in ('stitches','hole','turnscarf','mended','whitethread','liang'):
        _thread(im,d,key,t,u)
    elif key in ('binscale','binparade','lightest','heaviest','nextdoor'):
        _bins(im,d,key,t,u)
    elif key in ('oranges','hiddenorange','closedcase','sendfruit','photo','againfruit','foldedhands'):
        _gift(im,d,key,t,u)
    elif key in ('peels','rainpane','mould'):
        _window(d,key,t,u)
    elif key in ('barefruit','leftovers'):
        _split(d,key,t,u)
    elif key in ('ten','saplings','grown','counting','green'):
        _manytrees(im,d,key,t,u)
    elif key in ('hangtag','oldtag'):
        _treecard(im,d,key,t,u)
    elif key in ('plant','tinybucket','little','water','storm','brace','taller','bucketdown','treeend'):
        _one_tree(im,d,key,t,u)
    else:
        raise ValueError(f'Unknown shot insert {key}')


# 29. A row of waiting chairs. The loose joint at the start and the
# single pencilled ring in the register end up in the same screen position.
@lru_cache(maxsize=6)
def _seat(missing=False, damaged=False, slip=False):
    side=Image.new('RGBA',(360,460))
    d=ImageDraw.Draw(side)
    for i in (-1,1):
        x=180+104*i
        box(d,x-14,61,28,336,'#70452f',3)
        box(d,x-9,61,8,336,'#ad7342',3)
        if not (damaged and i==1):
            box(d,x-13+i*35,251,26,188,'#75442c',4)
            box(d,x-10+i*35,251,9,188,'#c08448',3)
        else:
            d.polygon([(305,251),(331,251),(331,296),(318,277),(307,302)],'#70452f')
    box(d,42,25,276,99,'#6c4228',8)
    box(d,42,22,276,90,'#bc7e48',8)
    box(d,46,27,267,7,'#d9a367',3)
    for j in range(5):line(d,[(69+j*31,53+j*9),(102+j*34,52+j*9)],'#ce9051',2)
    for x in (75,285):
        dot(d,x,78,10,'#7c4628')
        dot(d,x,78,7,'#bfcbc1')
    box(d,26,246,307,34,'#73442b',2)
    d.polygon([(25,251),(60,198),(301,198),(334,251)],'#d59c5c')
    box(d,26,250,308,13,'#b16a36')
    box(d,28,252,304,3,'#edbd7f')
    for x in (44,317):
        dot(d,x,267,9,INK)
        if not (missing and x==317):dot(d,x,267,7,'#c7d4c7')
    if slip:
        box(d,94,41,168,131,'#f6dfb6')
        box(d,143,33,80,20,'#e7c483')
        word(d,178,79,'报修单',31,RUST,True)
        for i in range(3):box(d,113,113+18*i,129,2,'#b8a58c')
    return side


def _chairqueue(im,d,key,t,u):
    if key=='chairline':
        d.polygon([(132,454),(130,375),(207,375),(207,323),(317,415),
                   (207,505),(207,454)],'#b47748')
        for j in range(4):
            v=ease(u,.11*j,.43+.11*j)
            x=99+j*166+20*(1-v)
            y=595+28*j-21*sin(v*pi)
            dot(d,x,y+114,93,'#95714b',13)
            mount(im,_seat(j==3,j==0,True),x,y,-7+5*j,.47)
        return
    if key=='drag':
        v=ease(u,.07,.85)
        x=62+447*v
        y=608+64*v+6*sin(t*27.5)*sin(pi*v)
        standing(im,x+90,y+162,1.23,'me','walk','neutral',t)
        dot(d,x-56,y+180,145,'#99714f',17)
        mount(im,_seat(True,False,True),x-54,y+35,11-11*v,.67)
        for j in range(2):
            line(d,[(35,763+j*20),(max(35,x-153),y+157+j*20)],'#ad8763',2)
        return
    v=ease(u,.09,.63)
    x=354+19*sin(t*9) if key=='wobble' else 361+34*v
    angle=4.4*sin(t*9) if key=='wobble' else -13*v
    dot(d,350,856,223,'#997454',20)
    mount(im,_seat(True,key=='threelegs'),x,556,angle,1.33)
    if key=='threelegs':
        line(d,[(496+53*v,779+57*v),(633,812)],'#794529',36)
        line(d,[(496+53*v,776+57*v),(633,808)],'#c18a53',9)


def _joint(im,d,key,t,u):
    box(d,0,0,720,1280,'#c2c6ac')
    box(d,0,219,720,322,'#a3bba1')
    box(d,0,532,720,48,'#546f64')
    box(d,0,580,720,700,'#cca274')
    v=ease(u,.15,.68)
    shift=0 if key=='fasten' else 64*sin(t*5)*(1-v if key=='hook' else 1)
    line(d,[(357,544),(360+shift,875)],'#71452d',138)
    line(d,[(324,544),(327+shift,875)],'#a67442',42)
    box(d,0,383,523,238,'#935631',7)
    box(d,0,375,521,211,'#b57646',7)
    box(d,0,337,562,82,'#d39c64',7)
    box(d,0,340,561,13,'#eece92')
    for j in range(9):
        x=(j*39)%181
        line(d,[(x,436+j*18),(x+86,435+j*18)],'#a56743',2)
    dot(d,351,512,52,'#845234')
    dot(d,351,512,41,'#492d22')
    if key=='hook':
        x=103+179*v
        line(d,[(-70,394),(80,659),(x,760)],'#323e59',112)
        box(d,x-58,716,103,97,PAPER,15)
        box(d,x-166,777,237,95,'#9e4933',48)
        box(d,x-164,845,233,25,PAPER,10)
        for i in range(3):line(d,[(x-83+i*23,762),(x-105+i*23,807)],PAPER,7)
    elif key=='fasten':
        _nut(d,351+226*(1-v),512+161*(1-v),62,pi*7*ease(u,.34,.95))


def _nut(d,x,y,r,angle):
    dot(d,x+4,y+6,r,'#584839')
    dot(d,x,y,r,'#728482')
    dot(d,x,y-r*.1,r*.91,'#c9d0be')
    d.arc((x-.78*r,y-.92*r,x+.78*r,y+.61*r),195,315,'#fff2cf',max(2,round(r*.08)))
    for j in range(2):
        a=angle+pi*.5*j
        dx,dy=.62*r*cos(a),.62*r*sin(a)
        line(d,[(x-dx,y-dy),(x+dx,y+dy)],'#44564f',max(4,round(r*.21)))


def _letter(d,key,t,u):
    wood(d)
    x,y=113,301
    box(d,x+13,y+12,493,527,'#95603b')
    box(d,x,y,493,527,PAPER)
    for j in range(7):line(d,[(x+30,y+143+53*j),(x+466,y+143+53*j)],'#a4b7ac',2)
    if key=='penciltrail':
        word(d,360,386,'生 字 本',41,PINE,True)
        q=ease(u,.08,.83)
        for j in range(5):
            if j<q*5:
                word(d,194+j*87,495+17*sin(j*4),'横平竖直。'[j],45,'#4d6277',True)
        x,y=151+427*q,659+37*sin(q*11)
        line(d,[(153+j,659+37*sin(j/427*11)) for j in range(-1,max(2,round(427*q)),2)],'#3d596d',4)
        line(d,[(x+21,y-28),(x+186,y-268)],GOLD,29)
        line(d,[(x,y),(x+27,y-36)],'#704931',8)
        return
    if key=='register':
        word(d,357,378,'校 医 登 记 簿',42,PINE,True)
        word(d,350,479,'姓　名　　林小满',31,INK,True)
        word(d,350,584,'地　点　　教　室',31,INK,True)
        word(d,349,694,'座　位　　　　　',31,INK,True)
        y=690+8*sin(t*5)
        x=384+39*ease(u,.12,.67)
        line(d,[(x,y),(x+158,y-242)],'#3f5364',16)
        line(d,[(x-5,y+6),(x+12,y-17)],INK,6)
        return
    word(d,363,379,'报 修 单',52,RUST,True)
    word(d,355,475,'林小满  ·  第三组',35,INK,True)
    word(d,354,581,'椅子缺一颗螺丝',39,PINE,True)
    word(d,353,687,'申请日期  三月一日',33,INK,True)
    box(d,246,273,231,58,'#e5c687')
    if key=='fray':
        for j in range(83):
            x=147+(51*j)%406
            y=432+(67*j)%318
            r=2+8*abs(sin(5*j))
            line(d,[(x-r,y),(x+r,y+1)],'#e2c89b' if j%3 else '#e6d8bb',5)
        for j in range(28):
            x=117+17*j
            size=18+22*sin(j*.4+u*.47)
            d.polygon([(x,829),(x+17,830),(x+8,821-size)],'#cb905f')
        for j in range(6):
            line(d,[(418+8*j,791),(415+8*j+11*sin(t*4+j),845-2*j)],PAPER,4)
    else:
        xx=186+326*ease(u,.05,.86)
        line(d,[(xx-131,-31),(xx-67,86)],'#edb181',110)
        dot(d,xx-59,112,78,SKIN)
        dot(d,xx,327,44,SKIN)
        line(d,[(xx-56,92),(xx,327)],SKIN,73)
        dot(d,xx,329,24,'#f8c59d',28)


def _tools(d,key,t,u):
    wood(d)
    if key=='toolbox':
        y=491-393*(1-ease(u,.02,.52))+21*sin(ease(u,.52,.82)*pi)
        box(d,228,y-127,264,171,INK,33)
        box(d,253,y-94,213,112,'#c88e5b',24)
        box(d,73,y,574,296,'#6a3c32',27)
        box(d,78,y+18,564,256,'#b64731',19)
        box(d,76,y+93,569,15,'#743630')
        for x in (150,500):
            box(d,x,y+65,69,90,'#888f7f',6)
            box(d,x+8,y+74,53,48,'#c0c5b4',5)
        word(d,358,y+193,'维修',44,PAPER,True)
        return
    box(d,43,239,635,640,'#742d26',22)
    box(d,58,250,602,605,'#bb6144',14)
    box(d,86,276,545,550,'#883e31',11)
    _nut(d,351,512,59 if key=='rummage' else 74,1.4+ease(u)*.8)
    if key=='rummage':
        q=ease(u,.04,.75)
        for j in range(7):
            x,y=146+49*j+79*q,393+47*j+74*q
            line(d,[(x-31,y+76),(x+42,y-117)],'#5f7168',17)
            dot(d,x+42,y-117,28,'#9ca391')
            dot(d,x+42,y-117,13,'#64352a')
        for j in range(3):
            x,y=500+71*sin(t*6)+j*61,563+51*sin(4*t+j)
            line(d,[(768,468+38*j),(x,y)],SKIN,56)
            dot(d,x,y,28,SKIN)
    else:
        for j in range(8):
            a=j*pi/4
            r=89+17*sin(t*4+j)
            line(d,[(351+r*sin(a),512+r*cos(a)),(351+119*sin(a),512+119*cos(a))],PAPER,4)


def _run(d,t,u):
    box(d,0,0,720,1280,'#ae5745')
    for j in range(6):
        y=49+j*275
        line(d,[(0,y),(720,y-126)],'#f1dfb7',9)
    # Profile of the leading knee. The shin folds under the thigh before
    # impact. The ankle remains behind the contact point throughout.
    q=ease(u,.04,.52)
    rebound=sin(pi*ease(u,.52,.63))
    x=282+134*q
    y=427+305*q*q-13*rebound
    dot(d,343,806,213,'#914739',16)
    hip=(x-235+115*q,y-380+52*q)
    heel=(x-236*q-37,y+243-292*q)
    hx,hy=heel
    line(d,[hip,(x,y)],'#212e42',154)
    line(d,[hip,(x,y)],'#3e536d',138)
    line(d,[(hip[0]-97,hip[1]-222),hip],'#344560',168)
    dot(d,*hip,84,'#344560')
    line(d,[heel,(x,y)],'#24344b',137)
    line(d,[heel,(x,y)],'#32455e',121)
    dot(d,x,y,74,'#23354a')
    dot(d,x,y-4,69,'#435975')
    d.arc((x-61,y-66,x+61,y+55),302,418,'#7085a1',5)
    dot(d,hx,hy,45,'#32455e')
    # Rotate the outsole with the folding shin.
    a=-1.43*(1-q)
    def boot(px,py):
        return (hx+px*cos(a)-py*sin(a),hy+px*sin(a)+py*cos(a))
    line(d,[boot(4,0),boot(-43,0)],PAPER,70)
    line(d,[boot(-45,-36),boot(-45,82)],'#933b2b',82)
    for j in (-36,82):dot(d,*boot(-45,j),41,'#933b2b')
    line(d,[boot(-87,-65),boot(-87,107)],PAPER,19)
    for j in (4,25):line(d,[boot(-23,j),boot(-6,j+8)],'#edba90',7)
    z=ease(u,.5,.74)
    if 0<z<1:
        for j in range(9):
            dot(d,x+z*146*sin(4*j),798-(29+j*11)*sin(pi*z),7*(1-z),'#f3b568')
    if u>.52:
        line(d,[(x+19,y+31),(x+37,y+14),(x+32,y+28),(x+46,y+21)],'#db9874',6)
    reach=ease(u,.49,.87)
    palm=(x+193-149*reach,y-448+442*reach)
    elbow=(x+102-21*reach,y-613+391*reach)
    line(d,[(hip[0]+51,hip[1]-337),elbow],'#d99827',126)
    dot(d,*elbow,62,'#d99827')
    line(d,[elbow,palm],'#e5a370',90)
    ex,ey=elbow
    for h in (-55,-17):line(d,[(ex-60,ey+h),(ex+57,ey+h+13)],PAPER,17)
    a,b=palm
    dot(d,a,b,61,SKIN,46)
    for j in range(4):
        top=b-39+j*23
        xx=a-67-11*sin(j)
        line(d,[(a+13,top),(xx,top+7)],SKIN,23)
        dot(d,xx,top+7,11,SKIN)
        if j<3:line(d,[(xx,top+19),(a-24,top+16)],'#c48057',2)


def _seatmap(d,key,t,u):
    wood(d)
    box(d,69,139,601,755,'#815639',4)
    box(d,58,124,601,751,PAPER,3)
    box(d,189,181,344,84,PINE,3)
    word(d,361,223,'黑 板',40,PAPER,True)
    for col in range(5):
        x=148+104*col
        word(d,x,318,'一二三四五'[col]+'组',24,INK,True)
        for j in range(5):
            y=366+j*95
            box(d,x-35,y,71,39,'#b6925d',4)
            box(d,x-26,y+45,52,23,GREEN,4)
    v=ease(u,.06,.78) if key=='aisle' else 1
    line(d,[(408,334),(408,334+467*v)],RUST,4)
    if key=='seatfour':
        for j in range(4):
            if u>=j*.113:word(d,358,381+j*95,'一二三四'[j],26,PAPER)
        q=ease(u,.20,.51)
        d.arc((309,635,403,727),224,224+354*q,RUST,7)


# 30. One imperfect edge in a row of six identical red scarves.
# The bus brakes. A dangling end lifts, and we see the stitches up close.
def _stripe(d,x,y,w,h,shade='#b13e35',fringe=0):
    box(d,x,y,w,h,shade,5)
    for j in range(6):
        xx=x+(j+.5)*w/6
        line(d,[(xx,y+6),(xx,y+h-10)],'#c65643',max(1,round(w*.024)))
        line(d,[(xx-6,y+h-2),(xx+fringe-5,y+h+w*.46)],'#8a352b',max(2,round(w*.038)))
        line(d,[(xx,y+h-5),(xx+fringe,y+h+w*.42)],'#bf453b',max(2,round(w*.04)))
    for k in range(2):
        line(d,[(x+4,y+h-12-11*k),(x+w-4,y+h-12-11*k)],'#eea05c',3)


def _lost(im,d,key,t,u):
    if key=='lostdesk':
        box(d,0,0,720,517,'#8b5940')
        box(d,0,16,720,484,'#477975')
        for j in range(16):
            x=j*46
            box(d,x,16,12,484,'#356760')
            box(d,x+18,16,13,484,'#508278')
        box(d,202,63,326,90,'#714b35')
        word(d,364,104,'失物招领处',47,PAPER,True)
        box(d,-1,473,723,261,'#aa794c')
        box(d,0,468,720,21,'#e1b17a')
        standing(im,322+50*ease(u),843,1.41,'me','back','neutral',t)
        return
    box(d,0,0,720,1280,'#936343')
    box(d,18,77,689,948,'#63442f')
    box(d,26,103,666,891,'#49352b')
    line(d,[(29,311),(690,311)],'#e1ba78',18)
    for j in range(6):
        x=68+j*103
        swing=11*sin(t*3+j*2.7)
        d.arc((x+3,288,x+51,365),176,351,'#d7c498',6)
        line(d,[(x+28,321),(x-8,392),(x+63,392),(x+28,321)],'#c9ad85',5)
        _stripe(d,x,386,66,325+27*sin(j*4),'#be493b',swing)
        box(d,x-7,366,80,64,'#9e322e',13)
        box(d,x-7,380,80,9,'#cb5a44')
        box(d,x+4,803,53,52,PAPER,3)
        word(d,x+30,827,str(j+1),30,INK,True)
    q=1-ease(u,.05,.71) if key=='sixscarves' else ease(u,.04,.69)
    for side in (-1,1):
        x=10+(353+12*sin(t*3))*q if side<0 else 710-(353+16*sin(t*3+.6))*q
        left=x-413 if side<0 else x
        box(d,left,0,413,1077,'#427269')
        for j in range(8):
            box(d,left+53*j,0,17,1077,'#345751',6)
            box(d,left+53*j+19,0,13,1071,'#548679',6)
        box(d,left,994,413,27,'#c9ad80')


def _knit(d,key,t,u):
    wood(d)
    if key=='embroider':
        d.polygon([(123,319),(281,227),(447,227),(601,324),(732,689),
                   (572,727),(545,629),(536,957),(169,957),(163,610),(126,743),(-8,683)],'#d59e35')
        dot(d,361,253,93,'#544031',76)
        d.polygon([(264,211),(365,325),(276,395),(206,276)],PAPER)
        d.polygon([(447,206),(365,325),(446,398),(513,274)],PAPER)
        box(d,351,334,15,611,'#ae782d')
        for i in range(5):dot(d,358,408+113*i,9,PAPER)
        box(d,381,427,152,169,'#be852e',7)
        box(d,386,427,142,159,'#daa648',5)
        word(d,457,503,'满',91,PAPER,True)
        v=ease(u,.08,.87)
        x=479+156*v
        line(d,[(493,545),(x,572+94*sin(v*pi)),(662,711)],PAPER,4)
        line(d,[(x-40,555),(x+36,457)],'#d1d5ca',6)
        return
    if key=='scarf':
        _stripe(d,184,297,175,490,'#b53a32',8*sin(t*4))
        _stripe(d,387,287,155,418,'#a8302f',-11*sin(t*4))
        box(d,103,279,492,171,'#b54231',67)
        box(d,105,265,486,151,'#c44b37',62)
        for j in range(8):line(d,[(162,278+18*j),(527,278+18*j)],'#d15b46',5)
        return
    phone=key=='learning'
    if phone:
        box(d,48,165,221,357,'#352e2c',25)
        box(d,62,187,193,306,'#ebd3ac',16)
        box(d,75,277,166,149,RUST)
        word(d,160,237,'围巾收针',33,INK,True)
        line(d,[(83,452),(232,452)],'#715e4a',5)
        dot(d,84+146*u,452,7,RUST)
        for j in (-1,1):
            line(d,[(156+j*70,286),(155-j*45,361+21*sin(j+t*6))],PAPER,7)
    x=433 if phone else 337
    _stripe(d,x-147,532,294,265)
    for i in (-1,1):
        v=sin(t*6+i*.7)
        x1,y1=x+241*i,348+49*v
        line(d,[(x1,y1),(x-i*127,629-76*v)],'#69432b',15)
        line(d,[(x1,y1-2),(x-i*124,621-76*v)],'#f1c580',9)
        line(d,[(x+472*i,y1-115),(x+217*i,y1+29)],SKIN,84)
        dot(d,x+217*i,y1+31,51,SKIN)
    for j in range(10):
        cx=x-132+29*j
        lift=7*sin(t*7+j*.67)
        if phone and j==6:lift+=29*ease(u,.3,.77)
        d.arc((cx-17,495+lift,cx+17,568),133,383,'#a8372e',10)
    dot(d,97,865,82,'#ad3e32')
    for j in range(5):
        d.arc((20+j*11,801,152+j*7,922),113,272,'#d0634b',5)
    line(d,[(164,871),(248,849),(373,899),(586,741),(571,523)],'#ad3a2a',6)


def _passenger(im,d,x,y,scale,who,t,u,brake,speaking=False):
    box(d,x-118,470,239,349,'#245754',38)
    box(d,x-110,481,223,281,'#42827e',37)
    box(d,x-123,693,246,66,'#306b66',25)
    box(d,x-109,695,225,11,'#649b89',6)
    person(im,x,y,who,scale,'talk' if speaking else 'sit','shy' if who=='me' else 'happy',t*(1.61 if speaking else .35),
           t=t,gaze=.79 if who=='me' else -.52,seated=True)
    if who=='white':
        xx=x+2*sin(t*3)
        yy=y-162*scale
        swing=17*sin(t*2.9)+35*brake
        _stripe(d,xx-37*scale,yy,36*scale,82*scale,'#a83931',swing)
        _stripe(d,xx+2*scale,yy,33*scale,71*scale,'#ca4736',.58*swing)
        box(d,xx-47*scale,yy-12*scale,94*scale,34*scale,'#ad342d',15)
        box(d,xx-37*scale,yy+9*scale,77*scale,4*scale,'#e86c48',4)


def _bus(im,d,key,t,u):
    box(d,0,0,720,1280,'#c6b695')
    box(d,0,106,720,461,'#ffca90')
    brake=sin(tau*ease(u,.15,.94)) if key=='fringe' else 0
    v=1-(1-u)**2 if key=='fringe' else u
    for j in range(10):
        x=(j*145-410*v)%1197-230
        y=173+49*sin(j*7)
        box(d,x,y,123,389,'#a8a48e' if j%2 else '#b0b69d')
        for i in range(4):
            for k in range(4):
                box(d,x+8+29*k,y+14+52*i,19,37,'#f8d498' if (i+k+j)%4==0 else '#869b8e')
    for j in range(6):
        x=(j*221-585*v)%1191-240
        box(d,x,409,19,179,'#675744')
        for i in range(3):dot(d,x+i*22-22,390-29*(i%2),54,'#7f9158')
    for x in (4,341,704):box(d,x,91,22,490,'#595f57')
    box(d,0,523,720,27,PINE)
    box(d,0,696,720,580,'#897e6b')
    box(d,0,42,720,16,'#706953')
    for x in (98,271,457,624):
        dx=7*sin(t*3.1+x)+56*brake
        line(d,[(x,53),(x+dx,153)],'#705638',11)
        d.ellipse((x+dx-34,147,x+dx+34,215),outline='#f2d692',width=12)
    bounce=7*sin(t*5)
    if key=='busride':
        _passenger(im,d,175,801+bounce,1.27,'me',t,u,brake)
        _passenger(im,d,502,799+bounce,1.22,'white',t,u,brake)
    elif key in ('fringe','replying'):
        _passenger(im,d,366+17*brake,830+bounce,2.0,'white',t,u,brake,key=='replying')
    else:
        _passenger(im,d,355,865+bounce,2.1,'me',t,u,brake,key=='asking')


def _thread(im,d,key,t,u):
    box(d,0,0,720,1280,'#c9ae89')
    q=ease(u,.1,.86) if key=='turnscarf' else 0
    w=round(545*abs(cos(q*pi)))
    left=360-w/2
    for j in range(13):
        x=left+(j+.5)*w/13
        dx=12*sin(t*3+j*.13)
        line(d,[(x,731),(x+dx,848+9*sin(t*4+j*.2))],'#a4332d',19)
        line(d,[(x+7,731),(x+dx+6,841)],'#d85235',6)
    if w<=16:return
    box(d,left,-4,w,758,'#a9332e')
    stitch=w/13
    for j in range(13):
        x=left+(j+.5)*stitch
        for k in range(14):
            yy=48+48*k
            irregular=k==13 and j in (3,4,8,10)
            yy+=18 if irregular else -3
            if j==6 and k==13 and key in ('hole','stitches'):continue
            line(d,[(x-.41*stitch,yy-30),(x,yy),(x+.41*stitch,yy-30)],'#c94a37',10)
            line(d,[(x-.31*stitch,yy-28),(x,yy-11)],'#e2684a',4)
    if key in ('hole','stitches'):
        r=11+18*(ease(u,.08,.72) if key=='hole' else 0)
        dot(d,360,656,r+7,'#73372d')
        dot(d,360,656,r,'#c9ae89')
        if key=='hole':
            line(d,[(499,650),(451,680),(398,679)],PAPER,4)
            dot(d,393,679,5,PAPER)
    if key in ('mended','whitethread','liang') or key=='turnscarf' and q>.5:
        for j in range(7):
            a=37*w/545
            y=628+j*9
            path=[(360-a,y),(360,y+3),(360+a,y+1)]
            line(d,path,'#823630',9)
            line(d,path,'#ffb380',5)
            dot(d,360+(-1)**j*a,y+1,3,'#ffc694')
    if key in ('whitethread','liang'):
        v=.61*ease(u,.03,.84) if key=='whitethread' else .61+.39*ease(u,.03,.24)
        # Reveal the existing white embroidery as the bent edge straightens.
        crop=Image.new('RGBA',(234,235))
        p=ImageDraw.Draw(crop)
        word(p,117,116,'亮',193,PAPER)
        h=max(1,round(235*v))
        im.alpha_composite(crop.crop((0,0,234,h)),(243,314))
        if v<1:
            yy=313+h
            box(d,95,yy,530,26,'#97342c',7)
            box(d,95,yy,530,7,'#db5641',4)
    if key=='turnscarf':
        line(d,[(left+w+33,458),(778,586)],SKIN,113)
        dot(d,left+w+33,454,94,SKIN,63)
        box(d,left+w-43,439,173,64,SKIN,25)
        box(d,left+w-35,447,56,37,'#f6c9a0',18)


# 31. The oranges travel right through a doorway. Their peels make
# the same trip, then separate from the fruit in the closing image.
def _orange(d,x,y,r,peeled=False):
    dot(d,x,y+4,r,'#a84f23' if not peeled else '#cf7b36',r*.9)
    dot(d,x,y,r,'#ef8b20' if not peeled else '#ffca66',r*.9)
    if peeled:
        for i in (-1,0,1):
            for j in range(2):
                a=(.5+i*.32)*pi
                b=1 if j else -1
                line(d,[(x+b*(.16+.6*abs(i))*r*sin(v*pi/14),
                         y-.8*r*cos(v*pi/14)*sin(a)) for v in range(15)],PAPER,max(1,round(.03*r)))
        dot(d,x,y-.68*r,.12*r,PAPER)
    else:
        dot(d,x-r*.45,y-r*.36,r*.21,'#ffc54b',r*.13)
        dot(d,x,y-r*.78,r*.13,PINE)
        d.polygon([(x,y-.8*r),(x+.3*r,y-1.1*r),(x+.69*r,y-1.15*r),(x+.36*r,y-.81*r)],'#577d3b')
        for k in range(5):
            dot(d,x+r*.6*cos(.7*k),y+r*.54*sin(.7*k),max(1,r*.035),'#d66b1d')


def _peel(d,x,y,r,angle=0):
    for i in range(4):
        a=angle+i*pi/2
        p=x+r*cos(a)*.53
        q=y+r*sin(a)*.44
        dot(d,p,q,r*.48,'#ce7126',r*.31)
        dot(d,p,q-4,r*.4,'#f5b34a',r*.25)
    dot(d,x,y,r*.29,'#ffe0a3',r*.22)


def _bin(d,x,y,s,tag,full=False):
    d.polygon([(x-112*s,y-249*s),(x+112*s,y-249*s),
               (x+87*s,y),(x-87*s,y)],'#487367')
    d.polygon([(x+70*s,y-249*s),(x+112*s,y-249*s),
               (x+87*s,y),(x+51*s,y)],'#325951')
    box(d,x-123*s,y-255*s,246*s,27*s,'#749e83',6)
    dot(d,x,y-247*s,111*s,'#30453b',14*s)
    if full:
        for j in range(5):_peel(d,x+(j-2)*36*s,y-(245+13*sin(2*j))*s,31*s,j)
    if tag:
        box(d,x-67*s,y-173*s,131*s,65*s,PAPER,4)
        word(d,x,y-141*s,tag,round(29*s),PINE,True)


def _bins(im,d,key,t,u):
    if key=='binparade':
        for j,who in enumerate(('boy','red','mint','me')):
            x=-39+180*j+119*ease(u)
            y=738+34*(j%2)
            standing(im,x,y,.83,who,'walk','neutral',t+.08*j)
            xx=x+52+8*sin(t*6+j*.67)
            yy=y-30+4*sin(t*11+j*.41)
            _bin(d,xx,yy,.34,None)
            d.arc((xx-33,yy-112,xx+34,yy-56),180,360,INK,4)
        return
    tag='一年级' if key=='nextdoor' else '四年级'
    heavy=key in ('heaviest','nextdoor')
    box(d,0,0,720,1280,'#b2c6ae')
    box(d,0,506,720,776,'#d8bb90')
    for j in range(4):
        box(d,0,622+j*158,720,3,'#bc996c')
    for j in range(6):
        line(d,[(j*146,508),(j*207-168,1280)],'#c7a679',3)
    q=ease(u,.07,.6)
    y=677-66*(1-q)+6*sin(q*3*pi)
    dot(d,360,884,248,'#af8b64',21)
    box(d,138,669,448,201,'#466363',24)
    box(d,127,654+11*q,464,62,'#84948a',9)
    box(d,199,744,325,86,'#d9d5a7',7)
    n=round((4270 if heavy else 510)*q)
    word(d,359,788,str(n)+' 克',44,INK)
    _bin(d,358,y,1.34,tag,heavy)


def _crate(d,x,y,s,closed=False):
    w=404*s
    box(d,x-w/2,y-109*s,w,169*s,'#87502a',round(10*s))
    if not closed:
        for j in range(8):
            xx=x+(j%4-1.5)*88*s
            yy=y-(129 if j<4 else 92)*s
            _orange(d,xx,yy,45*s)
    else:
        box(d,x-w/2,y-130*s,w,49*s,'#efc07c')
        box(d,x-34*s,y-130*s,68*s,185*s,'#a25f33')
    for j in range(2):
        box(d,x-w/2,y+(-83+73*j)*s,w,66*s,'#cc8c4c')
        box(d,x-w/2,y+(-81+73*j)*s,w,7*s,'#eeb472')
    for i in (-1,1):
        box(d,x+i*(w/2-21*s)-22*s,y-88*s,44*s,150*s,'#aa6535')
        for k in (-61,36):dot(d,x+i*(w/2-21*s),y+k*s,6*s,INK)
    if s>.45:
        box(d,x-90*s,y-63*s,180*s,101*s,PAPER,5)
        word(d,x,y-12*s,'鲜 橘',round(s*45),RUST,True)


def _window(d,key,t,u):
    rainy=key!='peels'
    box(d,0,0,720,1280,'#9c693e')
    box(d,35,15,650,619,'#94b0b5' if rainy else '#b9d7d0')
    if not rainy:dot(d,517,185,76,'#fce3a3')
    for j in range(11):
        dot(d,27+68*j,487+54*sin(j*11),91,'#779875' if rainy else '#8fa957')
    if rainy:
        for j in range(56):
            y=35+(j*13+t*(252+(j%4)*66))%476
            x=42+((j*139)%603)
            line(d,[(x,y),(x-12,y+51)],'#dce3db',3)
            dot(d,x-12,y+51,2,'#e8e8d5',5)
    box(d,0,363,720,33,'#97613a')
    box(d,332,10,37,604,'#8b5c36')
    box(d,0,577,720,281,'#daaa73')
    box(d,0,856,720,39,'#ba824b')
    box(d,0,895,720,387,'#d4c6a1')
    for j in range(12):
        x,y=93+106*(j%6),656+116*(j//6)
        if not rainy:
            q=ease(u,.051*j,.051*j+.26)
            if not q:continue
            y-=415*(1-q)
        _peel(d,x,y,56,4*j)
        if key=='mould':
            for v in range(14):
                a=v*2.39
                r=ease(u,.021*v,.06*v+.21)*(12-v*.46)
                if r:dot(d,x+v*3*cos(a),y+v*2*sin(a),r,'#efeacb' if v%3 else '#a0b492')


def _gift(im,d,key,t,u):
    if key=='hiddenorange':
        wood(d,True)
        box(d,0,185,720,632,'#5e392b')
        for j in range(4):
            box(d,21+43*j,544+39*j,276,53,SPINES[j])
            box(d,25+43*j,551+39*j,261,36,PAPER)
        x,y=499,653
        _orange(d,x,y,95)
        for j in range(3):
            a=ease(u,.08+j*.17,.61+j*.17)
            _peel(d,x-54*j+32,y+73*a,41*a if a else 1,a*4)
        for j in range(3):
            q=(t*.43+j/3)%1
            line(d,[(x+28*j+11*sin(i*.2+t*4),609-216*q-5*i) for i in range(20)],'#f6be61',3)
        box(d,0,139,720,101,'#935936')
        box(d,0,160,720,17,'#ca9158')
        return
    if key=='sendfruit':
        from stage41 import pose,grip,shade
        # Two overlapping holds. The outer palms brace the ends, and
        # the inside hands support the lower edge until the weight transfers.
        approach=ease(u,.05,.42)
        take=ease(u,.20,.48)
        leave=ease(u,.53,.81)
        settle=ease(u,.56,.93)
        x=240+123*approach+112*settle
        y=666+30*approach+13*settle-10*sin(pi*approach)+4*sin(pi*settle)
        lx=208+65*approach-58*settle
        rx=507-53*approach+34*settle
        visible=[]
        for side,px,py,s,who,hold in [(-1,lx,835,1.44,'me',1-leave),(1,rx,838,1.29,'girl',take)]:
            shade(im,px,py,55*s)
            hands={}
            for sign in (-1,1):
                end=sign==side
                spread=(1-approach) if side<0 else settle
                hx=x+side*(90 if end else 38-98*spread)
                hy=y+(0 if end else 22)
                hands[sign]=(sign*49*(1-hold)+(hx-px)/s*hold,-87*(1-hold)+(hy-py)/s*hold)
            palms=pose(im,px,py,who,s,t,mood='happy',eyes=-side*.81,lookdown=.54*hold,
                       bend=-side*(3*hold+2*sin(pi*hold)),hands=hands,
                       step=-side*(approach-settle)*.76,stride=(56.,0.),
                       weight=sin(pi*approach)+sin(pi*settle))
            for sign,(hx,hy) in palms.items():
                if hold>.03:visible.append((hx,hy,s,who,sign))
        _crate(d,x,y,.485,True)
        for hx,hy,s,who,sign in visible:
            if hy>y+12 and x-90<hx<x+90:
                # Only fingertips curl up over the lower board.
                for finger in range(3):
                    xx=hx+(finger-1)*8
                    yy=hy-(4 if finger==1 else 1)
                    box(d,xx-4,yy,8,14,'#f1b17e',4)
            else:
                grip(d,hx,hy,s,who,sign)
        return
    if key=='photo':
        box(d,0,0,720,1280,'#795231')
        box(d,29,0,662,1280,'#327065')
        box(d,47,188,611,615,'#fff1d0')
        box(d,64,204,577,492,'#9fc0b1')
        box(d,65,514,569,181,'#d7be8b')
        for j,who in enumerate(('red','me','girl','white')):
            person(im,158+j*138,632,who,1.08,'wave','happy',j*.12,t=j*.13)
        _crate(d,354,633,.64,True)
        word(d,354,749,'给弟弟妹妹的礼物',42,PINE,True)
        for i in (77,623):
            v=ease(u,(i==623)*.31,.44+(i==623)*.31)
            dot(d,i,223-105*(1-v),18,RUST)
            dot(d,i-4,217-105*(1-v),7,'#f69066')
        return
    if key=='foldedhands':
        standing(im,148,660,1.31,'me','stand','neutral',t)
        q=ease(u,.04,.65)
        x,y=429,889
        kid=Image.new('RGBA',im.size)
        person(kid,x,y,'girl',1.94,'back','neutral',t*.45,t=t)
        p=ImageDraw.Draw(kid)
        for x0 in (x-158,x+64):
            box(p,x0,606,94,163,(0,0,0,0))
        im.alpha_composite(kid)
        for i in (-1,1):
            a=x+i*76
            b=x+i*(89-77*q)
            line(d,[(a,585),(a+i*18,650),(b,694+i*7)],'#338572',39)
            dot(d,a+i*18,650,19,'#338572')
            dot(d,b,694+i*7,18,'#edaf84')
        return
    x=360+32*sin(pi*u) if key=='againfruit' else 360
    y=701-238*(1-ease(u,.08,.59))+14*sin(ease(u,.58,.84)*pi)
    dot(d,363,798,256,'#90663e',34)
    _crate(d,x,y,1.21,key=='closedcase')


def _split(d,key,t,u):
    wood(d)
    q=ease(u,.04,.84) if key=='barefruit' else 1
    for j in range(6):
        x,y=235+(j%3)*103,459+j//3*222
        _orange(d,x+189*q,y-60*q,50,q>.45)
        if q>.01:
            _peel(d,x-152*q,y+89*q,50*q,q*2.6+j)
    if key=='leftovers':
        v=ease(u,.08,.39)
        line(d,[(364,226),(364,226+605*v)],PAPER,4)
        if v>.36:
            word(d,196,301,'四年级',40,PAPER,True)
            word(d,527,301,'一年级',40,PAPER,True)


# 32. A path in the grove stays fixed. The tree grows relative to the
# child, its brace and the enamel pail. Only the hanging card stays small.
def _garden(d,evening=False,storm=False):
    sky='#859fa6' if storm else '#f5b986' if evening else '#b8d7d3'
    box(d,0,0,720,1280,sky)
    if not storm:
        dot(d,602,265 if evening else 84,67,'#f9df96')
        for x in (147,385,587):
            for j in range(4):dot(d,x+43*j,99+45*sin(x)-23*(j==1),38,'#f9ecd0')
    box(d,0,331,720,281,'#ab7e59' if evening else '#cf9a70')
    box(d,0,324,720,23,'#954f37')
    for j in range(8):
        x=j*100-20
        dot(d,x,431,38,'#6d7f73')
        box(d,x-38,431,76,158,'#6d7f73')
        dot(d,x+4,446,28,'#92aaa0')
        box(d,x-24,446,56,158,'#92aaa0')
    for j in range(23):
        dot(d,j*34,539+22*sin(j*8),48,'#637c53')
    box(d,0,544,720,745,'#859860' if not evening else '#85874f')
    d.polygon([(0,768),(720,848),(720,1280),(0,1280)],'#c6aa72' if evening else '#d6bd8d')
    for j in range(41):
        x=(j*173)%710
        y=624+(29*j)%169
        line(d,[(x-7,y-13),(x,y),(x+6,y-17)],'#627d48',3)


def _tree(d,x,y,s,t,lean=0,tag=False,small=False,braced=False):
    dot(d,x,y,110*s,'#657949',20*s)
    trunk='#815333'
    top=x+lean*s
    height=320 if small else 383
    r=11 if small else 24
    d.polygon([(x-r*s,y),(top-r*.62*s,y-height*s),
               (top+r*.7*s,y-height*s),(x+r*s,y)],trunk)
    line(d,[(x-6*s,y),(top-5*s,y-(height-36)*s)],'#a97548',max(2,round(s*5)))
    for i in (-1,1):
        line(d,[(x+lean*.64*s,y-235*s),(top+i*89*s,y-328*s)],trunk,max(2,round(s*(10 if small else 17))))
    if braced:
        line(d,[(x-53*s,y+7*s),(x+10*s,y-291*s)],'#d7b96c',max(4,round(s*14)))
        for k in range(4):
            line(d,[(x-28*s,y-(202+k*6)*s),(x+26*s,y-(207+k*6)*s)],INK,max(2,round(s*3)))
    leaves=('#4f7953','#648a49','#8fa752','#a5b85e','#739f57')
    for j,(dx,dy,r) in enumerate(((-95,347,103),(83,369,116),(-54,430,111),
                                    (49,466,106),(0,378,97))):
        a=3*sin(t*2+j*4)
        k=.55 if small else 1
        cx=top+(dx*k+a)*s
        cy=y-(dy if not small else dy*.84)*s
        dot(d,cx,cy,r*s*k,leaves[j])
        for n in range(6):
            xx=cx+cos(n*4.7+t*.03)*r*.73*s*k
            yy=cy+r*.7*sin(2.6*n+j)*s*k
            dot(d,xx,yy,7*s,leaves[(j+n)%5],4*s)
    if tag:
        xx=x+.29*s*lean
        line(d,[(xx-26*s,y-124*s),(xx,y-161*s),(xx+26*s,y-124*s)],INK,max(1,round(2*s)))
        box(d,xx-42*s,y-128*s,84*s,53*s,'#8e6036',2)
        box(d,xx-42*s,y-131*s,84*s,51*s,'#edc585',2)
        if s>.93:word(d,xx,y-104*s,'陈嘉明',round(21*s),INK,True)
        else:line(d,[(xx-23*s,y-101*s),(xx+20*s,y-101*s)],INK,2)


def _pail(d,x,y,s):
    d.arc((x-53*s,y-60*s,x+53*s,y+62*s),180,360,'#4a4440',max(2,round(5*s)))
    d.polygon([(x-57*s,y),(x+57*s,y),(x+42*s,y+89*s),(x-42*s,y+89*s)],'#44898c')
    box(d,x-60*s,y,120*s,13*s,'#194e56',3)
    box(d,x-55*s,y+16*s,110*s,7*s,'#e6dbaa',3)
    box(d,x-31*s,y+29*s,16*s,43*s,'#77b4ad',3)


def _manytrees(im,d,key,t,u):
    _garden(d,key=='counting')
    for j in range(10):
        row,col=divmod(j,5)
        x=80+137*col+21*row
        y=544+179*row
        q=ease(u,.03*j,.03*j+.41)
        s=.46 if key=='saplings' else .49+.05*row
        if key=='grown':s*=.44+.86*q
        _tree(d,x,y,s,t+j*.03,0,tag=key!='saplings',small=key=='saplings')
        if key=='ten' and q>.3:
            dot(d,x,y+34,21,PAPER)
            word(d,x,y+34,str(j+1),23,PINE)
        if key=='saplings':
            box(d,x-28,y-33,56,40,'#9a5736',6)
    if key=='counting':
        q=(u*2.99)%1
        x=79+550*q
        if .33<u<.67:x=713-x
        standing(im,x,897,.84,'me','walk','shy',t,flip=.33<u<.67)
        for j in range(3):
            if u>j/3:
                box(d,313+j*37,279,8,48,PAPER,2)
    if key=='green':
        for j in range(4):
            x=55+177*j+28*sin(t*2+j)
            y=254+390*u+29*j
            dot(d,x,y,21,'#6d8738',12)
            line(d,[(x-17,y-5),(x+20,y+8)],'#b1bc61',3)


def _treecard(im,d,key,t,u):
    _garden(d,key=='oldtag')
    box(d,145,-6,451,1290,'#78452c')
    box(d,174,0,202,1284,'#915732')
    for j in range(14):
        x=171+28*j
        line(d,[(x+13*sin(k*.31+j),-16+k*42) for k in range(33)],'#734930' if j%2 else '#a56838',5)
    if key=='oldtag':
        for j in range(9):
            x=202+42*j
            y=103+j*56
            line(d,[(x,y),(x+6,y+109)],'#b2784b',3)
    plate=Image.new('RGBA',(420,231))
    p=ImageDraw.Draw(plate)
    box(p,7,12,411,216,'#4a3420',9)
    box(p,2,0,401,218,'#c48248' if key=='oldtag' else '#dfaa60',8)
    box(p,13,10,379,196,'#d49a61' if key=='oldtag' else '#f5c978',6)
    word(p,202,117,'陈嘉明',86,INK,True)
    for x in (44,360):dot(p,x,36,11,'#754531')
    for j in range(7):
        x=47+40*j
        line(p,[(x,176+8*sin(j)),(x+40,174+8*sin(j))],'#b7814c',2)
    q=ease(u,.05,.63) if key=='hangtag' else 1
    x,y=356+14*sin(t*2.24),606+218*(1-q)
    line(d,[(x-167,y-82),(374,268+218*(1-q)),(x+147,y-83)],'#d6b97c',9)
    dot(d,373,264,17,INK)
    mount(im,plate,x,y,4*sin(t*2.26))
    if key=='hangtag':
        leave=ease(u,.65,.95)
        a=723+251*leave
        b=x+180+208*leave
        line(d,[(770,a),(b,y+31+137*leave)],SKIN,69)
        dot(d,b,y+31+137*leave,41,SKIN)


def _one_tree(im,d,key,t,u):
    _garden(d,key in ('bucketdown','treeend'),key=='storm')
    x,y=261,763
    if key=='tinybucket':
        for i,who in enumerate(('girl','me','boy')):
            x=129+226*i
            standing(im,x,817,1.12,who,'stand','happy',t+i*.2)
            yy=764-17*ease(u,.07+i*.2,.48+i*.2)
            _pail(d,x+56,yy,.83)
            dot(d,x+56,yy-48,12,SKIN)
        return
    if key in ('plant','little','water','storm','brace','taller'):
        v=ease(u,.07,.89)
        s=.73 if key!='taller' else .74+.32*v
        lean=0
        if key=='storm':lean=59*v+35*sin(t*6)
        if key=='brace':lean=77*(1-v)
        if key=='plant':
            dot(d,x,762,112,'#835f42',39)
            y-=119*(1-v)
        _tree(d,x,y,s,t,lean,tag=key!='plant',small=key!='taller',braced=key in ('brace','taller'))
        if key=='storm':
            for j in range(107):
                xx=(119*j+t*269)%728
                yy=(j*43+t*(479+19*(j%7)))%1250
                line(d,[(xx,yy),(xx+19,yy+31)],'#c9ded0',2)
        elif key=='brace':
            standing(im,478,817,1.27,'dad','bow','neutral',t,flip=True,action=ease(u,.11,.73))
            standing(im,106,840,.91,'me','reach','happy',t,action=v)
        elif key=='water':
            standing(im,498,816,1.13,'me','reach','happy',t,flip=True,action=v)
            xx,yy=433-53*v,693-36*v
            can=Image.new('RGBA',(132,165))
            _pail(ImageDraw.Draw(can),66,63,.86)
            mount(im,can,xx,yy,36*v)
            line(d,[(451,654),(xx-1,yy-15)],GOLD,19)
            dot(d,xx-1,yy-15,13,SKIN)
            for j in range(19):
                q=(t*1.12+.059*j)%1
                if u>.22 and u<.93:
                    dot(d,xx-44-77*q,yy-9+27*v+93*q*q,4,'#c9e4dd',6)
        else:
            standing(im,484,812,1.16 if key!='plant' else 1.49,
                     'me' if key!='plant' else 'boy','bow' if key=='plant' else 'stand','happy',t,
                     flip=True,action=v)
        return
    _tree(d,x,y,1.41,t,tag=True,braced=True)
    v=ease(u,.14,.74)
    if key=='bucketdown':
        standing(im,499,831,1.28,'me','bow','sad',t,flip=True,action=v)
        _pail(d,431-25*v,651+112*v,.86)
    else:
        _pail(d,406,763,.86)
        standing(im,475+312*v,837,1.28,'me','walk','shy',t)
        for j in range(3):
            v=(u*1.1+j*.33)%1
            dot(d,403+40*v+9*sin(pi*v*4),764-40*v,4*(1-v),'#c6ded4')

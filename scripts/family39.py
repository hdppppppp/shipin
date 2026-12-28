"""The two signatures and the quietest home. A receipt, the three bowls
and a phone are staged twice so that a small change carries the ending.
The animation is seekable. All coordinates use a 720 by 1280 stage.
"""
from functools import lru_cache
from math import pi, sin, cos, tau
from PIL import Image, ImageDraw, ImageFont
from puppets import person, chair

CUTS = {
    'receipt', 'boxes', 'both', 'bigname', 'smallname', 'moving', 'table', 'orders', 'notfull', 'bigbowl', 'bowls', 'beef', 'herbs', 'emptybowls', 'drawer', 'press', 'space', 'momsign', 'holdlight', 'tinyname',
    'silence', 'setup', 'record', 'points', 'argument', 'play', 'pause', 'opened', 'television', 'money', 'sums', 'doublecheck', 'hour', 'newspaper', 'early', 'practice', 'sharpener', 'markers', 'caps', 'fridge', 'more',
}
PAPER='#fff0cc'
PINE='#365f56'
INK='#3c3131'
BLUE='#335978'
RED='#bc4537'
GOLD='#eba943'
SKIN='#efae80'
NAVY='#2b404d'


def ease(u, a=0, b=1):
    q=min(1,max(0,(u-a)/(b-a)))
    return q*q*(3-2*q)


def box(d,x,y,w,h,c,r=0):
    d.rounded_rectangle((x,y,x+w,y+h),r,c)


def dot(d,x,y,r,c,h=None):
    if h is None:h=r
    d.ellipse((x-r,y-h,x+r,y+h),c)


def line(d,p,c,w=3):
    d.line(p,c,max(1,round(w)),joint='curve')


@lru_cache(maxsize=60)
def _font(n,hand):
    if hand:return ImageFont.truetype('/usr/share/fonts/truetype/arphic/ukai.ttc',n)
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',n,index=2)


def word(d,x,y,s,n,c=INK,hand=False):
    f=_font(round(n),hand)
    left,top,right,bottom=d.textbbox((0,0),s,font=f)
    d.text((round(x-(left+right)/2),round(y-(top+bottom)/2)),s,font=f,fill=c)


def stamp(im,a,x,y,scale=1,angle=0):
    if scale!=1:
        a=a.resize(tuple(max(1,round(n*scale)) for n in a.size),Image.Resampling.LANCZOS)
    if angle:
        a=a.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    im.alpha_composite(a,(round(x-a.width*.5),round(y-a.height*.5)))


def _wood(d,night=False):
    base=('#905939','#925c3c','#764831','#a66d4c') if night else ('#c0834d','#c98d56','#a2693d','#d19660')
    for k in range(11):
        y=k*127-19
        box(d,0,y,720,127,base[k%2])
        box(d,0,y,720,4,base[2])
        box(d,0,y+4,720,2,base[3])
        for j in range(9):
            x=117*j+21*k
            line(d,[((x%757)-66+i*11,y+12+j*11+sin(i*.63+j)) for i in range(10)],base[3],1)


def _hand(d,x,y,angle=0,side=1):
    """Finger extended from the lower right or left."""
    dx=side*(81+angle)
    line(d,[(x+side*441,y+811),(x+dx,y+167)],'#e1a074',149)
    line(d,[(x+side*441,y+811),(x+side*172,y+328)],'#cf943c',164)
    line(d,[(x+side*158,y+301),(x+side*177,y+338)],'#edc36e',157)
    dot(d,x+dx,y+156,75,SKIN,91)
    line(d,[(x+dx*.71,y+143),(x,y)],SKIN,44)
    dot(d,x,y,22,SKIN)
    dot(d,x,y+1,12,'#faceac',16)
    for j in range(3):
        xx=x+dx*.84+side*(34*j-4)
        yy=y+80+j*25
        dot(d,xx,yy,21,'#cf8c66',24)
        dot(d,xx+side*4,yy-1,20,SKIN,23)


# 39. The father's first signature flows well into the second space.
# A little stamp, on the same paper and at the same scale, replaces it.
def _sign(d,x,y,text,size,progress,col=BLUE):
    q=ease(progress,.02,.9)
    for j,char in enumerate(text):
        f=min(1,max(0,q*len(text)-j))
        if not f:continue
        layer=Image.new('RGBA',(size+16,size+16))
        p=ImageDraw.Draw(layer)
        word(p,(size+16)/2,(size+16)/2,char,size,col,True)
        width=min(size+16,round(16+size*f))
        crop=layer.crop((0,0,width,size+16))
        d.bitmap((x+size*j-8,y-8),crop.getchannel('A'),fill=col)
    if 0<q<1:
        px=x+len(text)*size*q
        py=y+size*(.5+.29*sin(q*11*pi))
        line(d,[(px,py),(px+139,py-212)],'#2d4355',15)
        line(d,[(px,py),(px+19,py-29)],'#e5c581',9)
        line(d,[(px,py),(px+7,py-10)],INK,6)


def _seal(d,x,y,s):
    w=107*s
    h=48*s
    d.rounded_rectangle((x-w/2,y-h/2,x+w/2,y+h/2),radius=2,outline=RED,width=max(2,round(3*s)))
    word(d,x,y,'林远川',30*s,RED,True)


def _notice(im,d,key,t,u):
    night=key in ('holdlight','tinyname')
    if not night:_wood(d)
    else:
        for j,c in enumerate(('#3e4850','#605455','#8b674b','#cb9057','#e7b367','#f9d185')):
            dot(d,360,410,544-57*j,c)
        dot(d,360,229,111,'#fff0b3')
    q=ease(u,.04,.63)
    y=252
    if key=='receipt':y+=411*(1-q)
    if key=='holdlight':y+=376*(1-q)
    if key=='tinyname':y+=7*sin(t*1.8)
    x=359
    if night:x+=6*sin(t*1.6)
    box(d,x-267,y+17,556,602,'#864c30')
    box(d,x-277,y,554,601,'#fff8cd' if night else PAPER)
    d.rectangle((x-261,y+18,x+261,y+573),outline='#d5ad74',width=2)
    word(d,x,y+68,'春游通知回执',46,PINE,True)
    line(d,[(x-240,y+120),(x+240,y+120)],PINE,3)
    word(d,x,y+183,'三年级　　　林小满',33,BLUE,True)
    for j in range(3):
        line(d,[(x-219,y+236+31*j),(x+(201 if j<2 else 104),y+236+31*j)],'#c9b28c',3)
    for j,title in enumerate(('爸爸签名','妈妈签名')):
        a=x-239+j*245
        v=ease(u,.04+j*.29,.31+j*.29) if key=='boxes' else 1
        word(d,a+112,y+364,title,27,PINE)
        d.rectangle((a,y+394,a+232,y+526),outline=RED if v>.9 and key=='boxes' else '#927c62',width=3)
        if key=='boxes':
            line(d,[(a,y+528),(a+234*v,y+528)],RED,8)
        if key=='both' and u>.10+j*.36:
            v=ease(u,.11+j*.36,.41+j*.36)
            line(d,[(a+57,y+452),(a+95,y+486),(a+95+91*v,y+486-58*v)],PINE,10)
    if key in ('bigname','smallname'):
        _sign(d,x-229,y+389,'林远川',119,u if key=='bigname' else 1)
        if key=='smallname':_sign(d,x+117,y+472,'顾清禾',38,u,PINE)
    if key in ('space','momsign','holdlight','tinyname') or key=='press' and u>.47:
        _seal(d,x-121,y+462,.91)
    if key in ('momsign','holdlight','tinyname'):
        _sign(d,x+26,y+423,'顾清禾',64,u if key=='momsign' else 1,PINE)
    if key=='space':
        line(d,[(x+49,y+500),(x+49+135*ease(u,.11,.58),y+500)],'#cf9147',4)
    if key=='press':
        v=ease(u,.16,.47)-ease(u,.59,.94)
        a=x-121
        b=y+461-327*(1-v)
        # A little cloud of breath dissipates before the stamp descends.
        for j in range(3):
            z=ease(u,.004+j*.036,.28)
            if z<1:dot(d,a-118+74*z,b-88*j+24*z,21*(1-z),'#f0debd')
        _stamp_handle(d,a,b)
        dot(d,a+36,b-119,40,SKIN,48)
        line(d,[(a+36,b-119),(826,b-449)],SKIN,81)
        line(d,[(a+204,b-211),(826,b-449)],'#447b78',111)
        line(d,[(a+188,b-204),(a+214,b-219)],'#efdfb3',101)
        dot(d,a+21,b-101,28,SKIN)
        dot(d,a+14,b-98,12,'#f8c097',15)
    if night:
        for sign in (-1,1):
            xx=x+sign*275
            line(d,[(xx,y+493),(xx+sign*162,y+854)],SKIN,98)
            dot(d,xx,y+466,37,SKIN,54)
            dot(d,xx-sign*8,y+458,18,'#f7c39c',31)


def _stamp_handle(d,x,y):
    dot(d,x,y,64,'#582b26',18)
    box(d,x-62,y-34,124,30,'#b95a3e',8)
    box(d,x-28,y-126,56,102,'#7b372f',13)
    dot(d,x,y-119,53,'#893a31',44)
    dot(d,x-17,y-134,21,'#c96547',8)
    box(d,x-45,y-49,90,12,'#e7a34f',5)


def _drawer(d,t,u):
    _wood(d)
    box(d,58,231,604,553,'#5c4030',5)
    box(d,89,251,536,499,'#9a6943')
    box(d,139,312,324,251,'#c8b187')
    box(d,118,284,324,245,PAPER)
    for j in range(6):box(d,162,323+j*29,212,4,'#c4a981')
    for j in range(2):
        xx=148+83*j
        dot(d,xx,621,35,'#e7b75d')
        dot(d,xx,621,22,'#a77042')
        line(d,[(xx,624),(xx+68,657)],'#e8ba63',16)
    q=ease(u,.02,.46)
    f=ease(u,.42,.91)
    x=495-121*f
    y=592-295*f
    _stamp_handle(d,x,y)
    box(d,38,236+456*q,644,797,'#8c5738')
    box(d,43,233+456*q,622,204,'#c2814f')
    box(d,57,243+456*q,600,11,'#dda364')
    box(d,242,308+456*q,228,51,'#674129',19)
    box(d,254,302+456*q,205,32,'#e5b165',12)
    if u>.25:
        z=ease(u,.25,.46)
        line(d,[(826,y-248),(x+206-184*z,y-125)],SKIN,80)
        dot(d,x+206-184*z,y-125,44,SKIN,42)


def _moving(im,d,t,u):
    person(im,129,824,'me',1.27,'back','neutral',t*.3,t=t)
    person(im,248,807,'mom',1.23,'back','neutral',t*.33,t=t)
    x=392+353*ease(u,.04,.98)
    person(im,x,764,'dad',1.09,'walk','shy',t,t=t)
    x-=82
    y=743+3*sin(t*6)
    line(d,[(x,y-94),(x+54,y-151)],INK,8)
    box(d,x-62,y-127,131,128,'#622f28',18)
    box(d,x-56,y-125,111,113,'#a74e39',15)
    for j in range(3):box(d,x-38+33*j,y-104,11,82,'#c8744d',5)
    for i in (-1,1):dot(d,x+i*37,y,9,INK)


def _family(im,d,key,t,u):
    for i,(who,x) in enumerate((('dad',160),('me',360),('mom',548))):
        speaking=(key=='notfull' and who=='mom') or (key=='orders' and who=='dad' and u>.48)
        pose='talk' if speaking else 'write' if who=='dad' and key=='orders' else 'sit'
        s=1.21 if who!='me' else 1.38
        y=791 if who!='me' else 798
        chair(im,x,y,s)
        look=(.74,.67*sin(4*u*pi),-.75)[i]
        person(im,x,y,who,s,pose,'happy',t*.75+i*.17,flip=i==2,t=t,seated=True,gaze=look)
    dot(d,362,867,311,'#956948',34)
    for x in (94,596):box(d,x,705,32,173,'#774333')
    d.polygon([(52,637),(666,637),(711,790),(12,790)],'#d29157')
    box(d,12,790,698,21,'#83522e')
    box(d,12,790,698,6,'#ebae6d')
    if key!='notfull':
        d.polygon([(82,637),(231,643),(243,699),(79,698)],PAPER)
        line(d,[(108,666),(209,667)],'#ac9472',2)
        for j in range(2):d.rectangle((108+47*j,671,149+47*j,689),outline='#b69669')
    for j in range(4):
        off=(41 if j<2 else 566)
        x=off+31*(j%2)
        box(d,x,730,27,39,'#8a3d2b' if j%2 else PINE,5)
        box(d,x+4,723,19,11,'#eee5c5',3)
    for j in range(3):
        box(d,316+54*j,697,37,32,PAPER,6)
        dot(d,334+54*j,697,18,'#e8c497',7)


def _bowl(d,x,y,r,full):
    dot(d,x+10,y+14,r+4,'#855137')
    dot(d,x,y,r,'#48747b')
    dot(d,x,y-4,r-8,PAPER)
    d.ellipse((x-r+19,y-r+17,x+r-19,y+r-21),outline='#42777a',width=5)
    if not full:
        dot(d,x,y,r*.49,'#e1d2ab')
        dot(d,x,y-2,r*.44,PAPER)
        return
    dot(d,x,y,r*.83,'#be7233')
    for j in range(8):
        a=j*.71
        cx=x+34*cos(a)
        cy=y+39*sin(a)
        d.arc((cx-73,cy-60,cx+73,cy+60),j*56,j*56+291,'#f4d291',5)
    for j in range(17):
        a=j*2.37
        dot(d,x+95*cos(a),y+103*sin(a),5,'#f6c165' if j%3 else '#648046')


def _food(d,x,y,beef):
    if beef:
        for j in range(3):
            xx=x-18+18*j
            yy=y-18+19*j
            box(d,xx-32,yy-17,64,34,'#773728',12)
            box(d,xx-30,yy-19,57,25,'#b96340',9)
            line(d,[(xx-21,yy-14),(xx+17,yy+2)],'#efb576',4)
    else:
        for j in range(8):
            a=j*tau/8
            xx=x+33*cos(a)
            yy=y+31*sin(a)
            line(d,[(x,y),(xx,yy)],'#547134',5)
            dot(d,xx,yy,14,'#588536' if j%2 else '#76973d',10)


def _noodles(d,key,t,u):
    _wood(d)
    empty=key=='emptybowls'
    y=397+404*(1-ease(u,.07,.58)) if key=='bigbowl' else 397
    _bowl(d,360,y,173,not empty)
    if key!='bigbowl':
        for j in range(2):
            v=ease(u,.06+.28*j,.42+.28*j) if key=='bowls' else 1
            x=199+322*j+(2*j-1)*375*(1-v)
            _bowl(d,x,704,114,False)
    if empty:
        for j,(x,y) in enumerate(((360,396),(199,704),(521,704))):
            for k in range(3):dot(d,x+32*sin(k*7),y-19+26*k,5,'#bb7134')
            for i in range(2):
                line(d,[(x-107,y-43+i*14),(x+102,y+14+i*14)],'#633627',8)
        for j in range(3):
            f=(t*.35+j*.2)%1
            line(d,[(340+25*j+8*sin(t*4+n*.4),310-63*f-5*n) for n in range(16)],'#f3c694',2)
        return
    for is_meat in (True,False):
        motion='beef' if is_meat else 'herbs'
        v=ease(u,.04,.85) if key==motion else 1 if is_meat and key=='herbs' else 0
        sign=-1 if is_meat else 1
        x=360+sign*(59+100*v)
        yy=y+310*v-77*sin(pi*v)
        _food(d,x,yy,is_meat)
        if key==motion:
            for side in (-1,1):
                dx=side*(10+31*(1-sin(pi*v)))
                line(d,[(x+dx,yy),(x-dx+104,yy-294)],'#633426',10)
                line(d,[(x+dx+3,yy),(x-dx+107,yy-294)],'#d58e4f',3)
    for n in range(4):
        a=t*.65+n*.3
        line(d,[(273+62*n+11*sin(3*a+j*.35),y-44-62*(a%1)-4*j) for j in range(17)],'#f9e3bb',3)


# 40. The waveform is the only measure in the school competition.
# In the evening, watch the phone's clock go well beyond thirty minutes.
def _wave(d,x,y,w,h,t,amplitude,color=PINE):
    for j in range(41):
        a=t*5+j*.61
        power=abs(sin(.7*a)*cos(.38*a))**.49
        r=2+h*amplitude*power
        left=x+w*j/40
        line(d,[(left,y-r),(left,y+r)],color,max(2,w/69))


def _contest(d,key,t,u):
    box(d,0,0,720,1280,'#bad0b9')
    box(d,0,98,720,837,'#804f2d')
    box(d,0,111,720,803,'#c08751')
    box(d,22,131,676,761,PINE)
    for j in range(32):
        x=45+j*19
        y=181+(j*169)%640
        line(d,[(x,y),(x+20+5*sin(j),y+2)],'#40685d',2)
    if key=='silence':
        word(d,360,348,'家庭音量评比',69,PAPER,True)
        line(d,[(160,417),(160+392*ease(u,.04,.44),417)],GOLD,5)
        v=ease(u,.09,.6)
        # Three chalk houses, each with its own shape and pulse.
        for j in range(3):
            x=159+j*200
            y=665+round(13*sin(t*3+4*j))
            line(d,[(x-76,y-34),(x-76,y+93),(x+76,y+93),
                    (x+76,y-34),(x,y-118),(x-76,y-34)],PAPER,5)
            line(d,[(x+39,y-72),(x+39,y-122),(x+65,y-122),(x+65,y-46)],PAPER,4)
            _wave(d,x-62,y+26,121,38,t+j,v*(1-.36*j),GOLD)
    else:
        word(d,360,255,'家庭音量评比',51,PAPER,True)
        q=ease(u,.08,.84)
        _wave(d,95,491,527,118,t,1-.96*q,GOLD)
        line(d,[(97,681),(617,681)],PAPER,3)
        word(d,365,767,str(round(56+44*q))+' 分',61,PAPER,True)
    box(d,120,902,116,23,PAPER,4)
    box(d,403,891,171,24,'#bc804b',3)
    box(d,404,871,168,26,'#9e7453',3)


def _phone(d,x,y,s,t,seconds,level,state='record'):
    box(d,x-151*s+11*s,y-293*s+13*s,302*s,586*s,'#5f3e30',42*s)
    box(d,x-151*s,y-293*s,302*s,586*s,'#232d34',42*s)
    box(d,x-136*s,y-279*s,272*s,558*s,'#ffefd1',34*s)
    box(d,x-42*s,y-271*s,84*s,10*s,'#302c2f',4*s)
    word(d,x,y-197*s,'家庭录音',28*s,NAVY)
    if seconds>=3600:
        clock=f'{seconds//3600:02d}:{seconds//60%60:02d}:{seconds%60:02d}'
    else:clock=f'{seconds//60:02d}:{seconds%60:02d}'
    word(d,x,y-91*s,clock,(42 if seconds>3599 else 59)*s,INK)
    line(d,[(x-106*s,y+28*s),(x+106*s,y+28*s)],'#c9b697',2*s)
    _wave(d,x-105*s,y+28*s,211*s,62*s,t,level,RED if state=='record' else PINE)
    dot(d,x,y+177*s,54*s,'#ecc6a8')
    dot(d,x,y+177*s,43*s,RED if state!='play' else PINE)
    if state=='record':
        box(d,x-14*s,y+163*s,28*s,28*s,PAPER,4*s)
    elif state=='play':
        for i in (-1,1):box(d,x+(i*10-4)*s,y+159*s,8*s,37*s,PAPER,2*s)
    elif state=='paused':
        d.polygon([(x-12*s,y+158*s),(x+18*s,y+179*s),(x-12*s,y+197*s)],PAPER)
    box(d,x-43*s,y+250*s,86*s,7*s,INK,2*s)


def _mobile(d,key,t,u):
    _wood(d,True)
    x,y=361,530
    if key=='pause':
        q=ease(u,.06,.53)
        _phone(d,x,y,1.12,t,118+round(2*q),.88 if q<.94 else 0,'play' if q<.94 else 'paused')
        _hand(d,360+169*(1-q),729+241*(1-q),side=1)
    elif key=='play':
        _phone(d,x,y,1.13,t,round(118*u),.86,'play')
        # A child's two hands offer the phone to the adults.
        for i in (-1,1):
            shift=54*(1-ease(u,.06,.35))
            xx=x+i*(182+shift)
            line(d,[(xx,y+116),(xx+191*i,1380)],SKIN,79)
            line(d,[(xx+71*i,912),(xx+191*i,1380)],'#d99c35',97)
            line(d,[(xx+71*i,912),(xx+78*i,940)],PAPER,92)
            dot(d,xx,y+87,41,SKIN,64)
            dot(d,xx-9*i,y+58,21,'#f8c392',38)
    elif key=='hour':
        _phone(d,x,y,1.24,t,3589+round(19*u),.043)
    else:
        z=ease(u,.08,.45)-ease(u,.55,.87)
        _phone(d,x,y,1.1,t,max(0,round((u-.42)*5)),.13 if u>.43 else 0,
               'ready' if u<.43 else 'record')
        _hand(d,360+161*(1-z),728+219*(1-z))


def _house(im,d,key,t,u):
    if key=='argument':
        for j,who in enumerate(('mom','dad')):
            x=207+311*j
            active=(u<.48)==(j==0)
            pose='talk' if active else 'stand'
            face='angry' if active else 'worry'
            person(im,x,817,who,1.23,pose,face,t*2,flip=bool(j),t=t,gaze=1-2*j)
        # A child watches through the narrow gap between room and door.
        box(d,0,0,117,1280,'#603a2c')
        box(d,0,0,81,1280,'#976041')
        box(d,628,0,92,1280,'#432e2a')
        box(d,650,0,70,1280,'#7c513d')
        person(im,84+74*ease(u),878,'me',.92,'back','neutral',t*.26,t=t)
        return
    if key=='television':
        box(d,88,239,538,368,'#392e2a',21)
        box(d,107,261,500,319,'#25323a',12)
        v=1-ease(u,.23,.48)
        if v>.03:
            tv=Image.new('RGBA',(500,319),'#f3c679')
            p=ImageDraw.Draw(tv)
            dot(p,389,64,51,'#fff2b6')
            dot(p,107,401,251,'#678659')
            dot(p,380,389,216,'#84a364')
            for j in range(3):
                x=106+143*j+43*sin(t*3+j)
                line(p,[(x,189),(x-17,163),(x-42,177)],INK,4)
            im.alpha_composite(tv.resize((500,max(1,round(319*v)))),(107,round(419-160*v)))
        dot(d,568,596,6,RED if not v else '#6dc28a')
        box(d,54,608,619,177,'#96623d')
        box(d,54,609,619,21,'#d4955a')
        angle=11*sin(ease(u,.05,.64)*pi)
        box(d,419+angle,712,119,281,INK,17)
        dot(d,451+angle,750,17,RED)
        for j in range(3):
            box(d,440+angle,788+42*j,76,21,'#6a6156',5)
        line(d,[(512,889),(764,1378)],'#446382',132)
        dot(d,519,903,71,SKIN)
        line(d,[(535,897),(451+angle,766-17*sin(pi*ease(u,.09,.46)))],SKIN,42)
        dot(d,451+angle,766-17*sin(pi*ease(u,.09,.46)),22,SKIN)
        return
    if key=='newspaper':
        chair(im,354,831,1.49)
        person(im,354,831,'dad',1.49,'sit','neutral',t*.5,t=t,seated=True,gaze=.26*sin(4*t))
        v=ease(u,.09,.83)
        for j in range(2):
            x=161+194*j
            box(d,x,555,194,242,'#eedfbf',4)
            word(d,x+95,590,'晚报' if not j else '星期二',31,INK,True)
            for n in range(13):box(d,x+17,630+n*12,156,3,'#968a70')
        x=351+184*cos(pi*v)
        d.polygon([(350,557),(x,561-87*sin(v*pi)),(x,795-49*sin(pi*v)),(350,797)],'#fbefce')
        for j in range(12):
            y=580+17*j
            line(d,[(350,y),(x,y-(83-2*j)*sin(pi*v))],'#b9ac90',2)
        for i in (-1,1):dot(d,355+184*i,690,19,SKIN)
        return
    # The same two adults, now seated apart. At foreground the phone
    # starts at zero again and the two lines of family life go on.
    for j,who in enumerate(('mom','dad')):
        x=153+j*302
        person(im,x,623,who,1.02,'read' if j else 'sit','neutral',t*.48,
               prop='paper' if j else None,t=t,seated=True)
    box(d,0,670,720,610,'#835338')
    box(d,0,665,720,9,'#dfae70')
    box(d,173,704,186,153,PAPER,4)
    for k in range(5):box(d,191,735+21*k,148,2,'#aab9a0')
    # A near, over-the-shoulder view puts the child in front of his desk.
    person(im,71,1313,'me',2.69,'back','neutral',t*.2,t=t)
    _phone(d,468,763,.46,t,max(0,round((u-.31)*6)),.05,'record' if u>.29 else 'ready')
    if u<.69:
        z=ease(u,.05,.31)-ease(u,.32,.69)
        _hand(d,469+320*(1-z),845+303*(1-z))


def _electricity(im,d,t,u):
    _wood(d,True)
    q=ease(u,.09,.58)
    bill=Image.new('RGBA',(521,383),PAPER)
    p=ImageDraw.Draw(bill)
    if q<.5:
        word(p,261,73,'本月电费单',41,PINE)
        for j in range(4):box(p,37,131+62*j,446,3,'#9eb4aa')
        word(p,262,193,'应缴　 186.50 元',34,INK,True)
        word(p,261,275,'本周五前缴清',32,RED,True)
    else:
        _sign(p,58,133,'周五我来交',79,ease(u,.42,.77),BLUE)
    w=max(1,round(521*abs(cos(pi*q))))
    y=558-72*sin(q*pi)
    box(d,371-w/2,y-182,w,390,'#71472f',4)
    stamp(im,bill.resize((w,383),Image.Resampling.BICUBIC),360,y)


def _pencil(d,x,y,n,side,color=GOLD):
    end=x+n*side
    line(d,[(x+side*28,y),(end,y)],color,22)
    line(d,[(x+side*28,y-6),(end,y-6)],PAPER,3)
    d.polygon([(x,y),(x+side*28,y-11),(x+side*28,y+11)],'#eac38b')
    line(d,[(x,y),(x+side*8,y)],INK,5)
    line(d,[(end-side*19,y),(end,y)],'#a74337',22)


def _study(im,d,key,t,u):
    _wood(d,True)
    box(d,29,284,445,568,'#684126',7)
    box(d,22,271,442,567,PINE,7)
    box(d,37,273,420,549,PAPER,7)
    for j in range(10):
        line(d,[(55,375+44*j),(437,375+44*j)],'#a0b9aa',2)
    line(d,[(97,301),(97,817)],'#d69174',2)
    if key=='opened':
        q=1-ease(u,.07,.64)
        if q>.01:
            box(d,35,267,428*q,564+34*q,PINE,8)
            if q>.5:
                box(d,91,339,193,81,PAPER,4)
                word(d,187,378,'数学',46,INK,True)
    if key in ('sums','doublecheck'):
        word(d,239,330,'数学练习',35,PINE,True)
        for j,problem in enumerate(('27 ＋ 16 ＝ 43','68 － 25 ＝ 43','52 － 19 ＝ 33','13 ＋ 28 ＝ 41')):
            y=401+j*88
            word(d,207,y,problem,24,BLUE,True)
            if key=='doublecheck':
                for i in range(2):
                    q=ease(u,.09*(j+4*i),.18+.09*(j+4*i))
                    x=348+i*48
                    if q>0:
                        line(d,[(x-12,y),(x-2,y+11),(x-2+18*q,y+11-22*q)],RED,4)
    if key=='practice':
        for j in range(4):
            for k in range(4):
                x=96+k*81
                y=387+j*95
                d.rectangle((x,y,x+80,y+93),outline='#be9973',width=2)
                if u>(j*4+k)*.055:word(d,x+39,y+45,'静',63,BLUE,True)
        word(d,247,325,'习字',42,PINE,True)
    _pencil(d,113,882,282,1)
    if key=='setup':
        q=ease(u,.05,.82)
        settle=sin(pi*ease(u,.82,.95))
        _phone(d,574+169*(1-q)+24*sin(pi*q),464+344*(1-q)-5*settle,.65,t,0,0,'ready')
    elif key=='early':
        _phone(d,574,464,.65,t,round(4*u),.06)
        for j in range(5):
            dot(d,485+59*(j%4),773+j*23,6,'#f2d2a1')
        line(d,[(453,777),(686,840)],'#663927',9)
        line(d,[(453,807),(675,855)],'#6b3e2c',9)
    else:
        n={'opened':4,'sums':887,'doublecheck':1550,'practice':3926}[key]
        _phone(d,574,464,.65,t,n+int(t),.05)


def _stationery(d,key,t,u):
    _wood(d,True)
    if key=='sharpener':
        for j in range(5):
            _pencil(d,167+j*25,258+j*49,306,1,(PINE,RED,GOLD,BLUE,PINE)[j])
        _pencil(d,285,590,345,1)
        # The eraser remains at the far end while the pencil turns.
        line(d,[(342,590+7*sin(11*t)),(588,590+7*sin(11*t))],'#ffce79',5)
        box(d,106,491,231,190,PINE,27)
        box(d,99,493,207,177,'#57897b',20)
        dot(d,204,585,70,'#315456')
        dot(d,204,585,53,'#c9ccb9')
        a=t*8
        line(d,[(204-43*cos(a),585-43*sin(a)),(204+43*cos(a),585+43*sin(a))],INK,10)
        for k in range(11):
            z=ease(u,k*.065,.26+k*.065)
            if z:
                x=178+z*(15+33*k)
                y=655+(157+51*sin(k))*z*z
                d.arc((x-22,y-22,x+22,y+22),k*50,k*50+260,'#dfc58c',10)
                d.arc((x-26,y-26,x+26,y+26),k*50,k*50+260,GOLD,3)
        return
    box(d,79,241,577,633,'#593929',29)
    box(d,64,228,579,630,'#d59c59',29)
    box(d,83,250,542,592,PAPER,18)
    for j,c in enumerate((RED,'#df7245',GOLD,'#84a249',PINE,BLUE,'#746197','#a34c69')):
        x=129+65*j
        q=ease(u,.066*j,.066*j+.13)-ease(u,.28+.066*j,.41+.066*j) if key=='caps' else 0
        box(d,x-24,452,48,346,c,13)
        box(d,x-21,496,42,238,'#f2d9ac',8)
        box(d,x-8,443,16,48,c,6)
        box(d,x-25,391-107*q,50,111,c,11)
        box(d,x-18,403-107*q,10,71,'#ecc083',4)
        if key=='markers':
            # Carry the count from one felt tip to the next.
            emphasis=1-ease(abs(j-7*u),0,.96)
            if emphasis>0:
                dot(d,x,708,19*emphasis,c)
                dot(d,x,708,11*emphasis,PAPER)


def _fridge(d,t,u):
    box(d,0,0,720,1280,'#475656')
    box(d,33,0,674,1280,'#98ada1')
    box(d,33,866,680,28,'#596964')
    box(d,50,903,634,376,'#a9bdb1')
    box(d,48,0,638,856,'#afc1b1',24)
    for y in (574,936):
        box(d,571,y,58,198,'#546763',19)
        box(d,567,y-8,48,189,'#d7d9c0',19)
    box(d,141,76,230,146,PAPER)
    for j in range(3):
        box(d,163,103+j*42,170,5,'#9d9d7b')
    dot(d,190,78,23,GOLD)
    q=ease(u,.05,.62)
    y=336+489*(1-q)
    box(d,79,y+9,472,388,'#798f84',5)
    box(d,71,y,470,375,PAPER,3)
    d.rectangle((86,y+16,526,y+361),outline=RED,width=4)
    d.rectangle((96,y+26,517,y+352),outline='#c99d47',width=2)
    word(d,305,y+86,'奖　状',67,RED,True)
    word(d,302,y+175,'林小满一家',44,PINE,True)
    word(d,304,y+247,'家庭音量评比　第一名',38,INK,True)
    word(d,431,y+316,'校评委会',24,RED,True)
    for j in range(2):
        t1=ease(u,.41+j*.2,.62+j*.2)
        xx=139+j*323
        yy=y+26+298*(1-t1)
        dot(d,xx,yy+4,23,INK)
        dot(d,xx,yy,22,RED if j==0 else PINE)
        dot(d,xx-5,yy-4,8,'#f2bf83')
    if u<.94:
        _hand(d,251,y+303+527*ease(u,.52,.93),side=-1)


def paint(im,shot,t,u):
    key=shot['opts']['cut']
    d=ImageDraw.Draw(im)
    if key in ('receipt','boxes','both','bigname','smallname','press','space','momsign','holdlight','tinyname'):
        _notice(im,d,key,t,u)
    elif key=='drawer':
        _drawer(d,t,u)
    elif key=='moving':
        _moving(im,d,t,u)
    elif key in ('table','orders','notfull'):
        _family(im,d,key,t,u)
    elif key in ('bigbowl','bowls','beef','herbs','emptybowls'):
        _noodles(d,key,t,u)
    elif key in ('silence','points'):
        _contest(d,key,t,u)
    elif key in ('record','play','pause','hour'):
        _mobile(d,key,t,u)
    elif key in ('argument','television','newspaper','more'):
        _house(im,d,key,t,u)
    elif key=='money':
        _electricity(im,d,t,u)
    elif key in ('setup','opened','sums','doublecheck','practice','early'):
        _study(im,d,key,t,u)
    elif key in ('sharpener','markers','caps'):
        _stationery(d,key,t,u)
    elif key=='fridge':
        _fridge(d,t,u)
    else:
        raise ValueError(f'Unknown family shot {key}')

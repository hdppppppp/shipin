"""Wutong 37 and 38. A miniature photo inside another photo, and two
glass jars with a conserved count. All animation is seekable by shot time.
"""
from functools import lru_cache
from math import cos, sin, pi, tau
from PIL import Image, ImageDraw, ImageFont
from puppets import person, chair, desk
from sets import background

CUTS = {
    'cork','sweater','call_rule','on_wall','soup','bedtime','late_call',
    'sleepy_print','early_call','boy_appears','toy_car','say_cheese','sit_up',
    'climb','together','tilt_me','tilt_both','shutter','no_brother',
    'look_closer','full_print','corner','nail',
    'balance','starter','parents','child','morning','shoes','porridge',
    'sew','slippers','sticks','water','draw','homework','extra','bowls',
    'one_trip','thirty_one','close_lids','packed','find_mom','make_room',
    'pillow','pause','ask','tomorrow',
}

INK='#323333'
BLUE='#3d6681'
PAPER='#f9edcf'
GREEN='#3d6c61'
GOLD='#ebb953'
RED='#b94e3a'
SKIN='#efad7e'


def _ease(u,a=0,b=1):
    v=max(0.,min(1.,(u-a)/(b-a)))
    return v*v*(3-2*v)


def _dot(d,x,y,r,c,h=None):
    h=r if h is None else h
    d.ellipse((x-r,y-h,x+r,y+h),c)


def _line(d,path,c,w):
    d.line(path,c,max(1,round(w)),joint='curve')


@lru_cache(maxsize=48)
def _font(n):
    return ImageFont.truetype('/usr/share/fonts/truetype/arphic/ukai.ttc',n)


def _text(d,x,y,s,n=32,c=INK):
    f=_font(n)
    a,b,r,z=d.textbbox((0,0),s,font=f)
    d.text((round(x-(a+r)/2),round(y-(b+z)/2)),s,c,font=f)


def _pin(d,x,y):
    _dot(d,x+3,y+4,10,'#835239')
    _dot(d,x,y,10,RED)
    _dot(d,x-2,y-3,4,'#f6bd8d')


def _layer(im,art,x,y,w=None,h=None):
    if w and h:
        art=art.resize((max(1,round(w)),max(1,round(h))),Image.Resampling.LANCZOS)
    im.alpha_composite(art,(round(x),round(y)))


# ---- A photograph. The same visual call state is printed three ways. ----
@lru_cache(maxsize=4)
def _remote_wall(night=False):
    # A warm wall, an embroidered curtain and two crayons drawings. The
    # print includes the other child's drawing instead of a caption.
    wall=Image.new('RGBA',(480,562),'#996b53' if night else '#e9c79d')
    d=ImageDraw.Draw(wall)
    d.rectangle((0,279,480,562),'#71988b' if not night else '#425f57')
    d.rectangle((0,275,480,284),'#786146')
    d.rectangle((0,288,480,292),PAPER)
    d.rectangle((0,0,136,257),'#654733')
    d.rectangle((0,0,124,240),'#3b5877' if night else '#9ba7a1')
    _dot(d,71,73,32,'#ffe4af')
    for i in range(4):
        x=i*39
        y=138-19*sin(i*13.7)
        d.rectangle((x,y,x+35,240),'#42515d' if night else '#738985')
        d.rectangle((x+6,y+10,x+22,y+21),'#dba361')
    for i,col in enumerate(('#8a442e','#d17650','#ae5e42','#df895b')):
        x=97+i*13
        d.polygon([(x-20,0),(x+6,0),(x+1,167),(x+23,284),(x-4,282),(x-7,165)],col)
    d.rectangle((88,146,146,169),GOLD)
    for i in range(2):
        x=184+i*145
        y=76+i*35
        d.rectangle((x+4,y+7,x+134,y+104),'#8b674e')
        d.rectangle((x,y,x+130,y+97),PAPER)
        _dot(d,x+98,y+27,12,GOLD)
        _line(d,[(x+14,y+78),(x+48,y+29),(x+77,y+77),(x+97,y+47),(x+119,y+81)],GREEN,4)
        _line(d,[(x+9,y+85),(x+121,y+86)],BLUE,5)
        _pin(d,x+62,y+6)
    return wall


@lru_cache(maxsize=4)
def _near_wall(night=False):
    wall=Image.new('RGBA',(286,314),'#42536b' if night else '#77978e')
    d=ImageDraw.Draw(wall)
    for j in range(3):
        x=15+96*j
        y=22+j%2*24
        _line(d,[(x,0),(x,y)],GOLD,2)
        d.polygon([(x,y-8),(x+5,y+3),(x+18,y+4),(x+7,y+12),
                   (x+12,y+24),(x,y+17),(x-9,y+24),(x-6,y+11),
                   (x-16,y+4),(x-5,y+2)],PAPER)
    for j in range(14):
        x=8+21*j
        y=141+24*sin(j)
        d.rectangle((x,y,x+18,251),(RED,GREEN,GOLD,BLUE)[j%4])
        d.rectangle((x+3,y+16,x+16,y+24),PAPER)
    d.rectangle((0,242,286,264),'#784d38')
    return wall


def _near_face(t,lean=0,smile=False,asleep=False,rise=1):
    art=_near_wall(asleep).copy()
    inner=Image.new('RGBA',(360,414))
    pose='sleep' if asleep else 'sit'
    face='shut' if asleep else 'happy' if smile else 'neutral'
    person(inner,179,533+44*(1-rise),'me',1.94,pose,face,
           t*.46,t=t,gaze=.11,action=.48 if asleep else 1.)
    if lean:
        inner=inner.rotate(lean,Image.Resampling.BICUBIC,center=(180,300))
    _layer(art,inner,-37,-14)
    return art


def _child(im,x,y,t,lean,smile):
    child=Image.new('RGBA',(341,506))
    person(child,168,470,'white',1.53,'sit','happy' if smile else 'neutral',t*.38,t=t)
    if lean:
        child=child.rotate(lean,Image.Resampling.BICUBIC,center=(168,308))
    _layer(im,child,x-168,y-470)


def _car(d,x,y,s=1):
    d.polygon([(x-88*s,y-1*s),(x-39*s,y-62*s),(x+47*s,y-62*s),
               (x+78*s,y-16*s),(x+96*s,y-9*s),(x+96*s,y+34*s),(x-88*s,y+34*s)],RED)
    d.polygon([(x-60*s,y-14*s),(x-30*s,y-54*s),(x-4*s,y-54*s),(x-4*s,y-14*s)],'#b7d8d4')
    d.polygon([(x+9*s,y-54*s),(x+40*s,y-54*s),(x+64*s,y-14*s),(x+9*s,y-14*s)],'#9cc4ca')
    d.rectangle((x-86*s,y+6*s,x+93*s,y+15*s),GOLD)
    _dot(d,x-40*s,y+33*s,25*s,INK)
    _dot(d,x-40*s,y+33*s,13*s,'#a69a83')
    # An exposed axle on the right, intentionally no second tyre.
    _dot(d,x+53*s,y+33*s,18*s,'#803b32')
    _dot(d,x+53*s,y+33*s,7*s,'#aeac9a')


def _feed(k,t,u,voice=None):
    night=k in ('late_call','sleepy_print')
    art=_remote_wall(night).copy()
    d=ImageDraw.Draw(art)
    carry=k in ('climb','together','tilt_me','tilt_both','shutter','photo')
    has=k not in ('early_call','call_rule','late_call','sleepy_print')
    smile=k in ('shutter','photo')
    mom_x=181 if has else 232
    pose='talk' if k=='say_cheese' else 'sit'
    person(art,mom_x,722,'mom',1.84,pose,'happy',t*2 if pose=='talk' else t*.34,
           t=t,voice=voice if pose=='talk' else None,gaze=.33 if has else 0,seated=True)
    if has:
        lift=_ease(u,.12,.76) if k=='climb' else 1 if carry else 0
        enter=1-_ease(u,.06,.68) if k=='boy_appears' else 0
        lean=14*_ease(u,.12,.68) if k=='tilt_both' else 14 if smile else 0
        x=379+249*enter-84*lift
        y=755-115*lift-29*sin(lift*pi)-7*abs(sin(t*9))*(k=='shutter')
        _child(art,x,y,t,lean,smile)
        if carry:
            # Mother's cardigan sleeve reaches around the child's shoulder.
            a=_ease(lift,.2,.96)
            path=[(81,394),(95+10*a,514),(121+104*a,530-41*a)]
            _line(d,path,'#285955',61)
            _line(d,path,'#42817b',53)
            _dot(d,path[-1][0]+22,path[-1][1]-7,29,'#efae83',22)
            _dot(d,path[-1][0]+16,path[-1][1]-21,12,'#ecaf85')
        if k in ('toy_car','say_cheese','boy_appears'):
            h=1-_ease(u,.04,.6) if k=='toy_car' else 1 if k=='boy_appears' else .31
            px=x-32
            py=478+91*h+3*sin(6*t)
            _car(d,px,py,.93)
            for side in (-1,1):
                _dot(d,px+side*69,py+22,16,'#d98f69',13)
    lean=15*_ease(u,.08,.72) if k=='tilt_me' else 15 if k in ('tilt_both','shutter','photo') else 0
    near=_near_face(t,lean,smile,night)
    # Initially the self-view fills the picture. Once the other side
    # answers, it folds neatly into the top right. All later prints keep it.
    q=_ease(u,.18,.79) if k in ('early_call','call_rule','late_call') else 1.
    w,h=round(452-380*q),round(535-451*q)
    x,y=466-w,12
    d.rounded_rectangle((x-4,y-4,x+w+4,y+h+4),6,PAPER)
    _layer(art,near,x,y,w,h)
    return art


@lru_cache(maxsize=2)
def _frozen(night=False):
    return _feed('sleepy_print' if night else 'photo',1.62,.75)


def _phone(im,k,t,u,voice):
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((86,105,644,922),56,'#58392e')
    d.rounded_rectangle((79,96,636,909),56,'#2f383f')
    d.rounded_rectangle((97,111,619,893),46,'#18272c')
    d.rounded_rectangle((290,135,431,145),4,'#58636a')
    _dot(d,265,140,8,'#41556a')
    art=_feed(k,t,u,voice)
    if k=='shutter' and u>.47:
        art=_frozen().copy()
        opacity=max(0,1-(u-.47)*4.8)
        art=Image.blend(art,Image.new('RGBA',art.size,PAPER),opacity)
    _layer(im,art,119,183)
    _dot(d,359,821,48,RED)
    d.arc((326,798,393,851),198,342,PAPER,10)
    for j in (-1,1):
        x=359+j*152
        _dot(d,x,820,39,'#526267')
        if j<0:
            d.rounded_rectangle((x-8,796,x+8,829),7,PAPER)
            d.arc((x-16,798,x+16,838),0,180,PAPER,4)
            _line(d,[(x,835),(x,843)],PAPER,4)
        else:
            d.rectangle((x-22,808,x+12,833),PAPER)
            d.polygon([(x+15,817),(x+27,808),(x+27,833),(x+15,824)],PAPER)
    if k in ('late_call','early_call'):
        _text(d,209,166,'22:48' if k=='late_call' else '18:26',24,PAPER)


def _print(im,x,y,s=1,night=False):
    d=ImageDraw.Draw(im)
    w,h=round(480*s),round(562*s)
    b=max(3,round(17*s))
    d.rectangle((x-b+6,y-b+9,x+w+b+7,y+h+b*3+9),'#6d4835')
    d.rectangle((x-b,y-b,x+w+b,y+h+b*3),PAPER)
    _layer(im,_frozen(night),x,y,w,h)
    _pin(d,x+w/2,y-b/2)


@lru_cache(maxsize=12)
def _snapshot(j):
    art=Image.new('RGBA',(231,246),('#e8b884','#a3b4a2','#9bbfcc')[j%3])
    for p,who in enumerate((('mom','dad','gran')[j%3],('boy','girl','pink','mint')[j%4])):
        person(art,76+88*p,325,who,1.-.11*p,'stand','happy',j*.4,t=1.)
    return art


def _cork(im,k,t,u):
    d=ImageDraw.Draw(im)
    top=289 if k=='cork' else 95
    bot=729 if k=='on_wall' else 894
    for b,col in ((0,'#6d4834'),(7,'#c58e4e'),(24,'#8e5b36'),(29,'#b48050')):
        d.rectangle((16+b,top+b,705-b,bot-b),col)
    for i in range(11):
        _line(d,[(61+i*54,top+37),(62+i*54,bot-37)],'#ac7647',2)
    if k in ('cork','on_wall','look_closer'):
        for i in range(6):
            x=83+i%3*193
            y=top+63+i//3*(238 if k=='cork' else 259)
            q=_ease(u,.061*i,.29+.061*i) if k=='on_wall' else 1.
            y+=256*(1-q)
            if i==1:
                _print(im,x,round(y+(116*(1-_ease(u,.04,.68)) if k=='cork' else 0)),.31)
            else:
                d.rectangle((x-9,y-10,x+159,y+193),PAPER)
                _layer(im,_snapshot(i),x,y,151,170)
                _pin(d,x+68,y-2)
        if k=='cork':
            person(im,115,847,'me',.98,'back','neutral',t*.33,t=t)
        if k=='on_wall':
            for j,who in enumerate(('pink','me','boy')):
                person(im,131+206*j,852-58*(j%2),who,1.02,'back','neutral',t*.39+j,t=t)
        if k=='look_closer':
            person(im,361,1041,'me',1.77+.35*_ease(u,.02,.77),'back','neutral',t*.34,t=t)
        return
    if k=='sweater':
        s=.57+.30*_ease(u,.03,.91)
    elif k=='full_print':
        s=.88+.18*_ease(u,.03,.76)
    elif k=='corner':
        s=1.06+.47*_ease(u,.13,.81)
    elif k=='nail':
        s=1.53-.61*_ease(u,.5,.89)
    else:
        s=1
    x=round(615-480*s)
    y=183
    _print(im,x,y,s,k=='sleepy_print')
    if k=='sleepy_print':
        # Magnifier in the teacher's hand over the child's corner.
        q=_ease(u,.09,.61)
        size=round(93+161*q)
        xx,yy=611-size,202
        d.rectangle((xx-8,yy-8,xx+size+8,yy+size+8),PAPER)
        _layer(im,_near_face(1.3,asleep=True),xx,yy,size,size)
    if k=='nail':
        # A child's finger measures the tiny box without obscuring his face.
        q=_ease(u,.05,.39)-_ease(u,.63,.89)
        x=round(521+281*(1-q))
        y=round(404+303*(1-q))
        # A tucked hand enters from the right, leaving the photograph clear.
        _line(d,[(x+95,y+363),(x+313,y+473)],'#cf8d3c',184)
        _line(d,[(x+153,y+393),(x+179,y+406)],GOLD,188)
        d.rounded_rectangle((x-54,y+212,x+207,y+426),81,'#ba7958')
        d.rounded_rectangle((x-47,y+209,x+210,y+418),78,SKIN)
        d.rounded_rectangle((x-55,y-22,x+57,y+291),47,'#ba7958')
        d.rounded_rectangle((x-49,y-26,x+53,y+300),44,SKIN)
        for j in range(2):
            a=x+47+73*j
            b=y+171+39*j
            d.rounded_rectangle((a,b,a+84,b+129),40,'#d48d63')
            d.rounded_rectangle((a+4,b,a+84,b+124),39,SKIN)
        d.rounded_rectangle((x-33,y-4,x+37,y+70),28,'#f6c4a3')
        d.arc((x-37,y+98,x+32,y+126),12,157,'#d48d63',3)


def _family(im,k,t,u,voice):
    if k in ('cork','sweater','on_wall','sleepy_print','look_closer','full_print','corner','nail'):
        return _cork(im,k,t,u)
    if k=='soup':
        d=ImageDraw.Draw(im)
        d.rectangle((0,703,720,871),'#97603a')
        d.rectangle((0,703,720,729),'#d3a265')
        _bowl(d,270,715,1.18)
        _steam(d,270,722,t)
        return
    if k=='bedtime':
        _bed(im,t,u,'bedtime')
        return
    if k=='sit_up':
        d=ImageDraw.Draw(im)
        d.rounded_rectangle((143,221,576,812),30,INK)
        _layer(im,_near_face(t,rise=_ease(u,.06,.73)),156,234,407,558)
        return
    if k=='no_brother':
        angle=sin(3*tau*_ease(u,.04,.89))*7
        kid=Image.new('RGBA',(540,680))
        person(kid,270,620,'me',2.0,'stand','neutral',t*.34,t=t,gaze=-.7*sin(8*t))
        kid=kid.rotate(angle,Image.Resampling.BICUBIC,center=(270,433))
        _layer(im,kid,90,225)
        return
    return _phone(im,k,t,u,voice)


# ---- Glass jars. The same 31 resting positions occur on both sides. ----
_ROWS=(6,5,6,5,6,3)


def _bean(d,x,y,r,angle=0):
    # A dark azuki bean has a fine curved ivory line along one side.
    def p(dx,dy):
        return (x+r*(dx*cos(angle)-dy*sin(angle)),y+r*(dy*cos(angle)+dx*sin(angle)))
    outline=[p(cos(i*tau/20),.71*sin(i*tau/20)+.13*cos(i*2*tau/20)) for i in range(20)]
    d.polygon([(a,b+.19*r) for a,b in outline],'#562922')
    d.polygon(outline,'#a6392f')
    _line(d,[p(-.52,.17),p(-.2,.29),p(.22,.26),p(.54,.09)],'#ecc897',r*.155)
    _dot(d,*p(-.37,-.36),.16*r,'#da7460',.08*r)


def _slot(j):
    for row,count in enumerate(_ROWS):
        if j<count:
            return (j-(count-1)*.5)*34+(row%2)*3, -43-30*row
        j-=count
    raise ValueError('Jar capacity exceeded')


def _jar(im,x,y,s,before,after,v,lid=0,side=0):
    # Each bean follows a ballistic arc through the neck, has one small
    # rebound, then snaps to its own slot, with no swapping when paused.
    d=ImageDraw.Draw(im)
    def xy(a,b):
        return x+a*s,y+b*s
    def box(a,b,c,e):
        return (*xy(a,b),*xy(c,e))
    _dot(d,*xy(0,7),119*s,'#714d36',16*s)
    d.rounded_rectangle(box(-115,-321,115,0),round(38*s),'#38636b')
    d.rounded_rectangle(box(-109,-316,109,-9),round(35*s),'#aad3c3')
    d.rounded_rectangle(box(-101,-300,101,-18),round(31*s),'#d8e1bf')
    d.rectangle(box(-86,-352,86,-284),'#acd0be')
    d.rectangle(box(-74,-352,74,-284),'#d8e1bf')
    d.ellipse(box(-97,-374,97,-338),fill='#638d81',outline='#deebd2',width=max(1,round(4*s)))
    d.ellipse(box(-77,-369,77,-346),fill='#3e655e')
    n=after-before
    for j in range(after):
        a,b=_slot(j)
        angle=.33*sin(j*3.+side)
        if j>=before:
            q=(v-.61*(j-before)/max(n-1,1))/.345
            if q<=0:
                continue
            z=min(q,1.)
            b0=b
            b=-472+(472+b0)*z*z
            a0=a
            a=12*sin(j*9)+a0*_ease(z,.62,1)
            if q>=1:
                a=a0
                b=b0-9*sin(pi*_ease(q,1,1.14))
            angle+=(1-z)*2.5
        _bean(d,*xy(a,b),15.6*s,angle)
    # Narrow, off-centre highlights keep every resting bean visible.
    _line(d,[xy(-99,-244),xy(-99,-64)],'#edf5dc',5*s)
    _line(d,[xy(-91,-254),xy(-91,-215)],PAPER,3*s)
    _line(d,[xy(99,-253),xy(99,-99)],'#fbf5d5',3*s)
    if lid:
        h=-442+97*_ease(lid,0,.5)
        d.rounded_rectangle(box(-102,h-34,102,h),max(2,round(7*s)),GREEN if side==0 else RED)
        for j in range(14):
            a=-96+(15*j+85*lid)%190
            _line(d,[xy(a,h-31),xy(a,h-8)],'#ceab78',2*s)
        d.ellipse(box(-102,h-49,102,h-23),fill='#629e85' if side==0 else '#db7661')
        _dot(d,*xy(67*cos(lid*2*tau),h-35),6*s,PAPER,4*s)


def _tray(d,x,y,h):
    _line(d,[(x-136,y-1),(x,h),(x+136,y-1)],'#615044',5)
    d.polygon([(x-143,y-2),(x+143,y-2),(x+114,y+29),(x-112,y+29)],'#a87b3a')
    d.rectangle((x-144,y-7,x+144,y+4),GOLD)


def _bottles(im,k,t,u):
    d=ImageDraw.Draw(im)
    if k=='balance':
        d.rounded_rectangle((88,838,632,872),13,'#67432c')
        d.rounded_rectangle((321,412,399,855),11,'#795137')
        a=23*sin(t*6)*(1-u)
        _line(d,[(143,401+a),(579,401-a)],'#8d5f34',24)
        _dot(d,360,399,29,GOLD)
        _dot(d,360,399,13,'#825332')
        for side in (0,1):
            x=179+362*side
            y=748+(1-2*side)*a
            _tray(d,x,y+4,404+(1-2*side)*a)
            _jar(im,x,y,.71,0,0,1,0,side)
        return
    if k=='starter':
        # On the student's desk, below hands and away from his face.
        for j in range(2):
            _jar(im,295+138*j,650,.36,0,0,1,1,j)
        d.polygon([(293,682),(456,682),(436,809),(299,809)],'#deb976')
        _text(d,371,742,'红 豆',36,RED)
        for j in range(4):
            _bean(d,263-21*j,677+(31+19*j)*_ease(u,.06*j,.4+.06*j),12,t+j)
        return
    if k=='packed':
        d.rounded_rectangle((57,263,663,882),82,'#854732')
        d.rounded_rectangle((73,279,646,825),74,'#653431')
        for j in range(2):
            q=_ease(u,.03+.16*j,.53+.16*j)
            _jar(im,222+269*j,366+373*q,.87,31,31,1,1,j)
        d.rounded_rectangle((60,582,658,878),49,'#ad6040')
        d.rounded_rectangle((94,642,621,834),27,'#d58a54')
        d.rectangle((91,645,620,675),'#643f38')
        for j in range(30):
            x=98+j*17
            d.line((x,651,x+6,667),GOLD,3)
        pos=112+449*_ease(u,.52,.82)
        d.rounded_rectangle((pos-18,647,pos+18,717),8,'#bd944d')
        _text(d,354,772,'林 小 满',35,PAPER)
        return
    if k=='morning':
        person(im,389,752,'me',1.42,'sleep','shut',t*.29,t=t,seated=True)
    d.polygon([(13,591),(702,591),(756,873),(-27,873)],'#be8b5f')
    d.rectangle((0,863,720,894),'#814a31')
    d.rectangle((0,863,720,872),'#e5b97c')
    # Finish the group drops early so both counts remain readable.
    if k in ('morning','draw','extra'):
        u=min(1.,u/.64)
    amounts={'parents':((0,1),(0,0)), 'child':((1,1),(0,1)), 'morning':((0,3),(0,0)),
             'draw':((3,3),(0,3)), 'extra':((3,15),(3,3)), 'one_trip':((15,15),(3,4)),
             'thirty_one':((31,31),(30,31)), 'close_lids':((31,31),(31,31))}
    for side,(before,after) in enumerate(amounts[k]):
        y=746
        x=197+324*side
        if k=='close_lids':
            lid=_ease(u,.01+.23*side,.53+.23*side)
        else:
            lid=0
        _jar(im,x,y,1.13,before,after,u,lid,side)
        d.rounded_rectangle((x-127,770,x+127,839),9,'#804831')
        d.rounded_rectangle((x-127,764,x+127,832),9,PAPER)
        if k in ('parents','child'):
            s='爸妈帮我' if side==0 else '我帮爸妈'
            _text(d,x,797,s,35)
        else:
            count=before+sum(1 for j in range(after-before)
                             if u>=.345+.61*j/max(1,after-before-1))
            _text(d,x,796,str(count)+' 颗',41,RED if side else GREEN)


def _bowl(d,x,y,s):
    _dot(d,x,y+63*s,83*s,'#754531',15*s)
    d.pieslice((x-111*s,y-61*s,x+111*s,y+73*s),0,180,PAPER)
    d.arc((x-102*s,y-38*s,x+102*s,y+51*s),0,180,BLUE,max(2,round(s*6)))
    _dot(d,x,y,112*s,BLUE,27*s)
    _dot(d,x,y,106*s,PAPER,21*s)
    _dot(d,x,y+5*s,96*s,'#e1ba74',15*s)
    for j in range(7):
        _dot(d,x+(j-3)*19*s,y+(5+9*sin(j*6.7))*s,7*s,'#f8e8b9',4*s)


def _steam(d,x,y,t):
    for j in range(4):
        q=(t*.65+j*.24)%1
        if .04<q<.98:
            _line(d,[(x+31*(j-1.5)+6*sin(i*.28+t*4),y-35-89*q-2*i)
                     for i in range(25)],PAPER,6*sin(pi*q))


def _shoe(d,x,y,a,col):
    art=Image.new('RGBA',(174,281))
    c=ImageDraw.Draw(art)
    c.rounded_rectangle((19,15,162,271),63,'#754831')
    c.rounded_rectangle((15,6,157,259),62,PAPER)
    c.rounded_rectangle((22,13,150,249),56,col)
    c.rounded_rectangle((36,151,135,236),41,'#753e30')
    c.arc((29,31,143,137),185,356,'#e2c891',6)
    for i in range(3):
        _line(c,[(40,88+22*i),(133,85+22*i)],PAPER,9)
    _layer(d,art.rotate(a,Image.Resampling.BICUBIC),x-87,y-144)


def _tasks(im,k,t,u):
    d=ImageDraw.Draw(im)
    if k=='shoes':
        d.rectangle((0,622,720,723),'#8e583e')
        d.rectangle((0,595,720,655),'#e7c289')
        for j in range(2):
            x=253+189*j
            _shoe(im,x,481,(-1)**j*4,BLUE)
        for j in range(5):
            x=171+97*j
            y=296-93*((t*.53+j*.17)%1)
            _line(d,[(x,y+14),(x+4,y+4),(x+2,y-15)],PAPER,4)
        return
    if k=='porridge':
        d.polygon([(0,522),(720,522),(720,901),(0,901)],'#ad7547')
        d.rectangle((0,838,720,894),'#805437')
        _bowl(d,359,608,2.14)
        _steam(d,347,587,t)
        for j in range(4):
            _bean(d,235+j*75,627+14*cos(j*t*2),14,sin(t*4+j))
        return
    if k=='homework':
        for j in range(3):
            x=350
            y=850
            if j==0:
                chair(im,x,y,1.53)
            elif j==1:
                person(im,x,y,'me',1.53,'write','shy',t*.9,t=t,seated=True)
            else:
                desk(im,x,y,1.53,'papers')
        overlay=Image.new('RGBA',im.size,(132,74,38,round(72*u)))
        im.alpha_composite(overlay)
        return
    if k=='bowls':
        # Seen from the side, trips repeat across the same doorway. Each
        # time one fewer bowl is waiting on the table by the kitchen.
        q=min(2,int(u*3))
        phase=min(1.,u*3-q)
        x=141+629*_ease(phase,.05,.9)
        person(im,x,825,'me',1.46,'walk','happy',phase*2.6,t=t)
        d.rounded_rectangle((0,661,242,867),17,'#ac7848')
        d.rectangle((0,661,242,677),'#e1ae65')
        for j in range(2-q):
            _bowl(d,112,634-41*j,.66)
        _bowl(d,x+41,604+9*sin(phase*tau*4),.65)
        _dot(d,x+83,636+9*sin(phase*tau*4),17,SKIN,13)
        return
    if k in ('sew','slippers','sticks','water'):
        im.paste(background('wood'))
        d=ImageDraw.Draw(im)
    if k=='sew':
        d.polygon([(54,282),(201,173),(523,172),(673,273),(555,422),
                   (548,896),(145,896),(146,411)],BLUE)
        d.polygon([(202,172),(320,340),(362,245),(419,340),(520,174)],PAPER)
        d.rectangle((338,353,387,887),'#5d8396')
        for j in range(3):
            y=431+134*j
            _dot(d,361,y,35,'#315269')
            _dot(d,360,y-4,31,'#f3e2b4')
            for side in (-1,1):
                _dot(d,360+10*side,y-4,5,'#60452e')
        q=_ease(u,.09,.84)
        x=406+235*q
        y=510-214*q
        _line(d,[(351,561),(370,561),(x-50,y+38)],PAPER,4)
        _line(d,[(x-51,y+39),(x+24,y-35)],'#b0c9c3',7)
        _dot(d,x+28,y-35,25,SKIN,15)
        _line(d,[(x+28,y-35),(771,y-72)],SKIN,53)
        return
    if k=='slippers':
        for i in range(2):
            q=_ease(u,.1+.21*i,.59+.21*i)
            x=241+230*i+27*(1-q)
            y=517+(67-131*i)*(1-q)
            _shoe(im,x,y,(32-86*i)*(1-q),RED)
        return
    if k=='sticks':
        _bowl(d,265,584,1.38)
        for i in range(2):
            q=_ease(u,.07+.16*i,.57+.16*i)
            x=495+36*i+171*(1-q)
            y=346-440*(1-q)
            _line(d,[(x,y),(x+14,y+457)],'#704131',16)
            for j in range(3):
                _line(d,[(x-9,y+21+15*j),(x+8,y+21+15*j)],GOLD,6)
        return
    if k=='water':
        q=_ease(u,.08,.86)
        d.rounded_rectangle((222,482,494,824),37,'#476868')
        d.rounded_rectangle((232,490,484,813),34,'#c8d8c2')
        d.rectangle((243,770-211*q,473,775),'#73a9ab')
        _dot(d,358,770-211*q,115,'#a2d6cb',16)
        d.ellipse((221,449,494,521),outline='#426f71',width=8)
        if .03<q<.99:
            _line(d,[(378,278),(358,420),(349,765-211*q)],'#aed5cf',17)
        d.polygon([(315,160),(560,59),(715,186),(637,299),
                   (459,261),(371,301)],'#376c69')
        d.ellipse((344,265,395,299),fill='#254344',outline=PAPER,width=4)
        _line(d,[(411,195),(510,171),(564,185)],PAPER,7)


def _bed(im,t,u,k):
    """Keep the cut-paper quilt in front of the figures. The empty left
    pillow is first occupied in 37 and deliberately left vacant in 38.
    """
    d=ImageDraw.Draw(im)
    bedtime=k=='bedtime'
    q=_ease(u,.05,.7) if k=='make_room' else 1
    x=round(357+161*q)
    d.rounded_rectangle((37,251,686,765),63,'#56392f')
    d.rounded_rectangle((53,263,670,745),54,'#9c644d')
    d.rounded_rectangle((67,300,655,749),44,'#70483a')
    d.rounded_rectangle((36,483,681,843),52,'#a0aea2')
    d.rounded_rectangle((43,482,677,788),41,'#e0ccac')
    pat=abs(sin(2*pi*_ease(u,.17,.86))) if k=='pillow' else 0
    for j in range(2):
        left=70+j*301
        offset=25*pat if j==0 else 0
        d.rounded_rectangle((left,407+offset,left+280,589),39,'#8c807a')
        d.rounded_rectangle((left,394+offset,left+280,569),39,'#f3deb7')
        d.arc((left+35,432+offset,left+253,548),22,162,'#ccb796',5)
    if bedtime:
        person(im,218,726,'white',1.42,'sleep','shut',t*.32,t=t,seated=True)
    person(im,x,737,'mom',1.34,'sit','happy',t*.38,t=t,gaze=-.81,seated=True)
    # Tucked paper quilt. The shallow arc tracks her centre of gravity.
    path=[(a,564-27*cos(.014*(a-x))+6*sin(2*t+.03*a)) for a in range(13,711,5)]
    d.polygon(path+[(708,846),(13,846)],'#376f70')
    for j in range(6):
        _line(d,[(a,yy+43*j) for a,yy in path],'#578886',5)
    for j in range(10):
        _line(d,[(29+72*j,590),(55+72*j,842)],'#557f80',3)
    _line(d,path,'#edd9a1',21)
    d.rounded_rectangle((26,796,695,916),23,'#81503d')
    d.rectangle((25,794,693,820),'#ad7650')
    d.rectangle((68,842,643,865),'#674339')
    if k in ('pillow','bedtime'):
        arm=pat if k=='pillow' else abs(sin(t*3))
        base=257 if k=='pillow' else 283
        y=435+96*arm
        path=[(x-58,487),(374,562),(base,y)]
        _line(d,path,'#335b55',43)
        _line(d,path,'#497d78',36)
        _dot(d,base-11,y-2,33,'#eeaf81',18)
        _dot(d,base+6,y-13,11,'#eeaf81')
    if k=='pause':
        # The observer remains in the doorway as the room opens up.
        person(im,112,985,'me',1.64,'back','neutral',t*.26,t=t)
        d.rectangle((0,0,57,1280),'#462d2a')
        d.rectangle((61,0,81,1280),'#84533f')
        d.rectangle((660,0,720,1280),'#462d2a')
        _dot(d,72,746,23,'#aa814d')


def _evening(im,k,t,u,voice):
    if k=='find_mom':
        x=138+408*u
        # The book and his forearms move with the same stride as his walk.
        person(im,x,824,'me',1.55,'walk','neutral',t*1.18,t=t)
        d=ImageDraw.Draw(im)
        y=604+5*sin(t*1.18*2*tau)
        d.rounded_rectangle((x-63,y-67,x+64,y+70),8,'#a93e32')
        _line(d,[(x-49,y-63),(x-49,y+66)],GOLD,3)
        _text(d,x+7,y-25,'故事',35,PAPER)
        _dot(d,x+4,y+26,19,GOLD)
        _dot(d,x+11,y+21,18,'#a93e32')
        for p in (-1,1):
            _dot(d,x+54*p,y+23,15,SKIN)
        return
    if k=='ask':
        person(im,349,857,'me',1.98,'talk','shy',t*1.92,t=t,voice=voice,gaze=-.61)
        d=ImageDraw.Draw(im)
        d.rounded_rectangle((247,613,459,790),6,'#ac4437')
        _text(d,356,690,'故事',55,PAPER)
        return
    if k=='tomorrow':
        # A final bean never enters either jar. Both lids remain closed.
        d=ImageDraw.Draw(im)
        d.rectangle((0,654,720,1280),'#7d5641')
        d.rounded_rectangle((75,314,639,830),32,'#733835')
        d.rounded_rectangle((96,340,618,749),41,'#553534')
        for i in range(2):
            _jar(im,236+247*i,718,.87,31,31,1,1,i)
        d.rounded_rectangle((81,691,629,786),28,'#ac6842')
        d.rectangle((84,698,626,711),GOLD)
        _bean(d,397+63*_ease(u,.08,.49),814,24,2.56*_ease(u,.08,.49))
        return
    _bed(im,t,u,k)


def paint(im,shot,t,u):
    k=shot['opts']['cut']
    voice=shot.get('voice')
    if k in {'cork','sweater','call_rule','on_wall','soup','bedtime','late_call',
             'sleepy_print','early_call','boy_appears','toy_car','say_cheese',
             'sit_up','climb','together','tilt_me','tilt_both','shutter',
             'no_brother','look_closer','full_print','corner','nail'}:
        return _family(im,k,t,u,voice)
    if k in {'balance','starter','parents','child','morning','draw','extra',
             'one_trip','thirty_one','close_lids','packed'}:
        return _bottles(im,k,t,u)
    if k in {'shoes','porridge','sew','slippers','sticks','water','homework','bowls'}:
        return _tasks(im,k,t,u)
    if k in {'find_mom','make_room','pillow','pause','ask','tomorrow'}:
        return _evening(im,k,t,u,voice)
    raise ValueError('Unknown family shot '+k)


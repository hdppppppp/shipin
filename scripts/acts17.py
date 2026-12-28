"""Hand-staged inserts for episodes 17–24. All units are stage pixels.
The base shot still supplies the set, weather clock, captions and sound design.
"""
from functools import lru_cache
from math import cos, pi, sin, tau, hypot
from PIL import Image, ImageDraw, ImageFont
from puppets import person, CAST

PAPER = '#fff0ce'
GOLD = '#f3bd46'
INK = '#423032'
RED = '#b44637'
TEAL = '#315d5d'


def _ease(u, start=0., stop=1.):
    v=min(1.,max(0.,(u-start)/(stop-start)))
    return v*v*(3.-2.*v)


def _dot(d,x,y,a,c,b=None):
    b=a if b is None else b
    d.ellipse((x-a,y-b,x+a,y+b),c)


def _ring(d,x,y,r,c,w=3):
    d.ellipse((x-r,y-r,x+r,y+r),outline=c,width=w)


def _stroke(d,points,c,w):
    w=max(1,round(w))
    d.line(points,c,width=w,joint='curve')
    for x,y in points:
        _dot(d,x,y,w/2,c)


@lru_cache(48)
def _font(n):
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',n,index=2)


def _text(d,x,y,word,n=30,c=INK):
    f=_font(round(n))
    a,b,e,h=d.textbbox((0,0),word,font=f)
    d.text((round(x-(a+e)/2),round(y-(b+h)/2)),word,font=f,fill=c)


def _cover(im,col,amount):
    if amount>0:
        im.alpha_composite(Image.new('RGBA',im.size,(*col,round(255*min(1.,amount)))))


def _place(im,art,x,y,s=1,angle=0):
    if s<=0:return
    if s!=1:
        art=art.resize((max(1,round(art.width*s)),max(1,round(art.height*s))),Image.Resampling.BILINEAR)
    if angle:
        art=art.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    im.alpha_composite(art,(round(x-art.width/2),round(y-art.height/2)))


def _finder(d,x,y,w,h,c=PAPER):
    for i in (-1,1):
        for j in (-1,1):
            a,b=x+i*w/2,y+j*h/2
            d.line([(a-i*29,b),(a,b),(a,b-j*29)],c,5)


def _paper(d,x,y,w,h,c=PAPER):
    d.rectangle((x+6,y+8,x+w+7,y+h+8),'#795741')
    d.rectangle((x,y,x+w,y+h),c)


def _wood(d):
    d.rectangle((0,0,720,1280),'#b47c54')
    for j in range(9):
        y=j*158-26
        d.rectangle((0,y+1,720,y+158),('#b78053','#c18a58','#b37b53')[j%3])
        d.line((0,y,720,y),'#96643f',3)
        d.line((0,y+4,720,y+4),'#ddb37a',2)
        for i in range(12):
            x=(i*113+j*59)%894-155
            q=y+11+i*12
            d.line([(x+k*14,q+sin(k*.44+j+i)*1.8) for k in range(12)],'#ae784f',1)


_GROWN={'teacher','mom','guard','cook','dad','principal','gran'}


@lru_cache(96)
def _torso(who,s,clock,mood,sides,waist):
    """A cutout without resting arms. New sleeves attach at the shoulders.

    Keep the actor's face, gaze, breathing, hair and blink. The custom joints
    own the silhouette down to the hips; otherwise a second pair of hands
    peeks out when a musician or photographer lifts both arms.
    """
    unit=s*(1.22 if who in _GROWN else 1.)
    x,y=round(unit*96),round(unit*283)
    piece=Image.new('RGBA',(2*x,y+round(12*unit)))
    person(piece,x,y,who,s,'stand',mood,t=clock)
    d=ImageDraw.Draw(piece)
    for i in sides:
        lo=0 if i<0 else x+31*unit
        hi=x-31*unit if i<0 else piece.width
        d.rectangle((lo,y-173*unit,hi,y-75*unit),(0,0,0,0))
    if waist:d.rectangle((0,y-91*unit,piece.width,piece.height),(0,0,0,0))
    return piece,x,y


def _body(im,x,y,who,s,t,mood='neutral',sides=(-1,1),waist=False):
    art,a,b=_torso(who,s,t,mood,sides,waist)
    im.alpha_composite(art,(round(x)-a,round(y)-b))


def _arm(d,who,s,start,elbow,hand,glove=True):
    skin,_,top,_=CAST[who]
    _stroke(d,[start,elbow,hand],skin,17*s)
    _stroke(d,[start,elbow],top,24*s)
    if who=='me':
        x,y=start
        dx,dy=elbow[0]-x,elbow[1]-y
        z=8*s/max(1,hypot(dx,dy))
        for f in (.23,.71):
            a,b=x+f*dx,y+f*dy
            _stroke(d,[(a-z*dy,b+z*dx),(a+z*dy,b-z*dx)],'#f6da90',4*s)
    if glove:_dot(d,*hand,10*s,skin)


def _carrier(im,x,y,who,s,t,mood,flip=False):
    """Keep walking feet in front of the prop, with no swinging hands."""
    w,h=round(118*s),round(106*s)
    legs=Image.new('RGBA',(2*w,h+round(10*s)))
    person(legs,w,h,who,s,'walk',mood,phase=t,t=t,flip=flip)
    for i in (-1,1):
        ImageDraw.Draw(legs).rectangle((0 if i<0 else w+32*s,0,w-32*s if i<0 else 2*w,54*s),(0,0,0,0))
    im.alpha_composite(legs,(round(x)-w,round(y)-h))
    _body(im,x,y+2*s*sin(2*t*tau),who,s,t,mood,waist=True)


# 17. The same print is read three ways: a head count, a missing spade,
# then the faint reflection in the panes between the two middle pupils.
def _pot(d,x,y,s,t):
    _dot(d,x+3*s,y,44*s,'#85674d',7*s)
    d.polygon([(x-42*s,y-58*s),(x+43*s,y-58*s),(x+32*s,y),(x-31*s,y)],'#9d4631')
    d.polygon([(x-39*s,y-57*s),(x+26*s,y-57*s),(x+20*s,y-3*s),(x-31*s,y-3*s)],'#cb6d43')
    d.rectangle((x-46*s,y-62*s,x+46*s,y-49*s),'#dd8758')
    _dot(d,x,y-61*s,44*s,'#704837',7*s)
    for j in range(5):
        a=x+((j-2)*18+2.5*sin(t*3+j))*s
        b=y-(96+15*sin(j*.72))*s
        _stroke(d,[(x,y-61*s),(a,b)],'#508444',4*s)
        _dot(d,a,b,17*s,('#6e984d','#497853')[j%2],10*s)
    for j in range(3):
        a=x+((j-1)*28+3*sin(t*3+j))*s
        b=y-(84-(j%2)*14)*s
        _dot(d,a,b,11*s,'#bd4031',12*s)
        for dx,dy in ((-4,0),(4,-4),(2,5)):
            _dot(d,a+dx*s,b+dy*s,1.4*s,'#f7cd74')
        d.polygon([(a-10*s,b-12*s),(a,b-6*s),(a+11*s,b-12*s)],'#82a553')


def _spade(d,x,y,s,t):
    _stroke(d,[(x,y),(x+23*s,y-112*s)],'#734333',10*s)
    _stroke(d,[(x+16*s,y-74*s),(x+25*s,y-114*s)],'#b26239',15*s)
    d.polygon([(x-16*s,y-15*s),(x+21*s,y-7*s),(x+12*s,y+17*s),(x-10*s,y+25*s),(x-18*s,y+8*s)],'#455761')
    _stroke(d,[(x+3*s,y-10*s),(x-3*s,y+15*s)],'#90a6a6',3*s)
    x,y=x+15*s,y-75*s
    for i in (-1,1):
        a=x+i*21*s
        _dot(d,a,y-6*s,15*s,'#d2921b',8*s)
        _dot(d,a,y-7*s,9*s,'#ffe379',4*s)
        d.polygon([(x-5*s,y),(a+3*s*sin(t*4),y+(26+5*i)*s),(a-7*i*s,y+23*s),(x+6*i*s,y+30*s),(x+5*s,y)],'#f6c335')
    _dot(d,x,y,7*s,'#ffdb63')


def _camera(d,x,y,s):
    d.rounded_rectangle((x-53*s,y-30*s,x+53*s,y+32*s),7*s,'#2c2b37')
    d.rectangle((x-51*s,y-26*s,x+50*s,y-14*s),'#9ca59f')
    d.rectangle((x-18*s,y-36*s,x+16*s,y-24*s),'#292e36')
    d.rectangle((x+25*s,y-34*s,x+40*s,y-29*s),'#b44231')
    for r,c in ((27,'#1f1f2c'),(23,'#a4b1ad'),(20,'#253645'),(13,'#47707a'),(9,'#263348')):
        _dot(d,x,y+2*s,r*s,c)
    _dot(d,x-6*s,y-5*s,4*s,'#a6dbd8')
    for i in (-1,1):
        _dot(d,x+i*51*s,y+8*s,10*s,'#f0b689',14*s)


def _photographer(im,x,y,s,lift):
    _body(im,x,y,'girl',s,.4,'happy')
    d=ImageDraw.Draw(im)
    d.polygon([(x-32*s,y-91*s),(x+32*s,y-91*s),(x+52*s,y-43*s),(x-50*s,y-43*s)],'#296656')
    for i in (-1,1):
        q=x+i*15*s
        d.rectangle((q-11*s,y-43*s,q+11*s,y),'#e3a52a')
        d.rectangle((q-12*s,y-43*s,q+12*s,y-38*s),'#ffce38')
        _dot(d,q+i*4*s,y-5*s,16*s,'#ffc943',8*s)
        d.line((q-13*s,y+1,q+13*s,y+1),'#734c32',max(1,round(3*s)))
        _arm(d,'girl',s,(x+i*35*s,y-157*s),(x+i*66*s,y-(126+36*lift)*s),
             (x+i*51*s,y-(137+68*lift)*s),False)
    _camera(d,x,y-(144+68*lift)*s,s)


@lru_cache(1)
def _reflection():
    door=Image.new('RGBA',(594,1024),'#55838b')
    d=ImageDraw.Draw(door)
    for x,y,r in ((110,540,143),(527,365,149),(371,444,121)):
        _dot(d,x,y,r,'#719788')
    d.rectangle((0,640,594,1024),'#91aba3')
    _photographer(door,297,938,3.21,1)
    for x in (31,505,570):
        d.polygon([(x,0),(x+31,0),(x-76,1024),(x-103,1024)],'#a2c3c0')
    for a,b in ((36,130),(523,388),(486,588),(54,702),(85,858),(478,851)):
        _dot(d,a,b,7,'#80aead',14)
        _dot(d,a-2,b-6,3,'#ecf5de',6)
    _cover(door,(140,180,186),.19)
    return door


@lru_cache(4)
def _photo(n):
    pic=Image.new('RGBA',(620,392),PAPER)
    d=ImageDraw.Draw(pic)
    d.rectangle((14,14,606,337),'#efd8a3')
    d.rectangle((14,22,606,264),'#a8c6bd')
    for j in range(8):
        x=18+j*84
        d.rectangle((x,20,x+6,264),'#49716b')
    for j in (40,136,236,264):
        d.rectangle((16,j,604,j+6),'#53786c')
    if n==3:
        _place(pic,_reflection(),310,160,.124)
        d.rectangle((267,92,353,228),outline='#487669',width=5)
    for j,who in enumerate(('red','me','boy','white')):
        x=[125,223,398,497][j]
        person(pic,x,287,who,.66,'wave' if (n+j)%3==0 else 'stand','happy',.22*j,t=.3*n,flip=j>1)
    _spade(d,54,292,.71,0)
    for j in range(5):_pot(d,142+j*108,324,.63,n+j)
    _text(d,310,363,'园艺社   ·   第 '+str((3,8,13,20)[n])+' 次活动',22,TEAL)
    return pic


def _garden(im,key,t,u):
    d=ImageDraw.Draw(im)
    if key=='planter':
        for j in range(4):_pot(d,87+j*175,873,1.05,t+j)
        _spade(d,55,732,.96,t)
    elif key=='seedling':
        d.rectangle((0,572,720,1280),'#955936')
        d.rectangle((0,572,720,595),'#bd8450')
        for j in range(38):
            _dot(d,(j*53)%720,605+j*89%500,6,'#7c4e35',3)
        a=_ease(u,.03,.42)
        _dot(d,339,608,80*a,'#68412f',21*a)
        _spade(d,290-110*a,588-55*sin(pi*a),2.2,t)
        b=_ease(u,.38,.81)
        y=598-245*(1-b)
        _stroke(d,[(345,y),(345,y-123)],'#406d42',12)
        for i in (-1,1):
            _dot(d,345+i*43,y-113+10*i,50,'#73964f' if i==1 else '#477749',27)
        _dot(d,345,y-4,41,'#683b2b',24)
        _dot(d,345,623,105*_ease(u,.78,.95),'#a7653f',27*_ease(u,.78,.95))
    elif key in ('camera_pick','focus_girl'):
        if key=='camera_pick':
            person(im,210,823,'teacher',1.08,'give','happy',t=t,action=_ease(u,0,.36))
            person(im,480,823,'girl',1.32,'reach','happy',t=t,flip=True,action=_ease(u,0,.49))
            x=239+96*_ease(u,0,.36)+119*_ease(u,.49,.93)
            _camera(d,x,634-20*sin(pi*u),1.27)
        else:_photographer(im,360,826,1.68,_ease(u,.14,.84))
    elif key in ('step_back','take_picture'):
        s=1 if key=='take_picture' else .5*_ease(u,.07,.42)+.5*_ease(u,.53,.93)
        scale=1.08-.31*s
        y=751-34*s+10*sin(tau*s)
        for j,who in enumerate(('red','me','boy','white')):
            x=360+(j-1.5)*(204-49*s)
            person(im,x,y,who,scale,'wave' if j==1 else 'stand','happy',phase=t,t=t)
            _pot(d,x,y+114*scale,scale,t)
        _spade(d,55,y+83*scale,scale,t)
        _finder(d,360,612,590,515)
        if key=='take_picture':
            _cover(im,(255,244,213),.86*(1-_ease(abs(u-.76),0,.085)))
    elif key=='two_pots':
        _body(im,360,827,'me',1.86,t,'happy')
        for i in (-1,1):
            y=664+7*sin(t*3+i)+56*(1-_ease(u,.12+.1*i,.61+.1*i))
            _arm(d,'me',1.86,(360+i*65,536),(360+i*106,611),(360+i*126,y-29))
            _pot(d,360+i*72,y,1.3,t)
            _dot(d,360+i*126,y-29,18,'#e8ad87')
    elif key=='book_pair':
        _wood(d)
        for j in range(2):
            x=58+311*j
            y=280+(1-_ease(u,j*.17,.34+j*.17))*93
            _paper(d,x,y,295,541)
            _text(d,x+146,y+53,('林小满','小青')[j],33,TEAL)
            for n in range(20):
                a=x+54+(n%4)*63
                b=y+135+n//4*80
                _ring(d,a,b,27,'#c9b68d',2)
                if not j:
                    _ring(d,a,b,25,RED)
                    _text(d,a,b,'花',27,RED)
    elif key in ('boots','slide_up','braids','reveal','last_photo'):
        _wood(d)
        start,end={'boots':(552,552),'slide_up':(552,429),'braids':(429,341),
                   'reveal':(341,231),'last_photo':(231,0)}[key]
        top=round(start+(end-start)*_ease(u,0,.72))
        # The print itself is still. Only the crop under the glass moves.
        d.rounded_rectangle((43,238,677,853),27,'#282731')
        im.alpha_composite(_reflection().crop((0,top,594,top+461)),(63,319))
        _text(d,360,278,'20 / 20',24,PAPER)
        _finder(d,360,548,546,408)
        if key in ('slide_up','braids','reveal'):
            y=773-263*_ease(u,.05,.73)
            _stroke(d,[(749,999),(631,843),(559,y)],'#cf845f',57)
            _stroke(d,[(746,989),(630,834),(555,y)],'#ecac7b',49)
            _dot(d,555,y,16,'#f4c6a3',21)
    elif key=='ribbon':
        _wood(d)
        _paper(d,91,212,534,623)
        d.rectangle((111,232,605,810),'#a8c6bd')
        _spade(d,300,676,3.2,t)
        _pot(d,548,762,1.28,t)
    else:
        _wood(d)
        if key in ('album_start','album_end'):
            for j in range(3):
                x=360+(-1)**j*(1-_ease(u,j*.14,.4+j*.14))*632
                _place(im,_photo(j),x,481+j*67,.90,j*8-7)
            if key=='album_end':_place(im,_photo(3),360,558+592*(1-_ease(u,.36,.85)),1)
        else:
            _place(im,_photo(0 if key in ('frame_hold','count_heads','show_spade') else 3),360,558)
            if key=='count_heads':
                for j,x in enumerate((175,273,448,547)):
                    a=_ease(u,.16*j,.16*j+.19)
                    if a:
                        _dot(d,x,425+36*(1-a),23*a,RED)
                        if a>.7:_text(d,x,425+36*(1-a),str(j+1),26,PAPER)
            if key=='show_spade':
                _ring(d,111,632,63+round(6*sin(t*4)),RED,5)
            if key in ('glass','enlarge'):
                _finder(d,360,523,110,168,RED)
                if key=='enlarge':
                    a=_ease(u,0,.78)
                    # Track the boots. The lens stays behind the crop until
                    # the final scroll rather than spoiling the reveal here.
                    upper=round(552*a)
                    _place(im,_reflection().crop((0,upper,594,1024)),360,522+34*a,.124+.85*a)


# 18. The number travels from chest to chest. Its name doesn't.
def _bib(d,x,y,s,fold=0):
    a,b=39*s,34*s
    v=fold*s
    d.polygon([(x-a,y-b),(x+a,y-b),(x+a+v,y+b+v),(x-a,y+b-v)],'#99735a')
    d.polygon([(x-a,y-b),(x+a,y-b),(x+a-2+v,y+b-2+v),(x-a+2,y+b-2-v)],PAPER)
    _text(d,x,y+2*s,'04',max(13,32*s),RED)
    for i in (-1,1):
        _dot(d,x+i*30*s,y-27*s,2*s,'#808780')


def _medal(d,x,y,s):
    d.polygon([(x-28*s,y-83*s),(x-6*s,y-86*s),(x+20*s,y-26*s),(x+10*s,y-8*s)],'#386b7e')
    d.polygon([(x+10*s,y-86*s),(x+30*s,y-83*s),(x+8*s,y-10*s),(x-11*s,y-10*s)],'#af3e34')
    for a,c in ((34,'#9c5c21'),(32,'#ffd868'),(27,'#d58d32'),(24,'#f7c651')):
        _dot(d,x,y,a*s,c)
    _text(d,x,y,'1',max(12,s*35),'#9c5524')


def _soda(d,x,y,s):
    def p(a,b):return x+a*s,y+b*s
    d.polygon([p(-13,-89),p(13,-89),p(13,-57),p(30,-31),p(30,66),p(-30,66),p(-30,-31),p(-13,-57)],'#8c9b81')
    d.rounded_rectangle((*p(-26,-34),*p(26,61)),7*s,'#e39230')
    d.rectangle((*p(-29,-17),*p(29,31)),PAPER)
    _text(d,x,y+7*s,'橘',max(14,s*32),RED)
    d.rectangle((*p(-21,-30),*p(-17,56)),'#ffe396')
    d.rectangle((*p(-16,-89),*p(16,-84)),'#d1d3b5')


def _relay(im,key,t,u):
    d=ImageDraw.Draw(im)
    if key=='relay_open':
        for j in range(6):
            a=(t*.61+j*.13)%1
            _stroke(d,[(58+j*129,716-340*a),(44+j*129,683-340*a)],(RED,TEAL,PAPER)[j%3],9)
        _medal(d,360+30*sin(pi*u),641-83*_ease(u,.04,.64),2.62)
        _bib(d,360,749,2.12,5*sin(t*3))
    elif key=='bib_me':
        _bib(d,360,609,1.62,2*sin(t*3))
    elif key in ('unpin','repin'):
        q=_ease(u,.19,.9)
        f=q if key=='unpin' else 1-q
        person(im,360,867,'me' if key=='unpin' else 'mint',2.14,'stand','shy' if key=='unpin' else 'happy',t=t)
        y=600+401*f
        x=360+32*sin(pi*f)
        _bib(d,x,y,2.15,5*sin(pi*f))
        for i in (-1,1):
            a,b=x+73*i,y-61
            _stroke(d,[(360+432*i,985),(a+131*i,b+159),(a,b)],'#dfa67d',49)
            _stroke(d,[(360+432*i,985),(a+131*i,b+159)],'#f2dfbf',75)
            _stroke(d,[(a+117*i,b+176),(a+152*i,b+148)],'#885f47',7)
            _dot(d,a,b,23,'#efb690')
            _stroke(d,[(a-8*i,b-11),(a-15*i,b+12)],'#f3ba88',19)
    elif key=='too_big':
        person(im,215,816,'me',1.55,'stand','shy',t=t)
        person(im,490,816,'mint',1.19,'stand','happy',t=t)
        _bib(d,490,678,1.57,3.9*sin(t*3))
    elif key=='baton':
        a=_ease(u,.02,.5)
        b=_ease(u,.53,.99)
        x=211+57*a
        y=512-34*b
        person(im,x,830,'boy',1.55,'give','worry',t=t,action=a)
        person(im,555+90*b,830,'mint',1.54,'reach','right',t=t,action=1-b,flip=True)
        _bib(d,555+90*b,650,1.55,4*sin(t*3))
        a=248+164*a+203*b
        _stroke(d,[(a-36,637-21*b),(a+36,552-21*b)],RED,21)
        _stroke(d,[(a-27,625-21*b),(a-12,607-21*b)],'#fddb7d',22)
        _dot(d,a,605-21*b,15,'#ebb58c')
        for j in range(3):
            person(im,432+j*107+u*301,y+j*12,('white','red','fat')[j],.55,'run',phase=2*t+j/5,t=t)
    elif key in ('sprint','tape'):
        if key=='sprint':
            for j in range(5):
                y=438+j*111
                d.rectangle((0,y,720,y+111),'#bd674f' if j%2 else '#b96048')
                d.line((0,y,720,y),'#f7d7b0',5)
                x=745-((j*45+u*1290)%865)
                d.line((x,y+2,x+85,y+2),PAPER,7)
            for j,who in enumerate(('white','red','fat')):
                x=305+131*j-208*u
                person(im,x,516+96*j,who,.73+.049*j,'run','worry',phase=t*1.77+j*.31,t=t)
            x=66+517*(.62*u+.38*_ease(u))
            y,s=847,1.18
        else:
            x=113+477*u
            y,s=857,1.61
            for a in (72,657):
                _stroke(d,[(a,300),(a,900)],'#f2d9a3',14)
                _dot(d,a,294,14,RED)
                _dot(d,a,899,31,'#714438',10)
        ph=t*2.15
        person(im,x,y,'mint',s,'run','worry',phase=ph,t=t)
        a=x+s*(67+17*cos(ph*tau+.2)+28*cos(ph*tau-.37))
        b=y+s*(-151-21*cos(ph*tau+.2)+8*sin(ph*2*tau-.82))
        _stroke(d,[(a-11*s,b+23*s),(a+14*s,b-33*s)],RED,10*s)
        _dot(d,a,b,9*s,'#f1bc91')
        _bib(d,x+s*(3-5*sin(ph*tau)),y-s*(118-7*sin(2*tau*ph-.82)),1.06*s,4*sin(t*16))
        if key=='tape':
            f=_ease(u,.46,.85)
            for i in (-1,1):
                a=360+289*i
                _stroke(d,[(a,629),(a-i*113,621+87*f),(360+i*245*f,625-39*sin(pi*u)+144*f)],'#d43f2a',14)
    elif key=='horn':
        d.rectangle((160,345,186,1280),'#5a6b66')
        d.rounded_rectangle((126,397,315,513),15,'#415352')
        d.polygon([(268,395),(480,324),(480,574),(268,513)],'#aeb8aa')
        _dot(d,477,449,47,'#e6d6b2',131)
        _dot(d,477,449,41,'#394948',123)
        for j in range(3):
            r=64+(t*105+j*34)%105
            d.arc((453-r,449-r,453+r,449+r),-48,48,PAPER,6)
    elif key=='names':
        _paper(d,83,236,551,531)
        _text(d,358,303,'接力赛报名表',44)
        for j,(a,b) in enumerate((('第一棒','唐  甜'),('第二棒','赵长青'),('第三棒','齐  远'),
                                  ('第四棒','林小满'),('替  补','许小川'))):
            y=394+j*75
            d.line((114,y+30,604,y+30),'#cbbc99',2)
            _text(d,213,y,a,32,TEAL)
            _text(d,487,y,b,34,INK)
        d.line((405,642,405+163*_ease(u,.16,.63),642),RED,5)
    elif key=='late_mom':
        for j in range(4):
            y=366+j*152
            d.rectangle((0,y,720,y+151),'#a2a59b')
            d.rectangle((0,y,720,y+19),'#e4cfa9')
            for i in range(6):
                d.rounded_rectangle((i*120+6,y-57,i*120+106,y),8,'#973b35' if j%2 else '#387373')
            if j==1:
                x=547-251*_ease(u)
                person(im,x,530,'mom',.94,'walk','happy',t=t,phase=t,flip=True)
    elif key=='medal_up':
        a=_ease(u,.03,.62)
        y=820-25*a
        _dot(d,348,821,72,'#906a49',10)
        for i in (-1,1):_stroke(d,[(348+i*19,817),(348+i*19,y)],'#a74231',22)
        _body(im,348,y,'me',1.51,t,'happy',(1,))
        # Lift from waist to overhead. The elbow leads the wrist.
        ex=421+65*sin(pi*a)+16*a
        ey=y-183-129*a
        x=435+113*sin(pi*a)+53*a
        yy=y-1.51*(106+165*a)
        _arm(d,'me',1.51,(399,y-239),(ex,ey),(x,yy))
        _medal(d,x+8*sin(t*4),yy+76,.98)
        _dot(d,x,yy,17,'#efad7b')
    elif key=='soda':
        _soda(d,360,608,2.38)
        for j in range(11):
            a=(t*1.37+j/11)%1
            _ring(d,365+round(43*a*sin(j)),390-173*a,2+round(6*a),PAPER,2)
    elif key=='ear':
        a=_ease(u,.09,.62)
        person(im,165,807,'me',1.,'hold','surprise',t=t,prop='bottle',badge=True)
        _body(im,343,810,'mom',1.2,t,'angry',(1,))
        person(im,533-11*a,828,'mint',1.05,'stand','shy' if a>.61 else 'left',t=t)
        _bib(d,533-11*a,704,1.1)
        _arm(d,'mom',1.45,(393,577),(411+34*a,636-26*a),(414+62*a,679-72*a))
    else:
        person(im,228,793,'me',1.31,'hold','shy',t=t,prop='bottle',badge=True,gaze=.7)
        person(im,474,793,'mint',1.11,'stand','shy',t=t,gaze=-.4)
        _bib(d,474,665,1.29,2*sin(t*2))
        _finder(d,360,602,505-42*_ease(u),479,PAPER)
        d.rounded_rectangle((178,315,542,376),8,TEAL)
        _text(d,360,345,'四年二班    第四棒',32,PAPER)


# 19. Two strokes in a different wax pencil. The press is only an empty
# silhouette, followed by a cut back to the child's own hands.
_FINGERS=((-34,5,-65,-31),(-30,-21,-40,-90),(-9,-21,-11,-111),(12,-19,21,-96),(33,-15,52,-71))


def _palm(d,x,y,s,add=0):
    for j,(a,b,h,k) in enumerate(_FINGERS):
        v=1 if j<3 else _ease(add,0 if j==3 else .48,.48 if j==3 else 1)
        if not v:continue
        pts=[(x+s*a,y+s*b),(x+s*(a+(h-a)*v),y+s*(b+(k-b)*v))]
        _stroke(d,pts,'#995032' if j<3 else '#b2543e',22*s)
        _stroke(d,pts,'#eeb084' if j<3 else '#f09c6d',16*s)
    _stroke(d,[(x,y+25*s),(x,y+75*s)],'#eca77b',48*s)
    _dot(d,x,y,46*s,'#a76045',45*s)
    _dot(d,x,y,43*s,'#eeb084',42*s)
    d.line([(x-25*s,y-14*s),(x-4*s,y-11*s),(x+22*s,y-19*s)],'#be7249',max(1,round(3*s)))
    d.arc((x-57*s,y-14*s,x-3*s,y+57*s),-78,12,'#be7249',max(1,round(3*s)))


def _wheel(d,x,y,r):
    for j in range(14):
        a=tau*j/14
        d.line((x,y,x+r*cos(a),y+r*sin(a)),'#8d908a',3)
    _ring(d,x,y,r,INK,12)
    _ring(d,x,y,r-14,'#aaaca6',4)
    _dot(d,x,y,10,INK)


def _flower(d,x,y,s):
    for j in (-1,1):
        d.polygon([(x+j*29*s,y),(x+j*45*s,y+83*s),(x+j*19*s,y+68*s),(x+j*6*s,y+85*s),(x-j*9*s,y)],RED)
    for j in range(10):
        a=j*tau/10
        _dot(d,x+31*s*cos(a),y+31*s*sin(a),18*s,('#b92720','#d74831')[j%2])
    _dot(d,x,y,25*s,'#ffcb58')
    _text(d,x,y,'一',max(16,28*s),RED)


@lru_cache(2)
def _portrait(full):
    art=Image.new('RGBA',(552,540),PAPER)
    d=ImageDraw.Draw(art)
    for j in range(54):
        y=58+4*j
        d.line([(31+i*14,y+2*sin(i+j)) for i in range(36)],'#c6ded3',2)
    _dot(d,462,119,39,'#f4b858')
    for j in range(9):
        a=tau*j/9
        _stroke(d,[(462+46*cos(a),119+46*sin(a)),(462+59*cos(a),119+59*sin(a))],'#d67d49',4)
    _text(d,268,86,'我爸爸',34,TEAL)
    for j in range(10):
        _stroke(d,[(30,464+4*j),(510,458+4*j)],'#d8be8d',3)
    _wheel(d,430,388,82)
    d.polygon([(187,458),(219,292),(317,290),(365,452)],'#46708d')
    d.line([(215,345),(303,343),(301,414),(232,421),(215,345)],'#e5b886',5)
    _stroke(d,[(301,306),(364,344),(392,313)],'#436580',34)
    _dot(d,392,313,21,'#eda578')
    _stroke(d,[(222,307),(139,377),(139,256)],'#436580',35)
    _palm(d,138,224,.51,float(full))
    _dot(d,269,228,66,'#edb083',70)
    d.pieslice((197,152,339,250),180,360,'#452c2a')
    d.polygon([(200,200),(245,194),(219,210),(270,194),(308,185),(319,211),(337,198)],'#452c2a')
    for x in (245,291):
        _dot(d,x,222,6,INK)
    d.arc((242,224,294,267),8,172,RED,6)
    for j in range(9):
        x=236+7*j
        d.line((x,269-3*sin(j),x+1,275-2*sin(j)),INK,2)
    return art


def _mobile(d,x,y,w,h):
    d.rounded_rectangle((x-w/2-21,y-h/2-18,x+w/2+21,y+h/2+18),23,'#302832')
    d.rounded_rectangle((x-w/2,y-h/2,x+w/2,y+h/2),11,PAPER)
    _dot(d,x+w/2+11,y,6,'#859798')


def _picture(im,key,t,u):
    d=ImageDraw.Draw(im)
    if key in ('sketch','prize','finder','gallery','study'):
        s=.76 if key in ('gallery','study') else 1.
        x=271 if s<1 else 360
        y=409 if s<1 else 561 if key=='prize' else 536
        _paper(d,x-282*s,y-276*s,564*s,552*s,'#78523f')
        _place(im,_portrait(key!='sketch'),x,y,s)
        if key in ('prize','gallery','study'):
            _flower(d,x+215*s,y-195*s,s*(.8+.28*_ease(u,0,.41)) if key=='prize' else s)
        if key=='finder':
            _finder(d,221,478,321-156*_ease(u),271-117*_ease(u),RED)
        if s<1:
            person(im,525,860,'dad',1.13,'back',t=t,gaze=-.4)
            if key=='gallery':
                person(im,258,850,'me',.84,'point','happy',t=t,action=_ease(u,.12,.62))
    elif key=='repair':
        d.rectangle((0,0,720,533),'#97a285')
        for j in range(10):d.rectangle((0,100+j*41,720,105+j*41),'#77886b')
        d.rectangle((85,94,631,228),'#564a3b')
        _text(d,358,161,'修 车 补 胎',48,PAPER)
        for i in range(12):
            x=i*61
            d.rectangle((x,0,x+61,49),PAPER if i%2 else TEAL)
            _dot(d,x+30,53,30,PAPER if i%2 else TEAL,18)
        _wheel(d,145,642,113)
        _wheel(d,518,658,109)
        _stroke(d,[(145,642),(311,644),(233,470),(145,642),(462,477),(518,658),(311,644),(462,477),(445,401),(506,394)],'#903d34',11)
        _stroke(d,[(194,469),(266,466)],INK,22)
        d.rectangle((297,694,439,821),'#99683c')
        d.rectangle((282,684,455,706),'#c98957')
        _body(im,369,815,'dad',1.2,t,'happy',waist=True)
        for i in (-1,1):
            _stroke(d,[(369+19*i,662),(369+57*i,715),(369+68*i,817)],'#344153',40)
            _stroke(d,[(369+68*i,821),(369+86*i,823)],'#322936',21)
        a=_ease(u,.05,.43)
        h=278+17*sin(t*6)*a
        _arm(d,'dad',1.45,(317,580),(271,633-74*a),(h,684-184*a))
        _palm(d,h,684-184*a,.31)
        _arm(d,'dad',1.45,(419,580),(447,641),(408,660))
        _stroke(d,[(405,653),(401,634)],GOLD,5)
    elif key=='valve':
        _cover(im,(62,55,48),.67)
        _wheel(d,315,913,363)
        y=487-66*_ease(u)
        _stroke(d,[(321,529),(321,557)],INK,20)
        for i in (-1,1):
            _stroke(d,[(765,503+74*i),(516,y+68*i),(368,y+22*i)],'#c38362',72)
            _stroke(d,[(767,503+72*i),(514,y+66*i),(365,y+24*i)],'#e3a577',65)
        _dot(d,369,y+16,22,'#f0bf9a',19)
        d.rectangle((307,y-74,336,y+31),'#ebbd68')
        d.rectangle((303,y-49,342,y-34),'#af7d3e')
        for j in range(5):
            d.line((308,y-22+j*8,334,y-25+j*8),'#875132',3)
    elif key in ('three','pencil'):
        _wood(d)
        _paper(d,67,205,584,656)
        x,y,s=343,607,2.63
        _stroke(d,[(x,y+173),(x+3,y+247)],'#447291',163)
        add=_ease(u,.1,.8) if key=='pencil' else 0
        _palm(d,x,y,s,add)
        if key=='pencil':
            j=3 if add<=.48 else 4
            a,b,h,k=_FINGERS[j]
            v=_ease(add,0,.48) if j==3 else _ease(add,.48,1)
            aa=x+s*(a+v*(h-a))+414*_ease(u,.82,1)
            bb=y+s*(b+v*(k-b))+228*(1-_ease(u,0,.1))
            _stroke(d,[(aa+34,bb+14),(aa+331,bb+149)],'#bb5639',46)
            _stroke(d,[(aa+42,bb+4),(aa+331,bb+136)],'#e3945c',9)
            d.polygon([(aa,bb),(aa+51,bb-5),(aa+32,bb+41)],'#f09369')
    elif key=='factory':
        d.rectangle((0,0,720,1280),'#405b5b')
        for j in range(6):
            x=j*139-10
            d.rectangle((x,129,x+101,468),'#81958a')
            d.line((x,274,x+102,274),'#405b5b',14)
        for x in (93,544):
            d.rectangle((x,248,x+87,915),'#263d40')
            for y in (308,545,739):_dot(d,x+43,y,13,'#4a6662')
        d.rectangle((100,675,594,947),'#233536')
        a=306+295*_ease(u,.47,.64)
        d.rectangle((295,0,425,a),'#22353a')
        d.rectangle((201,a,521,a+74),'#152e32')
        for j in range(5):
            x=241+j*62
            d.polygon([(x,a+7),(x+19,a+7),(x-9,a+67),(x-28,a+67)],'#c79243')
        _cover(im,(28,33,35),.53*_ease(u,.58,.76))
    elif key=='behind':
        person(im,360,826,'girl',1.74,'give','worry',t=t,action=1-_ease(u,.06,.56))
        d.rounded_rectangle((224,649-84*_ease(u,.24,.67),489,847),11,'#815639')
        d.rounded_rectangle((230,655-84*_ease(u,.24,.67),484,841),8,PAPER)
        _text(d,360,737,'小评委',36,TEAL)
    else:
        _cover(im,(32,34,30),.69)
        y=509+(1-_ease(u,.05,.64))*534 if key=='phone' else 509
        _mobile(d,360,y,543,361)
        photo=Image.new('RGBA',(543,361))
        _palm(ImageDraw.Draw(photo),271,217,1.48,1)
        im.alpha_composite(photo,(89,round(y-180)))
        if key!='memory_hand':
            _finder(d,360,y,396,319,TEAL)
            for i in (-1,1):
                _stroke(d,[(360+i*352,y+571),(360+i*314,y+112),(360+i*245,y+94)],'#d7996e',60)
            _dot(d,582,y,23,'#fefaf2')
            _ring(d,582,y,25,TEAL)
        if key=='shutter':
            _cover(im,(254,249,229),.86*(1-_ease(min(abs(u-a) for a in (.19,.51,.77)),0,.064)))
        if key=='memory_hand':
            _text(d,360,808,'我爸爸',34,PAPER)


# 20. The mute symbol stays on the projection. Identical lip movements
# on either side of the light spill carry the last two lines.
def _choir(im,t,u,rearrange=False):
    d=ImageDraw.Draw(im)
    for j in range(3):
        y=559+j*131
        d.rectangle((47,y,673,y+85),('#906341','#a47348','#bf8c58')[j])
        d.rectangle((47,y,673,y+12),'#e3b270')
        for i,who in enumerate((('red','boy','mint','white'),('brown','pink','girl','violet'),('girl','me','fat','brown'))[j]):
            x=145+144*i+16*(j%2)
            if rearrange and (j,i) in ((2,1),(0,1)):continue
            person(im,x,y,who,.71+j*.075,'stand','happy',t=t+.32*i,
                   voice=.54+.42*sin(t*10+j*.54+i*.21))
    if rearrange:
        a=_ease(u,.04,.96)
        for j,who in enumerate(('me','boy')):
            b=a if j==0 else 1-a
            x=289+(1-2*j)*116*sin(pi*a)
            person(im,x,559+b*262,who,.71+b*.15,'walk' if .02<a<.96 else 'stand',
                   'shy' if j==0 else 'happy',phase=t*1.51,t=t,flip=bool(j))


def _keys(d,x,y,n,w,q):
    d.rectangle((x-21,y-22,x+w*n+17,y+164),'#412834')
    for j in range(n):
        a=x+w*j
        off=14 if j==round(q) else 0
        d.rounded_rectangle((a,y+off,a+w-3,y+136+off),3,'#d5a15e' if off else PAPER)
    for j in range(n-1):
        if j%7 in (2,6):continue
        a=x+w*j+w*.71
        d.rounded_rectangle((a,y,a+w*.54,y+82),3,'#28232a')


def _mute(d,x,y):
    d.rounded_rectangle((x-40,y-34,x+44,y+34),9,'#3d4042')
    d.polygon([(x-31,y-9),(x-20,y-9),(x-6,y-22),(x-6,y+21),(x-21,y+9),(x-31,y+9)],PAPER)
    d.line((x+6,y-14,x+30,y+14),'#f07d5b',5)
    d.line((x+6,y+14,x+30,y-14),'#f07d5b',5)


def _audience(im,t,waving=False):
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,720,1280),'#442a33')
    for j in range(3):
        for i in range(4):
            x=77+188*i
            y=162+269*j
            d.rounded_rectangle((x-78,y,x+80,y+292),32,'#8b413d')
            d.rounded_rectangle((x-69,y+12,x+68,y+287),26,'#a44943')
    if waving:
        person(im,360,840,'mom',1.61,'wave','happy',phase=t*1.38,t=t)
    else:
        _body(im,360,840,'mom',1.61,t,'happy')
        y=543-111*_ease(t,0,.8)
        for i in (-1,1):
            _arm(d,'mom',1.96,(360+i*67,527),(360+i*115,y+83),(360+i*73,y+12))
        d.rectangle((313,y-13,402,y+11),'#19242d')
        for i in (-1,1):
            x=360+i*44
            for r,c in ((42,'#23212b'),(35,'#59686b'),(29,'#29485b'),(21,'#416673')):_dot(d,x,y,r,c)
            _dot(d,x-8,y-7,8,'#a6cecb')


def _concert(im,key,t,u):
    d=ImageDraw.Draw(im)
    jaw=.56+.44*sin(8.7*t+.3*sin(7*t))
    if key in ('keys_open','keys_restart','first_key'):
        if key=='first_key':
            _cover(im,(67,42,42),.55)
            q=8-8*_ease(u,.23,.7)
            _keys(d,58,486,11,55,q)
            x=84+55*q
            y=601+24*_ease(u,.72,.86)-87*sin(pi*_ease(u,.23,.7))
            _stroke(d,[(x-96,1320),(x,y+104),(x,y)],'#e6a979',42)
            _stroke(d,[(x-96,1320),(x-32,y+294)],'#efd7b7',107)
            _dot(d,x,y+163,92,'#e6a979',105)
            for i in (-2,-1,1,2):
                _stroke(d,[(x+39*i,y+154),(x+43*i,y+27+24*abs(i))],'#efb886',32)
        else:
            keys=Image.new('RGBA',(720,205))
            _keys(ImageDraw.Draw(keys),-26,24,19,41,4+(t*4)%10 if key=='keys_open' else 10-8*_ease(u,.35,.72))
            im.alpha_composite(keys.resize((720,89),Image.Resampling.LANCZOS),(0,781))
    elif key in ('choir','rearrange'):
        _choir(im,t,u,key=='rearrange')
    elif key in ('vowels','practice','lesson'):
        if key=='lesson':
            for j,who in enumerate(('girl','fat','violet')):
                person(im,126+j*223,674,who,1,'stand','happy',t=t+j*.2,
                       voice=.53+.47*sin(t*8.7-.7))
            person(im,330,896,'me',1.12,'back',t=t,gaze=sin(t*3))
        elif key=='vowels':
            for j,who in enumerate(('teacher','me')):
                person(im,209+j*290,845,who,1.52+j*.26,'stand','happy',t=t+j*.44,
                       voice=.55+.45*sin(t*7.1-j*2))
        else:
            person(im,360,898,'me',2.43,'stand','shut',t=t,voice=jaw)
            _ring(d,360,430,45+round(14*jaw),RED,3)
    elif key in ('binoculars','mom_waves'):_audience(im,t,key=='mom_waves')
    elif key=='through_lens':
        person(im,360,910,'me',2.6,'stand','happy',t=t,voice=jaw)
        mask=Image.new('RGBA',im.size,'#26212a')
        md=ImageDraw.Draw(mask)
        for x in (266,451):
            _dot(md,x,430,232,(0,0,0,0))
        im.alpha_composite(mask)
        _finder(d,360,442,237,224)
    else:
        d.rectangle((0,0,720,1280),'#33434c')
        for j in range(2):
            x=35+j*627
            d.rectangle((x,0,x+26,919),'#473637')
        d.rectangle((0,866,720,1280),'#815941')
        d.rectangle((0,860,720,876),'#594337')
        d.rounded_rectangle((53,722,665,910),51,'#8f5640')
        for j in range(2):
            d.rounded_rectangle((68+j*291,741,348+j*291,892),20,'#ad6a4d')
        d.polygon([(72,168),(651,171),(604,545),(104,543)],'#f2d59e')
        for x in (113,566):
            d.rectangle((x,186,x+44,440),'#ac4738')
        d.rectangle((124,429,610,520),'#c29361')
        for x,who in ((199,'girl'),(359,'me'),(515,'fat')):
            person(im,x,505,who,1.07,'stand','happy',t=t,voice=jaw if who=='me' else .54+.46*sin(9*t+.7))
        if key=='projection':
            _cover(im,(30,39,49),1-_ease(u,.14,.5))
        if key in ('duet','on_wall','look_mom','matches') or (key=='remote' and u>.46):
            _mute(d,587,216)
        if key not in ('projection','on_wall'):
            person(im,337,865,'me',1.2,'stand','happy',t=t,voice=jaw if key in ('duet','matches','look_mom') else .01)
            person(im,542,866,'pink',.96,'point' if key=='look_mom' else 'stand',
                   'worry' if key in ('sister','remote') else 'happy',t=t,phase=t,flip=True,
                   action=_ease(u,.06,.43),voice=.65+.31*sin(13*t) if key=='look_mom' else 0)
            person(im,142,860,'mom',.99,'talk' if key=='home' else 'stand','happy',t=t,gaze=.85,phase=t)
        if key=='remote':
            x=436
            y=522+152*(1-_ease(u,.03,.36))
            d.rounded_rectangle((x-50,y,x+50,y+452),18,'#1e2530')
            _mute(d,x,y+49)
            for j in range(4):
                for i in range(3):_dot(d,x-29+i*29,y+119+j*36,10,'#617678')
            _stroke(d,[(759,1071),(498,y+261),(447,y+119-72*_ease(u,.19,.48))],'#db966b',48)


def paint(im,shot,t,u):
    key=shot['opts']['cut']
    for function,keys in _SCENES:
        if key in keys:
            function(im,key,t,u)
            return
    raise ValueError('Unregistered campus insert '+key)




# 21. The parents carry the children on their backs. Both cropped portraits
# share the same shoulder height, even as the heads trade places.
@lru_cache(9)
def _player_card(n):
    im=Image.new('RGBA',(122,165),PAPER)
    d=ImageDraw.Draw(im)
    c=('#9e4334','#31586d','#547159')[n%3]
    d.rectangle((5,5,116,159),c)
    d.rectangle((12,12,109,153),outline='#ebb963',width=2)
    person(im,62,151,('mint','girl','red','fat','boy','white','pink','violet','brown')[n],.465,
           'run','happy',phase=.12*n,t=n)
    for i in (-1,1):
        d.polygon([(61+i*39,93),(61+i*49,64),(61+i*48,96)],GOLD)
    _dot(d,31,133,16,PAPER)
    _text(d,31,133,str(7+n),16,c)
    _dot(d,89,125,13,PAPER)
    _dot(d,89,125,5,INK)
    for j in range(5):
        _dot(d,89+11*cos(j*tau/5),125+11*sin(j*tau/5),3,INK)
    return im


def _parcel(d,x,y,w,h):
    d.rectangle((x,y,x+w,y+h),'#bb8656',outline='#7b4e34',width=3)
    d.rectangle((x+5,y+4,x+w-7,y+h-7),'#d19b65')
    d.rectangle((x+w*.42,y+1,x+w*.58,y+h-5),'#a97752')
    d.rectangle((x+w*.65,y+h*.23,x+w*.88,y+h*.67),PAPER)
    for j in range(3):
        d.line((x+w*.68,y+h*(.33+.1*j),x+w*.86,y+h*(.33+.1*j)),'#715944',1)


def _piggy(im,x,y,s,t,child):
    d=ImageDraw.Draw(im)
    ph=t*1.46
    bob=sin(2*tau*ph-.82)
    h=y-147*s+7*s*bob
    _dot(d,x,y,103*s,'#96452f',11*s)
    _body(im,x-59*s,h,child,s*.87,t,'happy',waist=True)
    _arm(d,child,.87*s,(x-88*s,h-134*s),(x-118*s,h-152*s),
         (x-111*s+13*s*sin(t*4),h-197*s))
    person(im,x,y,'dad',s,'run','happy',phase=ph,t=t)
    a,b=x-43*s,h-134*s
    _arm(d,child,.87*s,(a,b),(a+2*s,b+47*s),(a+44*s,b+78*s))
    _stroke(d,[(x-66*s,h-89*s),(x-71*s,h-37*s),(x-26*s,h-11*s)],'#32384a',23*s)
    _dot(d,x-19*s,h-8*s,14*s,'#7a372c',9*s)


@lru_cache(2)
def _race_picture(index):
    paper=Image.new('RGBA',(278,414),PAPER)
    d=ImageDraw.Draw(paper)
    d.rectangle((11,12,267,356),'#a3c8c5')
    d.rectangle((11,190,267,356),'#94a261')
    d.rectangle((11,263,267,356),'#b55c43')
    for y in (280,328):d.line((11,y,267,y),PAPER,3)
    d.line((11,64,267,54),'#805333',2)
    for j in range(6):
        x=20+j*40
        y=64-j*1.6
        d.polygon([(x,y),(x+30,y-1),(x+17,y+23)],(GOLD,RED,PAPER)[j%3])
    person(paper,63,277,('boy','me')[index],.69,'stand','happy',t=.2)
    person(paper,169,341,('dad','guard')[index],.82,'stand','happy',t=.2)
    _stroke(d,[(90,167),(127,196),(179,201)],('#497b9b','#d99922')[index],12)
    _dot(d,176,203,8,('#deb08c','#f0ae7d')[index])
    _text(d,139,384,('小文','林小满')[index],25,TEAL)
    return paper


def _borrow(im,key,t,u):
    d=ImageDraw.Draw(im)
    if key in ('nine_cards','trade_card'):
        if key=='nine_cards':
            _wood(d)
            for j in range(9):
                i,r=j%3,j//3
                f=1-_ease(u,.057*j,.057*j+.42)
                _place(im,_player_card(j),187+i*171+f*(i-1)*248,376+r*174-590*f,1,-4*sin(j*.86)-f*24)
        else:
            person(im,205,799,'boy',1.56,'give','happy',t=t,action=_ease(u,0,.46))
            person(im,496,799,'me',1.56,'reach','happy',t=t,flip=True,action=_ease(u,.06,.49)*(1-_ease(u,.54,.99)))
            x=245+105*_ease(u,0,.41)+112*_ease(u,.54,.98)
            _place(im,_player_card(0),x,570-22*sin(pi*u),.69,-9+18*u)
    elif key in ('bookings','cross_names'):
        _wood(d)
        _paper(d,129,162 if key=='cross_names' else 255,462,566)
        y=224 if key=='cross_names' else 312
        _text(d,360,y,'周六  ·  五十米接力',32,TEAL)
        for j,name in enumerate(('小文','班长','妹妹','小冬','小雨','乐乐','阳阳','小北','小春','林小满')):
            b=y+48+j*43
            d.line((160,b+21,556,b+21),'#cabc9b',2)
            _text(d,207,b,str(j+1).zfill(2),24,'#987248')
            _text(d,365,b,name,27,INK if j<9 else RED)
            if key=='cross_names' and j<9:
                f=_ease(u,.08*j,.08*j+.12)
                if f>0:d.line((192,b+8,192+286*f,b+8-15*f),RED,4)
            if key=='bookings' and j<9:
                a=1-_ease(u,.063*j,.063*j+.27)
                _place(im,_player_card(j),498+377*a,b,.25,16*a)
    elif key=='depot':
        d.rectangle((0,0,720,1280),'#c9b290')
        d.rectangle((0,0,720,705),'#826449')
        for j in range(3):
            b=143+j*174
            for k in range(5):
                h=79+(k*39+j*21)%66
                _parcel(d,8+k*144,b+145-h,127,h)
            d.rectangle((0,b+143,720,b+158),'#465d61')
        d.rectangle((88,34,630,141),TEAL)
        _text(d,359,88,'河 畔 路 配 送 站',41,PAPER)
        x=234+219*u
        _body(im,x,831,'dad',1.29,t,'happy')
        y=552+8*sin(2*tau*t)
        for i in (-1,1):_arm(d,'dad',1.57,(x+54*i,581),(x+85*i,653),(x+83*i,y+76))
        _parcel(d,x-85,y,169,132)
        for i in (-1,1):_dot(d,x+83*i,y+76,16,'#e1a479')
    elif key in ('practice_lap','wen_lap','grandma_cam'):
        if key=='grandma_cam':
            x=506-168*sin(u*pi)
            y=681+105*sin(pi*.68*u)
            _piggy(im,x,y,1.01+.15*u,t,'boy')
            person(im,126,861,'gran',1.09,'hold','happy',t=t,prop='paper')
            d.rounded_rectangle((66,639,181,707),8,INK)
            _dot(d,82,654,9,'#6b7672')
            _finder(d,x-22,y-238,289,367)
            _cover(im,(251,243,221),.65*(1-_ease(abs(u-.74),0,.064)))
        else:
            _piggy(im,163+367*u,828+28*u,1.24,t,'me' if key=='practice_lap' else 'boy')
    elif key=='trainers':
        _cover(im,(94,59,35),.47)
        for i in (-1,1):
            x=355+130*i
            d.rectangle((x-65,0,x+60,527),'#26374e')
            d.rectangle((x-48,484,x+51,642),PAPER)
            d.rounded_rectangle((x-71,572,x+83,770),42,'#2c4e61')
            d.rounded_rectangle((x-73,640,x+123,770),46,'#436880')
            d.rounded_rectangle((x-73,743,x+119,776),11,PAPER)
            for j in range(4):
                _stroke(d,[(x-35,601+j*26),(x+49,611+j*26)],PAPER,7)
            for k in (-1,1):
                _stroke(d,[(x,624),(x+k*(35+46*_ease(u)),574-29*sin(u*pi))],PAPER,8)
    elif key=='sore_knee':
        a=_ease(u,.08,.42)
        b=_ease(u,.56,.78)*(1-_ease(u,.79,.97))
        person(im,187,815,'me',1.17,'stand','happy' if u<.44 else 'worry',t=t,gaze=.82)
        # Drop the pelvis and let the knee travel while both feet stay down.
        x,y=421+33*a,818+68*a-15*b
        _body(im,x,y,'dad',1.34,t,'worry' if a>.67 else 'happy',waist=True)
        for i in (-1,1):
            kx,ky=419+i*(43+42*a),744-16*a-13*b
            _stroke(d,[(x+i*27,y-160),(kx,ky),(418+i*52,812)],'#36425b',45)
            _stroke(d,[(418+i*52,815),(418+i*69,815)],INK,26)
            _arm(d,'dad',1.64,(x+i*56,y-255),(x+i*85,y-203),(kx,ky-13))
        if a>.72:
            for j in range(3):
                dx,dy=cos(-.85+.45*j),sin(-.85+.45*j)
                _stroke(d,[(514+38*dx,725+38*dy),(514+64*dx,725+64*dy)],GOLD,6)
    elif key=='call_next':_relay(im,'horn',t,u)
    elif key=='scooter':
        x=185+317*_ease(u)
        _body(im,x-25,767,'guard',1.02,t,'happy',(1,))
        for a in (x-96,x+102):
            _dot(d,a,803,58,INK)
            _dot(d,a,803,42,'#bbbaa2')
            for j in range(5):
                z=j*tau/5+6*_ease(u)
                d.line((a,803,a+41*cos(z),803+41*sin(z)),'#776f6a',4)
        _stroke(d,[(x-91,734),(x-74,775),(x+56,775),(x+96,701),(x+85,626)],'#267b77',37)
        _stroke(d,[(x-118,698),(x-40,698)],INK,22)
        _stroke(d,[(x+56,618),(x+118,618)],INK,16)
        _dot(d,x+112,651,18,GOLD)
        _arm(d,'guard',1.24,(x+17,571),(x+26,636),(x+65,618))
    else:
        _wood(d)
        for j in (0,1):
            x,y=60+j*322,308
            _place(im,_race_picture(j),x+139,y+207)
            if key=='scissors':
                a=_ease(u,.33*j,.33*j+.59)
                for i in range(round(a*15)):
                    d.line((x+101+i*9,y+164,x+106+i*9,y+164),RED,2)
                if .02<a<.99:
                    xx=x+100+132*a
                    for sign in (-1,1):
                        h=sign*(6+12*abs(sin(t*11)))
                        _stroke(d,[(xx+17,y+164+h),(xx-47,y+164-h)],'#7f8880',7)
                        _ring(d,xx-57,y+164-h,12,'#b44c33',7)
            if key=='swap_heads':
                d.rectangle((x+101,y+71,x+235,y+163),'#a3c8c5')
        if key=='swap_heads':
            a=_ease(u,.02,.46)
            for j in (0,1):
                k=1-2*j
                x=228+322*j+322*k*a
                y=425-146*sin(a*pi)*k
                _place(im,_race_picture(j).crop((101,71,236,164)),x,y,1,11*k*sin(a*pi))
                if u>.47:
                    d.rectangle((x-52,y+42,x-52+round(104*_ease(u,.47,.61)),y+51),'#e1c991')


# 22. Hands branch out across three balconies. During the silent applause,
# the tiny meter is the only part of the auditorium that barely moves.
def _hand(d,x,y,s,angle,skin):
    def p(a,b):return x+s*(a*cos(angle)-b*sin(angle)),y+s*(a*sin(angle)+b*cos(angle))
    _dot(d,x,y,11*s,skin,13*s)
    for j in range(5):
        a,b=(j-2)*4.25,(-26,-34,-38,-35,-28)[j]
        _stroke(d,[p(a,-7),p(1.91*a,b)],skin,4.8*s)


def _applause(d,x,y,s,t,color,skin,seed,strength,balcony=False):
    for i in (-1,1):
        a=seed+sin(t*5.2+seed*.2)+t*10.8
        h=sin(a)*.38*i
        mid=(x+i*(85+5*cos(a))*s,y-(43+71*strength)*s)
        top=(x+i*(63+12*sin(a))*s,y-(39+151*strength)*s)
        if balcony:
            # Hands stay within one seat. Neighbours raise their hands to different heights.
            h=i*.21*sin(a)
            mid=(x+i*66*s,y-(42+63*strength)*s)
            top=(x+i*(66+2*sin(a))*s,y-(39+(149+17*(-1)**seed+7*sin(a))*strength)*s)
        _stroke(d,[(x+i*40*s,y-111*s),mid],color,25*s)
        _stroke(d,[mid,top],color,19*s)
        _hand(d,*top,(.96 if balcony else 1.22)*s,h,skin)


def _balcony(im,t,u,kind):
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,720,1280),'#3a2833')
    crowd=('dad','mom','gran','guard','teacher','principal','cook')
    for j in range(3):
        y=291+j*255
        s=.66+j*.065
        d.rectangle((0,y-65,720,y+14),'#8c423d')
        for k in range(5):
            who=crowd[(k+2*j)%len(crowd)]
            x=77+k*144
            start=(2-j)*.235+.032*k+.041*(k%2)
            a=_ease(u,start,start+.29)
            if kind=='audience_photo':a=1.
            y0=y+60-55*a
            _body(im,x,y0,who,s,t+.17*k,'happy')
            skin,hair,top,_=CAST[who]
            _applause(d,x,y0-66*s,s,t,top,skin,j+k,a,True)
        d.rectangle((0,y+8,720,y+76),'#3a2833')
        d.rectangle((0,y-52,720,y+8),'#8b5044')
        d.rectangle((0,y-57,720,y-44),'#d8a85a')
        d.line((0,y+7,720,y+7),'#aa6d47',3)


def _meter(d,y,seconds,level,on):
    d.rounded_rectangle((131,y,592,y+307),23,'#3c2d29')
    d.rounded_rectangle((138,y+5,582,y+299),22,'#647a73')
    d.rounded_rectangle((152,y+18,570,y+286),13,'#e9d8ac')
    _text(d,359,y+58,'掌 声 记 录 仪',35,TEAL)
    d.rounded_rectangle((177,y+94,547,y+206),6,'#27363b')
    _text(d,297,y+147,str(round(level)).zfill(2),68,'#f4bf41')
    _text(d,395,y+157,'分贝',23,'#aebfa3')
    _text(d,479,y+150,str(seconds).zfill(2),32,'#e78560')
    for j in range(16):
        x=177+23*j
        d.rectangle((x,y+223,x+17,y+256),('#597f5a' if j<11 else RED) if j<round(level*.16) else '#bba886')
    _dot(d,361,y-15,49,'#62362c',58)
    _dot(d,361,y-20,43,'#e5452c' if on else '#813c31',53)
    _dot(d,346,y-40,9,'#f49966' if on else '#ad5942',15)
    d.rounded_rectangle((301,y-8,421,y+11),5,'#423533')
    if on:
        for j in range(5):
            a=pi*(1+.25*j)
            _stroke(d,[(361+62*cos(a),y-15+72*sin(a)),(361+81*cos(a),y-15+95*sin(a))],'#f7c44a',6)


def _violin(im,t,u):
    d=ImageDraw.Draw(im)
    _body(im,356,826,'me',1.75,t,'shut')
    y=536+5*sin(t*3.3)
    for i in (0,1):
        x=361+76*i
        _dot(d,x,y,54-i*14,'#763625',56-i*13)
        _dot(d,x,y-3,49-i*14,'#c37037',50-i*13)
    _stroke(d,[(387,y),(556,y-13)],'#502d29',17)
    _dot(d,555,y-14,14,'#422831')
    for j in range(3):
        d.line((333,y-5+j*4,539,y-18+j*4),'#f3d68d',2)
    f=sin(t*5.1)
    x=319+35*f
    v=y+102-70*f
    _arm(d,'me',1.75,(296,552),(218,636),(x,v))
    _arm(d,'me',1.75,(417,553),(442,613),(502,y+8))
    _stroke(d,[(x-4,v+13),(x+145,v-294)],'#5f3630',8)
    d.line((x+7,v+13,x+154,v-286),PAPER,4)
    for a,b in ((x,v),(501,y+4)):_dot(d,a,b,18,'#e9ad7e')


def _audition(im,key,t,u):
    d=ImageDraw.Draw(im)
    if key in ('meter_open','ten_seconds','score_test','lamp','little_sound','quiet_score','high_score'):
        on=key not in ('quiet_score','meter_open') and u<.95
        secs=10-round(10*_ease(u,0,.94))
        if key=='meter_open':
            secs=10
            level=29
        elif key in ('score_test','high_score'):level=32+62*_ease(u,.1,.47)+3*sin(16*t)
        else:level=29+1.2*sin(7*t)
        if key=='lamp':
            secs=10
            on=u>.43
        if key=='quiet_score':secs=0
        _meter(d,463-42*_ease(u,.01,.63) if key=='meter_open' else 457,secs,level,on)
    elif key in ('violin_practice','violin_stage'):_violin(im,t,u)
    elif key in ('parents_wave','aunts','aunts_wave','fingers','uncle'):
        d.rectangle((0,0,720,1280),'#382636')
        if key=='parents_wave':
            members=('dad','mom')
            s=1.37
        elif key=='uncle':
            members=('dad',)
            s=1.76
        else:
            members=('mom','cook','gran','teacher')
            s=.86
        for j,who in enumerate(members):
            a=720/len(members)
            x=a*(j+.5)
            y=845
            d.rounded_rectangle((x-a*.44,463,x+a*.44,876),24,'#a44b40')
            skin,_,top,_=CAST[who]
            if key in ('aunts','fingers'):
                person(im,x,y,who,s,'stand','happy',t=t+.18*j)
            else:_body(im,x,y,who,s,t+.18*j,'happy')
            if key in ('parents_wave','aunts_wave'):
                lift=_ease(u,j*.043,.33+j*.043)
                _applause(d,x,y-97*s,s,t,top,skin,j+1,lift)
            elif key=='uncle':
                a=_ease(u,.05,.31)
                for side in (-1,1):
                    _arm(d,'dad',2.15,(x+side*73,510),(x+side*119,571),(x+side*(81-72*a),571-132*a))
                for j in range(3):
                    r=37+(t*145+j*38)%123
                    d.arc((x-r,437-r,x+r,437+r),-37,24,PAPER,4)
        d.rectangle((0,777,720,1280),'#793d39')
        d.rectangle((0,776,720,795),'#b76048')
        if key=='fingers':
            _cover(im,(29,27,42),.76)
            for i in (-1,1):
                x=360+i*(156+24*sin(t*5))
                y=494+22*sin(t*5.31+i)
                _stroke(d,[(360+i*225,1291),(x,y)],TEAL,103)
                _hand(d,x,y,4.8,.38*sin(t*8+i),'#edb681')
    elif key in ('sea','audience_photo'):
        _balcony(im,t,u,key)
        if key=='audience_photo':
            _finder(d,361,482,615,729)
            _cover(im,(47,36,47),.7*_ease(u,.66,1))
    elif key=='sign':
        _body(im,358,824,'violet',1.92,t,'happy')
        # Evoke the rhythm of the performance without captioning a sign.
        for i in (-1,1):
            a=sin(t*3.9+i)
            b=(358+i*(95+35*a),555+24*a)
            c=(358+i*(61+46*cos(t*3.1+i)),496+62*sin(t*3.1+i))
            _arm(d,'violet',1.92,(358+i*65,523),b,c,False)
            _hand(d,*c,1.36,i*.62*a,'#e8ad88')
    elif key=='curtain':
        person(im,246,823-21*abs(sin(t*11)),'me',1.43,'stand','worry',t=t,gaze=.9)
        for j in range(5):
            x=322+j*91
            d.polygon([(x,0),(x+102,0),(x+122,1290),(x-19,1290)],('#9b3c37','#b44d3d')[j%2])
        d.line((312,0,301,1290),'#d48855',7)
    else:
        _wood(d)
        d.rounded_rectangle((109,182,615,857),37,'#352c32')
        d.rounded_rectangle((126,207,598,821),18,'#efe1bc')
        _text(d,361,295,'艺术节  ·  小禾',37,TEAL)
        _text(d,361,376,'掌声留念',26,INK)
        for j in range(68):
            x=163+5.9*j
            h=3+(j*19)%7
            d.line((x,521-h,x,521+h),TEAL if j<=68*_ease(u,.04,.79) else '#bfaf93',3)
        x=163+401*_ease(u,.04,.79)
        d.line((x,448,x,597),RED,4)
        _text(d,361,675,'00:00  /  00:10' if u<.04 else '00:%02d  /  00:10'%round(10*_ease(u,.04,.79)),30,TEAL)
        _dot(d,361,758,33,TEAL)
        d.polygon([(354,741),(354,775),(377,758)],PAPER)


# 23. The group leader's timekeeping starts out as a game. The same
# stopwatch returns at the gate, where an entire day's work becomes seconds.
def _watch(d,x,y,s,n,label=''):
    _ring(d,x,y-92*s,23*s,INK,max(1,round(7*s)))
    d.rectangle((x-12*s,y-91*s,x+12*s,y-64*s),INK)
    _dot(d,x,y,83*s,INK)
    _dot(d,x,y,76*s,'#bc9961')
    _dot(d,x,y,69*s,PAPER)
    for j in range(12):
        a=tau*j/12
        _stroke(d,[(x+58*s*cos(a),y+58*s*sin(a)),(x+66*s*cos(a),y+66*s*sin(a))],TEAL,3*s)
    a=tau*n/60-pi/2
    _stroke(d,[(x-9*s*cos(a),y-9*s*sin(a)),(x+51*s*cos(a),y+51*s*sin(a))],RED,4*s)
    _dot(d,x,y,7*s,RED)
    if label:_text(d,x,y+27*s,label,max(15,s*19),INK)


def _cup(d,x,y,s):
    for j in (-1,1):
        d.ellipse((x+j*63*s-33*s,y-147*s,x+j*63*s+33*s,y-72*s),outline='#c48b35',width=max(2,round(s*14)))
    _stroke(d,[(x,y-94*s),(x,y-24*s)],'#bd7c2f',19*s)
    d.polygon([(x-70*s,y-168*s),(x+70*s,y-168*s),(x+47*s,y-81*s),(x,y-61*s),(x-47*s,y-81*s)],'#d69331')
    d.polygon([(x-61*s,y-162*s),(x+32*s,y-162*s),(x+17*s,y-77*s),(x-29*s,y-80*s)],GOLD)
    d.rectangle((x-74*s,y-170*s,x+74*s,y-154*s),'#ffe18a')
    d.rectangle((x-56*s,y-31*s,x+56*s,y),'#54352e')
    d.rectangle((x-39*s,y-26*s,x+39*s,y-7*s),'#e8b152')
    _text(d,x,y-117*s,'优',max(10,37*s),PAPER)


def _tricycle(d,x,y,s,f):
    for j in (-1,1):
        _dot(d,x+158*j*s,y,62*s,'#413832')
        _dot(d,x+158*j*s,y,51*s,'#a19986')
        for k in range(8):
            a=k*tau/8+f
            d.line((x+158*j*s,y,x+158*j*s+48*s*cos(a),y+48*s*sin(a)),'#4d5348',3)
        _dot(d,x+158*j*s,y,9*s,INK)
    _stroke(d,[(x-158*s,y),(x-107*s,y-79*s),(x+98*s,y-19*s),(x+147*s,y-109*s),(x+158*s,y)],'#286d65',13*s)
    _stroke(d,[(x+158*s,y),(x+131*s,y-192*s),(x+84*s,y-188*s)],'#255c58',13*s)
    _stroke(d,[(x+29*s,y-100*s),(x+99*s,y-100*s)],INK,19*s)
    for j in range(3):_parcel(d,x-220*s,y-(137+j*53)*s,(259-15*j)*s,63*s)
    d.rectangle((x-235*s,y-147*s,x+18*s,y-51*s),'#35796b')
    d.rectangle((x-230*s,y-139*s,x+14*s,y-59*s),outline='#79967a',width=4)
    for j in range(5):
        a=x+(-192+j*42)*s
        d.line((a,y-139*s,a,y-56*s),'#23534e',5)


def _corrugated(d,x,y,a,b):
    _stroke(d,[(x,y+5),(a,b+5)],'#7a4d32',17)
    _stroke(d,[(x,y),(a,b)],'#d29352',15)
    n=max(1,round(hypot(a-x,b-y)/10))
    for j in range(n):
        q=x+(a-x)*j/n
        r=y+(b-y)*j/n
        _dot(d,q,r,2,'#825032')


def _paper_bridge(d,u,load):
    _wood(d)
    _paper(d,44,211,630,624,'#e6dcb9')
    for j in range(17):
        a=76+34*j
        d.line((a,237,a,803),'#b7c9b1',1)
        d.line((69,237+34*j,645,237+34*j),'#b7c9b1',1)
    _text(d,360,281,'纸 桥 承 重 实 验',34,TEAL)
    for x in (93,543):
        d.rectangle((x,669,x+87,767),'#98704a')
        d.rectangle((x+4,673,x+79,757),'#c39258')
    a=round(12*_ease(u,.02,.92)) if load else 0
    y=662+a*.46
    _corrugated(d,100,661,620,661)
    for j in range(5):
        b=1. if load else _ease(u,.107*j,.107*j+.21)
        if b<=0:continue
        x=103+102*j
        _corrugated(d,x,660,x+51*b,660-(660-y+94)*b)
        if b>.5:
            c=(b-.5)*2
            _corrugated(d,x+51,y-94,x+51+51*c,y-94+(660-y+94)*c)
    b=1. if load else _ease(u,.67,.94)
    if b:_corrugated(d,96,y-96,96+527*b,y-96)
    for j in range(a):
        x=186+172*(j%2)+5*sin(j)
        v=min(1,max(0,12*_ease(u,.02,.92)-j-1))
        b=y-110-j//2*35-57*(1-v)**2
        d.rectangle((x,b-29,x+164,b),('#b04838','#407071','#52688a')[j%3])
        d.rectangle((x+26,b-25,x+158,b-4),PAPER)
        d.line((x+11,b-24,x+11,b-4),GOLD,3)


def _bridge(im,key,t,u):
    d=ImageDraw.Draw(im)
    if key=='watches':
        _wood(d)
        for j,name in enumerate(('小东','林小满','圆圆')):
            x=155+206*j
            a=_ease(u,.11*j,.11*j+.53)
            y=564-509*(1-a)+43*(j%2)
            _watch(d,x,y,1.06,t*6+j,name)
    elif key=='shelf':
        d.rectangle((33,220,683,824),'#735038')
        for j in range(2):
            y=254+291*j
            d.rectangle((49,y,666,y+248),'#55382f')
            d.rectangle((49,y+243,666,y+273),'#bd8348')
            for k in range(3):
                if j==1 and k==2:continue
                _cup(d,149+202*k,y+237,1.02+.19*((k+j)%2))
        _cup(d,553,771-461*(1-_ease(u,.07,.65)),1.19)
    elif key in ('build','load_test'):_paper_bridge(d,u,key=='load_test')
    elif key in ('hours','change_column','school_only'):
        _wood(d)
        _paper(d,75,203,574,579)
        _text(d,355,279,'纸桥小组工时表',41,INK)
        for j in range(5):d.line((113,352+89*j,611,352+89*j),'#957758',2)
        for x in (112,319,611):d.line((x,352,x,708),'#957758',2)
        _text(d,216,396,'姓名',31,TEAL)
        _text(d,502,396,'制作时间',35,TEAL)
        for j,(name,h) in enumerate((('小东','六'),('林小满','八'),('圆圆','十五'))):
            y=486+89*j
            _text(d,215,y,name,31,INK)
            _text(d,458,y,h+'小时',34,RED if j==2 else INK)
        if key=='hours':_ring(d,420,664,54+3*sin(t*4),RED,4)
        else:
            a=_ease(u,.2,.84) if key=='change_column' else 1.
            for j,c in enumerate('在校'):
                if a>.47*j+.1:_text(d,359+j*35,395,c,35,RED)
            if key=='change_column':
                x=338+74*a
                y=402+12*sin(12*pi*a)
                _stroke(d,[(x,y),(x-147,y+312)],RED,22)
                _stroke(d,[(x,y),(x-13,y+28)],'#e8c7a6',14)
            else:
                x=349+221*_ease(u,.04,.56)
                d.line((349,681,x,653),RED,6)
    elif key in ('trike','collect'):
        x=381
        if key=='trike':
            person(im,538,815,'gran',1.12,'wave','happy',phase=t,t=t,flip=True)
            _tricycle(d,282,799,1.02,0.)
        else:
            _tricycle(d,214,761,.8,0)
            x=594-155*_ease(u)
            _carrier(im,x,839,'girl',1.28,t,'shy',True)
            y=634+5*sin(t*7)
            for i in (-1,1):_arm(d,'girl',1.28,(x+44*i,637),(x+70*i,681),(x+87*i,y+54))
            _parcel(d,x-91,y,182,104)
            for i in (-1,1):_dot(d,x+87*i,y+54,13,'#f0b58d')
    elif key=='peel':
        _cover(im,(36,34,41),.43)
        _parcel(d,79,431,552,361)
        a=_ease(u,.12,.82)
        x=596-454*a
        d.rectangle((104,510,x,543),'#9d7048')
        _stroke(d,[(x,526),(x+26,473),(x+74+238*a,392-136*a)],'#ebc38b',31)
        _stroke(d,[(718,224),(x+76+238*a,393-136*a)],'#47917f',45)
        _dot(d,x+74+238*a,391-136*a,25,'#efb080')
    elif key in ('winner','cup_rain'):
        x=365 if key=='winner' else 251+153*u
        if key=='winner':_body(im,x,838,'me',1.47,t,'happy')
        else:_carrier(im,x,838,'me',1.47,t,'worry')
        y=764+5*sin(2*tau*t) if key=='cup_rain' else 790-44*_ease(u)
        for i in (-1,1):
            _arm(d,'me',1.47,(x+52*i,605),(x+83*i,677),(x+74*i,y-98))
        _cup(d,x,y,.91)
        for i in (-1,1):_dot(d,x+74*i,y-98,16,'#efad7b')
    elif key=='small_bag':
        _wood(d)
        d.rounded_rectangle((180,505,547,834),51,'#7e3f2c')
        d.rounded_rectangle((193,491,535,765),46,'#352d31')
        _cup(d,361,607-196*(1-_ease(u,.03,.57))-32*sin(2*pi*u),1.93)
        d.rounded_rectangle((174,568,550,861),39,'#a54537')
        d.rounded_rectangle((211,629,514,839),22,'#c55b3e')
        d.line((228,698,497,698),GOLD,11)
    elif key in ('pick_box','measure_box','handle'):
        if key=='pick_box':
            _tricycle(d,305,803,1.08,0)
            _body(im,522,823,'girl',1.15,t,'happy')
            a=_ease(u,.08,.67)
            x,y=369+114*a,625+31*a-8*sin(pi*a)
            for i in (-1,1):
                _arm(d,'girl',1.15,(522+39*i,639),(446+63*i+73*a,686),(x+i*81,y+47))
            _parcel(d,x-87,y,174,119)
            for i in (-1,1):_dot(d,x+81*i,y+47,13,'#efb080')
        else:
            y=736
            _cup(d,364,y,1.69)
            a=_ease(u,.08,.78) if key=='measure_box' else 1.
            for i in (-1,1):
                x=361+i*157
                d.polygon([(x,y),(x+i*263*(1-a),y-54-266*a),(x+i*305*(1-a)+i*16,y-62-275*a),(x+i*22,y)],'#b67e48')
            h=304*a
            _parcel(d,200,y-h,322,max(42,h+31))
            if key=='handle':
                v=_ease(u,.06,.83)
                for i in (-1,1):
                    x=361+147*i
                    _stroke(d,[(x,428),(x-49*i*v,431-107*v),(x-146*i*v,434-106*v)],'#d9a467',29)
                    _dot(d,x-146*i*v,434-106*v,22,'#f2b789')
    else:
        d.line((0,774,720,872),PAPER,9)
        x=485
        y=847-112*(_ease(u,.39,.94) if key=='boundary' else 1.)
        person(im,194,766,'me',1.12,'point','worry',t=t,action=_ease(u,.02,.34))
        person(im,x,y,'girl',.99,'walk' if key=='boundary' else 'stand','surprise',phase=t,t=t)
        _parcel(d,x-71,y-153,141,110)
        _stroke(d,[(x-56,y-153),(x-26,y-186),(x+27,y-186),(x+56,y-153)],'#e8b279',12)
        if key=='seconds':
            _watch(d,358,358,1.23,t,'圆圆')
            d.rounded_rectangle((274,478,445,544),7,PAPER)
            _text(d,357,510,'00:00:%02d'%int(t),29,INK)


# 24. Eight slices, six slices, then a comparison of two sentences. The
# reader has time to spot the lost character before the title disappears.
def _steam(d,x,y,t,s):
    for j in range(3):
        f=(j*.31+t*.61)%1
        a=x+(j-1)*39*s
        if f<.05 or f>.95:continue
        d.line([(a+6*s*sin(.7*k+t*4+j),y-91*f*s-k*4*s) for k in range(10)],
               '#f8e7bf',max(1,round(4*s*sin(pi*f))))


def _meat(d,x,y,s):
    _dot(d,x,y+2*s,27*s,'#8f4631',18*s)
    _dot(d,x,y,26*s,'#b96040',16*s)
    d.arc((x-19*s,y-10*s,x+19*s,y+14*s),187,321,'#e9ad7b',max(1,round(s*4)))


def _bowl(d,x,y,s,t,gone=0,hot=True):
    for r,c in ((145,'#244a58'),(139,'#eee8c6'),(130,'#497b83'),(124,'#f6e6c4'),(117,'#c08741')):
        _dot(d,x,y,r*s,c,r*s*.78)
    for j in range(9):
        a=-.91+j*.23
        d.line([(x+(k-10)*7*s,y+s*(54*a+5*sin(.81*k+j))) for k in range(21)],'#fbe3a2',max(2,round(4*s)))
    for j in range(8):
        f=gone if j in (2,3) else 0
        a=j*tau/8
        q=x+84*s*cos(a)+239*f*s
        b=y+63*s*sin(a)-219*f*s
        if f<.99:_meat(d,q,b,s*(1-.15*f))
    for j in range(6):
        a=j*2.39
        _dot(d,x+17*s*cos(a),y+15*s*sin(a),7*s,'#72914d',4*s)
    if hot:_steam(d,x,y-106*s,t,s)


def _stall(im,t,u,key):
    d=ImageDraw.Draw(im)
    for j in (0,1):
        x=40+j*612
        d.rectangle((x,262,x+21,895),'#7f4d32')
    for j in range(10):
        x=12+69*j
        c=('#a74835','#edcea0')[j%2]
        d.polygon([(x+13,171),(x+75,171),(x+69,272),(x,272)],c)
        _dot(d,x+34,274,34,c,22)
    d.rectangle((178,139,536,236),'#603d2a')
    d.rectangle((185,145,529,228),outline='#e1ab65',width=3)
    _text(d,357,186,'车 站 牛 肉 面',42,PAPER)
    for x in (154,564):
        d.line((x,273,x,348),'#583926',4)
        _dot(d,x,343,23,'#ffdd73')
        d.polygon([(x-38,341),(x-12,306),(x+13,306),(x+38,341)],TEAL)
    person(im,453,729,'mom',1.08,'talk' if key=='noodle_stall' else 'stand',
           'worry' if key=='ask_mom' else 'happy',t=t,phase=t,gaze=-.54)
    d.rectangle((18,583,704,877),'#9d6442')
    d.rectangle((13,573,713,608),'#c38553')
    for j in range(9):d.line((45+j*77,616,45+j*77,861),'#8b5232',3)
    d.rounded_rectangle((99,475,304,584),17,'#737370')
    d.rounded_rectangle((110,480,291,571),16,'#a39e85')
    _dot(d,200,480,103,'#4c4540',16)
    _steam(d,202,469,t,1.07)
    if key in ('schoolwork','ask_mom'):
        person(im,295,837,'me',1.08,'write' if key=='schoolwork' else 'talk',
               'shy' if key=='ask_mom' else 'neutral',phase=t,t=t,gaze=.83 if key=='ask_mom' else None)
        d.polygon([(65,717),(506,717),(533,757),(46,757)],'#e1aa71')
        d.rectangle((46,754,533,830),'#915639')
        for x in (79,468):d.rectangle((x,829,x+31,1110),'#623e2d')
        d.polygon([(213,718),(372,718),(380,748),(209,748)],PAPER)
        for j in range(3):d.line((226,725+7*j,328,725+7*j),'#b1aa8b',2)
        if key=='schoolwork':
            a=306+13*sin(t*6)
            _stroke(d,[(a,729),(a+31,688)],'#d3992f',5)
    elif key=='last_bus':
        _dot(d,355,729,103,PAPER)
        _ring(d,355,729,103,TEAL,9)
        _stroke(d,[(355,729),(293,729)],INK,12)
        _stroke(d,[(355,729),(355,652)],INK,7)
        _stroke(d,[(355,729),(355+83*sin(t*.2),729-83*cos(t*.2))],RED,3)
    else:_text(d,358,731,'牛  肉  面',53,PAPER)


def _printed(d,y,printed=False,missing=False,focus=False):
    _paper(d,53,y,611,265,'#f8e9c4' if printed else '#fff4d9')
    _text(d,359,y+42,'校园周刊' if printed else '草稿本',30,RED if printed else TEAL)
    for j,line in enumerate(('可给我下的那碗面，','妈妈连一片牛肉，','都舍不得放。' if missing else '都舍不得少放。')):
        v=y+103+j*56
        d.line((95,v+26,624,v+26),'#cabb9b',2)
        for k,char in enumerate(line):
            x=136+47*k
            if char=='少' and focus:
                d.rectangle((x-22,v-23,x+22,v+24),'#ffcf61')
            _text(d,x,v,char,37,RED if char=='少' and focus else INK)


def _essay(im,key,t,u):
    d=ImageDraw.Draw(im)
    if key=='free_meal':
        _wood(d)
        d.rounded_rectangle((124,287,596,824),46,'#718078')
        d.rounded_rectangle((133,298,588,809),43,'#d8d4b2')
        d.rounded_rectangle((158,326,562,581),27,'#afb9a9')
        for j in range(10):
            _dot(d,271+j*19,462+17*sin(j*2.42),76,PAPER,57)
        d.rounded_rectangle((158,607,562,779),27,'#96a99a')
        for j in range(5):
            x=220+j*69
            _dot(d,x,679+22*sin(j*3.7),47,'#799651',24)
            _meat(d,x,684+156*(1-_ease(u,.08*j,.08*j+.38)),1.64)
        _steam(d,365,408,t,1.3)
    elif key=='magazine':
        _wood(d)
        _paper(d,121,164,482,647)
        d.rectangle((138,185,583,779),outline=RED,width=4)
        _text(d,359,280,'校园周刊',68,RED)
        _text(d,359,400,'等妈妈',45,TEAL)
        _text(d,359,469,'四年二班    林小满',24)
        _bowl(d,360,632,.82,t,1,False)
    elif key in ('noodle_stall','last_bus','schoolwork','ask_mom'):_stall(im,t,u,key)
    elif key=='noodle_lift':
        _cover(im,(36,34,38),.71)
        _bowl(d,362,701,1.5,t)
        y=588-287*_ease(u,.04,.76)
        for j in range(9):
            x=313+j*12
            d.line([(x+4*sin(.62*k+t*3+j),y+(676-y)*k/24) for k in range(25)],'#ffdfa1',7)
        _stroke(d,[(775,y-58),(646,y-62)],'#efb284',83)
        for i in (-1,1):
            _stroke(d,[(262,y+11*i),(724,y-76+29*i)],'#bd7043',11)
            _stroke(d,[(662,y-54+23*i),(606,y-65+23*i)],'#efb284',28)
    elif key in ('remove_two','menu','whiteout'):
        _wood(d)
        if key!='remove_two':
            _paper(d,84,175,557,661)
            _text(d,362,296,'招 牌 牛 肉 面',42,RED)
        s=1.74 if key=='remove_two' else 1.49
        _bowl(d,360,541,s,t,_ease(u,.26,.79) if key=='remove_two' else 0,key=='remove_two')
        if key=='whiteout':
            for j in (2,3):
                a=_ease(u,.06+(j-2)*.43,.45+(j-2)*.43)
                x=360+s*84*cos(j*tau/8)
                y=541+s*63*sin(j*tau/8)
                if a>0:
                    _dot(d,x,y,43*a,PAPER,28*a)
                if 0<a<1:
                    _stroke(d,[(x+108,y+167),(x+439,y+668)],'#da9868',66)
                    _stroke(d,[(x+191,y+284),(x+439,y+668)],'#d4982d',96)
                    d.polygon([(x,y),(x+53,y+39),(x+13,y+57)],'#faf5db')
                    _stroke(d,[(x+28,y+46),(x+117,y+182)],'#487199',54)
                    _dot(d,x+108,y+167,41,'#efb284')
    elif key=='flag':
        _stroke(d,[(127,36),(127,807)],'#8e8072',14)
        _dot(d,127,34,16,'#e7b94c')
        top=[(132+13*j,106+13*sin(j*.34-t*5)) for j in range(25)]
        d.polygon(top+[(x,y+176) for x,y in reversed(top)],RED)
        person(im,380,794,'me',1.19,'read','worry',t=t,prop='book')
        d.rectangle((249,697,517,895),'#844631')
        d.rectangle((234,668,529,711),'#ae5f3b')
        _stroke(d,[(281,674),(286,588),(330,554)],INK,7)
        _dot(d,331,553,13,INK)
    elif key in ('blouse','nowhere'):
        for j,who in enumerate(('guard','gran','dad','teacher')):
            person(im,87+178*j,557+65*(j%2),who,.88,'stand','happy',t=t+.1*j)
        _body(im,365,869,'mom',1.22,t,'shy')
        d.polygon([(310,614),(420,614),(438,739),(290,739)],'#fcf1d4')
        d.polygon([(310,608),(355,617),(331,649)],'#b9bda9')
        d.polygon([(416,608),(369,617),(393,649)],'#b9bda9')
        for y in (646,677,708):_dot(d,363,y,4,TEAL)
        for i in (-1,1):
            f=_ease(u,.05,.43)*(1-_ease(u,.49,.89)) if key=='nowhere' else 0
            x=363+i*(72-54*f)
            y=736-26*f+4*sin(5*t+i)
            _stroke(d,[(363+i*56,640),(363+i*78,697),(x,y)],'#faf0d4',32)
            _dot(d,x,y,16,'#efb284')
    else:
        _wood(d)
        if key=='draft':
            _paper(d,117,163,467,616,'#fff4d9')
            for j in range(11):d.line((145,288+j*42,559,288+j*42),'#d7c5ab',2)
            _text(d,351,229,'草稿本',32,TEAL)
            _text(d,351,304,'可给我下的那碗面，',32,INK)
            a=pi*_ease(u,.29,.94)
            w=round(467*abs(cos(a)))
            if w>0:
                cover=Image.new('RGBA',(467,616),'#a6beaa' if a<pi/2 else '#90ab9b')
                c=ImageDraw.Draw(cover)
                c.rectangle((21,24,444,588),outline=TEAL,width=4)
                if a<pi/2:
                    _text(c,233,150,'作 文 本',62,TEAL)
                    _text(c,233,409,'林小满',38,INK)
                h=round(616+51*sin(a))
                layer=cover.resize((w,h),Image.Resampling.BICUBIC)
                im.alpha_composite(layer,(117 if a<pi/2 else 117-w,163-(h-616)//2))
            d.line((117,163,117,779),'#597b6e',6)
        elif key=='missing':
            _printed(d,185,False,False,True)
            y=499+682*(1-_ease(t,.02,.39))
            _printed(d,y,True,True)
            if u>.35:d.line((303,y+245,398,y+245),RED,5)
        else:
            _printed(d,317,False,False,key=='original')
            if key=='sentence':
                d.rectangle((92,449,626,577),'#fff4d9')
                for j in (502,558):d.line((96,j,624,j),'#cabb9b',2)
            _bowl(d,359,749,.93,t,0)


_SCENES = (
    (_garden, set(['album_start', 'frame_hold', 'count_heads', 'planter', 'seedling', 'camera_pick', 'focus_girl', 'step_back', 'take_picture', 'two_pots', 'book_pair', 'show_spade', 'ribbon', 'album_end', 'glass', 'enlarge', 'boots', 'slide_up', 'braids', 'reveal', 'last_photo'])),
    (_relay, set(['relay_open', 'bib_me', 'unpin', 'repin', 'too_big', 'baton', 'sprint', 'tape', 'horn', 'names', 'late_mom', 'medal_up', 'soda', 'ear', 'always_sub'])),
    (_picture, set(['prize', 'finder', 'repair', 'valve', 'sketch', 'three', 'factory', 'behind', 'pencil', 'gallery', 'study', 'phone', 'shutter', 'memory_hand'])),
    (_concert, set(['keys_open', 'choir', 'keys_restart', 'first_key', 'rearrange', 'vowels', 'practice', 'lesson', 'binoculars', 'mom_waves', 'through_lens', 'projection', 'home', 'sister', 'remote', 'on_wall', 'duet', 'look_mom', 'matches'])),
    (_borrow, set(['nine_cards', 'bookings', 'depot', 'practice_lap', 'trade_card', 'trainers', 'wen_lap', 'grandma_cam', 'cross_names', 'sore_knee', 'call_next', 'scooter', 'photo_pair', 'scissors', 'swap_heads'])),
    (_audition, set(['meter_open', 'ten_seconds', 'score_test', 'violin_practice', 'aunts', 'sign', 'lamp', 'parents_wave', 'fingers', 'sea', 'aunts_wave', 'curtain', 'little_sound', 'quiet_score', 'violin_stage', 'uncle', 'high_score', 'audience_photo', 'recording'])),
    (_bridge, set(['watches', 'shelf', 'build', 'hours', 'trike', 'collect', 'peel', 'change_column', 'school_only', 'load_test', 'winner', 'small_bag', 'cup_rain', 'pick_box', 'measure_box', 'handle', 'boundary', 'seconds'])),
    (_essay, set(['free_meal', 'magazine', 'noodle_stall', 'last_bus', 'schoolwork', 'noodle_lift', 'remove_two', 'menu', 'whiteout', 'ask_mom', 'flag', 'blouse', 'nowhere', 'draft', 'sentence', 'original', 'missing'])),
)
CUTS = {
    'album_start', 'frame_hold', 'count_heads', 'planter', 'seedling', 'camera_pick',
    'focus_girl', 'step_back', 'take_picture', 'two_pots', 'book_pair', 'show_spade',
    'ribbon', 'album_end', 'glass', 'enlarge', 'boots', 'slide_up',
    'braids', 'reveal', 'last_photo', 'relay_open', 'bib_me', 'unpin',
    'repin', 'too_big', 'baton', 'sprint', 'tape', 'horn',
    'names', 'late_mom', 'medal_up', 'soda', 'ear', 'always_sub',
    'prize', 'finder', 'repair', 'valve', 'sketch', 'three',
    'factory', 'behind', 'pencil', 'gallery', 'study', 'phone',
    'shutter', 'memory_hand', 'keys_open', 'choir', 'keys_restart', 'first_key',
    'rearrange', 'vowels', 'practice', 'lesson', 'binoculars', 'mom_waves',
    'through_lens', 'projection', 'home', 'sister', 'remote', 'on_wall',
    'duet', 'look_mom', 'matches', 'nine_cards', 'bookings', 'depot',
    'practice_lap', 'trade_card', 'trainers', 'wen_lap', 'grandma_cam', 'cross_names',
    'sore_knee', 'call_next', 'scooter', 'photo_pair', 'scissors', 'swap_heads',
    'meter_open', 'ten_seconds', 'score_test', 'violin_practice', 'aunts', 'sign',
    'lamp', 'parents_wave', 'fingers', 'sea', 'aunts_wave', 'curtain',
    'little_sound', 'quiet_score', 'violin_stage', 'uncle', 'high_score', 'audience_photo',
    'recording', 'watches', 'shelf', 'build', 'hours', 'trike',
    'collect', 'peel', 'change_column', 'school_only', 'load_test', 'winner',
    'small_bag', 'cup_rain', 'pick_box', 'measure_box', 'handle', 'boundary',
    'seconds', 'free_meal', 'magazine', 'noodle_stall', 'last_bus', 'schoolwork',
    'noodle_lift', 'remove_two', 'menu', 'whiteout', 'ask_mom', 'flag',
    'blouse', 'nowhere', 'draft', 'sentence', 'original', 'missing',
}
# next reel

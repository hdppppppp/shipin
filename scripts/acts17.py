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
    person(im,x,y,'girl',s,'stand','happy',t=.4)
    d=ImageDraw.Draw(im)
    d.polygon([(x-32*s,y-91*s),(x+32*s,y-91*s),(x+52*s,y-43*s),(x-50*s,y-43*s)],'#296656')
    for i in (-1,1):
        q=x+i*15*s
        d.rectangle((q-11*s,y-43*s,q+11*s,y),'#e3a52a')
        d.rectangle((q-12*s,y-43*s,q+12*s,y-38*s),'#ffce38')
        _dot(d,q+i*4*s,y-5*s,16*s,'#ffc943',8*s)
        d.line((q-13*s,y+1,q+13*s,y+1),'#734c32',max(1,round(3*s)))
        _stroke(d,[(x+i*44*s,y-92*s),(x+i*45*s,y-145*s)],'#328672',21*s)
        _stroke(d,[(x+i*44*s,y-150*s),(x+i*63*s,y-130*s),(x+i*51*s,y-(137+68*lift)*s)],'#277463',22*s)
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
        person(im,360,827,'me',1.86,'hold','happy',t=t,prop='book')
        for i in (-1,1):
            y=664+7*sin(t*3+i)+56*(1-_ease(u,.12+.1*i,.61+.1*i))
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
        start,end={'boots':(552,552),'slide_up':(552,358),'braids':(358,286),
                   'reveal':(286,89),'last_photo':(89,0)}[key]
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
            _place(im,_photo(3),360,558)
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
                    _place(im,_reflection(),360,522-265*a,.124+.52*a)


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
        q=_ease(u,.12,.92)
        f=q if key=='unpin' else 1-q
        person(im,360,867,'me' if key=='unpin' else 'mint',2.14,'stand','shy' if key=='unpin' else 'happy',t=t)
        y=608-70*sin(pi*f)
        x=360+445*f
        _bib(d,x,y,2.15,5*sin(pi*f))
        for i in (-1,1):
            a,b=x+73*i,y-61
            _stroke(d,[(711 if i>0 else 0,807),(a,b)],'#e1a073',33)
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
        person(im,348,y,'me',1.51,'raise','happy',t=t,action=a)
        # Follow the bent arm in an arc, not a vertical trophy slide.
        x=427+109*sin(pi*a)+32*a
        y-=1.51*(92+164*a)
        _stroke(d,[(411,569),(457+56*sin(pi*a),610-133*a),(x,y)],'#d99922',31)
        _medal(d,x+12*sin(t*4),y+76,.98)
        _dot(d,x,y,18,'#efad7b')
    elif key=='soda':
        _soda(d,360,608,2.38)
        for j in range(11):
            a=(t*1.37+j/11)%1
            _ring(d,365+round(43*a*sin(j)),390-173*a,2+round(6*a),PAPER,2)
    elif key=='ear':
        a=_ease(u,.09,.62)
        person(im,165,807,'me',1.,'hold','surprise',t=t,prop='bottle',badge=True)
        person(im,343,810,'mom',1.2,'point','angry',t=t,action=a)
        person(im,533-11*a,828,'mint',1.05,'stand','shy' if a>.61 else 'left',t=t)
        _bib(d,533-11*a,704,1.1)
        _stroke(d,[(404,576),(427,673-66*a),(414+62*a,679-72*a)],'#447b78',29)
        _dot(d,414+62*a,679-72*a,16,'#efb284')
    else:
        person(im,228,793,'me',1.31,'hold','shy',t=t,prop='bottle',badge=True,gaze=.7)
        person(im,474,793,'mint',1.11,'stand','shy',t=t,gaze=-.4)
        _bib(d,474,665,1.29,2*sin(t*2))
        _finder(d,360,602,505-42*_ease(u),479,PAPER)
        _text(d,360,347,'四年二班    第四棒',32,PAPER)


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
    d.pieslice((197,152,339,250),180,360,'#39536c')
    _stroke(d,[(200,198),(348,198)],'#35506b',14)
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
            person(im,525,860,'guard',1.13,'back',t=t,gaze=-.4)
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
        d.rectangle((297,690,439,820),'#99683c')
        person(im,375,841,'guard',1.13,'wave','happy',t=t,flip=True,phase=t*.93,action=_ease(u,.05,.48))
    elif key=='valve':
        _cover(im,(62,55,48),.67)
        _wheel(d,315,913,363)
        y=487-66*_ease(u)
        _stroke(d,[(321,529),(321,557)],INK,20)
        d.rectangle((311,y-60,333,y+19),'#ebbd68')
        d.rectangle((306,y-43,339,y-33),'#af7d3e')
        for j in range(5):
            d.line((311,y-22+j*6,332,y-25+j*6),'#875132',2)
        for i in (-1,1):
            _stroke(d,[(765,671+121*i),(462,y+96*i),(359,y+18*i)],'#c38362',83)
            _stroke(d,[(759,656+113*i),(463,y+92*i),(356,y+18*i)],'#e3a577',74)
        _dot(d,359,y+13,23,'#f0bf9a',21)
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
        _palm(d,360,y+38,1.57,1)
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
    person(im,360,840,'mom',1.61,'wave' if waving else 'stand','happy',phase=t*1.38,t=t)
    if not waving:
        y=543-111*_ease(t,0,.8)
        for i in (-1,1):
            _stroke(d,[(360+i*88,553),(360+i*96,632),(360+i*73,y+12)],'#447b78',38)
            _dot(d,360+i*73,y+12,19,'#efb284')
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
            _stroke(d,[(x-96,1138),(x,y+104),(x,y)],'#e6a979',42)
            _dot(d,x,y+163,92,'#e6a979',105)
            for i in (-1,1):
                _stroke(d,[(x+40*i,y+145),(x+54*i,y+28)],'#efb886',33)
        else:
            _keys(d,-26,827,19,41,4+(t*4)%10 if key=='keys_open' else 10-8*_ease(u,.35,.72))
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
            _mute(d,563,251)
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
            _stroke(d,[(668,991),(498,y+261),(447,y+119-72*_ease(u,.19,.48))],'#db966b',48)


def paint(im,shot,t,u):
    key=shot['opts']['cut']
    for function,keys in _SCENES:
        if key in keys:
            function(im,key,t,u)
            return
    raise ValueError('Unregistered campus insert '+key)


_SCENES = (
    (_garden, set(['album_start', 'frame_hold', 'count_heads', 'planter', 'seedling', 'camera_pick', 'focus_girl', 'step_back', 'take_picture', 'two_pots', 'book_pair', 'show_spade', 'ribbon', 'album_end', 'glass', 'enlarge', 'boots', 'slide_up', 'braids', 'reveal', 'last_photo'])),
    (_relay, set(['relay_open', 'bib_me', 'unpin', 'repin', 'too_big', 'baton', 'sprint', 'tape', 'horn', 'names', 'late_mom', 'medal_up', 'soda', 'ear', 'always_sub'])),
    (_picture, set(['prize', 'finder', 'repair', 'valve', 'sketch', 'three', 'factory', 'behind', 'pencil', 'gallery', 'study', 'phone', 'shutter', 'memory_hand'])),
    (_concert, set(['keys_open', 'choir', 'keys_restart', 'first_key', 'rearrange', 'vowels', 'practice', 'lesson', 'binoculars', 'mom_waves', 'through_lens', 'projection', 'home', 'sister', 'remote', 'on_wall', 'duet', 'look_mom', 'matches'])),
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
    'duet', 'look_mom', 'matches',
}
# next reel

"""35–36. A message nobody reads, and a child's drawing nobody sees."""
from functools import lru_cache
from math import cos, pi, sin, tau
from PIL import Image, ImageDraw, ImageFont
from puppets import CAST, person

PAPER='#ffefc9'
INK='#3c3035'
SEA='#326863'
RED='#ac4237'
BRASS='#d49c40'
SKIN='#eab78f'


def _ease(u,a=0.,b=1.):
    v=max(0.,min(1.,(u-a)/(b-a)))
    return v*v*(3.-2.*v)


def _dot(d,x,y,r,c,h=None):
    if h is None:h=r
    d.ellipse((x-r,y-h,x+r,y+h),c)


def _stroke(d,points,c,w):
    d.line(points,c,max(1,round(w)),joint='curve')
    for x,y in points:_dot(d,x,y,w*.5,c)


@lru_cache(40)
def _font(n,brush):
    if brush:return ImageFont.truetype('/usr/share/fonts/truetype/arphic/ukai.ttc',n)
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',n,index=2)


def _label(d,x,y,s,n,c=INK,brush=False):
    f=_font(round(n),brush)
    x1,y1,x2,y2=d.textbbox((0,0),s,font=f)
    d.text((round(x-(x1+x2)/2),round(y-(y1+y2)/2)),s,font=f,fill=c)


def _place(im,art,x,y,s=1,rotate=0):
    if s<=0:return
    if s!=1:art=art.resize((max(1,round(art.width*s)),max(1,round(art.height*s))),Image.Resampling.BICUBIC)
    if rotate:art=art.rotate(rotate,Image.Resampling.BICUBIC,expand=True)
    im.alpha_composite(art,(round(x-art.width/2),round(y-art.height/2)))


def _shade(im,level,c=(40,26,28)):
    im.alpha_composite(Image.new('RGBA',im.size,(*c,round(level*255))))


def _desk(d):
    for j in range(9):
        y=j*155-20
        d.rectangle((0,y,720,y+155),('#ac7449','#b68252','#b97a54')[j%3])
        d.rectangle((0,y,720,y+3),'#895939')
        for k in range(15):
            x=(71*j+109*k)%821-100
            d.line([(x+i*17,y+10+9*k+1.4*sin(i+k)) for i in range(14)],'#a56f4b',1)


def _rosette(d,x,y,s):
    for j in range(8):
        a=tau*j/8
        _dot(d,x+21*s*cos(a),y+21*s*sin(a),15*s,'#c63d31' if j%2 else '#dc5036')
    _dot(d,x,y,14*s,'#f5b547')


@lru_cache(8)
def _avatar(who):
    art=Image.new('RGBA',(74,74),'#88bbc0' if who=='dad' else '#d3bd94')
    person(art,37,187 if who in ('dad','mom','teacher','cook','guard','gran') else 153,who,
           .58,'stand','happy',t=.94)
    return art


def _message(panel,x,y,who,words):
    d=ImageDraw.Draw(panel)
    side=who=='dad'
    if side:
        panel.alpha_composite(_avatar(who),(x-64,y))
        d.rounded_rectangle((x-228,y+1,x-81,y+75),13,'#92c494')
        d.polygon([(x-82,y+21),(x-69,y+29),(x-83,y+41)],'#92c494')
        _label(d,x-154,y+36,words,38)
    else:
        panel.alpha_composite(_avatar(who),(x,y))
        d.rounded_rectangle((x+91,y+1,x+246,y+74),13,'#fff5da')
        d.polygon([(x+94,y+21),(x+80,y+30),(x+94,y+41)],'#fff5da')
        _label(d,x+169,y+37,words,36)


def _screen(im,key,t,u):
    # A separate clipped viewport lets the last conversation travel up
    # behind the phone bezel while the header and bottom button stay still.
    _shade(im,.45)
    d=ImageDraw.Draw(im)
    x,y=128,107
    d.rounded_rectangle((x-14,y-11,603,932),42,'#252631')
    d.rounded_rectangle((x-10,y-5,598,926),40,'#414140')
    d.rounded_rectangle((x-4,y+5,593,920),36,'#24252c')
    d.rounded_rectangle((314,135,406,143),4,'#595858')
    d.rectangle((142,172,576,866),'#dbdfcd')
    d.rectangle((142,172,576,268),'#326c68')
    _rosette(d,194,218,.89+.055*sin(4*t))
    _label(d,383,218,'四年二班家长群',34,PAPER)
    _dot(d,360,892,16,'#454c4c')
    panel=Image.new('RGBA',(434,511),'#dde3d6')
    f=ImageDraw.Draw(panel)
    if key in ('slow_reply','forty'):
        # The screen represents the lower end of a much longer thread.
        a=_ease(u,.04,.68)
        names=('teacher','mom','gran','guard','cook','boy','pink','girl')
        offset=153*a if key=='slow_reply' else 273*a
        for j in range(8):
            y=11+98*j-round(offset)
            if y<-80 or y>510:continue
            if key=='slow_reply' and j>=5:continue
            _message(panel,14,y,names[j],'收到')
        if key=='forty':
            f.rounded_rectangle((198,433,424,496),20,'#f4edcd')
            _label(f,311,464,'已有 40 人回复',25,RED)
        elif u>.49:
            _message(panel,414,round(405+105*(1-_ease(u,.43,.68))),'dad','收到')
    elif key in ('half_sent','first'):
        _label(f,217,58,'星期四   16:20',23,'#7b7d73')
        f.rounded_rectangle((18,110,411,216),13,'#fff2d5')
        _label(f,210,164,'明天召开表彰会。',35)
        if key=='first':
            _message(panel,414,round(257+54*(1-_ease(u,.05,.3))),'dad','收到')
            if u>.42:
                _message(panel,14,round(391+108*(1-_ease(u,.42,.72))),'mom','收到')
        else:
            _label(f,142,257,'老师正在输入',24,'#6e756f')
            for j in range(3):
                _dot(f,235+j*23,257+6*sin(t*5+j),5,'#6e756f')
    elif key in ('flower_icon','button'):
        f.rounded_rectangle((25,89,403,291),16,'#fff4da')
        _label(f,214,149,'温馨提示',40,SEA)
        _label(f,214,230,'请及时查看班级通知',32)
        for j in range(3):
            f.line((59,337+38*j,366-j*28,337+38*j),'#c0c8b6',6)
    else:
        shift=round(539*(1-_ease(u,.04,.86))) if key=='scroll' else 0
        for j in range(5):
            _message(panel,14,shift-116-j*98,('mom','gran','boy','cook','guard')[j],'收到')
        _label(f,218,39+shift,'星期四    16:20',24,'#6f7469')
        f.rounded_rectangle((15,76+shift,418,275+shift),12,'#fff5da')
        if key in ('when','what'):
            y=130+shift+86*(key=='what')
            f.rounded_rectangle((25,y-33,411,y+33),7,'#f6db8b')
            f.line((40,y+37,40+346*_ease(u,.13,.7),y+37),RED,3)
        _label(f,217,130+shift,'明天下午四点领奖',37)
        _label(f,217,216+shift,'请同学们穿白衬衫',37)
        k=shift
        if key in ('whose','got_it'):
            _message(panel,414,364+k,'dad','' if key=='whose' else '收到')
            if key=='whose':
                # Let the audience see Dad's smile before hearing the reply.
                for j in range(3):
                    _dot(f,236+24*j,400+4*sin(t*5-j),5,SEA)
            else:
                f.line((196,452,196+132*_ease(u,.1,.42),452),RED,4)
        elif key in ('scroll','what','when'):
            f.rounded_rectangle((178,362+k,417,450+k),12,'#d5dbcf')
    im.alpha_composite(panel,(142,268))
    down=(key=='button' and .39<u<.68) or (key=='half_sent' and u>.68)
    if key in ('scroll','when','what','whose','got_it'):
        d.rounded_rectangle((165,792,558,846),10,'#eef0db')
        d.line((196,808,196,832),SEA,3)
        _dot(d,521,819,15,'#c4d2c0')
        d.line((512,819,530,819),SEA,3)
        d.line((521,810,521,828),SEA,3)
    else:
        d.rounded_rectangle((252,789,467,852),15,'#327769' if not down else '#214b4a')
        _label(d,359,821,'收到',35,PAPER)
    if key in ('flower_icon','button','half_sent','scroll'):
        a=_ease(u,.04,.51)
        b=_ease(u,.61,.93)
        if key=='flower_icon':
            x=661-452*a+178*b
            y=703-461*a+175*b
        elif key=='scroll':
            x=502+217*b
            y=782-377*_ease(u,.02,.8)
        else:
            x=661-288*a+172*b
            y=899-76*a+81*b
        _stroke(d,[(773,1128),(621,894),(x,y)],'#ba7b60',68)
        _stroke(d,[(770,1117),(621,887),(x-1,y-5)],'#e7b791',56)
        _dot(d,x-3,y-8,19,'#f3c9a7',23)
        if key=='flower_icon' and .35<u<.72:
            r=47+45*_ease(u,.35,.72)
            d.ellipse((194-r,218-r,194+r,218+r),outline=PAPER,width=3)


def _phone(d,x,y,s,lit=True):
    d.rounded_rectangle((x-56*s,y-99*s,x+56*s,y+100*s),9*s,'#353337')
    d.rounded_rectangle((x-52*s,y-95*s,x+52*s,y+94*s),8*s,'#28272f')
    d.rectangle((x-47*s,y-78*s,x+47*s,y+78*s),'#b5d9d1' if lit else '#373743')
    _dot(d,x,y+88*s,4*s,'#6a6664')
    d.line((x-13*s,y-88*s,x+13*s,y-88*s),'#6e7276',max(1,round(2*s)))
    if lit:_rosette(d,x,y,.77*s)


def _factory(im,t,u):
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,720,1280),'#9da89b')
    for j in range(4):
        x=j*193-32
        d.rectangle((x,53,x+159,485),'#667e79')
        d.rectangle((x+8,62,x+150,472),'#9fc3c3')
        for k in range(4):
            for i in range(2):
                a=x+8+i*70
                y=66+100*k
                d.rectangle((a,y,a+70,y+99),outline='#688780',width=4)
        d.rectangle((x-26,493,x+179,518),'#63746b')
    for x in (121,615):
        d.line((x,0,x,185),'#475e59',6)
        _dot(d,x,185,21,'#ffdd9a')
        d.polygon([(x-63,179),(x-30,128),(x+30,128),(x+64,179)],'#336764')
    d.rectangle((235,98,492,196),SEA)
    _label(d,363,145,'装 配 车 间',35,PAPER)
    d.rectangle((0,508,720,1280),'#849187')
    for j in range(5):
        y=515+j*96
        d.line((0,y,720,y),'#758075',2)
    for x in (70,565):
        d.rounded_rectangle((x-70,347,x+103,714),17,'#567267')
        d.rectangle((x-61,354,x+93,412),'#284a48')
        for j in range(3):
            _dot(d,x-25+j*33,384,9,'#e1af59' if j==0 else '#9cc088')
        d.rectangle((x-36,450,x+54,499+41*sin(t*3+x)),'#374d4c')
    person(im,357,768,'dad',1.29,'hold','neutral',t=t,prop='book')
    d.rounded_rectangle((-34,655,752,830),34,'#3a4c48')
    for j in range(12):
        x=j*68-27
        _dot(d,x,729,30,'#62716e')
        for q in range(5):
            a=q*tau/5+t*2.27
            d.line((x,729,x+23*cos(a),729+23*sin(a)),'#819792',4)
    d.rectangle((0,677,720,696),'#b4baa8')
    for j in range(5):
        x=((j*221+t*91)%1105)-174
        d.rectangle((x,586,x+153,676),'#be8a59')
        d.rectangle((x+9,592,x+141,668),'#ce9d6d')
        d.rectangle((x+64,586,x+86,674),'#a87b51')
        d.rectangle((x+98,611,x+131,638),PAPER)


def _lockers(im,key,t,u):
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,720,1280),'#32494a')
    for j in range(3):
        x=j*291-76
        for r in range(3):
            y=r*543-292
            d.rectangle((x,y,x+278,y+531),'#638680')
            d.rectangle((x+9,y+9,x+268,y+520),outline='#4f6b69',width=3)
            d.rectangle((x+70,y+36,x+208,y+91),'#dddebf')
            _label(d,x+139,y+63,'0'+str(11+j+3*r),33)
            for k in range(4):
                d.rectangle((x+71,y+134+22*k,x+206,y+141+22*k),'#334e50')
            d.rectangle((x+216,y+260,x+247,y+348),'#435c5e')
    d.rectangle((214,251,494,783),'#8f9991')
    d.rectangle((223,261,486,767),'#263a3f')
    d.rectangle((234,282,473,721),'#18272d')
    d.polygon([(223,768),(234,721),(473,721),(486,768)],'#425856')
    closing=key=='lockdoor'
    v=_ease(u,.05,.45) if closing else 1.-_ease(u,.6,.99)
    x,y=357+361*(1.-v),581+273*(1.-v)
    _phone(d,x,y,1.34,not closing)
    if v<1:
        _stroke(d,[(744,950),(x+134,y+153),(x+54,y+83)],'#476680',51)
        _dot(d,x+67,y+81,31,'#dda274')
    # Rotate a steel door about its left edge. The far edge is projected
    # toward the lens and foreshortens rather than passing through the phone.
    f=1.-_ease(u,.47,.91) if closing else _ease(u,.08,.54)
    angle=f*2.18
    w=270*cos(angle)
    dy=18*sin(angle)
    a=218+w
    d.polygon([(218,254),(a,254-dy),(a,780+dy),(218,780)],'#72958c' if w>0 else '#4d706b')
    d.line((a,254-dy,a,780+dy),'#aac1ad',7)
    if w>4:
        for j in range(4):
            y=389+j*23
            d.line((218+.25*w,y,218+.75*w,y-dy*.6),'#324e4c',7)
        d.rectangle((218+.24*w,288,218+.76*w,347),'#e9e0bf')
        if w>75:_label(d,218+.5*w,317,'015',max(13,round(33*w/270)))
    for y in (341,644):
        d.rectangle((208,y,227,y+70),'#334d4d')
    a=218+.87*w
    _dot(d,a,549,22,'#374646')
    _dot(d,a,549,15,'#b3b5a0')
    theta=pi*.5*(_ease(u,.9,.99) if closing else 1.-_ease(u,.02,.16))
    d.line((a-10*cos(theta),549-10*sin(theta),a+10*cos(theta),549+10*sin(theta)),INK,5)
    if not closing:_shade(im,.12,(102,63,48))


def _traffic(im,key,t,u):
    d=ImageDraw.Draw(im)
    x,y=383,808
    person(im,x,y,'dad',1.17,'point','worry' if key=='four_days' else 'neutral',
           phase=t,t=t,action=_ease(u,.04,.38))
    d.polygon([(337,570),(351,560),(383,601),(411,560),(429,577),(436,681),(324,681)],'#db693e')
    for y0 in (621,656):
        d.line((330,y0,431,y0),'#f2e38f',12)
    a=_ease(u,.12,.5)
    _stroke(d,[(438,580),(479,673-83*a),(458+76*a,681-113*a)],'#476680',19)
    dx=458+76*a
    dy=681-113*a
    _stroke(d,[(dx,dy+19),(dx+15,dy-114)],'#5c4436',8)
    d.polygon([(dx+3,dy-31),(dx+15,dy-114),(dx+105,dy-63+8*sin(t*7))],RED)
    _dot(d,dx,dy,14,'#dda274')
    for j,who in enumerate(('girl','red','mint')):
        x=-63+436*u-103*j
        person(im,x,848-j*17,who,.92,'walk','happy',phase=t*1.43+.23*j,t=t)
    if key=='four_days':
        for j in range(4):
            x=151+j*141
            y=286+168*(1-_ease(u,.15*j,.15*j+.28))
            if u>.15*j:
                d.rectangle((x-53,y-54,x+53,y+52),PAPER)
                d.rectangle((x-53,y-54,x+53,y-29),RED)
                _label(d,x,y+6,'周'+'一二三四'[j],30,INK)
                if u>.15*j+.18:
                    d.line([(x+14,y+31),(x+26,y+43),(x+48,y+22)],RED,5)


def _classroom(im,key,t,u):
    d=ImageDraw.Draw(im)
    if key=='wrong_award':
        person(im,208,821,'teacher',1.21,'give','happy',t=t,action=_ease(u,.03,.42))
        person(im,486,821,'dad',1.21,'reach','shy',t=t,flip=True,action=_ease(u,.08,.44))
        x=245+111*_ease(u,.03,.42)+98*_ease(u,.51,.9)
        y=657-9*sin(pi*u)
        d.rectangle((x-104,y-65,x+104,y+63),'#f4d791')
        d.rectangle((x-99,y-60,x+99,y+58),outline=RED,width=3)
        _label(d,x,y-12,'奖  状',34,RED)
        _label(d,x,y+31,'模 范 家 长',18)
        for i in (-1,1):
            _dot(d,x+i*97,y-37,13,'#dfa57c')
    elif key in ('drawer','charge'):
        _desk(d)
        if key=='drawer':
            y=243-111*(1-_ease(u,.03,.62))
            d.rectangle((79,y,643,y+474),'#633b29')
            d.rectangle((95,y+25,624,y+441),'#845537')
            for j in range(4):
                d.rectangle((123+42*j,y+34+j*43,361+33*j,y+243+j*57),(SEA,RED,'#49566a',PAPER)[j])
            _phone(d,401,y+225,1.44,False)
            d.rectangle((53,0,674,288),'#bd885a')
            d.rectangle((66,y+397,655,y+490),'#855736')
            d.rounded_rectangle((274,y+423,441,y+454),13,INK)
        else:
            _phone(d,361,501,2.11,False)
            _stroke(d,[(361,701),(361,846),(471,903),(831,1233)],PAPER,16)
            d.rectangle((292,466,424,529),outline='#e6d8ae',width=4)
            d.rectangle((427,484,436,512),'#e6d8ae')
            d.rectangle((300,475,307+100*_ease(u,.14,.86),520),RED if u<.32 else '#83b27d')
            _shade(im,.25,(44,39,60))
    elif key=='teach':
        person(im,216,844,'dad',1.37,'point','happy',t=t,action=_ease(u,.12,.53))
        person(im,474,844,'gran',1.23,'hold','shy',t=t,prop='bottle')
        _phone(d,461,651,.66)
        _dot(d,423,661,16,'#e5b48b')
        _dot(d,498,661,16,'#e5b48b')
    elif key=='parents':
        d.rectangle((0,0,720,1280),'#6e4536')
        for j in range(3):
            y=382+j*238
            d.rectangle((0,y-135,720,y+108),'#9f5446')
            for k,who in enumerate(('dad','mom','gran','guard','teacher') if j%2 else ('cook','guard','gran','mom','dad')):
                person(im,70+k*145,y+63,who,.85,'clap','happy',t=t+j*.17,phase=1.43*t+.19*k+.2*j)
            d.rectangle((0,y-15,720,y+35),'#753a33')
            d.line((0,y-14,720,y-14),'#cc9656',8)
    elif key=='uniforms':
        for j,who in enumerate(('boy','red','me','mint','pink')):
            x=87+138*j
            y=739+43*(j%2)
            s=1.13
            person(im,x,y,who,s,'stand','shy' if who=='me' else 'happy',t=t+.38*j,gaze=-.84 if who=='me' else .22)
            # White shirts contrast with the protagonist's ochre overalls.
            if who!='me':
                d.polygon([(x-44,y-194),(x+44,y-194),(x+42,y-100),(x-42,y-100)],'#fff6dd')
                for i in (-1,1):
                    _stroke(d,[(x+42*i,y-180),(x+52*i,y-113)],'#fff5df',23)
                    _dot(d,x+52*i,y-95,12,CAST[who][0])
                d.polygon([(x-27,y-192),(x+29,y-192),(x,y-159)],'#d6c8ad')
                for a in (139,120):_dot(d,x,y-a,3,'#a59f8a')
        y=337+29*_ease(u,.18,.89)
        d.polygon([(335,y),(386,y),(359,y+27)],RED)


# 36. The crooked sun, incomplete pot and back-to-front character are
# physically the same strokes on the practice sheets and inside the case.
def _chalk(d,a,b,c,w,seed=0,jitter=1.4):
    x,y=a
    dx,dy=b[0]-x,b[1]-y
    n=max(2,round((dx*dx+dy*dy)**.5/6))
    path=[(x+i*dx/n+jitter*sin(i*1.26+seed)*sin(pi*i/n),
           y+i*dy/n+jitter*cos(i*.97+seed*2)*sin(pi*i/n)) for i in range(n+1)]
    d.line(path,c,w,joint='curve')
    if w>3:
        for j in range(2,n,5):
            _dot(d,path[j][0],path[j][1],.72,'#f3daac')


def _backward(d,x,y,s):
    # Deliberately hand-drawn "阳" with 日 on the left.
    def stroke(*coords):
        for a,b in zip(coords,coords[1:]):
            _chalk(d,(x+a[0]*s,y+a[1]*s),(x+b[0]*s,y+b[1]*s),'#5f5649',max(2,round(3.5*s)),3,.53*s)
    stroke((0,3),(2,35),(18,34),(17,3),(0,3))
    stroke((0,17),(17,16))
    stroke((24,0),(25,39))
    stroke((24,1),(37,1),(30,15),(39,23),(37,33),(30,31))


def _vest(d,x,y,s,t,ink=False):
    # The vest itself catches the breeze. No figurative imagery on the line.
    a=(.58+.42*sin(4.8*t))*s
    def pt(dx,dy):
        return (x+s*dx+(dy/145)**2*42*a,y+s*dy+7*a*sin(.041*dx+4*t)*dy/145)
    border=[(-65,135),(-41,53),(-31,36),(-38,0),(-16,0),(-9,26),(4,29),
            (15,20),(18,0),(40,0),(37,26),(36,43),(47,54),(66,101),(69,138)]
    border+=[(61-i*10,135+5*sin(.7*i+t*3)) for i in range(13)]
    d.polygon([pt(*p) for p in border],'#377e9b')
    if ink:
        for j,p in enumerate(border):
            _chalk(d,pt(*border[j-1]),pt(*p),'#376b82',max(1,round(s*3)),j)
    for j in range(3):
        y0=69+j*20
        stripe=[pt(-39+8*k,y0+3*sin(.6*k+t*2)) for k in range(11)]
        d.line(stripe,'#d4e2c9',max(1,round(5*s)))
    for sign in (-1,1):
        a0,b0=pt(29*sign,-5)
        _stroke(d,[(a0,b0-8*s),(a0+3*s*sign,b0+14*s)],'#a96d3d',8*s)


def _laundry(d,x,y,s,t,ink=False):
    # A sagging clothesline and three garments, all fixed at their clips.
    line=[(x+j*s*13,y+s*(12-12*(j/17)**2)) for j in range(-17,18)]
    d.line(line,'#574843',max(2,round(4*s)))
    for j in (-1,1):
        a,b=x+j*141*s,y+6*s
        k=(9+4*sin(t*4+j))*s
        if j<0:
            shape=[(-34,0),(35,0),(37,110),(11,110),(0,46),(-8,110),(-31,110)]
            c='#6a8c72'
        else:
            shape=[(-19,0),(-11,6),(9,6),(19,0),(55,28),(40,47),(32,36),(34,98),(-31,98),(-31,36),(-42,47),(-58,30)]
            c='#c45f4c'
        d.polygon([(a+h*s+k*v/100,b+v*s) for h,v in shape],c)
        for sign in (-1,1):
            xp=a+sign*(21 if j<0 else 13)*s
            _stroke(d,[(xp,b-9*s),(xp+2*s,b+11*s)],'#a07346',6*s)
    _vest(d,x,y+12*s,s,t,ink)


def _sun(d,x,y,s,flat):
    points=[]
    for j in range(48):
        a=tau*j/48
        r=s*(33+(4*sin(5*a)+1.7*cos(15*a) if flat else 0))
        points.append((x+r*cos(a),y+r*sin(a)*(.56 if flat else 1)))
    d.polygon(points,'#f3b943')
    d.line(points+[points[0]],'#da7142',max(2,round(3*s)))
    for j in range(10):
        a=tau*j/10
        f=.55 if flat else 1
        _chalk(d,(x+40*s*cos(a),y+40*s*f*sin(a)),
               (x+(52+5*cos(3*j))*s*cos(a),y+(55+4*sin(j))*s*f*sin(a)),
               '#dc7d40',max(1,round(s*4)),j,1.37 if flat else .2)


def _sunflower(d,x,y,s,year,t=0):
    # Rounded wax petals are drawn from centre to tip. The second year's
    # flower is imperfect but still circles a mechanically perfect centre.
    for i in range(12):
        a=i*tau/12
        l=42 if year==1 else 39+10*cos(i*2.63+x)+5*sin(i*3.58)
        p1=(x+17*s*cos(a),y+17*s*sin(a))
        p2=(x+l*s*cos(a),y+l*s*sin(a))
        _stroke(d,[p1,p2],'#d9892f',18*s)
        _stroke(d,[p1,p2],'#e9b744',14*s)
    _dot(d,x,y,22*s,'#9e4e2e')
    for j in range(12):
        f=tau*j/12
        _dot(d,x+14*s*cos(f),y+14*s*sin(f),2.5*s,'#e9a248')


def _pot(d,x,y,s,gap=False):
    def p(a,b):return x+a*s,y+b*s
    outline=[p(-43,-68),p(45,-68),p(33,0),p(-29,0)]
    d.polygon(outline,'#cf7651')
    for j in range(10):
        a=p(-33+7*j,-59)
        b=p(-23+5*j,-4)
        _chalk(d,a,b,'#da8860',max(1,round(4*s)),j)
    for j in (0,1,3):
        _chalk(d,outline[j],outline[(j+1)%4],'#914931',max(2,round(4*s)),j)
    if gap:
        d.polygon([p(-4,3),p(1,-12),p(24,-10),p(28,3)],'#ffefc9')
        _chalk(d,p(-28,0),p(-5,0),'#914931',max(2,round(4*s)))
    else:_chalk(d,p(-29,0),p(33,0),'#914931',max(2,round(4*s)))
    _stroke(d,[p(-44,-68),p(46,-68)],'#b95939',15*s)


@lru_cache(4)
def _drawing(year):
    pic=Image.new('RGBA',(550,522),PAPER)
    d=ImageDraw.Draw(pic)
    jitter=1.5 if year in (0,3) else .23
    for j in range(34):
        y=85+j*5
        _chalk(d,(37+4*sin(j),y),(515+4*cos(5*j),y+3*sin(2*j)),'#c4ddd0',3,j,jitter)
    if year==3:
        _label(d,216,48,'我家',38,'#514b3d',True)
        _backward(d,263,26,1.07)
        _label(d,330,47,'台',40,'#514b3d',True)
    else:_label(d,275,45,'我家阳台',39,'#514b3d',True)
    _sun(d,424,146,.93,year in (0,3))
    for j in range(7):
        x=57+j*71
        _chalk(d,(x,283),(x+4*sin(j*1.16),464),'#658696',6,j,jitter)
    for y in (283,464):
        _chalk(d,(35,y),(515,y-3),'#658696',8,5,jitter)
    if year==0:
        _laundry(d,270,194,.96,.42,True)
    else:
        for j in range(5):
            x=78+97*j
            y=247+44*sin(2*j+1)
            _chalk(d,(x+8,y),(x,373),'#638445',7,j,jitter)
            for k in (-1,1):
                _stroke(d,[(x,337),(x+k*31,318+k*11)],'#789b52',13)
            _sunflower(d,x+8,y,.85,year)
            _pot(d,x,428,.91,year==3 and j==2)
    _label(d,418,490,'林小满',24,'#42637a',True)
    return pic


def _pencil(d,x,y,angle,top):
    # Draw the wrist after the tip; changing the grip angle keeps the
    # point in registration with each new stroke on the page.
    def p(a,b):
        return x+a*cos(angle)-b*sin(angle),y+a*sin(angle)+b*cos(angle)
    _stroke(d,[p(27,0),p(234,0)],top,21)
    _stroke(d,[p(34,-5),p(220,-5)],'#f3ba69',4)
    d.polygon([p(0,0),p(28,-11),p(28,11)],'#e9c58e')
    _stroke(d,[p(0,0),p(8,0)],INK,5)
    _stroke(d,[p(220,0),p(237,0)],'#a54b3e',22)
    _stroke(d,[p(62,1),p(116,65),p(193,128)],SKIN,67)
    _stroke(d,[p(62,0),p(93,-12)],'#efbf92',27)
    _dot(d,*p(65,4),12,'#f3ca9c')
    _stroke(d,[p(175,117),p(462,273)],top,90)


def _mounted(d,x,y,s):
    w,h=287*s,274*s
    d.rectangle((x-w+10,y-h+13,x+w+10,y+h+13),'#8f6547')
    d.rectangle((x-w,y-h,x+w,y+h),'#6b4535')
    d.rectangle((x-w+7,y-h+7,x+w-7,y+h-7),'#d4aa72')


def _glass(im,y,t):
    layer=Image.new('RGBA',(550,522))
    d=ImageDraw.Draw(layer)
    for x,w in ((-15,36),(91,8),(494,61)):
        dx=9*sin(.65*t)
        d.polygon([(x+dx,0),(x+w+dx,0),(x+w-91+dx,522),(x-91+dx,522)],(255,255,239,70))
    _place(im,layer,360,y)


def _artbook(im,key,t,u):
    d=ImageDraw.Draw(im)
    if key in ('summer','pair','child_draws','mother_copies'):
        _desk(d)
        if key=='summer':
            for j in range(4):
                a=1-_ease(u,.115*j,.46+.115*j)
                x=274+48*j+(-1)**j*654*a
                _place(im,_drawing((1,2,0,3)[j]),x,496+34*j,.84,(j-2)*9+62*a)
            _pencil(d,306+55*sin(t*4),592+67*cos(t*3.1),-.43,SEA)
        else:
            for j in (0,1):
                s=.58-.115*j
                x=198+333*j
                y=487+32*j+(1-_ease(u,.18*j,.33+.18*j))*133*(key=='pair')
                d.rounded_rectangle((x-289*s,y-348*s,x+289*s,y+348*s),9,'#654632')
                d.rounded_rectangle((x-292*s,y-355*s,x+287*s,y+344*s),9,('#995046',SEA)[j])
                d.rectangle((x-275*s,y-329*s,x+269*s,y+322*s),PAPER)
                if key=='pair':
                    _label(d,x,y,'画  册',33-5*j,INK,True)
                else:
                    v=_ease(u,.03,.92)
                    filled=int(522*(1. if j==0 and key=='mother_copies' else v if (j==0)==(key=='child_draws') else 0.))
                    if filled:
                        art=_drawing(3).crop((0,0,550,filled))
                        _place(im,art,x,y-(522-filled)*s/2,s)
                for k in range(9):
                    a=x-239*s+k*59*s
                    _stroke(d,[(a,y-373*s),(a,y-302*s)],'#6c7062',6*s)
            if key!='pair':
                j=int(key=='mother_copies')
                v=_ease(u,.03,.92)
                s=.58-.115*j
                x=198+333*j+189*s*sin(t*7)
                y=487+32*j+522*(v-.5)*s
                _pencil(d,x,y,.39+.09*cos(t*3),SEA if j else '#cb873d')
            if key=='mother_copies':_shade(im,.11,(88,49,33))
    elif key=='lamplight':
        _shade(im,.44,(18,24,41))
        cone=Image.new('RGBA',im.size)
        ImageDraw.Draw(cone).polygon([(152,421),(215,421),(580,840),(64,836)],(255,217,128,62))
        im.alpha_composite(cone)
        person(im,408,845,'mom',1.22,'write','worry',phase=.84*t,t=t,seated=True)
        d.rectangle((85,676,648,888),'#875935')
        d.polygon([(84,652),(647,652),(688,772),(40,772)],'#be864e')
        _stroke(d,[(106,688),(68,499),(146,392)],SEA,13)
        _dot(d,105,688,55,SEA,12)
        _dot(d,179,423,25,'#ffe08e')
        d.polygon([(115,425),(131,378),(193,365),(243,418)],'#df9f42')
        _place(im,_drawing(3).resize((158,98)),276,710,1,3)
        _place(im,_drawing(3).resize((121,94)),473,713,1,-4)
        a=450+29*sin(t*7)
        b=697+17*cos(t*4)
        _stroke(d,[(a,b),(a+45,b-51)],'#dd9c3c',7)
        _stroke(d,[(481,607),(495,642),(a+17,b-16)],'#437b73',28)
        _dot(d,a+17,b-16,16,'#eab07d')
    elif key=='laundry':
        # High, windward balcony. Do not leave the apartment lobby behind
        # the garments. Distant rooftops and branches move in parallax.
        d.rectangle((0,0,720,1280),'#d7b888')
        d.rectangle((65,141,663,862),'#b4d6d5')
        _dot(d,545,243,48,'#f9d575')
        for j in range(2):
            x=179+192*j+23* u
            y=229+42*j
            for a,b,r in ((-42,0,25),(-14,-9,32),(18,-2,29),(47,6,19)):
                _dot(d,x+a,y+b,r,'#f9ebcb')
            d.rectangle((x-61,y+7,x+62,y+18),'#f9ebcb')
        for j in range(5):
            x=70+118*j
            y=634+48*sin(j*4)
            d.rectangle((x,y,x+118,864),('#8eaba6','#98b8b6')[j%2])
            d.rectangle((x,y,x+118,y+10),'#709894')
            for k in range(3):
                for m in range(3):
                    d.rectangle((x+19+33*k,y+31+39*m,x+35+33*k,y+55+39*m),'#6e8c89')
        for i in (-1,1):
            x=360+294*i
            d.rectangle((x-46,111,x+47,815),'#e4c698')
        d.rectangle((101,179,613,848),outline='#b7875d',width=4)
        d.rectangle((62,144,664,881),outline='#935c39',width=19)
        d.rectangle((34,858,690,929),'#946043')
        d.rectangle((34,859,690,884),'#e9cf9d')
        for x in range(93,654,94):
            d.line((x,566,x,855),'#4b7977',14)
        d.line((68,569,659,569),'#396963',21)
        d.line((68,854,659,854),'#396963',21)
        _laundry(d,363,332,1.35,t)
    elif key=='sail':
        _desk(d)
        d.rectangle((69,216,655,816),PAPER)
        for j in range(32):
            _chalk(d,(94,269+j*13),(621,278+j*13),'#c9dacc',5,j)
        d.line((101,333,363,365,608,345),INK,5)
        _vest(d,352,364,2.13,t,True)
        for j in range(3):
            a=104+316*((.39*t+.28*j)%1)
            y=451+j*59
            _chalk(d,(a,y),(a+85,y-3),'#f8efd1',6,j,2)
    elif key in ('balcony','flowers','uneven'):
        _desk(d)
        d.rectangle((93,237,644,759),'#774831')
        if key=='flowers':
            _place(im,_drawing(0),360,489)
            w=round(550*_ease(u,.07,.87))
            if w:
                im.alpha_composite(_drawing(1).crop((0,0,w,522)),(85,228))
            if w<548:_pencil(d,85+w,493+51*sin(t*5),-.6,SEA)
        elif key=='balcony':
            _place(im,_drawing(0),359,489,1,2)
            _pencil(d,214+283*_ease(u,.05,.85),713+18*sin(4*t),-.32,'#b06c43')
        else:
            _place(im,_drawing(2),360,489)
            _pencil(d,271+40*cos(t*6),436+37*sin(t*6),-.55,SEA)
    elif key in ('petals','circle','flat','gap','backwards','title_detail'):
        _desk(d)
        d.rectangle((85,228,635,752),PAPER)
        if key=='petals':
            _sunflower(d,354,486,3.9,1)
            a=tau*_ease(u,.05,.85)
            _stroke(d,[(354,486),(354+210*cos(a),486+210*sin(a))],'#bd5738',4)
            d.ellipse((157,289,551,683),outline=RED,width=3)
        elif key in ('circle','flat'):
            _sun(d,357,478,4.25,key=='flat')
            d.arc((191,312,523,644),0,359*_ease(u,.07,.84),RED,4)
        elif key=='gap':
            _stroke(d,[(360,277),(376,411)],'#668145',21)
            _pot(d,353,638,3.36,True)
            f=_ease(u,.11,.71)
            d.arc((288,570,481,701),11,12+345*f,RED,6)
        else:
            _label(d,210,456,'我家',73,'#514b3d',True)
            _backward(d,304,405,2.49)
            _label(d,492,455,'台',85,'#514b3d',True)
            if key=='backwards':
                d.arc((350,376,420,540),7,8+345*_ease(u,.05,.63),RED,5)
            else:d.line((134,552,134+411*_ease(u,.07,.83),552),RED,5)
    else:
        y=419 if key in ('children','tiptoe') else 493
        _mounted(d,360,y,1.)
        _place(im,_drawing(3),360,y)
        if key=='remember':
            # Briefly recall the original vest as a reflection. It never
            # becomes part of the accepted drawing inside the glass.
            reflection=Image.new('RGBA',(550,522))
            f=ImageDraw.Draw(reflection)
            _laundry(f,273,165,1.03,t,True)
            mask=reflection.getchannel('A')
            a=.54*_ease(u,.04,.36)*(1-_ease(u,.61,.97))
            reflection.putalpha(mask.point(lambda v:round(v*a)))
            _place(im,reflection,360,y)
        _glass(im,y,t)
        if key=='children':
            for j,who in enumerate(('pink','white','mint','red')):
                person(im,107+j*130,807+26*(j%2),who,.84,'back',t=t+j*.11,gaze=sin(t*2+j))
            person(im,591,843,'teacher',1.08,'point','happy',t=t,flip=True,action=_ease(u,.1,.6),voice=.52+.39*sin(12*t))
        elif key=='tiptoe':
            a=_ease(u,.12,.72)
            _dot(d,357,876,93,'#856751',13)
            person(im,355-101*a,869-31*a,'me',1.16,'back',t=t,gaze=.94)
            for j in (-1,1):
                x=355-101*a+j*16
                _stroke(d,[(x,864-29*a),(x+3,864)],'#a64533',17)
        elif key=='empty_line':
            _shade(im,.07*_ease(u,.08,.72))


_MESSAGES={
    'slow_reply','forty','flower_icon','button','half_sent','first',
    'scroll','when','what','whose','got_it'
}

CUTS={
    'wrong_award','slow_reply','traffic','factory','lockdoor','unlock','forty','four_days',
    'drawer','charge','teach','flower_icon','button','half_sent','first','parents',
    'uniforms','scroll','when','what','whose','got_it',
    'summer','balcony','laundry','sail','flowers','petals','uneven','circle',
    'pair','child_draws','mother_copies','lamplight','showcase','flat','gap',
    'title_detail','backwards','children','tiptoe','remember','empty_line',
}


def paint(im,shot,t,u):
    key=shot['opts']['cut']
    if key in _MESSAGES:_screen(im,key,t,u)
    elif key=='factory':_factory(im,t,u)
    elif key in ('lockdoor','unlock'):_lockers(im,key,t,u)
    elif key in ('traffic','four_days'):_traffic(im,key,t,u)
    elif key in ('wrong_award','drawer','charge','teach','parents','uniforms'):_classroom(im,key,t,u)
    elif key in CUTS:_artbook(im,key,t,u)
    else:raise ValueError('Unknown family insert '+key)


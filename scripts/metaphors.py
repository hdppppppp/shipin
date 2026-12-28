"""Three visual rhymes. Coordinates are in the unprojected paper stage."""
from math import sin, cos, pi, tau
from PIL import Image, ImageDraw


def _ease(u):
    v = min(1., max(0., u))
    return v*v*(3-2*v)


def _oval(d,x,y,a,b,fill):
    d.ellipse((x-a,y-b,x+a,y+b),fill)


# An empty setting leaves its ring on the counter. Keep the last plate
# just off centre, directly beneath the child holding the microphone.
_FOOD = {
    '头一天中午，有十二个人排队领饭。': (0,12),
    '第二天，领饭的剩了七个。': (12,7),
    '第三天，剩了三个。': (7,3),
    '一个星期以后，只剩下一个一年级的小男孩。': (3,1),
}
_SEATS = (8,3,9,1,5,6,10,0,7,4,2,11)


def _counter(im,before,after,t,u):
    # Two shallow rows of enamel trays. Each departure peels a setting
    # towards the camera rather than shrinking the remaining servings.
    d=ImageDraw.Draw(im)
    d.polygon([(14,778),(702,778),(791,911),(-74,911)],'#684a36')
    d.polygon([(15,784),(703,784),(780,909),(-60,909)],'#c18b54')
    d.line((0,846,720,846),'#a5734b',3)
    d.rectangle((0,909,720,925),'#70472f')
    d.rectangle((0,909,720,913),'#e2b679')
    for j in range(12):
        row,col=divmod(j,6)
        x=360+(col-2.5)*(102+8*row)
        y=814+62*row
        _oval(d,x,y,39,18,'#ab784a')
        _oval(d,x,y,35,15,'#c18b54')
    for index,j in enumerate(_SEATS):
        if index>=max(before,after):
            continue
        row,col=divmod(j,6)
        x=360+(col-2.5)*(102+8*row)
        y=814+62*row
        if not before:
            v=1-_ease((u-.03-.042*j)/.20)
        elif index>=after:
            v=_ease((u-.09-.43*(before-index-1)/max(1,before-after-1))/.27)
        else:
            v=0
        if v>=1:
            continue
        # Tuck each tray into a slot in the worktop. The clipped edge
        # keeps the second row and the captions clear.
        tray=Image.new('RGBA',(100,62))
        f=ImageDraw.Draw(tray)
        f.rounded_rectangle((6,14,97,58),11,(64,41,25,110))
        f.rounded_rectangle((4,8,94,54),10,'#526e6e')
        f.rounded_rectangle((4,6,94,51),10,'#d9dfd4',outline='#fff3d1',width=2)
        f.rounded_rectangle((10,11,48,46),8,'#92a9a0')
        for a,b in ((20,28),(30,20),(37,29),(26,33)):
            _oval(f,a,b,9,8,'#ffefca')
        for a,b in ((18,28),(29,20),(36,27),(28,34)):
            f.line((a,b,a+3,b+1),'#cfbd92',2)
        f.rounded_rectangle((52,11,89,27),5,'#9caa8f')
        for k in range(5):
            _oval(f,59+k*6,19+2*sin(k*2),5,5,('#527447','#78a44f','#db8144')[k%3])
        f.rounded_rectangle((52,30,89,46),5,'#a5afa4')
        f.line((70,38,84,37),'#ffefd4',4)
        _oval(f,64,38,10,7,'#ad5425')
        _oval(f,63,36,8,4,'#de8e37')
        dy=round(v*59)
        im.alpha_composite(tray.crop((0,0,100,62-dy)),(round(x)-50,round(y)-32+dy))
        if v==0 and index in (0,1,3,5):
            h=(t*.69+j*.17)%1
            if .03<h<.92:
                d.line([(x-17+3*sin(k*.58+tau*h),y-9-14*h-2*k)
                        for k in range(9)],'#f6e4b7',max(1,round(3*sin(h*pi))))


_COVERS=('#446e75','#9d5341','#588870','#b9863f','#505d75')


def _homework(im,u):
    d=ImageDraw.Draw(im)
    for side in (-1,1):
        x0=360+side*188
        if u>.23:_oval(d,x0-side*17,653,69,7,'#805a3a')
        for j in range(13):
            q=(u-.017*(2*j+(side==1)))/.26
            if q<=0:
                break
            v=min(q,1)
            a=min(1,max(0,(q-1)*2.9))
            # Accelerate under gravity, rebound once and settle. Books
            # left by different children are slightly out of alignment.
            x=x0+7*sin(j*5+side)-side*17*v+side*56*(1-v)
            y=651-26*j-(750-26*j)*(1-v*v)-9*sin(pi*a)
            w=64+6*sin(j*3.7)
            tilt=side*(1-v)*21+1.8*sin(j*13)
            c=_COVERS[(j+side)%len(_COVERS)]
            d.polygon([(x-w,y+tilt),(x+w,y-tilt),(x+w,y-tilt-26),
                       (x-w,y+tilt-26)],c)
            d.polygon([(x-w+7,y+tilt-4),(x+w-5,y-tilt-4),(x+w-5,y-tilt-22),
                       (x-w+7,y+tilt-22)],'#f6e6c4')
            d.line((x-w+10,y+tilt-10,x+w-7,y-tilt-10),'#cabb98',2)
            d.polygon([(x-w,y+tilt-26),(x-w+14,y+tilt-41),
                       (x+w-13,y-tilt-41),(x+w,y-tilt-26)],c)
            d.line((x-25,y-33,x+8,y-34),'#efddb3',5)


def _planes(im,u):
    d=ImageDraw.Draw(im)
    for j in range(5):
        f=(u-.066*j)/.69
        if not 0<f<1:
            continue
        x=-98+960*f
        y=344+16*j+53*sin(5*f+.8*j)-205*f
        k=.68+.12*(j%3)
        a=.27*cos(5*f+.8*j)-.26
        def pt(dx,dy):
            return (x+k*(dx*cos(a)-dy*sin(a)),y+k*(dx*sin(a)+dy*cos(a)))
        tip=pt(80,0)
        d.polygon([pt(-65,-30),tip,pt(-18,2)],'#fff4d4')
        d.polygon([pt(-18,2),tip,pt(-31,36)],_COVERS[j])
        d.polygon([pt(-62,21),tip,pt(-21,8)],'#ebd6a7')
        d.line([pt(-34,16),tip],'#fff3ce',2)


def _punch(d,x,y,size,tint='#2c4840'):
    _oval(d,x,y+2,size+2,size+2,'#fff0bc')
    _oval(d,x,y-1,size+1,size+1,'#875334')
    _oval(d,x,y+1,size,size,tint)
    w=.51*size
    d.line((x-w,y-w,x+w,y+w),'#ee9a7b',3)
    d.line((x-w,y+w,x+w,y-w),'#ee9a7b',3)


def _fare(im,u):
    # Two chalk marks break loose from the blackboard. They land in
    # the corresponding places on a strip of lake-park tickets.
    d=ImageDraw.Draw(im)
    y=789+98*(1-_ease(u/.23))
    d.rounded_rectangle((113,y-54,616,y+62),9,'#785133')
    d.rounded_rectangle((108,y-63,611,y+53),9,'#f4d79d')
    d.rounded_rectangle((114,y-57,605,y+47),6,outline='#ac543c',width=3)
    for k in range(7):
        d.line((258,y-50+14*k,258,y-44+14*k),'#b47742',2)
    # A little sailboat recalls the park in the spring outing scene.
    _oval(d,165,y-29,13,13,'#c66239')
    d.polygon([(189,y-45),(189,y-2),(146,y-2)],'#47797b')
    d.polygon([(194,y-37),(224,y-2),(194,y-2)],'#b2513b')
    d.polygon([(139,y+4),(233,y+4),(219,y+17),(156,y+17)],'#704a35')
    d.line([(138+3*i,y+25+2*sin(i*.55)) for i in range(33)],'#517678',3)
    for j in range(14):
        r,c=divmod(j,7)
        x,yy=289+48*c,y-27+44*r
        if j<12:
            _punch(d,x,yy,14)
            continue
        f=_ease((u-(.37 if j==12 else .74))/.21)
        if not f:
            _oval(d,x,yy,14,14,'#e2b77a')
            continue
        if f==1:
            _punch(d,x,yy,14)
            continue
        px=(480 if j==12 else 540)*(1-f)+x*f
        py=644*(1-f)+yy*f-27*sin(pi*f)
        _punch(d,px,py,19-5*f)


def metaphors(im,shot,t,u):
    """Add a recurring prop only on its own story beats."""
    text=shot['text'].replace('*','').replace('/','')
    if text in _FOOD:
        _counter(im,*_FOOD[text],t,u)
    elif text=='小安连教室门都出不去。':
        _homework(im,u)
    elif text=='那是我第一次见他，笑得那么开心。':
        _planes(im,u)
    elif text=='我们离春游就远了一步。':
        _fare(im,u)
    elif text in ('下个月的文明班级，可以去游乐园。','那五块钱，还算不算数？'):
        radius=21*_ease((u-.40)/.13)
        if radius>1:
            _punch(ImageDraw.Draw(im),146,470,radius)

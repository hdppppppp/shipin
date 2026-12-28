"""33 · 家长席. The last two people in the building."""
from functools import lru_cache
from math import sin,cos,pi,tau
from PIL import Image,ImageDraw,ImageFont
from sets import background
from puppets import person,chair,desk

CUTS={
    'divide','alone','entry','pencils','nothing','scrub','seat','close_door',
    'first_line','ajar','gloves','rising','sink','second_line','rushing','spill',
    'pat','late_clock','small_mop','two_rows',
}
PAPER='#fff1d3'
INK='#433231'
VERM='#b74733'
TEAL='#396a65'
NAVY='#314961'
HONEY='#efb94e'
SKIN='#f1b080'

def go(u,a=0,b=1):
    v=max(0,min(1,(u-a)/(b-a)))
    return v*v*(3-2*v)

def dot(d,x,y,w,c,h=None):
    if h is None:h=w
    d.ellipse((x-w,y-h,x+w,y+h),c)

def block(d,x,y,w,h,c,r=0):
    if r:d.rounded_rectangle((x,y,x+w,y+h),r,c)
    else:d.rectangle((x,y,x+w,y+h),c)

@lru_cache(maxsize=48)
def font(s):
    return ImageFont.truetype('/usr/share/fonts/truetype/arphic/ukai.ttc',s)

def text(d,x,y,words,s=39,c=INK):
    f=font(s)
    l,a,r,b=d.textbbox((0,0),words,font=f)
    d.text((round(x-(l+r)/2),round(y-(a+b)/2)),words,c,font=f)

def bloom(d,x,y,r):
    for i in range(5):
        a=tau*i/5
        dot(d,x+.63*r*cos(a),y+.63*r*sin(a),r*.48,VERM)
    dot(d,x,y,r*.37,'#f9ce6a')

def table(im):
    im.paste(background('wood'))
    return ImageDraw.Draw(im)

def slip(d,x,y,w,h,c=PAPER):
    block(d,x+5,y+10,w,h,'#8e583c',3)
    block(d,x+1,y+4,w,h,'#d8c3a3',3)
    block(d,x,y,w,h,c,3)
    d.polygon([(x+w-31,y+h),(x+w,y+h-31),(x+w-29,y+h-31)],'#dac5a7')

def place(im,x,y,s,who,t,pose='stand',mood='neutral',flip=False,prop=None,a=1,voice=None,rate=None):
    d=ImageDraw.Draw(im)
    dot(d,x+3,y,63*s,'#9c8164',9*s)
    phase=t*(rate or {'walk':1.05,'run':1.53,'hold':.54,'wave':.82,'write':1.22}.get(pose,.36))
    person(im,x,y,who,s,pose,mood,phase,flip=flip,prop=prop,t=t,action=a,voice=voice)

def pencil(d,x,y,dx=155,dy=-170,w=18,col=VERM):
    """The starting point of the line is the graphite tip."""
    l=(dx*dx+dy*dy)**.5
    ex,ey=dx/l,dy/l
    vx,vy=-ey,ex
    def pt(s,h):return (x+s*ex+h*vx,y+s*ey+h*vy)
    d.polygon([pt(0,0),pt(1.65*w,-.5*w),pt(1.65*w,.5*w)],'#e1b27c')
    d.line([pt(0,0),pt(.53*w,0)],INK,max(2,w//4))
    def band(a,b,y1,y2,c):d.polygon([pt(a,y1),pt(b,y1),pt(b,y2),pt(a,y2)],c)
    band(1.6*w,l,-.5*w,.5*w,col)
    band(1.6*w,l,-.42*w,-.24*w,'#faae69')
    band(l-1.2*w,l,-.5*w,.5*w,'#c3b498')
    band(l,l+.72*w,-.49*w,.49*w,'#ec937d')

def pail(d,x,y,s,t=0):
    def p(a,b):return x+s*a,y+s*b
    dot(d,x,y+2*s,79*s,'#8a7258',10*s)
    for j in (-1,1):
        dot(d,*p(j*38,-5),11*s,'#3c4644')
        dot(d,*p(j*38,-5),4*s,'#cfb08b')
    d.polygon([p(-66,-94),p(66,-94),p(48,-11),p(-48,-11)],'#3c7375')
    d.polygon([p(-52,-83),p(-33,-82),p(-26,-16),p(-41,-16)],'#619491')
    dot(d,x,y-92*s,67*s,'#7bb3b1',15*s)
    dot(d,x,y-92*s,57*s,'#204d52',10*s)
    dot(d,x,y-(89-2*sin(9*t))*s,54*s,'#8dbcc4',7*s)
    d.line([p(-55,-77),p(-81,-46),p(-70,-23),p(30,-21),p(55,-77)],'#cdd3bf',max(2,int(3*s)))
    block(d,x-45*s,y-27*s,55*s,9*s,'#db8d4e',4)
    for j in range(3):
        dot(d,*p(j*24-36,-88+3*sin(7*t+j)),8*s,'#e0e8d5',1.5*s)

def wash(d,x,y,r,t):
    dot(d,x,y,r,'#80a9aa',r*.128)
    for k in range(4):
        a=x+(.72-.47*k)*r
        dot(d,a,y+sin(t*2+k)*r*.061,r*.15,'#a6cace',.026*r)
    for k in range(3):
        a=x+r*(.52-.45*k)
        d.line([(a-12,y+4*k),(a+8,y+4*k-1)],'#d9e4cf',2)

def capclock(d,x,y,r,t,h=2,m=0):
    dot(d,x+5,y+8,r,'#79624f')
    dot(d,x,y,r,'#4f584e')
    dot(d,x,y,r*.92,'#e6dcbd')
    dot(d,x,y,r*.87,'#fff2d4')
    for k in range(60):
        a=k*tau/60
        d.line([(x+r*z*cos(a),y+r*z*sin(a)) for z in ((.71,.82) if k%5==0 else (.79,.82))],INK,3 if k%5==0 else 1)
    for k in range(1,13):
        a=k*tau/12-pi/2
        text(d,x+r*.61*cos(a),y+r*.61*sin(a),str(k),max(12,round(.23*r)),NAVY)
    for n,mx,l,c,w in ((h+m/60,12,.38,INK,8),(m,60,.62,INK,5),(41+t,60,.8,VERM,3)):
        a=n*tau/mx-pi/2
        d.line([(x-r*.10*cos(a),y-r*.10*sin(a)),(x+r*l*cos(a),y+r*l*sin(a))],c,w)
    dot(d,x,y,.046*r,VERM)

def paint(im,shot,t,u):
    k=shot['opts']['cut']
    d=ImageDraw.Draw(im)
    if k=='divide':
        im.paste(background('hall',title='三年级').crop((360,0,720,1280)),(360,0))
        for x in (338,354,367):
            block(d,x,0,16,1280,'#8a5c40' if x!=354 else '#dfbf8e')
        block(d,338,247,45,18,'#754b3e')
        x=186-18*go(u)
        chair(im,x,818,1.41)
        person(im,x,818,'me',1.41,'write','right',t*.95,t=t,seated=True)
        desk(im,x,818,1.41,'paper')
        bloom(d,x-80,658,12)
        wash(d,539,839,123,t)
        place(im,552+25*sin(t*2),817,1.14,'mom',t,'hold','shut',True,'mop')
    elif k in ('alone','seat','rising','sink'):
        clock={'seat':(13,56),'alone':(14,3),'rising':(14,16),'sink':(14,16)}[k]
        im.paste(background('class',title='家长会',clock=clock))
        for j,who in enumerate(('gran','uncle','nan','aunt','dad','me')):
            r,c=divmod(j,2)
            x=360+(2*c-1)*(107+34*r)
            y=471+190*r
            s=.69+.16*r
            chair(im,x,y,s)
            if who=='me':
                if k!='seat':
                    lift=go(u,.15,.72) if k=='rising' else 1-go(u,.04,.58) if k=='sink' else 0
                    person(im,x+7*lift,y-40*lift,who,1.04,'sit' if not lift else 'stand',
                           'happy' if k=='rising' else 'sad' if k=='sink' else 'left',t*.7,t=t,seated=True,gaze=-.82)
            else:
                person(im,x,y,who,.64+.13*r,'sit','neutral',t*.35+j*.14,t=t+.39*j,seated=True)
            desk(im,x,y,s,'none' if k=='seat' and who=='me' else 'paper')
            if who=='me':
                bloom(d,x+55,y-112,12)
                if k=='seat':
                    z=go(u,.18,.8)
                    d.arc((x+26,y-143,x+86,y-83),-80,-80+round(339*z),VERM,3)
    elif k=='entry':
        im.paste(background('hall',title='家长会'))
        for j,who in enumerate(('dad','nan','uncle')):
            v=go(u,.03+j*.11,.65+j*.13)
            x=342+j*141-v*342
            place(im,x,684,.88,who,t,'walk','happy',True)
        block(d,0,0,162,695,'#b68b62')
        block(d,145,0,17,701,'#704e3a')
        block(d,19,226,113,204,'#435d56')
        for j,ch in enumerate('家长会'):text(d,77,261+j*63,ch,41,PAPER)
        for j,who in enumerate(('pink','me','boy')):
            place(im,301+148*j,847,.96,who,t+.6*j,'wave' if j<2 else 'stand','happy',True,a=go(u,.03+j*.12,.3+j*.12))
    elif k in ('pencils','nothing'):
        d=table(im)
        block(d,72,362,591,335,'#6a4535',36)
        block(d,68,349,591,335,'#38626b',36)
        block(d,85,365,557,301,'#dfcdaa',26)
        block(d,98,378,532,275,'#f0deb9',20)
        for j in range(11):
            x=127+46*j
            d.line([(x,388),(x,639)],'#e0c89f',2)
        for a in (407,620):block(d,124,a,474,3,'#c9ae88')
        if k=='pencils':
            for j,col in enumerate((VERM,TEAL)):
                start=.02+.26*j
                land=start+.43
                v=go(u,start,land)
                after=go(u,land,land+.18)
                bounce=14*sin(pi*after)*(1-after)
                roll=9*(1-go(u,land,land+.24))
                pencil(d,144+18*j+roll,474+86*j-421*(1-v)-bounce,
                       412-15*j,-4-13*j+47*(1-v)-.5*bounce,29,col)
        else:
            # A single eraser slides across the empty tin.
            x=547-go(u,.1,.83)*340
            block(d,x,526,66,47,'#df9073',7)
            block(d,x,526,42,47,PAPER,7)
            d.line([(x+11,539),(x+28,539)],'#d5b99b',3)
        block(d,314,649,93,39,'#ac8755',5)
        block(d,324,652,73,30,'#e1be78',4)
    elif k=='scrub':
        v=sin(t*2.63)
        wash(d,415,823,100+27*v,t)
        pail(d,168,782,1.28,t)
        place(im,345+33*v,823,1.38,'mom',t,'hold','neutral',False,'mop',rate=.42)
    elif k in ('close_door','ajar','gloves'):
        # Camera inside the classroom. A sliding panel uncovers the face.
        im.paste(background('hall',title='三年级'))
        if k!='close_door':
            place(im,401,855,1.53,'mom',t,'wave','happy',True,a=go(u,0,.41) if k=='gloves' else .05)
            if k=='gloves':
                for j in range(2):
                    x=455+12*j+3*sin(t*5)
                    y=687+12*j
                    block(d,x,y,36,61,'#e7ae52',12)
                    for q in range(4):block(d,x+q*9,y+46,8,20+6*(q%2),'#e7ae52',4)
        w=420*(1-go(u,.05,.68)) if k=='close_door' else 241*go(u,.08,.84) if k=='ajar' else 241.
        block(d,-20,0,295,1280,'#ae7d54')
        block(d,261,0,15,1280,'#634b40')
        x=273+w
        block(d,x,0,731,1280,'#bc8d61')
        for j in range(6):
            block(d,x+69*j,0,2,1280,'#a87b53')
        block(d,x,0,17,1280,'#875c43')
        block(d,x+31,173,303,307,'#7a553f')
        block(d,x+42,184,281,285,'#678582')
        d.polygon([(x+50,450),(x+170,184),(x+210,184),(x+90,450)],'#82a09b')
        block(d,x+45,553,41,147,'#6a513b',12)
        block(d,x+55,577,20,89,'#e4bc79',7)
        block(d,41,282,173,102,'#426659')
        text(d,126,334,'三年级',42,PAPER)
        if k=='close_door':capclock(d,134,611,109,t)
    elif k in ('first_line','second_line'):
        d=table(im)
        slip(d,80,211,559,625)
        for y in range(352,811,81):d.line([(109,y),(611,y)],'#c7c19e',2)
        d.line([(143,231),(143,795)],'#c47c69',2)
        text(d,364,283,'家 长 会 笔 记',45,VERM)
        for j in range(11):dot(d,109,263+48*j,7,'#b48458')
        words=('每天二十分钟','陪孩子看书','答应孩子的事','一定要做到')
        stop=1 if k=='first_line' else 3
        for j,words0 in enumerate(words[:stop+1]):
            y=393+j*81
            if j in (0,2):bloom(d,173,y,11)
            v=go(u,.05,.76) if j==stop else 1
            for n,ch in enumerate(words0):
                if v*len(words0)>n:text(d,219+50*n,y+3*sin(j*3+4*n),ch,42,NAVY)
            if j==stop:
                pencil(d,205+v*len(words0)*50,y+12+12*sin(55*v),160,-140,22,TEAL)
    elif k=='rushing':
        v=.53*u+.47*go(u)
        x=47+435*v
        place(im,x,793,1.08,'mom',t,'run','worry')
        pail(d,x+132,811,1.1,t)
        d.line([(x+62,649),(x+92,654),(x+126,720)],'#496467',7)
        for j in range(7):
            b=(t*.94+j/7)%1
            dot(d,x+75-163*b,709+99*b*b-52*sin(pi*b),5.5-2*b,'#9ec4c9',8-2*b)
            wash(d,x-72-j*36,810+9*sin(j*2),21,t)
    elif k=='spill':
        wash(d,370,749,235+32*go(u),t)
        pail(d,557+250*go(u),678,1.7,t)
        for j in range(3):
            v=(u*1.38+j/3)%1
            x=245+104*j
            y=723+21*sin(j*1.7)
            if v<.4:dot(d,x,449+(y-449)*(v/.4)**2,7,'#8bb9c2',12)
            else:
                r=(v-.4)*93
                d.ellipse((x-r,y-r*.17,x+r,y+r*.17),outline='#d5e1cf',width=2)
    elif k=='pat':
        chair(im,489,810,1.30)
        pat=go(u,.08,.30)-.21*go(u,.34,.46)+.21*go(u,.47,.55)-.19*go(u,.57,.69)+.19*go(u,.69,.77)
        place(im,295,828,1.60,'me',t,'give','happy',a=pat,voice=0)
        desk(im,192,872,1.36,'paper')
        for i in (-1,1):
            x=207 if i==1 else 129
            block(d,x,697,78,37,'#b98562',2)
            block(d,x,693,77,37,PAPER,2)
            for r in range(3):block(d,x+8,701+8*r,58-5*r,2,'#7c9597')
        block(d,204,695,3,34,'#d0ac83',1)
        for i in range(3):
            f=((u-.30)/.23)%1
            x=441+31*i
            y=574-49*f
            if .28<u<.91 and f<.65:d.line([(x,y),(x+10*(i-1),y-22)],'#edbf54',6)
    elif k=='late_clock':
        block(d,102,277,516,524,'#dbbb91',12)
        capclock(d,360,533,224,t,4,15)
    elif k=='small_mop':
        pail(d,214,797,1.45,t)
        q=go(u,.13,.52)
        hand=go(u,.44,.73)
        lift=91*q
        x=217+186*hand
        y=707-lift+16*hand
        endx,endy=x+75,y-391
        d.line([(endx+5,endy+5),(x+4,y+7)],'#644837',15)
        d.line([(endx,endy),(x,y)],'#47777b',12)
        d.line([(endx-1,endy+2),(x-1,y)],'#a4c5ae',4)
        block(d,endx-8,endy-5,16,41,'#b7543c',6)
        headmask=go(u,.02,.20)
        for j in range(-7,8):
            r=37+2*j%7
            d.line([(x+2*j,y-6),(x+3*j,y+6),(x+5*j,y+7+r*headmask)],'#e6d8b4' if j%2 else '#c3ac8a',5)
        block(d,x-16,y-10,32,14,'#b7543c',5)
        # The large hand lifts the shaft and releases it after the child grips it.
        release=go(u,.74,.96)
        ax=x+39-495*release
        ay=y-204+82*release
        d.line([(-72,601),(ax-121,ay+82),(ax-22,ay+8)],'#467a77',68,joint='curve')
        d.line([(ax-57,ay+29),(ax-28,ay+8)],'#87ada0',64)
        dot(d,ax-13,ay,33,'#efb284',24)
        for j in range(3):
            block(d,ax-6,ay-24+16*j,26,14,'#e49b71',7)
            block(d,ax-6,ay-25+16*j,25,12,'#f0b383',6)
        grasp=go(u,.34,.68)
        hx=x+18+360*(1-grasp)
        hy=y-90+110*(1-grasp)
        d.line([(777,764),(hx+106,hy+47),(hx+20,hy+7)],'#d7972c',55,joint='curve')
        d.line([(hx+54,hy+24),(hx+37,hy+16)],'#ffe39e',52)
        dot(d,hx+8,hy,27,SKIN,19)
        for j in range(3):
            block(d,hx-16,hy-19+13*j,21,11,'#d78f62',5)
            block(d,hx-15,hy-20+13*j,20,10,'#f5b689',5)
    elif k=='two_rows':
        im.paste(background('class','evening',title='家长会',clock=(16,18)))
        for x in (192,492):
            d.polygon([(x-38,476),(x+34,476),(x+130,986),(x-130,986)],'#d8bc8b')
        for j in range(3):
            y=521+151*j
            for x in (43,348,674):
                q=.70+.105*j
                chair(im,x,y,q)
                desk(im,x,y,q,'paper' if j==2 and x==348 else 'none')
        for j,who in enumerate(('mom','me')):
            sgn=1-2*j
            v=go(u,.025+.04*j,.78+.04*j)
            sweep=sin(4.4*t+.82*j)
            y=656+153*v-13*j
            x=189+j*340+9*sweep-sgn*14*(1-v)
            size=.85+v*.10
            mx=x+sgn*(41+32*sweep)*size
            wash(d,mx,y+14,52+19*v,t)
            place(im,x,y,size,who,t+.27*j,'hold','happy' if j==0 else 'neutral',
                  bool(j),'mop',voice=0,rate=.57)
        bloom(d,389,717,7)
    else:raise ValueError(k)

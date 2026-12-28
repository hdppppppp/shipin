"""Class elections and the clean-up hour. 720 x 1280 cut-paper stage."""
from math import sin, cos, pi, tau
from PIL import Image, ImageDraw
from acts09 import surface, frame, dot, star, pencil, card, ease, text
from acts17 import _body, _arm, _stroke as line, _text as label, _place
import stage41 as stage
from puppets import CAST, person, chair, desk

CUTS = {
    'rise', 'sit_again','lesson','teacher_asks','blame','answer_back','first_duty',
    'ask_help','dismiss','reluctant','slot', 'shoe_off', 'shoe_back', 'turn_paper', 'one_name', 'choices',
    'count_one', 'pause_board', 'keys', 'broom', 'papers', 'count_two',
    'ring', 'recess_run', 'window', 'check_yes', 'count_three', 'notice_up',
    'notice_read', 'under_arm', 'office_ball', 'pen_down', 'three_fingers',
    'opening_desks', 'halves', 'one_clean', 'shop', 'wish', 'bandage',
    'work_first', 'earn_first', 'thanks', 'glide', 'healed', 'reading',
    'work_two', 'earn_two', 'split_two', 'my_book', 'stare', 'clock_turn',
    'untouched', 'big_pair', 'propeller', 'pick_cloth', 'again', 'tired',
    'offer', 'plead', 'shake', 'last_two', 'blue_prize', 'red_prize',
    'question', 'thinking', 'reply', 'nod_yes', 'smile', 'last_word'
}

INK='#363448'
PAPER='#fff1ce'
RED='#c04b35'
GREEN='#275d56'
BLUE='#357db7'
GOLD='#ffbe36'
SKIN=CAST['me'][0]


def stitch(d,x,y,x2,y2,c):
    for i in range(18):
        a,b=i/18,(i+.55)/18
        d.line((x+(x2-x)*a,y+(y2-y)*a,x+(x2-x)*b,y+(y2-y)*b),c,2)


def ball(d,x,y,r,a=0):
    dot(d,x,y,r+2,INK)
    dot(d,x,y,r,'#ffefcc')
    for j in range(5):
        angle=a+j*tau/5
        def pt(v,w):
            return x+v*r*cos(angle+w),y+v*r*sin(angle+w)
        d.line([pt(.3,0),pt(.79,0)],INK,max(1,int(.06*r)))
        d.polygon([pt(.73,0),pt(.91,-.32),pt(.99,0),pt(.91,.32)],INK)
    d.polygon([(x+.37*r*cos(a+j*tau/5),y+.37*r*sin(a+j*tau/5)) for j in range(5)],INK)


def shoe(d,x,y,s=1,angle=0):
    def coord(p,q):
        return x+s*(p*cos(angle)-q*sin(angle)),y+s*(p*sin(angle)+q*cos(angle))
    d.polygon([coord(-37,-32),coord(-11,-23),coord(1,-34),coord(18,-19),
               coord(40,-11),coord(40,0),coord(-40,0)],RED)
    line(d,[coord(-38,0),coord(40,0)],PAPER,6*s)
    for i in range(3):
        line(d,[coord(i*8-4,-24+i*3),coord(i*8-8,-17+i*3)],PAPER,3*s)


def field(im,k,t,u):
    d=ImageDraw.Draw(im)
    d.polygon([(0,514),(720,495),(720,1280),(0,1280)],'#749d6c')
    for j in range(9):
        y=520+j*96
        d.polygon([(0,y),(720,y-21),(720,y+17),(0,y+43)],'#7da571')
    d.line((0,864,720,819),PAPER,6)
    d.line((426,506,530,1280),PAPER,5)
    for i in range(11):
        d.line((468+23*i,377,463+23*i,561),'#d1dfbf',2)
    for i in range(8):
        d.line((468,378+i*26,699,378+i*26),'#cfe3c9',2)
    line(d,[(465,562),(465,374),(701,374),(701,562)],PAPER,10)
    if k in ('shoe_off','shoe_back'):
        stage.lost_shoe(im,t,u,k,ball,shoe)
    elif k=='window':
        # The two runners close in without crossing silhouettes. The pass
        # lands on the receiving side and rebounds in the other direction.
        stage.walk(im,158+138*u,682,'red',.94,t,(158+138*u)/74.26)
        stage.walk(im,548-94*u,742,'white',.98,t,94*u/77.42,direction=-1)
        q=ease(u,0,.74)
        back=ease(u,.74,1)
        ball(d,203+219*q-76*back,663+57*q-71*sin(pi*q)-43*sin(pi*back),26,8*q-2*back)
        for x in (16,627):
            d.rectangle((x,0,x+66,908),'#794735')
            d.rectangle((x+19,0,x+48,890),'#bf8958')
        d.rectangle((0,840,720,1280),'#cb9661')
        d.rectangle((0,871,720,887),'#855338')
    else:
        for j,who in enumerate(('girl','white','red')):
            x=197+166*j+198*(u-.5)
            y=676+63*j
            stage.walk(im,x,y,who,1.15,t,x/90.85,prop=ball if j==1 else None)



def ballot(d,x,y,s=1,checked=0,words=True):
    def p(a,b):return x+s*a,y+s*b
    card(d,*p(-248,-225),*p(248,225))
    d.rectangle((*p(-227,-205),*p(227,205)),outline='#c88358',width=max(2,round(3*s)))
    if words:
        label(d,x,y-s*150,'班长选票',42*s,RED)
        d.line((*p(-190,-106),*p(190,-106)),'#ae8662',3)
        text(d,x,y-s*43,'小杰',max(1,round(68*s)),INK)
    for j in (-1,1):
        a=108*j
        if words:label(d,*p(a,55),'同意' if j<0 else '不同意',36*s,GREEN)
        d.rectangle((*p(a-30,102),*p(a+30,162)),outline=GREEN,width=max(2,int(4*s)))
    if checked>0:
        pts=[p(-135,124),p(-113,150),p(-59,83)]
        z=checked
        x0,y0=pts[int(z>.34)]
        x1,y1=pts[1+int(z>.34)]
        f=z/.34 if z<=.34 else (z-.34)/.66
        h=(x0+(x1-x0)*f,y0+(y1-y0)*f)
        line(d,pts[:1+int(z>.34)]+[h],INK,8*s)
        return h


def voting(im,k,t,u):
    d=surface(im,0)
    if k=='papers':
        for i in range(4):
            q=ease(u,i*.145,i*.145+.55)
            a=Image.new('RGBA',(540,510))
            ballot(ImageDraw.Draw(a),270,251)
            _place(im,a,287+i*52,1120-623*q+24*i,.83,(1.5-i)*9+4*(1-q))
        return
    if k=='turn_paper':
        a=Image.new('RGBA',(540,510))
        q=cos(tau*ease(u,.04,.96))
        if q<0:card(ImageDraw.Draw(a),22,26,518,476)
        else:ballot(ImageDraw.Draw(a),270,251)
        a=a.resize((max(6,round(540*abs(q))),510),Image.Resampling.BICUBIC)
        _place(im,a,360,569,1,5*sin(u*tau))
        for j in (-1,1):
            x=360+j*max(30,abs(q)*229)
            line(d,[(x+j*180,1350),(x+j*43,771),(x,716)],SKIN,58)
            dot(d,x,704,28,SKIN,47)
        return
    if k=='one_name':
        ballot(d,360,584,1.22)
        arc=6.64*ease(u,.06,.93)
        def tip(a):return (360+137*cos(.1+a),531+57*sin(.1+a))
        pts=[tip(i*.06) for i in range(int(arc/.06)+1)]+[tip(arc)]
        d.line(pts,RED,6)
        x,y=pts[-1]
        lift=50*(1-ease(u,0,.06)+ease(u,.93,1))
        from acts33 import pencil as red_pencil
        red_pencil(d,x+lift,y-lift,157+14*cos(arc+.1),107+16*sin(arc+.1),17,RED)
    elif k=='check_yes':
        q=ease(u,.33,.74)
        h=ballot(d,360,530,1.17,q)
        x,y=h or (202+259*(1-ease(u,.01,.29)),675)
        pencil(d,x+72*ease(u,.80,.99),y-35*ease(u,.80,.99),GOLD,1.42)
    else:
        ballot(d,360,526,1.12)
        pencil(d,237+244*ease(u,.39,.70),735+6*sin(t*5),GOLD,1.08)


def board(im,k,t,u):
    d=ImageDraw.Draw(im)
    frame(d,22,255,698,791,GREEN)
    label(d,360,345,'班长选举',49,PAPER)
    stitch(d,83,401,639,401,'#f5c997')
    n={'count_one':1,'pause_board':1,'count_two':2,'count_three':3}[k]
    for i,num in enumerate([12,18,26][:n]):
        y=472+i*102
        label(d,156,y,'第'+'一二三'[i]+'次',36,PAPER)
        q=1 if i<n-1 or k=='pause_board' else ease(u,.02,.33 if k=='count_two' else .60)
        d.rectangle((239,y-12,239+num*10*q,y+12),GOLD if i==2 else '#9cd8bc')
        label(d,573,y,str(round(num*q))+' 票',42,GOLD if i==2 else PAPER)
    for yy in range(419,740,16):d.line((449,yy,449,yy+8),'#f9d297',3)
    if k!='pause_board':
        # A chalk mark shows the shortfall, then the margin over twenty.
        a=239+num*10
        b=449
        finish=ease(u,.33,.72) if k=='count_two' else ease(u,.57,.94)
        x=a+(b-a)*finish
        if finish>0:
            colour=GOLD if n==3 else '#f8cc95'
            line(d,[(a,y+26),(x,y+26)],colour,4)
            line(d,[(x,y+20),(x,y+32)],colour,4)
    d.rectangle((501,767,587,776),PAPER)
    if k=='pause_board':
        x=461+50*ease(u,0,.9)
        person(im,x,907,'teacher',1.01,'stand','worry',t*.26,True,t=t,gaze=-.87)


def school_clock(d,x,y,r,minutes):
    dot(d,x+6,y+10,r+4,'#82533d')
    dot(d,x,y,r+4,INK)
    dot(d,x,y,r,PAPER)
    for i in range(60):
        a=i*tau/60
        d.line([(x+r*v*sin(a),y-r*v*cos(a)) for v in (.94,.81 if i%5==0 else .90)],INK,6 if i%5==0 else 2)
    for a,b,w in [(minutes*tau/720,.51,13),(minutes*tau/60,.74,9)]:
        line(d,[(x,y),(x+r*b*sin(a),y-r*b*cos(a))],INK,w)
    dot(d,x,y,13,RED)


def notice(d,x,y):
    card(d,x-277,y-185,x+277,y+185)
    label(d,x,y-111,'课间不许踢足球',52,INK)
    ball(d,x,y+23,78)
    d.ellipse((x-101,y-78,x+101,y+124),outline=RED,width=12)
    line(d,[(x-69,y-46),(x+69,y+92)],RED,13)
    text(d,x+186,y+135,'小杰',38,INK)
    for side in (-1,1):
        a=x+side*220
        d.polygon([(a-41,y-209),(a+44,y-200),(a+38,y-159),(a-47,y-168)],'#e5ba73')

def election(im,k,t,u,v):
    d=ImageDraw.Draw(im)
    if k=='slot':
        stage.cast_vote(im,t,u)
    elif k in ('shoe_off','shoe_back','recess_run','window'):field(im,k,t,u)
    elif k in ('turn_paper','one_name','choices','check_yes','papers'):voting(im,k,t,u)
    elif k in ('count_one','pause_board','count_two','count_three'):board(im,k,t,u)
    elif k in ('keys','broom'):
        q=ease(u,.06,.62)
        goal=(63,-81-58*q)
        stage.shade(im,306,867,141)
        palms=stage.pose(im,306,867,'mint',1.99,t,mood='happy',eyes=.76,bend=3-6*q,
                         hands={1:goal},nod=sin(q*pi))
        x,y=palms[1]
        if k=='keys':
            y+=24
            d.ellipse((x-27,y-27,x+27,y+27),outline=INK,width=7)
            for j in (-1,1):
                a=.3*sin(6*t)+.28*j
                xx,yy=x+sin(a)*117,y+18+cos(a)*117
                line(d,[(x,y+18),(xx,yy)],'#986233',16)
                line(d,[(xx-8,yy-6),(xx+21,yy-12)],'#ebac40',13)
                dot(d,x+11*j,y+17,15,GOLD)
        else:
            line(d,[(x,320),(x,761)],'#82502f',21)
            d.polygon([(x-29,721),(x+30,721),(x+90,858),(x-90,858)],'#cd8b3d')
            for j in range(-6,7):
                d.line((x+j*3,735,x+j*13,856),'#a35838',3)
            for j in range(4):
                y=724+j*9
                if u>.09*j:line(d,[(x-33-j*4,y),(x+34+j*4,y)],RED,8)
        stage.grip(d,*palms[1],1.99,'mint',1)
    elif k=='ring':
        school_clock(d,360,525,202,599+ease(u,.03,.29))
        for side in (-1,1):
            for i in (-1,0,1):
                x=360+side*(243+9*sin(21*t))
                line(d,[(x,534+32*i),(x+46*side,534+63*i)],GOLD,11)
    elif k in ('notice_up','notice_read'):
        q=ease(u,0,.62) if k=='notice_up' else 1
        y=547+(1-q)*345
        frame(d,24,246,696,855,'#72886e')
        notice(d,360,y)
        if k=='notice_read':
            # Trace the exact rule, then leave it unobscured for the pause.
            stop=ease(u,.06,.84)
            line(d,[(157,y-71),(157+409*stop,y-71)],RED,5)
        if k=='notice_up':
            for j in (-1,1):
                x=360+214*j
                z=y-167+532*ease(u,.72,1)
                line(d,[(x+j*90,1400),(x,z)],CAST['mint'][0],53)
                line(d,[(x+j*90,1400),(x+j*37,z+340)],CAST['mint'][2],79)
                dot(d,x,z,34,CAST['mint'][0],44)
    elif k=='under_arm':
        x=112+246*u
        stage.walk(im,x,793,'boy',1.39,t,x/109.81,'worry',prop=ball)
        stage.walk(im,x+235,847,'me',1.50,t,(x+216)/118.5,'worry')
    elif k=='office_ball':
        asking='能不能' in v[0]
        for x,y,w,s in ((137,840,'me',1.50),(329,798,'boy',1.26),(565,858,'teacher',1.94)):
            stage.shade(im,x,y,s*53)
            if w=='boy':
                bob=2*sin(4*t)
                palms=stage.pose(im,x,y,w,s,t,eyes=.86,mood='sad',hands={j:(j*31,-129+bob) for j in (-1,1)})
                ball(d,x,y+(-137+bob)*s,36*s,.05*sin(4*t))
                for j in (-1,1):stage.grip(d,*palms[j],s,w,j)
            else:
                side=1 if w=='me' else -1
                active=(w=='me')==asking
                z=ease(u,.04,.32)*(1-.82*ease(u,.62,.96)) if active else 0
                stage.pose(im,x,y,w,s,t,eyes=side*.84,jaw=v[1] if active else 0,
                           hands={side:(side*(47+35*z),-90-58*z)},
                           bend=z*side*5,nod=sin(pi*u)*.62,mood='worry' if side==1 else 'neutral' if asking else 'angry')
    elif k=='pen_down':
        d=surface(im)
        card(d,54,287,559,839)
        text(d,307,367,'班会记录',55,INK)
        for j in range(7):
            d.line((88,456+52*j,521,456+52*j),'#cda67f',2)
        text(d,235,483,'班长　小杰',40,GREEN)
        from acts33 import pencil as laid_pencil
        q=ease(u,.04,.58)
        release=ease(u,.53,.72)
        away=ease(u,.64,.99)
        x,y=170+78*q,559+73*q-25*sin(pi*q)
        angle=.78-.49*q
        ax,ay=cos(angle),sin(angle)
        hx,hy=x+134*ax+439*away,y+134*ay+266*away-44*sin(pi*away)
        skin=CAST['teacher'][0]
        wrist=(hx+88,hy+81)
        sleeve=(hx+187,hy+178)
        line(d,[(914,1268),sleeve],CAST['teacher'][2],135)
        line(d,[sleeve,wrist,(hx+22,hy+25)],skin,85)
        line(d,[(sleeve[0]+46,sleeve[1]-39),(sleeve[0]-42,sleeve[1]+40)],PAPER,22)
        dot(d,hx+35,hy+20,60,skin,54)
        for i in range(3):
            line(d,[(hx+54+i*11,hy+8+i*17),(hx+15+i*14,hy-13+i*17+28*release)],'#c18362',29)
            line(d,[(hx+54+i*11,hy+8+i*17),(hx+15+i*14,hy-13+i*17+28*release)],skin,25)
        laid_pencil(d,x,y,268*ax,268*ay,25,INK)
        line(d,[(hx+22,hy+47),(hx-18,hy+7+24*release)],'#c18362',39)
        line(d,[(hx+22,hy+47),(hx-18,hy+7+24*release)],skin,34)
    elif k=='three_fingers':
        stage.counting_hand(im,t,u,v[1])



def plane(d,x,y,s,c,tilt=0,turn=.45,big=True):
    """Foam glider with a bright wing stripe and rotating propeller."""
    dark,light=('#8a3934','#fa8761') if c==RED else ('#29466b','#68bbdb')
    def p(a,b):
        return (x+s*(cos(tilt)*a-sin(tilt)*b),y+s*(sin(tilt)*a+cos(tilt)*b))
    def shape(col,*xy):
        d.polygon([p(a,b) for a,b in xy],col)
    shape(dark,(-114,6),(-129,-36),(-109,-37),(-76,-7),(89,1),(99,15))
    shape(c,(-111,0),(-127,-33),(-109,-34),(-79,-9),(51,-18),(94,-12),(109,-4),(102,10),(73,15),(-110,8))
    shape(light,(-70,-10),(56,-19),(88,-14),(82,-8),(-44,1))
    shape(dark,(1,-12),(-47,-70),(-18,-70),(56,-15))
    shape(light,(-38,-68),(-15,-68),(58,-16),(28,-16))
    shape(INK,(7,-17),(26,-32),(62,-30),(78,-16))
    shape('#bfe5e8',(17,-20),(29,-29),(44,-28),(48,-19))
    shape('#d1edf0',(51,-28),(60,-28),(71,-19),(54,-19))
    shape(PAPER,(-118,-25),(-100,-24),(-94,-18),(-115,-18))
    shape(dark,(-85,0),(-128,30),(-97,32),(-48,5))
    shape(dark,(-11,1),(70,1),(-28,73),(-73,72))
    shape(c,(-14,-4),(68,-2),(-28,68),(-75,65))
    shape(PAPER,(-59,46),(-1,46),(-11,54),(-66,54))
    star(d,*p(-55,0),10*s,GOLD)
    if big:
        line(d,[p(102,0),p(119,0)],INK,8*s)
        for i in (-1,1):
            line(d,[p(118,0),p(118+i*7*cos(turn),i*48*sin(turn))],INK,8*s)
        dot(d,*p(119,0),9*s,GOLD)
    else:dot(d,*p(101,0),10*s,GOLD)


def cloth(d,x,y,s=1,hanging=False):
    a=46*float(hanging)
    def p(q,r):return x+s*q,y+s*r
    d.polygon([p(-37,-9),p(28,-15),p(45,16+a),p(11,11+a),p(-9,18+a),p(-51,11+a)],'#235257')
    d.polygon([p(-39,-15),p(31,-19),p(41,10+a),p(13,6+a),p(-11,13+a),p(-51,6+a)],'#39897c')
    line(d,[p(-40,1+a),p(-7,7+a),p(15,a),p(36,5+a)],'#84b7a1',3*s)


def wipe(im,x,y,s,who,t,q,mood='neutral'):
    d=ImageDraw.Draw(im)
    dx=sin(t*6.8)*11
    _body(im,x+dx*s,y,who,s,t,mood,sides=(1,))
    desk(im,x,y,s,'none')
    for j in range(15):
        a=-64+(j*29)%128
        if (a+70)/140 > q:
            dot(d,x+s*a,y+(-118+(j*19)%13)*s,2.4*s,'#80503a',1.4*s)
    hx=x+s*(49*sin(t*6.8) if q<.95 else 49)
    hy=y-s*(111+3*cos(t*6.8))
    _arm(d,who,s,(x+(23+dx)*s,y-146*s),(x+s*(47+12*sin(t*6.8)),y-130*s),(hx,hy),False)
    cloth(d,hx,hy+5*s,.64*s)
    dot(d,hx,hy-2*s,12*s,CAST[who][0],7*s)


def rows(im,t):
    for j in range(3):
        for i in range(3):
            x=360+(i-1)*(169+38*j)
            y=523+158*j
            s=.83+.22*j
            chair(im,x,y,s)
            desk(im,x,y,s,'none')


def panel(d,x,y,w,h):
    d.rounded_rectangle((x+7,y+11,x+w+7,y+h+11),21,fill='#754a32')
    d.rounded_rectangle((x,y,x+w,y+h),21,fill=PAPER,outline='#d9a668',width=5)


def ledger(im,k,t,u):
    d=surface(im,1)
    panel(d,48,245,624,601)
    label(d,360,325,'劳动课',51,GREEN)
    stitch(d,83,390,636,390,'#ad704e')
    for j,who in enumerate(('me','fat')):
        a=220+j*282
        # A small cutout portrait is clipped to a circular seal.
        portrait=Image.new('RGBA',(126,126),'#e7bd75')
        person(portrait,63,263,who,.96,'stand','happy' if j or k!='earn_two' else 'worry',t*.47,t=t)
        mask=Image.new('L',portrait.size)
        ImageDraw.Draw(mask).ellipse((0,0,125,125),255)
        im.paste(portrait,(a-63,414),mask)
        label(d,a,577,('小满','小胖')[j],36,INK)
        if k!='halves':
            n=((20,0) if k=='earn_first' else (18,2))[j]
            label(d,a,646,'擦了 '+str(n)+' 张',36,RED if n>10 else GREEN)
    d.line((360,425,360,812),'#cea267',2)
    if k=='earn_two':
        for i in range(2):
            x=119+282*i
            q=ease(u,.06+i*.21,.63+i*.21)
            d.rounded_rectangle((x,719,x+202,755),13,fill='#ebd2ad')
            if q>.1:d.rounded_rectangle((x,719,x+q*(182 if i==0 else 21),755),9,fill=RED if i==0 else GREEN)
        return
    for j in range(20):
        side=j%2
        f=j//2
        x0=165+43*(j%10)
        y0=93+57*(j//10)
        x1=220+282*side+(f%5-2)*45
        y1=(720 if k!='halves' else 673)+50*(f//5)
        q=ease(u,.02+j*.012,.31+j*.014)
        x=x0*(1-q)+x1*q+(-1 if side==0 else 1)*102*sin(q*pi)
        y=y0+(y1-y0)*q
        star(d,x,y+3,22,'#a9532a')
        star(d,x,y,21,GOLD)
        star(d,x-3,y-4,11,'#ffdf62')


def comic(d,x,y,s,c,turn=0):
    def p(a,b):return x+a*s,y+b*s
    for i in (-1,1):
        d.polygon([p(0,-24),p(i*51,-34),p(i*51,31),p(0,38)],INK)
        d.polygon([p(0,-28),p(i*51,-36),p(i*51,26),p(0,34)],PAPER)
        d.polygon([p(0,-21),p(i*51,-29),p(i*51,29),p(0,36)],c)
        star(d,*p(i*26,0),15*s,GOLD)
        for j in range(2):
            d.line([p(i*11,20+6*j),p(i*37,15+6*j)],PAPER,max(1,round(2*s)))
    if 0<turn<1:
        a=51*cos(pi*turn)
        d.polygon([p(0,-26),p(a,-37-13*sin(pi*turn)),p(a,24),p(0,34)],'#ffe8af')


def reader(im,x,y,who,t,u,c,gaze=0,flip=False):
    s=1.55
    d=ImageDraw.Draw(im)
    chair(im,x,y,s)
    person(im,x,y,who,s,'read','neutral',t*.49,flip,prop='book',t=t,gaze=gaze,seated=True)
    desk(im,x,y,s,'none')
    yy=y-216+3*sin(t*3)
    comic(d,x,yy,1.37,c,ease(u,.27,.61) if not gaze else 0)
    for j in (-1,1):
        dot(d,x+j*66,yy+13,16,CAST[who][0],19)


def close_hand(im,k,t,u):
    d=surface(im,3)
    # Two matching inserts. A fan of jointed fingers opens from the same cuff.
    q=ease(u,.08,.68)
    x=353-12*q+5*sin(2*t)
    y=638-70*q
    skin=CAST['fat'][0]
    edge='#b97552'
    wrist=(x+13,y+112)
    line(d,[(432,1355),wrist],skin,128)
    line(d,[(432,1355),(x+25,y+215)],CAST['fat'][2],174)
    line(d,[(x-55,y+211),(x+104,y+194)],PAPER,17)
    lengths=(155,179,157,120)
    for i in range(4):
        j=i-1.5
        spread=ease(u,.11+.045*i,.55+.06*i)
        ang=j*(.064+.145*spread)
        h=lengths[i]
        base=(x+40*j,y-39+7*abs(j))
        mid=(base[0]+.53*h*sin(ang),base[1]-.53*h*cos(ang))
        a=ang+.16*(1-spread)+.032*sin(4*t+i)
        tip=(mid[0]+.47*h*sin(a),mid[1]-.47*h*cos(a))
        line(d,[base,mid,tip],edge,44)
        line(d,[base,mid,tip],skin,39)
        if i==0:
            index=tip
            if k=='bandage':
                for z in range(4):
                    xx=tip[0]-sin(a)*(z*13+11)
                    yy=tip[1]+cos(a)*(z*13+11)
                    p=(xx-21*cos(a),yy-21*sin(a)+4)
                    r=(xx+21*cos(a),yy+21*sin(a)-4)
                    line(d,[p,r],'#d3b486',17)
                    line(d,[p,r],'#fff3d5',12)
    line(d,[(x-38,y+67),(x-105,y+3),(x-127-15*q,y-48)],skin,57)
    dot(d,x,y+19,94,skin,105)
    line(d,[(x-91,y+6),(x-48,y+41),(x-38,y+68)],'#d49672',5)
    if k=='healed':
        for j in range(3):
            a=3.28+j*.59
            r=ease(u,.24,.65)*(1-ease(u,.84,1))
            if r>0:line(d,[(index[0]+v*cos(a),index[1]+v*sin(a)) for v in (38,38+r*39)],PAPER,7)


def shelf(im,k,t,u):
    d=ImageDraw.Draw(im)
    if k=='propeller':
        d=surface(im,1)
        plane(d,132,577,3.1,BLUE,-.1,t*17)
        for j in (0,1):
            d.arc((353,336,638,702),-40+180*j,40+180*j,fill='#b3d7bc',width=5)
        return
    frame(d,47,176,673,864,'#95603c')
    for i in range(2):
        y=386+271*i
        d.rectangle((78,y-145,641,y+109),'#69432e')
        d.rectangle((78,y+107,641,y+119),'#dfac6e')
        d.rectangle((78,y+119,641,y+127),'#5a392c')
        big=k=='big_pair'
        size=1.92 if big else 1.21
        plane(d,361,y-28+4*sin(2*t+i),size,(BLUE,RED)[i],-.05,t*12,big)
        if not big:
            d.rounded_rectangle((276,y+80,443,y+139),8,fill=PAPER)
            star(d,317,y+109,21,GOLD)
            label(d,384,y+108,'× 10',32,INK)
    if k=='wish':
        for j in range(3):
            a=2*pi*j/3
            r=15+8*sin(5*t+j)
            star(d,366+209*cos(a),339+102*sin(a),r,'#fff498')
        stage.pose(im,120,869,'me',1.32,t,eyes=1,mood='happy',
                   hands={1:(64,-140-55*ease(u,.05,.6))})
        for j in range(2):
            x,y=201+j*32,601-j*85
            dot(d,x,y,8+j*4,PAPER)



def cleaning(im,k,t,u,voice):
    if k in ('opening_desks','untouched'):
        d=ImageDraw.Draw(im)
        for j in range(3):
            for i in range(3):
                x=360+(i-1)*(169+38*j)
                y=484+138*j
                s=.82+.22*j
                chair(im,x,y,s)
                desk(im,x,y,s,'none')
                for a in range(8):
                    dot(d,x+(a*23)%97-46,y-111*s+3*sin(a*9),1.85*s,'#805237',1.1*s)
        if k=='opening_desks':
            stage.walk(im,103+174*u,863,'me',1.27,t,174*u/(79*1.27))
            stage.walk(im,365+182*u,883,'fat',1.26,t,182*u/(79*1.26)+.27)
        else:
            stage.to_camera(im,1.06+.13*ease(u),360,620)
    elif k in ('work_first','work_two','last_two','one_clean','pick_cloth','tired'):
        stage.cleaning_round(im,t,u,k,voice)
    else:
        stage.desk_conversation(im,k,t,u,voice)



def paint(im,shot,t,u):
    k=shot['opts']['cut']
    v=shot.get('voice',0)
    if k in ('lesson','teacher_asks','blame','answer_back','first_duty'):
        stage.group(im,t,u,k,v)
    elif k in ('rise','sit_again'):
        stage.sit_pair(im,t,u,k=='rise')
    elif k in ('ask_help','dismiss','reluctant'):
        stage.desk_conversation(im,k,t,u,v)
    elif k in ('halves','earn_first','earn_two','split_two'):
        ledger(im,k,t,u)
    elif k in ('shop','wish','big_pair','propeller'):
        shelf(im,k,t,u)
    elif k in ('bandage','healed'):
        close_hand(im,k,t,u)
    elif k in ('thanks','glide','blue_prize','red_prize','question','thinking','reply','nod_yes','smile','last_word'):
        stage.prizes(im,k,t,u,v)
    elif k in ('opening_desks','one_clean','work_first','reading','work_two','my_book','stare','clock_turn','untouched',
               'pick_cloth','again','tired','offer','plead','shake','last_two'):
        cleaning(im,k,t,u,v)
    else:
        election(im,k,t,u,(shot['text'],v))

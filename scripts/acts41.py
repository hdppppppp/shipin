"""Class elections and the clean-up hour. 720 x 1280 cut-paper stage."""
from math import sin, cos, pi, tau
from PIL import Image, ImageDraw
from acts09 import surface, frame, dot, star, pencil, card, ease, text
from acts17 import _body, _arm, _stroke as line, _text as label, _place
from puppets import CAST, person, chair, desk

CUTS = {
    'slot', 'shoe_off', 'shoe_back', 'turn_paper', 'one_name', 'choices',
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


def shoe(d,x,y,s=1):
    def coord(p,q):
        return (x+s*p,y+s*q)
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
    if k=='shoe_off':
        # The foot comes out of the shoe, then the shoe skids to a stop.
        q=ease(u,.08,.79)
        dot(d,235+196*q,781,46,'#52745a',7)
        shoe(d,235+196*q,775-102*sin(pi*q),1.1)
        x=207+65*q
        line(d,[(x-176,211),(x-69,505),(x,704-58*q)],SKIN,70)
        line(d,[(x-176,211),(x-116,401)],INK,101)
        line(d,[(x-20,633-58*q),(x,712-58*q),(x+57,717-58*q)],PAPER,61)
        line(d,[(x-30,647-58*q),(x+11,637-58*q)],RED,9)
        ball(d,549+89*u,598,33,t*3)
    elif k=='shoe_back':
        q=ease(u,.08,.82)
        ball(d,545+64*ease(u,0,.60),626,33,1.8*u)
        person(im,492-280*q,709+41*q,'boy',1.17,'run' if q<.99 else 'bow','worry',
               1.57*t,True,t=t,action=ease(u,.74,.96))
        shoe(d,128,770,1.05)
    elif k=='window':
        person(im,177+245*u,677,'red',.84,'run','happy',t*1.6,t=t)
        person(im,488+98*u,744,'white',.98,'run','happy',t*1.63,True,t=t)
        ball(d,221+309*u,724-79*abs(sin(5.9*t)),29,7*u)
        for x in (16,627):
            d.rectangle((x,0,x+66,908),'#794735')
            d.rectangle((x+19,0,x+48,890),'#bf8958')
        d.rectangle((0,840,720,1280),'#cb9661')
        d.rectangle((0,871,720,887),'#855338')
        for x in (148,473):
            for j in range(4):
                y=863+abs(1.5-j)*7
                line(d,[(x+28*j,y+41),(x+28*j,y-20-15*ease(u,.51,.78))],SKIN,26)
    else:
        for j,who in enumerate(('girl','white','red')):
            x=196+191*j+433*(u-.5)
            y=649+64*j
            dot(d,x,y,61,'#537756',8)
            if j!=1:
                person(im,x,y,who,1.15,'run','happy',t*1.6+j*.24,t=t)
            else:
                runner(im,x,y,who,1.24,t)


def runner(im,x,y,who,s,t):
    d=ImageDraw.Draw(im)
    person(im,x,y,who,s,'run','happy' if who=='white' else 'worry',t*1.6,t=t)
    y=y-s*133+6*sin(t*3.2*tau)
    ball(d,x+15*s,y,36*s,.13*sin(t*4))
    line(d,[(x-25*s,y-5),(x-16*s,y+19),(x+14*s,y+29)],CAST[who][0],16*s)
    dot(d,x+15*s,y+26,11*s,CAST[who][0])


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
            q=ease(u,i*.145,i*.145+.37)
            a=Image.new('RGBA',(540,510))
            ballot(ImageDraw.Draw(a),270,251)
            _place(im,a,287+i*52,1220-733*q+31*i,.83,(1.5-i)*9)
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
            line(d,[(x+j*180,1012),(x+j*43,771),(x,716)],SKIN,58)
            dot(d,x,704,28,SKIN,47)
        return
    if k=='one_name':
        ballot(d,360,584,1.22)
        pts=[(360+137*cos(.1+i*.09),531+57*sin(.1+i*.09)) for i in range(int(74*ease(u,.16,.88))+1)]
        if len(pts)>1:d.line(pts,RED,6)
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
        q=1 if i<n-1 or k=='pause_board' else ease(u,.02,.49)
        d.rectangle((239,y-12,239+num*10*q,y+12),GOLD if i==2 else '#9cd8bc')
        label(d,573,y,str(round(num*q))+' 票',42,GOLD if i==2 else PAPER)
    for yy in range(419,740,16):d.line((449,yy,449,yy+8),'#f9d297',3)
    d.rectangle((501,767,587,776),PAPER)
    if k=='pause_board':
        x=442+58*ease(u,0,.9)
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
        q=ease(u,.16,.84)
        person(im,145,778,'girl',1.13,'hold','happy',t*.5,prop='paper',t=t)
        person(im,588,782,'mint',1.11,'stand','shy',t*.5,True,t=t)
        d.polygon([(119,666),(183,604),(534,604),(601,666)],'#df9660')
        d.rectangle((119,666,601,875),'#a83e2b')
        d.rectangle((126,675,594,863),outline='#d58b3c',width=5)
        label(d,360,764,'投票箱',64,PAPER)
        d.rectangle((227,625,493,637),INK)
        y=340+331*q
        if y<634:
            d.rectangle((260,y,460,634),PAPER)
            if y<566:label(d,360,y+39,'班长选票',31,GREEN)
            if y<505:stitch(d,277,y+93,443,y+93,RED)
        x=360+209*ease(u,.65,.98)
        y=min(526,y)-163*ease(u,.68,.99)
        line(d,[(521,-85),(533,200),(x,y+10)],SKIN,66)
        dot(d,x,y+21,41,SKIN,49)
        line(d,[(x-29,y),(x-48,y+57)],SKIN,31)
    elif k in ('shoe_off','shoe_back','recess_run','window'):field(im,k,t,u)
    elif k in ('turn_paper','one_name','choices','check_yes','papers'):voting(im,k,t,u)
    elif k in ('count_one','pause_board','count_two','count_three'):board(im,k,t,u)
    elif k in ('keys','broom'):
        person(im,362,865,'mint',1.78,'reach','happy',t*.44,t=t,action=ease(u,.02,.5))
        if k=='keys':
            x=487-34*ease(u,0,.49)
            y=781-174*ease(u,0,.49)
            d.ellipse((x-27,y-27,x+27,y+27),outline=INK,width=7)
            for j in (-1,1):
                a=.3*sin(6*t)+.28*j
                xx,yy=x+sin(a)*117,y+18+cos(a)*117
                line(d,[(x,y+18),(xx,yy)],'#a56a30',15)
                line(d,[(xx-8,yy-6),(xx+21,yy-12)],'#ebac40',13)
                dot(d,x+11*j,y+17,15,GOLD)
        else:
            line(d,[(532,344),(507,772)],'#82502f',19)
            d.polygon([(480,722),(530,722),(593,858),(414,858)],'#cd8b3d')
            for j in range(-6,7):
                d.line((507+j*3,735,505+j*13,856),'#a35838',3)
            for j in range(4):
                y=724+j*9
                if u>.09*j:line(d,[(473-j*4,y),(541+j*4,y)],RED,8)
    elif k=='ring':
        school_clock(d,360,525,202,599+ease(u,.03,.29))
        for side in (-1,1):
            for i in (-1,0,1):
                x=360+side*(243+9*sin(21*t))
                line(d,[(x,534+32*i),(x+46*side,534+63*i)],GOLD,11)
    elif k in ('notice_up','notice_read'):
        q=ease(u,0,.62) if k=='notice_up' else 1
        y=547+(1-q)*405
        frame(d,24,246,696,855,'#72886e')
        notice(d,360,y)
        if k=='notice_up':
            for j in (-1,1):
                x=360+214*j
                z=y-167+532*ease(u,.72,1)
                line(d,[(x+j*125,z+464),(x,z)],CAST['mint'][0],53)
                dot(d,x,z,34,CAST['mint'][0],44)
    elif k=='under_arm':
        runner(im,247+214*(u-.5),833,'boy',1.49,t)
        person(im,531+175*(u-.5),766,'me',1.32,'run','worry',1.64*t,t=t)
    elif k=='office_ball':
        person(im,135,823,'me',1.32,'talk' if '能不能' in v[0] else 'stand',
               'worry' if '能不能' in v[0] else 'surprise',t,t=t,voice=v[1] if '能不能' in v[0] else 0,gaze=.9)
        person(im,333,784,'boy',1.10,'stand','sad',t,t=t,gaze=.82)
        ball(d,334,656,49,.1*sin(t*2))
        for j in (-1,1):
            dot(d,335+45*j,665,14,CAST['boy'][0],19)
        person(im,557,842,'teacher',1.45,'stand' if '能不能' in v[0] else 'talk',
               'neutral' if '能不能' in v[0] else 'angry',t*1.3,True,t=t,
               voice=0 if '能不能' in v[0] else v[1],gaze=-.81)
    elif k=='pen_down':
        d=surface(im)
        card(d,54,287,559,839)
        text(d,307,367,'班会记录',55,INK)
        for j in range(7):
            d.line((88,456+52*j,521,456+52*j),'#cda67f',2)
        text(d,235,483,'班长　小杰',40,GREEN)
        q=ease(u,.05,.57)
        x,y=184+81*q,573+24*q
        pencil(d,x,y,INK,1.25)
        line(d,[(798,1103),(x+134+375*ease(u,.5,1),y+98+311*ease(u,.5,1))],CAST['teacher'][0],83)
    elif k=='three_fingers':
        person(im,236,937,'me',2.32,'stand','surprise',t*.49,t=t,voice=v[1],gaze=.95)
        q=ease(u,.07,.52)
        x=488
        y=807-238*q
        line(d,[(322,679),(408,773),(x,y)],SKIN,41)
        line(d,[(321,676),(377,739)],CAST['me'][2],54)
        for i in range(2):
            line(d,[(317+17*i,696+20*i),(349+17*i,669+20*i)],'#f8d178',9)
        dot(d,x,y,55,SKIN,62)
        for i in (-1,0,1):
            h=ease(u,.1+i*.04,.50+i*.04)
            line(d,[(x+i*27,y-17),(x+i*44,y-25-(103-abs(i)*18)*h)],'#ce8457',33)
            line(d,[(x+i*27,y-12),(x+i*44,y-24-(103-abs(i)*18)*h)],SKIN,29)
        line(d,[(x+46,y-6),(x+29,y+22)],'#d38c61',27)
        line(d,[(x-44,y-6),(x+16,y+22)],'#eb9b6b',30)
        line(d,[(x-44,y-9),(x+16,y+19)],SKIN,24)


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
    a=46 if hanging else 0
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
    if k=='earn_two':return
    for j in range(20):
        side=j%2
        f=j//2
        x0=165+43*(j%10)
        y0=112+50*(j//10)
        x1=220+282*side+(f%5-2)*45
        y1=(720 if k!='halves' else 673)+50*(f//5)
        q=ease(u,.02+j*.02,.43+j*.021)
        x=x0*(1-q)+x1*q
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
        d.polygon([p(0,-26),p(a,-37-35*sin(pi*turn)),p(a,24),p(0,34)],'#ffe8af')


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
    x=343
    y=610-49*ease(u,.16,.67)
    skin=CAST['fat'][0]
    line(d,[(x,1183),(x,y)],skin,125)
    line(d,[(x,1274),(x,836)],CAST['fat'][2],180)
    line(d,[(x-80,845),(x+80,845)],PAPER,18)
    for i in range(4):
        j=i-1.5
        a=(45+10*ease(u,.19,.55))*j
        h=190-19*abs(j+.5)-18*i+10*sin(t*4+i)
        line(d,[(x+40*j,y),(x+a,y-h)],'#b36950',45)
        line(d,[(x+40*j,y),(x+a,y-h)],skin,41)
        if i==0 and k=='bandage':
            xx=x+a
            for z in range(4):
                yy=y-h+10+12*z
                line(d,[(xx-18,yy),(xx+16,yy-6)],'#e1c5a0',16)
                line(d,[(xx-18,yy-3),(xx+16,yy-9)],'#fff5d9',13)
    line(d,[(x-62,y+35),(x-127,y-46)],skin,59)
    dot(d,x,y,97,skin,94)
    if k=='healed':
        for j in range(3):
            q=ease(u,.1,.65)
            a=3.28+j*.59
            line(d,[(261+r*cos(a),y-174+r*sin(a)) for r in (46,47+q*31)],PAPER,7)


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
        x=190+128*ease(u,.02,.81)
        line(d,[(122,1150),(x,619),(x+62,425)],SKIN,34)
        line(d,[(122,1150),(x-19,757)],CAST['me'][2],70)
        dot(d,x+47,467,28,SKIN,34)


def cleaning(im,k,t,u):
    d=ImageDraw.Draw(im)
    if k in ('opening_desks','untouched'):
        rows(im,t)
        d=ImageDraw.Draw(im)
        if k=='opening_desks':
            person(im,103+166*u,867,'me',1.17,'walk','happy',t*1.22,t=t)
            person(im,399+118*u,884,'fat',1.16,'walk','happy',t*1.17,t=t)
        else:
            for i in range(3):
                for j in range(12):
                    x=360+(i-1)*245+(j*23)%154-76
                    dot(d,x,694+((j*29)%21),3,'#805237',1.55)
    elif k=='one_clean':
        wipe(im,349,884,2.13,'me',t,ease(u,.01,.77),'happy')
        star(d,551,496-80*ease(u,.66,.91),66*ease(u,.59,.78),GOLD)
    elif k in ('work_first','work_two','last_two'):
        who='fat' if k=='work_two' else 'me'
        start=0 if k=='work_first' else 18
        end=2 if k=='work_two' else 20
        n=min(end,round(start+(end-start)*ease(u,0,.85))) if who=='me' else round(2*ease(u,.05,.83))
        x=198+314*ease(u,.38,.62)
        p=ease(u,.01,.39) if u<.49 else ease(u,.60,.96)
        if .38<u<.62:
            person(im,x,860,who,1.69,'walk','neutral',t*1.55,t=t)
            for z in (198,512):desk(im,z,860,1.69,'none')
        else:
            desk(im,512 if u<=.38 else 198,860,1.69,'none')
            wipe(im,x,860,1.69,who,t,p,'happy' if k!='last_two' else 'worry')
        panel(d,170,246,380,106)
        label(d,360,300,('小胖' if who=='fat' else '小满')+'   '+str(n)+' 张',45,GREEN)
    elif k in ('my_book','stare','clock_turn'):
        if k=='clock_turn':
            school_clock(d,360,319,152,840+40*ease(u,.01,.9))
        g=0 if k!='stare' else ease(u,.08,.29)
        reader(im,209,888,'me',t,u,BLUE,g)
        reader(im,513,888,'fat',t+.24,u,RED,-ease(u,.43,.73) if g else 0,True)
    elif k in ('reading','again','tired'):
        reader(im,515,848,'fat',t+.32,u,RED,0,True)
        wipe(im,206,884,1.70,'me',t*(.42 if k=='tired' else 1),ease(u,.09,.91),'worry')
        if k=='tired':
            for i in range(2):
                y=521+70*((t*.8+i*.46)%1)
                dot(d,298+14*i,y,6,'#b8ebeb',11)
            panel(d,206,209,307,97)
            label(d,360,257,'第 18 张',43,GREEN)
    elif k=='pick_cloth':
        d=surface(im,0)
        q=ease(u,.48,.87)
        x,y=307+156*q,567+115*q
        cloth(d,x,y,3.31,q>.42)
        a=767-455*ease(u,0,.44)+153*q
        line(d,[(889,1089),(a,y-12)],SKIN,113)
        for j in range(4):
            line(d,[(a+23*j,y-32-j*3),(a-63+15*j,y-86+26*j)],SKIN,33)
    else:
        q=ease(u,.04,.74) if k=='offer' else 1
        person(im,201,867,'me',1.65,'give','worry',t*.4,t=t,action=q,
               voice=im.info.get('jaw',0),gaze=.87)
        x,y=246+113*q,642-5*q-25*sin(pi*q)
        cloth(d,x,y,1.09,True)
        dot(d,x-12,y-9,16,SKIN,13)
        shift=sin(4*pi*u)*13 if k=='shake' else 0
        person(im,529+shift,866,'fat',1.64,'stand','neutral',t,True,t=t,
               gaze=-.88 if k!='shake' else sin(4*pi*u))
        if k=='plead':
            panel(d,185,206,350,99)
            label(d,360,256,'还差 2 张',44,RED)


def prizes(im,k,t,u,voice):
    d=ImageDraw.Draw(im)
    if k=='glide':
        for x,who in ((147,'me'),(311,'fat')):
            person(im,x,838,who,1.1,'wave','happy',t,t=t,gaze=1)
        for j in range(2):
            p=1.37*u-.28*j
            x=105+638*p
            y=609-294*sin(p*pi*.79)+95*j
            plane(d,x,y,.61+.23*p,(BLUE,RED)[j],-.61*cos(p*pi*.79),t*12,False)
        return
    if k=='thanks':
        for i,who in enumerate(('me','fat')):
            x=198+324*i
            person(im,x,842,who,1.52,'nod' if i else 'stand','happy',t,flip=bool(i),t=t,
                   action=(u*3)%1,gaze=1-2*i)
            plane(d,x,657+7*sin(6*pi*u+i),.91,(BLUE,RED)[i],-.06,t*11,False)
            dot(d,x-39,662,13,CAST[who][0])
        return
    close=k in ('thinking','reply','smile','last_word','nod_yes')
    for i,who in enumerate(('me','fat')):
        if close and ((k=='nod_yes')!= (i==0)):continue
        x=360 if close else (196 if i==0 else 524)
        y=918 if close else 850
        s=2.34 if close else 1.56
        speaking=(not i and k=='question') or (i and k in ('reply','last_word'))
        mood='neutral' if i else 'surprise'
        if k in ('smile','last_word') and (u>.19 or k=='last_word'):mood='happy'
        if k=='blue_prize' or (k=='red_prize' and i):mood='happy'
        if k=='nod_yes':mood='worry'
        g=(-1 if i else 1)*(.88 if k!='thinking' else ease(u,.2,.7))
        person(im,x,y,who,s,'nod' if k=='nod_yes' else 'stand',mood,t*.61,flip=bool(i),
               t=t,action=ease(u,.08,.82),gaze=g,voice=voice if speaking else 0)
        if k=='blue_prize' and i:continue
        q=ease(u,.03,.65) if (k=='blue_prize' and not i or k=='red_prize' and i) else 1
        dx=(1-q)*(-336 if i==0 else 336)
        yy=y-121*s+5*sin(t*3+i)
        a=-.09+.041*sin(t*3.5+i)
        plane(d,x+dx,yy,.85*s,(BLUE,RED)[i],a,t*14)
        if q>.77:
            for j in (-1,1):
                dot(d,x+43*s*j,yy+10*s+j*43*s*sin(a),10*s,CAST[who][0],9*s)


def paint(im,shot,t,u):
    k=shot['opts']['cut']
    v=shot.get('voice',0)
    if k in ('halves','earn_first','earn_two','split_two'):
        ledger(im,k,t,u)
    elif k in ('shop','wish','big_pair','propeller'):
        shelf(im,k,t,u)
    elif k in ('bandage','healed'):
        close_hand(im,k,t,u)
    elif k in ('thanks','glide','blue_prize','red_prize','question','thinking','reply','nod_yes','smile','last_word'):
        prizes(im,k,t,u,v)
    elif k in ('opening_desks','one_clean','work_first','reading','work_two','my_book','stare','clock_turn','untouched',
               'pick_cloth','again','tired','offer','plead','shake','last_two'):
        im.info['jaw']=v if k=='plead' else 0
        cleaning(im,k,t,u)
    else:
        election(im,k,t,u,(shot['text'],v))

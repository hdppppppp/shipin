"""Wordless cover illustrations for the eight Wutong classroom fables."""
from math import cos, sin, pi, tau
from PIL import Image, ImageDraw
from puppets import person, chair, desk
from acts09 import _plane, _pony, _envelope

INK = '#333341'
BLUE = '#344f68'
TEAL = '#30665f'
MINT = '#619c89'
GOLD = '#ebb046'
LIGHT = '#ffdb86'
RED = '#b34535'
PINK = '#db7357'
PAGE = '#fff0ce'
OCHRE = '#b37c50'


def dot(d, x, y, r, color, h=None):
    h = r if h is None else h
    d.ellipse((x-r, y-h, x+r, y+h), color)


def block(d, x, y, w, h, c, radius=0):
    d.rounded_rectangle((x, y, x+w, y+h), radius, c)


def stroke(d, points, color, width):
    d.line(points, color, width=width, joint='curve')
    for x, y in (points[0], points[-1]):
        dot(d, x, y, width/2, color)


def tuft(d, x, y, angle, color=RED, size=1):
    for j in (-1, 0, 1):
        a = angle+.49*j
        stroke(d, [(x+21*size*cos(a), y+21*size*sin(a)),
                   (x+(51-10*abs(j))*size*cos(a), y+(51-10*abs(j))*size*sin(a))],
               color, 6)


def shadow(d, x, y, w):
    dot(d, x, y, w, (97, 56, 38, 53), 11)


def shifted(im, layer, x, y, deg=0):
    layer = layer.rotate(deg, Image.Resampling.BICUBIC, expand=True)
    im.alpha_composite(layer, (round(x-layer.width/2), round(y-layer.height/2)))


def wheel(d, x, y, r):
    for f, c in ((1,INK),(.80,BLUE),(.65,'#c87c44'),(.51,GOLD)):
        dot(d, x, y, r*f, c)
    for k in range(6):
        a = k*pi/3+.25
        d.line((x, y, x+.58*r*cos(a), y+.58*r*sin(a)), PAGE, 3)
    dot(d, x, y, .23*r, INK)
    dot(d, x, y, .10*r, LIGHT)


def railway(im, d):
    # The two pupils ride a connected paper engine and carriage.
    for x in range(54,681,39):
        block(d, x-12,552,26,18,'#a26b47',3)
    block(d,35,548,650,9,INK,3)
    riders=Image.new('RGBA',(720,377))
    person(riders,181,545,'me',1.79,'hold','surprise',.22,prop='paper',t=.30,gaze=.8)
    person(riders,419,546,'boy',1.75,'wave','happy',.13,flip=True,t=.62,gaze=-.72)
    im.alpha_composite(riders)
    block(d,54,451,592,33,BLUE,7)
    for x, y, r in ((605,209,18),(641,162,23),(595,119,34),(558,99,36),(609,82,46),(656,96,24)):
        dot(d,x,y,r,'#bd976d')
        dot(d,x-2,y-5,r,'#f9e3b9')
    block(d,571,232,55,110,BLUE,5)
    block(d,584,247,10,78,'#628592',4)
    block(d,553,222,93,31,INK,7)
    block(d,554,246,91,8,GOLD)
    block(d,471,318,185,126,RED,38)
    block(d,477,333,160,13,PINK,6)
    for x in (522,603):
        block(d,x,318,14,116,'#853533',4)
        block(d,x,319,5,116,PINK)
    dot(d,640,369,27,BLUE)
    dot(d,644,367,20,GOLD)
    dot(d,650,362,9,PAGE)
    block(d,336,342,173,122,TEAL,11)
    block(d,326,338,187,19,MINT,7)
    block(d,321,439,346,45,RED,8)
    block(d,321,445,344,9,LIGHT,3)
    block(d,46,350,259,121,TEAL,13)
    block(d,39,337,273,25,RED,6)
    for x in (67,147,227):
        block(d,x,378,55,52,'#224942',6)
        block(d,x+3,381,49,43,LIGHT,5)
        block(d,x+8,385,8,33,PAGE,3)
    block(d,43,453,264,25,GOLD,5)
    for x in (98,248,523,615):
        wheel(d,x,506,42)
    wheel(d,412,479,69)
    stroke(d,[(414,501),(525,520),(617,520)],'#c4c8b2',9)
    for x,y in ((414,501),(525,520),(617,520)):
        dot(d,x,y,7,INK)


def clock(d, x, y, r, hand, short, edge=TEAL, wedge=False):
    for f,c in ((1,INK),(.971,edge),(.886,GOLD),(.866,PAGE)):
        dot(d,x,y,f*r,c)
    if wedge:
        a=.81*r
        d.pieslice((x-a,y-a,x+a,y+a),-175,-90,'#e98c64')
    for k in range(60):
        a=tau*k/60-pi/2
        p=.67 if k%5==0 else .77
        d.line([(x+z*r*cos(a),y+z*r*sin(a)) for z in (p,.815)],INK,6 if k%5==0 else 2)
    def needle(a,w,l,c):
        stroke(d,[(x+r*q*sin(a),y-r*q*cos(a)) for q in (-.08,l)],c,w)
    needle(short,12,.49,BLUE)
    needle(hand,7,.71,RED)
    dot(d,x,y,r*.079,INK)
    dot(d,x,y,r*.04,GOLD)


def deadline(im, d):
    # The raised palm stops the sweep hand just before the bell.
    shadow(d,218,548,166)
    dot(d,208,90,53,INK)
    dot(d,208,90,43,GOLD)
    dot(d,208,90,31,'#e7c38d')
    block(d,183,114,50,50,TEAL,7)
    block(d,164,102,88,38,RED,11)
    for x in range(173,248,11):
        d.line((x,110,x,132),PINK,4)
    stroke(d,[(96,218),(69,177)],BLUE,37)
    stroke(d,[(53,191),(88,165)],TEAL,26)
    clock(d,222,341,186,-.21,4.05,TEAL,True)
    x,y,s=519,562,1.87
    shadow(d,x,y,148)
    chair(im,x,y,s)
    person(im,x,y,'me',s,'raise','worry',.2,t=.48,seated=True,gaze=-.8)
    desk(im,x,y,s,'papers')
    for j,c in enumerate((RED,TEAL,GOLD)):
        a,b=121+84*j,525-13*(j%2)
        for sign in (-1,1):
            d.polygon([(a+13*sign,b),(a+37*sign,b-24),(a+37*sign,b+20)],c)
        dot(d,a,b,23,c,18)
        stroke(d,[(a-6,b-12),(a+6,b+12)],PAGE,6)


def friendship(im, d):
    # A single red thread curls between two slips. The little boat belongs
    # to the conversation upstairs, well before the last slip is revealed.
    shadow(d,166,553,93)
    shadow(d,554,553,93)
    person(im,166,553,'me',1.85,'give','happy',.32,t=.28,gaze=.83)
    person(im,554,553,'boy',1.79,'reach','shy',.36,flip=True,t=.49,gaze=-.91)
    line=[]
    for k in range(97):
        a=tau*k/96
        line.append((360+5.95*16*sin(a)**3,134-5.5*(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a))))
    stroke(d,line,RED,8)
    stroke(d,[(360,226),(360,258)],RED,6)
    for x,y,angle,c in ((319,298,13,'#edbb62'),(404,310,-12,'#84bbab')):
        slip=Image.new('RGBA',(126,138))
        q=ImageDraw.Draw(slip)
        q.polygon([(6,8),(118,8),(118,111),(96,132),(6,132)],'#9f623c')
        q.polygon([(4,4),(116,4),(116,106),(94,127),(4,127)],c)
        q.polygon([(94,106),(116,106),(94,127)],PAGE)
        dot(q,60,23,10,RED)
        dot(q,57,20,3,LIGHT)
        shifted(im,slip,x,y,angle)
    for x,c in ((276,'#f0ae7d'),(452,'#deb08c')):
        dot(d,x,301,16,c,20)
    stroke(d,[(356,387),(356,503)],INK,7)
    d.polygon([(346,396),(346,484),(277,484)],'#5399b0')
    d.polygon([(366,416),(366,484),(428,484)],TEAL)
    d.polygon([(356,380),(404,391),(356,403)],RED)
    d.polygon([(246,489),(468,489),(410,537),(299,537)],BLUE)
    for j,c in enumerate(('#479493','#73b6ae')):
        stroke(d,[(247+i,529+22*j+6*sin(i*.082+j)) for i in range(229)],c,14)


def ticket(d, x, y):
    # Edge notches, punched holes and a detachable stub identify the voucher.
    w,h=121,64
    d.polygon([(x-w,y-h),(x+w,y-h),(x+w,y-13),(x+w-12,y),(x+w,y+13),
               (x+w,y+h),(x-w,y+h),(x-w,y+13),(x-w+12,y),(x-w,y-13)],RED)
    block(d,x-w+16,y-h+10,2*w-32,2*h-20,LIGHT,6)
    for k in range(7):
        d.line((x+62,y-48+15*k,x+62,y-42+15*k),RED,4)
    for j in range(3):
        dot(d,x-71+j*47,y,19,'#e7a44d')
        dot(d,x-71+j*47,y-3,14,TEAL)
        dot(d,x-75+j*47,y-7,5,'#80ad92')


def vouchers(im, d):
    for x in (152,567):
        shadow(d,x,563,87)
    person(im,152,563,'me',1.74,'give','happy',.27,t=.5,gaze=.73)
    person(im,567,563,'mint',1.70,'reach','worry',.31,flip=True,t=.3,gaze=-.83)
    for x,y,a,c in ((337,209,17,MINT),(392,222,-15,BLUE)):
        p=Image.new('RGBA',(192,106))
        q=ImageDraw.Draw(p)
        block(q,3,3,184,98,c,7)
        for k in range(4):
            dot(q,25+k*39,25,7,LIGHT)
        shifted(im,p,x,y,a)
    ticket(d,360,303)
    dot(d,268,312,17,'#f0ae7d',18)
    dot(d,453,317,17,'#f1bc91',18)
    tuft(d,364,119,-pi/2,TEAL,1.31)
    # Four chunky apple wedges on a plate.
    dot(d,357,513,158,BLUE,66)
    dot(d,357,503,158,MINT,66)
    dot(d,357,498,137,PAGE,56)
    for j in range(4):
        a=pi*j/2
        x=357+12*cos(a+pi/4)
        y=480+14*sin(a+pi/4)
        for size,color in ((1,RED),(.86,'#ffd67b'),(.73,'#fff0ad')):
            d.pieslice((x-91*size,y-55*size,x+91*size,y+55*size),90*j,90*(j+1),color)
        dot(d,x+24*cos(a+pi/4),y+17*sin(a+pi/4),4,INK,6)
    stroke(d,[(352,450),(340,412)],'#7e4e36',7)
    d.polygon([(344,428),(356,398),(394,389),(378,417)],TEAL)


def brothers(im, d):
    boys=Image.new('RGBA',(720,430))
    person(boys,205,552,'me',1.83,'write','worry',.25,t=.37,gaze=.45,seated=True)
    person(boys,537,560,'white',1.54,'point','happy',.12,flip=True,t=.23,gaze=-.82)
    im.alpha_composite(boys)
    # The ruled practice book opens in the foreground, filled by the two
    # ponies the grandfather imagined when naming the younger brother.
    for flip in (-1,1):
        def p(x,y):
            return 360+x*flip,y
        d.polygon([p(0,379),p(256,343),p(317,542),p(0,580)],TEAL)
        d.polygon([p(0,371),p(254,337),p(302,531),p(0,569)],'#dba76e')
        d.polygon([p(0,367),p(246,329),p(299,515),p(0,558)],PAGE)
        for j in range(6):
            x=13+46*j
            d.line([p(x,375-.15*x),p(x*1.17,545-.16*x)],'#d6a279',2)
        for k in range(5):
            y=372+43*k
            d.line([p(13,y),p(243+10*k,y-36)],'#d6a279',2)
    d.line((361,373,361,555),'#916449',4)
    _pony(d,211,450,.12,'#a85534')
    _pony(d,489,420,.56,'#c58a43')
    # A sharpened red pencil lies along the outer edge.
    d.polygon([(359,548),(394,528),(399,550)],'#d8a06a')
    stroke(d,[(396,539),(639,475)],RED,23)
    stroke(d,[(399,533),(637,471)],PINK,5)
    stroke(d,[(625,469),(630,487)],'#e3c48c',15)
    stroke(d,[(359,548),(371,545)],INK,5)
    tuft(d,382,134,-1.52,GOLD,1.51)


def seaside(im, d):
    # A spread of the book becomes the beach inside it.
    reader=Image.new('RGBA',(720,417))
    person(reader,210,555,'me',1.79,'read','happy',.14,t=.32,prop='book',gaze=.42)
    im.alpha_composite(reader)
    for k in (-1,1):
        def p(x,y):
            return 361+k*x,y
        d.polygon([p(0,377),p(278,322),p(319,523),p(0,579)],RED)
        d.polygon([p(0,367),p(269,310),p(304,506),p(0,560)],'#d5ac75')
        d.polygon([p(0,352),p(264,299),p(298,495),p(0,547)],PAGE)
        d.polygon([p(0,366),p(254,317),p(278,477),p(0,528)],'#6cabaf')
        for j,c in enumerate((TEAL,'#478c90','#a8d6c3','#ebba72')):
            y=402+34*j
            wave=[p(i,y-i*.192+7*sin(i*.059+j+.51*k)) for i in range(0,258,3)]
            d.polygon(wave+[p(271,476),p(0,526)],c)
            if j>0:stroke(d,wave,PAGE,3)
    d.line((361,352,361,547),'#aa7a54',4)
    # Two figures from the story, holding hands and looking out over the water.
    for x,s,c,hair in ((462,.65,RED,'#41282d'),(564,1,BLUE,'#fbdfa9')):
        y=473-.15*(x-389)
        for j in (-1,1):
            stroke(d,[(x+j*19*s,y-88*s),(x+j*20*s,y)],INK,round(20*s))
        block(d,x-42*s,y-163*s,84*s,105*s,c,round(18*s))
        dot(d,x,y-192*s,49*s,INK)
        dot(d,x,y-195*s,46*s,hair)
        if s==1:
            for i in range(4):
                dot(d,x-21+15*i,y-226+4*sin(i),14,hair)
        else:
            for j in (-1,1):dot(d,x+j*44*s,y-174*s,15*s,hair)
    stroke(d,[(478,381),(500,407),(527,342)],'#e8a16a',13)
    dot(d,502,405,10,'#f3b77e')
    for x,y,z in ((424,181,1.2),(542,107,1.),(627,154,.75)):
        stroke(d,[(x+z*i,y-z*(.5*abs(i)-.007*i*i)) for i in range(-35,36)],BLUE,5)


def letters(im, d):
    shadow(d,187,553,104)
    shadow(d,534,554,130)
    person(im,181,553,'me',1.83,'hold','shy',.20,prop='paper',t=.4,gaze=.86)
    # A looping trail links the apology envelopes and the blue glider.
    points=[]
    for j in range(201):
        a=tau*j/200
        points.append((550-208*j/200+97*sin(a),362-163*j/200-83*cos(a)))
    for j in range(0,196,11):
        stroke(d,points[j:j+6],TEAL,5)
    _plane(d,497,139,1.74,-.39)
    for x,y,a in ((418,426,13),(569,427,-10),(504,483,2)):
        art=Image.new('RGBA',(218,146))
        _envelope(ImageDraw.Draw(art),108,69,1.06)
        shifted(im,art,x,y,a)
    tuft(d,631,166,-.48,RED,.88)


def soccer(d, x, y, r):
    dot(d,x,y,r,BLUE)
    dot(d,x,y,r-5,PAGE)
    for i in range(5):
        a=tau*i/5-pi/2+.13
        d.line((x+.22*r*cos(a),y+.22*r*sin(a),x+.85*r*cos(a),y+.85*r*sin(a)),BLUE,4)
        cx=x+.79*r*cos(a)
        cy=y+.79*r*sin(a)
        d.polygon([(cx+.18*r*cos(a+pi+j*tau/5),cy+.18*r*sin(a+pi+j*tau/5)) for j in range(5)],BLUE)
    d.polygon([(x+.34*r*cos(-pi/2+.13+j*tau/5),y+.34*r*sin(-pi/2+.13+j*tau/5)) for j in range(5)],BLUE)


def recess(im, d):
    # Twin bells and a loose school slip above two children leaving class.
    shadow(d,162,556,97)
    shadow(d,565,556,96)
    for j in (-1,1):
        x=360+j*99
        stroke(d,[(360+j*64,143),(x,99)],INK,14)
        dot(d,x,94,17,INK)
        d.pieslice((x-58,55,x+58,152),180+31*j,360+31*j,RED)
        stroke(d,[(x-51*cos(.54),104-j*51*sin(.54)),(x+51*cos(.54),104+j*51*sin(.54))],INK,7)
        tuft(d,360+j*165,94,pi if j<0 else 0,TEAL,.89)
    clock(d,360,234,142,.0,5*pi/3,TEAL)
    person(im,145,558,'me',1.48,'run','happy',.78,t=.46,gaze=.69)
    person(im,570,553,'girl',1.50,'run','happy',.25,True,t=.55,gaze=-.68)
    # Paper curls from the rim of the clock.
    p=Image.new('RGBA',(177,103))
    q=ImageDraw.Draw(p)
    q.polygon([(4,6),(170,6),(170,77),(147,99),(4,99)],'#bd764a')
    q.polygon([(3,3),(166,3),(166,73),(143,95),(3,95)],PAGE)
    q.polygon([(143,73),(166,73),(143,95)],GOLD)
    for y in (34,52,70):
        q.line((24,y,132,y),'#bb9268',3)
    q.line((38,4,38,92),PINK,2)
    shifted(im,p,355,393,-12)
    dot(d,360,355,11,RED)
    shadow(d,349,565,79)
    soccer(d,349,503,65)
    for x,y,l in ((259,492,29),(255,514,41),(265,536,17)):
        stroke(d,[(x-l,y),(x,y)],RED,5)


def paint(im, n):
    illustrations = {9: railway, 10: deadline, 11: friendship, 12: vouchers,
                     13: brothers, 14: seaside, 15: letters, 16: recess}
    illustrations[n](im, ImageDraw.Draw(im))

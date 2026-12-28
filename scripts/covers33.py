"""Wordless lower illustrations for the eight family stories, 720 × 680."""
from math import cos, sin, pi, tau
from PIL import Image, ImageDraw
from puppets import person, chair, desk
from acts17 import _body, _arm
from acts33 import bloom, pail, pencil, wash
from card34 import _stool, _leaf
from family35 import _rosette, _sun, _sunflower, _pot
from family37 import _bean, _jar


TEAL = '#366d68'
INK = '#303747'
RED = '#b74835'
OCHRE = '#e3a13a'
LIGHT = '#fff0cf'
TAN = '#be8850'
BLUE = '#3a5676'
SKIN = '#f1b081'


def dot(d, x, y, r, color, ry=None):
    h = r if ry is None else ry
    d.ellipse((x-r, y-h, x+r, y+h), color)


def stroke(d, pts, color, width):
    d.line(pts, color, width, joint='curve')
    for x,y in (pts[0],pts[-1]):
        dot(d,x,y,width/2,color)


def base(d,x,y,w):
    dot(d,x,y,w,'#bf925d',9)


def fold(d,x,y,w,h):
    # Top corner of a sheet of paper, folded back on itself.
    d.polygon([(x+5,y+7),(x+w-28,y+7),(x+w+5,y+39),
               (x+w+5,y+h+7),(x+5,y+h+7)],'#bc894e')
    d.polygon([(x,y),(x+w-32,y),(x+w,y+32),(x+w,y+h),(x,y+h)],LIGHT)
    d.polygon([(x+w-32,y),(x+w-32,y+32),(x+w,y+32)],'#e3bd7e')


def grip(d,x,y,c=SKIN):
    dot(d,x,y+3,15,'#bd7452',17)
    dot(d,x,y,15,c,16)
    dot(d,x-8,y-7,8,c,11)


def rays(d,x,y,direction,c=OCHRE):
    for j in (-1,0,1):
        a=direction+j*.52
        stroke(d,[(x+v*cos(a),y+v*sin(a)) for v in (19,47-10*abs(j))],c,7)


def meeting(im,d):
    # Two jobs on opposite sides of one narrow partition.
    d.rectangle((338,73,363,559),'#995c40')
    d.rectangle((343,73,354,553),'#d9975c')
    d.rectangle((332,538,370,558),'#724436')
    cx,cy=351,135
    for r,c in ((81,TEAL),(70,'#d6a453'),(65,LIGHT)):
        dot(d,cx,cy,r,c)
    for j in range(12):
        a=tau*j/12
        stroke(d,[(cx+b*cos(a),cy+b*sin(a)) for b in (51,58)],INK,4)
    stroke(d,[(378,120),(351,135),(351,92)],INK,8)
    dot(d,351,135,7,RED)
    x,y,s=184,562,1.66
    base(d,x,y,149)
    chair(im,x,y,s)
    person(im,x,y,'me',s,'write','worry',.28,seated=True,gaze=.83)
    desk(im,x,y,s,'paper')
    bloom(d,91,376,17)
    base(d,492,551,98)
    wash(d,464,555,95,.73)
    person(im,503,554,'mom',1.47,'hold','shy',.12,flip=True,prop='mop',gaze=-.92)
    pail(d,611,566,1.05,.72)


def kin(im,d):
    # Two hands, one much smaller than the other. The three boxes are empty.
    base(d,166,552,100)
    base(d,365,563,72)
    person(im,167,552,'gran',1.50,'stand','happy',.13,gaze=.79)
    person(im,366,564,'me',1.23,'reach','shy',.13,flip=True,gaze=-.89)
    dot(d,252,389,18,'#e5b48b',15)
    dot(d,257,393,13,SKIN,12)
    dot(d,247,382,8,'#e5b48b')
    for i,(x,y,a) in enumerate(((331,103,1.05),(416,122,2.3),(315,165,-.7))):
        _leaf(d,x,y,22-i*3,a)
    _stool(im,556,566,.81)
    page=Image.new('RGBA',(230,291))
    p=ImageDraw.Draw(page)
    fold(p,10,7,209,272)
    p.rectangle((28,44,178,51),RED)
    for j in range(3):
        y=89+59*j
        p.rectangle((30,y,62,y+32),outline=TEAL,width=4)
        p.rectangle((79,y+11,185-j*12,y+17),'#b6a581')
    im.alpha_composite(page.rotate(-5,Image.Resampling.BICUBIC,expand=True),(429,97))
    pencil(d,534,379,125,-122,17,RED)


def phone(d,x,y,w,h,col):
    d.rounded_rectangle((x+6,y+8,x+w+6,y+h+8),39,'#85583f')
    d.rounded_rectangle((x,y,x+w,y+h),38,INK)
    d.rounded_rectangle((x+13,y+36,x+w-13,y+h-36),19,col)
    mid=x+w/2
    stroke(d,[(mid-25,y+18),(mid+25,y+18)],'#748183',5)
    dot(d,mid-40,y+18,4,'#899899')
    dot(d,mid,y+h-17,10,'#768885')


def duty(im,d):
    # A queue of acknowledgements beside the crossing guard.
    phone(d,57,78,266,381,'#cbdbcd')
    d.rounded_rectangle((71,115,309,182),16,TEAL)
    _rosette(d,190,147,.68)
    for j,c in enumerate((BLUE,RED,TEAL)):
        y=216+j*63
        dot(d,110,y,22,c)
        dot(d,110,y-5,8,LIGHT)
        dot(d,110,y+10,13,LIGHT,7)
        d.rounded_rectangle((150,y-21,269,y+21),13,LIGHT)
        d.polygon([(151,y-8),(140,y),(151,y+7)],LIGHT)
        stroke(d,[(196,y),(206,y+9),(223,y-9)],TEAL,6)
    rays(d,305,92,-.94)
    for j in range(6):
        x=63+99*j
        d.polygon([(x+23,484),(x+87,484),(x+58,565),(x-13,565)],'#f8e4b4')
    base(d,441,546,98)
    person(im,442,546,'dad',1.44,'point','worry',.1,gaze=-.64)
    d.polygon([(382,264),(405,245),(445,294),(488,246),(505,261),
               (510,399),(378,399)],'#da663d')
    for y in (315,366):
        d.rectangle((386,y,501,y+15),'#ffe29b')
    stroke(d,[(619,277),(577,104)],'#714431',11)
    d.polygon([(578,107),(674,125),(596,179)],RED)
    d.polygon([(578,107),(632,131),(597,176)],'#d65a38')
    grip(d,613,265,'#dda274')
    for x,y,s,who,phase in ((134,555,.88,'girl',.18),(268,570,.95,'me',.66)):
        base(d,x,y,60)
        person(im,x,y,who,s,'walk','happy',phase,gaze=.73)


def picture(im,d):
    # Two pencil tips converge on one small easel.
    base(d,362,569,181)
    for a,b in ((297,240),(419,484)):
        stroke(d,[(a,133),(b,564)],'#90502f',21)
        stroke(d,[(a-4,133),(b-4,561)],TAN,7)
    d.rounded_rectangle((318,95,398,207),12,'#804a34')
    dot(d,358,115,8,OCHRE)
    fold(d,226,151,264,328)
    d.rounded_rectangle((203,474,515,501),4,'#784335')
    d.rounded_rectangle((205,472,512,487),4,'#d9934d')
    d.rectangle((297,139,420,169),'#955a3b')
    _sun(d,411,226,.78,False)
    for j,(x,y) in enumerate(((292,291),(361,261),(429,317))):
        stroke(d,[(x,y),(x+6,428)],'#658049',7)
        stroke(d,[(x,378),(x-20,354)],'#668f55',14)
        stroke(d,[(x+4,372),(x+26,352)],'#818d4f',13)
        _sunflower(d,x,y,.80 if j==1 else .65,1)
        _pot(d,x,448,.63)
    base(d,149,560,78)
    base(d,571,559,80)
    _body(im,146,558,'me',1.53,.79,'neutral',(1,))
    _arm(d,'me',1.53,(191,315),(225,358),(286,345))
    _body(im,572,558,'mom',1.48,.31,'happy',(-1,))
    _arm(d,'mom',1.68,(518,274),(472,319),(411,304))
    pencil(d,319,369,-91,-62,13,RED)
    pencil(d,370,334,104,-78,14,TEAL)
    grip(d,286,345)
    grip(d,411,304,'#efb284')


def portrait(im,d):
    # Matching waves, one across the glass and one in the room.
    base(d,196,548,143)
    phone(d,56,48,282,490,'#8db4a5')
    feed=Image.new('RGBA',(252,342),'#8db4a5')
    p=ImageDraw.Draw(feed)
    dot(p,54,60,28,'#f7ce72')
    for j in range(6):
        x=45*j
        y=136+25*sin(7*j)
        p.rectangle((x,y,x+43,339),'#638682')
        for k in range(3):
            p.rectangle((x+8,y+17+29*k,x+26,y+28+29*k),LIGHT)
    person(feed,98,533,'mom',1.42,'wave','happy',.87,gaze=.87)
    im.alpha_composite(feed,(71,103))
    dot(d,197,472,23,RED)
    d.arc((181,464,213,489),199,341,LIGHT,6)
    for x in (129,264):
        dot(d,x,472,12,TEAL)
    base(d,542,562,115)
    person(im,543,562,'me',1.86,'wave','happy',.81,flip=True,gaze=-.86)
    rays(d,391,139,2.05,RED)


def balance(im,d):
    # The child is weighing two glass jars, each bean visible separately.
    base(d,357,563,122)
    person(im,358,558,'me',1.77,'hold','worry',.24,prop='bottle',gaze=.67)
    stroke(d,[(360,277),(360,543)],'#895332',27)
    stroke(d,[(354,282),(354,535)],'#c78846',6)
    d.rounded_rectangle((259,530,461,563),10,'#8a4c33')
    d.rounded_rectangle((263,529,458,542),5,OCHRE)
    stroke(d,[(146,308),(573,256)],'#764830',22)
    stroke(d,[(146,304),(573,252)],'#b47940',7)
    dot(d,360,282,33,TEAL)
    dot(d,360,282,22,OCHRE)
    dot(d,360,282,9,'#734331')
    for x,y,count in ((147,308,15),(572,256,3)):
        yy=y+241
        for side in (-1,1):
            stroke(d,[(x,y),(x+102*side,yy)],'#5f5041',5)
        dot(d,x,y,10,OCHRE)
        _jar(im,x,yy-8,.56,count,count,1)
        d.polygon([(x-111,yy),(x+111,yy),(x+91,yy+20),(x-85,yy+20)],TEAL)
        stroke(d,[(x-109,yy),(x+109,yy)],'#c78638',8)
    for x,y,a,r in ((636,100,.6,19),(611,155,1.4,17),(589,206,2.3,15),
                    (500,574,.5,15),(540,581,-.2,19)):
        _bean(d,x,y,r,a)


def names(im,d):
    # Equal blank spaces on the slip. Both pencils are still poised.
    for x,who,s,pose,look in ((159,'dad',1.50,'stand',.83),
                              (563,'mom',1.48,'stand',-.83),
                              (360,'me',1.53,'hold',-.38)):
        base(d,x,545,83)
        if who=='me':
            person(im,x,542,who,s,pose,'happy',.13,gaze=look,prop='paper')
        else:
            _body(im,x,542,who,s,.13,'happy',(-1,) if who=='dad' else (1,))
    fold(d,152,306,414,239)
    for j in range(2):
        x=182+193*j
        d.rectangle((x,395,x+155,508),outline=TEAL if j==0 else RED,width=6)
    d.rectangle((181,354,523,360),'#c39051')
    d.rectangle((181,373,391,378),'#cfad77')
    grip(d,323,315)
    grip(d,397,315)
    pencil(d,236,455,-152,-129,21,BLUE)
    pencil(d,477,450,156,-138,21,RED)
    for x,y,a,b,top,skin in ((137,369,93,267,'#476680','#dda274'),
                             (592,347,627,267,'#447b78','#efb284')):
        stroke(d,[(a,b),(a,341),(x,y)],skin,29)
        stroke(d,[(a,b),(a,331)],top,41)
        grip(d,x,y,skin)


def quiet(im,d):
    # A desk microphone, the boy and two adults at opposite ends of a wave.
    for x,who,gaze,mood in ((144,'mom',.85,'angry'),(563,'dad',-.85,'worry')):
        base(d,x,538,85)
        person(im,x,536,who,1.37,'talk',mood,.28,gaze=gaze,voice=.86)
    heights=(6,13,22,11,30,52,38,17,25,8,19,41,26,36,49,17,28,13,7)
    for i,h in enumerate(heights):
        x=231+14*i
        stroke(d,[(x,124-h),(x,124+h)],RED if h>21 else OCHRE,8)
    x,y,s=327,566,1.43
    base(d,x,568,146)
    chair(im,x,y,s)
    person(im,x,y,'me',s,'write','worry',.19,seated=True,gaze=.94)
    desk(im,x,y,s,'paper')
    phone(d,456,279,171,282,LIGHT)
    dot(d,541,483,24,'#eabb88')
    dot(d,541,483,17,RED)
    for j,h in enumerate((4,14,23,7,29,35,10,17,26,10,5)):
        x=486+j*11
        stroke(d,[(x,389-h),(x,389+h)],TEAL,6)
    rays(d,627,289,-.86,RED)


def paint(im,n):
    {33:meeting,34:kin,35:duty,36:picture,37:portrait,
     38:balance,39:names,40:quiet}[n](im,ImageDraw.Draw(im))

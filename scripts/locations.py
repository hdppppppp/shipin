"""More paper sets. Each uses the same 720 × 1280 stage and character baseline.

The geometry is concentrated above y=530 and around the edges, keeping the
acting space and captions clear. All random detail comes from the set's seed.
"""
from math import sin, cos, tau

ANIMATED = {'track', 'grove', 'stop', 'lunch'}
EXTERIOR = {'track', 'grove', 'stop', 'shop', 'crossing', 'notice', 'blocks'}


def _sky(p, time, city=True):
    sky = {'day':'#accfd3', 'evening':'#f5ba8a', 'rain':'#a3b7c2', 'night':'#4d627f'}[time]
    p.box(0, 0, 720, 545, sky)
    if time != 'rain':
        x, y = (528, 179) if time == 'evening' else (527, 88)
        for r, c in [(83,(255,221,152,30)),(62,(255,224,159,47)),(45,'#ffe6a0')]:
            p.dot(x,y,r,c)
    for x,y in ((106,134),(293,51),(682,99)):
        color = '#c4cfcf' if time=='rain' else '#778598' if time=='night' else '#f9eacd'
        for dx,r in ((-64,19),(-31,37),(5,28),(39,21)):
            p.dot(x+dx,y,r,color)
        p.box(x-90,y,x+75,y+38,sky)
    if city:
        for layer in range(2):
            x=-25*layer
            while x<720:
                w=p.r.randrange(56,118)
                top=p.r.randrange(145,273)+layer*91
                col=p.r.choice(('#9db5b5','#a4b6b3','#b7c3b6')) if not layer else p.r.choice(('#879e9b','#829797','#a4a994'))
                p.box(x,top,x+w,485,col)
                p.box(x+11,top-14,x+w*.57,top,col)
                p.box(x-3,top,x+w+3,top+5,(69,77,71,43))
                p.box(x+w-13,top+5,x+w,465,(63,83,81,21))
                for a in range(x+8,x+w-22,21):
                    for b in range(top+19,413,30):
                        p.box(a,b,a+12,b+15,(248,222,163,109) if time in ('night','evening') and p.r.random()<.61 else (52,75,72,37))
                x+=w+5


def _paving(p, top=506, base='#d2b990', towards=362):
    p.box(0,top,720,1280,base)
    for x in range(-10,900,104):
        p.line([(x,top),(x+(x-towards)*2.7,1280)],(90,62,47,35),1.6)
    for y in (top,top+41,top+98,top+181,top+303,top+483,top+738):
        p.box(0,y,720,y+2,(83,62,48,42))
        p.box(0,y+2,720,y+3,(251,239,204,56))
    for _ in range(40):
        x,y=p.r.randrange(720),p.r.randrange(top,1250)
        p.line([(x,y),(x+p.r.randrange(3,17),y)],(70,56,43,21),1.5)


def _hedge(p,base,r=26):
    for x in range(-14,760,r):
        p.dot(x,base-p.r.randint(0,r//2),p.r.uniform(.76,1.4)*r,
              p.r.choice(('#6c865e','#829557','#95a663','#779567')))
    p.box(0,base,720,base+r,'#668351')


def _tree(p,x,y,s):
    p.poly([(x-21*s,y),(x-8*s,y-121*s),(x+10*s,y-121*s),(x+12*s,y-10*s),(x+22*s,y)],'#765240')
    p.line([(x,y-45*s),(x+42*s,y-111*s)],'#795640',6*s)
    for dx,dy,r,c in ((-33,132,48,'#617c50'),(35,137,52,'#7f9957'),(-16,179,56,'#91a65f'),
                       (25,176,38,'#a7b66b'),(-47,149,29,'#77964f')):
        p.dot(x+dx*s,y-dy*s,r*s,c)
    p.dot(x+4*s,y,40*s,(67,61,41,42),5*s)


def _panel(p,x,y,w,h,text,ink='#fff1c7',paint='#34665f'):
    l,r=x-w/2,x+w/2
    p.shade(l,y,r,y+h,19)
    p.box(l,y,r,y+h,paint)
    p.line([(l+5,y+5),(r-5,y+5),(r-5,y+h-5),(l+5,y+h-5),(l+5,y+5)],(251,233,191,126),1.5)
    p.label(x,y+h*.51,text,int(h*.61),ink,w-25)


def _track(p,time,title,phase):
    _sky(p,time)
    _hedge(p,350,35)
    # Green wire fence, distant goal and terraced spectator stands.
    for x in range(-70,735,17):
        p.line([(x,244),(x+80,361)],(53,93,81,50),1.3)
        p.line([(x,361),(x+80,244)],(53,93,81,50),1.3)
    for x in range(0,750,80):
        p.box(x,238,x+5,386,'#55796c')
    p.box(0,240,720,244,'#55796c')
    p.box(0,378,720,1280,'#97af69')
    for i in range(5):
        y=304+18*i
        end=250+18*i
        p.box(0,y,end,y+17,'#b7afa0')
        p.box(0,y,end,y+4,'#efdab3')
        for x in range(8,end-12,26):
            p.box(x,y-8,x+18,y-1,'#c86047' if i%2 else '#3d796f')
    if title:_panel(p,132,204,208,55,title)
    p.poly([(437,405),(437,289),(626,289),(657,402)],(237,232,202,31))
    for i in range(15):
        x=441+13*i
        p.line([(x,290),(x,403)],(249,240,206,148),1.2)
    for y in range(298,404,14):
        p.line([(439,y),(624,y)],(249,240,206,148),1.1)
    p.line([(437,404),(437,289),(626,289),(626,404),(657,402),(626,289)],'#fff0cb',6)
    # The curve opens toward the camera, lane gaps widening near the children.
    p.poly([(0,458),(345,467),(722,491),(722,1280),(0,1280)],'#b9634b')
    for i in range(7):
        curve=[]
        for x in range(-8,730,8):
            y=466+39*i+18*i*i+(.16+.055*i)*x*x/720
            curve.append((x,y))
        p.line(curve,'#f2d8af',3.5+.58*i)
    for x,y in ((67,445),(624,467)):
        p.box(x-17,y-3,x+17,y+2,'#9c5137')
        p.poly([(x-12,y),(x-3,y-40),(x+3,y-40),(x+12,y)],'#ec8b46')
        p.box(x-8,y-19,x+8,y-11,'#fff4d4')
    p.line([(x,109+97*sin(x/720*3.14)) for x in range(0,721,8)],'#715c45',2)
    for i,x in enumerate(range(-4,720,56)):
        y=109+97*sin(x/720*3.14)
        k=sin(phase*tau+.02*x)
        p.poly([(x,y),(x+45,109+97*sin((x+45)/720*3.14)),(x+20+8*k,y+59+4*k)],
               ('#bf503f','#e6b251','#f7e3af','#418582')[i%4])


def _grove(p,time,title,phase):
    _sky(p,time,False)
    # A sunlit brick cloister seen through the tree.
    p.box(228,172,720,452,'#ce8965')
    for x in range(281,795,102):
        p.dot(x,306,42,'#7f7562',64)
        p.box(x-42,306,x+42,435,'#7f7562')
        p.dot(x+6,323,37,'#afc6b0',58)
        p.box(x-31,323,x+43,432,'#afc6b0')
        p.box(x-53,294,x-39,310,'#efd4a4')
    p.box(206,171,720,186,'#984c37')
    p.box(210,189,720,196,'#e4bb87')
    _hedge(p,416,41)
    p.box(0,430,720,1280,'#98a864')
    p.poly([(720,474),(507,481),(249,521),(0,560),(0,1280),(720,1280)],'#d5bd8e')
    p.dot(168,563,386,(101,109,61,43),80)
    for _ in range(31):
        x=p.r.randrange(0,706)
        y=p.r.randrange(525,935)
        p.dot(x,y,p.r.randint(17,96),(89,107,55,18),p.r.randint(4,18))
    p.poly([(0,554),(65,481),(73,275),(6,167),(0,96),(118,248),(171,0),(216,0),(162,222),
            (321,117),(341,129),(163,306),(154,480),(205,522),(265,544),(154,537),(139,568),(78,552)],'#744d35')
    p.line([(46,521),(107,469),(124,268),(176,108)],'#8a5d3f',14)
    p.line([(117,526),(140,470),(144,317),(170,270),(247,190)],'#5c402f',4.5)
    for x,y,r,c in ((52,132,124,'#4d744f'),(147,100,116,'#688b51'),(232,53,119,'#82a057'),
                    (347,24,119,'#65874b'),(441,6,101,'#93ac5d'),(536,4,71,'#abb85f'),
                    (685,47,118,'#6f9454'),(625,14,68,'#88a652'),(300,111,68,'#91a95e')):
        p.dot(x,y,r,c)
    for _ in range(56):
        x=p.r.randrange(720)
        y=p.r.randrange(139 if x<347 else 68)
        p.leaf(x,y,p.r.randrange(6,22),p.r.choice(('#acc165','#80a353','#638342')),'#99ab61',p.r.uniform(-2,2))
    # Bench with cast iron feet, bolts and slatted shadow.
    p.dot(459,583,216,(99,58,31,39),22)
    for x in (321,572):
        p.line([(x,409),(x,563),(x+11,578),(x+25,578)],'#3f594b',12)
        p.line([(x-12,514),(x-27,585),(x-39,585)],'#395645',12)
    for y in (412,446,480):
        p.box(276,y,620,y+28,'#92502f')
        p.box(276,y,620,y+22,'#b7703e')
        p.box(276,y,620,y+3,'#e3a85d')
        for x in (321,572):p.dot(x,y+10,3,'#70412e')
    p.poly([(276,512),(621,512),(639,535),(258,535)],'#cc8a53')
    p.box(258,535,639,546,'#714031')
    if title:_panel(p,495,204,204,47,title)
    for i,(x,y) in enumerate(((65,301),(370,202),(631,320),(174,690),(629,889))):
        a=tau*phase+i
        p.leaf(x+12*sin(a),y+6*cos(2*a),13,'#cb9637','#91683b',.7*sin(a)+i)


def _stop(p,time,title,phase):
    _sky(p,time)
    _hedge(p,390,26)
    p.box(0,402,720,539,'#77878a')
    for x in range(0,722,102):p.box(x,448,x+60,453,'#e0d4b4')
    _paving(p,503,'#b0b5ad')
    # Distant bus on the road behind the translucent panels.
    bx=-72+8*sin(phase*tau)
    p.dot(bx+194,412,211,(29,51,52,50),8)
    for x in (bx+65,bx+302):
        p.dot(x,380,32,'#384345')
        p.dot(x,380,16,'#8d9a99')
        p.ring(x,380,12,'#505c5c',2)
    p.box(bx,232,bx+363,376,'#e0d9bb')
    p.box(bx,319,bx+363,362,'#c06444')
    for i in range(6):
        x=bx+11+57*i
        p.box(x,244,x+50,310,'#43646c')
        p.box(x,258,x+50,260,'#adc6c0')
        p.poly([(x,275),(x+27,245),(x+45,245),(x,296)],(234,241,216,52))
    p.box(bx+283,244,bx+309,365,'#49626c')
    for x in (bx+24,bx+333):
        p.dot(x,334,12,(255,206,111,59))
        p.dot(x,334,6,'#ffe1a3')
    p.box(35,131,525,476,(124,175,172,99))
    for x in (47,291,517):
        p.box(x-7,104,x+8,535,'#3b5e5e')
        p.box(x-5,105,x-1,535,'#76958b')
        p.box(x-14,526,x+14,541,'#385552')
    p.poly([(0,84),(519,84),(558,138),(-20,138)],'#55867c')
    p.box(0,134,558,150,'#345459')
    for x in (93,348):p.box(x,150,x+113,154,'#fff5ca')
    p.poly([(95,155),(1,500),(327,500),(202,155)],(255,245,196,21))
    p.box(32,466,539,480,'#456766')
    p.box(330,210,481,383,'#f0dfbd')
    p.box(330,210,481,243,'#47796b')
    p.label(407,225,'公交线路',20,'#fff7dc')
    for i,c in enumerate(('#b8543f','#c8974b','#517f69')):
        y=274+i*36
        p.line([(345,y),(462,y)],c,3)
        for j in range(5):
            p.dot(345+j*29,y,5,c)
            p.dot(345+j*29,y,2,'#f8e6ba')
    p.box(598,139,611,558,'#425b5d')
    p.dot(604,156,73,'#315d5d')
    p.ring(604,156,68,'#f4e7c7',2)
    # A bus pictogram stays legible in a long shot.
    ivory,green='#ffefcb','#315d5d'
    for x in (578,630):
        p.box(x-6,184,x+6,196,ivory)
        p.dot(x,196,6,ivory)
    p.poly([(566,184),(566,129),(571,117),(581,113),(627,113),
            (637,117),(642,129),(642,184),(637,190),(571,190)],ivory)
    p.box(587,119,621,124,green)
    p.box(573,130,635,160,green)
    p.line([(604,130),(604,160)],ivory,3)
    p.box(590,174,618,178,green)
    for x in (579,629):p.dot(x,176,6,green)
    p.box(555,246,654,372,'#355e5d')
    p.box(560,252,649,366,'#f4ecd0')
    p.label(604,281,'三路',24,'#c8593d')
    p.label(604,333,'六路',24,'#336858')
    for _ in range(51):
        x,y=p.r.randrange(58,276),p.r.randrange(166,425)
        if time=='rain':
            p.line([(x,y),(x-2,y+8)],(250,254,240,99),1.4)
            p.dot(x-2,y+9,1.8,(246,248,230,124))


def _shop(p,time,title,phase):
    p.box(0,0,720,544,'#cb9965')
    _paving(p,537,'#ceb594',250)
    p.box(21,145,684,536,'#683d2c')
    p.box(35,154,417,409,'#805741')
    for row,b in enumerate((270,385)):
        for i in range(7):
            x=45+i*53
            h=p.r.randrange(48,77)
            c=p.r.choice(('#d5af59','#cc6850','#648f82','#74939d','#e6cd95'))
            if row and i%2:
                for k in range(5):
                    xx=x+k*8
                    p.line([(xx,b-25),(xx+(k-2)*4,b-h-20)],('#c66551','#7ca1a3','#e6bf64','#68937b','#cb7557')[k],6)
                p.poly([(x-4,b-45),(x+39,b-45),(x+32,b),(x+3,b)],c)
            else:
                p.box(x,b-h,x+40,b,c)
                p.box(x+3,b-h,x+6,b,(50,40,19,70))
                p.box(x+12,b-h+11,x+35,b-h+25,'#f5e6c7')
                p.line([(x+14,b-h+18),(x+32,b-h+18)],'#94774f',1.3)
        p.box(32,b,425,b+13,'#643b2d')
        p.box(32,b,425,b+4,'#bd8762')
    p.box(0,393,443,520,'#4f796c')
    p.box(0,391,443,407,'#d5a262')
    for x in range(22,434,39):p.box(x,407,x+2,520,'#446458')
    p.box(458,134,658,523,'#a66841')
    p.box(469,146,644,407,'#688688')
    p.poly([(470,283),(593,149),(644,149),(471,353)],(255,248,217,46))
    p.box(554,146,562,408,'#a96540')
    p.box(468,261,645,269,'#a96540')
    p.box(475,435,635,504,'#864c33')
    p.dot(622,397,9,'#ead496')
    p.line([(552,190),(478,267),(623,267),(552,190)],'#71533e',2)
    _panel(p,550,255,145,49,'营业中',paint='#b8543e')
    for x in range(-30,730,57):
        col='#c5533c' if ((x+30)//57)%2 else '#ffedca'
        p.poly([(x,62),(x+57,62),(x+55,153),(x-2,153)],col)
        p.dot(x+26,151,28,col,20)
    _panel(p,330,9,338,69,title or '文具店')
    # A crate of rolled maps and folded umbrellas by the entrance.
    p.dot(674,557,58,(87,51,26,49),11)
    for i,c in enumerate(('#b9614d','#daae59','#50907b','#406d9c')):
        x=648+i*18
        y=346+16*(i%2)
        p.line([(x,y+60),(x,y),(x+7,y-7),(x+14,y-2),(x+14,y+8)],'#4f4139',5)
        p.poly([(x-11,y+29),(x+12,y+29),(x+6,y+153),(x,y+181)],c)
        p.box(x-9,y+69,x+10,y+76,'#edd3a0')
    p.poly([(632,451),(732,451),(715,557),(648,557)],'#855338')
    p.box(631,447,731,463,'#b57945')


def _crossing(p,time,title,phase):
    _sky(p,time)
    _hedge(p,353,34)
    for x in (99,513):_tree(p,x,411,.83)
    p.box(0,397,720,441,'#cab996')
    p.box(0,435,720,450,'#95816d')
    p.box(0,451,720,1280,'#858e8b')
    for j in range(7):
        y=470+30*j+12*j*j
        x=369-15*j
        w=132+40*j
        h=15+12*j
        p.poly([(x-w,y),(x+w,y),(x+w+8,y+h),(x-w-29,y+h)],
               (252,237,199,157) if time!='rain' else (225,228,207,135))
    for x in (-22,605):
        p.box(x,595,x+164,600,'#dec077')
        p.box(x,616,x+164,621,'#dec077')
    p.box(85,115,100,433,'#425b5b')
    p.box(42,108,146,319,'#364548')
    for y,c in ((163,'#75504a'),(261,'#80d2a2')):
        p.dot(94,y,42,'#213935')
        p.dot(94,y-17,7,c)
        p.line([(94,y-6),(94,y+7),(80,y+21)],c,7)
        p.line([(94,y+7),(107,y+23)],c,6)
        p.line([(78,y+5),(94,y-4),(109,y+2)],c,5)
    p.box(619,149,632,430,'#49585a')
    p.poly([(625,88),(543,235),(707,235)],'#b24737')
    p.poly([(625,117),(567,219),(683,219)],'#f6e8bb')
    for x,y in ((611,178),(642,169)):
        p.dot(x,y-9,7,'#4f4540')
        p.line([(x,y),(x,y+11),(x-11,y+24)],'#4f4540',6)
        p.line([(x-11,y+11),(x,y+4),(x+11,y+12)],'#4f4540',4)
        p.line([(x,y+11),(x+12,y+24)],'#4f4540',5)
    _panel(p,623,247,159,48,title or '学校路段')
    for x in (183,492):
        p.box(x-8,365,x+8,438,'#b75a41')
        p.box(x-8,379,x+8,389,'#f7e3bf')
        p.dot(x,365,8,'#dfac59',4)
    p.line([(-8,37),(129,61),(344,83),(573,76),(731,54)],'#506466',2)
    for x in (183,217,468):
        y=65 if x<310 else 79
        p.dot(x,y-8,11,'#4d6060',7)
        p.dot(x+9,y-14,5,'#4d6060')
        p.line([(x-8,y-6),(x-23,y-15)],'#4d6060',4)


def _notice(p,time,title,phase):
    _sky(p,time,False)
    for x in (5,122,634,719):_tree(p,x,460,1.8)
    _hedge(p,447,33)
    _paving(p,482,'#d4bf9c')
    for x in (96,613):
        p.box(x-9,98,x+16,553,'#4d5e52')
        p.box(x-6,100,x,546,'#708170')
        p.box(x-16,540,x+22,555,'#46584e')
    p.shade(53,133,662,424)
    p.box(53,133,662,424,'#764d34')
    p.box(65,146,650,412,'#ac7549')
    for _ in range(600):p.dot(p.r.randint(68,646),p.r.randint(150,410),1,(65,34,17,49))
    for j,(x,y,w,h) in enumerate(((84,183,129,201),(227,169,206,221),(456,186,172,94),(470,292,151,97))):
        p.shade(x,y,x+w,y+h,18)
        p.box(x,y,x+w,y+h,('#edddb6','#faf0d3','#bacfc2','#edd0a1')[j])
        p.dot(x+w/2,y+6,4,'#a94436')
        if j==1:
            p.label(x+w/2,y+47,title or '校园公告',31,'#923d32',176)
            for i in range(5):
                p.line([(x+26,y+86+18*i),(x+p.r.randrange(135,181),y+86+18*i)],'#908367',2)
            p.ring(x+153,y+179,23,'#bf624f',2)
            p.star(x+153,y+179,10,'#bf624f')
        elif j==0:
            p.leaf(x+65,y+50,40,'#b96742','#f0bd73')
            for yy in range(y+108,y+h-13,16):p.box(x+18,yy,x+110,yy+1,'#9b7a56')
        else:
            for i in range(4):p.box(x+17,y+29+13*i,x+w-18-i*5,y+30+13*i,'#81755c')
    p.poly([(20,140),(359,31),(701,140)],'#435f50')
    p.line([(10,141),(359,28),(710,141)],'#6c856c',12)
    p.box(18,135,702,150,'#334f46')
    p.leaf(359,98,37,'#f8d18f','#7a5436')
    for side in (-1,1):
        p.line([(359+side*51,104),(359+side*144,104)],'#d4bc84',3)
        p.dot(359+side*155,104,4,'#d4bc84')
    for x in (23,48,654,685,707):p.flower(x,p.r.randint(439,465),10,'#fde5b2')


def _stairs(p,time,title,phase):
    p.box(0,0,720,550,'#ead4ad')
    p.box(0,293,720,535,'#86a397')
    _paving(p,537,'#c8b89e')
    # High frosted glazing, diagonal cast of the landing on the tiled floor.
    p.shade(258,-12,665,333)
    p.box(258,0,665,333,'#715946')
    p.box(269,0,655,322,'#a4c2c1')
    for x in (310,438,598):
        p.dot(x,260,35,'#839c78',61)
        p.box(x-3,283,x+3,322,'#75604b')
    p.poly([(270,177),(463,0),(548,0),(270,257)],(250,245,207,86))
    for x in (392,523):p.box(x,0,x+10,324,'#89674c')
    for y in (83,238):p.box(269,y,655,y+9,'#89674c')
    p.poly([(0,0),(80,0),(584,536),(0,536)],'#8a9a86')
    for i in range(13):
        x=432-39*i
        y=497-39*i
        p.poly([(x,y),(x+93,y),(x+135,y+40),(x+39,y+40)],'#6b8075')
        p.box(0,y,x+42,y+40,'#9b8a75')
        p.box(0,y,x+42,y+9,'#ede0b5')
        p.box(0,y+9,x+42,y+12,'#816f5d')
        p.box(x+17,y-123,x+23,y,'#40595a')
    p.line([(-12,-80),(486,411),(519,413)],'#524838',18)
    p.line([(-12,-87),(486,404),(519,406)],'#906448',8)
    p.box(505,405,519,543,'#40595a')
    p.dot(512,406,13,'#865035')
    _panel(p,619,362,144,63,title or '二楼')
    p.poly([(425,536),(612,536),(213,964),(0,971),(0,841)],(255,233,173,58))
    p.poly([(539,536),(552,536),(87,977),(65,977)],(85,79,56,29))


def _lunch(p,time,title,phase):
    p.box(0,0,720,528,'#e9cb9c')
    p.box(0,306,720,531,'#7c9c8a')
    _paving(p,502,'#d8bb92')
    for x in (-95,382):
        p.box(x,81,x+424,301,'#916446')
        p.box(x+11,92,x+412,291,'#b5d4cf')
        for xx in range(x+54,x+376,85):
            p.dot(xx,260,38,'#91a859',30)
            p.dot(xx+7,234,31,'#adb264',37)
        for xx in range(x+104,x+382,104):p.box(xx,81,xx+10,301,'#a37749')
        p.box(x,146,x+424,152,'#a37749')
    # The counter is visible across the dining room, between two hanging lights.
    p.shade(161,83,541,368)
    p.box(161,83,541,368,'#824835')
    p.box(173,120,529,336,'#705d48')
    p.box(174,156,528,281,'#a88d67')
    p.box(183,167,516,270,'#826749')
    _panel(p,351,56,343,76,title or '免费午餐',paint='#a54737')
    for i,txt in enumerate(('米饭','时蔬','鸡腿')):
        x=245+105*i
        p.box(x-40,155,x+40,217,'#f5e3b6')
        p.label(x,187,txt,29,'#683f2e',73)
        p.dot(x,158,3,'#b65138')
        for j in range(8):
            p.dot(x+p.r.randrange(-24,26),p.r.randrange(272,286),p.r.randrange(7,14),
                  ('#ffefcf','#799057','#cc7843')[i])
        p.poly([(x-44,282),(x+44,282),(x+34,318),(x-34,318)],'#a3aea1')
        p.box(x-44,282,x+44,290,'#d2d5c1')
        p.line([(x+9*sin(j*.57+tau*phase),270-4*j) for j in range(12)],(253,248,218,157),2.8)
    p.box(154,317,546,333,'#d3ae73')
    p.box(154,334,546,341,'#74482e')
    for x in (99,578):
        p.line([(x,0),(x,122)],'#6c4b34',3)
        p.dot(x,123,54,'#af503d',38)
        p.box(x-56,119,x+56,136,'#bf5e42')
        p.dot(x,136,56,'#fbe0aa',10)
        p.poly([(x-44,140),(x+44,140),(x+186,535),(x-186,535)],(255,237,178,34))
    for x,y,s in ((84,376,.7),(610,376,.7),(367,428,.85),(45,546,1.08),(730,547,1.08)):
        for dx in (-110,110):
            xx=x+dx*s
            p.line([(xx,y+5),(xx,y+111*s)],'#486058',9*s)
            p.line([(xx-21*s,y+108*s),(xx+21*s,y+108*s)],'#486058',8*s)
        p.poly([(x-120*s,y-70*s),(x+120*s,y-70*s),(x+156*s,y),(x-156*s,y)],'#e8d2aa')
        p.box(x-156*s,y,x+156*s,y+12*s,'#a87854')
        p.box(x-139*s,y+54*s,x+139*s,y+69*s,'#628774')
        for dx in (-65,58):
            xx=x+dx*s
            p.dot(xx,y-27*s,48*s,'#b9bca8',12*s)
            p.dot(xx,y-36*s,33*s,'#fbefcb',19*s)
            p.poly([(xx-34*s,y-40*s),(xx+34*s,y-40*s),(xx+21*s,y-19*s),(xx-21*s,y-19*s)],'#9ab6b0')
            p.box(xx-33*s,y-40*s,xx+33*s,y-36*s,'#f8efd7')
            for k in range(2):
                p.line([(xx-7+16*k+5*sin(i*.45+k+tau*phase),y-(54+4*i)*s) for i in range(11)],
                       (255,249,228,143),2.3)


def _library(p,time,title,phase):
    p.box(0,0,720,562,'#bba682')
    p.box(0,519,720,1280,'#c59c73')
    for y in range(523,1280,72):
        p.box(0,y,720,y+2,(86,55,32,58))
        p.box(0,y+3,720,y+4,(240,207,162,79))
        for x in range((y//72)%2*131,720,260):p.box(x,y,x+1,y+72,(103,65,46,47))
    p.dot(471,182,136,'#654835',151)
    p.dot(471,182,125,'#b6d3cf',140)
    p.box(346,174,595,183,'#9c7356')
    p.box(466,39,477,322,'#9c7356')
    p.poly([(450,326),(577,275),(264,873),(0,991),(0,735)],(254,240,184,59))
    for x,w in ((-33,347),(617,180)):
        p.shade(x,27,x+w,537)
        p.box(x,27,x+w,537,'#855132')
        p.box(x+12,45,x+w-12,519,'#543b2e')
        for y in range(131,519,96):
            xx=x+17
            while xx<x+w-30:
                width=p.r.randrange(10,22)
                height=p.r.randrange(41,82)
                p.box(xx,y-height,xx+width-2,y,p.r.choice(('#4e7f75','#bc5742','#e1ad65','#d6c39b','#865e54','#597990')))
                p.box(xx+1,y-height+3,xx+width-3,y-height+6,(247,235,186,140))
                p.box(xx+2,y-19,xx+width-4,y-8,'#ddc399')
                xx+=width
            p.box(x+9,y,x+w-9,y+10,'#926343')
            p.box(x+9,y,x+w-9,y+3,'#ba8557')
    _panel(p,152,44,224,65,title or '图书室',paint='#355a52')
    p.box(328,397,606,534,'#966345')
    p.box(321,387,613,404,'#70462f')
    p.box(321,384,613,391,'#d4a45f')
    _panel(p,473,429,180,46,'借阅处',paint='#895236')
    for i,colour in enumerate(('#547578','#b7553f','#dda455')):
        x,y=345+4*i,368-i*15
        p.box(x,y,x+92,y+15,colour)
        p.box(x+5,y+3,x+93,y+12,'#f2e5c5')
    p.box(543,335,552,377,'#987242')
    p.box(517,377,578,384,'#5f4930')
    p.dot(547,321,46,'#32695b',24)
    p.dot(547,335,41,'#f9e49f',8)
    p.poly([(513,334),(577,334),(609,384),(477,384)],(251,230,149,57))


def _clinic(p,time,title,phase):
    p.box(0,0,720,520,'#f1e5cb')
    p.box(0,292,720,520,'#a7c4b5')
    _paving(p,512,'#ccd4c4')
    p.box(0,289,720,294,'#819c8c')
    # Privacy screen with staggered pleats, enamel cabinet and eye chart.
    p.box(0,36,217,43,'#688078')
    for x in range(-4,206,37):
        p.ring(x+12,46,9,'#687b6c',2)
        p.box(x,52,x+37,483,'#739c94')
        p.box(x+5,52,x+34,486,'#94b9ae')
        p.box(x+9,52,x+18,486,'#aecabb')
    _panel(p,350,65,215,66,title or '医务室')
    p.shade(245,159,425,382)
    p.box(245,159,425,382,'#fff3d5')
    for j in range(5):
        n=j+1
        r=15-j*2.1
        for i in range(n):
            x=335+(i-(n-1)*.5)*(2*r+11)
            y=(199,248,288,320,347)[j]
            a=p.r.randrange(4)*tau/4
            def rot(dx,dy):
                return x+r*(dx*cos(a)-dy*sin(a)),y+r*(dy*cos(a)+dx*sin(a))
            p.line([rot(1,-1),rot(-1,-1),rot(-1,1),rot(1,1)],'#344946',r*.4)
            p.line([rot(-1,0),rot(.6,0)],'#344946',r*.4)
    p.shade(463,88,692,517)
    p.box(463,88,692,517,'#789790')
    p.box(474,101,680,490,'#e4ead8')
    for y in (213,306,399):
        p.box(478,y-90,675,y,'#a5b9b2')
        for x in (504,549,599,648):
            h=p.r.randrange(29,62)
            p.box(x-9,y-h-9,x+9,y-h,'#586c68')
            p.box(x-15,y-h,x+15,y-1,p.r.choice(('#edebdb','#9f714c','#f1d298')))
            p.box(x-15,y-h+7,x+15,y-9,'#f7eed3')
            p.box(x-14,y-h+8,x+14,y-h+13,'#5f8e85')
        p.box(478,y,675,y+5,'#e4e8d9')
    p.box(574,112,581,400,'#d9dcca')
    p.dot(576,448,8,'#638077')
    p.box(0,436,310,565,'#a7b8ba')
    p.box(0,436,312,464,'#f7eee0')
    p.box(0,548,314,563,'#789397')
    p.dot(62,431,58,'#fff7e2',23)
    p.line([(274,595),(274,444),(294,423),(386,423),(403,444),(403,589)],'#617e7b',9)
    for x in (304,338,374):p.box(x,425,x+6,542,'#658682')
    p.box(274,534,404,542,'#617e7b')


_PAINT = {
    'track': _track, 'grove': _grove, 'stop': _stop, 'shop': _shop,
    'crossing': _crossing, 'notice': _notice, 'stairs': _stairs,
    'lunch': _lunch, 'library': _library, 'clinic': _clinic,
}


def paint(p,place,time,title,phase):
    """Draw one cached view. Keep particles and rain streaks in the film layer."""
    if place not in _PAINT:raise ValueError('Unknown school setting: '+str(place))
    if title in ('我们班','梧桐小学'):title=''
    _PAINT[place](p,time,title,phase)
    if time=='rain':
        p.box(0,0,720,1280,(52,86,115,56))
        if place in EXTERIOR:
            for x,y,w in ((78,611,96),(488,709,176),(624,879,122),(258,1009,195),(28,1147,89)):
                p.dot(x,y,w,(78,135,151,70),w*.13)
                p.dot(x+w*.6,y+9,w*.58,(109,151,164,73),w*.07)
                for k in range(4):
                    xx=x+p.r.uniform(-.87,.76)*w
                    yy=y+p.r.randint(-8,8)
                    p.box(xx,yy,xx+p.r.randint(12,43),yy+1,(250,248,226,108))
    elif time=='night':
        p.box(0,0,720,1280,(31,44,75,119))
        if place in ('stop','shop','lunch'):
            p.poly([(48,142),(463,141),(720,905),(0,854)],(255,227,151,36))
    elif time=='evening':
        p.box(0,0,720,1280,(183,75,37,43))
        p.poly([(528,0),(720,0),(720,245),(0,954),(0,638)],(248,187,96,47))


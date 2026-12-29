"""Episode 43: the ledger, the unrepaired chair and a transferred armband.

All motions are evaluated from absolute shot time. Feet, palms and props share
the same stage coordinates; no accumulated simulation or random frame jitter.
"""
from functools import lru_cache
from math import sin, cos, pi, tau, hypot
from pathlib import Path
import json
import os
from PIL import Image, ImageDraw
from puppets import CAST, person, desk, chair
from stage41 import pose, shade, grip, to_camera, elbow_at
from acts17 import _text as label, _stroke as line
from acts09 import ease, dot, star

INK = '#3d3435'
PAPER = '#fff0cf'
RED = '#b64635'
TEAL = '#315e56'
BLUE = '#397996'
GOLD = '#e8b649'
WOOD = '#b47d51'

CUTS = {
    'opening', 'three_rows', 'rule_marks', 'teacher_rule', 'three_pupils',
    'recommend', 'trust', 'new_pen', 'chalk_buy', 'broom_buy', 'curtain_buy',
    'read_prices', 'sign_before', 'horn_plan', 'horn_reason', 'ask_chair',
    'broken_chair', 'later', 'budget', 'three_yuan', 'pen_stops', 'other_two',
    'please_sign', 'answer', 'all_three', 'useful', 'next_day', 'bring_form',
    'change_form', 'reason_read', 'reason_finish', 'teacher_asks', 'tell_later',
    'horn_arrives', 'open_book', 'three_names', 'rain_name', 'girl_shy',
    'girl_explains', 'ask_girl', 'girl_shakes', 'horn_switch', 'hears_name',
    'announcement', 'armband_handoff',
}


def broken_seat(d, x, y, s=1):
    def p(a, b): return x+a*s, y+b*s
    # Uprights connect the backrest to the seat; only the right rear leg is broken.
    line(d, [p(-43,-205),p(-43,-112)], '#674c36', 10*s)
    line(d, [p(44,-200),p(44,-110)], '#674c36', 10*s)
    line(d, [p(-43,-116),p(-48,-16)], '#674c36', 10*s)
    line(d, [p(44,-116),p(48,-43)], '#674c36', 10*s)
    line(d, [p(48,-43),p(38,-37),p(48,-30)], '#d2aa73', 3*s)
    line(d, [p(-33,-112),p(-29,0)], '#66452e', 9*s)
    line(d, [p(32,-108),p(27,-2)], '#66452e', 9*s)
    d.polygon([p(-54,-126),p(54,-119),p(51,-101),p(-56,-109)], fill='#ba8556')
    d.polygon([p(-46,-208),p(47,-201),p(47,-152),p(-47,-159)], fill='#ae774b')
    line(d,[p(-45,-207),p(46,-200)],'#d4aa77',4*s)
    for a in (-34,35): dot(d,*p(a,-183),3*s,'#d7bc8c')
    d.polygon([p(40,-26),p(55,-19),p(74,-13),p(73,-5),p(54,-8),p(35,-18)],fill='#8b5b36')
    for j in range(3):
        line(d,[p(39+j*5,-24+j),p(33+j*4,-33-j*2)],'#d1aa72',2*s)


@lru_cache(maxsize=16)
def room_plate(office=False, afternoon=False, damaged=False, curtains=True):
    im=Image.new('RGBA',(720,1280),'#ead6ae')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,720,85),'#dfc59a')
    for y in (88,91,367): d.line((0,y,720,y),'#c7aa7d',3)
    d.rectangle((0,678,720,1280),'#c39a70')
    d.rectangle((0,677,720,688),'#9a714d')
    for y in range(728,1280,103): d.line((0,y,720,y),'#ae845d',2)
    for j in range(6):
        x=47+132*j
        d.line((x,680,x+82,1280),'#ba926a',2)
    # Consistent left window and warm sidelight across every classroom cut.
    d.rectangle((30,169,231,556),'#9f7851')
    d.rectangle((42,181,220,542),'#afcfca' if not afternoon else '#d9cda1')
    d.polygon([(45,391),(99,300),(174,358),(218,280),(218,541),(45,541)],fill='#88a486')
    d.rectangle((121,181,130,544),'#f2ddb4')
    d.rectangle((42,349,220,359),'#f2ddb4')
    d.rectangle((24,546,238,562),'#c49a65')
    if curtains and not office:
        # The purchased green striped curtains persist in all later classroom cuts.
        line(d,[(15,157),(248,157)],'#66513a',6)
        for left in (20,194):
            d.polygon([(left,170),(left+48,170),(left+42,337),
                       (left+49,550),(left-3,550)],fill='#6e9c84')
            for j in range(4):
                xx=left+4+j*12
                line(d,[(xx,172),(xx-2,335),(xx+1,547)],'#8bb097',5)
            line(d,[(left-1,340),(left+43,340)],'#d1b579',6)
    d.polygon([(232,548),(475,678),(653,1123),(431,1123)],fill='#d0af7d')
    if office:
        d.rectangle((310,180,645,513),'#b18d5e')
        d.rectangle((320,190,635,503),PAPER)
        label(d,477,231,'班级事务',31,TEAL)
        for j in range(4):
            d.rectangle((345,273+j*49,373,297+j*49),outline='#9d8460',width=2)
            line(d,[(392,287+j*49),(604,287+j*49)],'#cbb28b',3)
        d.rectangle((557,538,684,680),'#94734e')
        for j in range(7):
            x=565+j*15
            d.rectangle((x,559-(j%3)*9,x+11,637),('#47766b','#a6543d','#bf9c52')[j%3])
    else:
        d.rectangle((274,176,681,486),'#9e714b')
        d.rectangle((284,187,671,474),'#365b4e')
        for j in range(17):
            x,y=294+(j*73)%341,209+(j*53)%237
            d.line((x,y,x+31+(j%4)*9,y+1),'#426453',2)
        d.rectangle((272,477,687,490),'#bf9460')
        d.rectangle((593,464,635,476),PAPER)
        d.rectangle((642,468,669,476),'#d69766')
        for x in (75,301):
            chair(im,x,658,.72)
            desk(im,x,658,.72,'book')
        if damaged:
            broken_seat(d,623,672,.76)
            d.ellipse((477,671,564,682),'#a47f55')
    # A clock gives the next-day cut a concrete change without an intertitle.
    dot(d,650,115,39,'#956e47')
    dot(d,650,115,33,PAPER)
    for j in range(12):
        a=j*tau/12
        line(d,[(650+27*sin(a),115-27*cos(a)),(650+30*sin(a),115-30*cos(a))],INK,1)
    line(d,[(650,115),(631,106) if not afternoon else (668,126)],INK,4)
    line(d,[(650,115),(650,88) if not afternoon else (624,115)],INK,3)
    dot(d,650,115,4,RED)
    return im


def room(im, *, office=False, afternoon=False, damaged=False,curtains=True,t=0):
    im.paste(room_plate(office,afternoon,damaged,curtains))
    if damaged and not office:
        person(im,522,674,'fat',.76,'stand','worry',t*.11,t=t,gaze=-.7)
        desk(im,520,674,.73,'book')


def table_surface(im):
    im.paste('#b78259',(0,0,720,1280))
    d=ImageDraw.Draw(im)
    for y in range(0,1280,147):
        d.rectangle((0,y,720,y+146),('#b98256','#c18e61')[y//147%2])
        d.line((0,y,720,y),'#986a47',3)
        for j in range(7):
            x=33+(j*113+y*3)%650
            d.arc((x-54,y+32,x+53,y+87),175,335,fill='#ad784e',width=2)
    return d


def pencil(d,x,y,s=1,angle=-.7):
    # x,y is the actual nib; fingers and paper strokes reference this point.
    def p(a,b): return x+s*(a*cos(angle)-b*sin(angle)),y+s*(a*sin(angle)+b*cos(angle))
    d.polygon([p(0,0),p(10,-25),p(2,-25)],fill='#d8ba83')
    d.polygon([p(3,-17),p(10,-25),p(10,-111),p(2,-111),p(2,-25)],fill=BLUE)
    line(d,[p(5,-31),p(5,-102)],'#82bfd2',2*s)
    line(d,[p(2,-109),p(10,-109)],'#e8ca70',4*s)
    d.polygon([p(0,0),p(4,-8),p(1,-9)],fill=INK)


def writing_hand(d,x,y,*,side=1,s=1):
    skin=CAST['me'][0]
    hx,hy=x+31*s,y-43*s
    # A single continuous wrist enters from the near edge of the desk.
    fore=[(hx+side*5*s,hy+12*s),(hx+side*80*s,hy+119*s),
          (hx+side*112*s,hy+107*s),(hx+side*22*s,hy-3*s)]
    d.polygon(fore,fill='#e6a36f')
    line(d,[(hx+side*73*s,hy+106*s),(hx+side*107*s,hy+95*s)],'#f1d69b',13*s)
    line(d,[(hx+side*79*s,hy+120*s),(hx+side*115*s,hy+107*s)],'#d99b27',20*s)
    dot(d,hx,hy,29*s,skin,24*s)
    pencil(d,x,y,.91*s,-.35)
    line(d,[(hx-13*s,hy+4*s),(x+14*s,y-21*s),(x+23*s,y-12*s)],skin,14*s)
    line(d,[(hx-7*s,hy+13*s),(x+26*s,y-9*s)],'#d89161',3*s)


def signature(im,x,y,name,fraction=1,size=35):
    d=ImageDraw.Draw(im)
    from acts09 import font
    face=font(size)
    box=d.textbbox((0,0),name,font=face)
    w,h=box[2]-box[0],box[3]-box[1]
    ink=Image.new('RGBA',(w+10,h+12))
    ImageDraw.Draw(ink).text((4-box[0],4-box[1]),name,font=face,fill='#355c79')
    reveal=round((w+10)*min(1,max(0,fraction)))
    if reveal:
        im.alpha_composite(ink.crop((0,0,reveal,h+12)),(round(x),round(y-h/2)))
    return x+reveal,y+h*.36


def ledger(im,kind='horn',third='',fraction=1):
    d=table_surface(im)
    d.rounded_rectangle((89,213,638,864),14,fill='#674b3a')
    d.rounded_rectangle((102,204,630,851),11,fill=TEAL)
    d.rectangle((115,215,617,831),fill=PAPER)
    d.rectangle((115,215,136,831),fill='#e8d4ac')
    for y in range(244,826,58):
        d.ellipse((117,y,128,y+11),fill='#bbac87')
    label(d,376,266,'班费购置申请',38,TEAL)
    d.line((159,306,588,306),'#b59b70',2)
    item,price={'chalk':('粉笔','12 元'),'broom':('扫把','20 元'),
                'curtain':('窗帘','90 元'),'horn':('扩音喇叭','130 元'),
                'rule':('物品','金额')}[kind]
    label(d,225,352,'购置',27,'#977e5a')
    label(d,426,352,item,39,INK)
    label(d,225,414,'金额',27,'#977e5a')
    label(d,426,414,price,39,RED)
    if kind=='horn':
        label(d,378,472,'现有 133 元 · 购后余 3 元',25,INK)
    else:
        label(d,378,472,'同意购置请依次签名',26,'#927654')
    names=['阿远','小红',third]
    for j in range(3):
        y=553+95*j
        d.rounded_rectangle((160,y-28,582,y+45),5,outline='#c3ab83',width=2)
        label(d,218,y+7,'监督员',22,'#9b825d')
        label(d,276,y+7,str(j+1),25,'#9b825d')
        if kind=='rule':
            if j<fraction:
                line(d,[(354,y+7),(370,y+25),(409,y-7)],TEAL,7)
        elif names[j]:
            signature(im,339,y+8,names[j],fraction if j==2 else 1)
    return d


def megaphone(d,x,y,s=1,live=False):
    def p(a,b): return x+a*s,y+b*s
    d.polygon([p(-27,21),p(-6,21),p(-8,60),p(-27,63)],fill='#883e32')
    d.polygon([p(-24,27),p(-12,28),p(-14,53),p(-25,56)],fill='#c37550')
    d.rounded_rectangle((x-65*s,y-18*s,x-14*s,y+19*s),max(1,round(7*s)),fill=RED)
    d.polygon([p(-21,-18),p(68,-49),p(68,49),p(-21,19)],fill='#e3c59a')
    d.polygon([p(-18,-11),p(60,-38),p(60,38),p(-18,11)],fill=PAPER)
    d.ellipse((x+52*s,y-51*s,x+78*s,y+51*s),fill=RED)
    d.ellipse((x+59*s,y-42*s,x+72*s,y+42*s),fill='#6e4737')
    d.ellipse((x+62*s,y-33*s,x+69*s,y+33*s),fill='#3f4036')
    d.rectangle((x-44*s,y-23*s,x-26*s,y-17*s),fill=GOLD if live else '#624c3c')
    line(d,[p(-54,22),p(-68,47),p(-55,92),p(-24,87)],'#75563b',3*s)


def pupil(im,x,y,who,s,t,*,mood='neutral',eyes=0,jaw=0,badge=False,hands=None,**kw):
    shade(im,x,y+2,49*s)
    palms=pose(im,x,y,who,s,t,mood=mood,eyes=eyes,jaw=jaw,badge=False,hands=hands,**kw)
    if badge:
        # Paint the removable cuff over the sleeve, following the same shoulder
        # and elbow construction as the shared puppet. It must not hide under it.
        seed=sum((j+1)*ord(c) for j,c in enumerate(who))%113
        phase=tau*(t/(2.65+(seed%7)*.13)+seed/113)
        w=46 if who=='fat' else 36
        v=sin(phase); shift=sin(phase*.5-.72)
        bx=2.2*v+1.05*shift+kw.get('sway',0)
        by=2.2*cos(phase-.45)+kw.get('dip',0)+2.2*kw.get('pulse',0)
        bend=1.65*sin(phase-.3)+.74*shift+kw.get('bend',0)+2.4*kw.get('pulse',0)
        if kw.get('step') is not None:
            a=tau*kw['step']; weight=kw.get('weight',1)
            by+=weight*(2.5*cos(2*a-.53)-1.6)
            bx+=weight*2.4*sin(a-.27);bend+=weight*1.6*sin(a-.66)
        a=bend*pi/180
        shoulder=(bx+(-w-1)*cos(a)+66*sin(a),by-92+(-w-1)*sin(a)-66*cos(a))
        elbow=(shoulder[0]-(5+1.6*v),shoulder[1]+29)
        if hands and -1 in hands:elbow=elbow_at(shoulder,hands[-1],-1)
        dx,dy=elbow[0]-shoulder[0],elbow[1]-shoulder[1]
        length=max(1,hypot(dx,dy));nx,ny=dy/length,-dx/length
        points=[]
        for along,across in ((.14,-12.5),(.14,12.5),(.73,12.5),(.73,-12.5)):
            points.append((x+s*(shoulder[0]+along*dx+across*nx),
                           y+s*(shoulder[1]+along*dy+across*ny)))
        d=ImageDraw.Draw(im);d.polygon(points,fill=RED)
        cx=x+s*(shoulder[0]+.43*dx);cy=y+s*(shoulder[1]+.43*dy)
        star(d,cx,cy,5*s,PAPER)
        if hands and 1 in hands and hands[1][0]<-20 and hands[1][1]<-135:
            grip(d,*palms[1],s,who,1)
    return palms


def document(d,x,y,s=1,title='调整申请'):
    d.rectangle((x-67*s+4,y-86*s+6,x+67*s+4,y+86*s+6),fill='#9d774e')
    d.rectangle((x-67*s,y-86*s,x+67*s,y+86*s),fill=PAPER)
    label(d,x,y-49*s,title,round(21*s),TEAL)
    for j in range(4):
        line(d,[(x-47*s,y+(-14+j*20)*s),(x+46*s,y+(-14+j*20)*s)],'#b9a181',2*s)


def conversation(im,k,t,u,v):
    damaged=k in {'horn_plan','horn_reason','ask_chair','later','girl_shy',
                  'girl_explains','ask_girl','girl_shakes'}
    right='girl' if k.startswith('girl_') or k=='ask_girl' else 'mint'
    room(im,afternoon=k in {'girl_shy','girl_explains','ask_girl','girl_shakes'},
         damaged=damaged,curtains=k not in {'recommend','trust'},t=t)
    speaker='mint' if k in {'trust','horn_reason','later'} else (
        'girl' if k=='girl_explains' else 'me' if k in {'ask_chair','ask_girl'} else '')
    pulse=sin(pi*ease(u,.12,.79))
    me_hands={1:(65+14*pulse,-121-22*pulse)} if speaker=='me' else None
    q=ease(u,.24,.71)
    me_mood='happy' if k in {'recommend','trust'} else 'worry'
    palms=pupil(im,193,875,'me',1.66,t,mood=me_mood,eyes=.78,jaw=v if speaker=='me' else 0,
                badge=True,hands=me_hands,nod=.24*sin(pi*q) if k=='trust' else 0,
                lookdown=.35 if k in {'girl_shy','girl_explains'} else 0)
    eyes=-.86
    if k=='girl_shakes':
        eyes=-.5+.22*sin(3*pi*ease(u,.12,.76))
    rhs={-1:(-65-10*pulse,-122-20*pulse)} if speaker==right else None
    pupil(im,527,866,right,1.62,t+.63,mood='shy' if right=='girl' else 'neutral',
          eyes=eyes,jaw=v if speaker==right else 0,hands=rhs,
          tilt=5.2*sin(3*pi*ease(u,.12,.76)) if k=='girl_shakes' else 0,
          lookdown=.8*(1-ease(u,.48,.88)) if right=='girl' else 0)
    if k in {'horn_plan','horn_reason'}:
        d=ImageDraw.Draw(im)
        d.rounded_rectangle((315,546,432,672),9,fill=PAPER)
        megaphone(d,368,601,.49)
        label(d,372,653,'130 元',16,RED)
    if k=='ask_chair':
        # The child's glance moves to the same rear-right chair seen in the insert.
        pass


def office_scene(im,k,t,u,v):
    room(im,office=True,t=t)
    q=ease(u,.05,.64)
    x=144+93*q if k=='bring_form' else 237
    px=322+21*ease(u,.45,.87)
    py=644-9*sin(pi*q)
    if k=='bring_form':
        moving=1-ease(u,.42,.69)
        hands={1:((px-37-x)/1.47,(py+28-876)/1.47)}
        pupil(im,x,876,'mint',1.47,t,mood='neutral',eyes=.83,hands=hands,
              step=(x-144)/(79*1.47),weight=moving)
    else:
        pupil(im,x,876,'mint',1.47,t,mood='neutral',eyes=.81,
              jaw=v if k=='tell_later' else 0,
              hands={1:(52,-116-22*sin(pi*ease(u,.1,.87)))})
    reach=ease(u,.44,.81) if k=='bring_form' else 1
    teacher_hands={-1:(-56-28*reach,-133+4*reach),1:(32,-119)}
    palms=pupil(im,545,873,'teacher',1.76,t+.8,eyes=-.87,mood='worry' if k=='teacher_asks' else 'neutral',
                 jaw=v if k=='teacher_asks' else 0,hands=teacher_hands,
                 lookdown=.45 if k=='bring_form' else 0)
    d=ImageDraw.Draw(im)
    d.polygon([(378,716),(687,716),(714,758),(353,758)],fill='#d3a473')
    d.rectangle((361,758,706,891),fill='#a9774d')
    d.rectangle((371,769,696,780),fill='#c18e5b')
    d.rectangle((385,891,399,1010),fill='#785234')
    d.rectangle((673,891,687,1010),fill='#785234')
    if k=='bring_form':
        document(d,px,py,.92)
        grip(d,px-37,py+28,1.47,'mint',1)
        if reach>.42: grip(d,*palms[-1],1.76,'teacher',-1)
    else:
        document(d,499,721,.54)
        grip(d,*palms[-1],1.76,'teacher',-1)


def form_close(im,k,t,u):
    d=table_surface(im)
    d.rectangle((88,228,644,849),fill='#805d40')
    d.rectangle((79,217,635,837),fill=PAPER)
    label(d,357,282,'班费监督员调整申请',37,TEAL)
    line(d,[(114,326),(595,326)],'#bca17a',2)
    label(d,225,384,'原监督员',29,'#967d58')
    label(d,473,384,'林小满',34,INK)
    label(d,225,455,'调整理由',29,'#967d58')
    label(d,356,534,'课间常去图书角',35,INK)
    label(d,356,599,'不便及时商量事情',34,INK)
    label(d,232,733,'申请人',28,'#967d58')
    signature(im,405,733,'小杰',1,37)
    if k!='change_form':
        y=534 if k=='reason_read' else 599
        a=ease(u,.16,.74)
        line(d,[(178,y+27),(178+356*a,y+27)],RED,3)


def close_ledger(im,k,t,u):
    purchase={'chalk_buy':'chalk','broom_buy':'broom','curtain_buy':'curtain',
              'read_prices':'curtain','sign_before':'curtain'}.get(k,'horn')
    third='小雨' if k in {'open_book','three_names','rain_name'} else (
        '小满' if k in {'chalk_buy','broom_buy','sign_before'} else '')
    signing=k=='sign_before'
    fraction=ease(u,.12,.73) if signing else 1
    d=ledger(im,purchase,third,fraction)
    if k in {'budget','three_yuan'}:
        if k=='three_yuan':
            q=ease(u,.15,.61)
            line(d,[(455,493),(455+110*q,493)],RED,4)
            for j in range(3):
                x=238+120*j
                dot(d,x,1114,37,'#937341',27)
                dot(d,x,1110,35,'#e9c66c',26)
                label(d,x,1109,'1',29,'#9a7134')
    elif signing:
        # The pen follows the rightmost revealed ink and lifts only after contact.
        x,y=signature(im,339,751,'小满',fraction,35)
        lift=ease(u,.76,.96)
        writing_hand(d,x+4+35*lift,y-48*lift,s=.88)
    elif k=='pen_stops':
        a=ease(u,.06,.4); withdraw=ease(u,.53,.9)
        writing_hand(d,416+63*withdraw,749-19*a-63*withdraw,s=.94)
    elif k=='rain_name':
        # This is a new application, with a different third signature, not an erasure.
        q=ease(u,.08,.7)
        d.rounded_rectangle((315,711,591,796),10,outline=(*tuple(int(RED[i:i+2],16) for i in (1,3,5)),round(255*q)),width=4)
    elif k=='read_prices':
        writing_hand(d,517,416+8*sin(pi*ease(u)),s=.8)
    elif k=='open_book':
        q=1-ease(u,.06,.63)
        if q>.001:
            x=round(134+481*q)
            d.polygon([(134,219),(x,243),(x,824),(134,831)],fill=TEAL)
            line(d,[(x,243),(x,824)],'#274a44',3)
    elif k in {'chalk_buy','broom_buy','curtain_buy'}:
        # A small, real object sits by the completed order, outside its text.
        if k=='chalk_buy':
            d.rectangle((442,1051,638,1146),fill='#4d776a')
            d.rectangle((454,1062,626,1131),fill=PAPER)
            for j in range(7):
                line(d,[(467+23*j,1080),(467+23*j,1117)],('#f5f0d9','#e7ba99','#d8d6ab')[j%3],10)
        elif k=='broom_buy':
            line(d,[(581,1029),(599,1175)],'#81552f',11)
            d.polygon([(565,1148),(626,1145),(657,1224),(543,1224)],fill='#bfa366')
            for j in range(8):line(d,[(570+7*j,1157),(553+14*j,1216)],'#927345',2)
        else:
            for j in range(9):
                x=388+j*29
                d.polygon([(x,1052),(x+26,1052),(x+31,1215),(x-4,1215)],fill=('#6e9c84','#8bb097')[j%2])
            line(d,[(385,1048),(657,1048)],'#66513a',6)


def supervisor_group(im,k,t,u,v):
    room(im,damaged=k in {'other_two','please_sign'},curtains=k!='three_pupils',t=t)
    members=('boy','me','red')
    for j,who in enumerate(members):
        x=(124,360,598)[j]
        speaking=(k=='please_sign' and j==0)
        hands=None
        if k in {'other_two','please_sign'} and j!=1:
            toward=1 if j==0 else -1
            q=sin(pi*ease(u,.12+.08*j,.84))
            hands={toward:(toward*(53+21*q),-119-21*q)}
        pupil(im,x,864 if j!=1 else 881,who,1.34,t+j*.47,
              eyes=(.8,-.5,-.8)[j],mood='worry' if j==1 and k!='three_pupils' else 'neutral',
              jaw=v if speaking else 0,badge=True,hands=hands)
    d=ImageDraw.Draw(im)
    if k=='three_pupils':
        for j,name in enumerate(('阿远','小满','小红')):
            label(d,(124,360,598)[j],906,name,27,TEAL)
    else:
        d.polygon([(211,805),(513,805),(558,859),(166,859)],fill='#d4ab7a')
        d.rectangle((172,859,550,1018),fill='#ad7b4f')
        d.rectangle((257,817,463,851),fill=TEAL)


def desk_reader(im,k,t,u,v):
    room(im,damaged=k!='new_pen',curtains=k!='new_pen',t=t)
    s=2.05 if k in {'new_pen','useful','hears_name'} else 1.9
    x,y=339,888
    happy=k in {'new_pen','useful'}
    q=ease(u,.13,.72)
    hx,hy=(45-5*q,-133-24*q) if k=='new_pen' else (52,-116)
    hands={1:(hx,hy),-1:(-52,-114)}
    if k=='useful': hands={1:(-36,-151),-1:(-56,-104)}
    palms=pupil(im,x,y,'me',s,t,mood='happy' if happy else 'surprise' if k=='hears_name' else 'neutral',
                 badge=True,eyes=.68 if k in {'useful','hears_name'} else .17,
                 lookdown=0 if k=='hears_name' else .66,
                 hands=hands,nod=.5*sin(pi*q) if k=='useful' else 0)
    d=ImageDraw.Draw(im)
    if k!='useful':
        desk(im,x,y,s,'none')
        if k=='next_day':
            d.polygon([(236,626),(324,610),(430,628),(425,668),(327,651),(241,669)],fill=PAPER)
            line(d,[(327,615),(327,651)],'#ad9169',2)
        elif k!='new_pen':
            d.polygon([(228,629),(415,629),(454,670),(266,670)],fill=TEAL)
        for side in (-1,1):grip(d,*palms[side],s,'me',side)
    if k=='new_pen':
        px,py=palms[1]
        pencil(d,px-12,py+35,.78,-.09)
        grip(d,px,py,s,'me',1)


def ending_room(im,t,voice=0,live=True):
    """The three children keep their places through the entire final exchange."""
    room(im,afternoon=True,damaged=True,t=t)
    palms=pupil(im,380,675,'mint',.74,t+.4,mood='neutral',eyes=.76,
                 jaw=voice,hands={1:(52,-149)},lookdown=0)
    hx,hy=palms[1]
    d=ImageDraw.Draw(im)
    megaphone(d,hx+17*.5,hy-41*.5,.5,live)
    grip(d,hx,hy,.74,'mint',1)


def final_exchange(im,k,t,u,v):
    ending_room(im,t,v if k=='announcement' else 0,
                live=k in {'hears_name','announcement'})
    pulse=sin(pi*ease(u,.12,.79))
    speak_me=k=='ask_girl'
    hands={-1:(-47,-96),1:(56,-90)}
    if speak_me:hands[1]=(56+16*pulse,-90-47*pulse)
    hearing=k in {'hears_name','announcement'}
    pupil(im,243,881,'me',1.7,t,mood='sad' if k=='announcement' else 'worry',
          eyes=.7 if hearing else .78,jaw=v if speak_me else 0,badge=True,hands=hands,
          lookdown=.6 if k=='announcement' else .35)
    ghands={-1:(-47,-96)}
    if k=='girl_explains':ghands[-1]=(-47-23*pulse,-96-38*pulse)
    q=ease(u,.12,.76)
    pupil(im,548,843,'girl',1.5,t+.54,mood='shy',eyes=-.78,
          jaw=v if k=='girl_explains' else 0,hands=ghands,lookdown=.8,
          tilt=5.2*sin(3*pi*q) if k=='girl_shakes' else 0)


def handoff(im,t,u,v):
    ending_room(im,t,v)
    # Pause to hear the request, reach across, release the old cuff, then offer it.
    reach=ease(u,.04,.17)
    detach=ease(u,.20,.33)
    offer=ease(u,.36,.54)
    accept=ease(u,.46,.62)
    release=ease(u,.65,.73)
    x,y,s=243,881,1.7
    start=(-41,-151)
    tip=(47+(89-47)*offer,-123+6*offer)
    hx=start[0]*reach*(1-detach)+tip[0]*detach+56*(1-reach)
    hy=(-90*(1-reach)+start[1]*reach)*(1-detach)+tip[1]*detach
    # After the recipient has it, the original hand withdraws without dragging the cloth.
    hx-=28*release; hy+=20*release
    palms=pupil(im,x,y,'me',s,t,mood='sad',eyes=.7-.1*detach,badge=detach<.03,
                 hands={1:(hx,hy),-1:(-47,-96)},lookdown=.6,tilt=-1.5*detach)
    gx,gy,gs=548,843,1.5
    target=(414,682)
    ghx=-47+((target[0]-gx)/gs+47)*accept
    ghy=-96+((target[1]-gy)/gs+96)*accept
    other=pupil(im,gx,gy,'girl',gs,t+.54,mood='shy',eyes=-.78,
                hands={-1:(ghx,ghy)},lookdown=.8,badge=False)
    d=ImageDraw.Draw(im)
    if detach>=.03:
        px,py=palms[1]
        if release>0:
            px,py=target[0]-20,target[1]
        d.polygon([(px-11,py-4),(px+31,py+1),(px+27,py+41),(px-15,py+35)],fill=RED)
        line(d,[(px-10,py),(px+30,py+5)],'#d77f5c',3)
        star(d,px+8,py+20,11,PAPER)
        if release<.99:grip(d,*palms[1],s,'me',1)
        if accept>.88:grip(d,*other[-1],gs,'girl',-1)


def horn_scene(im,k,t,u,v):
    room(im,afternoon=True,damaged=True,t=t)
    d=ImageDraw.Draw(im)
    if k=='horn_switch':
        # Detail of the same carried horn, with its support hand still on the handle.
        megaphone(d,367,533,2.5,ease(u,.22,.6)>.5)
        d.polygon([(569,1080),(443,813),(391,845),(486,1116)],fill=CAST['mint'][2])
        line(d,[(414,826),(324,648)],CAST['mint'][0],45)
        grip(d,324,636,2.15,'mint',1)
        # A single cuff, wrist and bent index finger approach the actual switch.
        q=ease(u,.04,.4)*(1-ease(u,.68,.96))
        x,y=235+25*q,591-50*q
        skin=CAST['mint'][0]
        d.polygon([(112,887),(174,664),(224,681),(198,910)],fill=CAST['mint'][2])
        line(d,[(174,665),(221,680)],'#e5e4bc',13)
        line(d,[(201,672),(x-9,y+27)],skin,49)
        dot(d,x,y,32,skin,39)
        tip=(278,548-69*q+5*ease(u,.41,.57))
        line(d,[(x+11,y-20),(x+25,y-40),tip],skin,18)
        line(d,[(x-16,y+5),(x+13,y+17)],'#d39b71',3)
        return
    if k=='horn_arrives':
        pupil(im,153,875,'me',1.49,t,mood='surprise',eyes=.85,badge=True)
        q=ease(u,.03,.77)
        x=570-53*q
        hx,hy=421-9*sin(pi*q),716
        hands={-1:((hx-x)/1.61,(hy-866)/1.61)}
        palms=pupil(im,x,866,'mint',1.61,t+.4,eyes=-.8,mood='happy',hands=hands,
                     step=(570-x)/(79*1.61),weight=1-ease(u,.58,.88),dirn=-1)
        megaphone(d,hx+19,hy-58,1.54)
        grip(d,*palms[-1],1.61,'mint',-1)
        return
    raise ValueError(k)


@lru_cache(maxsize=1)
def shot_offsets():
    """Keep idle phases continuous using the actual, reusable narration timeline."""
    source=Path(os.getenv('CAMPUS_43_TIMING','build/check/timing.json'))
    if not source.is_file():return {}
    from story import parse
    _,shots=parse(Path(__file__).resolve().parents[1]/'stories/43.txt')
    cues=json.loads(source.read_text('utf8'))
    if len(cues)!=len(shots):raise ValueError('Episode 43 timeline does not match its shots')
    offsets={};frame=0
    for shot,cue in zip(shots,cues):
        offsets[shot['opts']['cut']]=frame/60
        frame+=cue['frames']
    return offsets


def paint(im,shot,t,u):
    k=shot['opts']['cut']; v=shot.get('voice',0)
    t+=shot_offsets().get(k,0)
    if k in {'three_rows','rule_marks'}:
        ledger(im,'rule',fraction=3*ease(u,.08,.88) if k=='rule_marks' else 0)
    elif k in {'chalk_buy','broom_buy','curtain_buy','read_prices','sign_before','budget',
               'three_yuan','pen_stops','open_book','three_names','rain_name'}:
        close_ledger(im,k,t,u)
    elif k in {'recommend','trust','horn_plan','horn_reason','ask_chair','later'}:
        conversation(im,k,t,u,v)
    elif k in {'girl_shy','girl_explains','ask_girl','girl_shakes','hears_name','announcement'}:
        final_exchange(im,k,t,u,v)
    elif k in {'three_pupils','other_two','please_sign'}:
        supervisor_group(im,k,t,u,v)
    elif k in {'new_pen','useful','next_day'}:
        desk_reader(im,k,t,u,v)
    elif k in {'bring_form','teacher_asks','tell_later'}:
        office_scene(im,k,t,u,v)
    elif k in {'change_form','reason_read','reason_finish'}:
        form_close(im,k,t,u)
    elif k in {'horn_arrives','horn_switch'}:
        horn_scene(im,k,t,u,0)
    elif k=='armband_handoff':
        handoff(im,t,u,v)
    elif k=='broken_chair':
        room(im,damaged=False,t=t)
        d=ImageDraw.Draw(im)
        broken_seat(d,454,883,1.83)
        pupil(im,204,879,'fat',1.67,t,mood='worry',eyes=.63,
              hands={1:(78,-104)},lookdown=.5,dip=2*sin(t*1.1))
        d.rectangle((82,913,644,930),fill='#bd966e')
    elif k in {'answer','all_three'}:
        room(im,damaged=True,t=t)
        q=sin(pi*ease(u,.08,.81))
        pupil(im,325,886,'me',2.1,t,mood='neutral' if k=='answer' else 'worry',eyes=.78,
              jaw=v,badge=True,hands={1:(60+17*q,-131-16*q)},nod=.3*q)
    elif k=='teacher_rule':
        room(im,curtains=False,t=t)
        q=sin(pi*ease(u,.12,.8))
        pupil(im,366,883,'teacher',2.02,t,mood='happy',eyes=-.25,jaw=v,
              hands={-1:(-54-26*q,-132-21*q)})
    elif k=='opening':
        room(im,curtains=False,t=t)
        for j,who in enumerate(('boy','me','red')):
            x=125+j*235
            pupil(im,x,870,who,1.31,t+j*.49,eyes=.4 if j<2 else -.6,
                  badge=True,mood='neutral',hands={1:(45,-113)})
            desk(im,x,870,1.08,'paper')
    else:
        raise ValueError(k)
    if k in {'recommend','trust','horn_plan','horn_reason','ask_chair','later','horn_arrives'}:
        to_camera(im,1.19,360,613)
    elif k in {'bring_form','teacher_asks','tell_later','broken_chair'}:
        to_camera(im,1.12,360,628)

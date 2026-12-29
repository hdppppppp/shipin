"""Shared local coordinates for the two new stories; no archived routing changes."""
from functools import lru_cache
from pathlib import Path
from math import sin, cos, pi, tau
import os, json
from PIL import Image, ImageDraw
from stage41 import pose, shade, grip
from puppets import CAST, person, chair, desk
from acts09 import ease, dot
from acts17 import _text as text, _stroke as line
from acts43 import room_plate, table_surface, pencil

INK='#3d3435'
PAPER='#fff0cf'
TEAL='#315e56'
RED='#b64635'
GOLD='#e8b649'
BLUE='#397996'

@lru_cache(maxsize=2)
def offsets(ep):
    source=Path(os.getenv('CAMPUS_'+ep+'_TIMING','build/check/timing.json'))
    if not source.is_file():return {}
    from story import parse
    _,shots=parse(Path(__file__).resolve().parents[1]/'stories'/(ep+'.txt'))
    cues=json.loads(source.read_text('utf8'))
    if len(cues)!=len(shots):raise ValueError('Timing mismatch '+ep)
    result={};frame=0
    for shot,cue in zip(shots,cues):
        result[shot['opts']['cut']]=frame/60
        frame+=cue['frames']
    return result

def room(im, afternoon=False):
    im.paste(room_plate(False,afternoon,False,False))

def actor(im,x,y,who,s,t,**kw):
    shade(im,x,y+2,48*s)
    return pose(im,x,y,who,s,t,**kw)

def hold(im,x,y,who,s,t,cx,cy,draw,*,r=35,mood='neutral',eyes=0,jaw=0,**kw):
    anchors={-1:(cx-r*.82,cy+r*.39),1:(cx+r*.82,cy+r*.39)}
    palms=actor(im,x,y,who,s,t,mood=mood,eyes=eyes,jaw=jaw,
        hands={i:((px-x)/s,(py-y)/s) for i,(px,py) in anchors.items()},**kw)
    draw(ImageDraw.Draw(im),cx,cy)
    for i in (-1,1):grip(ImageDraw.Draw(im),*palms[i],s,who,i)
    return palms

def basketball(d,x,y,r=45,scuffed=False,worn=False,angle=0):
    dot(d,x+3,y+5,r+2,'#74472f')
    dot(d,x,y,r,'#cf7338')
    d.arc((x-r*.87,y-r*.95,x+r*.92,y+r*.95),113,283,fill='#f5aa58',width=max(2,round(r*.07)))
    d.arc((x-r*.64,y-r,x+r*.64,y+r),75,259,fill='#633c2c',width=max(2,round(r*.043)))
    d.arc((x-r*1.28,y-r*.72,x+r*.23,y+r*.72),-61,61,fill='#633c2c',width=max(2,round(r*.043)))
    line(d,[(x-r*.94,y-r*.15),(x+r*.94,y+r*.15)],'#633c2c',max(1,r*.045))
    for j in range(13):
        xx=x+((j*29)%73-36)*r/46; yy=y+((j*19)%57-28)*r/46
        if (xx-x)**2+(yy-y)**2<r*r*.62:dot(d,xx,yy,max(.6,r*.015),'#b25e32')
    if not worn:
        text(d,x+r*.05,y-r*.38,'校',max(9,round(r*.28)),'#743d2b')
    else:
        for j in range(9):
            xx=x+((j*37)%65-32)*r/43; yy=y+((j*23)%49-24)*r/43
            line(d,[(xx,yy),(xx+11*r/43,yy-4*r/43)],'#dcb993',r*.045)
    if scuffed:
        line(d,[(x+r*.13,y-r*.12),(x+r*.39,y-r*.24),(x+r*.53,y-r*.2)],'#edceac',max(2,r*.053))

def ballbag(d,x,y,s=1,opening=0,knot=True,name=True,ink=1):
    # x,y is the centre; the opening and tied cord share one neck.
    neck=36+28*opening
    d.polygon([(x-neck*s,y-73*s),(x+neck*s,y-73*s),(x+65*s,y-12*s),
               (x+57*s,y+64*s),(x-55*s,y+66*s),(x-65*s,y-6*s)],fill=TEAL)
    d.arc((x-57*s,y-43*s,x+54*s,y+65*s),26,161,fill='#5d8270',width=max(1,round(3*s)))
    for side in (-1,1):line(d,[(x+side*30*s,y-59*s),(x+side*48*s,y+42*s)],'#254b45',3*s)
    mouth=12+50*opening
    d.ellipse((x-mouth*s,y-79*s,x+mouth*s,y-65*s),fill='#183b36',outline='#739685',width=max(1,round(3*s)))
    line(d,[(x-34*s,y-65*s),(x+34*s,y-65*s)],'#c6ab75',3*s)
    if knot:
        line(d,[(x,y-65*s),(x-18*s,y-80*s),(x-26*s,y-70*s),(x+17*s,y-61*s),
                (x+24*s,y-76*s),(x+9*s,y-81*s),(x,y-65*s),(x-11*s,y-40*s)],GOLD,3*s)
        line(d,[(x,y-65*s),(x+19*s,y-38*s)],GOLD,3*s)
    else:
        for side in (-1,1):line(d,[(x+side*mouth*s,y-72*s),(x+side*(mouth+15)*s,y-44*s)],GOLD,3*s)
    if name:
        d.rounded_rectangle((x-37*s,y-19*s,x+37*s,y+21*s),round(4*s),fill=PAPER)
        if ink>0:
            # Reveal ink only; the cloth label itself is always present.
            for j,ch in enumerate('小满'):
                if ink>j*.5:text(d,x+(-18+36*j)*s,y+1*s,ch,round(27*s),INK)

def cup(d,x,y,s=1,level=0):
    d.polygon([(x-17*s,y-23*s),(x+17*s,y-23*s),(x+14*s,y+21*s),(x-14*s,y+21*s)],fill='#eee4cd')
    d.ellipse((x-17*s,y-27*s,x+17*s,y-18*s),fill='#8a9586')
    d.ellipse((x-12*s,y-24*s,x+12*s,y-20*s),fill='#394f4b' if level==0 else '#a9c4bb')
    line(d,[(x-12*s,y-15*s),(x-9*s,y+15*s)],'#fff7df',3*s)
    d.arc((x+9*s,y-15*s,x+31*s,y+12*s),-95,95,fill='#d9cdb5',width=max(2,round(5*s)))

def paper(d,x,y,s=1,mode='final'):
    d.rectangle((x-61*s+4,y-78*s+5,x+61*s+4,y+78*s+5),fill='#937857')
    d.rectangle((x-61*s,y-78*s,x+61*s,y+78*s),fill=PAPER)
    text(d,x,y-49*s,'我的发言',round(18*s),TEAL)
    if mode=='blank':return
    words=['感谢县里关心','一楼的新机器很方便' if mode=='final' else '新机器很方便','希望图书角','多添一些课外书'] if mode in {'final','before'} else ['二楼的饮水机','坏了两个星期','我们要下楼排队','小川洒了一袖子','能不能先把二楼修好']
    for j,word in enumerate(words):text(d,x,y+(-22+20*j)*s,word,round(10*s),INK)

def bare_table(d,y=768):
    d.polygon([(73,y-38),(624,y-38),(665,y),(37,y)],fill='#d3a473')
    d.rectangle((42,y,660,y+43),fill='#a9774d')
    for x in (67,620):d.rectangle((x,y+40,x+17,1110),fill='#805737')

def writing_hand(d,x,y,s=1,who='me'):
    """The nib is x,y; the sleeve enters from outside the right frame edge."""
    skin=CAST[who][0];top=CAST[who][2]
    hx,hy=x+31*s,y-43*s
    elbow=(hx+141*s,hy+176*s);entry=(780,hy+445*s)
    line(d,[entry,elbow,(hx+10*s,hy+6*s)],skin,36*s)
    dx,dy=elbow[0]-entry[0],elbow[1]-entry[1];length=max(1,(dx*dx+dy*dy)**.5)
    nx,ny=-dy/length,dx/length
    sleeve=[(entry[0]+nx*61*s,entry[1]+ny*61*s),(entry[0]-nx*61*s,entry[1]-ny*61*s),
            (elbow[0]-nx*26*s,elbow[1]-ny*26*s),(elbow[0]+nx*26*s,elbow[1]+ny*26*s)]
    d.polygon(sleeve,fill=top,outline='#bca682',width=max(1,round(2*s)))
    line(d,[(elbow[0]-13*s,elbow[1]+10*s),(elbow[0]+15*s,elbow[1]-8*s)],
         GOLD if who=='me' else TEAL,7*s)
    dot(d,hx,hy,29*s,skin,24*s)
    pencil(d,x,y,.91*s,-.35)
    line(d,[(hx-13*s,hy+4*s),(x+14*s,y-21*s),(x+23*s,y-12*s)],skin,14*s)
    line(d,[(hx-7*s,hy+13*s),(x+26*s,y-9*s)],'#d89161',3*s)

def pointing_hand(d,x,y,s=1,who='me'):
    skin=CAST[who][0];top=CAST[who][2]
    palm=(x+19*s,y+37*s);elbow=(x+116*s,y+151*s)
    line(d,[(778,y+261*s),elbow,palm],skin,32*s)
    line(d,[(778,y+261*s),elbow],top,50*s)
    dot(d,*palm,24*s,skin,21*s)
    line(d,[(x+11*s,y+27*s),(x,y)],skin,15*s)

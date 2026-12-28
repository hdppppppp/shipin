"""Three subjective inserts for the Wutong school stories, in stage space."""
from functools import lru_cache
from math import cos, sin, pi, tau
from PIL import Image, ImageDraw


def ease(u, a, b):
    x = min(1., max(0., (u-a)/(b-a)))
    return x*x*(3-2*x)


def _hands(im, t, u):
    # Show all forty pupils from above their desks. Give each shoulder
    # its own arm instead of sliding foreground sleeves over the classroom.
    from puppets import person,desk
    roster=('boy','red','girl','brown','violet','mint','pink','me')
    d=ImageDraw.Draw(im)
    d.rectangle((0,241,720,1280),'#d5b892')
    d.rectangle((0,238,720,246),'#a77f58')
    for row in range(5):
        floor=393+row*130
        d.line((0,floor-5,720,floor-5),'#bf9c78',3)
        for col in range(8):
            j=row*8+col
            who='fat' if j==19 else roster[(col+3*row)%8]
            x=60+col*85+(row%2)*7
            s=.422+row*.009
            start=.016+.079*row+.025*col+.013*(j*7%5)
            a=ease(u,start,start+.31)
            person(im,x,floor,who,s,'raise','happy',t*.48+j*.38,
                   t=t+.49*j,seated=True,action=a)
            desk(im,x,floor,s,'paper')


@lru_cache(maxsize=1)
def _pupil_view():
    # A second view of the same arithmetic exercise, this time from the back.
    im=Image.new("RGBA",(720,1280),"#bb9c75")
    d=ImageDraw.Draw(im)
    for y in (78,688,706):
        d.line((0,y,720,y),"#99805f",5)
    d.rectangle((0,119,720,647),"#674634")
    d.rectangle((0,129,720,631),"#bc8253")
    d.rectangle((0,138,720,619),"#253f3c")
    d.rectangle((0,148,720,607),"#38564d")
    for j in range(120):
        x,y=(j*317)%710,172+(j*137)%413
        d.line((x,y,x+27+j%77,y+3-j%7),"#3e5b50",1+j%2)
    d.polygon([(445,148),(536,148),(415,607),(307,607)],"#4a6556")
    d.polygon([(544,148),(554,148),(433,607),(423,607)],"#5a7160")
    d.line((0,601,720,601),"#b99d72",6)
    d.rectangle((460,584,508,597),"#f5e3c3")
    d.rectangle((517,589,558,597),"#e8ac76")
    # Handwritten chalk contours. The first point lies exactly in the path
    # of the foreground pupil's crown.
    ink="#fff4d3"
    def stroke(points):
        d.line(points,ink,8,joint="curve")
        for x,y in (points[0],points[-1]):
            d.ellipse((x-3,y-3,x+3,y+3),ink)
    stroke([(194,351),(205,342),(222,340),(234,347),(235,359),
            (228,370),(214,380),(226,379),(238,387),(239,403),
            (229,416),(208,420),(195,413)])
    d.ellipse((257,412,268,423),ink)
    d.ellipse((286,339,332,386),outline=ink,width=8)
    stroke([(329,356),(328,381),(322,402),(304,420)])
    stroke([(361,382),(411,380)])
    stroke([(385,356),(386,406)])
    d.ellipse((440,340,487,421),outline=ink,width=8)
    d.ellipse((499,412,510,423),ink)
    stroke([(523,358),(543,340),(542,418)])
    return im


def _blink(im,t,u):
    # Cut on the action. Preserve the room establishing shot up to the cut.
    if u<.145:
        return
    if u<.19:
        d=ImageDraw.Draw(im)
        blink=ease(u,.145,.19)
        d.rectangle((0,0,720,round(490*blink)),"#2b2225")
        d.rectangle((0,round(1260-786*blink),720,1280),"#2b2225")
        return
    im.paste(_pupil_view())
    d=ImageDraw.Draw(im)
    lift=ease(u,.27,.61)
    x=round(292-29*lift+2*sin(t*2))
    y=round(721-290*lift+2*sin(t*3))
    # Shoulders, ears, hair and a small tuft whose tip hides the decimal.
    d.polygon([(x-282,y+399),(x-246,y+308),(x-100,y+256),
               (x+100,y+256),(x+262,y+326),(x+322,1280),(x-358,1280)],"#a35939")
    d.polygon([(x-114,y+245),(x,y+357),(x+116,y+245)],"#e0d4ac")
    d.rectangle((x-62,y+217,x+62,y+301),"#ce825d")
    for k in (-1,1):
        cx=x+k*167
        d.ellipse((cx-24,y+138,cx+26,y+196),"#df9e70")
    d.ellipse((x-175,y+5,x+175,y+282),"#392526")
    d.polygon([(x-164,y+176),(x+164,y+176),(x+145,y+251),
               (x+114,y+240),(x+105,y+271),(x+9,y+278),
               (x-91,y+268),(x-124,y+249),(x-136,y+262)],"#392526")
    d.polygon([(x-36,y+19),(x-12,y+1),(x-19,y-31),(x+1,y-26),
               (x+18,y-35),(x+14,y),(x+58,y+31)],"#392526")
    d.arc((x-150,y+17,x+145,y+252),201,252,"#60403a",6)
    d.arc((x-133,y+31,x+148,y+241),194,231,"#48302f",4)
    # The eyelids close once at the cut into the child's point of view.
    blink=1-ease(u,.19,.24)
    if blink:
        d.rectangle((0,0,720,round(490*blink)),"#2b2225")
        d.rectangle((0,round(1260-786*blink),720,1280),"#2b2225")


def _ballots(im,t,u,raining):
    # Identical ballots clipped to the same cord. Only one can flutter.
    layer=Image.new("RGBA",im.size)
    d=ImageDraw.Draw(layer)
    d.polygon([(0,343),(270,343),(388,930),(0,930)],(89,200,201,25))
    tint=(49,96,142,36) if raining else (246,143,45,37)
    d.polygon([(419,180),(720,140),(720,942),(410,942)],tint)
    for k in range(4):
        f=(t*.76+k*.25)%1
        x=50+43*k+f*85
        y=357+f*346
        col=(229,255,243,round(180*sin(pi*f)))
        d.line([(x+12*sin(j*.38+tau*f),y+4*j) for j in range(24)],col,3)
        if not raining:
            x=472+60*k
            y=612-f*261
            d.line([(x+6*cos(j*.30+4*t),y-j*3) for j in range(26)],
                   (255,222,160,round(215*sin(pi*f))),4)
    # The cord sits below the fans, clear of the children's eyes.
    d.line([(x,343+25*sin(pi*x/720)) for x in range(0,721,6)],"#684930",3)
    for i,x in enumerate((118,578)):
        y=343+25*sin(pi*x/720)
        angle=-.08*sin(4*t)
        if not i:
            angle=.89+.22*sin(8*t)+.11*sin(15*t)
        def point(dx,dy):
            bend=0 if i else dy**2*.002*sin(dy*.044-9*t)
            return (x+dx*cos(angle)+dy*sin(angle)+bend,y+dy*cos(angle)-dx*sin(angle))
        paper=[point(dx,dy) for dx,dy in ((-26,0),(26,0),(26,65),(15,76),(-26,76))]
        d.polygon(paper,"#bfcfc3" if i and raining else "#fff1cb",outline="#7e643f")
        d.polygon([point(26,65),point(15,76),point(14,64)],"#b69a72")
        d.line([point(-17,12),point(17,12)],"#b6684c",2)
        d.line([point(-13,35),point(-4,47),point(15,23)],"#a8493e",5)
        d.rectangle((x-5,y-6,x+5,y+7),"#93533b")
        if i and raining:
            f=(t*1.65)%1
            px,py=point(-15,76)
            py+=f*f*119
            d.ellipse((px-4,py-6,px+4,py+5),"#c4edef")
    im.alpha_composite(layer)


def motifs(im,shot,t,u):
    text=shot["text"].replace("*","").replace("/","")
    if "前面的同学一坐直" in text:
        _blink(im,t,u)
    elif "我就坐在风扇底下" in text:
        _ballots(im,t,u,False)
    elif "又往电风扇底下挪了挪" in text:
        _ballots(im,t,u,True)

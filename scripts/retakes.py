"""Acting inserts anchored to the same hand coordinates as the props."""
from math import pi, sin
from PIL import ImageDraw
from stage41 import pose, grip, shade
from acts09 import dot, ease


def finish_line(im,t,u,voice):
    d=ImageDraw.Draw(im)
    x,y,s=386,838,1.75
    pole=x-83*s
    d.line((pole,831,712,887),'#efdfb9',12)
    d.rounded_rectangle((pole-27,824,pole+28,841),6,'#593b36')
    d.rectangle((pole-9,188,pole+9,830),'#f5e3c2')
    for j in range(6):
        a=190+j*107
        d.rectangle((pole-9,a,pole+9,a+53),'#be4736')
    d.polygon([(pole-8,198),(pole-144,208),(pole-111,244),
               (pole-150,287),(pole-8,274)],'#b54336')
    dot(d,pole,180,13,'#e1a94f')
    q=ease(u,.28,.56)
    palms=pose(im,x,y,'me',s,t,mood='worry',jaw=voice*q,eyes=.94,
               bend=4*q,tilt=-6*q, pulse=voice*q,
               hands={-1:(-83,-154),1:(54-12*q,-95-88*q-6*sin(pi*q))},
               elbows={1:(47+21*q,-126-19*q)})
    grip(d,*palms[-1],s,'me',-1)
    for j in (-1,0,1):
        if q>.86:
            f=ease(q,.86,1)
            d.line((x+96,493+j*17,x+96+f*(20+12*voice),493+j*(17+15*f)),'#fff1ce',5)


def lunch(im,text,t,u):
    d=ImageDraw.Draw(im)
    door='蹲在垃圾桶' in text
    hide='藏到背后' in text
    bite='掰下一小块' in text
    if door or hide:
        q=ease(u,.03,.59) if door else 1
        shade(im,138,839,84)
        pose(im,138,839,'me',1.39,t,eyes=.99,lookdown=.89-.61*ease(u,.3,.7) if hide else .89,
             bend=4*q,mood='surprise',hands={-1:(-61,-125),1:(48,-92)})
        edge=51+247*(1-q)
        d.rectangle((0,0,edge,1260),'#935d38')
        d.rectangle((0,129,edge-19,445),'#85a5a1')
        d.rectangle((edge-10,0,edge,1260),'#663d2b')
        dot(d,edge-31,637,12,'#ebbc65')

    x,y,s=(385,841,1.49) if door or hide else (306,841,1.82)
    shade(im,x,y,102)
    rise=ease(u,.16,.54) if hide else 0
    low=58*(1-rise)
    glance=ease(u,.035,.22) if hide else 0
    pull=ease(u,.39,.67) if hide else 0
    tuck=ease(u,.67,.88) if hide else 0
    lift=ease(u,.19,.49) if bite else 0
    down=ease(u,.58,.9) if bite else 0
    small=lift-down
    left=(-17-27*pull+19*tuck,-132+low+29*pull)
    right=(18+48*pull-55*tuck-10*small,-131+low-41*small+29*pull)
    bx=x+s*(right[0]-14+17*pull)
    by=y+s*(right[1]-5+41*small)
    def bun():
        dot(d,bx,by,24*s,'#b97d4e',14*s)
        dot(d,bx,by-4,24*s,'#ffe5b8',14*s)
        for i in (-1,0,1):
            d.line((bx+i*14,by-23,bx+i*14-5,by-13),'#d9ae74',4)
    behind=bool(tuck)
    if behind:bun()
    hands=pose(im,x,y,'girl',s,t,mood='surprise' if glance>.6 else 'shy',
               eyes=-.92*glance,lookdown=1-glance,nod=.48*(1-glance),
               tilt=-4*glance,bend=4*(1-rise),dip=low,behind=behind,
               closed=bite and .42<u<.65,jaw=.46*small,
               hands={-1:left,1:right},elbows={1:(46,-121+low-15*small)} if bite else None)
    if not behind:
        bun()
        for side in (-1,1):grip(d,*hands[side],s,'girl',side)
    if bite:
        hx,hy=hands[1]
        # The fingers touch the lip, then come back empty.
        if u<.51:
            dot(d,hx-8,hy-12,10*(1-ease(u,.41,.51)),'#fff0cd')
        for j in range(3):
            a=ease(u,.23+.07*j,.64+.07*j)
            if 0<a<1:dot(d,bx+28+j*9+a*17,by+132*a*a,4*(1-a),'#fce4b6')
    if bite:return x,575,345
    return None


def point_to_page(im,t,u):
    from puppets import chair,desk
    d=ImageDraw.Draw(im)
    q=ease(u,.1,.52)
    x,y,s=213,852,1.46
    def book():
        desk(im,x,y,s,'none')
        for side in (-1,1):
            a=x+side*83
            d.polygon([(x,681),(a,670),(a+8*side,709),(x,720)],'#985746')
            d.polygon([(x,679),(a,670),(a+7*side,704),(x,715)],'#ffefce')
            for j in range(3):
                d.line((x+11*side,686+9*j,x+68*side,680+9*j),'#c2ab8e',2)
    chair(im,x,y,s)
    palms=pose(im,x,y,'mint',s,t,lookdown=ease(u,0,.31),eyes=.69-.45*q,bend=5*q,
        hands={-1:(-51,-130),1:(55-32*q,-149+25*q-14*sin(pi*q))},table=book)
    hx,hy=palms[1]
    d.line((hx,hy,hx-11*q,hy+22*q),'#f1bc91',10)
    dot(d,hx-11*q,hy+22*q,5,'#f1bc91')
    if q>.96:d.line((x+12,hy+29,x+41,hy+26),'#ac4933',3)
    chair(im,506,y,s)
    pose(im,506,y,'me',s,t,eyes=-.96,lookdown=ease(u,.24,.63),bend=-6*q,
        hands={-1:(-47,-128),1:(46,-128)},table=lambda:desk(im,506,y,s,'book'))

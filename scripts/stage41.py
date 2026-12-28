"""Character controls. Local units put the floor at 0 and shoulders at -159.
Hand positions, sleeves, and carried objects use the very same coordinates.
"""
from math import sin, cos, hypot, pi, tau, sqrt
from PIL import Image, ImageDraw
from puppets import (CAST, _Cut, _stamp, _tone, _steps, _uniform, _face, _limb,
                     _hand, _mix, _star, desk, chair, person)
from acts09 import ease, dot, star
from acts17 import _stroke as line, _text as label

INK='#30354a'
CREAM='#fff1ce'
RED='#c04b35'
TEAL='#275d56'
GOLD='#ffbe36'


def shade(im,x,y,r,h=11):
    k=int(r+2)
    art=Image.new('RGBA',(2*k,2*h+2))
    ImageDraw.Draw(art).ellipse((0,0,k*2-1,h*2),(57,31,19,48))
    im.alpha_composite(art,(round(x-k+4),round(y-h)))


def ground(im,foreground=True):
    # Two rows of desks separate the central acting space from the camera.
    for j in range(4):
        x=64+198*j
        shade(im,x,519,90)
        chair(im,x,519,.89)
        desk(im,x,519,.89,'none')
    if foreground:
        for x in (20,355,690):
            chair(im,x,1245,1.72)
            desk(im,x,1245,1.72,'book' if x==355 else 'none')


def elbow_at(a,b,side):
    dx,dy=b[0]-a[0],b[1]-a[1]
    n=max(.01,hypot(dx,dy))
    # The forearm recedes as the hand comes in front of the shirt.
    lift=min(31,sqrt(max(0,40*40-n*n/4)))
    lift=min(lift,24+7*ease(side*dx,0,26))
    elbow_side=side*(1-2*ease(side*dx,2,34))
    return (a[0]+dx*.49+dy/n*elbow_side*lift,a[1]+dy*.49-dx/n*elbow_side*lift)


def pose(im,x,y,who,s,t,*,mood='neutral',eyes=0,jaw=0,bend=0,nod=0,
         dip=0,sway=0,lookdown=0,hands=None,run=None,dirn=1,
         missing=False,closed=False,badge=False):
    skin,hair,top,style=CAST[who]
    w=46 if who=='fat' else 36
    seed=sum(map(ord,who))%31*.31
    phase=t*2.51+seed
    v=sin(phase)
    p=_Cut(145,324,s)
    b=bend+1.2*v
    bx=sway+1.6*v
    by=1.25*cos(phase)+dip
    if run is not None:
        a=tau*run
        by-=5+6*cos(2*a)
        b+=dirn*(7+1.2*sin(a))
        # Alternating support: the shoe moves back at the ground speed of
        # the runner. During the flight phase, the knee goes up first.
        for i in (-1,1):
            r=(run+(.5 if i>0 else 0))%1
            f=max(0,(r-.41)/.59)
            h=sin(f*pi)
            toe=dirn*(1-2*r/.41 if not f else 2*ease(f)-1)
            hip=(i*13+bx,-90+by)
            heel=(i*14+27*toe,-9-32*h)
            knee=(i*16+14*toe+dirn*(5+18*h),-51-21*h+by*.45)
            p.line([hip,knee,heel],INK if i<0 else '#374763',20,True)
            p.line([(heel[0],heel[1]-10),heel],CREAM,16,True)
            p.joint(*heel,angle=dirn*25*sin(f*tau))
            col='#aa4933' if who=='me' else '#39292a'
            if missing and i<0:col=CREAM
            p.rect(heel[0]-12,heel[1]-5,heel[0]+14,heel[1]+7,col,4)
            p.rect(heel[0]-12,heel[1]+5,heel[0]+14,heel[1]+8,CREAM)
            p.joint()
    elif dip>9:
        for i in (-1,1):
            hip=(i*15+bx,-90+by)
            foot=(i*21,-8)
            knee=(i*(18+.29*dip),-51+dip*.49)
            p.line([hip,knee,foot],INK,20,True)
            p.rect(i*21-12,-13,i*21+14,-2,'#a94331' if who=='me' else '#362827',3)
            p.rect(i*21-12,-4,i*21+14,0,CREAM)
    else:
        _steps(p,who,phase,False,False,bx,by)
        if missing:
            p.rect(-29,-15,-1,-1,CREAM,4)
    p.joint(0,-92,bx,by,b)
    if who=='teacher':
        p.poly([(-32,-122),(32,-122),(49,-57),(-49,-57)],'#455765')
    p.rect(-w,-173,w,-85,_tone(top,-19),9)
    p.rect(-w,-175,w-2,-89,top,8)
    p.rect(-13,-184,13,-164,_tone(skin,-17),5)
    _uniform(p,who,top,'stand')
    if badge:
        p.rect(-48,-157,-28,-139,RED)
        _star(p,-38,-149,7,CREAM)
    neck=p.world(0,-174)
    shoulders={i:p.world(i*(w+1),-158) for i in (-1,1)}
    p.joint()
    palms={}
    for side in (-1,1):
        sx,sy=shoulders[side]
        if hands and side in hands:
            end=hands[side]
            elbow=elbow_at((sx,sy),end,side)
        elif run is not None:
            swing=side*dirn*cos(tau*run)
            elbow=(sx+side*14+18*swing,sy+31)
            end=(elbow[0]+side*8+24*swing,sy+10+21*dirn*swing)
        else:
            elbow=(sx+side*6,sy+32)
            end=(sx+side*(7+v*1.6),sy+70+v*1.87)
        _limb(p,(sx,sy),elbow,end,top,skin,'#ffe4a4' if who=='me' else None)
        palms[side]=end
    blink=1-ease(abs((phase+.1) % tau-pi),.08,.31)
    p.joint(0,-174,neck[0],neck[1]+174+nod*9+lookdown*2.8,
            .69*b+eyes*4+nod*5+1.7*sin(phase-.91)+jaw*1.7)
    _face(p,who,skin,hair,style,mood,'stand',phase,eyes,
          1 if closed else blink,jaw,lookdown)
    p.joint()
    for a in palms.values():_hand(p,*a,skin)
    _stamp(im,x,y,p.finish())
    return {i:(x+hx*s,y+hy*s) for i,(hx,hy) in palms.items()}


def grip(d,x,y,s,who,side):
    skin=CAST[who][0]
    dot(d,x,y+s,11*s,_tone(skin,-16),10*s)
    dot(d,x,y-s,10.5*s,skin,10*s)
    dot(d,x-7*s*side,y-6*s,5*s,skin)


def walk(im,x,y,who,s,t,phase,mood='happy',direction=1,prop=None):
    bob=4*cos(phase*tau*2)
    shade(im,x,y,s*53)
    if prop is None:
        pose(im,x,y,who,s,t,run=phase,dirn=direction,eyes=.75*direction,mood=mood)
        return
    d=ImageDraw.Draw(im)
    palms=pose(im,x,y,who,s,t,run=phase,dirn=direction,mood=mood,
               hands={-1:(-22,-131-bob),1:(34,-130-bob)},eyes=.71*direction)
    prop(d,x+6*s,y-(137+bob)*s,32*s,.07*sin(phase*tau))
    for i in (-1,1):grip(d,*palms[i],s,who,i)


def sit_pair(im,t,u,up):
    d=ImageDraw.Draw(im)
    for i,who in enumerate(('me','boy')):
        x=201+317*i
        s=1.76
        h=ease(u,.12+.17*i,.64+.18*i)
        if not up:h=1-h
        y=929-h*69
        shade(im,x,867,147)
        chair(im,x+5,855,s)
        pose(im,x,y,who,s,t,mood='happy' if up else 'worry',eyes=.92 if up else -.8,
             bend=9*sin(pi*h),hands={-1:(-49,-115-37*(1-h)),1:(40,-114-37*(1-h))})
        desk(im,x,856,s,'paper')
    if up:
        for j in range(3):
            x=601+20*j
            q=sin(pi*ease(u,.09,.82))
            if q>0:line(d,[(x,317+22*j),(x+25*q,299+25*j)],GOLD,5)


def group(im,t,u,key,v):
    # Keep all three heads inside the safe area and let the listener react.
    if key!='first_duty':ground(im)
    d=ImageDraw.Draw(im)
    a,b=('mint','me') if key=='first_duty' else ('me','fat')
    if key=='first_duty':
        for i,who in enumerate(('mint','me','boy')):
            x=152+206*i
            shade(im,x,861,79)
            if i==0:
                person(im,x,861,who,1.39,'hold','neutral',t,prop='paper',t=t,gaze=1)
            else:pose(im,x,860,who,1.36,t,eyes=-.89,mood='surprise' if u>.26+.15*i else 'neutral')
        return
    i_speak={'lesson':0,'teacher_asks':0,'blame':2,'answer_back':1}[key]
    for i,who in enumerate(('teacher',a,b)):
        x=(142,367,574)[i]
        y=(856,888,878)[i]
        s=(1.79,1.44,1.46)[i]
        shade(im,x,y,82)
        face=('happy','neutral','happy') if key=='lesson' else ('worry','shy','neutral')
        eyes=(.85,(-.96 if key!='blame' else .87),-.87)[i]
        arms={}
        if i==i_speak:
            j=1 if i!=2 else -1
            e=ease(u,.05,.35)*(1-ease(u,.67,.99))
            arms={j:(j*(49+37*e),-90-64*e+4*sin(7*t))}
        pose(im,x,y,who,s,t,mood=face[i],eyes=eyes,jaw=v if i==i_speak else 0,
             bend=2.2*eyes,nod=sin(pi*ease(u,.4,.8)) if i!=i_speak else 0,hands=arms)


def to_camera(im,amount,cx=360,cy=585):
    """A centred detail composition with the caption band left in film space."""
    width=round(720/amount)
    height=round(1280/amount)
    a=max(0,min(round(cx-width/2),720-width))
    b=max(0,min(round(cy-height/2),1280-height))
    im.paste(im.crop((a,b,a+width,b+height)).resize((720,1280),Image.Resampling.BICUBIC))

def cast_vote(im,t,u):
    d=ImageDraw.Draw(im)
    for j,who in enumerate(('girl','boy')):
        person(im,144+470*j,638,who,.92,'hold','neutral',t*.39,j==1,prop='paper',t=t,gaze=1-j*2)
    shade(im,304,918,202)
    q=ease(u,.11,.51)
    release=ease(u,.46,.62)
    withdraw=ease(u,.58,.89)
    x=404+6*q
    y=504-12*sin(q*pi)+52*q
    px=x+31+26*withdraw
    py=y-73*withdraw
    palms=pose(im,267,936,'me',2.12,t,mood='happy' if u>.66 else 'neutral',eyes=.65,
               bend=2+5*q-6*withdraw,lookdown=1,
               hands={1:((px-267)/2.12,(py+26-936)/2.12),-1:(-41,-116)})
    d.polygon([(148,666),(201,589),(544,589),(594,666)],'#eb935e')
    d.rounded_rectangle((255,617,490,635),6,fill=INK)
    y+=91*release
    if y<626:
        d.rectangle((x-70,y,x+70,min(626,y+170)),CREAM)
        if y<564:label(d,x-22,y+43,'选票',27,TEAL)
        if y<501:
            for j in (-1,1):d.rectangle((x+24*j-10,y+99,x+24*j+10,y+119),outline=TEAL,width=3)
    grip(d,*palms[1],2.12,'me',1)
    d.rectangle((148,666,594,892),'#ab3e2e')
    d.rectangle((158,675,583,882),outline='#e79f58',width=5)
    label(d,369,773,'投票箱',66,CREAM)


def lost_shoe(im,t,u,k,ball,shoe):
    d=ImageDraw.Draw(im)
    for i in (-1,1):
        for j in range(5):
            x=340+i*(233+17*j)
            d.line((x,990+j*46,x+57,998+j*46),'#709564',5)
    s=1.43
    if k=='shoe_off':
        f=ease(u,.15,.59)
        x=120+242*ease(u,0,.83)
        shade(im,x,796,77)
        if u<.62:
            pose(im,x,796,'me',s,t,run=(x-117)/189,mood='surprise' if u>.28 else 'happy',
                 missing=u>.23,eyes=1)
        else:
            pose(im,x,796,'me',s,t,missing=True,mood='surprise',eyes=.8,lookdown=1,
                 bend=8*ease(u,.6,.85),hands={1:(71,-127),-1:(-63,-132)})
        if u>.23:
            q=ease(u,.23,.76)
            xs=161+283*q
            dot(d,xs,799,29,'#56744c',6)
            shoe(d,xs,795-115*sin(pi*q)-11*abs(sin(3*pi*q)),.62)
        x=429+115*u
        pose(im,x,669,'boy',1.13,t,run=x/147,eyes=.91)
        ball(d,562+63*u,640-17*abs(sin(t*4)),25,u*4)
    else:
        x=550-266*ease(u,0,.52)
        y=696+104*ease(u,0,.52)
        shade(im,x,y,79)
        ball(d,600+27*ease(u,0,.62),630,25,.5*u)
        q=ease(u,.48,.70)
        lift=ease(u,.69,.96)
        reach=q-lift
        if u<.47:
            pose(im,x,y,'boy',s,t,run=(550-x)/187,dirn=-1,eyes=-1,mood='worry')
        else:
            pose(im,x,y,'boy',s,t,mood='happy' if lift>.34 else 'neutral',eyes=-.84,
                 dip=49*reach,bend=-37*reach,nod=reach,lookdown=reach,
                 hands={-1:(-51-15*reach,-119+103*reach),1:(57,-89+31*reach)})
        sx,sy=284-66*s+15*s*lift,800-16*s+19-103*s*lift
        shoe(d,sx,sy,.65)
        if u>.69:grip(d,sx,sy-20,s,'boy',-1)
        pose(im,92,825,'me',1.19,t,mood='happy' if lift>.25 else 'worry',eyes=1,missing=True,
             hands={1:(51+31*lift,-102-34*lift)})


def counting_hand(im,t,u,voice):
    d=ImageDraw.Draw(im)
    shade(im,282,897,143)
    q=ease(u,.04,.39)
    hold=1-.18*ease(u,.71,.97)
    raise_by=q*hold
    s=2.56
    px,py=(52+23*q,-86-106*raise_by)
    palms=pose(im,281,899,'me',s,t,mood='worry',eyes=.77,lookdown=1-ease(u,0,.29),
               jaw=voice,bend=-4*q,nod=.6*sin(pi*ease(u,.3,.6)),hands={1:(px,py)})
    x,y=palms[1]
    skin=CAST['me'][0]
    for j in (-1,0,1):
        l=ease(u,.22+j*.05,.44+j*.05)
        a=(x+14*j,y-4)
        b=(x+j*(13+8*l),y-12-l*(47-abs(j)*8))
        line(d,[a,b],'#c88259',16)
        line(d,[a,b],skin,13)
    dot(d,x,y,27,skin,26)
    line(d,[(x+21,y-3),(x+13,y+10)],'#ce845e',12)
    line(d,[(x-19,y-6),(x+5,y+9)],'#ed9f73',14)


def worn_table(im,who,x,s,t,q,mood='neutral',tired=0,words=0):
    # The cloth follows the wrist. Dirt disappears only after the leading edge passes.
    y=859
    d=ImageDraw.Draw(im)
    shade(im,x,y,s*83)
    progress=1-abs(2*q-1)
    hx=-42+94*progress
    hy=-114+3*sin(tau*q)
    lean=.18*hx +tired*6
    hands={1:(hx,hy),-1:(-64,-117)}
    pose(im,x,y,who,s,t,mood=mood,eyes=hx/60,lookdown=1,bend=lean,
         nod=.28+.26*sin(pi*q)+tired*.4,closed=tired>.77,jaw=words,hands=hands)
    desk(im,x,y,s,'none')
    for j in range(17):
        a=-56+(37*j)%125
        if a>min(1,2*q)*104-33:
            dot(d,x+s*a,y+(-118+(j*19)%13)*s,2.15*s,'#855239',1.35*s)
    # Sleeve, wrist, cloth and fingers occlude the desk in that order.
    tx,ty=x+s*hx,y+s*hy
    ex=x+s*(45+hx*.25)
    ey=y-137*s
    line(d,[(ex,ey),(tx,ty)],CAST[who][0],15*s)
    from acts41 import cloth
    cloth(d,tx,ty+6*s,.57*s)
    grip(d,tx,ty-1,s,who,1)
    grip(d,x-64*s,y-117*s,s,who,-1)
    if tired:
        for j in range(2):
            p=(t*.86+.39*j)%1
            xx=x+(.69*s*hx)+s*(37+7*j)
            yy=y+s*(-195+31*p)
            dot(d,xx,yy,s*3.6,'#a5e2eb',s*6.5)


def cleaning_round(im,t,u,key,voice):
    from acts41 import panel,cloth
    d=ImageDraw.Draw(im)
    if key in ('pick_cloth','tired','one_clean'):
        ground(im,False)
        if key=='pick_cloth':
            s=2.08
            q=ease(u,.09,.59)
            lift=ease(u,.60,.97)
            x=324
            hand=(75-62*q+17*lift,-134+20*q-33*lift)
            palms=pose(im,x,860,'me',s,t,mood='worry',eyes=.61,lookdown=q,bend=4*q,
                       hands={1:hand,-1:(-52,-114)})
            desk(im,x,860,s,'none')
            a,b=palms[1]
            cloth(d,x+13*s+17*s*lift,860-114*s-33*s*lift,1.12,lift>.56)
            grip(d,a,b,s,'me',1)
            grip(d,x-52*s,860-114*s,s,'me',-1)
        else:
            worn_table(im,'me',360,2.15,t,ease(u,.01,.89),'worry' if key=='tired' else 'happy',key=='tired')
            if key=='tired':
                panel(d,204,171,312,96)
                label(d,360,219,'第 18 张',44,TEAL)
            else:
                q=ease(u,.52,.72)
                if q>0:star(d,565,552-141*ease(u,.55,.96),58*q,GOLD)
        return
    who='fat' if key=='work_two' else 'me'
    stages=(1,9,18,20) if key=='work_first' else (1,2) if key=='work_two' else (19,20)
    f=min(len(stages)-.0001,u*len(stages))
    index=int(f)
    a=f-index
    # Match cuts across different desks instead of moving the puppet sideways.
    x=315+84*(index%2)
    for j in range(4):
        desk(im,75+192*j,527,.83,'book' if j==index else 'none')
    shade(im,x,870,144)
    worn_table(im,who,x,1.97,t,ease(a,.01,.87),'worry' if key=='last_two' else 'neutral')
    panel(d,142,191,436,98)
    label(d,360,240,('小胖' if who=='fat' else '小满')+'   第 '+str(stages[index])+' 张',42,TEAL)
    if a>.54:
        star(d,x+174,640-79*ease(a,.53,.97),38*ease(a,.54,.76),GOLD)


def desk_conversation(im,k,t,u,voice):
    from acts41 import comic, cloth
    d=ImageDraw.Draw(im)
    ground(im,False)
    if k in ('offer','plead','shake','reluctant'):
        q=ease(u,.1,.85) if k=='offer' else 1
        hand=(47+42*q,-100-40*q-12*sin(pi*q))
        palms=pose(im,190,862,'me',1.75,t,mood='worry',eyes=.93,
                   hands={1:hand},bend=5*q,jaw=voice if k=='plead' else 0)
        px,py=palms[1]
        cloth(d,px+8,py+15,1.08,True)
        grip(d,px,py,1.75,'me',1)
        turn=sin(4*pi*ease(u,.02,.94)) if k=='shake' else 0
        pose(im,525,860,'fat',1.70,t,eyes=-.78+turn*.83,mood='neutral',
             bend=turn*5,jaw=voice if k=='reluctant' else 0,lookdown=1-ease(u,.03,.4),
             hands={-1:(-33,-129),1:(33,-129)})
        comic(d,525,635,1.27,RED,0)
        for side in (-1,1):grip(d,525+side*57,634,1.7,'fat',side)
        if k=='reluctant':to_camera(im,1.45,516,585)
        return
    two=k in ('stare','my_book','clock_turn')
    if not two:
        q=ease(u,0,.91)
        if k in ('reading','again'):
            worn_table(im,'me',201,1.67,t,(1-cos(2*pi*q*1.4))*.5,'worry')
        else:
            pose(im,194,851,'me',1.66,t,mood='worry' if k=='ask_help' else 'sad',eyes=.97,
                 hands={1:(51,-116),-1:(-52,-116)},jaw=voice if k=='ask_help' else 0)
            desk(im,194,852,1.66,'none')
            cloth(d,271,671,1.04)
            grip(d,279,659,1.66,'me',1)
    for side,who in enumerate(('me','fat')):
        if not two and not side:continue
        x=203+312*side
        y=856
        s=1.61
        a=ease(u,.03+.15*side,.46+.16*side)
        glance=k in ('stare','ask_help','dismiss')
        g=0 if not glance else (-a if side else a)
        if k=='dismiss':g=-.95
        h=28*(1-a) if k=='my_book' and side==0 else 0
        yy=-145+g*g*13+h
        shade(im,x,y,137)
        chair(im,x,y,s)
        pose(im,x,y,who,s,t,eyes=g,lookdown=1-abs(g),bend=4*g,
             mood='surprise' if k=='stare' and g<-.5 else 'neutral',
             hands={i:(i*35,yy) for i in (-1,1)},jaw=voice if k=='dismiss' else 0)
        desk(im,x,y,s,'none')
        turn=ease(u,.18,.64) if not glance else 0
        comic(d,x,y+yy*s,1.26,RED if side else '#3978a5',turn)
        for i in (-1,1):grip(d,x+i*36*s,y+yy*s,s,who,i)
    if k=='clock_turn':
        from acts41 import school_clock
        school_clock(d,361,267,134,840+40*ease(u,.01,.95))


def prizes(im,k,t,u,v):
    from acts41 import plane
    d=ImageDraw.Draw(im)
    if k=='glide':
        for j,who in enumerate(('me','fat')):
            person(im,138+195*j,844,who,1.29,'wave','happy',t,t=t,gaze=1)
        for j in range(2):
            q=ease(u,.03+j*.23,.88+j*.1)
            x=211+189*j+q*(469-153*j)
            y=554-238*sin(q*2.21)+j*69
            plane(d,x,y,.73-.19*q,('#357db7',RED)[j],-.83*cos(q*2.21),t*12,False)
        return
    ground(im,False)
    counter=k in ('blue_prize','red_prize')
    if counter:
        d.rectangle((23,665,698,877),'#906044')
        d.polygon([(23,666),(69,612),(646,612),(698,666)],'#f3c784')
        d.rectangle((23,669,698,693),'#c89358')
    if k in ('thinking','reply','smile','last_word','nod_yes'):
        # Reverse angle. Keep the actor on the same side of the eye line.
        left=k=='nod_yes'
        targets=[(0 if left else 1,315 if left else 403,1081,2.96)]
    else:
        targets=[(0,201,860,1.63),(1,523,860,1.63)]
    objects=[]
    for i,x,y,s in targets:
        who=('me','fat')[i]
        eyes=1-2*i
        q=1.
        if counter:
            q=(ease(u,.14,.84) if (k=='blue_prize')==(i==0) else float(k=='red_prize'))
        a=.042*sin(t*3+i)-.13+.21*(1-q)
        yy=-105-20*q+2.2*sin(t*3+i)
        if counter:yy=-103-26*q+q*2*sin(t*3+i)
        if k in ('thinking','reply','smile','last_word','nod_yes'):yy=-102+3*sin(t*2.3)
        if k=='red_prize' and not i:eyes=ease(u,.17,.57)
        if k=='thinking':eyes=-ease(u,.16,.7)
        if k=='smile':eyes=-1
        speaking=(k=='question' and not i) or (k in ('last_word','reply') and i)
        face='neutral'
        if k in ('thanks','last_word') or (k=='smile' and u>.25):face='happy'
        if k in ('question','red_prize') and not i:face='surprise'
        if k=='blue_prize' and not i or k=='red_prize' and i:face='happy'
        nod=sin(pi*ease(u,.06,.9)) if k=='nod_yes' else 0
        if k=='thanks' and i:nod=sin(u*3*pi)**2
        y0=y-18 if counter else y
        if not counter:shade(im,x,y,75)
        palms=pose(im,x,y0,who,s,t,eyes=eyes,mood=face,lookdown=1-q if counter else 0,
                   jaw=v if speaking else 0,bend=3*eyes+(1-q)*5,
                   nod=nod,hands={z:(z*39,yy+10+z*39*sin(a)) for z in (-1,1)})
        objects.append((x,y0+yy*s,s,i,who,palms,a))
    if counter:
        d.polygon([(41,700),(70,650),(647,650),(682,700)],'#e9af68')
        d.rectangle((41,700,682,862),'#ae7044')
        d.rectangle((51,710,672,856),outline='#daa661',width=4)
        label(d,360,791,'劳动课奖品',40,CREAM)
    for x,y,s,i,who,palms,a in objects:
        plane(d,x,y,s*(.61 if k=='thanks' else .74),('#357db7',RED)[i],a,t*10,k!='thanks')
        for j in (-1,1):grip(d,*palms[j],s,who,j)
    if len(targets)==1:
        # A shoulder in the foreground leads the eye to the other speaker.
        xx=735 if left else -20
        dot(d,xx,840,112,CAST['fat' if left else 'me'][2],151)
        dot(d,xx,614,95,CAST['fat' if left else 'me'][0],103)
        dot(d,xx,555,112,'#402726',87)
    elif not counter:
        for x in (32,338,679):desk(im,x,1245,1.68,'none')

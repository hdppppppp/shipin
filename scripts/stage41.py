"""Character controls. Local units put the floor at 0 and shoulders at -159.
Hand positions, sleeves, and carried objects use the very same coordinates.
"""
from math import sin, cos, hypot, pi, tau, sqrt
from PIL import Image, ImageDraw
from puppets import (CAST, _Cut, _stamp, _tone, _steps, _uniform, _face, _limb,
                     _hand, _mix, _star, _swing_arm, _foot, desk, chair, person)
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
         missing=False,closed=False,badge=False,weight=1.,stride=None,
         table=None,pulse=0.,tilt=0.,step=None,behind=False,elbows=None):
    skin,hair,top,style=CAST[who]
    w=46 if who=='fat' else 36
    seed=sum((j+1)*ord(c) for j,c in enumerate(who))%113
    phase=tau*(t/(2.65+(seed%7)*.13)+seed/113)
    v=sin(phase)
    p=_Cut(145,324,s)
    walking=step is not None
    gait=run is not None
    a=tau*run if gait else phase
    shift=sin(phase*.5-.72)
    b=1.65*sin(phase-.3)+.74*shift
    bx=2.2*v+1.05*shift
    by=2.2*cos(phase-.45)
    if gait:
        bx+=weight*(-dirn*5.5*sin(a-.12)-bx)
        by+=weight*(7.1*cos(2*a-1.7)-4-by)
        b+=weight*(dirn*(7.2+2.1*sin(a-.52))-b)
    if walking:
        a=tau*step
        by+=weight*(2.5*cos(2*a-.53)-1.6)
        bx+=weight*2.4*sin(a-.27)
        b+=weight*1.6*sin(a-.66)
    b+=bend+2.4*pulse
    bx+=sway
    by+=dip+2.2*pulse
    _steps(p,who,a,gait or walking,gait,bx,by,stride or (dirn*79.,0.),weight,
           sock=-1 if missing else 0,crouch=dip,direction=dirn)
    p.joint(0,-92,bx,by,b)
    if who=='teacher':
        hem=1.2*sin(phase-1.1)
        p.poly([(-32,-122),(32,-122),(49+hem,-57),(-49+hem,-57)],'#455765')
        for side in (-1,1):
            p.poly([(side*17,-96),(side*27+hem,-57),(side*17+hem,-57)],'#384a58')
    p.rect(-w,-173,w,-85,_tone(top,-19),9)
    p.rect(-w,-175,w-2,-89,top,8)
    p.rect(-w+2,-97,w-3,-92,_tone(top,6))
    p.rect(-13,-184,13,-164,_tone(skin,-17),5)
    _uniform(p,who,top,'stand')
    if badge:
        p.rect(-48,-157,-28,-139,RED)
        _star(p,-38,-149,7,CREAM)
    neck=p.world(0,-174)
    shoulders={i:p.world(i*(w+1),-158) for i in (-1,1)}
    p.joint()
    palms={}
    sub=(x-round(x),y-round(y))
    # Forearms working on the tabletop belong above its edge. Draw each once.
    front=_Cut(145,280,s) if table or behind else p
    for side in (-1,1):
        sx,sy=shoulders[side]
        elbow=(sx+side*(5+1.6*v),sy+29)
        end=(sx+side*(7+2.7*v),sy+72+2*sin(phase-.4))
        if gait:
            mid,tip=_swing_arm(sx*dirn,sy,side*dirn,a,True)
            elbow=_mix(elbow,(dirn*mid[0],mid[1]),weight)
            end=_mix(end,(dirn*tip[0],tip[1]),weight)
        if hands and side in hands:
            end=_mix(end,hands[side],1-weight if gait else 1)
            elbow=_mix(elbow,elbow_at((sx,sy),end,side),1-weight if gait else 1)
        if elbows and side in elbows:elbow=elbows[side]
        _limb(front,(sx,sy),elbow,end,top,skin,'#ffe4a4' if who=='me' else None)
        palms[side]=end
    blink=1-ease(abs((phase+.33)%tau-pi),.055,.245)
    angle=.5*b+4.8*eyes+5*nod+2.1*sin(phase-.78)+tilt
    drop=nod*10+lookdown*3.2+pulse*2.4
    if gait:
        angle+=weight*dirn*2.4*sin(a-.85)
        drop+=weight*2*sin(2*a-1.33)
    else:
        angle+=1.6*sin(1.43*phase-1.2)
        drop+=1.75*sin(1.65*phase-.85)
    p.joint(0,-174,neck[0],neck[1]+174+drop,angle)
    _face(p,who,skin,hair,style,mood,'run' if gait else 'stand',a,eyes,
          1 if closed else blink,jaw,lookdown)
    p.joint()
    for hand in palms.values():_hand(front,*hand,skin)
    if behind:_stamp(im,x,y,front.finish(sub=sub))
    _stamp(im,x,y,p.finish(sub=sub))
    if table:
        table()
        _stamp(im,x,y,front.finish(sub=sub))
    return {i:(x+hx*s,y+hy*s) for i,(hx,hy) in palms.items()}


def grip(d,x,y,s,who,side):
    skin=CAST[who][0]
    dot(d,x,y+s,11*s,_tone(skin,-16),10*s)
    dot(d,x,y-s,10.5*s,skin,10*s)
    dot(d,x-7*s*side,y-6*s,5*s,skin)


def walk(im,x,y,who,s,t,phase,mood='happy',direction=1,prop=None,stride=79.):
    bob=4-6*cos(phase*tau*2-1.7)
    shade(im,x,y,s*53)
    if prop is None:
        person(im,x,y,who,s,'run',mood,phase,direction<0,t=t,gaze=.75*direction,
               stride=(stride,0.))
        return
    d=ImageDraw.Draw(im)
    palms=pose(im,x,y,who,s,t,run=phase,dirn=direction,mood=mood,stride=(stride*direction,0.),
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
        y=856
        lower=36*(1-h)
        shade(im,x,867,147)
        chair(im,x+5,855,s)
        pose(im,x,y,who,s,t,mood='happy' if up else 'worry',eyes=.92 if up else -.8,
             dip=lower,bend=8*sin(pi*h),nod=.52*sin(pi*h),
             hands={-1:(-46,-114),1:(40,-114)})
        desk(im,x,856,s,'paper')
        for side,hx in ((-1,-46),(1,40)):grip(d,x+s*hx,y-114*s,s,who,side)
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
    width,height=720/amount,1280/amount
    a=max(0,min(cx-width/2,720-width))
    b=max(0,min(cy-height/2,1280-height))
    im.paste(im.resize(im.size,Image.Resampling.BICUBIC,box=(a,b,a+width,b+height)))

def cast_vote(im,t,u):
    d=ImageDraw.Draw(im)
    for j,who in enumerate(('girl','boy')):
        person(im,144+470*j,638,who,.92,'hold','neutral',t*.39,j==1,prop='paper',t=t,gaze=1-j*2)
    shade(im,304,918,202)
    q=ease(u,.11,.51)
    release=ease(u,.51,.69)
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
        paper=Image.new('RGBA',(140,169),CREAM)
        ink=ImageDraw.Draw(paper)
        label(ink,56,36,'选票',27,TEAL)
        for j in (-1,1):
            ink.rectangle((60+24*j,78,80+24*j,98),outline=TEAL,width=3)
        im.alpha_composite(paper.crop((0,0,140,max(1,round(626-y)))),(round(x-70),round(y)))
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
    # Keep the same goal, ball, two children and loose shoe across the cut.
    start=k=='shoe_off'
    v=u if start else 1.
    back=0. if start else u
    stop=1-ease(v,.42,.77)
    x=93+94*ease(v,-.14,.72)
    turn=(x-93)/113+.36
    drop=.31
    reach=ease(back,.42,.686)
    lift=ease(back,.70,.946)
    shade(im,x,796,77)
    pose(im,x,796,'me',s,t,run=turn,weight=stop,mood='happy' if v<.26 or lift>.34 else 'surprise',
         missing=v>=drop,eyes=.94,lookdown=ease(v,.25,.76)*(1-lift),
         bend=6*ease(v,.36,.77)-3*lift,hands={1:(65+9*lift,-117-14*lift),-1:(-55,-123)})
    step=ease(back,.04,.54)
    x=396+157*ease(v,-.21,1)-145*step
    y=673+123*step
    z=1.13+.30*step
    weight=1-ease(v,.68,1) if start else ease(back,.01,.15)*(1-ease(back,.38,.55))
    phase=(x-396)/89.27 if start else 145*step/105
    shade(im,x,y,55*z)
    crouch=reach-lift
    palms=pose(im,x,y,'boy',z,t,run=phase,weight=weight,
             stride=(79.,0.) if start else (-105/z,123*105/(145*z)),
             dirn=1 if start else -1,eyes=.9-1.82*ease(v,.68,.96),
             mood='happy' if lift>.34 else 'worry' if v>.65 else 'neutral',
             dip=46*crouch,bend=-33*crouch,nod=crouch,lookdown=reach-.6*lift,
             hands={-1:(-48-18*crouch-17*lift,-110+94*crouch-15*lift),1:(52,-90+28*crouch)})
    roll=ease(v,-.13,1)
    ball(d,491+128*roll,653-14*abs(sin(pi*3*roll)),25,roll*5.12)
    if v>=drop:
        release_x=93+94*ease(drop,-.14,.72)
        dx,depth,h,angle=_foot(((release_x-93)/113+.36)%1,True,(79.,0.))
        x0=release_x+s*(-16+dx)
        y0=796+s*(depth-5-h)
        q=ease(v,drop,.74)
        sx,sy=(x0+(408-66*s-x0)*q,y0+(796-y0)*q-83*sin(pi*q))
        if back>=.69:
            sx=palms[-1][0]
            sy=palms[-1][1]+16*s
        dot(d,sx,799,24,'#56744c',5)
        size=.44+.16*q
        shoe(d,sx,sy,size,angle*pi/180*(1-q)+.66*sin(2*pi*q))
        if back>=.66:grip(d,*palms[-1],s,'boy',-1)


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
    progress=.5-.5*cos(tau*q)
    hx=-28+81*progress
    hy=-113+2.7*sin(tau*q)
    lean=.135*hx+tired*6
    hands={1:(hx,hy),-1:(-67,-114)}
    def tabletop():
        desk(im,x,y,s,'none')
        for j in range(17):
            a=-53+(37*j)%121
            if q<.5 and a>hx+20:
                dot(d,x+s*a,y+(-118+(j*19)%13)*s,2.15*s,'#855239',1.35*s)
    palms=pose(im,x,y,who,s,t,mood=mood,eyes=hx/60,lookdown=1,bend=lean,
         sway=hx*.21,nod=.28+.26*sin(pi*q)+tired*.4,closed=tired>.77,
         jaw=words,hands=hands,table=tabletop)
    tx,ty=palms[1]
    from acts41 import cloth
    cloth(d,tx,ty+4*s,.54*s)
    grip(d,tx,ty,s,who,1)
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
                       hands={1:hand,-1:(-52,-114)},table=lambda:desk(im,x,860,s,'none'))
            a,b=palms[1]
            cloth(d,x+13*s+17*s*lift,860-114*s-33*s*lift,1.12,ease(lift,.03,.92))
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
    # Keep the wrist and the pupil continuous when the desk number changes.
    x=360
    for j in range(4):
        desk(im,75+192*j,527,.83,'book' if j==2 else 'none')
    worn_table(im,who,x,1.97,t,a,'worry' if key=='last_two' else 'neutral')
    panel(d,142,191,436,98)
    label(d,360,240,('小胖' if who=='fat' else '小满')+'   第 '+str(stages[index])+' 张',42,TEAL)
    if a>.46:
        flash=ease(a,.46,.66)*(1-ease(a,.83,1))
        if flash>0:star(d,x+174,640-79*ease(a,.46,.97),38*flash,GOLD)


def desk_conversation(im,k,t,u,voice):
    from acts41 import comic, cloth
    d=ImageDraw.Draw(im)
    ground(im,False)
    if k=='reluctant':
        # Cut in on the answer, leaving space in the direction of his gaze.
        x,y,s=397,879,2.40
        down=ease(u,.58,.99)
        h=-119-4*down+2.2*sin(3*t)
        palms=pose(im,x,y,'fat',s,t,eyes=-.95+.68*down,lookdown=down,
                   jaw=voice,bend=-3+3*down,tilt=4*sin(pi*ease(u,.14,.76)),
                   hands={i:(i*35,h) for i in (-1,1)})
        comic(d,x,y+s*h,s*.76,RED,ease(u,.61,.96))
        for i in (-1,1):grip(d,*palms[i],s,'fat',i)
        return
    if k in ('offer','plead','shake'):
        q=ease(u,.1,.85) if k=='offer' else 1
        hand=(51+34*q,-95-42*q-13*sin(pi*q)+1.7*sin(3*t))
        palms=pose(im,190,862,'me',1.75,t,mood='worry',eyes=.93,
                   hands={1:hand},bend=5*q,jaw=voice if k=='plead' else 0)
        px,py=palms[1]
        # Pin the left folded corner to the thumb. The fabric hangs
        # to the right of the wrist, with a delayed swing at the hem.
        sway=6*sin(pi*ease(u,.23,.98)) if k=='offer' else 0
        cloth(d,px+30+sway,py+17,.91,True)
        d.line((px+11,py+5,px+17+sway,py+42),'#23685d',4)
        grip(d,px,py,1.75,'me',1)
        turn=sin(4*pi*ease(u,.02,.94)) if k=='shake' else 0
        reader_x=558
        pose(im,reader_x,860,'fat',1.70,t,eyes=-.6+turn*.58,mood='neutral',
             bend=turn*2,tilt=turn*6,lookdown=(1-ease(u,.1,.64)) if k=='offer' else 0,
             hands={-1:(-33,-129),1:(33,-129)})
        comic(d,reader_x,635,1.27,RED,0)
        for side in (-1,1):grip(d,reader_x+side*57,634,1.7,'fat',side)
        return
    two=k in ('stare','my_book','clock_turn')
    if not two:
        q=ease(u,0,.91)
        if k in ('reading','again'):
            worn_table(im,'me',201,1.67,t,(1.8*q)%1,'worry')
        else:
            pose(im,194,851,'me',1.66,t,mood='worry' if k=='ask_help' else 'sad',eyes=.97,
                 hands={1:(51,-116),-1:(-52,-116)},jaw=voice if k=='ask_help' else 0,
                 table=lambda:desk(im,194,852,1.66,'none'))
            cloth(d,271,671,1.04)
            grip(d,279,659,1.66,'me',1)
    for side,who in enumerate(('me','fat')):
        if not two and not side:continue
        x=203+312*side
        y=856
        s=1.61
        # The red-book reader looks up first, the narrator reacts.
        delay=.27*(1-side) if k=='stare' else .14*side
        a=ease(u,.06+delay,.41+delay)
        glance=k in ('stare','ask_help','dismiss')
        g=.22*sin(4*t+side) if not glance else (-a if side else a)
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
        launches=[]
        for j,who in enumerate(('me','fat')):
            x,y,s=109+276*j,847,1.30
            delay=j*.22
            launch=ease(u,.01+delay,.21+delay)
            follow=ease(u,.24+delay,.70+delay)
            q=min(1,max(0,(u-.21-delay)/(.79-delay)))
            # The glider leaves a rising hand. Its tangent levels out near the top.
            hand=(45+38*launch-25*follow,-125-63*launch+77*follow)
            shade(im,x,y,76)
            palms=pose(im,x,y,who,s,t,mood='happy',eyes=1,bend=6*launch-4*follow,
                       lookdown=-.42*launch, hands={1:hand})
            px=x+hand[0]*s if not q else x+83*s+(401-276*j)*q
            py=y+hand[1]*s-15 if not q else y-188*s-15-(341-147*j)*(2.8*q-1.84*q*q)
            ang=-.12-.48*launch+.89*q
            launches.append((j,px,py,q,ang,palms[1],who,s))
        for j,px,py,q,ang,palm,who,s in launches:
            plane(d,px,py,.63-.16*q,('#357db7',RED)[j],ang,0,False)
            if not q:grip(d,*palm,s,who,1)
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
        targets=[(0 if left else 1,319 if left else 392,879,2.38)]
    else:
        targets=[(0,201,860,1.63),(1,523,860,1.63)]
    objects=[]
    for i,x,y,s in targets:
        who=('me','fat')[i]
        eyes=1-2*i
        q=1.
        reach=1.
        if counter:
            taking=(k=='blue_prize')==(i==0)
            q=ease(u,.36,.83) if taking else float(k=='red_prize')
            reach=ease(u,.05,.35) if taking else q
        a=.042*sin(t*3+i)-.13+.21*(1-q)
        yy=-105-20*q+2.2*sin(t*3+i)
        if counter:
            yy=-103-26*q-4*sin(pi*q)+q*2*sin(t*3+i)
            a=.03*(1-q)+q*a
        if k=='red_prize' and not i:eyes=ease(u,.17,.57)
        if k=='thinking':eyes=-ease(u,.08,.44)
        if k=='reply':eyes=-1+.74*sin(pi*ease(u,.22,.72))
        if k=='last_word':eyes=-1+.35*ease(u,.45,.88)
        if k=='smile':eyes=-1
        speaking=(k=='question' and not i) or (k in ('last_word','reply') and i)
        face='neutral'
        if k in ('thanks','last_word') or (k=='smile' and u>.25):face='happy'
        if k in ('question','red_prize') and not i:face='surprise'
        if k=='blue_prize' and not i or k=='red_prize' and i:face='happy'
        nod=sin(pi*ease(u,.06,.9)) if k=='nod_yes' else 0
        if k=='thanks' and i:nod=sin(u*3*pi)**2
        if k=='thinking':nod=.6*(1-ease(u,.21,.74))
        if k=='last_word':nod=.52*sin(pi*ease(u,.21,.82))
        if k=='reply':nod=.48*sin(pi*ease(u,.44,.82))
        if k=='smile':nod=.5*sin(pi*ease(u,.11,.86))
        if len(targets)==1:
            yy=-114+2.3*sin(t*2.3)+4*nod-8*ease(u,.38,.89)*(k=='last_word')
            a=-.11+.045*sin(t*2.32-.6)+.071*nod
        y0=y-18 if counter else y
        if not counter:shade(im,x,y,75)
        hands={z:_mix((z*62,-84),(z*39,yy+6+z*39*sin(a)),reach)
               for z in (-1,1)}
        palms=pose(im,x,y0,who,s,t,eyes=eyes,mood=face,lookdown=1-q if counter else 0,
                   jaw=v if speaking else 0,bend=3*eyes+(1-q)*5,
                   tilt=3*sin(pi*ease(u,.18,.81)) if speaking else 0,
                   nod=nod,hands=hands)
        objects.append((x,y0+yy*s,s,i,who,palms,a,reach))
    if counter:
        d.polygon([(41,700),(70,650),(647,650),(682,700)],'#e9af68')
        d.rectangle((41,700,682,862),'#ae7044')
        d.rectangle((51,710,672,856),outline='#daa661',width=4)
        label(d,360,791,'劳动课奖品',40,CREAM)
    for x,y,s,i,who,palms,a,reach in objects:
        plane(d,x,y,s*(.61 if k=='thanks' else .74),('#357db7',RED)[i],a,t*10,k!='thanks')
        if reach>.15:
            for j in (-1,1):grip(d,*palms[j],s,who,j)
    if len(targets)>1 and not counter:
        for x in (32,338,679):desk(im,x,1245,1.68,'none')

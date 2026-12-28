"""Paper theatre. All coordinates are in a vertical 720 by 1280 stage."""
import math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
import cv2
import numpy as np
from sets import background
from locations import EXTERIOR, ANIMATED
from panorama import panorama
from memory import rain_memory
from motifs import motifs
from metaphors import metaphors
from plates import paint
from objects import insert
from puppets import person,desk,chair,CAST
from choreography import blocking,acting,accents,travel_pose,_ADULTS,_cue,accents_at,performance

W,H=720,1280
cv2.setNumThreads(1)

@lru_cache(maxsize=64)
def face(px,bold=True):
    if not bold:
        return ImageFont.truetype('/usr/share/fonts/truetype/arphic/ukai.ttc',px)
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',px,index=2)

def center(d,xy,text,font,fill,stroke=0,edge='#312327'):
    x,y=xy
    a,b,c,e=d.textbbox((0,0),text,font=font)
    d.text((round(x-(a+c)/2),round(y-(b+e)/2)),text,fill=fill,font=font,stroke_width=stroke,stroke_fill=edge)

@lru_cache(maxsize=80)
def cap(text):
    plate=Image.new('RGBA',(720,104))
    clean=text.strip('“”。，、！：；')
    full=clean.replace('*','')
    size=min(47,int(640/max(1,len(full))))
    if size<30:raise ValueError('Caption needs a break: '+text)
    f=face(size)
    d=ImageDraw.Draw(plate)
    x=(720-d.textlength(full,font=f))/2
    a,b,c,e=d.textbbox((0,0),full,font=f)
    y=round(51-(b+e)/2)
    for dx,dy,stroke,col in [(1,4,6,'#251512a0'),(0,0,5,'#25160f')]:
        d.text((round(x)+dx,y+dy),full,font=f,fill=col,stroke_width=stroke,stroke_fill=col)
    for j,t in enumerate(clean.split('*')):
        if t:d.text((round(x),y),t,font=f,fill='#ffd059' if j%2 else '#fff9e6',stroke_width=1)
        x+=d.textlength(t,font=f)
    return plate

def ease(x):
    x=max(0,min(1,x))
    return x*x*(3-2*x)

@lru_cache(maxsize=1)
def grain():
    y,x=np.ogrid[:1280,:720]
    dim=9*((x-360)/360)**2 + 11*((y-590)/675)**2
    rng=np.random.default_rng(29)
    z=(rng.normal(1,2.65,(1280,720))-dim)
    return np.repeat(z.astype(np.int16)[:,:,None],3,axis=2)

@lru_cache(maxsize=64)
def tag(label):
    im=Image.new('RGBA',(len(label)*31+30,56))
    d=ImageDraw.Draw(im)
    w=im.width
    d.rectangle((3,4,w-1,45),'#35191665')
    d.polygon([(0,1),(w-4,0),(w-5,41),(w//2+7,41),(w//2-1,52),(w//2-9,41),(0,40)],'#f9edce')
    center(d,(w//2,21),label,face(27),'#392a24')
    return im

def weather(im,t,p,side):
    layer=Image.new('RGBA',im.size)
    d=ImageDraw.Draw(layer)
    rng=np.random.default_rng(765)
    if p in ('yard','park','campus') or p in EXTERIOR:
        for k in range(178):
            speed=440+113*(k%4)
            start=rng.uniform(-100,1400)
            y=(start+speed*t)%1320-40
            x=(rng.uniform(0,840)-speed*.23*t)%840-60
            length=16+(k%4)*7
            if p=='stop' and x<520 and 140<y<530:
                continue
            d.line((x,y,x-0.23*length,y+length),(225,242,245,82+20*(k%3)),1+k%2)
        for k in range(21):
            x,y=rng.uniform(0,720),rng.uniform(530,1180)
            u=(rng.random()+t*1.6)%1
            w,h=u*24,u*4
            d.ellipse((x-w,y-h,x+w,y+h),outline=(221,238,241,int(135*(1-u))),width=2)
    elif p=='class' and side in ('broken','twofans'):
        for k in range(34):
            y=(rng.random()*410+t*426)%410
            x=664-y*.27+rng.uniform(-20,52)
            d.line((x,y+224,x-4,y+242),(182,215,230,154),2)
    im.alpha_composite(layer)

def actor(spec):
    fields=spec.lstrip('-').rstrip('+').split('.')
    who=fields[0]
    if who not in CAST:raise ValueError('unknown actor '+spec)
    return (who, fields[1] if len(fields)>1 else 'stand',fields[2] if len(fields)>2 else 'neutral',
            spec.startswith('-'), spec.endswith('+'), fields[3] if len(fields)>3 else None)

def mark_board(im,count):
    d=ImageDraw.Draw(im)
    for j in range(count):
        x=280+(j%7)*48
        y=234+int(j/7)*64
        d.line((x-12,y-13,x+12,y+14),'#f4cd9b',5)
        d.line((x-11,y+14,x+12,y-13),'#f4cd9b',5)

def waste(im,right):
    x=579 if right else 144
    d=ImageDraw.Draw(im)
    d.ellipse((x-54,829,x+74,851),'#836e55')
    d.polygon([(x-62,694),(x+63,694),(x+46,840),(x-45,840)],'#46625a')
    for i in range(-2,3):d.line((x+21*i,714,x+16*i,828),'#6e8572',5)
    d.ellipse((x-64,684,x+64,704),'#213e3b')
    d.polygon([(x-43,696),(x-38,662),(x+15,673),(x+28,704)],'#fff5d5')
    d.rectangle((x-68,696,x+68,710),'#678272')

def tableau(im,shot,i,t,u,voice,duration,pulse,accents=()):
    p,opts,cast=shot['place'],shot['opts'],shot['actors']
    if '小新指着书' in shot['text']:
        from retakes import point_to_page
        point_to_page(im,t,u)
        return None
    if '小安连教室门都出不去' in shot['text']:
        for x in (114,606):desk(im,x,852,1.87,'none')
    if '四十只手' in shot['text']:
        from motifs import _hands
        _hands(im,t,u)
        return None
    if '我扶着终点那根杆子' in shot['text']:
        from retakes import finish_line
        finish_line(im,t,u,voice)
        return None
    if p=='class' and 'bin' in opts and ('半个馒头' in shot['text'] or
            '掰下一小块' in shot['text'] or opts.get('beat')=='hide' or '蹲在垃圾桶' in shot['text']):
        from retakes import lunch
        waste(im,True)
        return lunch(im,shot['text'],t,u)
    rows=[]
    if p=='room':
        general=cast[0] if cast else 'sit'
        overrides={actor(c)[0]:c for c in cast[1:]}
        roster=opts.get('order','boy,red,girl,violet,fat,mint,me,pink,brown').split(',')
        if len(roster)!=9:raise ValueError('room needs 9 actors')
        for j,who in enumerate(roster):
            r,k=divmod(j,3)
            x=(360+(k-1)*(195+18*r)+[0,38,-19][r])
            rows.append((overrides.get(who,who+'.'+general),x,[538,712,914][r],[.675,.775,.896][r]))
    else:
        n=len(cast)
        span=[0,0,290,432,505,556][n]
        # Reserve space for the outer runner's stride before the camera moves.
        if n>=3 and 'focus' in opts and opts.get('cam')!='wide' and _cue(shot)[0]!='left_out' and any(
                actor(spec)[1] in ('run','walk') for spec in cast):
            span=min(span,378 if n==3 else 442 if n==4 else 524)
        if i==0 and n>=3:span=min(span,390 if n==3 else 470)
        s=[1,1.74,1.4,1.09,.906,.807][n]
        if p=='seat':s=[1,1.87,1.46,1.14][n]
        if i==0:s=min(1.09,s)
        if p=='canteen' and n==1:s=1.49
        if opts.get('cam')=='wide':
            s=min(.97 if n<3 else .84 if n==3 else .77,s)
        if p=='campus':s=.69
        for j,spec in enumerate(cast):
            x=360-span/2+j*span/max(1,n-1)
            if 'bin' in opts:
                x+=(-85 if n==1 else -66)*(1 if opts['bin']=='right' else -1)
            y=842 if n<3 else 774+((j+i)%2)*38
            if p=='seat':y=852
            if i==0:y=816+(j%2)*40
            if spec.startswith('me.umbrella') and n>=3:y-=84
            rows.append((spec,x,y,s))
    if 'board' in opts:mark_board(im,int(opts['board']))
    if 'bin' in opts:waste(im,opts['bin']=='right')
    focus=None
    cue,trade=_cue(shot)
    seating=p in ('seat','room')
    # Stage conversations around the speaking pupil rather than the camera.
    speakers=[j for j,(spec,*_) in enumerate(rows) if actor(spec)[1]=='talk']
    speaker=opts.get('speak')
    if speaker:
        speakers=[j for j,(spec,*_) in enumerate(rows) if actor(spec)[0]==speaker]
    elif len(speakers)>1 and p!='room':
        speakers=[speakers[min(len(speakers)-1,int(u*len(speakers)))]]
    for j,(spec,x,y,s) in enumerate(rows):
        anchor=x,y,s
        def sample(u):
            x,y,s=anchor
            t=duration*u
            who,pose,mood,flip,badge,prop=actor(spec)
            walk=pose in ('run','walk','raincoat','umbrella','bag')
            seed=(i*23+j*11+sum(map(ord,who)))%17
            phase=t*dict(clap=1.45,talk=2,walk=1.1,run=1.72,write=.86,umbrella=.73,bag=1.04,raincoat=1.09,wave=.93).get(pose,.33)*(.94+.008*seed)+.153*j+.046*i
            if cue=='transfer' and who in trade[:2]:
                walk=False
            stride=None
            if walk:
                # Acceleration, cruise, ease into the cut. Stagger group entrances.
                fast=pose=='run'
                drift=float(opts.get('drift',(350 if fast else 186) if len(rows)==1 else 226 if fast else 102))
                if len(rows)>=3 and 'focus' in opts and p!='room' and opts.get('cam')!='wide':
                    margin=(94 if fast else 76)*s
                    room=max(0,2*(min(x,720-x)-margin))
                    drift=math.copysign(min(abs(drift),room),drift)
                # Keep moving entrants in the opening and clear of the middle child.
                if i==0 and len(rows)>=3:
                    drift=math.copysign(min(abs(drift),136 if fast else 85),drift)
                travel=.64*u+.36*ease(u)
                # Advance the feet by the same ease curve as the root. A cycle
                # covers two full steps, measured in local puppet coordinates.
                unit=s*(1.22 if who in _ADULTS else 1.)
                rate={'run':1.64,'umbrella':.75,'bag':.91}.get(pose,1.02)
                cycles=max(abs(drift)/unit/(102 if fast else 63),duration*rate*(.95+.007*seed))
                phase=travel*cycles+.153*j+.046*i
                stride=(drift/(cycles*unit),(74 if fast else 38)/(cycles*unit))
                x+=drift*(travel-.5)*(-1 if flip else 1)
                y+=(74 if fast else 38)*(travel-.5)
                s*=1+(.11 if fast else .055)*(travel-.5)
            x,y,s,pose,mood,flip,badge,prop,phase=blocking(shot,j,who,x,y,s,pose,mood,flip,badge,prop,phase,t,u)
            if opts.get('memory')=='rain':
                x,y,s,phase=344+32*ease(u),589,1.12,t*.47
            turn,weight=travel_pose(shot,who,j,pose,u)
            if cue=='mother' and who=='mom':
                # Finish travelling first. Keep her original scale and
                # ground contact when the walking pose becomes a gesture.
                s=anchor[2]
                y=anchor[1]-16*(1-ease((u-.02)/.45))
            # Bespoke paths replace the default drift. Reparameterize their gait
            # by distance too, with a short settle at either end of the path.
            if pose in ('walk','run','bag','umbrella','raincoat'):
                path=None
                if cue=='mother' and who=='mom':path=(171,0,.02,.47)
                elif cue=='guard':path=(270,0,.01,.53)
                elif cue=='door':path=(215,0,0,.56)
                elif cue=='leave':path=(370,0,.22,1)
                elif cue=='turn_back':path=(117,0,.71,1)
                elif cue=='change_seats' and j in (1,3):path=(370 if j==1 else 362,0,.07,.94)
                elif cue=='turn' and j:path=(153 if j==1 else 166,0,.1,.93)
                elif cue=='move_left' and who=='girl':path=(140,0,.21,.83)
                elif cue=='office':path=(216,-123,.01,.7)
                elif cue=='approach':path=(253,0,.05,.82)
                elif cue=='dash' and who=='boy':path=(312,0,.11,.86)
                elif cue=='left_out' and j:path=(367,0,.01,1)
                elif cue=='crowd' and j!=2:path=(34*abs(j-2),0,.06,.78)
                elif cue=='surround' and j!=1:path=(75,0,.02,.35)
                elif cue=='free':path=(534,0,.01,1)
                elif cue=='slow':path=(180,44,0,1)
                elif cue=='ignore' and who=='boy':path=(245,0,.08,.96)
                elif cue=='exit':path=(305,-58,.32+.025*j,1)
                elif cue=='transfer':path=(154,0,.73,1)
                if path:
                    distance,rise,first,last=path
                    unit=s*(1.22 if who in _ADULTS else 1.)
                    cycles=max(duration*(last-first)*(.57 if cue=='slow' else 1.54 if pose=='run' else .95),
                               distance/unit/(113 if pose=='run' else 76))
                    phase=cycles*ease((u-first)/(last-first))+.12*j
                    stride=(distance/(cycles*unit),max(-14,min(14,rise/(cycles*unit))))
                    if cue=='transfer':
                        # Back away from the broom without flipping the whole body.
                        stride=(-stride[0],0.)
                elif cue in ('pass_by','final_rain'):
                    if who=='me':
                        stride=(76/(.55*duration*s),0.)
                    else:
                        stride=(min(134,874/(s*.68*duration*2.21)),0.)
                elif opts.get('memory')=='rain':
                    stride=(32/(s*.47*duration),0.)
            action,gaze=acting(shot,who,j,t,u,pose)
            if action is None:
                delay=.024*(seed%6)+(.06 if pose in ('point','shrug','raise') else 0)
                span=(.71+.013*seed) if pose in ('raise','wave','point','shrug','talk') else (.56+.017*seed)
                action=max(0,min(1,(t-delay)/min(span,max(.34,duration*.83-delay))))
                if pose in ('hold','read','sleep'):action=.6+.4*action
            if gaze is None and mood not in ('left','right','shut') and pose in ('talk','stand','sit','nod','shrug','hold'):
                if p!='room' and len(rows)==2:
                    gaze=(1 if not j else -1)*(.15+.74*ease((t-(.28 if j not in speakers else .04))/.25))
                    if mood in ('sad','shy'):gaze*=1-.77*ease((u-.54)/.26)
                elif len(speakers)==1 and speakers[0]!=j and p!='room':
                    gaze=math.copysign(.86,speakers[0]-j)*ease((t-.08*(seed%4))/.22)
            perf=performance(shot,pose,mood,who,j,i,t,u,duration,flip,gaze,speakers,rows,seed,accents,cue)
            return (pose,mood,flip,phase,prop,action,gaze,weight,perf,
                    x,y,s,who,badge,stride,turn)

        now=sample(u)
        pose,mood,flip,phase,prop,action,gaze,weight,perf,x,y,s,who,badge,stride,turn=now
        transition=None
        # A cue may change the pose in one frame. Find the outgoing pose just
        # before that boundary even if this process began drawing mid-shot.
        if cue and pose!='empty' and cue!='turn_back' and (cue!='transfer' or pose=='walk'):
            span=min(.24/duration,.18)
            lo=max(0.,u-span)
            prev=sample(lo)
            if prev[:2]!=now[:2] and prev[2]==flip:
                hi=u
                for _ in range(9):
                    mid=(lo+hi)*.5
                    candidate=sample(mid)
                    if candidate[:2]==now[:2]:
                        hi=mid
                    else:
                        lo=mid
                        prev=candidate
                transition=(prev[:9],(u-hi)/span)
        if opts.get('focus')==who:
            dy=354 if pose=='umbrella' else 342 if who in ('teacher','guard','mom','principal','cook','dad','gran','uncle','nan','aunt') else 285
            focus=(x,y-s*dy*.6,y-s*dy)
        # Translucent contact shadow stays anchored during movement.
        w,h=int((86 if seating else 66)*s),int(10*s)
        foot=Image.new('RGBA',(2*w,2*h))
        ImageDraw.Draw(foot).ellipse((0,0,2*w-1,2*h-1),(57,36,23,46))
        im.alpha_composite(foot,(round(x)-w+4,round(y)-h))
        if seating:chair(im,x,y,s)
        if pose!='empty':
            jaw=voice if j in speakers and len(speakers)==1 else 0 if pose=='talk' and j not in speakers else None
            person(im,x,y,who,s,pose,mood,phase,flip,badge,prop,t=t+i*.79,action=action,
                   voice=jaw,gaze=gaze,seated=seating,stride=stride,weight=weight,
                   pulse=pulse if j in speakers else 0.,turn=turn,perf=perf,
                   pivot=min(1,u*1.21) if cue=='turn_back' else None,transition=transition)
        if seating:
            desk(im,x,y,s,'none' if pose=='empty' and p=='room' else opts.get('desk','book'))
    if focus and opts.get('label') and t>.10:
        plaque=tag(opts['label'])
        xx=int(max(5,min(715-plaque.width,focus[0]-plaque.width/2)))
        im.alpha_composite(plaque,(xx,round(focus[2]-56-9*(1-ease((t-.1)*4)))))
    return focus

def frame(episode,title,i,shot,timing,k,fps,last):
    t=k/fps
    u=k/max(1,timing['frames']-1)
    # Hold after the final words instead of continuously zooming into the fade.
    v=ease((k/max(1,timing['end'])-.07)/.84)
    p,o,a=shot['place'],shot['opts'],shot['actors']
    loc={'seat':'class','room':'class','note':'wood'}.get(p,p)
    time=o.get('time','day')
    side=o.get('side','normal')
    h,m=map(int,o.get('clock','10:10').split(':'))
    if p=='campus':
        im=panorama(time,t,u,o.get('lights','normal'))
    else:
        im=background(loc,time,side,o.get('title','我们班'),(h,m),fan_phase=t/(3.5 if p=='park' or p in ANIMATED else .86))
    if p=='note':
        insert(im,' '.join(a),o.get('kind','note'),ease(k/max(1,timing['end'])))
        zoom=1.082+.069*(1-v if o.get('cam')=='pull' else v)
        tx,ty=360,570
        roll=(-1 if i%2 else 1)*(1.8-.85*v)
        if o.get('cam')=='still':roll,zoom=0,1.10
    else:
        # Gesture follows the phrase, not the individual vibration of the jaw.
        voice=timing['voice']
        beats=voice[max(0,k-round(.16*fps)):k+round(.09*fps)+1]
        accents_sec=accents_at(tuple(voice),timing['start'],timing['end'],fps)
        target=tableau(im,shot,i,t,u,voice[k],max(1,timing['frames']-1)/fps,
                       sum(beats)/len(beats),accents_sec)
        if o.get('memory')=='rain':rain_memory(im,shot,t,u)
        if time=='rain' and (loc in ('class','park','yard','campus') or loc in EXTERIOR):weather(im,t,loc,side)
        roll=0
        cam=o.get('cam')
        if target:
            tx,ty,_=target
            amount=.5 if p=='room' else .29 if len(a)>=3 else .19
            if '小胖的两只手' in shot['text']:
                # Keep the classmates framing the one pair of hands still on the desk.
                amount=.072
            zoom=1.054+amount*(.72 if cam=='still' else 1-v if cam=='pull' else ease(.19+v*1.12))
        else:
            tight=len(a)==1 and p not in ('room','yard') and 'bin' not in o
            if cam is None:
                cam='pull' if last or p=='room' else 'push' if tight or '*' in shot['text'] else 'still'
            amt=.16 if tight else .072 if len(a)<4 else .036
            zoom=1.018+amt*(.16 if cam=='still' else v if cam=='push' else 1-v)
            tx,ty=(360,606)
        if cam=='wide':
            zoom,tx,ty=1.058-.048*v,360,518
            target=None
        elif cam=='follow' and target:
            tx,ty=target[:2]
            zoom=1.23+.021*math.sin(math.pi*u)
        elif cam=='close' and len(a)==1:
            zoom,tx,ty=1.46+.14*v,360,435 if p!='seat' else 485
        if i==0:
            zoom=1.012+v*.043
            tx,ty=360,490
    accents(im,shot,t,u)
    if int(episode)<=8:
        motifs(im,shot,t,u)
        metaphors(im,shot,t,u)
    if 'cut' in o:
        paint(im,episode,{**shot, 'voice':timing['voice'][k]},t,u)
    # A focus label in an ensemble must not push a listener out of frame.
    # Keep the nine-seat classroom's intentional POV and the solo tracking shot.
    if p not in ('note','room') and target and len(a)>=2 and cam=='follow':
        pan=-1 if next((c.startswith('-') for c in a if actor(c)[0]==o.get('focus')),False) else 1
        zoom,tx,ty,target=1.046,360+pan*310*(2*v-1),590,None
    elif p not in ('note','room') and target and len(a)>=3:
        push=.5 if cam=='still' else 1-v if cam=='pull' else v
        zoom,tx,ty,target=1.018+.031*push,360,590,None
    raw=np.asarray(im)
    # The camera can travel toward a pupil but never outside the physical set.
    mat=cv2.getRotationMatrix2D((float(tx),float(ty)),roll,zoom)
    if p!='note':
        mat[0,2]=max(720*(1-zoom),min(0,(360-tx)*(.24 if target else 0)*(1 if cam=='still' else v)+mat[0,2]))
        mat[1,2]=max(1280*(1-zoom),min(0,mat[1,2]))
        if p=='room' and not target:mat[1,2]=min(mat[1,2],930-916*zoom)
        if p=='room' and target and target[1]>673:mat[1,2]=min(mat[1,2],946-916*zoom)
        if cam=='follow' and target:
            mat[0,2]=max(720*(1-zoom),min(0,360-tx*zoom))
            mat[1,2]=max(1280*(1-zoom),min(0,542-ty*zoom))
    arr=cv2.warpAffine(raw,mat,(720,1280),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    arr=cv2.cvtColor(arr,cv2.COLOR_RGBA2RGB)
    rgb=Image.fromarray(cv2.add(arr,grain(),dtype=cv2.CV_8U))
    if not last or k<timing['end']+fps*.94:
        idx=sum(k>=b for b in timing['breaks'])
        overlay=cap(shot['text'].split('/')[idx])
        rgb.paste(overlay,(0,918),overlay)
    if last and k>timing['frames']-fps*.85:
        rgb=Image.blend(rgb,Image.new('RGB',rgb.size,'#211b19'),ease(1+(k-timing['frames']+1)/fps/.85))
    return rgb

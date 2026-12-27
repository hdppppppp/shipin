"""Paper theatre. All coordinates are in a vertical 720 by 1280 stage."""
import math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont
import cv2
import numpy as np
from sets import background
from objects import insert
from puppets import person,desk,chair,CAST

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

@lru_cache(maxsize=16)
def series(title,num):
    # School exercise-book label, printed and taped on by hand.
    im=Image.new('RGBA',(490,202))
    d=ImageDraw.Draw(im)
    d.rectangle((24,31,479,193),'#3b281b46')
    d.polygon([(18,23),(469,20),(472,185),(14,182)],'#fff0ca')
    d.rectangle((28,33,457,173),outline='#965c3f',width=2)
    d.line((28,85,457,85),'#965c3f',2)
    center(d,(242,59),'梧桐小学   ·   第 '+num+' 话',face(26,False),'#6b5444')
    center(d,(242,128),title,face(min(55,384//len(title)),False),'#863e2e',1,'#863e2e')
    for dx in [10,387]:
        d.polygon([(dx,18),(dx+88,7),(dx+91,43),(dx+4,49)],'#dfc484d6')
    return im.rotate(2,Image.Resampling.BICUBIC)

def ease(x):
    x=max(0,min(1,x))
    return x*x*(3-2*x)

@lru_cache(maxsize=1)
def grain():
    y,x=np.ogrid[:1280,:720]
    dim=9*((x-360)/360)**2 + 11*((y-590)/675)**2
    rng=np.random.default_rng(29)
    z=(rng.normal(1,4.4,(1280,720))-dim)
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
    if p in ('yard','park'):
        for k in range(178):
            speed=440+113*(k%4)
            start=rng.uniform(-100,1400)
            y=(start+speed*t)%1320-40
            x=(rng.uniform(0,840)-speed*.23*t)%840-60
            length=16+(k%4)*7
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

def tableau(im,shot,i,t,u):
    p,opts,cast=shot['place'],shot['opts'],shot['actors']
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
        s=[1,1.74,1.4,1.09,.906,.807][n]
        if p=='seat':s=[1,1.87,1.46,1.14][n]
        if i==0:s=min(1.09,s)
        if p=='canteen' and n==1:s=1.49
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
    seating=p in ('seat','room')
    for j,(spec,x,y,s) in enumerate(rows):
        who,pose,mood,flip,badge,prop=actor(spec)
        walk=pose in ('run','walk','raincoat','umbrella','bag')
        phase=t*dict(clap=1.4,talk=2,walk=1.29,run=1.98,write=1.0,umbrella=.76,bag=1.2,raincoat=1.14,wave=1.1).get(pose,.33)+.143*j
        if walk:
            drift=float(opts.get('drift',168 if pose=='run' else 84))
            x+=drift*(u-.5)*(-1 if flip else 1)
            y+=((90 if pose=='run' else 44) * (u-.5))
        x,y=round(x),round(y)
        if opts.get('focus')==who:
            dy=354 if pose=='umbrella' else 326 if who in ('teacher','guard','mom') else 280
            focus=(x,y-round(s*dy*.6),y-round(s*dy))
        # Translucent contact shadow stays anchored during movement.
        w,h=int((86 if seating else 66)*s),int(10*s)
        foot=Image.new('RGBA',(2*w,2*h))
        ImageDraw.Draw(foot).ellipse((0,0,2*w-1,2*h-1),(57,36,23,46))
        im.alpha_composite(foot,(x-w+4,y-h))
        if seating:chair(im,x,y,s)
        if pose!='empty':
            if pose=='raise' and t<.11+.04*(j%5):pose='sit' if seating else 'stand'
            if mood=='happy' and pose=='clap' and p=='class':y-=round(11*abs(math.sin(5*t+j)))
            if '踢了踢' in shot['text'] and .46<t<1.12:x+=round(7*math.sin(28*t))
            person(im,x,y,who,s,pose,mood,phase,flip,badge,prop)
        if seating:
            desk(im,x,y,s,'none' if pose=='empty' and p=='room' else opts.get('desk','book'))
    if focus and opts.get('label') and t>.10:
        plaque=tag(opts['label'])
        xx=int(max(5,min(715-plaque.width,focus[0]-plaque.width/2)))
        im.alpha_composite(plaque,(xx,focus[2]-56-round(9*(1-ease((t-.1)*4)))))
    return focus

@lru_cache(maxsize=1)
def disclaimer():
    layer=Image.new('RGBA',(340,52))
    center(ImageDraw.Draw(layer),(170,26),'本故事纯属虚构',face(27,False),(255,244,221,163),2,(42,28,17,92))
    return layer

def frame(episode,title,i,shot,timing,k,fps,last):
    t=k/fps
    u=k/max(1,timing['frames']-1)
    v=ease(u)
    p,o,a=shot['place'],shot['opts'],shot['actors']
    loc={'seat':'class','room':'class','note':'wood'}.get(p,p)
    time=o.get('time','day')
    side=o.get('side','normal')
    h,m=map(int,o.get('clock','10:10').split(':'))
    im=background(loc,time,side,o.get('title','我们班'),(h,m),fan_phase=t/(3.5 if p=='park' else .86))
    if p=='note':
        insert(im,' '.join(a),o.get('kind','note'),ease(k/max(1,timing['end'])))
        zoom=1.042+.073*v
        tx,ty=360,570
        roll=(-1 if i%2 else 1)*(2.5-.6*v)
    else:
        target=tableau(im,shot,i,t,u)
        if time=='rain' and loc in ('class','park','yard'):weather(im,t,loc,side)
        roll=0
        if target:
            tx,ty,_=target
            amount=.38 if p=='room' else .225 if len(a)>=3 else .135
            zoom=1.038+amount*ease(.18+u*1.17)
        else:
            zoom=1.01+.083*(v if i%3 else 1-v)
            tx,ty=(360+(-1)**i*72,535)
        if i==0:
            zoom=1.012+v*.043
            tx,ty=360,490
            im.alpha_composite(series(title,episode),(115,round(68-42*(1-ease(t/.36)))))
    raw=np.asarray(im)
    # The camera can travel toward a pupil but never outside the physical set.
    mat=cv2.getRotationMatrix2D((float(tx),float(ty)),roll,zoom)
    if p!='note':
        mat[0,2]=max(720*(1-zoom),min(0,(360-tx)*(.15 if target else .032)*v+mat[0,2]))
        mat[1,2]=max(1280*(1-zoom),min(0,mat[1,2]))
        if p=='room':
            mat[1,2]=min(mat[1,2],930-916*zoom)
    arr=cv2.warpAffine(raw,mat,(720,1280),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    arr=cv2.cvtColor(arr,cv2.COLOR_RGBA2RGB)
    rgb=Image.fromarray(cv2.add(arr,grain(),dtype=cv2.CV_8U))
    if not last or k<timing['end']+fps*.94:
        idx=sum(k>=b for b in timing['breaks'])
        overlay=cap(shot['text'].split('/')[idx])
        rgb.paste(overlay,(0,918),overlay)
        if i in (0,1):
            logo=disclaimer()
            rgb.paste(logo,(190,871),logo)
    if last and k>timing['frames']-fps*.85:
        rgb=Image.blend(rgb,Image.new('RGB',rgb.size,'#211b19'),ease(1+(k-timing['frames']+1)/fps/.85))
    return rgb

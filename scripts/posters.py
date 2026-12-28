"""Cloud print layout, 1080 x 1920. Two text elements and one custom illustration."""
import hashlib,importlib,json,random,math,sys
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from editions import HEADING,entry,selection,markdown

W,H=1080,1920
OUT=Path('build/companion')
COLOURS=(
 ('#204e48','#b13224','#f4d28a','#ecbf79','#fbedcc'),
 ('#263e58','#b23b25','#efc49c','#efb386','#fff0d6'),
 ('#293f44','#ad3428','#a9ccb0','#77a795','#fcf1d8'),
 ('#29404b','#ab3228','#a6c6d3','#82acba','#fbefd8'),
 ('#423735','#a63024','#f3c77a','#edac61','#fcf0d4'),
)
def pt(v):return round(1.5*v)
def bounds(x,y,w,h):return (pt(x),pt(y),pt(x+w),pt(y+h))
def poly(draw,pts,colour):draw.polygon([(pt(x),pt(y)) for x,y in pts],fill=colour)
def stroke(draw,pts,colour,width):
    draw.line([(pt(x),pt(y)) for x,y in pts],fill=colour,width=pt(width),joint='curve')

@lru_cache(maxsize=64)
def font(size,hand=False):
    if hand:return ImageFont.truetype('/usr/share/fonts/truetype/arphic/ukai.ttc',pt(size))
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',pt(size),index=2)

def words(draw,s,x,y,size,ink,hand=False,weight=0):
    f=font(size,hand)
    bx,by,ex,ey=draw.textbbox((0,0),s,font=f)
    left,top=round(pt(x)-(ex+bx)/2),round(pt(y)-(ey+by)/2)
    assert left+bx>=pt(31) and left+ex<=W-pt(31),(s,left,ex)
    draw.text((left,top),s,font=f,fill=ink,stroke_width=pt(weight),stroke_fill=ink)
    return (ex-bx)/1.5

def draw_cover(ep,info):
    n=int(ep)
    ink,red,light,dark,paper=COLOURS[([0,1,2,4,3,0,2,3][(n-1)%8]+(n-1)//8)%5]
    if n in (8,27,37):ink,red,light,dark,paper=COLOURS[3]
    if n==33:ink,red,light,dark,paper=COLOURS[0]
    rng=random.Random(n+81)
    bg=Image.new('RGBA',(W,H),paper)
    d=ImageDraw.Draw(bg,'RGBA')
    # Offset paper fibres and very shallow ruling.
    lines=Image.new('RGBA',bg.size)
    dl=ImageDraw.Draw(lines)
    for y in range(37,1280,39):
        stroke(dl,[(0,y),(720,y)],'#83674212',.78)
    for x in (29,33):
        stroke(dl,[(x,0),(x,1280)],'#ba684c28',1)
    for k in range(800):
        x=rng.randrange(W);y=rng.randrange(H)
        dl.line((x,y,x+rng.randint(2,8),y+rng.randint(-2,2)),fill='#7d5a3330',width=1)
    bg.alpha_composite(lines)
    # A low autumn sun sits behind the figures. The horizon and cast
    # shadows sit well below the headline and leave a clean bottom margin.
    d.ellipse(bounds(71,611,578,578),light)
    d.ellipse(bounds(-540,1095,1800,626),dark)
    d.ellipse(bounds(-60,1111,1030,564),light)
    for i in range(6):
        x=62+i*126+rng.randint(-20,20)
        y=1180+rng.randint(0,83)
        stroke(d,[(x,y),(x+rng.randint(20,72),y-2)],dark,1.6)
    art=Image.new('RGBA',(720,680))
    module=importlib.import_module('covers'+str(1+((n-1)//8)*8).zfill(2))
    module.paint(art,n)
    area=art.getbbox()
    if not area or area[2]-area[0]<290 or area[3]-area[1]<270:
        raise ValueError((ep,'incomplete illustration',area))
    # Scale the art to a consistent optical width without cropping heads or hands.
    x0,y0,x1,y1=area
    k=min(1.12,650/(x1-x0),563/(y1-y0))
    art=art.crop(area).resize((pt((x1-x0)*k),pt((y1-y0)*k)),Image.Resampling.LANCZOS)
    pos=((W-art.width)//2,pt(1165)-art.height)
    shade=Image.new('RGBA',art.size,'#482313')
    shade.putalpha(art.getchannel('A').point(lambda v:v*0.12).filter(ImageFilter.GaussianBlur(6)))
    bg.alpha_composite(shade,(pos[0]+5,pos[1]+10))
    bg.alpha_composite(art,pos)
    # Slightly irregular painted band. No episode or series id on the image.
    x=86
    band=[(x+7,97),(632,89),(626,104),(640,116),(632,146),(638,167),(85,177),
          (91,163),(79,147),(91,121)]
    poly(d,[(a+2,b+5) for a,b in band],'#debf8b')
    poly(d,band,ink)
    for k in range(4):
        y=93 if k<2 else 174
        stroke(d,[(98,y+k),(614,y-8+k)],ink,1.4)
    words(d,HEADING,360,132,54,'#ffefc9',True,1.0)
    for sign in (-1,1):
        for j in (-1,0,1):
            stroke(d,[(360+sign*287,135+14*j),(360+sign*(311-4*j*j),135+27*j)],red,4)
    rule=info['rule'].splitlines()
    centers={2:[306,442],3:[266,373,480],4:[243,331,419,507]}[len(rule)]
    limit={2:89,3:80,4:69}[len(rule)]
    sizes=[min(limit,math.floor(623/len(s))) for s in rule]
    for j,(s,y) in enumerate(zip(rule,centers)):
        size=min(sizes[j],min(sizes)+14)
        width=words(d,s,360,y,size,red if j==len(rule)-1 else ink,False,.45)
    # Wax pencil stroke below the consequence.
    y=centers[-1]+size*.64
    length=min(592,width+18)
    for dy,w in ((3,6),(11,1.8)):
        pts=[(360-length/2+length*i/80,y+dy-5*math.sin(math.pi*i/80)+rng.random()) for i in range(81)]
        stroke(d,pts,'#d77843' if dy==3 else '#c95635',w)
    # Fine monochrome texture remains quiet under the headline.
    rgb=np.asarray(bg.convert('RGB')).astype(np.int16)
    random_array=np.random.default_rng(n*531)
    grain=random_array.normal(0,2.5,(H,W,1)).astype(np.int16)
    rgb=np.clip(rgb+grain,0,255).astype('uint8')
    return Image.fromarray(rgb)

def publish(ids):
    OUT.mkdir(parents=True,exist_ok=True)
    entries=[]
    for ep in ids:
        title,info=entry(ep)
        stem=ep+' '+title
        cover=OUT/(stem+'.jpg')
        note=OUT/(stem+'.md')
        im=draw_cover(ep,info)
        im.save(cover,format='JPEG',quality=95,subsampling=0,optimize=True)
        with Image.open(cover) as img:
            assert img.size==(W,H) and img.mode=='RGB'
            img.verify()
        note.write_text(markdown(title,info),encoding='utf-8',newline='\n')
        filehash=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
        entries.append(dict(ep=ep,stem=stem,cover=filehash(cover),note=filehash(note),
                            rule=info['rule'],heading=HEADING))
        print(ep,title,im.size,cover.stat().st_size,flush=True)
    (OUT/'index.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf8')
    for i in range(0,len(entries),8):
        group=entries[i:i+8]
        sheet=Image.new('RGB',(4*324,((len(group)+3)//4)*576),'#392e27')
        for j,e in enumerate(group):
            with Image.open(OUT/(e['stem']+'.jpg')) as im:
                sheet.paste(im.resize((324,576),Image.Resampling.LANCZOS),((j%4)*324,(j//4)*576))
        sheet.save(OUT/f'contact-{i//8+1}.jpg',quality=92,subsampling=0)

if __name__=='__main__':publish(selection(sys.argv[1] if len(sys.argv)>1 else 'all'))

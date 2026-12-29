"""Print independent 3:4 and 4:3 cover compositions on the cloud runner."""
import hashlib, importlib, json, math, random, sys
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from editions import HEADING, entry, selection, markdown

OUT = Path('build/companion')
FORMATS = {
    'portrait': ((1080, 1440), '3x4竖版'),
    'landscape': ((1440, 1080), '4x3横版'),
}
COLOURS = (
 ('#204e48','#b13224','#f4d28a','#ecbf79','#fbedcc'),
 ('#263e58','#b23b25','#efc49c','#efb386','#fff0d6'),
 ('#293f44','#ad3428','#a9ccb0','#77a795','#fcf1d8'),
 ('#29404b','#ab3228','#a6c6d3','#82acba','#fbefd8'),
 ('#423735','#a63024','#f3c77a','#edac61','#fcf0d4'),
)
def pt(v): return round(v * 1.5)
def bounds(x,y,w,h): return tuple(pt(v) for v in (x,y,x+w,y+h))
def stroke(d,points,colour,width):
    d.line([(pt(x),pt(y)) for x,y in points],fill=colour,width=max(1,pt(width)),joint='curve')

@lru_cache(maxsize=64)
def font(size,hand=False):
    if hand: return ImageFont.truetype('/usr/share/fonts/truetype/arphic/ukai.ttc',pt(size))
    return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',pt(size),index=2)

def words(d,text,x,y,size,ink,box,hand=False,weight=0):
    face=font(size,hand)
    bx,by,ex,ey=d.textbbox((0,0),text,font=face)
    left,top=round(pt(x)-(ex+bx)/2),round(pt(y)-(ey+by)/2)
    pad=pt(weight)
    x0,y0,x1,y1=map(pt,box)
    if not(left+bx-pad>=x0 and left+ex+pad<=x1 and top+by-pad>=y0 and top+ey+pad<=y1):
        raise ValueError(('text outside layout',text,box))
    d.text((left,top),text,font=face,fill=ink,stroke_width=pad,stroke_fill=ink)
    return (ex-bx)/1.5

def illustration(ep):
    n=int(ep)
    art=Image.new('RGBA',(720,680))
    importlib.import_module('covers'+str(1+((n-1)//8)*8).zfill(2)).paint(art,n)
    box=art.getbbox()
    if not box or box[2]-box[0]<290 or box[3]-box[1]<270:
        raise ValueError((ep,'incomplete illustration',box))
    return art.crop(box)

def draw_cover(ep,info,kind,art):
    n=int(ep); width,height=FORMATS[kind][0]; wide=kind=='landscape'
    lw,lh=width/1.5,height/1.5
    palette=([0,1,2,4,3,0,2,3][(n-1)%8]+(n-1)//8)%5
    if n in (8,27,37): palette=3
    if n==33: palette=0
    ink,red,light,dark,paper=COLOURS[palette]
    rng=random.Random(n+81)
    bg=Image.new('RGBA',(width,height),paper)
    lines=Image.new('RGBA',bg.size); dl=ImageDraw.Draw(lines)
    for y in range(25,int(lh),35): stroke(dl,[(0,y),(lw,y)],'#83674212',.78)
    for x in (22,26): stroke(dl,[(x,0),(x,lh)],'#ba684c28',1)
    for _ in range(700):
        x,y=rng.randrange(width),rng.randrange(height)
        dl.line((x,y,x+rng.randint(2,8),y+rng.randint(-2,2)),fill='#7d5a3330',width=1)
    bg.alpha_composite(lines); d=ImageDraw.Draw(bg,'RGBA')
    if wide:
        centre,bottom,maxw,maxh=735,655,410,500
        d.ellipse(bounds(517,196,440,440),light)
        ground=643; tx,tw,hy,hs=263,444,129,44
        centres={2:[320,444],3:[281,382,483],4:[264,343,422,501]}
        limits={2:58,3:54,4:50}; text_box=(36,210,490,565)
    else:
        centre,bottom,maxw,maxh=360,900,650,432
        d.ellipse(bounds(87,411,546,546),light)
        ground=886; tx,tw,hy,hs=360,626,89,54
        centres={2:[232,342],3:[207,287,367],4:[185,260,335,410]}
        limits={2:80,3:68,4:60}; text_box=(40,148,680,458)
    d.ellipse(bounds(-380,ground,lw+760,470),dark)
    d.ellipse(bounds(-80,ground+15,lw+260,430),light)
    for i in range(7):
        x=28+i*lw/6+rng.randint(-12,12); y=ground+38+rng.randint(0,32)
        stroke(d,[(x,y),(x+48,y-2)],dark,1.4)
    k=min(pt(maxw)/art.width,pt(maxh)/art.height)
    fitted=art.resize((round(art.width*k),round(art.height*k)),Image.Resampling.LANCZOS)
    pos=(pt(centre)-fitted.width//2,pt(bottom)-fitted.height)
    shade=Image.new('RGBA',fitted.size,'#482313')
    shade.putalpha(fitted.getchannel('A').point(lambda v:round(v*.12)).filter(ImageFilter.GaussianBlur(5)))
    bg.alpha_composite(shade,(pos[0]+4,pos[1]+8)); bg.alpha_composite(fitted,pos)
    d=ImageDraw.Draw(bg,'RGBA')
    bw,bh=(452,70) if wide else (552,83); x0,y0=tx-bw/2,hy-bh/2
    points=[(x0+7,y0+6),(x0+bw-9,y0),(x0+bw-15,y0+17),(x0+bw,y0+27),
            (x0+bw-10,y0+bh-8),(x0+bw-4,y0+bh),(x0,y0+bh+4),
            (x0+6,y0+bh-14),(x0-7,y0+bh-27)]
    d.polygon([(pt(x+2),pt(y+4)) for x,y in points],fill='#debf8b')
    d.polygon([(pt(x),pt(y)) for x,y in points],fill=ink)
    words(d,HEADING,tx,hy,hs,'#ffefc9',(x0+10,y0+2,x0+bw-10,y0+bh),True,.8)
    rule=info['rule'].splitlines()
    sizes=[min(limits[len(rule)],math.floor(tw/len(s))) for s in rule]
    for j,(text,y) in enumerate(zip(rule,centres[len(rule)])):
        size=min(sizes[j],min(sizes)+10)
        length=words(d,text,tx,y,size,red if j==len(rule)-1 else ink,text_box,weight=.4)
    y=centres[len(rule)][-1]+size*.64; length=min(tw-12,length+12)
    for dy,pen in ((2,4),(9,1.4)):
        points=[(tx-length/2+length*i/80,y+dy-4*math.sin(math.pi*i/80)+rng.random()) for i in range(81)]
        stroke(d,points,'#d77843' if dy==2 else '#c95635',pen)
    pixels=np.asarray(bg.convert('RGB')).astype(np.int16)
    grain=np.random.default_rng(n*531).normal(0,2.2,(height,width,1)).astype(np.int16)
    return Image.fromarray(np.clip(pixels+grain,0,255).astype('uint8'))

def publish(ids):
    OUT.mkdir(parents=True,exist_ok=True); entries=[]
    digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    for ep in ids:
        title,info=entry(ep); stem=ep+' '+title; art=illustration(ep); covers={}
        for kind,(size,suffix) in FORMATS.items():
            path=OUT/(stem+' '+suffix+'.jpg'); image=draw_cover(ep,info,kind,art)
            image.save(path,format='JPEG',quality=93,subsampling=0,optimize=True)
            with Image.open(path) as printed:
                assert printed.size==size and printed.mode=='RGB'
                printed.verify()
            covers[kind]=dict(file=path.name,width=size[0],height=size[1],sha256=digest(path))
        note=OUT/(stem+'.md'); note.write_text(markdown(title,info),encoding='utf8',newline=chr(10))
        entries.append(dict(ep=ep,stem=stem,covers=covers,note=digest(note),rule=info['rule'],heading=HEADING))
        print(ep,title,'3:4 + 4:3',flush=True)
    (OUT/'index.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf8')
    for kind in FORMATS:
        tw,th=(270,360) if kind=='portrait' else (360,270)
        for start in range(0,len(entries),8):
            group=entries[start:start+8]
            sheet=Image.new('RGB',(tw*4,((len(group)+3)//4)*th),'#f3e8d2')
            for j,row in enumerate(group):
                with Image.open(OUT/row['covers'][kind]['file']) as image:
                    sheet.paste(image.resize((tw,th),Image.Resampling.LANCZOS),((j%4)*tw,(j//4)*th))
            sheet.save(OUT/f'contact-{kind}-{start//8+1}.jpg',quality=92,subsampling=0)

if __name__=='__main__': publish(selection(sys.argv[1] if len(sys.argv)>1 else 'all'))

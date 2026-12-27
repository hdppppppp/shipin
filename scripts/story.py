"""Read a shot list and prepare Mandarin cues."""
from pathlib import Path
import sys, re, json
def parse(path):
    lines=Path(path).read_text(encoding='utf-8-sig').strip().splitlines()
    title=lines[0].strip()
    if not re.fullmatch(r'[\w·，？！、 ]{1,32}',title): raise ValueError(title)
    shots=[]
    for n,line in enumerate(lines[1:],2):
        if not line.strip() or line.startswith('#'):continue
        text,scene,*options=line.split('|')
        text=text.strip()
        p,*actors=scene.strip().split()
        opts=dict(pair.split('=',1) for pair in ' '.join(options).split())
        if p not in 'class hall yard canteen stage seat room note office park track grove stop shop crossing notice stairs lunch library clinic campus home bedroom kitchen blocks noodle'.split():raise ValueError(line)
        for part in text.split('/'):
            if not part.strip() or part.count('*')%2:raise ValueError(f'Bad caption {n}: {line}')
        shots.append(dict(text=text,place=p,actors=actors,opts=opts))
    if not shots:raise ValueError('no shots')
    return title,shots

if __name__=='__main__':
    title,shots=parse(sys.argv[1])
    cues=[s['text'] for s in shots]  # Keep emphasis and captions until phoneme alignment.
    print(title,len(cues),'shots',sum(map(len,cues)),'characters')
    Path(sys.argv[2]).write_text(json.dumps(cues,ensure_ascii=False),encoding='utf-8')


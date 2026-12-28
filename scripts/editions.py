"""Validate the rule and publish its companion note. No media dependencies."""
from pathlib import Path
from story import parse
import json, re

OPENING = "我们学校有一个规矩。"
HEADING = "我们学校有个规矩"
SOURCE = Path(__file__).resolve().parents[1]

def selection(request):
    ids = sorted(p.stem for p in (SOURCE / 'stories').glob('*.txt') if re.fullmatch(r'[0-9]{2,4}',p.stem))
    wanted = ids if request == 'all' else list(dict.fromkeys(e.strip() for e in request.split(',')))
    if not wanted or not set(wanted).issubset(ids):
        raise ValueError('Unknown episode')
    return wanted

def entry(ep):
    if not re.fullmatch(r'[0-9]{2,4}',ep) or not int(ep):
        raise ValueError(ep)
    title, shots = parse(SOURCE / 'stories' / (ep + '.txt'))
    info=json.loads((SOURCE/'rules'/(ep+'.json')).read_text(encoding='utf-8-sig'))
    def need(ok, msg):
        if not ok:raise ValueError(ep+' '+msg)
    need(shots[0]['text']==OPENING and all(OPENING not in s['text'] for s in shots[1:]),'首句应独立出现一次')
    need(set(info)=={'rule','reality','analysis','question'},'校规解读缺少字段或包含多余字段')
    lines=info['rule'].split('\n')
    need(2<=len(lines)<=4 and all(re.fullmatch('[\u3400-\u9fff]{3,10}',s) for s in lines),'校规分为二至四行，每行三至十个汉字')
    need(len(''.join(lines))<=34 and HEADING not in ''.join(lines),'校规过长或重复标题')
    need(isinstance(info['analysis'],list) and len(info['analysis'])==2 and all(isinstance(x,str) and len(x)>=40 and '\n' not in x for x in info['analysis']),'需要两段完整的现实解读')
    need(4<=len(info['reality'])<=24 and info['question'].endswith('？'),'检查隐喻标题和问题')
    return title,info

def markdown(title,info):
    rule='，'.join(info['rule'].splitlines())
    story,real=info['analysis']
    return (f"# {title}\n\n> {HEADING}。{rule}。\n\n"
            f"## {info['reality']}\n\n{story}\n\n{real}\n\n"
            f"---\n\n**{info['question']}**\n")

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description='校验新片开头、封面文案和现实解读，可单独导出 Markdown')
    parser.add_argument('episodes',nargs='?',default='all')
    parser.add_argument('-o','--output',type=Path)
    args=parser.parse_args()
    ids=selection(args.episodes)
    for ep in ids:
        title,info=entry(ep)
        if args.output:
            args.output.mkdir(exist_ok=True,parents=True)
            (args.output/(ep+' '+title+'.md')).write_text(markdown(title,info),encoding='utf8',newline='\n')
    print(f'{len(ids)} 集开场、校规和解读均通过检查')

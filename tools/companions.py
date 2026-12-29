"""Validate cloud artwork, then collect covers and Markdown beside finished films."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from editions import HEADING,entry,markdown

SPECS={'portrait':((1080,1440),'3x4竖版'),'landscape':((1440,1080),'4x3横版')}

def artifact(source):
    rows=json.loads((source/'index.json').read_text('utf-8-sig'))
    if not isinstance(rows,list) or not rows: raise ValueError('校规清单为空或格式错误')
    ids,hashes,files=set(),set(),[]
    for row in rows:
        ep=row['ep']; title,info=entry(ep); stem=ep+' '+title
        if (ep in ids or row['stem']!=stem or row['heading']!=HEADING
                or row['rule']!=info['rule'] or set(row['covers'])!=set(SPECS)):
            raise ValueError(f'编号、片名、校规或封面格式不匹配：{stem}')
        ids.add(ep)
        for kind,(size,suffix) in SPECS.items():
            spec=row['covers'][kind]; name=stem+' '+suffix+'.jpg'
            if (spec['file']!=name or (spec['width'],spec['height'])!=size
                    or spec['sha256'] in hashes): raise ValueError(f'封面清单有误：{name}')
            data=(source/name).read_bytes()
            if sha256(data).hexdigest()!=spec['sha256']: raise ValueError(f'封面校验失败：{name}')
            hashes.add(spec['sha256'])
            with Image.open(BytesIO(data)) as image:
                if (image.size!=size or image.format!='JPEG' or image.mode!='RGB'
                        or image.getexif().get(274,1)!=1): raise ValueError(f'封面规格有误：{name}')
                image.load()
            files.append((Path('封面')/name,data))
        name=stem+'.md'; data=(source/name).read_bytes()
        if sha256(data).hexdigest()!=row['note'] or data!=markdown(title,info).encode('utf8'):
            raise ValueError(f'解读与当前分镜不匹配：{name}')
        files.append((Path('Markdown')/name,data))
    return rows,files

def validate(source,dest):
    rows,files=artifact(source); pending=[]
    for row in rows:
        film=dest/'视频'/(row['stem']+'.mp4')
        if not film.is_file() or film.is_symlink() or not film.stat().st_size:
            raise ValueError(f'未找到同名成片：{film}')
    for relative,data in files:
        path=dest/relative
        if path.parent.is_symlink() or path.is_symlink() or (path.exists() and path.read_bytes()!=data):
            raise FileExistsError(f'已有不同版本，请先单独核对：{path}')
        if not path.exists(): pending.append((path,data))
    return len(rows),pending

def main():
    parser=argparse.ArgumentParser(description='校验两种比例的封面及解读，配齐为三个目录')
    parser.add_argument('source',type=Path)
    parser.add_argument('--dest',type=Path,help='包含“视频”目录的交付根目录')
    parser.add_argument('--check-only',action='store_true')
    parser.add_argument('--art-only',action='store_true',help='仅核对附件，不要求视频且不写文件')
    args=parser.parse_args()
    if args.art_only:
        rows,files=artifact(args.source)
        print(f'附件核对通过：{len(rows)} 集，{len(files)} 个配套文件'); return
    if not args.dest: parser.error('配齐成片需要 --dest')
    count,pending=validate(args.source,args.dest)
    if not args.check_only:
        for target,data in pending:
            target.parent.mkdir(parents=True,exist_ok=True)
            with target.open('xb') as stream: stream.write(data)
    print(f'核对通过 {count} 集，'+('待写入' if args.check_only else '已写入')+f' {len(pending)} 个配套文件')

if __name__=='__main__': main()

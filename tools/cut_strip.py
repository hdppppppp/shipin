"""Sample both sides of explicit cut boundaries in one received episode."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path
import cv2
import numpy as np


def sample(film, proof, cuts, output, width=270, rows=4):
    meta=json.loads((proof/'media.json').read_text('utf-8'))
    cues=json.loads((proof/'timing.json').read_text('utf-8'))
    with film.open('rb') as stream:
        if film.name!=meta['file'] or file_digest(stream,'sha256').hexdigest()!=meta['sha256']:
            raise ValueError('成片与校样不匹配')
    fps=meta['fps']
    if fps not in (30,60) or not cues or any(c['frames']<1 for c in cues):
        raise ValueError('时间表或帧率不匹配')
    if not cuts or any(n<1 or n>=len(cues) for n in cuts):
        raise ValueError('切点 N 表示第 N 镜与 N+1 镜之间，编号超出范围')
    total=sum(c['frames'] for c in cues)
    if abs(total/fps-meta['seconds'])>.011:raise ValueError('总时长不匹配')
    if output.exists():raise FileExistsError('请选择新的抽帧目录')
    height=round(width*16/9);cell=height+32
    pages=[np.full((min(rows,len(cuts)-j)*cell,width*4,3),232,np.uint8)
           for j in range(0,len(cuts),rows)]
    samples={};boundaries=[];start=0
    for n,cue in enumerate(cues,1):
        start+=cue['frames']
        if n not in cuts:continue
        row=cuts.index(n);next_count=cues[n]['frames']
        indices=(start-1-min(round(fps*.1),cue['frames']-1),start-1,
                 start,start+min(round(fps*.1),next_count-1))
        boundaries.append(dict(cut=n,seconds=round(start/fps,6),frames=indices))
        page,local=divmod(row,rows)
        cv2.putText(pages[page],f'{n:02} -> {n+1:02}  {start/fps:.3f}s',
                    (6,local*cell+23),cv2.FONT_HERSHEY_SIMPLEX,.57,(30,55,35),1,cv2.LINE_AA)
        for col,idx in enumerate(indices):samples.setdefault(idx,[]).append((page,local,col))
    cap=cv2.VideoCapture(str(film))
    try:
        if not cap.isOpened():raise ValueError('无法读取成片')
        size=(round(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),round(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)))
        if size!=(1080,1920) or abs(cap.get(cv2.CAP_PROP_FPS)-fps)>.01:
            raise ValueError('视频尺寸或帧率不匹配')
        for i in range(max(samples)+1):
            if not cap.grab():raise ValueError(f'第 {i} 帧读取失败')
            if i not in samples:continue
            ok,frame=cap.retrieve()
            if not ok:raise ValueError(f'第 {i} 帧解码失败')
            small=cv2.resize(frame,(width,height),interpolation=cv2.INTER_AREA)
            for colour,stroke in (((0,0,0),3),((255,255,255),1)):
                cv2.putText(small,f'{i/fps:.3f}s',(6,19),cv2.FONT_HERSHEY_SIMPLEX,.43,
                            colour,stroke,cv2.LINE_AA)
            for page,row,col in samples[i]:
                y=row*cell+32
                pages[page][y:y+height,col*width:(col+1)*width]=small
    finally:cap.release()
    output.mkdir(parents=True)
    for n,page in enumerate(pages,1):
        ok,data=cv2.imencode('.jpg',page,[cv2.IMWRITE_JPEG_QUALITY,94])
        if not ok:raise ValueError('JPG 编码失败')
        with (output/f'cuts-{n:02}.jpg').open('xb') as stream:stream.write(data.tobytes())
    record=dict(file=film.name,sha256=meta['sha256'],fps=fps,boundaries=boundaries,
                visual_acceptance='pending')
    (output/'cuts.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf8')
    print(f'{len(cuts)} 个切点，{len(cuts)*4} 帧对照，{len(pages)} 张图；待人工判读')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('film',type=Path)
    p.add_argument('proof',type=Path)
    p.add_argument('--cuts',required=True,help='逗号分隔镜号 N，对照第 N 镜与 N+1 镜')
    p.add_argument('--width',type=int,default=270)
    p.add_argument('--rows',type=int,default=4)
    p.add_argument('-o','--output',type=Path,required=True)
    a=p.parse_args()
    try:
        cuts=list(dict.fromkeys(int(n) for n in a.cuts.split(',')))
        if not 112<=a.width<=360 or not 1<=a.rows<=6:p.error('宽度112—360，行数1—6')
        sample(a.film,a.proof,cuts,a.output,a.width,a.rows)
    except (ValueError,OSError,KeyError,cv2.error) as exc:p.error(str(exc))


if __name__=='__main__':main()

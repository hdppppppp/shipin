"""Decode and measure a received film locally, in a single FFmpeg pass."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

import cv2


def audit(film, proof, ffmpeg):
    meta=json.loads((proof/'media.json').read_text('utf8'))
    timeline=json.loads((proof/'timing.json').read_text('utf8'))
    with film.open('rb') as stream:
        digest=hashlib.file_digest(stream,'sha256').hexdigest()
    if digest!=meta['sha256'] or film.name!=meta['file']:
        raise ValueError('成片与收片记录不符')
    cap=cv2.VideoCapture(str(film))
    try:
        if not cap.isOpened():raise ValueError('无法读取视频')
        width,height=round(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),round(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps=cap.get(cv2.CAP_PROP_FPS)
        frames=round(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if ((width,height)!=(1080,1920) or abs(fps-60)>.001
                or frames!=sum(c['frames'] for c in timeline)):
            raise ValueError('尺寸、帧率或帧数有误')
    finally:cap.release()
    result=subprocess.run([str(ffmpeg),'-nostdin','-hide_banner','-xerror','-v','info',
        '-i',str(film),'-af','volumedetect','-f','null','-'],capture_output=True,
        text=True,encoding='utf8',errors='replace',check=True)
    mean=re.search(r'mean_volume: ([-.0-9]+) dB',result.stderr)
    peak=re.search(r'max_volume: ([-.0-9]+) dB',result.stderr)
    if not mean or not peak:raise ValueError('缺少音量数据')
    mean,peak=float(mean[1]),float(peak[1])
    if not -30<mean<-10:raise ValueError(f'音量异常：{mean} dBFS')
    return dict(file=film.name,sha256=digest,bytes=film.stat().st_size,width=width,
        height=height,fps=fps,frames=frames,seconds=round(frames/fps,3),
        mean_dbfs=mean,peak_dbfs=peak,complete_decode=True,acceptance='local_media_passed')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('film',type=Path)
    p.add_argument('proof',type=Path)
    p.add_argument('--ffmpeg',type=Path,required=True)
    p.add_argument('-o','--output',type=Path,required=True)
    a=p.parse_args()
    result=audit(a.film,a.proof,a.ffmpeg)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(result,ensure_ascii=False))

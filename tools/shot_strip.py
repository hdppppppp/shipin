"""Audit a finished MP4 against its proof and sample successive poses in each selected shot."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path

import cv2
import numpy as np


def sample(film, proof, selected, output, width):
    meta = json.loads((proof / 'media.json').read_text('utf-8'))
    cues = json.loads((proof / 'timing.json').read_text('utf-8'))
    with film.open('rb') as stream:
        if meta['file'] != film.name or file_digest(stream, 'sha256').hexdigest() != meta['sha256']:
            raise ValueError('成片与校样不匹配')
    fps = meta['fps']
    total = sum(c['frames'] for c in cues)
    if fps not in (30, 60) or not cues or abs(total / fps - meta['seconds']) > .011:
        raise ValueError('帧率或总时长有误')
    if any(n < 1 or n > len(cues) for n in selected):
        raise ValueError('镜号超出范围')
    motion = meta.get('motion')
    source = proof / 'motion.json'
    if source.exists():
        records = json.loads(source.read_text('utf-8'))
        if motion is not None and motion != records:
            raise ValueError('两份动效记录不一致')
        motion = records
    if motion is not None and len(motion) != len(cues):
        raise ValueError('重复帧记录与镜数不符')
    samples = {}
    marks = (0, .25, .50, .75, 1.)
    height = round(width * 16 / 9)
    sheet = np.zeros((len(selected) * height, width * len(marks), 3), np.uint8)
    start = 0
    for n, cue in enumerate(cues, 1):
        count = cue['frames']
        if count < 1 or len(cue['voice']) != count or not 0 <= cue['start'] <= cue['end'] <= count:
            raise ValueError(f'第 {n} 镜口型或时间表有误')
        if motion is not None:
            m = motion[n-1]
            if (m['shot'] != n or m['frames'] != count
                    or not 0 <= m['longest'] <= m['duplicates'] < count):
                raise ValueError(f'第 {n} 镜重复帧数据有误')
        if n in selected:
            row = selected.index(n)
            for col, mark in enumerate(marks):
                idx = start + round(mark * (count - 1))
                samples.setdefault(idx, []).append((row, col))
            hold = '无数据' if motion is None else f"{m['duplicates']}，最长连续 {m['longest']}"
            print(f'第 {n} 镜  {start / fps:.3f} 秒  共 {count} 帧  重复帧 {hold}')
        start += count
    cap = cv2.VideoCapture(str(film))
    previous = None
    pts = hasattr(cv2, 'CAP_PROP_PTS') and cap.isOpened() and cap.getBackendName() == 'FFMPEG'
    try:
        if not cap.isOpened() or abs(cap.get(cv2.CAP_PROP_FPS) - fps) > .01:
            raise ValueError('无法打开成片，或帧率与校样不一致')
        size = (int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)))
        sar = (cap.get(cv2.CAP_PROP_SAR_NUM), cap.get(cv2.CAP_PROP_SAR_DEN))
        # Missing SAR is normal for square-pixel MP4 files.
        if (size != (1080, 1920) or cap.get(cv2.CAP_PROP_ORIENTATION_META) % 360
                or (sar[0] > 0 and sar[0] != sar[1])):
            raise ValueError(f'视频应为 1080×1920 竖屏，实际为 {size}，像素宽高比 {sar}')
        cover = film.with_suffix('.jpg')
        if cover.exists():
            poster = cv2.imdecode(np.fromfile(cover, dtype=np.uint8), cv2.IMREAD_COLOR)
            if poster is None or poster.shape[:2][::-1] != size:
                raise ValueError(f'封面与视频的尺寸或方向不一致 {cover.name}')
        for i in range(total):
            ok, frame = cap.read()
            if not ok:
                raise ValueError(f'第 {i} 帧解码失败')
            if pts:
                now = cap.get(cv2.CAP_PROP_PTS)
                if previous is not None and abs(now - previous - 1) > .01:
                    raise ValueError(f'第 {i} 帧时间戳不连续')
                previous = now
            if i in samples:
                small = cv2.resize(frame, (width, height), interpolation=cv2.INTER_AREA)
                for row, col in samples[i]:
                    label = f'{selected[row]:02}  {i / fps:.2f}s'
                    for color, stroke in (((0,0,0),3), ((255,255,255),1)):
                        cv2.putText(small, label, (5,17), cv2.FONT_HERSHEY_SIMPLEX, .4, color, stroke)
                    sheet[row*height:(row+1)*height, col*width:(col+1)*width] = small
        if cap.grab():
            raise ValueError('成片帧数多于校样')
    finally:
        cap.release()
    output.parent.mkdir(parents=True, exist_ok=True)
    ok, data = cv2.imencode('.jpg', sheet, [cv2.IMWRITE_JPEG_QUALITY, 92])
    if not ok:
        raise ValueError('无法编码抽帧图')
    with output.open('xb') as stream:
        stream.write(data.tobytes())
    print(f'{total} 帧，{fps} fps，' + ('时间戳连续' if pts else '当前解码器不提供时间戳'))


def main():
    p = argparse.ArgumentParser(description='检查完整成片并按镜号输出五个动作时点')
    p.add_argument('film', type=Path)
    p.add_argument('proof', type=Path, help='含 media.json 和 timing.json 的 proof-NN 目录')
    p.add_argument('--shots', required=True, help='镜号从 1 开始，用逗号分隔')
    p.add_argument('--width', type=int, default=184)
    p.add_argument('-o', '--output', required=True, type=Path)
    a = p.parse_args()
    try:
        selected = list(dict.fromkeys(int(n) for n in a.shots.split(',')))
        if not 1 <= len(selected) <= 12 or not 112 <= a.width <= 360:
            p.error('一次选 1 至 12 镜，单格宽度在 112 至 360 之间')
        if a.output.suffix.lower() != '.jpg' or a.output.exists():
            p.error('请指定尚未使用的 JPG 文件名')
        sample(a.film, a.proof, selected, a.output, a.width)
    except (ValueError, OSError, KeyError, cv2.error) as error:
        p.error(str(error))


if __name__ == '__main__':
    main()

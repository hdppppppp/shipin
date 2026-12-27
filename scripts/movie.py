"""Run on GitHub-hosted Linux. Emit a checked MP4, proof sheets and timing data."""
import sys, os, subprocess, json, hashlib, re
from pathlib import Path
from PIL import Image
from story import parse
from cinema import frame
from sound import build

FPS=15
ROOT=Path('build')
def run(args):
    return subprocess.check_output(args,stderr=subprocess.STDOUT,text=True)

def check(path,expected):
    meta=json.loads(run(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams']
    video=next(s for s in meta if s['codec_type']=='video')
    audio=next(s for s in meta if s['codec_type']=='audio')
    if (video['width'],video['height'],video['codec_name'],audio['codec_name'])!=(1080,1920,'h264','aac'):
        raise ValueError('Unexpected media format')
    for s in (video,audio):
        if abs(float(s['duration'])-expected)>.09:raise ValueError('Timeline mismatch')
    stats=run(['ffmpeg','-nostdin','-hide_banner','-v','info','-i',str(path),'-af','volumedetect','-vn','-f','null','-'])
    level=float(re.search(r'mean_volume: ([-.0-9]+) dB',stats).group(1))
    if not -30<level<-10:raise ValueError(f'Unexpected mean level {level}')
    subprocess.run(['ffmpeg','-nostdin','-xerror','-v','error','-i',str(path),'-f','null','-'],check=True)
    with path.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    result=dict(file=path.name,seconds=round(expected,2),volume=level,sha256=sha,bytes=path.stat().st_size)
    print('VERIFIED',json.dumps(result,ensure_ascii=False),flush=True)
    (ROOT/'check'/'media.json').write_text(json.dumps(result,ensure_ascii=False),encoding='utf8')
    if 'GITHUB_STEP_SUMMARY' in os.environ:
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f:
            print(f"**{path.name}** · {expected:.1f} 秒 · 1080×1920 · H.264 / AAC · {level} dBFS\n\nSHA-256 `{sha}`",file=f)

def main(episode,mode):
    title,shots=parse('stories/'+episode+'.txt')
    out=ROOT/'final'/(episode+' '+title+'.mp4')
    song=ROOT/'mix.wav'
    timings=build(episode,shots,ROOT/'voice',song,FPS)
    (ROOT/'check'/'timing.json').write_text(json.dumps(timings),encoding='utf8')
    count=sum(t['frames'] for t in timings)
    print(f'{len(shots)} shots, {count} exposures, {count/FPS:.2f}s')
    sheet=Image.new('RGB',(6*162,288*((len(shots)+5)//6)),'#372e29')
    proc=None
    if mode=='render':
        proc=subprocess.Popen(['ffmpeg','-loglevel','error','-nostdin','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280',
            '-r',str(FPS),'-i','pipe:0','-i',str(song),'-map','0:v','-map','1:a',
            '-vf','scale=1080:1920:flags=lanczos,format=yuv420p,fps=30','-c:v','libx264','-preset','veryfast',
            '-threads','3','-crf','18','-g','60','-c:a','aac','-b:a','160k','-movflags','+faststart',
            '-metadata','title=梧桐小学 · '+title,str(out)],stdin=subprocess.PIPE)
    try:
        for i,(shot,timing) in enumerate(zip(shots,timings)):
            mark=round(timing['end']*(.87 if shot['opts'].get('kind')=='sign' else .55))
            print(f'{i+1:02}  {timing["frames"]:3}  {shot["text"]}')
            for k in range(timing['frames']) if proc else [mark]:
                rgb=frame(episode,title,i,shot,timing,k,FPS,i==len(shots)-1)
                if k==mark:
                    sheet.paste(rgb.resize((162,288),Image.Resampling.LANCZOS),(162*(i%6),288*(i//6)))
                if proc:proc.stdin.write(rgb.tobytes())
    finally:
        if proc:
            proc.stdin.close()
            rc=proc.wait()
    sheet.save(ROOT/'check'/'proof.jpg',quality=88)
    if proc:
        if rc:raise RuntimeError(f'Encoder exited with status {rc}')
        check(out,count/FPS)

if __name__=='__main__':main(*sys.argv[1:])

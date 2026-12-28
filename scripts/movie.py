"""Run on GitHub-hosted Linux. Emit a checked MP4, proof sheets and timing data."""
import sys, os, subprocess, json, hashlib, re
from pathlib import Path
from PIL import Image
import av
from imageio_ffmpeg import get_ffmpeg_exe
from story import parse
from cinema import frame
from sound import build
from exposures import draw, ROW

FPS=60
FFMPEG=get_ffmpeg_exe()
ROOT=Path('build')
def run(args):
    return subprocess.check_output(args,stderr=subprocess.STDOUT,text=True)

def check(path,expected,episode,shots,motion):
    with av.open(str(path)) as mp4:
        video,audio=mp4.streams.video[0],mp4.streams.audio[0]
        if (video.width,video.height,video.codec_context.name,audio.codec_context.name,video.average_rate)!=(1080,1920,'h264','aac',FPS):
            raise ValueError('Unexpected media format')
        if video.frames != round(expected*FPS):
            raise ValueError('Video frame count changed in the encoder')
        for s in (video,audio):
            if abs(float(s.duration*s.time_base)-expected)>.09:raise ValueError('Timeline mismatch')
    stats=run([FFMPEG,'-nostdin','-hide_banner','-v','info','-i',str(path),'-af','volumedetect','-vn','-f','null','-'])
    level=float(re.search(r'mean_volume: ([-.0-9]+) dB',stats).group(1))
    if not -30<level<-10:raise ValueError(f'Unexpected mean level {level}')
    subprocess.run([FFMPEG,'-nostdin','-xerror','-v','error','-i',str(path),'-f','null','-'],check=True)
    with path.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
    result=dict(file=path.name,seconds=round(expected,2),volume=level,sha256=sha,bytes=path.stat().st_size,fps=FPS,speaker=os.getenv('SPEAKER'))
    result.update(motion=motion,shots=len(shots), opening=shots[0]['text'],
                  story_sha256=hashlib.sha256(Path('stories',episode+'.txt').read_text('utf-8-sig').encode()).hexdigest(),
                  revision=os.getenv('GITHUB_SHA'))
    if os.getenv('MODE')=='render' and os.getenv('SPEAKER')=='authorized-zipvoice':
        from reuse import keys
        audio_key,film_key=keys()
        result.update(audio_key=audio_key,film_key=film_key,mix_run=os.getenv('MIX_RUN') or None)
    print('VERIFIED',json.dumps(result,ensure_ascii=False),flush=True)
    (ROOT/'check'/'media.json').write_text(json.dumps(result,ensure_ascii=False),encoding='utf8')
    if 'GITHUB_STEP_SUMMARY' in os.environ:
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f:
            print(f"**{path.name}** · {expected:.1f} 秒 · 1080×1920 · {FPS} fps · H.264 / AAC · {level} dBFS\n\nSHA-256 `{sha}`",file=f)

def main(episode,mode):
    title,shots=parse('stories/'+episode+'.txt')
    out=ROOT/'final'/(episode+' '+title+'.mp4')
    song=ROOT/'mix.wav'
    reuse=os.getenv('MIX_RUN')
    if reuse:
        source=ROOT/'release'
        song=source/'film'/out.name
        meta=json.loads((source/'proof'/'media.json').read_text())
        timings=json.loads((source/'proof'/'timing.json').read_text())
        if meta['fps']==30:
            # Retain original subtitle boundaries. Interpolate the jaw
            # energy envelope only, never the artwork.
            for cue in timings:
                for key in ('start','end','frames'):
                    cue[key]*=2
                cue['breaks']=[b*2 for b in cue['breaks']]
                v=cue['voice']
                cue['voice']=[round(x,4) for j,a in enumerate(v)
                              for x in (a,.5*(a+v[min(j+1,len(v)-1)]))]
    else:
        timings=build(episode,shots,ROOT/'voice',song,FPS)
    (ROOT/'check'/'timing.json').write_text(json.dumps(timings),encoding='utf8')
    count=sum(t['frames'] for t in timings)
    print(f'{len(shots)} shots, {count} exposures, {count/FPS:.2f}s')
    sheet=Image.new('RGB',(6*162,288*((len(shots)+5)//6)),'#372e29')
    proc=None
    motion=[]
    if mode=='render':
        proc=subprocess.Popen([FFMPEG,'-loglevel','error','-nostdin','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280',
            '-r',str(FPS),'-i','pipe:0','-i',str(song),'-map','0:v','-map','1:a',
            '-vf','scale=1080:1920:flags=lanczos,format=yuv420p','-c:v','libx264','-preset','veryfast',
            '-threads','3','-crf','19','-g',str(2*FPS),
            *(['-c:a','copy'] if reuse else ['-c:a','aac','-b:a','160k']),'-movflags','+faststart',
            str(out)],stdin=subprocess.PIPE)
    pixels=draw(episode,title,shots,timings,FPS) if proc else None
    try:
        for i,(shot,timing) in enumerate(zip(shots,timings)):
            mark=round(timing['end']*(.87 if shot['opts'].get('kind')=='sign' else .55))
            if i==len(shots)-1:
                mark=min(timing['frames']-1,timing['end']+round(.48*FPS))
            print(f'{i+1:02}  {timing["frames"]:3}  {shot["text"]}')
            prev=None
            repeats=run_length=longest=0
            for k in range(timing['frames']) if proc else [mark]:
                if proc:
                    index,exposure,data=next(pixels)
                    if (index,exposure)!=(i,k):
                        raise RuntimeError('Inconsistent shot order')
                    if k==mark:rgb=Image.frombytes('RGB',(720,1280),data)
                else:
                    rgb=frame(episode,title,i,shot,timing,k,FPS,i==len(shots)-1)
                if k==mark:
                    sheet.paste(rgb.resize((162,288),Image.Resampling.LANCZOS),(162*(i%6),288*(i//6)))
                if i==0 and k==mark:
                    rgb.resize((360,640),Image.Resampling.LANCZOS).save(ROOT/'check'/'opening.jpg',quality=92)
                if proc:
                    # Compare native exposures above the subtitles, within each shot.
                    crop=data[128*ROW:900*ROW]
                    if prev==crop:
                        repeats+=1
                        run_length+=1
                        longest=max(longest,run_length)
                    else:
                        run_length=0
                    prev=crop
                    proc.stdin.write(data)
            if proc:
                motion.append(dict(shot=i+1,frames=timing['frames'],duplicates=repeats,longest=longest))
    finally:
        if proc:
            pixels.close()
            proc.stdin.close()
            rc=proc.wait()
    sheet.save(ROOT/'check'/'proof.jpg',quality=88)
    if proc:
        if rc:raise RuntimeError(f'Encoder exited with status {rc}')
        (ROOT/'check'/'motion.json').write_text(json.dumps(motion),encoding='utf8')
        check(out,count/FPS,episode,shots,motion)

if __name__=='__main__':main(*sys.argv[1:])

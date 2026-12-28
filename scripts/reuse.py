"""Reuse only verified releases of the same authorized studio on main.

The Actions cache contains a run number, never recordings, transcripts,
reference derivatives, dry narration or movies. Downloads expire with the
normal release artifacts. A pinned run is strict, automatic lookup is optional.
"""
from pathlib import Path
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

from story import parse

ROOT=Path('build')
INDEX=ROOT/'release-index'/'run.txt'
SOURCE=ROOT/'release'
EP=os.environ.get('EP','')
REPO='hdppppppp/shipin'


def digest(paths, salt):
    h=hashlib.sha256(json.dumps(salt,sort_keys=True,ensure_ascii=False).encode())
    for path in sorted(paths):
        h.update(path.name.encode()+b'\0'+hashlib.sha256(path.read_bytes()).digest())
    return h.hexdigest()


def keys():
    _,shots=parse('stories/'+EP+'.txt')
    scripts=Path('scripts')
    params=[EP,os.environ['SPEAKER'],float(os.environ['SPEED']),int(os.environ['STEPS']),
            os.environ.get('VOICE_EDITION','1')]
    for shot in shots:
        opts=shot['opts']
        params.append([shot['text'],opts.get('gap'),opts.get('fx'),opts.get('time')=='rain'])
    audio=digest([scripts/name for name in (
        'zip_reader.py','isolate.py','sound.py','story.py','requirements-isolate.txt',
        'requirements-zip.txt','requirements-film.txt')],params)
    files=[p for p in scripts.glob('*.py') if not p.name.startswith(('covers','posters','editions'))]
    files.extend([Path('stories/'+EP+'.txt'),Path('.github/workflows/studio.yml')])
    return audio,digest(files,audio)


def emit(key,value):
    with open(os.environ['GITHUB_OUTPUT'],'a') as f:
        print(f'{key}={value}',file=f)


def fetch(run):
    def gh(*args):
        return subprocess.check_output(['gh',*args],timeout=150,text=True)
    info=json.loads(gh('api',f'repos/{REPO}/actions/runs/{run}'))
    if (info['event']!='workflow_dispatch' or info['head_branch']!='main'
            or info['path']!='.github/workflows/studio.yml'
            or info['actor']['login']!=REPO.split('/')[0]
            or info['head_repository']['full_name']!=REPO
            or not info['display_title'].endswith(' · render')):
        raise ValueError('Not an authorized render on main')
    for kind in ('proof','film'):
        gh('run','download',str(run),'-R',REPO,'-n',f'{kind}-{EP}','-D',str(SOURCE/kind))
    return info['head_sha']


def validate(run,revision,pinned):
    proof=SOURCE/'proof'
    meta=json.loads((proof/'media.json').read_text())
    times=json.loads((proof/'timing.json').read_text())
    story=Path('stories/'+EP+'.txt')
    title,shots=parse(story)
    film=SOURCE/'film'/(EP+' '+title+'.mp4')
    audio,key=keys()
    fps=meta['fps']
    same=meta.get('story_sha256')==hashlib.sha256(story.read_text('utf-8-sig').encode()).hexdigest()
    # Older releases have no input fingerprints. An explicit operator choice
    # can reuse their mix only with the complete, identical shot list.
    legacy=(pinned and 'audio_key' not in meta and same and float(os.environ['SPEED'])==1.
            and int(os.environ['STEPS'])==4 and os.environ.get('VOICE_EDITION','1')=='1')
    if not legacy and meta.get('audio_key')!=audio:
        raise ValueError('Narration, sound design or synthesis parameters changed')
    if (meta['revision']!=revision or meta['speaker']!='authorized-zipvoice'
            or meta['file']!=film.name or film.stat().st_size!=meta['bytes']
            or meta['opening']!=shots[0]['text'] or len(times)!=meta['shots']
            or len(times)!=len(shots) or fps not in (30,60)
            or abs(sum(x['frames'] for x in times)/fps-meta['seconds'])>.01):
        raise ValueError('Inconsistent studio proof')
    for shot,t in zip(shots,times):
        if (len(t['voice'])!=t['frames'] or not 0<=t['start']<t['end']<=t['frames']
                or len(t['breaks'])!=shot['text'].count('/')):
            raise ValueError('Bad cue bounds')
    with film.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest()!=meta['sha256']:
            raise ValueError('Film digest mismatch')
    if same and meta.get('film_key')==key and fps==60:
        for name in ('media.json','motion.json','timing.json','proof.jpg','opening.jpg'):
            shutil.copyfile(proof/name,ROOT/'check'/name)
        shutil.copyfile(film,ROOT/'final'/film.name)
        meta['render_revision']=meta.get('render_revision',meta['revision'])
        meta.update(revision=os.environ['GITHUB_SHA'],reused_film_run=run)
        (ROOT/'check'/'media.json').write_text(json.dumps(meta,ensure_ascii=False))
        return 'film'
    return 'mix'


def restore():
    request=os.environ.get('REUSE','auto').strip() or 'auto'
    if request=='fresh':
        return
    pinned=request!='auto'
    if not pinned and not INDEX.exists():
        return
    run=request if pinned else INDEX.read_text().strip()
    if not re.fullmatch('[0-9]{1,18}',run):
        raise ValueError('Expected auto, fresh or a numeric studio run')
    try:
        result=validate(run,fetch(run),pinned)
    except (OSError,subprocess.SubprocessError,KeyError,ValueError,TypeError) as exc:
        if pinned:
            raise
        print('Prior release unavailable, preparing a fresh render:',type(exc).__name__)
        return
    print('Verified reuse:',result,'from',run,flush=True)
    emit('hit',result)
    emit('source',run)
    with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f:
        print(f'**{EP}** · verified {result} from run {run}',file=f)


if __name__=='__main__':
    if sys.argv[1]=='key':
        emit('audio',keys()[0])
    elif sys.argv[1]=='restore':
        restore()
    elif sys.argv[1]=='record':
        INDEX.parent.mkdir(exist_ok=True,parents=True)
        INDEX.write_text(os.environ['GITHUB_RUN_ID'])
    else:
        raise SystemExit('Expected key, restore or record')

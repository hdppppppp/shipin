"""Bounded, ordered drawing on a Linux Actions runner. No frame files."""
from collections import deque
import multiprocessing as mp
import mmap
import os
from cinema import frame

ROW=720*3
SIZE=1280*ROW
BLOCK=6


def _draw(slot,i,start,stop):
    ep,title,shots,timings,fps=_scene
    for j,k in enumerate(range(start,stop)):
        rgb=frame(ep,title,i,shots[i],timings[i],k,fps,i+1==len(shots))
        pos=(slot*BLOCK+j)*SIZE
        _buffer[pos:pos+SIZE]=rgb.tobytes()
    return slot


def _tasks(timings):
    for i,t in enumerate(timings):
        for start in range(0,t['frames'],BLOCK):
            yield i,start,min(start+BLOCK,t['frames'])


def draw(ep,title,shots,timings,fps):
    """Pre-fork immutable shot data. Only small job descriptors cross the queue.

    Each worker owns a slot until its bytes have been consumed by the encoder.
    Reading in submission order makes camera timing independent of CPU load.
    """
    global _scene,_buffer
    _scene=ep,title,shots,timings,fps
    workers=min(3,max(1,len(os.sched_getaffinity(0))-1))
    slots=workers*2+1
    pending=deque()
    print('Drawing workers:',workers,'buffer MiB:',slots*BLOCK*SIZE//2**20,flush=True)
    with mmap.mmap(-1,slots*BLOCK*SIZE) as _buffer, mp.get_context('fork').Pool(workers) as pool:
        def consume():
            handle,slot,i,start,stop=pending.popleft()
            if handle.get()!=slot:
                raise RuntimeError('Out-of-order exposure')
            for j,k in enumerate(range(start,stop)):
                pos=(slot*BLOCK+j)*SIZE
                yield i,k,_buffer[pos:pos+SIZE]
        for n,task in enumerate(_tasks(timings)):
            if len(pending)==slots:
                yield from consume()
            slot=n%slots
            pending.append((pool.apply_async(_draw,(slot,*task)),slot,*task))
        while pending:
            yield from consume()

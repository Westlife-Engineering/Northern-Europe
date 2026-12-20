"""Local frame and flow checks for moving hillside branches, no reference pixels used."""
import re,sys
import numpy as np
import cv2
from . import W
cv2.setNumThreads(2)
def measure(name):
    files=sorted((W/name).glob('[0-9][0-9][0-9][0-9].png'))
    if len(files)<2:return
    frames=np.array([cv2.imread(str(f),0) for f in files])
    stats=(W/(name+'.log')).read_text()
    times=np.array([int(m)*60+float(s) for m,s in re.findall(r'(\d+):(\d+\.\d+).*Saved',stats)])
    used=0
    if (W/(name+'.vram')).exists():
        used=max(int(l.split(',')[-1]) for l in (W/(name+'.vram')).read_text().splitlines())
    a,b=frames[0],frames[-1]
    shift=cv2.calcOpticalFlowFarneback(a,b,None,.5,4,15,4,5,1.2,0)
    diff=abs(np.diff(frames.astype('f'),axis=0))
    print(name,len(files),'frames, avg seconds',np.diff(times).mean().round(2),'VRAM MiB',used)
    for label,area in [('birch',np.s_[195:419,:334]),('bark',np.s_[10:110,457:652])]:
        xy=shift[area].reshape(-1,2)
        mm=np.abs(xy)
        val=diff[:,area[0],area[1]]
        print(label,'motion xy',mm.mean(axis=0).round(3),'p90',np.percentile(mm,90,axis=0).round(3),'Y variation',np.mean(val).round(3))
    print('Frame-by-frame mean change',diff.mean(axis=(1,2)).round(2))
for name in sys.argv[1:]:measure(name)

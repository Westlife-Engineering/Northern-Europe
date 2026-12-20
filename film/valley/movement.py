"""Track the rendered crop through the spray at 24 fps to check direction and flicker."""
import cv2 as c
import numpy as np, sys
from . import W
c.setNumThreads(2)
files=sorted((W/sys.argv[1]).glob('[0-9][0-9][0-9][0-9].png'))
frames=[c.imread(str(p),0) for p in files]
assert len(frames)>=2 and all(int(b.stem)-int(a.stem)==1 for a,b in zip(files[:-1],files[1:]))
print('frames, size',len(frames),frames[0].shape)
h,w=frames[0].shape
rects=[('lip',212,85,244,142),('main',197,133,224,197),('thread',158,121,178,221),('lower',161,236,203,315),('trees',305,55,395,266)]
if w>800:
    rects=[('lip',477,188,542,278),('main',473,269,537,439),('thread',341,281,378,447),('lower',379,613,495,722),('trees',646,165,779,407),('rock',57,387,164,552)]
values={i:[] for i,*_ in rects}
for a,b in zip(frames[:-1],frames[1:]):
    flow=c.calcOpticalFlowFarneback(a,b,None,.5,3,13,4,5,1.2,0)
    diff=c.absdiff(a,b)
    for name,x0,y0,x1,y1 in rects:
        sub=flow[y0:y1,x0:x1].reshape(-1,2)
        values[name].append([*sub.mean(axis=0),diff[y0:y1,x0:x1].mean(),np.mean(sub[:,1]>.05)])
for k,rows in values.items():
    a=np.array(rows)
    print(k,'mean dx,dy, Y change, fraction down',a.mean(axis=0).round(3),'Y change std',a[:,2].std().round(3))

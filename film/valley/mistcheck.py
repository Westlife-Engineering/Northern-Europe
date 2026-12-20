"""Measure temporal aliasing in the east-bank diagnostic crop of Brekkefossen."""
from . import W
import numpy as np
import sys,cv2
cv2.setNumThreads(1)
areas=[('left',219,496,276,580),('right',443,481,488,545),
       ('main',394,260,452,358),('thread',299,236,335,332),
       ('still',71,432,173,549),('leaves',508,258,615,386)]
for tag in sys.argv[1:]:
    names=sorted((W/tag).glob('[0-9][0-9][0-9][0-9].png'))
    if len(names)<2:continue
    assert np.all(np.diff([int(i.stem) for i in names])==1)
    frames=np.array([cv2.imread(str(i),0) for i in names])
    print(tag,frames.shape)
    shifts=np.stack([cv2.calcOpticalFlowFarneback(i,j,None,.5,3,13,4,5,1.2,0) for i,j in zip(frames[:-1],frames[1:])])
    for label,x,y,x1,y1 in areas:
        q=frames[:,y:y1,x:x1].astype('f')
        hp=np.stack([f-cv2.GaussianBlur(f,(0,0),1.) for f in q])
        step=abs(np.diff(q,axis=0))
        motion=shifts[:,y:y1,x:x1].mean(axis=(1,2))
        print(label,'mean Y %.2f  HF std %.2f  mean |change| %.2f  dY95 %.2f  flow %.2f %.2f'%(
            q.mean(),hp.std(),step.mean(),np.percentile(step,95),*motion.mean(axis=0)))

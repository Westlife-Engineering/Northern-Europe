"""Compare green cover on the upper ledge and a dry, steep scarp.
This is a rough colour threshold for detecting small isolated clumps in calibration shots.
It does not classify species or recover physical crown area from photographs.
"""
from . import ROOT,W
import cv2, numpy as np,sys
cv2.setNumThreads(1)
patches=[('bare lip',1284,786,1508,860),
         ('lower seam',1297,885,1546,974),('base',1334,999,1559,1080),
         ('high wall',2741,242,3398,539),('pasture',2885,880,3234,1142)]
for title,f in [('reference',ROOT/'refs/flam/houses/p5.jpg')]+[(k,W/'matches'/(k+'.png')) for k in sys.argv[1:]]:
    img=cv2.imread(str(f))
    assert img.shape[:2]==(2560,3840)
    print(title)
    for name,x,y,u,v in patches:
        roi=img[y:v,x:u].astype('f')
        b,g,r=cv2.split(cv2.GaussianBlur(roi,(5,5),1.75))
        green=(g-r>5.5)&(g-b>4.)
        binary=cv2.morphologyEx(np.uint8(green),cv2.MORPH_CLOSE,np.ones((5,5),'uint8'))
        _,_,stats,_=cv2.connectedComponentsWithStats(binary)
        a=stats[1:,cv2.CC_STAT_AREA]
        print('%12s  RGB %3d %3d %3d  green %3.1f%%  groups 25..360px %2d  >360px %2d'%(name,*roi.mean(axis=(0,1))[::-1],100*green.mean(),((a>=25)&(a<=360)).sum(),(a>360).sum()))

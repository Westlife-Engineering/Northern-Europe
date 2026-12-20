"""Report patch statistics on paired images. No input from this diagnostic reaches Blender."""
from . import W,ROOT
import sys
import cv2
import numpy as np
cv2.setNumThreads(1)
def inspect(name,img):
    im=cv2.imread(str(img))[:,:,::-1].astype('f')
    assert im.shape==(2560,3840,3)
    print(name)
    x0,y0=1510,302
    for label,x,y,w,h in [('veins',2787,78,716,370),('undergrowth',747,966,476,282),('shelf',1160,800,485,340),('alder',1250,190,432,302),('canopy',2220,878,476,356)]:
        p=im[y:y+h,x:x+w]
        z=p.mean(axis=2)
        low=cv2.GaussianBlur(z,(0,0),9)
        high=cv2.GaussianBlur(z,(0,0),2)
        print(label,'rgb',p.mean(axis=(0,1)).round().astype(int),'contrast',np.array([low.std(),(low-high).std(),(z-high).std()]).round(2))
    region=im[y0:y0+790,x0+220:x0+621]
    y=region.mean(axis=2)
    for title,lo,hi in [('lip',185,269),('upper',300,399),('middle',411,489),('lower',560,672)]:
        mask=y[lo:hi]>150
        w=mask.sum(axis=1)
        yy,xx=np.where(mask)
        if yy.size:
            print(title,'bright span',np.percentile(xx+220,[2,98]).round(),'width',np.percentile(w,[15,50,85]).round(),'RGB',region[lo:hi][mask].mean(axis=0).round())
inspect('p5',ROOT/'refs/flam/houses/p5.jpg')
for name in sys.argv[1:]:inspect(name,W/'matches'/(name+'.png'))

"""Determine downstream travel from decorrelated luminance over a water strip."""
import sys
import numpy as np
import cv2
from . import W
cv2.setNumThreads(1)
name=sys.argv[1]
imgs=sorted((W/name).glob('[0-9][0-9][0-9][0-9].png'))
gray=np.array([cv2.imread(str(p),0) for p in imgs],'f')
fields=gray-gray.mean(axis=0)
zones=[('main',476,316,520,412),('lower',392,615,491,756),('thread',347,295,370,436),('leaves',650,151,790,290)]
plots=[]
for zone,a,b,c,d in zones:
    f=fields[:,b:d,a:c]
    vec=f.mean(axis=2)
    curve=vec/np.maximum(vec.std(axis=0),.05)
    plots.append(cv2.resize(curve.T,(340,224),interpolation=cv2.INTER_CUBIC))
    msg=[]
    for lag in (1,2,3):
        ff=fields[:-lag,b:d,a:c]
        table=[]
        for dy in range(-2,26):
            g=fields[lag:,b+dy:d+dy,a:c]
            table.append((np.mean(g*ff)/np.sqrt(np.mean(g*g)*np.mean(ff*ff)),dy))
        score,shift=max(table)
        msg.append((lag,shift,round(float(score),3)))
    print(zone,msg)
sheet=np.vstack([np.hstack(plots[:2]),np.hstack(plots[2:])])
cv2.imwrite(str(W/(name+'-motion.png')),np.clip(125+sheet*50,0,255).astype('uint8'))

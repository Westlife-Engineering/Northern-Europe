"""Reproject OpenFreeMap landcover from the shared Flåm survey to a 2m mask."""
import json,cv2,numpy as np
from shapely.geometry import shape
from . import ROOT,W
cv2.setNumThreads(1)
coverage=np.zeros((1537,1537),dtype=np.uint8)
for klass,attrs,geom in json.load(open(ROOT/'work/flam/map.json')):
    if klass!='landcover' or attrs.get('class') not in ['grass','farmland','meadow']:
        continue
    part=shape(geom)
    for g in getattr(part,'geoms',[part]):
        if g.geom_type!='Polygon':continue
        rings=[np.round(np.array(line.coords)/2+768).astype('i') for line in [g.exterior,*g.interiors]]
        cv2.fillPoly(coverage,rings,1)
Y,X=np.mgrid[-1536:1538:2,-1536:1538:2]
# Raokjen grassy lookout at 150m elevation, visible in br-01 and angle08.
coverage[(((X+456)/20)**2+((Y-160)/17)**2<1)]=1
coverage[(((X+455)/16)**2+((Y-174)/15)**2<1)]=1
np.save(W/'openings.npy',coverage)

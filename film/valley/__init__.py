"""Flåmsdalen, metres relative to E397300 N6747600 in EPSG:25832."""
import numpy as np
from functools import lru_cache
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
W=ROOT/'work'/'valley'
@lru_cache
def _data(name):
    return np.load(W/(name+'.npy'),mmap_mode='r')
def _tri(x,y,h,s):
    i=np.clip(x/s+(h.shape[1]-1)/2,0,h.shape[1]-1.000001)
    j=np.clip(y/s+(h.shape[0]-1)/2,0,h.shape[0]-1.000001)
    a,b=np.minimum(i.astype(np.int32),h.shape[1]-2),np.minimum(j.astype(np.int32),h.shape[0]-2)
    u,v=i-a,j-b
    return h[b,a]*(1-np.maximum(u,v))+h[b+1,a+1]*np.minimum(u,v)+h[b,a+1]*np.maximum(u-v,0)+h[b+1,a]*np.maximum(v-u,0)
def height(x,y):
    """Absolute Z at scalar or broadcastable x,y in local metres."""
    x,y=np.broadcast_arrays(np.asarray(x,dtype=float),np.asarray(y,dtype=float))
    near=np.maximum(np.abs(x),np.abs(y))<=1536
    if near.all():
        z=_tri(x,y,_data('near'),2)
    else:
        z=np.where(near,_tri(x,y,_data('near'),2),_tri(x,y,_data('far'),16))
    return float(z) if z.ndim==0 else z
def build(quality='final',mask=None,trees=True,tree_mask=None,water=True,view=None):
    """Add the valley to the active collection. True in either mask excludes points.
    Optional view=(x, y, dx, dy, horizontal_FOV_degrees) culls unseen tree instances.
    Retain a fixed view for each shot. Use an enlarged FOV for panning shots.
    """
    from . import blend
    result=blend.terrain(quality,mask)
    if trees:
        from . import forest
        result.extend(forest.build(quality,tree_mask or mask,view))
    if water:
        from . import brekke
        result.extend(brekke.build(quality))
    return result

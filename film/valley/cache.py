"""Regenerate reusable hillside meshes. Call via py312 -m film.valley.cache."""
from pathlib import Path
import numpy as np
from . import W
from . import terrain as t
def key(radius,step,inner,last):
    return W/f'mesh-{inner}-{radius}-{step}-{int(last)}.npz'
def source_time():
    sources=[Path(__file__).with_name(s+'.py') for s in ['__init__','terrain','stone','cache','aspect']]+[W/'near.npy',W/'far.npy',W/'summit.npy']+([W/'openings.npy'] if (W/'openings.npy').exists() else [])
    return max(p.stat().st_mtime_ns for p in sources)
def compute(radius,step,inner,last):
    xyz,faces=t.ring(radius,step,inner,None,last)
    xyz,faces=t.refine(xyz,faces,step,inner,radius)
    color,bare=t.precalc(xyz)
    return xyz,faces,color,bare
def load(radius,step,inner,last,mask):
    fn=key(radius,step,inner,last)
    stamp=source_time()
    if fn.exists() and fn.stat().st_mtime_ns>=stamp:
        with np.load(fn) as ar: xyz,faces,color,bare=[ar[k] for k in ('xyz','faces','color','bare')]
    else:
        xyz,faces,color,bare=compute(radius,step,inner,last)
    if mask is not None:
        # Mask cell-centres. Triangles on the village floor have never been subdivided.
        p=xyz[faces]
        x,y,z=((p.min(axis=1)+p.max(axis=1))*.5).T
        remove=np.broadcast_to(np.asarray(mask(x,y,z),bool),x.shape)
        if remove.any():
            faces=faces[~remove]
            keep=np.zeros(len(xyz),bool);keep[faces]=True
            new=np.cumsum(keep,dtype=np.int32)-1
            return xyz[keep],new[faces],color[keep],bare[keep]
    return xyz,faces,color,bare
if __name__=='__main__':
    stamp=source_time()
    for mode in ('preview','final'):
        cfg=t.rings(mode);inner=0
        for radius,step in cfg:
            args=(radius,step,inner,radius==cfg[-1][0])
            fn=key(*args)
            if not fn.exists() or fn.stat().st_mtime_ns<stamp:
                print('Processing',fn,flush=True)
                xyz,faces,color,bare=compute(*args)
                tmp=fn.with_suffix('.tmp.npz')
                np.savez(tmp,xyz=xyz,faces=faces,color=color,bare=bare)
                tmp.replace(fn)
            inner=radius

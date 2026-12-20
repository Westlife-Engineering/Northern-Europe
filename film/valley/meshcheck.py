"""Count exposed non-boundary edges and unmatched tile joins in the saved triangulation."""
import numpy as np
from . import cache,terrain as t

def check(mode):
    inner=0;radius=0;perimeter=None
    cfg=t.rings(mode)
    for radius,step in cfg:
        fn=cache.key(radius,step,inner,radius==cfg[-1][0])
        with np.load(fn) as data:
            xyz=data['xyz'];faces=data['faces']
        k=np.int64(len(xyz))
        edges=faces[:,[0,1,2,1,2,0]].reshape(-1,2,3)
        a,b=edges.transpose(1,0,2)
        key=np.minimum(a,b).astype('int64')*k+np.maximum(a,b)
        u,n=np.unique(key,return_counts=True)
        e=u[n==1]
        open_edge=np.stack([e//k,e%k],1)
        border=xyz[open_edge]
        outside=np.max(abs(border[:,:,:2]),2).mean(axis=1)>radius-step*2
        r,k0=border[outside],border[~outside]
        def positions(b):
            q=np.unique(b.reshape(-1,3),axis=0)
            return set(map(tuple,q.round(3)))
        a=positions(k0)
        if perimeter is not None:
            err=len(a.symmetric_difference(perimeter))
        else:
            err=len(a)
        print(fn.stem,len(xyz),len(faces),'nonmanifold',int((n>2).sum()),'extra unmatched',err)
        perimeter=positions(r)
        inner=radius
if __name__=='__main__':check('final')

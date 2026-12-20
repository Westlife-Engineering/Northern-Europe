"""Local deterministic replay for the stored DTM arrays and static mesh cache."""
from pathlib import Path
import tempfile
import numpy as np
from film import valley
from . import dtm, summit, cache, terrain

def verify():
    base=valley.W
    failed=[]
    with tempfile.TemporaryDirectory(dir=base,prefix='replay-') as fresh:
        try:
            out=Path(fresh)
            dtm.W=summit.W=valley.W=out
            valley._data.cache_clear()
            dtm.build(15,1536,2,'near')
            dtm.build(12,12288,16,'far')
            summit.build()
            from . import openings
            for name in ['near','far','summit','openings']:
                a,b=[np.load(p/(name+'.npy')) for p in (base,out)]
                match=np.array_equal(a,b)
                print(name,'identical',match,'range',b.min(),b.max(),'gap',np.max(abs(a.astype(float)-b)),flush=True)
                if not match:failed.append(name)
            seen=set()
            for mode in ('final','preview'):
                inner=0;cfg=terrain.rings(mode)
                for radius,step in cfg:
                    args=(radius,step,inner,radius==cfg[-1][0])
                    fn=cache.key(*args)
                    if fn not in seen:
                        seen.add(fn)
                        regenerated=cache.compute(*args)
                        with np.load(fn) as retained:
                            matches=[np.array_equal(a,retained[k]) for a,k in zip(regenerated,('xyz','faces','color','bare'))]
                        print(fn.name,'identical coordinates, faces, colour and rock mask',matches,flush=True)
                        if not all(matches):failed.append(fn.name)
                        del regenerated
                    inner=radius
        finally:
            valley._data.cache_clear()
            dtm.W=summit.W=valley.W=base
    if failed:raise AssertionError(failed)

if __name__=='__main__':verify()

"""The graduated camera filter is applied before titles and editorial fades."""
import numpy as np, cv2

def density(v,f):
    def smooth(a,b):
        t=max(0.,min(1.,(f-a)/(b-a)))
        return t*t*(3.-2.*t)
    if f<105:
        gain=.535*(1.-smooth(42,105))
    elif 431<=f<=528:
        gain=.644*smooth(431,511)
    elif f>=997:
        gain=.938
    else:return v
    return graduated(v,f,gain)

def graduated(v,f,strength):
    """Narrow the range between the overcast sky, the ledges and distant clouds."""
    if strength==0.:return v
    h,w=v.shape[:2]
    b,g,r=cv2.split(v)
    l=.213*r+.715*g+.072*b
    t=np.arange(h,dtype='f')[:,None]/h
    def ss(a,b,x):
        z=np.clip((x-a)/(b-a),0.,1.)
        return z*z*(3.-2.*z)
    if f>=997:
        # Restore the slight blue behind the thinning rain. The effect falls
        # away before the last stand of trees.
        strength=strength*ss(.69,.014,t)
        tone=ss(.39,.823,l)
        clear=ss(.0,.101,b-r)*.6+ss(.016,.11,b-g)*.4
        mid=(1.-l)**.65
        dim=tone*mid*(.317+.27*clear)*strength
        detail=ss(.18,.63,l)*(1.-ss(.56,.914,l))
        adj=detail*(l-.516)*strength*.076
        R=r-dim*1.126+adj
        G=g-dim*.962+adj
        B=b-dim*.599+adj
    else:
        strength=strength*ss(.461,-.084,t)
        sun=ss(.37,.93,l)
        end=ss(.18,.68,l)
        dim=(sun*.055+end*.145)*strength*(1.-l)**.34
        R=r-dim*1.093
        G=g-dim*.964
        B=b-dim*.847
    return np.clip(cv2.merge((B,G,R)),0.,1.)

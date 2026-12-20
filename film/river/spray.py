"""Ballistic droplets lofted from the fronts of the resolved hydraulic jumps.
The live population is also used for the short-lived white parcels in the wake."""
from pathlib import Path
import numpy as np,cv2
cv2.setNumThreads(2)
rng=np.random.default_rng(67)
W=Path('work/river')
(W/'spray').mkdir(exist_ok=True)
P=np.empty((0,9),'f')
def field(a,x,y):
    return cv2.remap(a,(x*96+768).reshape(-1,64) if False else (x*96+768).reshape(-1,1),(y*96+512).reshape(-1,1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[:,0]
def sample(a,x,y):
    i=x*96+768;j=y*96+512
    k=np.clip(i.astype('i'),0,1534);l=np.clip(j.astype('i'),0,1022)
    u=(i-k)[:,None];v=(j-l)[:,None]
    return (a[l,k]*(1-u)+a[l,k+1]*u)*(1-v)+(a[l+1,k]*(1-u)+a[l+1,k+1]*u)*v
for f in range(521,665):
    raw=np.fromfile(W/f'skin/{f:04}.raw','e').reshape(1024,1536,6).astype('f')
    z,foam,u,v,d,q=cv2.split(raw)
    if len(P):
        fine=P[:,8]<.5
        P[:,6]-=1/24
        a=sample(raw,P[:,0],P[:,1])
        P[fine,3:5]=a[fine,2:4]
        P[:,0:3]+=P[:,3:6]/24
        P[~fine,2]-=4.905/(24*24)
        P[~fine,5]-=9.81/24
        a=sample(raw,P[:,0],P[:,1])
        P[fine,2]=a[fine,0]+.002
        keep=(P[:,2]>=a[:,0]-.004)&(P[:,6]>0)&(a[:,4]>.003)
        P=P[keep]
    gz=cv2.GaussianBlur(z,(9,9),1.82)
    speed=np.hypot(u,v)
    steep=(cv2.Sobel(gz,-1,1,0)*u+cv2.Sobel(gz,-1,0,1)*v)*12
    rate=np.maximum(0,foam-.14)*np.clip((steep-.17)*2.6,.0,1.3)*np.clip((speed-.52)*.92,.0,1.3)
    block=(d<.013)|(d>.72);block[:250]=True;block[:,:350]=True;block[:,1180:]=True;block[924:]=True
    for mode in [0,1]:
        weight=np.clip(foam-.13,0,.9)**1.4 if mode==0 else rate
        weight[block]=0
        weight/=weight.sum()
        n=7100 if mode==0 else 2450
        cells=np.searchsorted(np.cumsum(weight.ravel(),dtype='d'),rng.random(n)*.999)
        y,x=np.divmod(cells,1536)
        p=np.zeros((n,9),'f');p[:,0:2]=(np.c_[x-768,y-512]+rng.uniform(-.76,.76,(n,2)))/96
        a=sample(raw,p[:,0],p[:,1])
        p[:,3:5]=a[:,2:4]*(.9 if mode else 1)
        p[:,8]=mode
        if mode:
            p[:,3:5]+=rng.normal(0,.34,(n,2));p[:,5]=rng.uniform(.26,.9,n)+rng.exponential(.37,n)
            p[:,5]=np.minimum(2.75,p[:,5])
            t=rng.uniform(0,1/24,n)
            p[:,:2]+=p[:,3:5]*t[:,None]
            p[:,2]=a[:,0]+t*(p[:,5]-4.905*t)+.002;p[:,5]-=9.81*t
            p[:,6]=.78
            p[:,7]=np.clip(rng.lognormal(-6.2,.61,n),.0006,.008)
        else:
            p[:,2]=a[:,0]+.002
            p[:,6]=rng.uniform(.16,.68,n)
            p[:,7]=np.clip(rng.lognormal(-5.36,.62,n),.0012,.017)
        P=np.concatenate((P,p))
    if f>=529:
        P.tofile(W/f'spray/{f:04}.raw')
    if f%24==0:print('Droplets',f,len(P),flush=True)

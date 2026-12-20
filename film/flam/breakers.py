"""Generate spray and floating whitewater at the downstream riffle.

The shallow water solver handles flux at 12 cells per metre. Here the
foam tracer is resampled along the current by a second-
order backtrace, broken up by transported eddies, and lifted off wave fronts
where the velocity field abruptly turns up. Units: m, s. Run with py312.
"""
from pathlib import Path
import numpy as np, cv2
from .surface_motion import phase_at,undulations,sat
D=Path('work/flam/channel2')
OUT=D/'suds'
OUT.mkdir(exist_ok=True)
cv2.setNumThreads(2)
rng=np.random.default_rng(9117438)
box=(-16,96,16,120)
x0,x1,y0,y1=box
w,h=(x1-x0)*12,(y1-y0)*12
y,x=np.mgrid[0:h,0:w].astype('f')
X=x/12+x0
Y=y/12+y0
phase=phase_at(X,Y)
cells=np.fromfile(D/'active.i32','i')
I=cells%3840-(x0+40)*12;J=cells//3840-(y0+128)*12
k=(I>=0)&(I<w)&(J>=0)&(J<h)
I=I[k];J=J[k]
sel=np.where(k)[0]
slab=np.s_[(y0+128)*12:(y1+128)*12,(x0+40)*12:(x1+40)*12]
bed=np.memmap(D/'in.f32','f','r',shape=(3360,3840,4))[slab][:,:,0].copy()
rgb=np.zeros((h,w,4),'f')
air=np.zeros((h,w),'f')
coarse=np.zeros_like(air)
fine=np.zeros_like(air)
trail=np.zeros_like(air)
active=(X>-9)&(X<85)&(Y>22)&(Y<112)
active&=(X<19.+1.71*(115-Y))&(X>-4.-.56*(115.-Y))
bounds=sat((X+12)*.23)*sat((94.-X)*.108)*sat((Y-17.)*.18)*sat((119.-Y)*.32)
P=np.empty((0,9),'f')
def remap(a,i,j):
    return cv2.remap(a,i,j,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def sample(a,p):
    n=len(p)
    m=((-n)%256)
    xy=np.pad(p[:,:2],((0,m),(0,0)))
    i=(xy[:,0]-x0).reshape(-1,256)*12
    j=(xy[:,1]-y0).reshape(-1,256)*12
    return remap(a,i,j).reshape(-1,a.shape[-1])[:n]
def generate():
    global P,air,coarse,fine,trail
    prev=None
    for f in range(987,1201):
        rgb[J,I]=np.fromfile(D/f'cache/{f:04d}.bin','e').reshape(-1,4)[sel]
        z,u,v,a=cv2.split(rgb)
        z+=6.5
        d=z-bed
        z+=undulations(f,X,Y,d,u,v,a,phase)
        uv=cv2.GaussianBlur(cv2.merge((u,v)),(5,5),.832)
        if prev is None:prev=uv
        U,V=cv2.split(remap((uv+prev)*.5,x-.25*u,y-.25*v))
        prev=uv
        coarse,fine,trail=cv2.split(remap(cv2.merge((coarse,fine,trail)),x-.5*U,y-.5*V))
        coarse*=.947
        coarse+=cv2.resize(rng.standard_normal((h//6,w//6),dtype='f'),(w,h),interpolation=cv2.INTER_CUBIC)*.32
        fine*=.911
        fine+=cv2.resize(rng.standard_normal((h//2,w//2),dtype='f'),(w,h),interpolation=cv2.INTER_CUBIC)*.515
        speed=cv2.magnitude(U,V)
        slope=(cv2.Sobel(z,-1,1,0)*U+cv2.Sobel(z,-1,0,1)*V)*1.5
        uphill=sat((slope-.19)*1.47)*sat((speed-.77)*.82)*sat((d-.036)*5.41)
        live=uphill*sat((a-.034)*6.31)
        trail=np.minimum(1.,trail*.906+live*.416)
        rich=sat(a*4.82+trail*.67)
        add=rich*(coarse*.095+fine*.084)+trail*.201
        # Alignment is by active-cell ID and invariant across frames.
        out=np.clip(add[J,I]*bounds[J,I]*171.,-127,127).astype('i1')
        if f==987:sel.astype('i').tofile(OUT/'patch.i32')
        if f>=997:out.tofile(OUT/f'{f:04}.i8')
        raw=cv2.merge((z,U,V,d))
        if len(P):
            bubbles=P[:,8]<.5
            P[:,6]-=1./24.
            P[:,:3]+=P[:,3:6]/24.
            P[~bubbles,2]-=4.905/576.
            P[~bubbles,5]-=9.81/24.
            r=sample(raw,P)
            P[bubbles,3:5]=r[bubbles,1:3]
            P[bubbles,2]=r[bubbles,0]+.0025
            # Retire the parcel when it re-enters the water.
            P=P[(P[:,6]>0)&(P[:,2]>r[:,0]-.006)&(r[:,3]>.007)]
        for ballistic,count in [(True,2100),(False,3220)]:
            prob=live**1.26*(.48+sat(coarse*.38+.34)) if ballistic else (a*.88+trail*.42)**1.56
            prob*=active*(d>.009)*np.maximum(.014,1.-np.hypot(X-9,Y-114)/91.)**2
            weights=np.cumsum(prob.ravel(),dtype='d')
            j,i=np.divmod(np.searchsorted(weights,rng.random(count)*weights[-1]),w)
            p=np.zeros((count,9),'f')
            p[:,:2]=(np.c_[i,j]+rng.uniform(-.52,.52,(count,2)))/12.+[x0,y0]
            r=sample(raw,p)
            p[:,2]=r[:,0]+.0025
            p[:,3:5]=r[:,1:3]
            if ballistic:
                p[:,8]=1.
                p[:,3:5]=p[:,3:5]*rng.uniform(.612,1.,(count,1))+rng.normal(0,.461,(count,2))
                p[:,5]=np.clip(rng.lognormal(-.365,.54,count)+.47*live[j,i],.31,2.32)
                dt=rng.uniform(0,1/24,count)
                p[:,:3]+=p[:,3:6]*dt[:,None]
                p[:,2]-=4.905*dt*dt
                p[:,5]-=9.81*dt
                p[:,6]=.67
                p[:,7]=np.clip(rng.lognormal(-5.216,.61,count),.00178,.0187)
            else:
                p[:,6]=rng.uniform(.062,.37,count)
                p[:,7]=np.clip(rng.lognormal(-4.014,.548,count),.006,.049)
            P=np.concatenate((P,p))
        if f>=997:P.tofile(OUT/f'{f:04}.f32')
        if f%20==0:print(f,len(P),np.percentile(P[:,2],[1,99]),int((P[:,8]>.5).sum()),flush=True)
if __name__=='__main__':generate()

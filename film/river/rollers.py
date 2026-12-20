"""Break the high-crested sheet into rising, stretching, collapsing sprays.

Retain the original shoal and advected air field. Agglomerates detached from
a breaking front have a shared centre of mass momentum. Their differing
radii, velocity scatter and aerodynamic drag gradually open up the spray.
"""
from pathlib import Path
import numpy as np,cv2
W=Path('work/river')
F=W/'rollers'
F.mkdir(exist_ok=True)
cv2.setNumThreads(1)
r=np.random.default_rng(95683)
dx=1/96
step=1/24.
def sample(m,p):
    X,Y=p[:,0]*96+768,p[:,1]*96+512
    j=np.clip(Y.astype('i'),0,1022);i=np.clip(X.astype('i'),0,1534)
    a=(X-i)[:,None];b=(Y-j)[:,None]
    return (1-a)*((1-b)*m[j,i]+b*m[j+1,i])+a*((1-b)*m[j,i+1]+b*m[j+1,i+1])
def sat(v):return np.clip(v,0,1)
def simulate():
    P=np.empty((0,9),'f')
    yy,xx=np.mgrid[:1024,:1536].astype('f')
    mask=(xx>389)&(xx<1074)&(yy>267)&(yy<794)
    # Include the splash as it rolls over the top, even if the water
    # immediately behind the front has already slowed down.
    for f in range(522,661):
        a=np.fromfile(W/f'skin/{f:04d}.raw','e').reshape(1024,1536,6).astype('f')
        h,air,u,v,d,turb=cv2.split(a)
        if len(P):
            P[:,6]-=step
            P[:,:3]+=P[:,3:6]*step
            P[:,2]-=4.905*step**2
            P[:,5]-=9.81*step
            P[:,3:6]*=np.exp(-.00127*step*np.linalg.norm(P[:,3:6],axis=1,keepdims=True)/P[:,7:8])
            z=sample(a,P)
            P=P[(z[:,0]<P[:,2]+.0008)&(z[:,4]>.003)&(P[:,6]>0.)]
        base=cv2.GaussianBlur(h,(13,13),2.39)
        gx=cv2.Sobel(base,-1,1,0)*12
        gy=cv2.Sobel(base,-1,0,1)*12
        rise=u*gx+v*gy
        crest=sat((base-cv2.GaussianBlur(base,(31,31),5.79))*60.1)
        pressure=sat(.41+rise*.84)
        strength=sat((air-.395)*2.9)**1.56*sat((d-.008)*51.5)
        strength*=sat((np.hypot(u,v)-.113)*1.871)
        strength*=mask
        # Jets start in groups at the rims of hydraulically active cells.
        density=strength*(.075+crest*1.421)*(.112+pressure)
        run=np.cumsum(density.ravel(),dtype='d')
        assert run[-1]>0
        n=129
        y,x=np.divmod(np.searchsorted(run,r.random(n)*run[-1]),1536)
        src=np.zeros((n,9),'f')
        src[:,0]=(x-768+r.uniform(-.56,.56,n))*dx
        src[:,1]=(y-512+r.uniform(-.56,.56,n))*dx
        src[:,2]=sample(a,src)[:,0]+.0036
        src[:,3:5]=a[y,x,2:4]*r.uniform(.63,1.02,(n,1))+r.normal(0,.192,(n,2))
        src[:,5]=np.minimum(1.657,r.lognormal(-.659,.527,n)+.366*crest[y,x]+.31*sat(rise[y,x]))
        src[:,6]=r.uniform(.214,.475,n)
        src[:,7]=r.uniform(0.,step,n)
        src[:,8]=2
        p=np.repeat(src,r.integers(6,24,n),axis=0)
        count=len(p)
        dt=np.clip(p[:,7]+r.normal(0,.00472,count),.0001,step)
        p[:,7]=np.clip(r.lognormal(-5.977,.536,count),.00097,.0071)
        p[:,:2]+=r.normal(0,.0047,(count,2))
        p[:,2]+=r.normal(0,.00225,count)
        p[:,3:6]+=r.normal(0,.284,(count,3))
        p[:,:3]+=dt[:,None]*p[:,3:6]
        p[:,2]-=4.905*dt**2
        p[:,5]-=9.81*dt
        P=np.concatenate([P,p])
        if f>=529:P.tofile(F/f'{f:04}.raw')
        if f%20==0:print(f,len(P),round(float(np.percentile(P[:,2],95)),3),flush=True)
if __name__=='__main__':simulate()

"""Surface detail transport. A new injection of ripples at every time step,
travel through the simulated vector field using an RK2 backtrace. Deterministic."""
from pathlib import Path
import numpy as np,cv2
from math import sin,pi
cv2.setNumThreads(2)
r=np.random.default_rng(65535)
W=Path('work/river')
H,N=1024,1536
y,x=np.mgrid[0:H,0:N].astype('f')
def rngnoise(a):
    return cv2.resize(r.normal(size=(H//a,N//a)).astype('f'),(N,H),interpolation=cv2.INTER_CUBIC)
def trace(im,mx,my):
    return cv2.remap(im,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
terrain=np.fromfile(W/'terrain.f32','f').reshape(H,N)
q=np.zeros((H,N,3),'f')
q[:,:,0]=rngnoise(6)
q[:,:,1]=rngnoise(10)
q[:,:,2]=rngnoise(4)
last=None
def advance(f):
    global q,last
    state=np.fromfile(W/f'cache/{f:04}.bin','e').astype('f').reshape(H,N,4)
    h,u,v,foam=cv2.split(state)
    water=h-terrain
    u=cv2.GaussianBlur(u,(9,9),1.6); v=cv2.GaussianBlur(v,(9,9),1.6)
    m=cv2.merge((u,v))
    if last is None:last=m
    kx=x-2*u;ky=y-2*v
    du,dv=cv2.split(trace((m+last)*.5,kx,ky))
    q=trace(q,x-4*du,y-4*dv)
    last=m
    q[:,:,0]=.88*q[:,:,0]+.48*rngnoise(9)
    q[:,:,1]=.958*q[:,:,1]+.287*rngnoise(11)
    q[:,:,2]=.89*q[:,:,2]+.475*rngnoise(3)
    h0=cv2.GaussianBlur(h,(5,5),.78)
    slope=cv2.magnitude(cv2.Sobel(h0,-1,1,0,ksize=3),cv2.Sobel(h0,-1,0,1,ksize=3))*12
    impact=np.minimum(1,np.maximum(0,(slope-.08))*1.2)
    speed=cv2.magnitude(du,dv)
    boost=np.minimum(1,np.maximum(0.,(speed-.52)*.6+foam*.48))*(.4+np.minimum(1,np.maximum(0,water)*6)*.6)
    waves=(.006+.0035*boost+.012*impact+.013*foam)*q[:,:,0]+(.003+.002*boost+.004*impact)*q[:,:,2]
    detail=np.minimum(1,np.maximum(0,water)*16)
    z=h0+cv2.GaussianBlur(waves,(5,5),.90)*detail
    # Steep fronts break first. Strong aeration gives wide patches of white, with
    # trailing filaments captured by the advected tracer and the shader.
    froth=foam*.95+q[:,:,1]*.104+q[:,:,2]*.035+impact*.22
    output=cv2.merge((z,froth,du,dv,water,q[:,:,1]))
    output.astype('e').tofile(W/f'skin/{f:04d}.raw')
    if f%24==0:print('Transport',f,flush=True)
(W/'skin').mkdir(exist_ok=True)
for f in range(521,665):advance(f)

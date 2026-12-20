"""Prepare a moving reach of Flåmselvi. East and north are positive, in metres.

The lidar flattens the river surface. Infer an eroded bed from the banks and
distance to the flow line. Patches of coarse gravel, stones and rock sills
roughen the bed. The river level is only a starting estimate.
"""
import numpy as np, math,cv2
from pathlib import Path
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from film.flam.prepare import river
from film.valley import height
NX=3840;NY=3360;X0=-40;Y0=-128;R=12
W=Path("work/flam/channel2")
W.mkdir(exist_ok=True,parents=True)
cv2.setNumThreads(2)
def domain():
    y,x=np.mgrid[:NY,:NX].astype('f')
    x=x/R+X0;y=y/R+Y0
    return x,y
def prep():
    x,y=domain()
    ar=np.load('work/flam/surface.npz')
    z=height(x,y).astype('f')
    level=cv2.remap(ar['level'],(x+490)*.5,(y+1450)*.5,cv2.INTER_CUBIC)
    wet=level-z
    # Across the shallow margins bank returns are sometimes above normal stage.
    width=cv2.distanceTransform((wet>-.025).astype('uint8'),cv2.DIST_L2,5)/R
    rim=cv2.remap(ar['water'],(x+490)*2,(y+1450)*2,cv2.INTER_LINEAR)/4.
    band=(rim<8)&(wet>-.935)
    widths=np.clip((width-.16)*.224,0,1)
    t=np.clip((.16+wet)*3.43,0,1)
    # Rapid at the downstream turn. A lower current pool behind the outer bend.
    f=.5*np.cos(.23*x+.091*y)*np.sin(.068*x-.21*y)+.39*np.cos(.47*x+.166*y+.59*np.sin(.51*y))
    noise=.074*f+.038*np.sin(3.86*x+1.11*y)*np.cos(-.81*x+4.63*y)+.023*np.sin(13*x+9.1*y)*np.sin(6*x-11*y)
    d=.52+.182*np.sin(.097*y+.019*x)+.181*np.cos(x*.089+y*.147)
    d+=.085*np.sin(.33*x+.43*y+.9*np.sin(.371*y))+.071*np.cos(.431*x-.261*y)
    d+=.139*np.cos(.096*x-.032*y)
    bed=z+noise-t*widths*d
    # Fit a few low isolated boulders within a larger submerged cobble texture.
    # A tapered supporting bed prevents the crown from hovering over the bottom.
    rng=np.random.default_rng(929873)
    rocks=[]
    for j in range(1800):
        a,b=rng.uniform((1,0),(189,124));k,l=int((a-X0)*R),int((b-Y0)*R)
        if not (band[l,k] and widths[l,k]>.58):continue
        w=rng.uniform(.41,1.69);w*=.73 if a>115 else 1.
        cap=max(bed[l,k]+.17,level[l,k]-.25+rng.normal(0,.149))
        if cap-level[l,k]>.133 and rng.random()<.65:cap-=.086
        if rng.random()<.72:cap-=.203
        if cap-bed[l,k]<.235:continue
        phi=rng.uniform(-math.pi,math.pi);aspect=rng.uniform(.641,1.03)
        rocks.append([int(rng.integers(19)),a,b,cap,w,aspect,phi])
    for (a,b,w,h) in [(61,37,1.36,.128),(45,52,1.91,.083),(52.1,51.6,1.39,-.061),(51,52.1,1.22,-.053),
                      (30.54,72.85,1.548,-.109),(28.73,70.2,1.947,.172),(27.6,70.59,1.07,-.087),(16.,90.,1.62,.073),
                      (13.38,89.5,1.5,-.135),(87.7,36.2,2.13,.201),(78.1,40.6,1.83,-.023),(98.6,21.1,1.4,.118)]:
        rocks.append([int(rng.integers(19)),a,b,level[round((b-Y0)*R),round((a-X0)*R)]+h,w,rng.uniform(.68,.962),rng.uniform(-math.pi,math.pi)])
    for _,a,b,h,w,asp,phi in rocks:
        k,l=int((a-X0)*R),int((b-Y0)*R)
        q=max(2,math.ceil(w*R*.86))
        cut=np.s_[l-q:l+q+1,k-q:k+q+1]
        u=x[cut]-a;v=y[cut]-b
        r=np.hypot(u*math.cos(phi)+v*math.sin(phi),(-u*math.sin(phi)+v*math.cos(phi))/asp)
        z1=h-np.maximum(0.,r-.096*w)**1.524*1.271-.065
        bed[cut]=np.maximum(bed[cut],z1)
    # Boundary and initial gauge. Rotate the tangent as the stream turns north.
    ax=np.clip((56.-x)/55.,0,1)**1.72
    theta=2.655-ax*.941-.113*np.clip((x-107.)*.02,0,1)
    theta-=.893*np.clip((-y-25.)*.018,0,1)
    speed=1.78+.28*np.sin(.192*x+.177*y)+.31*np.cos(.23*x-.17*y)
    speed*=np.clip((level-bed)/.38,0,1)
    # Insulate pockets unrelated to the main channel.
    bed=np.where(rim>5.,np.maximum(bed,level+1.43),bed)
    data=np.stack([bed,level,speed*np.cos(theta),speed*np.sin(theta)],axis=2)
    data.astype('f').tofile(W/'in.f32')
    # Empty boundaries are excluded, avoiding vertical faces on the wet perimeter.
    idx=np.where(band.ravel())[0].astype('i')
    idx.tofile(W/'active.i32')
    np.save(W/'reefs',np.asarray(rocks))
    print('Water domain',x.shape,'active',len(idx),'rocks',len(rocks))
    v=np.clip((level-bed)*140+75,0,255).astype('uint8')
    cv2.imwrite(str(W/'bed.jpg'),cv2.resize(cv2.applyColorMap(v[::-1],cv2.COLORMAP_VIRIDIS),(1152,768),interpolation=cv2.INTER_AREA))
if __name__=='__main__':prep()

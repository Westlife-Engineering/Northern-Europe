"""Projection constraints for the reconnaissance cameras and the waterfall ledges.
These compare image landmarks with scene geometry and are not inputs to the render.
"""
import numpy as np
from scipy.optimize import least_squares
from . import height
from .terrain import surface

def project(points,eye,at,mm,width,aspect):
    p=np.asarray(points)-eye
    f=np.asarray(at)-eye;f=f/np.linalg.norm(f)
    u=np.cross(f,[0,0,1]);u/=np.linalg.norm(u)
    v=np.cross(u,f)
    x=(p@u)/(p@f)*width*mm/36
    y=(p@v)/(p@f)*width*mm/36
    return width*.5+x, width*.5/aspect-y

def profile():
    x=np.arange(-610,-495,1.)
    y=np.interp(x,[-610,-580,-557,-520],[238,241,240,229])
    z=surface(x,y)
    sx,sy=project(np.column_stack([x,y,z]),np.array([141.05,233.46,14.86]),(-568,233,100.8),41,3840,1.5)
    for xs,ys,zs,i,j in list(zip(x,y,z,sx-1510,sy-302))[::3]:
        print('%04d   y%3d z%3d    uv %3d %3d'%(xs,ys,zs,i,j))

def walk():
    pts=np.array([[-568,221,219],[-566,241,218],[-533,231,147],[-449,170,160],[-432,156,151],[-460,190,152]],float)
    obs=np.array([[315,209],[351,208],[338,297],[156,241],[95,267],[226,270]],float)
    def pose(v):
        x,y,ax,ay,az,mm=v
        return np.array([x,y,height(x,y)+1.6]),(ax,ay,az),mm
    def score(v):
        q,a,mm=pose(v)
        sx,sy=project(pts,q,a,mm,470,4/3)
        resid=(np.column_stack((sx,sy))-obs)/np.array([5,5,6,15,22,17])[:,None]
        prior=np.array([(q[0]+212)/43,(q[1]-357)/61,(mm-71)/12,(a[0]+565)/4])
        return np.r_[resid.ravel(),prior]
    res=least_squares(score,[-212.5,357.55,-565,167,257,76])
    print('walk',pose(res.x),score(res.x).round(2))

if __name__=='__main__':
    profile()
    walk()

def back_project(coords,eye=(141.05,233.46,14.86),at=(-568,233,100.8),mm=41,width=812,aspect=1.5,max_depth=1800,canopy=0):
    """Find first terrain intersection at user-chosen calibration landmarks."""
    sx,sy=np.array(coords).T
    eye=np.array(eye)
    f=np.asarray(at)-eye;f=f/np.linalg.norm(f)
    u=np.cross(f,[0,0,1]);u/=np.linalg.norm(u)
    v=np.cross(u,f);fx=mm*width/36
    ray=f+u*(sx[:,None]-width*.5)/fx-v*(sy[:,None]-width*.5/aspect)/fx
    depth=np.arange(20.,max_depth,.5)
    pts=eye+ray[:,None,:]*depth[None,:,None]
    x,y,z=pts.transpose(2,0,1)
    tau=surface(x,y)+canopy-z
    valid=(tau>0)
    k=np.argmax(valid,axis=1)
    hit=pts[np.arange(len(k)),k]
    hit[~np.any(valid,axis=1)]=np.nan
    return hit

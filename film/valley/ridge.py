"""Summit sightline check. Uses depths from uncut contours, not the render buffer."""
import numpy as np
from . import height,terrain
from .register import project
def crest(eye,aim,mm,u,width=1248):
    ds=np.geomspace(110,12250,1200)
    camera=np.asarray(eye);f=np.asarray(aim)-camera
    f=f/np.linalg.norm(f)
    e=np.cross(f,[0,0,1]);e=e/np.linalg.norm(e)
    v=np.cross(e,f)
    fx=mm*width/36
    ray=f[:,None]+e[:,None]*(np.asarray(u)/width-.5)*36/mm
    for k in range(4):
        x=camera[0]+ray[0,:,None]*ds
        y=camera[1]+ray[1,:,None]*ds
        z=terrain.surface(x,y)
        i=np.argmax((z-camera[2])/ds,axis=1)
        pts=np.stack([a[np.arange(len(i)),i] for a in (x,y,z)],1)
        sx,sy=project(pts,camera,aim,mm,width,16/9)
        ray+=e[:,None]*(np.asarray(u)-sx)[None,:]/fx
    return pts,sy
if __name__=='__main__':
    for mode in ['lunden','meadow']:
        if mode=='lunden':
            camera=(6.85,113.68,height(6.85,113.68)+1.62);aim=(128,-370,105);mm=22
            us=np.arange(30,570,30)
        else:
            camera=(213,980,71.5);aim=(271,-545,155);mm=57
            us=np.arange(30,700,40)
        pts,sy=crest(camera,aim,mm,us)
        c,_=terrain.precalc(pts.copy())
        for i,v,y,rgb in zip(us,pts,sy,c):print('%3d   u%3d  E%5d N%6d  Z%4d   Y%.2f'%(i,y,*v,rgb.mean()))

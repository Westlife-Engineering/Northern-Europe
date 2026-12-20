"""Trace field margins visible in the two up-valley camera angles."""
import sys
import numpy as np
from .register import back_project
from . import terrain,height

def pose(f):
    if f<=996:
        u=(f-853)/143
        c=u*u*(3-2*u)
        x,y,z=82.44+u*.75,842.+u*.17,40.47+u*.042
        return (x,y,z),(x+350*(.1111-.017*c),y-350,z+350*(.017-.023*c)),62.
    u=(f-997)/203
    c=1-(1-u)**2
    x,y=11.55-c*4.7,115.22-c*1.54
    t=np.clip(u/.81,0,1)
    return (x,y,height(x,y)+1.62),(168-40*c,-370,66+39*t*t*(3-2*t)),22.
def trace(f,pixels,width=1920):
    p=back_project(pixels,*pose(f),width=width,aspect=16/9,max_depth=4330)
    x,y,z=p.T
    ok=np.isfinite(x)
    dx=(height(x[ok]+2,y[ok])-height(x[ok]-2,y[ok]))/4
    dy=(height(x[ok],y[ok]+2)-height(x[ok],y[ok]-2))/4
    slope=1/np.sqrt(1+dx**2+dy**2)
    forest,_,_=terrain.ecology(x[ok],y[ok],z[ok],slope)
    clear=terrain.clearings(x[ok],y[ok])
    for pair,(u,v,w),n,trees,bare in zip(np.array(pixels)[ok],p[ok],slope,forest,clear):
        print('%4d,%4d  %5d %5d %4d   cos %.2f trees %.2f meadow %d'%(*pair,u,v,w,n,trees,bare))
if __name__=='__main__':
    trace(int(sys.argv[1]),np.array([int(i) for i in sys.argv[2:]]).reshape(-1,2))

"""Local river window – water enters on the west, falling 13 cm over 16 m."""
from pathlib import Path
import sys
import numpy as np
from math import pi
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from film.flam.common import *
W=ROOT/'work/river'
NX,NY=1536,1024
DX=1/96
def rocks():
    return [*library('rock_moss_set_01'),*library('rock_moss_set_02'),*library('rock_07','LOD0'),*library('boulder_01','LOD0')]
# encoded as index, horizontal centre, height of crown, length, cross tilt, azimuth
def arrangement():
    group=[
        (3,-.55,.30,.57,1.62,-.20,.46),(7,.20,-.12,.175,.75,.02,.50),
        (4,-.85,-.47,.10,.67,.18,-1.32),(10,-1.12,.18,.26,.84,.21,-.94),
        (1,1.78,-.72,.315,1.22,-.02,.34),(2,2.28,-.8,.13,.68,-.32,.48),
        (13,-2.87,-1.51,.157,1.08,.26,-.33),(8,-3.22,-1.71,.27,.92,-.14,.30),
        (6,-2.41,2.68,.395,1.89,.31,.80),(9,-1.43,2.38,.22,.89,-.08,.24),
        (12,1.62,3.6,.285,1.44,.19,1.31),(14,2.22,3.2,.23,.83,-.33,.41),
        (4,3.27,1.70,.12,.93,.12,.41),(11,-.28,-2.43,.24,1.05,.11,-.92),
        (6,.52,-2.82,.41,1.28,-.19,.1),(13,-1.95,-2.74,.14,.94,.1,.2),
    ]
    rng=np.random.default_rng(3856)
    for i in range(125):
        x,y=rng.uniform((-7.6,-4.9),(7.6,5.1))
        w=rng.uniform(.19,.82);z=rng.uniform(-.24,-.08)+rng.exponential(.055)
        if min(np.hypot(x-a,y-b)-.29*size for _,a,b,_,size,_,_ in group)<.36*w:continue
        group.append((int(rng.integers(15)),x,y,z,w,rng.uniform(-.45,.45),rng.uniform(0,pi*2)))
    return group
def place(src,x,y,cap,length,tilt,az):
    V=coords(src.data).astype('d')
    rot=Euler((tilt,.18*sin(az*7),az)).to_matrix().to_4x4()
    V=V @ np.array(rot)[:3,:3].T
    sc=length/max(np.ptp(V[:,0]),np.ptp(V[:,1]))
    V*=sc
    t=Vector((x-(V[:,0].max()+V[:,0].min())*.5,y-(V[:,1].max()+V[:,1].min())*.5,cap-V[:,2].max()))
    return Matrix.Translation(t)@rot@Matrix.Scale(sc,4)
def bed(x,y):
    return -.39-.009*x+.042*np.sin(x*2+y*.8)*np.sin(y*3-.4*x)+.037*np.cos(6.1*y-2.2*x)*np.cos(x*4)+.025*np.sin(10.3*x+7*y)*np.cos(y*12.57)+.015*np.sin(x*23+y*14)*np.sin(x*15-y*24)+.09*np.cos(.7*y+.42*x)+.08*np.maximum(0,-y-1.75)
def export():
    src=rocks()
    q=[]
    for i,*spec in arrangement():
        o=src[i];m=place(o,*spec);V=coords(o.data)
        o.data.calc_loop_triangles()
        T=np.empty(len(o.data.loop_triangles)*3,dtype='i')
        o.data.loop_triangles.foreach_get('vertices',T)
        q.append((V@np.array(m)[:3,:3].T+np.array(m)[:3,3])[T].reshape(-1,3,3))
    v=np.concatenate(q).astype('f');v[:,:,:2]/=DX;v[:,:,0]+=NX/2;v[:,:,1]+=NY/2
    v.tofile(W/'facets.f32')
    y,x=np.mgrid[:NY,:NX]
    bed((x-NX/2)*DX,(y-NY/2)*DX).astype('f').tofile(W/'bed.f32')
    print('River bed',len(q),len(v))
if __name__=='__main__':export()

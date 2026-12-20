"""Dimensioned geometry for the valley. Build a single mesh per structure."""
import math
from math import pi,sin,cos,sqrt
from mathutils import Vector,Euler,Matrix
import numpy as np
import bpy
from .common import obj,mesh,attr,Material,solid,rgba
from functools import lru_cache
_BOX=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]],'f')*.5
_F=((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
class Assembly:
    def __init__(self,name):
        self.name=name;self.v=[];self.f=[];self.mi=[];self.materials={}
        self.M=np.eye(3);self.t=np.zeros(3)
    def set(self,xyz=(0,0,0),rot=(0,0,0)):
        self.M=np.array(Euler(rot).to_matrix())
        self.t=np.array(xyz)
    def add(self,verts,faces,mat):
        n=len(self.v)
        self.v.extend(np.asarray(verts)@self.M.T+self.t)
        self.f.extend(tuple(k+n for k in f) for f in faces)
        self.mi.extend([self.materials.setdefault(mat,len(self.materials))]*len(faces))
    def box(self,pt,dims,m,rot=None):
        v=_BOX*dims
        if rot is not None:v=v@np.array(Euler(rot).to_matrix()).T
        self.add(v+pt,_F,m)
    def rod(self,a,b,r,m,n=8,r2=None):
        # Capped tapered cylinder, robust to any orientation.
        a=np.asarray(a);b=np.asarray(b);d=(b-a)
        axis=np.array((1.,0,0)) if abs(d[0])<abs(d[2]) else np.array((0.,0,1))
        u=np.cross(d,axis);u/=max(1e-10,np.linalg.norm(u))
        v=np.cross(d,u);v/=max(1e-10,np.linalg.norm(v))
        ring=np.array([u*cos(2*pi*i/n)+v*sin(2*pi*i/n) for i in range(n)])
        p=np.vstack((a+ring*r,b+ring*(r if r2 is None else r2)))
        f=[(i,(i+1)%n,(i+1)%n+n,n+i) for i in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]
        self.add(p,f,m)
    def beam(self,p,q,w,h,m):
        v=np.array(q)-p
        rot=np.array(Vector(v).to_track_quat('X','Z').to_matrix())
        self.add((_BOX*[np.linalg.norm(v),w,h])@rot.T+(np.array(p)+q)*.5,_F,m)
    def face(self,vs,m):
        self.add(vs,[tuple(range(len(vs)))],m)
    def finish(self,xyz=(0,0,0),az=0,bevel=0):
        if not self.v:return None
        a=mesh(self.name,self.v,self.f,None,False)
        for m in self.materials:a.materials.append(m)
        a.polygons.foreach_set('material_index',np.asarray(self.mi,'i'))
        o=obj(self.name,a)
        o.location=xyz;o.rotation_euler.z=az
        if bevel>0:
            mod=o.modifiers.new('Edge light','BEVEL')
            mod.width=bevel;mod.segments=2;mod.use_clamp_overlap=False
            mod.limit_method='ANGLE';mod.angle_limit=.6
        return o

def pin(o):
    if not o:return
    p=o.copy();p.location=(0,0,-83);p.scale=(.00001,)*3
    p.hide_select=True;p.display_type='BOUNDS'
    p.visible_camera=False;p.visible_shadow=False
    bpy.context.collection.objects.link(p);p.name='BVH • '+o.name
    return p

@lru_cache
def painted(tint,rough=.5,strength=.35):
    n=Material('Painted timber • '+tint,tint,rough)
    uv=n.vec('MULTIPLY',n.N('TexCoord').outputs['Object'],(.307,.363,.817))
    patina=n.ph('coated_pine',uv,'BOX')
    tone=n.noise(uv,2.1,5,.63,.17)
    slight=n.range(patina,.009,.167,.392,1.52)
    shade=n.range(tone,.24,.74,.70,1.16)
    gain=n.range(n.N('NewGeometry').outputs['Random Per Island'],0.,1.,.72,1.18)
    shade=n.op('MULTIPLY',gain,n.op('MULTIPLY',slight,shade))
    n.bs('Base Color',n.mix(max(.71,strength),tint,n.mix(1,tint,shade,'MULTIPLY')))
    n.bs('Roughness',n.range(tone,.2,.8,rough-.1,rough+.16))
    n.bs('Normal',n.bump(patina,.58,.007))
    return n.finish()

@lru_cache
def slate(tint):
    n=Material('Weathered slate • '+tint,tint,.73)
    uv=n.vec('SCALE',n.N('TexCoord').outputs['Object'],.31)
    pat=n.ph('grey_roof_tiles',uv,'BOX')
    g=n.noise(uv,1.42,5,.6)
    q=n.range(pat,.015,.3,.24,1.65)
    n.bs('Base Color',n.mix(1,tint,n.op('MULTIPLY',q,n.range(g,.28,.68,.60,1.55)),'MULTIPLY'))
    n.bs('Normal',n.bump(pat,.7,.19))
    n.bs('Roughness',n.range(g,.23,.72,.48,.74))
    return n.finish()

@lru_cache
def window(color):
    n=Material('Window • '+color,color,.154,.22)
    n.bs('IOR',1.52);n.bs('Coat Weight',.727);n.bs('Coat Roughness',.083)
    stripe=n.noise(n.vec('MULTIPLY',n.pos,(13.62,14.52,.41)),1.16,3,.46,.08)
    n.bs('Base Color',n.mix(.8,color,n.mix(1,color,n.range(stripe,.22,.75,.22,1.54),'MULTIPLY')))
    # Approximate diffuse interior light between muslin curtains.
    n.bs('Emission Color',n.mix(.43,color,'78919a'))
    n.bs('Emission Strength',n.range(stripe,.26,.74,.111,.269))
    n.m.cycles.emission_sampling='NONE'
    return n.finish()

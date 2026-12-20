"""Shared Blender helpers. Coordinates and optical focus distances are in metres."""
import bpy, numpy as np, math, os, time
from mathutils import Matrix,Vector,Euler
from pathlib import Path
from functools import lru_cache
from math import sin,cos,pi
ROOT=Path(__file__).resolve().parents[2]
PH=ROOT/'refs/flam/ph'
S=bpy.context.scene
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global S
    S=bpy.context.scene
def base(samples,w,exposure=0.0):
    s=S
    s.render.engine='CYCLES'
    s.cycles.device='GPU'; s.cycles.samples=samples
    s.cycles.use_denoising=True
    s.cycles.denoising_use_gpu=False
    s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.denoising_prefilter='ACCURATE'
    s.cycles.use_animated_seed=False
    s.cycles.use_adaptive_sampling=samples>=20
    s.cycles.adaptive_threshold=.025
    s.cycles.adaptive_min_samples=min(samples,8)
    s.cycles.max_bounces=5
    s.cycles.diffuse_bounces=2; s.cycles.glossy_bounces=2
    s.cycles.transmission_bounces=4; s.cycles.transparent_max_bounces=8
    s.cycles.sample_clamp_indirect=5
    s.cycles.volume_bounces=0
    s.cycles.blur_glossy=.4
    s.render.use_persistent_data=True
    s.render.resolution_x=w; s.render.resolution_y=round(w*9/16); s.render.resolution_percentage=100
    s.render.fps=24; s.render.fps_base=1
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGB'
    s.render.image_settings.color_depth='16' if w>=1800 else '8'
    s.render.image_settings.compression=12
    s.render.use_file_extension=True; s.render.film_transparent=False
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=exposure
    s.world=bpy.data.worlds.new('Cloudbreak');s.world.use_nodes=True
    s.frame_end=1200
def camera(name='Flåm',lens=40):
    c=bpy.data.cameras.new(name);o=link(bpy.data.objects.new(name,c))
    c.lens=lens;c.sensor_width=36;c.clip_start=.04;c.clip_end=34000
    c.dof.aperture_blades=9;c.dof.aperture_ratio=1
    S.camera=o
    return o
def aim(cam,pt,at,lens=None,focus=None,fstop=7.1,roll=0):
    cam.location=pt; cam.rotation_euler=(Vector(at)-Vector(pt)).to_track_quat('-Z','Y').to_euler()
    if roll:cam.rotation_euler.rotate_axis('Z',roll)
    if lens is not None:cam.data.lens=lens
    if focus is not None:
        cam.data.dof.use_dof=True
        cam.data.dof.focus_distance=focus if isinstance(focus,(float,int)) else (Vector(focus)-Vector(pt)).length
        cam.data.dof.aperture_fstop=fstop
def link(o):
    S.collection.objects.link(o)
    return o
def obj(n,data):return link(bpy.data.objects.new(n,data))
def sun(v=(.34,-.66,.72),power=3,angle=.1,color=(1,.88,.72)):
    data=bpy.data.lights.new('Light through rain','SUN')
    data.angle=angle;data.energy=power;data.color=color
    o=obj('Western light',data);o.rotation_euler=Vector(v).to_track_quat('Z','Y').to_euler();return o
def rgba(c):
    if isinstance(c,str):
        return tuple(((int(c[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1.,)
    if isinstance(c,(float,int)):return (c,c,c,1.)
    return (*c,1.) if len(c)==3 else tuple(c)
def mesh(n,V,F,m=None,smooth=True):
    a=bpy.data.meshes.new(n)
    if not isinstance(F,np.ndarray):a.from_pydata(V,[],F)
    else:
        a.vertices.add(len(V));a.vertices.foreach_set('co',np.ascontiguousarray(V,dtype='f').ravel())
        a.loops.add(F.size);a.loops.foreach_set('vertex_index',np.ascontiguousarray(F,dtype='i').ravel())
        a.polygons.add(len(F));a.polygons.foreach_set('loop_start',np.arange(0,F.size,F.shape[1],dtype='i'))
    if smooth:a.polygons.foreach_set('use_smooth',np.ones(len(a.polygons),dtype=bool))
    if m:a.materials.append(m)
    a.update()
    return a
def grid(w,h):
    r=np.arange(w*(h-1),dtype='i').reshape(-1,w)[:,:-1].ravel()
    return np.column_stack((r,r+1,r+w+1,r+w))
def attr(me,name,ar,typ='FLOAT',domain='POINT'):
    a=me.attributes.get(name) or me.attributes.new(name,typ,domain)
    a.data.foreach_set({'FLOAT_VECTOR':'vector','FLOAT_COLOR':'color'}.get(typ,'value'),np.ascontiguousarray(ar,'f').ravel())
    return a
def coords(m):
    a=np.empty(len(m.vertices)*3,'f')
    m.vertices.foreach_get('co',a)
    return a.reshape(-1,3)
@lru_cache
def library(name,only=None):
    with bpy.data.libraries.load(str(PH/(name+'.blend')),link=False) as (lib,copy):
        copy.objects=sorted([k for k in lib.objects if not only or k.endswith(only)])
    return [o for o in copy.objects if o.type=='MESH']
class Nodes:
    def __init__(self,m):
        self.g=m.node_tree
    def N(self,n):
        return self.g.nodes.new('ShaderNode'+n)
    def set(self,n,k,v):
        if isinstance(v,bpy.types.NodeSocket):
            self.g.links.new(v,n.inputs[k])
        elif n.inputs[k].type=='RGBA': n.inputs[k].default_value=rgba(v)
        else:n.inputs[k].default_value=v
        return n
    def op(self,op,x,y=None,z=None,clip=False):
        n=self.N('Math');n.operation=op;n.use_clamp=clip
        for i,q in enumerate((x,y,z)):
            if q is not None:self.set(n,i,q)
        return n.outputs[0]
    def vec(self,op,x,y):
        n=self.N('VectorMath');n.operation=op;self.set(n,0,x);self.set(n,'Scale' if op=='SCALE' else 1,y)
        return n.outputs['Value' if op=='DOT_PRODUCT' else 0]
    def mix(self,t,a,b,mode='MIX'):
        n=self.N('MixRGB');n.blend_type=mode
        for i,v in enumerate([t,a,b]):self.set(n,i,v)
        return n.outputs[0]
    def xyz(self,v):
        n=self.N('SeparateXYZ');self.set(n,0,v);return n.outputs
    def noise(self,v,scale,d=4,r=.59,dist=.12,col=False):
        n=self.N('TexNoise')
        for k,x in [('Vector',v),('Scale',scale),('Detail',d),('Roughness',r),('Distortion',dist)]:self.set(n,k,x)
        return n.outputs[int(col)]
    def ramp(self,v,points):
        n=self.N('ValToRGB');self.set(n,0,v)
        e=n.color_ramp.elements;e.remove(e[1])
        for i,(p,c) in enumerate(points):
            s=e.new(p) if i else e[0];s.position=p;s.color=rgba(c)
        return n.outputs[0]
    def range(self,v,a,b,c=0,d=1):
        n=self.N('MapRange')
        for i,r in enumerate((v,a,b,c,d)):self.set(n,i,r)
        return n.outputs[0]
    def get(self,name,k='Fac'):
        n=self.N('Attribute');n.attribute_name=name;return n.outputs[k]
    def tex(self,p,v=None,projection='FLAT',linear=False):
        a=bpy.data.images.load(str(p),check_existing=True)
        if linear:a.colorspace_settings.name='Non-Color'
        n=self.N('TexImage');n.image=a;n.projection=projection;n.projection_blend=.35
        if v is not None:self.set(n,0,v)
        return n.outputs['Color']
    def ph(self,s,v=None,proj='FLAT',typ='Diffuse'):
        return self.tex(next(PH.glob(s+'_'+typ+'.*')),v,proj,typ!='Diffuse')
    def bump(self,height,strength=.28,distance=.01,normal=None):
        n=self.N('Bump')
        for k,v in [('Strength',strength),('Distance',distance),('Height',height),('Normal',normal)]:
            if v is not None:self.set(n,k,v)
        return n.outputs[0]
    def shader(self,t,a,b):
        n=self.N('MixShader')
        for i,x in enumerate([t,a,b]):self.set(n,i,x)
        return n.outputs[0]
    def layout(self):
        seen={}
        def visit(n,i):
            if seen.get(n,-1)>=i:return
            seen[n]=i
            for s in n.inputs:
                for l in s.links:visit(l.from_node,i+1)
        for n in self.g.nodes:
            if n.type in ['OUTPUT_MATERIAL','OUTPUT_WORLD']:visit(n,0)
        counter={}
        for n,i in seen.items():
            n.location=(-280*i,counter.get(i,0));counter[i]=n.location.y-(700 if n.type=='BSDF_PRINCIPLED' else 400)
class Material(Nodes):
    def __init__(self,name,c=None,r=.6,metal=0):
        self.m=bpy.data.materials.new(name);self.m.use_nodes=True
        super().__init__(self.m)
        self.b=self.g.nodes.get('Principled BSDF');self.out=self.g.nodes.get('Material Output')
        self.bs('Roughness',r);self.bs('Metallic',metal)
        if c is not None:self.bs('Base Color',c)
    def bs(self,k,v):self.set(self.b,k,v)
    def finish(self):
        self.layout();return self.m
    @property
    def pos(self):return self.N('NewGeometry').outputs['Position']
@lru_cache
def solid(name,c,r=.55,metal=0):
    return Material(name,c,r,metal).m
def save_frame(out,f):
    out=Path(out).resolve();out.mkdir(exist_ok=True,parents=True)
    tmp=out/(f'{f:04d}.part.png')
    S.render.filepath=str(tmp)
    t=time.time();bpy.ops.render.render(write_still=True);tmp.replace(out/(f'{f:04d}.png'))
    print(f'Completed {f} in {time.time()-t:.2f}s',flush=True)

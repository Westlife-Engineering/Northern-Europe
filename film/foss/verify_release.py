"""Offline Blender check of a frozen west scene, including nonsequential playback."""
from pathlib import Path
from types import SimpleNamespace
import sys,os,hashlib
import numpy as np
import bpy

here=Path(__file__).resolve()
project=here.parents[2]
assert (project/'manifest.sha256').exists(),'Run this from the chosen snapshot.'
os.chdir(project)
sys.path[:0]=[str(here.parent),str(here.parent.parent)]
import scene,falls
assert Path(falls.__file__).resolve().is_relative_to(project)
assert Path(scene.__file__).resolve().is_relative_to(project)
frame=175 if '--lite' in sys.argv else 1
opt=SimpleNamespace(lite=False,frames=[frame],start=frame,width=3840,samples=28,lod=1,shutter=.245,survey=False)
s=bpy.context.scene
s.cycles.device='CPU'
scene.build(s,opt)
assert s.render.fps==24 and s.render.resolution_x==3840 and s.render.resolution_y==2160
assert s.render.image_settings.color_depth=='16'
assert s.view_settings.view_transform=='AgX'
assert s.cycles.transparent_max_bounces>=96
def digest(mesh):
 v=np.empty((len(mesh.vertices),3),dtype='f')
 mesh.vertices.foreach_get('co',v.ravel())
 assert np.isfinite(v).all(),mesh.name
 return hashlib.sha256(v).digest()
for mesh in bpy.data.meshes:
 digest(mesh)
for image in bpy.data.images:
 if image.source=='FILE' and image.filepath:
  f=Path(bpy.path.abspath(image.filepath)).resolve()
  assert f.is_relative_to(project) and f.is_file(),f
print('snapshot',project,'start',frame,'meshes',len(bpy.data.meshes),'verts',sum(len(m.vertices) for m in bpy.data.meshes))
checks=[175,528,415,348,349,388,252,175,528,349]
if frame==1:checks=[1,76,120,174,175,174,76]+checks+[120,1]
known={}
if '--all-frames' in sys.argv:
 import botany
 # Updating every step also exercises particle respawns. Read back dynamic
 # mesh arrays and shader clocks to catch nonfinite or unregistered motion.
 graphs=[v for v,speed in scene.nodes.clock]
 moving=set(o.data for o in falls.flow._group.all_objects if o.type=='MESH')
 plants=set(o.data for k,o,a,b,c in botany.breeze)
 count=0
 for f in range(frame,529):
  scene.update(s,f)
  assert abs(s.camera.data.lens-scene.shot(f)[3])<.001
  assert np.isfinite(np.array(s.camera.matrix_world)).all()
  assert np.isfinite([t.default_value for t in graphs]).all()
  for mesh in moving|(plants if f<=174 else set()):
   a=np.empty(len(mesh.vertices)*3,dtype='f')
   mesh.vertices.foreach_get('co',a)
   assert np.isfinite(a).all(),(f,mesh.name)
  count+=1
  if f%24==0:print('completed',f,'of',528,flush=True)
 print('Floating-point check',count,'frames',len(moving),'water meshes',len(plants),'plants',len(graphs),'landscape clocks',flush=True)
for f in checks:
 scene.update(s,f)
 assert s.frame_current==f
 assert bool(s.render.use_motion_blur)==(f not in (1,174,175,348,349,528))
 loc,az,el,lens=scene.shot(f)
 assert abs(s.camera.data.lens-lens)<1.e-4
 assert np.max(np.abs(np.asarray(s.camera.location)-loc))<1.e-4
 # At the same frame, animated meshes must agree even after a reverse jump.
 # Exclude out-of-view foreground in the final two shots.
 meshes=sorted(bpy.data.meshes,key=lambda m:m.name)
 state={m.name:digest(m) for m in meshes if f<175 or (m.name not in ('grass','seedheads','flowers') and not m.name.startswith('Birch '))}
 if f in known:
  bad=[k for k in state if state[k]!=known[f].get(k)]
  assert not bad,(f,bad)
  print('repeat',f,len(state),'mesh coordinate arrays matched')
 known[f]=state
print('PASS',len(checks),'frames visited')

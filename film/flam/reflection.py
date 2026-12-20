"""Render reverse view once from the outer face of the four upper/lower sashes.
Its colour is used in the reflection term only, projected by the specular ray.
"""
from pathlib import Path
import os,sys,time
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from film.flam.main import *
for o in list(c.S.objects):bpy.data.objects.remove(o,do_unlink=True)
base(15,2048,0.)
s=c.S;s.cycles.use_light_tree=False
cam=camera();cam.data.clip_start=.18
light.create(s,756)
pos=(89.63,235.05,14.63)
a=math.radians(41.)
q=(pos[0]+cos(a)*150,pos[1]+sin(a)*150,pos[2])
view=(*pos[:2],cos(a),sin(a),75.)
valley.build('preview',mask=ground.floodplain,tree_mask=lambda x,y,z:False,view=view)
ground.make(pos)
dwellings.district((129,227,13))
street.build(0)
groves.build(view,0)(756)
s.frame_set(756)
aim(cam,pos,q,28.)
s.render.filepath=str(ROOT/'work/flam/reflection.exr')
s.render.image_settings.file_format='OPEN_EXR'
s.render.image_settings.color_depth='16'
bpy.ops.render.render(write_still=True)

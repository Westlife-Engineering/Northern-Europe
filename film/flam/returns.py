"""Two small radiance probes from the glazing on the sunny and shaded walls."""
from pathlib import Path
import os,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from film.flam.main import *
for o in list(c.S.objects):bpy.data.objects.remove(o,do_unlink=True)
base(14,2368,0.)
s=c.S;s.cycles.use_light_tree=False
cam=camera();cam.data.clip_start=.19
light.create(s,786)
pos=(89.74,235.05,14.93)
view=(*pos[:2],cos(.176),sin(.176),358.)
valley.build('preview',mask=ground.floodplain,tree_mask=lambda x,y,z:False,view=view)
ground.make(pos)
dwellings.district((129,227,13))
street.build(0)
groves.build(view,0)(786)
s.frame_set(786)
s.render.image_settings.file_format='OPEN_EXR'
s.render.image_settings.color_depth='16'
for side,P,theta in [('north',pos,62.),('gable',(86.59,228.35,14.86),-116.)]:
    a=math.radians(theta)
    q=(P[0]+cos(a)*150,P[1]+sin(a)*150,P[2])
    aim(cam,P,q,16.)
    s.render.filepath=str(ROOT/('work/flam/sash-'+side+'.exr'))
    bpy.ops.render.render(write_still=True)

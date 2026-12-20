"""Render calibration views, using the shared district for scale. Local comparison only."""
import sys,os,math
from pathlib import Path
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root))
from film.flam import common as c, dwellings, light
from film import valley
import bpy
from mathutils import Vector

# The printed coordinate values are camera estimates, not geotags.
views={
  'p5': ((141.05,233.46,14.86),(-568,233,100.8),41,1.5),
  'hay': ((251,953,64.5),(273,-514,116),44,4/3),
  'train':((82.81,842.,40.47),(191.9244,-158.,74.4353),71.9426,3840/2376),
  'line':((213,980,71.5),(271,-545,155),57,1.5),
  'walk':((-168.12,311.47,12.59),(-565,165.39,253.47),56.12,4/3),
  'overlook':((-456.59,158.44,160),(-600,944,399),15,2.63),
  'reverse':((-451,171,160),(388,1500,97),28,1.5),
  'ledge':((-441,169,157),(-537,260,185),20,1.5),
}
view=os.getenv('MATCH','p5')
eye,aim,mm,aspect=views[view]
if 'POSE' in os.environ:
    pose=[float(a) for a in os.environ['POSE'].split(',')]
    eye,aim,mm=pose[:3],pose[3:6],pose[6]
output=root/'work'/'valley'/'matches'
output.mkdir(exist_ok=True)
name=os.getenv('SHOT',view)
out=output/(name+'.png')
width=int(os.getenv('WIDTH','1440'))
samples=int(os.getenv('SPP','16'))
for ob in list(c.S.objects):bpy.data.objects.remove(ob,do_unlink=True)
c.base(samples,width,float(os.getenv('EXPOSURE','.43')))
s=c.S;s.render.resolution_y=round(width/aspect)
s.cycles.use_light_tree=False
s.cycles.denoising_use_gpu=True
s.cycles.min_transparent_bounces=int(os.getenv("MIN_TRANSPARENT","8"))
s.cycles.diffuse_bounces=1
s.cycles.max_bounces=3
s.cycles.sample_clamp_indirect=4.0
s.render.image_settings.compression=12
s.render.image_settings.color_depth='8'
if os.getenv('ACTUAL')=='1':
    s.view_settings.exposure=.225
    tick=light.create(s,int(os.getenv('FRAME','812')))
    if 'AIR' in os.environ:
        light.air(s,float(os.environ['AIR']),tuple(map(float,os.getenv('HUE','.286,.411,.55').split(','))))
else:
    sky=c.Nodes(s.world);bg=sky.g.nodes['Background']
    sky.set(bg,0,(.74,.84,1.02));sky.set(bg,1,1.16)
    c.sun((.59,-.48,.81),float(os.getenv('SUN','2.33')),.18,(1.,.901,.776))
    density=float(os.getenv('AIR','.00011'))
    if density:light.air(s,density=density,color=(.46,.594,.724))
cam=c.camera()
cam.data.clip_start=.21
c.aim(cam,eye,aim,mm)
sector=(*eye[:2],aim[0]-eye[0],aim[1]-eye[1],math.degrees(2*math.atan(18/mm)))
# Diagnostic through the near canopy at the rail-camera angle.
def clearance(x,y,z):
    return (x-eye[0])**2+(y-eye[1])**2<155**2
valley.build(os.getenv('QUALITY','final'),view=sector,tree_mask=clearance if view=='train' else None)
if os.getenv('HOUSES','1')=='1':dwellings.district(eye)
if view in ['overlook','reverse','ledge']:
    bpy.ops.mesh.primitive_plane_add(size=14000,location=(0,7160,.15))
    sea=bpy.context.object
    sea.data.materials.append(c.solid('Calibration fjord surface',(.017,.073,.103),.31))
s.frame_set(int(os.getenv('FRAME','812')))
print(view,eye,aim,mm,flush=True)
s.render.filepath=str(out.with_suffix('.tmp.png'))
bpy.ops.render.render(write_still=True)
Path(s.render.filepath).replace(out)

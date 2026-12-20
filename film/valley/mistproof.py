"""Full-resolution crop, still diagnostic camera, production weather and valley."""
import os,sys
from pathlib import Path
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root))
import bpy
from film import valley
from film.flam import common as c,light
s=c.S
for ob in list(c.S.objects):bpy.data.objects.remove(ob,do_unlink=True)
c.base(int(os.getenv('SPP','12')),3840,.225)
s.cycles.use_light_tree=False
s.cycles.denoising_use_gpu=True
s.cycles.min_transparent_bounces=int(os.getenv('MIN_TRANSPARENT','8'))
tick=light.create(s,650)
cam=c.camera()
cam.data.clip_start=.23
c.aim(cam,(141.05,233.46,14.86),(-568,233,100.8),41)
s.render.use_border=True
s.render.use_crop_to_border=True
s.render.border_min_x=.398;s.render.border_min_y=.55
s.render.border_max_x=.57;s.render.border_max_y=.943
valley.build('final',view=(141,233,-709,-.46,48))
path=valley.W/os.getenv('SHOT','mist')
path.mkdir(exist_ok=True)
for f in range(650,650+int(os.getenv('N','24'))):
    out=path/f'{f:04d}.png'
    if out.exists():continue
    s.frame_set(f);tick(f)
    tmp=out.with_suffix('.part.png')
    s.render.filepath=str(tmp)
    bpy.ops.render.render(write_still=True)
    tmp.replace(out)

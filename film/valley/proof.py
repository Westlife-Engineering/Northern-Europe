import bpy, os, sys, math
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root))
from film import valley
s=bpy.context.scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
res=int(os.getenv('WIDTH',960))
s.render.resolution_x=res;s.render.resolution_y=round(res*9/16)
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.compression=12
s.render.fps=24
s.render.use_persistent_data=True
s.cycles.samples=int(os.getenv('SPP',5))
s.cycles.max_bounces=2
s.cycles.diffuse_bounces=1
s.cycles.use_denoising=os.getenv('DENOISE','1')=='1'
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.48
s.world.use_nodes=True
bg=s.world.node_tree.nodes['Background']
bg.inputs[0].default_value=(.8,1.07,1.41,1)
bg.inputs[1].default_value=1.28
bpy.ops.object.light_add(type='SUN',location=(0,0,500))
sun=bpy.context.object
sun.rotation_euler=Vector((-.39,.56,-.61)).to_track_quat('-Z','Y').to_euler()
sun.data.energy=3.35
sun.data.color=(1,.93,.82)
sun.data.angle=.13
bpy.ops.object.camera_add()
s.camera=cam=bpy.context.object
cam.data.clip_end=27500
cam.data.clip_start=.25
quality=os.getenv('QUALITY','preview')
name=os.getenv('SHOT','test')
sector=tuple(map(float,os.environ['SECTOR'].split(','))) if os.getenv('SECTOR') else None
objects=valley.build(quality,view=sector,trees=os.getenv('TREES','0')=='1',water=os.getenv('WATER','0')=='1')
if os.getenv('GPU','1')=='1':s.cycles.denoising_use_gpu=True
cams=[((80,475,10),(-350,30,145),23),((33,158,13),(-562,219,214),31),((130,500,14),(300,-500,145),26),((75,370,20),(-557,223,206),87),((-440,175,168),(-559,226,180),29),((110,235,14),(-110,1200,285),23)]
cams.extend([((142,228,15),(-558,225,103),41),((142,228,15),(-558,225,118),52),((142,228,15),(-558,225,139),61),((100,586,23),(350,-550,95),46)])
cams.extend([((100,593,17),(250,-550,160),36),((100,465,14),(-555,223,155),44)])
for index in map(int,os.getenv('VIEW','0,1').split(',')):
    p,q,mm=cams[index]
    cam.location=p
    cam.rotation_euler=(Vector(q)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=mm
    if os.getenv('CROP'):
        x0,y0,x1,y1=map(float,os.getenv('CROP').split(','))
        s.render.use_border=True
        s.render.use_crop_to_border=True
        s.render.border_min_x=x0;s.render.border_min_y=y0
        s.render.border_max_x=x1;s.render.border_max_y=y1
    if os.getenv('SEQ'):
        path=root/'work'/'valley'/name
        path.mkdir(exist_ok=True)
        lo,hi=map(int,os.getenv('SEQ').split(','))
        for f in range(lo,hi+1):
            out=path/f'{f:04d}.png'
            if out.exists():continue
            s.frame_set(f)
            tmp=out.with_suffix('.part.png')
            s.render.filepath=str(tmp)
            bpy.ops.render.render(write_still=True)
            tmp.replace(out)
        continue
    s.frame_set(int(os.getenv('FRAME',710)))
    s.render.filepath=str(root/'work'/'valley'/(name+str(index)+'.png'))
    bpy.ops.render.render(write_still=True)

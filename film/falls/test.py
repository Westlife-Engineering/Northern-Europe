"""Headless lookdev harness. See README."""
import os,sys,bpy,time
from mathutils import Vector
sys.path[:0]=[os.path.abspath('film'),os.path.abspath('film/foss')]
from placement import MAIN,SIDE,CAMERA
import falls
s=bpy.context.scene
for obj in list(bpy.data.objects):bpy.data.objects.remove(obj,do_unlink=True)
s.render.resolution_x=int(os.getenv('W',1280))
s.render.resolution_y=round(s.render.resolution_x*9/16)
s.render.resolution_percentage=100
s.cycles.samples=int(os.getenv('SPP',6))
s.cycles.max_bounces=2
s.cycles.transparent_max_bounces=96
s.render.use_persistent_data=True
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.world.use_nodes=True
bg=s.world.node_tree.nodes['Background']
bg.inputs[0].default_value=(.90,.94,1.,1.)
bg.inputs[1].default_value=1.1
bpy.ops.object.light_add(type='SUN')
sun=bpy.context.object
sun.rotation_euler=(.5,-.4,-.4)
sun.data.energy=1.
sun.data.angle=.38
bpy.ops.object.camera_add(location=CAMERA)
s.camera=cam=bpy.context.object
cam.data.clip_end=3000
def view(cam,direction,lens):
    cam.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
def backdrop(location,size,color):
    bpy.ops.mesh.primitive_cube_add(location=location)
    ob=bpy.context.object;ob.scale=size
    mat=bpy.data.materials.new('Backdrop')
    mat.diffuse_color=(*color,1.)
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(*color,1.)
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=.82
    ob.data.materials.append(mat)
backdrop((0,0,-6),(1000,1000,6),(.024,.034,.041))
backdrop((0,135,160),(800,13,400),(.085,.098,.074))
backdrop((-83,0,50),(30,450,78),(.048,.074,.03))
t=time.monotonic()
falls.build(MAIN,SIDE)
print('build',time.monotonic()-t,flush=True)
for shot in os.getenv('SHOTS','full close pool').split():
    cam.location=CAMERA
    if shot=='full':view(cam,(.15,.74,-.77),22)
    elif shot=='pool': view(cam,Vector(MAIN['pool'])-cam.location,100)
    elif shot=='side':view(cam,Vector(SIDE['path'][4])-cam.location,64)
    elif shot=='close':view(cam,Vector((-19,21,94))-cam.location,52)
    elif shot=='lip':view(cam,Vector((-29,16,130))-cam.location,105)
    elif shot=='reverse':
        cam.location=(6,196,94)
        view(cam,Vector((-15,26,66))-cam.location,21)
    for f in range(int(os.getenv('BEGIN',1)),int(os.getenv('END',2)),int(os.getenv('STEP',1))):
        s.frame_set(f)
        t=time.monotonic()
        falls.update(f)
        print('update',time.monotonic()-t,flush=True)
        s.render.filepath=os.path.abspath('work/falls/%s%s-%04d.png'%(os.getenv('VER','v1'),shot,f))
        bpy.ops.render.render(write_still=True)

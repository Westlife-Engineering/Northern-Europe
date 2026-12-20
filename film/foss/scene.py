import bpy, os, numpy as np
from pathlib import Path
from math import *
from mathutils import Vector
import nodes, falls
import basin
from placement import MAIN,SIDE,CAMERA
CACHE=Path('work/foss')
def mesh(name,co,faces,material,attrs=None,smooth=True):
 me=bpy.data.meshes.new(name)
 ob=bpy.data.objects.new(name,me)
 bpy.context.scene.collection.objects.link(ob)
 me.vertices.add(co.size//3)
 me.vertices.foreach_set('co',np.asarray(co,dtype='f').ravel())
 n,m=faces.shape
 me.loops.add(n*m)
 me.polygons.add(n)
 me.polygons.foreach_set('loop_start',np.arange(n,dtype='i')*m)
 me.loops.foreach_set('vertex_index',np.asarray(faces,dtype='i').ravel())
 if smooth:me.polygons.foreach_set('use_smooth',np.ones(n,bool))
 me.update()
 me.materials.append(material)
 for k,v in (attrs or {}).items():
  vec=v.size==co.size
  a=me.attributes.new(k,'FLOAT_VECTOR' if vec else 'FLOAT','POINT')
  a.data.foreach_set('vector' if vec else 'value',np.asarray(v,dtype='f').ravel())
 if co.size>190000 and not name.startswith("Birch "):
  aux=ob.copy()
  aux.location.z=-3500
  bpy.context.scene.collection.objects.link(aux)
 return ob
def gridmesh(name,mat,attrs,step=1):
 f=np.load(CACHE/(name+'.npz'))
 co=f['co'][::step,::step]
 m,n,c=co.shape
 a=np.arange(m*n,dtype='i').reshape(m,n)[:-1,:-1].ravel()
 faces=np.stack([a,a+1,a+n+1,a+n],1)
 if name=='gorge':
  active=np.ones(len(a),bool)
  row=a//n;col=a%n
  for region in ['window','west_window']:
   top,bottom,left,right=f[region]
   masks=(row>=top)&(row<bottom)&(col>=left)&(col<right)
   assert masks.sum()==(bottom-top)*(right-left)
   active&=~masks
  faces=faces[active]
 if name=='garden':faces=faces[f['cover'].ravel()[a]>.09]
 if name=='inlet':
  # Remove the outermost corner where the channel turns over the crest.
  limit=1.045+.845*np.clip((-co[:,:,0]-48.6)/4.,0.,1.)
  keep=f['edge'][::step,::step]<limit
  faces=faces[keep.ravel()[a],::-1]
 data={k:f[k][::step,::step] for k in attrs}
 if name=='fault':
  detail=np.load(CACHE/'exposure.npz')
  data.update({k:detail[k][::step,::step] for k in ("mineral","spall")})
  co=co+detail["offset"][::step,::step]
 if name in ("gorge","jointed","fault","river","cut"):co=basin.enlarge(co)
 out=mesh(name,co,faces,mat,data)
 return out
def build(s,args):
 for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
 s.frame_start,s.frame_end=1,528
 s.render.fps=24
 s.render.resolution_x=args.width
 s.render.resolution_y=round(args.width*9/16)
 s.render.resolution_percentage=100
 s.render.image_settings.file_format="PNG"
 s.render.image_settings.color_mode="RGB"
 s.render.image_settings.color_depth="16" if args.width>=1920 else "8"
 s.render.image_settings.compression=15
 s.cycles.samples=args.samples
 if os.getenv('FOSS_GPU_DENOISE','0')=='1':
  s.cycles.denoising_use_gpu=True
  print('OIDN GPU requested',flush=True)
 s.cycles.max_bounces=3
 s.cycles.diffuse_bounces=1
 s.cycles.glossy_bounces=1
 s.cycles.transparent_max_bounces=96
 s.cycles.use_adaptive_sampling=False
 s.render.use_persistent_data=True
 s.view_settings.view_transform='AgX'
 s.view_settings.look='AgX - Medium High Contrast'
 s.view_settings.exposure=.31
 cam=bpy.data.cameras.new('Fossli overlook')
 s.camera=bpy.data.objects.new('Walk to edge',cam);s.collection.objects.link(s.camera)
 cam.clip_start=.05;cam.clip_end=25000
 nodes.lighting(s)
 material=nodes.landscape()
 fields=['steep','sand','river','meadow','fissure']
 if os.getenv('FOSS_GORGE','1')=='1' and args.lod==1:
  fields+=['mineral','lichen']
  gridmesh('gorge',material,fields+['banding'])
  gridmesh('fault',material,fields+['channelwet'])
  gridmesh('jointed',material,fields)
  butt=np.load(CACHE/"spurs.npz")
  p=basin.enlarge(butt['co'])
  light,slot,leaf=butt["split"].T
  cap,plane,value=butt["cap"].T
  west=(p[:,0]<0.).astype('f')
  zero=slot*0.
  cap+=west*.16*np.clip((p[:,2]-185.)*.4,0.,1.)
  fields=dict(steep=zero+.71,river=zero+1.,fissure=slot*.81,
    mineral=np.stack([zero,light,.58*slot],1),
    lichen=np.stack([leaf*(.74+.096*west),zero,.73*(1.-west)],1),
    spall=np.stack([(1.-west)*(.096+.32*light+.093*plane),west*cap*1.58,zero],1))
  spur=mesh("Fossatromma and hanging valley",p,butt["faces"],material,fields)
  spur.data.set_sharp_from_angle(angle=.668)
 else:gridmesh('cut',material,fields,args.lod)
 for k in ('inlet','river'):gridmesh(k,nodes.water(k=='inlet'),['channel','edge'],args.lod)
 for k in ['crags','blocks','scree','shallows']+(['fans'] if os.getenv('FOSS_BANKS','1')=='1' else []):
  key='wedges' if k=='crags' and os.getenv('FOSS_GORGE','1')=='1' else k
  f=np.load(CACHE/(key+'.npz'))
  slick=k in ['blocks','shallows']
  rock=mesh(k,basin.enlarge(f['co']),f['faces'],nodes.landscape(True,k!='crags',slick),smooth=slick)
  if slick and hasattr(rock.data,'set_sharp_from_angle'):rock.data.set_sharp_from_angle(angle=.755)
 if os.getenv("FOSS_BANKS","1")=="1":
  import footway
  f=np.load(CACHE/"dihedrals.npz")
  out=mesh("Split slabs over the spray",f["co"],f["faces"],footway.stone(spray=True))
  out.data.set_sharp_from_angle(angle=.724)
 import deck
 deck.build(mesh)
 deck.approaches(mesh)
 import botany
 fg=not args.lite and min(args.frames or [args.start])<175
 botany.build(mesh,fg)
 if fg:
  deck.dew(mesh)
  import footway
  rocks=np.load(CACHE/'terrace.npz')
  material=footway.stone()
  ledge=mesh('Gneiss ledges at Fossli',rocks['co'],rocks['faces'],material)
  ledge.data.set_sharp_from_angle(angle=.627)
  crag=np.load(CACHE/'rim.npz')
  cliff=mesh('Upper buttress',crag['co'],crag['faces'],material,{'joint':crag['joint']})
  cliff.data.set_sharp_from_angle(angle=.743)
 botany.edge(mesh,gridmesh,fg)
 falls.build(MAIN,SIDE)
 for mat in bpy.data.materials:mat.cycles.emission_sampling="NONE"
 s.cycles.use_light_tree=False
 if args.shutter>0 and not args.survey:
  # Shutter interval on the walking and tilting camera. The cut frames
  # are rendered without integration over neighbouring camera positions.
  s.render.motion_blur_shutter=args.shutter
  for f in range(s.frame_start,s.frame_end+1):
   loc,az,el,_=shot(f)
   s.camera.location=loc
   s.camera.rotation_euler=(radians(90+el),0,-radians(az))
   for key in ['location','rotation_euler']:s.camera.keyframe_insert(data_path=key,frame=f)

def shot(f):
 if f<=174:
  u=(f-1)/173
  q=.5-.5*cos(pi*u)
  # approach and tip the gaze into the gorge
  x,y,z=CAMERA
  # Fairly regular footsteps slowing as the eye reaches the rail.
  v=min(1.,u/.84)
  t=1-(1-v)**(1.26+.78*v)
  step=t*2*pi*10.5
  amp=1.-min(1.,max(0.,(t-.80)/.2))
  loc=(x-1.94*(1-t)+.35*t*(1.-t)+.027*sin(step/2)*amp,y-10.27*(1-t),z+.071-.201*q+.022*amp*sin(step))
  return loc,-60.4+59.4*q+.16*sin(.5*step)*amp,-4.5-37.5*q*q+.084*sin(step)*amp,19.8-1.55*q
 if f<=348:
  u=(f-175)/173
  t=.5-.5*cos(pi*u)
  return CAMERA,-26+19*t,-40-21*t,49.
 u=(f-349)/179
 t=.5-.5*cos(pi*u)
 # Follow the plume upward and widen the field before the horizon comes in.
 broaden=.5-.5*cos(pi*min(1.,u/.61))
 if os.getenv('FOSS_REFRAME','1')=='1':
  wider=.5-.5*cos(pi*min(1.,u/.488))
  return CAMERA,10.71+3.06*wider,-47.39+37.59*t,25.2-9.96*wider
 return CAMERA,12.14+1.63*broaden,-46.2+36.4*t,22.2-5.8*broaden
def update(s,f):
 s.render.use_motion_blur=s.camera.animation_data is not None and f not in (1,174,175,348,349,528)
 s.frame_set(f)
 loc,az,el,lens=shot(f)
 s.camera.location=loc
 s.camera.rotation_euler=(radians(90+el),0,-radians(az))
 s.camera.data.lens=lens
 s.camera.data.dof.use_dof=f<145
 s.camera.data.dof.focus_distance=12.+.18*f
 s.camera.data.dof.aperture_fstop=12.0
 for v,speed in nodes.clock:v.default_value=speed*f/24.
 if f<175:
  import botany
  botany.animate(f)
 falls.update(f)

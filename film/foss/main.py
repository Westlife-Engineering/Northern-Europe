"""Run with render -t 4 -P film/foss/main.py -- --start 1 --end 528 --out work/foss/frames"""
import sys,time,os,argparse
from pathlib import Path
import bpy
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parent.parent)]
import scene
p=argparse.ArgumentParser()
for k,v in [('start',1),('end',528),('step',1),('width',960),('samples',4),('lod',1)]:
 p.add_argument('--'+k,type=int,default=v)
p.add_argument('--out',type=Path,default=Path('work/foss/demo'))
p.add_argument('--frames',type=int,nargs='+')
p.add_argument('--crop',type=int,nargs=4,metavar=('LEFT','TOP','RIGHT','BOTTOM'))
p.add_argument('--resume',action='store_true')
p.add_argument('--shutter',type=float,default=0.)
p.add_argument('--lite',action='store_true')
p.add_argument('--survey',action='store_true')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
args.out=args.out.resolve()
args.out.mkdir(exist_ok=True,parents=True)
# A frozen local review copy can render while the main scene continues to evolve.
os.chdir(Path(__file__).resolve().parents[2])
s=bpy.context.scene
a=time.time()
scene.build(s,args)
if args.crop:
 left,top,right,bottom=args.crop
 w,h=s.render.resolution_x,s.render.resolution_y
 assert 0<=left<right<=w and 0<=top<bottom<=h
 s.render.use_border=s.render.use_crop_to_border=True
 s.render.border_min_x,s.render.border_max_x=left/w,right/w
 s.render.border_min_y,s.render.border_max_y=1.-bottom/h,1.-top/h
print('Built Fossli %.2fs'%(time.time()-a),flush=True)
for f in args.frames or range(args.start,args.end+1,args.step):
 output=args.out/('%04d.png'%f)
 if args.resume and output.exists():continue
 a=time.time()
 scene.update(s,f)
 if args.survey:
  import survey
  survey.position(s,f)
 tmp=output.with_suffix('.part.png')
 s.render.filepath=str(tmp.resolve())
 bpy.ops.render.render(write_still=True)
 tmp.replace(output)
 print('Fossli %04d %.2fs'%(f,time.time()-a),flush=True)

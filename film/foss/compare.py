"""Private editorial comparisons only. Originals and contact sheets stay local."""
import argparse,cv2,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
cv2.setNumThreads(3)
root=Path('work/foss')
out=root/'compare'
out.mkdir(exist_ok=True)
pairs={1:(1, None),48:(3,None),110:(16,None),121:(19,None),136:(24,None),174:(34,None),
 175:(41,(0.0,.255,.371,.626)),263:(41,(.116,.42,.494,.798)),343:(41,(.24,.59,.65,1.)),
 349:(41,None),390:(34,None),447:(27,None),528:(52,None)}
def main():
 p=argparse.ArgumentParser()
 p.add_argument('version')
 p.add_argument('--from',dest='inputs',nargs='+',required=True)
 p.add_argument('--margin',type=int,default=2)
 args=p.parse_args()
 db={}
 for parent in args.inputs:
  for file in (root/parent).glob('*.png'):
   if file.stem.isdigit():db[int(file.stem)]=file
 cap=cv2.VideoCapture('private/voringsfossen.mp4',cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,3])
 for i,(time,crop) in pairs.items():
  j=min(db,key=lambda j:abs(j-i))
  if abs(j-i)>args.margin:continue
  cap.set(cv2.CAP_PROP_POS_MSEC,time*1000.)
  ok,frame=cap.read()
  assert ok
  ref=Image.fromarray(frame[:,:,::-1])
  graded=out/'hlg'/f'p{time:02d}.jpg'
  if graded.exists():ref=Image.open(graded)
  if crop:ref=ref.crop(tuple(round(q*r) for q,r in zip(crop,ref.size*2)))
  test=Image.open(db[j]).convert('RGB')
  w,h=1152,648
  canvas=Image.new('RGB',(2*w,h+40),'#10141b')
  draw=ImageDraw.Draw(canvas)
  for x,im,label in [(0,ref,f'Fossli  |  private/voringsfossen.mp4  |  {time}s'+('   crop' if crop else '')),
                     (w,test,f'Reconstruction  |  {db[j].parent.name}    {j:04d}  |  {(j-1)/24:.2f}s   {test.width}px')]:
   canvas.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,40))
   draw.text((x+12,7),label,fill='#d6deda',font_size=19)
  target=out/f'{args.version}-{i:04d}.jpg'
  canvas.save(target,quality=96,subsampling=0)
  print(target)
  canvas.thumbnail((1360,425))
  canvas.save(out/f'{args.version}-{i:04d}-thumb.jpg',quality=94)
if __name__=='__main__':main()

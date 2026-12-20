"""Local checks of perspective, value hierarchy and geology against Fossli shots."""
from PIL import Image,ImageDraw
from pathlib import Path
import argparse
import numpy as np
root=Path('work/foss')
pairs={110:16,121:19,151:24,174:27,175:41,252:41,323:41,349:44,388:41,415:32,437:32,451:32,475:31,500:27,528:52}
crops={175:(0.,.255,.371,.626),252:(.097,.401,.481,.785),323:(.226,.569,.636,.979)}
def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('reviews',nargs='+')
 args=parser.parse_args()
 for key in args.reviews:
  scene=root/key
  target=root/'compare'/key
  target.mkdir(exist_ok=True)
  for f,t in pairs.items():
   name='%04d.png'%f
   old=Path('work/master/west1')/name
   if not (old.exists() and (scene/name).exists()):continue
   ref=Image.open(root/'compare'/'hlg'/('p%02d.jpg'%t))
   if f in crops:ref=ref.crop(tuple(round(a*b) for a,b in zip(crops[f],ref.size*2)))
   before=Image.open(old)
   after=Image.open(scene/name)
   frames=[ref,before,after]
   labels=['Local study   |   HLG to SDR    %ds'%t+('   crop' if f in crops else ''),'4K first print    F%04d'%f,'%s    F%04d    %dpx'%(key,f,after.width)]
   w,h=1008,567
   canvas=Image.new('RGB',(w*3,h+36),'#141516')
   draw=ImageDraw.Draw(canvas)
   values=[]
   for i,(pic,label) in enumerate(zip(frames,labels)):
    img=pic.convert('RGB').resize((w,h),Image.Resampling.LANCZOS)
    canvas.paste(img,(w*i,36))
    draw.text((w*i+10,5),label,font_size=19,fill='#dedada')
    if f==437:values.append(np.mean(np.asarray(img)[259:384,836:982],axis=(0,1)))
    if f==388:values.append(np.mean(np.asarray(img)[210:354,469:562],axis=(0,1)))
   if values:print(key,f,'reference | first | new',np.rint(values).astype('i').tolist(),flush=True)
   canvas.save(target/('%04d.jpg'%f),quality=95,subsampling=0)
   canvas.thumbnail((1600,432))
   canvas.save(target/('%04d-small.jpg'%f),quality=95,subsampling=0)
if __name__=='__main__':main()

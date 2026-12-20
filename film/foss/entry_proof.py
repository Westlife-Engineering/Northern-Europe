"""Full-size crops and side-by-side checks for the opening. No public media."""
from pathlib import Path
from PIL import Image,ImageDraw
import argparse
import numpy as np

base=Path('work/foss')
first=Path('work/master/west1')
proof=base/'compare'
mapping={1:0,8:1,18:1,20:2,25:2,41:3,48:3,64:5,76:8,92:10,98:12,110:16,121:19,136:24,153:29,174:34}
windows={1:[(220,1390),(1420,1390),(2820,1390)],8:[(0,1390),(1200,1290)],18:[(50,1190),(1250,1270)],
 20:[(50,1290),(1230,1380)],25:[(0,1350),(910,1210)],41:[(0,1370),(1410,1290),(2760,1150)],
 48:[(0,910),(1170,960),(2810,1150)],76:[(0,750),(1900,970),(2540,1460)],
 92:[(400,770),(1750,1140)],98:[(150,830),(1270,1110)],110:[(460,1210),(2190,1140)],
 121:[(0,1580),(1590,1340)]}
def title(canvas,label,x,y):
 d=ImageDraw.Draw(canvas)
 d.text((x+8,y+5),label,fill='#e3e7ea',font_size=17)
def board(ref,old,new,key,target):
 w,h=976,549
 canvas=Image.new('RGB',(w*3,36+h),'#15171b')
 for j,(im,label) in enumerate([(ref,'HLG to SDR  |  approximate bearing  |  %ds'%mapping[key]),(old,'master02  |  F%04d'%key),(new,'%s  |  F%04d'%(target.name,key))]):
  title(canvas,label,j*w,0)
  canvas.paste(im.resize((w,h),Image.Resampling.LANCZOS),(j*w,36))
 out=target/f'{key:04d}'
 canvas.save(out.with_suffix('.jpg'),quality=95,subsampling=0)
 canvas.thumbnail((1536,368))
 canvas.save(target/f'{key:04d}-small.jpg',quality=95,subsampling=0)
 if new.width<3840:return
 for index,(x,y) in enumerate(windows.get(key,[])):
  w,h=994,568
  canvas=Image.new('RGB',(w*2,h+41),'#15171b')
  for i,(im,label) in enumerate([(old,'master02'),(new,target.name)]):
   title(canvas,f'{label}    F{key:04d}    native 3840x2160    crop at ({x}, {y})',i*w,0)
   canvas.paste(im.crop((x,y,x+w,y+h)),(i*w,41))
  canvas.save(target/f'{key:04d}-native-{index}.png')
def main():
 parser=argparse.ArgumentParser()
 parser.add_argument('revisions',nargs='+')
 args=parser.parse_args()
 for rev in args.revisions:
  target=proof/rev
  target.mkdir(exist_ok=True,parents=True)
  for key,second in mapping.items():
   name=f'{key:04d}.png'
   grade=proof/'hlg'/f'p{second:02d}.jpg'
   path=base/rev/name
   if not (grade.exists() and path.exists() and (first/name).exists()):continue
   old,new,ref=[Image.open(p).convert('RGB') for p in (first/name,path,grade)]
   board(ref,old,new,key,target)
   print(target/name,flush=True)
if __name__=='__main__':main()

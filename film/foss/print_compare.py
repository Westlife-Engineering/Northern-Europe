"""Local three-way contact sheets, with explicit source and frame labels."""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
import argparse
from gorge_proof import crops
root=Path('work/foss')
proof=root/'compare'
shots=[(1,0),(76,8),(175,41),(342,41),(388,41),(415,32),(505,51),(528,52)]
review={1:'v42native',76:'v42native',175:'v40native',342:'v40native',388:'v40native',415:'v40native',505:'v42native',528:'v42native'}
corners={1:(617,1292),76:(1740,1040),175:(287,870),342:(1503,967),388:(1247,1456),415:(2760,594),505:(2762,304),528:(1220,510)}
def open_image(src):
 with Image.open(src) as im:
  return im.convert('RGB')
def board(options):
 folder=proof/options.name
 folder.mkdir(exist_ok=True)
 w,h=672,378
 report=[]
 for j in range(0,len(shots),4):
  sheet=Image.new('RGB',(w*3,(h+34)*4+41),'#17191b')
  draw=ImageDraw.Draw(sheet)
  draw.text((9,7),'Fossli    /    local comparison only    /    approximate viewing directions    /    24 fps',font_size=20,fill='#fff8dd')
  for r,(f,s) in enumerate(shots[j:j+4]):
   src=options.frames or (root/review[f])
   name='F%04d'%f
   file='%04d.png'%f
   ref=open_image(proof/'hlg'/f'p{s:02d}.jpg')
   if f in crops:
    ref=ref.crop(tuple(round(a*b) for a,b in zip(crops[f],ref.size*2)))
   old=open_image(Path('work/master/west1')/file)
   new=open_image(src/file)
   native=(3840,2160)
   assert native==old.size==new.size
   captions=['Private HLG, converted to SDR   %ds'%s+('    detail' if f in crops else ''),'First 4K render   '+name,src.name+'    '+name+'    3840 x 2160']
   y=41+r*(h+34)
   for i,pic in enumerate([ref,old,new]):
    tiny=pic.resize((w,h),Image.Resampling.LANCZOS)
    sheet.paste(tiny,(w*i,y+32))
    draw.text((w*i+9,y+4),captions[i],font_size=17,fill='#dddfdd')
   x0,y0=corners[f]
   corner=(x0,y0,x0+992,y0+558)
   pair=Image.new('RGB',(1984,601),'#17191b')
   note=ImageDraw.Draw(pair)
   for i,pic in enumerate([old,new]):
    pair.paste(pic.crop(corner),(992*i,43))
    note.text((992*i+9,7),captions[i+1]+'   crop at (%d, %d)'%(x0,y0),font_size=19,fill='#ededed')
   pair.save(folder/(name+'-native.png'))
   report.append((f,s,str(src/file),x0,y0))
  sheet.save(folder/('study%d.jpg'%(1+j//4)),quality=95,subsampling=0)
  sheet.thumbnail((1464,1310))
  sheet.save(folder/('study%d-small.jpg'%(1+j//4)),quality=93,subsampling=0)
 with open(folder/'shots.tsv','w') as stream:
  print('frame','reference second','render','crop x','crop y',sep='\t',file=stream)
  for row in report:print(*row,sep='\t',file=stream)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--frames',type=Path)
 p.add_argument('--name',default='screening')
 board(p.parse_args())

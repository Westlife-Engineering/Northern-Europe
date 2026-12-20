"""Compare the sky opening from the entry, the bend and the last look."""
from PIL import Image,ImageDraw
from pathlib import Path
import argparse,numpy as np

root=Path('work/foss')
def review(groups):
 target=root/'compare'/'cloud'
 target.mkdir(exist_ok=True)
 w,h=724,208
 for frame in (528,505,475,76,1):
  baseline='v37' if frame>174 else 'v37native'
  choices=['hlg',baseline]+groups
  private={1:0,76:8,475:50,505:51,528:52}[frame]
  paths=[root/'compare'/'hlg'/f'p{private:02d}.jpg']+[root/key/f'{frame:04d}.png' for key in choices[1:]]
  if not all(p.is_file() for p in paths):continue
  panel=Image.new('RGB',(w*2,(h+28)*((len(choices)+1)//2)),'#16161a')
  text=ImageDraw.Draw(panel)
  for j,(key,src) in enumerate(zip(choices,paths)):
   x=(j%2)*w;y=(j//2)*(h+28)
   pic=Image.open(src).convert('RGB')
   pic=pic.resize((w,round(pic.height*w/pic.width)),Image.Resampling.LANCZOS)
   crop=pic.crop((0,0,w,h))
   label=key+('   local reference, %ds'%private if j==0 else '    F%04d'%frame)
   panel.paste(crop,(x,y+28))
   text.text((x+9,y+3),label,font_size=15,fill='#dedee3')
   sky=np.array(pic).astype('f')
   def sample(x0,y0,x1,y1):
    if y1>len(sky):return '-'
    return np.rint(sky[y0:y1,x0:x1].mean((0,1))).astype('i').tolist()
   print(frame,key,'sky',sample(109,7,290,55),'distant ridge',sample(147,116,212,138),'near',sample(348,235,628,394))
  panel.save(target/('-'.join(groups)+f'-{frame:04d}.jpg'),quality=94,subsampling=0)
if __name__=='__main__':
 parser=argparse.ArgumentParser()
 parser.add_argument('trial',nargs='+')
 review(parser.parse_args().trial)

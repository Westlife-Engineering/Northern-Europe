from PIL import Image,ImageDraw
from pathlib import Path
def sheet(files,name,size=(350,200),columns=4,crop=None):
 w,h=size
 rows=(len(files)+columns-1)//columns
 pic=Image.new('RGB',(columns*w,rows*h))
 d=ImageDraw.Draw(pic)
 for j,f in enumerate(files):
  i=Image.open(f)
  if crop: i=i.crop(crop)
  i.thumbnail((w,h))
  x,y=j%columns*w,j//columns*h
  pic.paste(i,(x,y))
  d.text((x+3,y+3),f.stem[:13],fill='yellow',stroke_width=1,stroke_fill='black')
 pic.save('work/valley/'+name+'.jpg',quality=90)
if __name__=='__main__':
 sheet(sorted([f for f in Path('refs/flam/footpath').glob('*.jpg') if f.stat().st_size>200000]),'hike',(405,245))
 sheet(sorted(Path('refs/flam/railcam').glob('b*.png'))[::4],'roll')

"""Local paired and three-way reference study; no plates are read by the renderer."""
from pathlib import Path
from PIL import Image,ImageDraw
import sys
r=Path('work/foss')
def compare(trial,rows,width,series):
 d=r/'compare'/'highland';d.mkdir(exist_ok=True)
 board=None
 for j,(photo,frame,box,ref) in enumerate(rows):
  before='v42native' if frame in [1,76,252,349,505,528] else 'v40native'
  samples=[(r/'compare'/'hlg'/('p%02d.jpg'%photo),ref,'Phone  %02d s'%photo),
        (r/before/('%04d.png'%frame),box,'Before  f%04d'%frame),
        (r/trial/('%04d.png'%frame),box,trial+'  f%04d'%frame)]
  for i,(p,crop,caption) in enumerate(samples):
   with Image.open(p) as img:
    x,y=img.size
    image=img.convert('RGB').crop(tuple(round(a*b) for a,b in zip(crop,[x,y,x,y])))
    if board is None:
     h=round(image.height/image.width*width)
     board=Image.new('RGB',(3*width,(h+24)*len(rows)),'#1d2022')
     draw=ImageDraw.Draw(board)
    thumb=image.resize((width,h),Image.Resampling.LANCZOS)
    xx=i*width;yy=j*(h+24)
    board.paste(thumb,(xx,yy+24))
    draw.text((xx+7,yy+2),caption,font_size=16,fill='#e7e6e2')
 dest=d/(trial+'-'+series)
 board.save(str(dest)+'.jpg',quality=96,subsampling=0)
 if board.width>1500:
  board.thumbnail((1500,1800))
  board.save(str(dest)+'-small.jpg',quality=94,subsampling=0)
def study(version):
 full=[0.,0.,1.,1.]
 compare(version,[(52,528,full,full),(32,415,full,full)],1140,'rim')
 p=Path('work/foss')/version
 if (p/'0349.png').exists():
  compare(version,[(41,349,full,full)],1120,'water')
 if (p/'0388.png').exists():
  compare(version,[(32,415,[.28,.32,.592,.75],[.28,.32,.592,.75]),
      (41,388,[.27,.121,.582,.551],[.32,0.,.632,.43])],573,'river')
 compare(version,[(52,528,[.628,.115,.982,.635],[.607,.218,.961,.738]),
    (32,415,[.646,.241,1.,.761],[.646,.306,1.,.826])],644,'east')
 compare(version,[(52,528,[.094,.438,.363,.916],[.124,.421,.393,.899]),
    (32,415,[.097,.084,.366,.562],[.128,.114,.397,.592])],557,'west')
if __name__=='__main__':study(sys.argv[1])

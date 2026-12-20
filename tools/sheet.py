import sys,math,os
from PIL import Image,ImageOps,ImageDraw
out,w,h,n,*files=sys.argv[1:]; w,h,n=map(int,(w,h,n))
canvas=Image.new('RGB',(n*w,math.ceil(len(files)/n)*h),(15,16,18))
d=ImageDraw.Draw(canvas)
for i,f in enumerate(files):
    try:a=ImageOps.exif_transpose(Image.open(f)).convert('RGB')
    except:continue
    a.thumbnail((w-2,h-2)); x=(i%n)*w; y=(i//n)*h; canvas.paste(a,(x+(w-a.width)//2,y+(h-a.height)//2))
    d.text((x+4,y+h-17),os.path.basename(f),fill='white',stroke_fill='black',stroke_width=2)
canvas.save(out,quality=94)

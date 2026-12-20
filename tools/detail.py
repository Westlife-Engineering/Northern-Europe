import sys,os
from PIL import Image
f,out,*bounds=sys.argv[1:]
im=Image.open(f)
for id,b in enumerate(bounds):
    if ',' in b:i=im.crop(tuple(map(int,b.split(','))))
    else:
        w=int(b)
        i=im.resize((w,round(w/im.width*im.height)),Image.Resampling.LANCZOS)
    i.convert("RGB").save(out+str(id)+'.jpg',quality=97,subsampling=0)

"""Pack the generated hemispherical radiance for Cycles; visualize solar exposure."""
import cv2,numpy as np,sys,os
from pathlib import Path
wd=Path(os.getcwd())
I=np.fromfile('sky.f32','f')
w=round(np.sqrt(len(I)*4/3));h=w//4
im=I.reshape(h,w,3)
im=cv2.GaussianBlur(im,(3,3),.64)
s=np.fromfile('sun.f32','f').reshape(w//2,-1)
cv2.imwrite('sun.png',(cv2.GaussianBlur(s,(9,9),1.51)*65535).astype('uint16'))
cv2.imwrite('sky.hdr',np.concatenate([im[...,::-1],np.ones_like(im)*[.15,.17,.13]]).astype('f'))
if '--test' in sys.argv:
 from PIL import Image,ImageDraw
 i=cv2.resize(im,(1800,450),interpolation=cv2.INTER_AREA)
 img=(np.clip((i*.69)/(1+i*.48),0,1)**.52*255).astype('uint8')
 img=Image.fromarray(img);d=ImageDraw.Draw(img)
 for name,az in zip(['West','North','East','South'],[180,90,0,-90]):
    x=900-5*az
    d.text((x+4,420),name,stroke_width=1,stroke_fill='black')
 img.save('clouds.jpg',quality=94)
 # Shadow footprint at valley floor in east/north coordinates.
 y,x=np.mgrid[1200:-1200:-2,-1200:1200:2]
 X=x+2270*.64/.864;Y=y-2270*.55/.864
 sun=cv2.remap(s,((X/16000+.5)*w/2).astype('f'),((.5-Y/16000)*w/2).astype('f'),cv2.INTER_LINEAR)
 img=Image.fromarray((sun*220).astype('uint8')).convert('RGB')
 d=ImageDraw.Draw(img)
 for name,xx,yy in [('Yard',85,233),('Train',128,553),('River',0,100),('South',100,-98),('Brekke',-336,191)]:
    k=round((1200+xx)/2);l=round((1200-yy)/2)
    d.ellipse((k-7,l-7,k+7,l+7),fill='orange',outline='black',width=2)
    d.text((k+10,l-5),name+' %.2f'%sun[l,k],fill='white',stroke_width=1,stroke_fill='black')
 img.resize((720,720)).save('solar.jpg',quality=94)
print('sky',im.mean(axis=(0,1)),'transmittance',s.mean())

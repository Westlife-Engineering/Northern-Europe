"""Decode Kartverket via Mapterhorn, project local X north and Y west."""
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates, gaussian_filter
import math
from pathlib import Path
DEM_ROOT=Path("refs/foss")
factor=math.cos(math.radians(60.4278))
s=2*math.pi*6378137/32768
X0=8495505
Y0=807230
Z0=462
def decode(z,xx,yy):
 r,g,b=np.asarray(Image.open(DEM_ROOT/f'{z}-{xx}-{yy}.webp'),np.float32).transpose(2,0,1)[:3]
 return r*256+g+b/256-32768
def grid(z,xl,yl):
 return np.block([[decode(z,x,y) for x in xl] for y in yl])
class Surface:
 def __init__(self,z=15,soft=0.):
  xl,yl=([17043,17044],[9437]) if z==15 else (range(8520,8523),range(4717,4720))
  self.data=grid(z,xl,yl)
  self.s=s*2**(15-z)
  self.u0,self.v0=[(2**(z-1)+m/self.s-l)*512-.5 for m,l in [(Y0,xl[0]),(-X0,yl[0])]]
  if soft:self.data=gaussian_filter(self.data,soft)
 def pixel(self,x,y):
  k=512/(self.s*factor)
  return self.u0-y*k,self.v0-x*k
 def __call__(self,x,y):
  u,v=self.pixel(x,y)
  return map_coordinates(self.data,[v,u],order=1,mode='nearest')-Z0
if __name__=='__main__':
 r=Surface()
 for x,y in [(25,-103),(-49,-20),(-9,1),(122,-14),(11,-1),(0,300)]:
  print(x,y,r(np.array([x]),np.array([y])))
 xx,yy=np.meshgrid(np.arange(-160,180,.25),np.arange(-175,225,.25))
 h=r(xx,yy)
 a,b=np.gradient(h);l=1/np.sqrt(a*a+b*b+.25);lum=((b-a)*.5+.4)*l
 d=(h+10)/250
 rgb=np.stack([d*.7,d,.5-d*.15],2)
 color=((.55+.45*lum[...,None])*(.35+rgb*.65))*(1-.4*(h%10<.4)[...,None])
 im=Image.fromarray((np.clip(color[::-1],0,1)*255).astype('uint8'))
 dr=ImageDraw.Draw(im)
 for x in range(-150,180,10):
  for y in range(-170,225,10):
   i,j=(x+160)*4,(225-y)*4
   if not x%50 and not y%50:dr.text((i,j),f"{x},{y}",'yellow')
   else:dr.ellipse((i-1,j-1,i+1,j+1),fill='#bbcfee')
 for x,y in [(25,-103),(-49,-20),(-9,1),(122,-14),(11,-1),(0,300)]:
  i,j=(x+160)*4,(225-y)*4
  dr.ellipse((i-4,j-4,i+4,j+4),fill='#fc4000')
 im.save('work/foss/relief.png')

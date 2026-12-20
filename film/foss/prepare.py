"""Bake adaptive terrain geometry and river forms. Execute from tree root with py312."""
from pathlib import Path
import sys, os, math, time
import numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter
from scipy.interpolate import PchipInterpolator
import rasterio,cv2
cv2.setNumThreads(2)
import relief,bjoreio,strata
from shape import UPPER,LOWER,section,ramp,clamp
from placement import SIDE
root=Path('work/foss')
root.mkdir(exist_ok=True,parents=True)
rng=np.random.default_rng(31714)
tex=rng.standard_normal((92,92,92),dtype='f')
def n(x,y,z):
 return map_coordinates(tex,[x,y,z],order=1,mode='grid-wrap')
def dump(name,values):
 print(time.strftime('%T'),name,{k:v.shape for k,v in values.items()},flush=True)
 scratch=root/(name+'.bake.npz')
 np.savez(scratch,**values)
 scratch.replace(root/(name+'.npz'))
def wide(x,y):
 with rasterio.open('refs/dem60') as src:
  data=src.read(1).astype('f')
  col,row=~src.transform*(relief.Y0/111319.4908-y/(111319.4908*relief.factor),np.degrees(np.arctan(np.sinh(relief.X0/6378137)))+x/111319.4908)
  return map_coordinates(data,[row-.5,col-.5],order=1,mode='nearest')-relief.Z0

def stretch(arr):
 return np.concatenate([np.arange(a,b,s) for (a,s),(b,t) in zip(arr,arr[1:])]).astype('f')
def profile(t,route):
 track=PchipInterpolator(route[:,0],route[:,1:],axis=0)
 return tuple(track(np.clip(t,route[0,0],route[-1,0])).astype('f').transpose(2,0,1))
def geom(x,y):
 xn,yn=x.copy(),y.copy()
 z=wide(x,y)
 for k in [14,15]:
  dem=relief.Surface(k,.42 if k==15 else .38)
  u,v=dem.pixel(x,y); h,w=dem.data.shape
  m=np.minimum.reduce([u,v,w-1-u,h-1-v])
  ok=m>0
  z[ok]+=ramp(1,30,m[ok])*(dem(x[ok],y[ok])-z[ok])
 p=clamp((400-np.hypot(x,y))/200)
 # DTM smears water, steeply sloping ledges and submerged rock. Cut the spillway,
 # continue the two valley banks into the bed and sculpt the impact pool.
 cy,h,w,_=profile(x,UPPER)
 u=(y-cy)/w
 slope=clamp((x+38)/38)
 he=h-1.55-slope*100-1.45*np.maximum(0,x+38)**1.1
 fac=ramp(-618,-597,x)*ramp(-4,-18,x)*ramp(1.75,.79,np.abs(u))
 z+=(he-z)*fac
 # Clear the forward trajectory of the plume. Thus the vertical lip remains rough.
 k=ramp(-39,-33,x)*ramp(17,6,x)*ramp(1.45,.80,np.abs(u))
 z+=k*np.minimum(0,127-165*clamp((x+37)/43)**2-z)
 z,river,sand,meadow=bjoreio.carve(x,y,z,profile,n)
 # Cut and buttress the ledges for the side cascade.
 route=np.array(SIDE['path'][::-1])
 ax=route[:,0]
 sy=np.interp(x,ax,route[:,1]).astype('f')
 sh=np.interp(x,ax,route[:,2]).astype('f')
 q=np.abs(y-sy)
 support=ramp(34,43,x)*ramp(116,101,x)*ramp(15,3.,q)
 support+=ramp(125,131,x)*ramp(152,137,x)*ramp(9,1.2,q)
 shelf=sh-1.45+(q-1.3)*.44
 shelf-=ramp(53,64,x)*ramp(79,64,x)*8
 shelf-=ramp(100,117,x)*ramp(132,116,x)*23
 z+=(shelf-z)*support
 ok=ramp(26,40,x)*ramp(132,129,x)*ramp(9,2,q)
 z+=np.minimum(0,shelf-z)*ok
 # Firm back of viewing platform
 z+=ramp(35,8,np.hypot(x-18,y+113))*ramp(-96,-106,y)*(239.6-z)
 # Anisotropic ridges, warped fault planes and ledges in object space.
 zx,zy=np.gradient(z,yn[:,0],xn[0]); steep=1-1/np.sqrt(zx*zx+zy*zy+1)
 steep=gaussian_filter(steep,1.2)
 r=ramp(.04,.70,steep)
 rugged=(.22+.78*river)*(.21+.79*r)*(1-.87*np.maximum(support,ok))
 # Project lithic disturbances along local surface normals
 a=x-.34*y+.16*z
 b=y+.37*x+.058*z
 c=z-.08*x+.17*y
 w=n(.036*a,.064*b,.022*c)
 v=n(.14*a,.16*b,.053*c)
 g=1.52*w+.36*v
 s=n((a+.65*g)/6.8,(b+.43*g)/10.2,(c+g)/17)
 joint=.6*np.tanh(5*s)+.25*s-.35*np.maximum(0,1-np.abs(s)*7)
 f=n((a+.19*g)*.68,(b+.2*g)*.56,c*.21)
 fl=n((a+.19*g)*.84,(b+.2*g)*.52,c*.86)
 bed=np.tanh(3.5*n(.11*a,.12*b,(c+g)*.33))
 def scanned(name,u,v):
  im=cv2.imread('refs/foss/'+name+'_disp_2k.png',-1)
  if im.ndim==3:im=im[:,:,0]
  im=im.astype('f')/65535.
  im=(im-im.mean())/im.std()
  return map_coordinates(im,[-v*2048,u*2048],order=1,mode='grid-wrap')
 scan=scanned('aerial_rocks_02',(b-.5*a)/37,(c+.31*a)/52)
 band=scanned('marble_cliff_06',(b+1.25*a)/17,(c+.34*b)/15)
 delta=rugged*(1.25*g+2.2*joint+.43*f+.36*fl+.59*bed+1.18*scan+.34*band)
 # Preserve physical roughness at the shoreline and high broken slopes.
 scale=np.sqrt(zx*zx+zy*zy+1)
 dx=gaussian_filter(zy/scale,1.6)
 dy=gaussian_filter(zx/scale,1.6)
 x,y,z,fissure=strata.reshape(x,y,z,steep,river,rugged,dx,dy,delta,scale,n)
 z+=.115*fl*river*(1-ramp(250,600,np.hypot(x,y)))
 return x,y,z,steep,river,sand,meadow,fissure
def grid():
 xs=stretch([(-7400,60),(-2400,23),(-960,7),(-400,3.8),(-185,1.6),(-94,.5),(-58,.30),(48,.45),(142,1.2),(265,3),(550,6),(1050,14),(2300,44),(7000,0)])
 ys=stretch([(-4200,45),(-900,16),(-335,5),(-160,1.2),(-110,.54),(-48,.32),(62,.56),(173,1.2),(320,2.2),(650,3.8),(1250,6),(1720,14),(3100,35),(9200,0)])
 print(len(xs),len(ys),flush=True)
 x,y=np.meshgrid(xs,ys)
 xx,yy,z,steep,river,sand,meadow,fissure=geom(x,y)
 dump('terrain',dict(co=np.stack([xx,yy,z],2),xs=xs,ys=ys,steep=steep,river=river,sand=sand,meadow=meadow,fissure=fissure))
def water():
 for name,route in [('inlet',UPPER),('river',LOWER)]:
  up=name=='inlet'
  t=stretch([(-613,.79),(-277,.44),(-215,.24),(-100,.15),(-43,0)]) if up else stretch([(-10,.23),(202,.44),(600,.88),(1050,1.2),(1670,0)])
  u=np.linspace(-1.84,1.84,126 if up else 146,dtype='f')
  u,t=np.meshgrid(u,t)
  center,z,w,foam=profile(t,route)
  d=w*u
  rate=1.5 if up else 1.
  h=n(t*.47,d*.28,d*0+20)*.10+n(t*1.35,d*.73,d*0+25)*.098+n(t*2.8,d*1.4,d*0+4)*.05
  z+=rate*(.21+foam*1.18)*h
  if up:
   # local projection into oblique plane normal to the lip seam
   v=ramp(-69,-50,t)
   x,y=t-d*.33*v,center+d*(1-.056*v)
   z-=v*(.99+5*ramp(-53,-44,t))
   z-=ramp(-596,-613,t)*4.0

   dump(name,dict(co=np.stack([x,y,z],2),channel=np.stack([t,d,foam],2),edge=u))
  else:
   x,y=center+d,t
   z,channel,swell=bjoreio.riffles(t,x,d,z,w,u,foam,n)
   dump(name,dict(co=np.stack([x,y,z],2),channel=channel,swell=swell,edge=u))
if __name__=='__main__':
 grid()
 water()

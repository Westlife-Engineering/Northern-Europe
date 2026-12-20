"""Road 7, the side approach, lookout paths and the bridge over the cut."""
import numpy as np
from pathlib import Path
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d,map_coordinates
from scipy.spatial import cKDTree
from prepare import root,dump,ramp,n

RV7=[(-633,-221),(-602,-145),(-581,-43),(-565,49),(-542,114),(-493,160),
     (-403,193),(-319,225),(-269,252),(-223,290),(-181,342),(-139,368),(-91,393),
     (-67,420),(-68,449),(-105,491),(-140,535),(-171,557),(-218,564)]
SPUR=[(-220,292),(-191,296),(-175,281),(-166,259),(-181,254),(-209,272),(-225,289)]
OLD=[(-213,280),(-241,232),(-258,180),(-271,143),(-298,127),(-323,85),(-338,55),(-347,29),(-353,9),(-381,5),(-405,-18),(-460,-35),(-522,-29),(-581,-43)]
LOOK=[(-170,263),(-133,246),(-120,215),(-117,194),(-108,179),(-105,161),(-91,145),(-86,125),(-71,108),(-55,98)]
TRAIL=[(-54,97),(-66,85),(-74,74),(-76,59),(-86,47),(-90,34)]
def path(points,step=.72):
 p=np.array(points)
 length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
 return CubicSpline(length,p)(np.linspace(0,length[-1],int(length[-1]/step)+1))
def lines():
 for name,xy,w in [('Rv7',RV7,4.1),('parking',SPUR,7.5),('turnoff',OLD,2.95),('lookout',LOOK,1.55),('trail',TRAIL,1.4)]:
  yield name,path(xy),w

def generate():
 data=np.load(root/'terrain.npz')
 co=data['co'];xs=data['xs'];ys=data['ys']
 x,y,z=co.transpose(2,0,1)
 fields={k:data[k] for k in ('steep','river','sand','meadow','fissure')}
 ribbons={}
 for name,p,w in lines():
  ij=[np.interp(p[:,1],ys,np.arange(len(ys))),np.interp(p[:,0],xs,np.arange(len(xs)))]
  h=gaussian_filter1d(map_coordinates(z,ij,order=1),11)+.045
  bridge=np.zeros(len(p),'f')
  py=p[:,1]
  if name=='Rv7':
   # The main road carries straight over a multi-span concrete girder.
   h+=(201.39-h)*ramp(39,87,py)*ramp(166,135,py)*ramp(-468,-512,p[:,0])
   bridge=ramp(69,78,py)*ramp(145,136,py)*ramp(-469,-504,p[:,0])
  if name=='turnoff':
   # Older stone arch at the narrow crossing.
   h+=(194.99-h)*ramp(133,81,py)*ramp(-516,-395,p[:,0])
   bridge=ramp(13,20,py)*ramp(66,55,py)
  if name=='lookout':
   h[-28:]=np.linspace(h[-28],193.25,28)
  if name=='trail':
   h[:27]=np.linspace(193.25,h[27],27)
   h[-20:]=np.linspace(h[-20],190.86,20)
  ribbon=np.c_[p,h]
  ribbons[name]=ribbon
  a,b=p.min(0)-w-16;c,d=p.max(0)+w+16
  idx=(x>a)&(y>b)&(x<c)&(y<d)
  dist,index=cKDTree(p).query(np.c_[x[idx],y[idx]])
  k=ramp(2*w+4,w+.9,dist)*(1-bridge[index])
  z[idx]+=k*(h[index]-.10-z[idx])
  fields['steep'][idx]*=1-k
 # Widened turnout beside the older road. Resolve the edges of both car parks
 # with the local DEM before sampling the bases of the nearby houses.
 surfaces=[((-193.,276.,186.1),-.825,24.,14.),((-351.,141.,196.2),-.81,42.,18.)]
 pads=[]
 for (px,py,h),angle,a,b in surfaces:
  idx=(np.abs(x-px)<85)&(np.abs(y-py)<85)
  dx=x[idx]-px
  dy=y[idx]-py
  u=np.cos(angle);v=np.sin(angle)
  axis=np.array([u,v,-.045*u+.018*v])
  cross=np.array([-v,u,.045*v+.018*u])
  if px<-300:
   axis[-1]=-.010
   cross[-1]=.012
  dx,dy=dx*u+dy*v,-dx*v+dy*u
  r=np.hypot(np.maximum(0.,np.abs(dx)-a+3),np.maximum(0.,np.abs(dy)-b+3))
  k=ramp(7.,3.6,r)
  z[idx]+=k*(h+axis[-1]*dx+cross[-1]*dy-.11-z[idx])
  pads.append(np.array([[px,py,h],axis*a,cross*b]))
 ribbons['pads']=np.array(pads)
 spots=np.array([(-537,258),(-553,248),(-478,282),(-585,140),(-543,287),(-527,271),(-300,163),(-331,163),(-615,270),(-630,289),(-607,321),(-471,422),(-452,405),(-491,356),(-563,345),(-679,297),(-760,334),(-647,501),(-842,453),(-806,483),(-823,514)])
 ij=[np.interp(spots[:,1],ys,np.arange(len(ys))),np.interp(spots[:,0],xs,np.arange(len(xs)))]
 ribbons['huts']=np.c_[spots,map_coordinates(z,ij,order=1)]
 # Cut back the DTM at the launch of the step bridge
 # and sculpt the shelf next to the hotel platform.
 from ledge import buttress
 buttress(xs,ys,co,fields)
 ribbons['stair']=np.array([[-107.,-55.,217.6],[-90.,34.,190.86]])
 for a,b,h in ribbons['stair']:
  ii=(np.abs(x-a)<8)&(np.abs(y-b)<8)
  q=ramp(7.8,2.9,np.hypot(x[ii]-a,y[ii]-b))
  z[ii]+=q*(h-.15-z[ii])
 dump('routes',ribbons)
 dump('cut',dict(co=co,xs=xs,ys=ys,**fields))
def mask(x,y):
 ok=np.ones(x.shape,bool)
 for name,p,w in lines():
  a,b=p.min(0)-w-14;c,d=p.max(0)+w+14
  i=(x>a)&(y>b)&(x<c)&(y<d)
  dist,_=cKDTree(p).query(np.c_[x[i],y[i]])
  ok[i]&=dist>w+(5.2 if name=='Rv7' else 1.65)
 ok&=np.hypot((x+192.)*.82,y-276.)>37.
 ok&=np.hypot((x+351.)*.84,y-141.)>49.
 return ok
if __name__=='__main__':generate()

"""Terrain survey by lens rays through the chosen shot, local QA only."""
from math import sin,cos,pi,radians
from placement import CAMERA
from scipy.spatial import cKDTree
from pathlib import Path
import numpy as np
root=Path('work/foss')
def lens(f):
 if f<=174:
  u=(f-1)/173
  q=.5-.5*cos(pi*u)
  v=min(1.,u/.84)
  t=1-(1-v)**(1.26+.78*v)
  step=t*2*pi*10.5
  amp=1.-min(1.,max(0.,(t-.80)/.2))
  x,y,z=CAMERA
  loc=(x-1.94*(1-t)+.35*t*(1.-t)+.027*sin(step/2)*amp,y-10.27*(1-t),z+.071-.201*q+.022*amp*sin(step))
  return loc,-60.4+59.4*q+.16*sin(.5*step)*amp,-4.5-37.5*q*q+.084*sin(step)*amp,19.8-1.55*q
 if f<=348:
  t=.5-.5*cos(pi*(f-175)/173)
  return CAMERA,-26+19*t,-40-21*t,49.
 t=.5-.5*cos(pi*(f-349)/179)
 q=.5-.5*cos(pi*min(1.,(f-349)/179/.488))
 return CAMERA,10.71+3.06*q,-47.39+37.59*t,25.2-9.96*q
def project(co,f=437):
 loc,az,el,mm=lens(f)
 a,b=radians(az),radians(el)
 aim=np.array([sin(a)*cos(b),cos(a)*cos(b),sin(b)])
 right=np.array([cos(a),-sin(a),0])
 down=np.cross(aim,right)
 delta=co-loc
 z=delta@aim
 uv=(delta@np.stack([right,down*16./9.]).T)/(z[:,None]*36./mm)+.5
 return uv,z
def front(co,f,width=344):
 uv,z=project(co,f)
 h=round(width*9/16)
 keep=(z>0.)&np.all((uv>=0.)&(uv<1.),1)
 i,j=(uv[keep]*[width,h]).astype('i').T
 idx=i+j*width
 d=np.full(h*width,np.inf)
 np.minimum.at(d,idx,z[keep])
 choose=np.flatnonzero(keep)[z[keep]<=d[idx]]
 return co[choose],uv[choose]
def table(x,y,f=437,src='cut'):
 co=np.load(root/(src+'.npz'))['co'].reshape(-1,3)
 co,uv=front(co,f)
 xt,yt=np.meshgrid(x,y)
 dist,idx=cKDTree(uv).query(np.stack([xt,yt],2))
 print('Lens',f,'x%',' '.join('%13.1f'%(u*100) for u in x))
 for j,h in enumerate(y):
  print('%3.0f'%(h*100.),' '.join(('%4.0f %3.0f %3.0f'%tuple(co[i]) if d<.018 else '       .    ') for i,d in zip(idx[j],dist[j])))
if __name__=='__main__':
 table(np.arange(.60,.99,.07),np.arange(.06,.99,.081),437)
 table(np.arange(.05,.59,.07),np.arange(.06,.99,.081),437)
 table(np.arange(.15,.90,.078),np.arange(.075,.94,.081),388)

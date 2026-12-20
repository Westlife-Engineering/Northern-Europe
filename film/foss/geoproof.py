"""False-colour diagnostic of 3-D mineral, fault and vegetation masks."""
from positions import root,project
from pathlib import Path
import cv2
import numpy as np
from scipy.spatial import cKDTree
cv2.setNumThreads(2)
out=root/'granite'
out.mkdir(exist_ok=True)
def field(d):
 co=d['co']
 m=np.ones(co.shape[:2],bool)
 for key in ['window','west_window']:
  if key in d:
   i,j,u,v=d[key]
   m[i+1:j,u+1:v]=False
 packed=np.concatenate([co[m],d['mineral'][m],d['lichen'][m]],1)
 return packed
def raster(pts,f):
 co=pts[:,:3]
 uv,z=project(co,f)
 width,height=768,432
 xy=uv*[width,height]
 k=(z>1.)&np.all((uv>=0.)&(uv<1.),1)
 i,j=xy[k].astype('i').T
 idx=i+j*width
 d=np.full(height*width,np.inf)
 np.minimum.at(d,idx,z[k])
 front=np.flatnonzero(k)[z[k]<=d[idx]]
 cx,cy=np.meshgrid(np.arange(width),np.arange(height))
 dist,i=cKDTree(xy[front]).query(np.stack([cx,cy],2))
 arr=pts[front[i]]
 x,y,z,s,b,t,m,g,r=arr.transpose(2,0,1)
 c=np.zeros((height,width,3))+[61,67,79]
 def mix(a,b,k):
  return a*(1.-k[:,:,None])+b*k[:,:,None]
 c=mix(c,[102,141,164],g)
 c=mix(c,[216,131,88],s)
 c=mix(c,[255,232,207],b)
 c=mix(c,[16,16,23],t)
 c=mix(c,[114,199,71],m)
 c[dist>4.]=0
 cv2.imwrite(str(out/f'{f:04d}-masks.png'),np.clip(c,0.,255.)[:,:,::-1].astype('uint8'))
def check():
 a=np.load(root/'gorge.npz');b=np.load(root/'fault.npz')
 i,j,u,v=a['window']
 aa=a['co'][i:j+1,u:v+1]
 bb=b['co'][::2,::3]
 m=np.zeros(aa.shape[:2],bool);m[0]=True;m[-1]=True;m[:,0]=True;m[:,-1]=True
 print('Perimeter difference metres',np.abs(aa[m]-bb[m]).max())
 assert np.array_equal(aa[m],bb[m])
 w=np.load(root/'jointed.npz')
 i,j,u,v=a['west_window']
 aa=a['co'][i:j+1,u:v+1];bb=w['co'][::2,::3]
 m=np.zeros(aa.shape[:2],bool);m[0]=True;m[-1]=True;m[:,0]=True;m[:,-1]=True
 assert np.array_equal(aa[m],bb[m])
 scenes=np.concatenate([field(a),field(b),field(w)])
 for frame in (175,388,437,475):raster(scenes,frame)
if __name__=='__main__':check()

"""Round-trip flow on a local render and error relative to the physical lens."""
from positions import root,lens,project
import cv2
import numpy as np
from pathlib import Path
import argparse
from math import sin,cos,radians
cv2.setNumThreads(2)

def predict(points,frame,size):
 # Distant structure and stationary-camera shots can be tracked by a ray
 # alone. A feature close to the moving camera also has a parallax term.
 w,h=size
 loc,az,el,mm=lens(frame)
 a,b=radians(az),radians(el)
 forward=np.array([sin(a)*cos(b),cos(a)*cos(b),sin(b)])
 right=np.array([cos(a),-sin(a),0.])
 down=np.cross(forward,right)
 center=np.array([w,h])*.5-.5
 plane=(points-center)*36./(mm*w)
 rays=forward+plane@np.stack([right,down])
 target=np.array(loc)+rays*1.e6
 uv,z=project(target,frame+1)
 return uv*[w,h]-.5

def check(path):
 files=sorted(path.glob('[0-9][0-9][0-9][0-9].png'))
 old=-100
 rows=[]
 for file in files:
  f=int(file.stem)
  im=cv2.imread(str(file),cv2.IMREAD_GRAYSCALE)
  if im is None:raise IOError(file)
  size=960,540
  im=cv2.resize(im,size,interpolation=cv2.INTER_AREA)
  if old+1==f and f not in (175,349):
   points=cv2.goodFeaturesToTrack(prev,1600,.007,7)
   cfg=dict(winSize=(19,19),maxLevel=3)
   advance,ok,err=cv2.calcOpticalFlowPyrLK(prev,im,points,None,**cfg)
   back,inv,_=cv2.calcOpticalFlowPyrLK(im,prev,advance,None,**cfg)
   both=np.all((advance>=4.)&(advance<np.array(size)-4.),axis=2)
   track=both.ravel()&(ok.ravel()!=0)&(inv.ravel()!=0)&(np.linalg.norm(points-back,axis=2).ravel()<.84)
   track&=err.ravel()<16.
   a=points[track,0];b=advance[track,0]
   delta=np.linalg.norm(b-a,axis=1)
   error=np.linalg.norm(predict(a,old,size)-b,axis=1)
   rows.append((f,len(points),len(a),*np.percentile(delta,[50,90,99]),*np.percentile(error,[50,75,90])))
  old=f
  prev=im
 if not rows:return
 rows=np.asarray(rows)
 np.savetxt(root/'compare'/(path.name+'-registered.csv'),rows,delimiter=',',fmt='%.5f',header='frame,found,kept,d50,d90,d99,e50,e75,e90')
 for seq in np.split(rows,np.where(np.diff(rows[:,0])>1.)[0]+1):
  print(path.name,int(seq[0,0]),int(seq[-1,0]),'pairs',len(seq),'kept fraction',round(float(np.mean(seq[:,2]/seq[:,1])),3),'p50 error mean/max',np.round([seq[:,6].mean(),seq[:,6].max()],3),'p99 flow max',round(float(seq[:,5].max()),3))
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('review',nargs='+')
 for key in p.parse_args().review:check(root/key)

"""Frame-to-frame motion and edge registration on a local review sequence."""
import argparse
from pathlib import Path
import cv2,numpy as np
cv2.setNumThreads(2)
p=argparse.ArgumentParser()
p.add_argument('folder')
p.add_argument('--interval',type=int,default=6)
p.add_argument('--offset',type=int,default=0)
args=p.parse_args()
directory=Path('work/foss')/args.folder
out=directory.parent/'compare'
out.mkdir(exist_ok=True)
previous=None
old=-1
records=[];sheet=[]
for j,path in enumerate(sorted(directory.glob('[0-9][0-9][0-9][0-9].png'))):
 index=int(path.stem)
 frame=cv2.imread(str(path))
 if frame.shape[1]>1024:
  frame=cv2.resize(frame,(960,540),interpolation=cv2.INTER_AREA)
 gray=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
 if previous is not None and index==old+1 and index not in (175,349):
  a=cv2.goodFeaturesToTrack(previous,1200,.011,8)
  b,ok,_=cv2.calcOpticalFlowPyrLK(previous,gray,a,None,winSize=(19,19),maxLevel=3)
  delta=(b-a).reshape(-1,2)[ok[:,0]>0]
  d=np.linalg.norm(delta,axis=1)
  med=np.median(delta,axis=0)
  records.append([index,*med,*np.percentile(d,[10,50,90,99])])
 previous=gray
 old=index
 if j%args.interval==args.offset:
  image=cv2.resize(frame,(384,216),interpolation=cv2.INTER_AREA)
  cv2.putText(image,path.stem,(6,20),cv2.FONT_HERSHEY_DUPLEX,.45,(21,24,29),3,cv2.LINE_AA)
  cv2.putText(image,path.stem,(6,20),cv2.FONT_HERSHEY_DUPLEX,.45,(252,252,252),1,cv2.LINE_AA)
  sheet.append(image)
for i in range(0,len(sheet),15):
 images=sheet[i:i+15]
 images+=[np.zeros_like(images[0])]*((-len(images))%3)
 preview=np.concatenate([np.concatenate(images[k:k+3],1) for k in range(0,len(images),3)])
 cv2.imwrite(str(out/(args.folder+f'-sheet{i//15}.jpg')),preview,[cv2.IMWRITE_JPEG_QUALITY,94])
r=np.array(records)
np.savetxt(out/(args.folder+'-motion.csv'),r,fmt='%.4f',delimiter=',',header='frame,dx,dy,p10,p50,p90,p99')
print('distance per frame / px',r[:,3:].mean(0),'maxima',r[:,3:].max(0),'at frames',r[np.argmax(r[:,3:],axis=0),0])

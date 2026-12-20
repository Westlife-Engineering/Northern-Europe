"""Review a local film as projection sheets; measure cuts and regional motion."""
import sys, os
import numpy as np,cv2
from pathlib import Path
from PIL import Image,ImageDraw
import json
cv2.setNumThreads(2)
def screen(video,out,stride=12,ncols=4,nrows=4,w=460,offset=1):
    cap=cv2.VideoCapture(video)
    w0,h0=[int(cap.get(p)) for p in (3,4)]
    h=round(w*h0/w0);fps=cap.get(cv2.CAP_PROP_FPS)
    dst=Path(out)
    dst.mkdir(parents=True,exist_ok=True)
    i=0;prev=None;last=None
    metrics=[]
    while True:
        ret,im=cap.read()
        if not ret:break
        t=offset+i;l=(i//stride)%(ncols*nrows)
        x=w*(l%ncols);y=h*(l//ncols)
        sm=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA)
        if i%stride==0:
            if l==0:
                canvas=Image.new('RGB',(ncols*w,nrows*h),(19,20,21));draw=ImageDraw.Draw(canvas)
                start=t
            canvas.paste(Image.fromarray(sm[:,:,::-1]),(x,y))
            draw.text((x+4,y+h-18),f'{(t-1)/fps:05.2f}  {t:04}',fill='white',stroke_fill='black',stroke_width=1)
            if l==ncols*nrows-1:
                canvas.save(dst/f'{start:04}.jpg',quality=93)
                canvas=None
        gray=cv2.cvtColor(sm,cv2.COLOR_BGR2GRAY)
        vals=[t,float(gray.mean()),float(np.mean(gray<6)),float(np.mean(gray>249))]
        if prev is not None:
            diff=cv2.absdiff(gray,prev)
            vals+=[float(diff.mean()),float(np.mean(diff>25))]
            flow=cv2.calcOpticalFlowFarneback(prev,gray,None,.5,3,17,3,5,1.21,0)
            a=np.linalg.norm(flow,axis=2)
            vals+=list(map(float,np.percentile(a,[10,50,90,99])))
            vals+=list(map(float,np.mean(flow.reshape(-1,2),axis=0)))
        else:vals+=[0]*8
        metrics.append(vals)
        prev=gray;i+=1
    if canvas:canvas.save(dst/f'{start:04}.jpg',quality=93)
    np.savetxt(dst/'metrics.csv',metrics,fmt='%.6g',delimiter=',',header='frame,gray,black,white,diff,changed,p10,p50,p90,p99,mean_dx,mean_dy')
    a=np.array(metrics)
    print(i,'frames',w0,h0,'at',fps,'fps; top change frames')
    print(np.round(a[np.argsort(-a[:,4])[:5]][:,[0,1,4,7,8,9,10,11]],2))
    print('no change',a[1:][a[1:,4]<.015,0][:12])
    cap.release()
if __name__=='__main__':screen(*sys.argv[1:3],*map(int,sys.argv[3:]))

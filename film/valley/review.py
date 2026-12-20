"""Local-only frame-by-frame review. Uses rendered footage plus local reference sheets."""
from pathlib import Path
import sys
import cv2 as c
import numpy as np
from . import ROOT,W
c.setNumThreads(2)
dest=W/'west'
dest.mkdir(exist_ok=True)
def sheet(frames,ids,name,size=(340,191),cols=4):
    w,h=size
    out=np.zeros((((len(ids)+cols-1)//cols)*h,cols*w,3),dtype=np.uint8)
    for idx,mark in enumerate(ids):
        frame=frames[mark]
        sh,sw=frame.shape[:2];s=min(w/sw,h/sh)
        frame=c.resize(frame,(round(sw*s),round(sh*s)),interpolation=c.INTER_AREA)
        x=idx%cols*w;y=idx//cols*h
        out[y:y+frame.shape[0],x:x+frame.shape[1]]=frame
        for thick,col in ((3,(0,0,0)),(1,(45,243,255))):
            c.putText(out,str(mark),(x+5,y+16),c.FONT_HERSHEY_SIMPLEX,.47,col,thick)
    c.imwrite(str(dest/(name+'.jpg')),out,[c.IMWRITE_JPEG_QUALITY,95])
def references():
    refs={i:c.imread(str(ROOT/'work/falls/compare/hlg'/f'p{i}.jpg')) for i in range(20,46)}
    sheet(refs,list(range(20,46,2))+[45],'original',(233,368),5)
    pics={p.stem:c.imread(str(p)) for p in sorted((ROOT/'refs/img').glob('*.jpg')) if p.stem.split('-')[0] in ('platform','scenic','double','commons','bridge','trail')}
    sheet(pics,list(pics),'locations',(214,144),6)
    for v in ['v13']:
        imgs={int(p.stem):c.imread(str(p)) for p in sorted((ROOT/'work/falls'/v).glob('*.png'))}
        sheet(imgs,list(imgs),v,(432,243),3)
if __name__=='__main__':
    if 'ref' in sys.argv:references()
    else:
        movie=ROOT/'work/cuts/west-v10.mp4'
        cap=c.VideoCapture(str(movie),c.CAP_FFMPEG,[c.CAP_PROP_N_THREADS,2])
        print('fps',cap.get(c.CAP_PROP_FPS))
        frames={};i=0
        while True:
            ok,im=cap.read()
            if not ok:break
            i+=1;frames[i]=im
        print(i,frames[1].shape)
        assert len(frames)==528
        arr=np.asarray(list(frames.values()))
        np.save(dest/'decoded.npy',arr)
        sheet(frames,list(range(1,529,24))+[528],'take',(320,180))
        for k in range(11):sheet(frames,list(range(1+48*k,49+48*k)),f'strip{k}',(192,108),6)
        gray=np.asarray([c.cvtColor(x,c.COLOR_BGR2GRAY) for x in arr])
        np.save(dest/'gray.npy',gray)
        metrics=[]
        for i,(x,y) in enumerate(zip(gray,gray[1:])):
            d=c.absdiff(x,y)
            gray1=c.resize(x,(384,216),interpolation=c.INTER_AREA)
            gray2=c.resize(y,(384,216),interpolation=c.INTER_AREA)
            flow=c.calcOpticalFlowFarneback(gray1,gray2,None,.5,4,15,4,5,1.2,0)*3
            metric=np.sqrt(np.sum(flow**2,axis=2))
            metrics.append([i+2,d.mean(),np.mean(d>25),np.median(metric),np.percentile(metric,95),*np.median(flow,axis=(0,1))])
        m=np.array(metrics)
        np.savetxt(dest/'motion.txt',m,fmt='%.3f',header='frame, difference, changed >25, optic median, p95, optic dx, optic dy')
        for k in [1,3,4]:
            print('top frames',k,m[m[:,k].argsort()[-9:]][:,[0,k]].round(2).tolist())

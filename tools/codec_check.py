"""Measure periodic detail loss over 3 moving excerpts of 48 frames each.

Read native luma with no gamma, 8/10-bit or RGB colour conversion. The
reference is the graded ProRes, filtered as in the encoder before quantization.
"""
from pathlib import Path
import numpy as np,cv2,sys
cv2.setNumThreads(2)
d=Path('work/finish/codec')
mode=sys.argv[1];w,ty,white=(1920,'u1',219) if mode=='avc' else (3840,'<u2',876)
h=w*9//16
def energy(g):
    return cv2.mean(cv2.absdiff(g,cv2.GaussianBlur(g,(7,7),1.16)))[0]
def check(codec):
    f=d/(codec+'.mp4');size=f.stat().st_size*8/6e6
    print(codec,'Mbit/s',round(size,2))
    with open(d/'reference.y','rb') as ref,open(d/(codec+'.y'),'rb') as dst:
        scores=[]
        for frame in range(144):
            a=np.fromfile(ref,ty,w*h).reshape(h,w).astype('f')
            b=np.fromfile(dst,ty,w*h).reshape(h,w).astype('f')
            ma=energy(a);mb=energy(b)
            err=cv2.norm(a,b,cv2.NORM_L2SQR)/(w*h*white*white)
            scores.append([frame,10*np.log10(1./max(1e-12,err)),ma,mb,100*(mb/ma-1.)])
        assert ref.read(1)==b'' and dst.read(1)==b''
    a=np.array(scores)
    np.savetxt(d/(codec+'-luma.csv'),a,delimiter=',',fmt='%.6f',header='frame,psnr,reference,encoded,differencePct')
    for i,shot in enumerate(('gorge','water','railway')):
        s=a[48*i+4:48*i+44]
        y=s[:,-1]
        period4=y.reshape(-1,4).mean(0)
        print(' ',shot,'PSNR',round(s[:,1].mean(),2),'Δ detail',round(y.mean(),3),'sd',round(y.std(),3),
              'period 4',np.round(period4,2),'p-p',round(np.ptp(period4),3))
for take in [mode,mode+'-B']:check(take)

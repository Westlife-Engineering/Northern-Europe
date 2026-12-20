"""Image-space screening for the cuts and the direction of whitewater in the west study."""
import cv2 as c
import numpy as np
from .review import dest,sheet
c.setNumThreads(2)
x=np.load(dest/'gray.npy',mmap_mode='r')
z=np.load(dest/'decoded.npy',mmap_mode='r')
def optic(first,last,areas,anchor):
    print('Frames',first,last)
    fields=[]
    for i in range(first-1,last-1):
        src,dst=x[i],x[i+1]
        fields.append(c.calcOpticalFlowFarneback(src,dst,None,.5,5,21,5,7,1.5,0))
    field=np.array(fields)
    def patch(zone):
        a,b,w,h=zone
        return field[:,b:b+h,a:a+w]
    adjust=np.median(patch(anchor),axis=(1,2))
    print('camera drift',adjust.mean(axis=0).round(2))
    for name,zone in areas.items():
        v=patch(zone)-adjust[:,None,None,:]
        mean=np.mean(v,axis=(1,2))
        print(name,'mean xy',np.mean(mean,axis=0).round(2),'stdev',np.std(mean,axis=0).round(2),'fraction dx>1 dy>1',np.mean(v>1,axis=(0,1,2)).round(2),'p90',np.percentile(v,90,axis=(0,1,2)).round(2))
def cropseq(first,step,n,zone,name,width=228,cols=4):
    a,b,w,h=zone
    imgs={i:z[i-1,b:b+h,a:a+w] for i in range(first,first+n*step,step)}
    sheet(imgs,list(imgs.keys()),name,(width,int(width*h/w)),cols)
if __name__=='__main__':
    optic(175,186,{'feed':(3,198,102,48),'lip':(479,293,81,66),'jet':(678,492,104,139),'pool':(1093,277,46,107)},(771,93,190,244))
    optic(336,348,{'fall':(394,38,92,90),'atfoot':(532,193,68,84),'mist':(682,51,112,127),'impact':(603,327,121,90),'stream':(1000,345,64,42)},(127,184,195,242))
    optic(349,361,{'plume':(498,502,64,60),'main':(316,359,78,55),'bend':(478,181,39,41),'rock':(826,210,110,84)},(206,110,163,174))
    cropseq(175,1,12,(124,150,468,212),'lipgrid',315)
    cropseq(337,1,12,(526,300,326,236),'footgrid',281)
    cropseq(165,1,16,(0,0,1152,648),'cutgrid1',302)
    cropseq(340,1,16,(0,0,1152,648),'cutgrid2',302)
    cropseq(103,1,16,(0,0,1152,648),'railgrid',302)

"""Assemble the two vehicles, their shadows and the kerbs on the moving walk.
Entirely native crops of the same scene on the same exposure, before timing.
"""
import argparse, csv, os, time
from pathlib import Path
import cv2, numpy as np
cv2.setNumThreads(1)
def rects(path):
    with path.open() as f:
        d={int(row[0]):tuple(map(int,row[1:5])) for row in list(csv.reader(f))[1:] if int(row[3])}
    assert sorted(d)==list(range(721,764))
    return d
def composite(src,patch,out,f,core,exposure):
    frame=cv2.imread(str(src),-1)
    v=cv2.imread(str(patch),-1)
    x,y,r,b=exposure
    assert frame.shape==(2160,3840,3) and frame.dtype==np.uint16
    assert v.shape==(b-y,r-x,3) and v.dtype==np.uint16,(f,v.shape,exposure)
    l,t,u,h=core
    assert l-x>=128 and t-y>=128 and u==r==3840 and b-h>=128,(f,core,exposure)
    dy,dx=np.ogrid[y:b,x:r]
    distance=np.maximum(l-dx,np.maximum(t-dy,dy-h+1))
    # White car and island leave through frame right. The border of the
    # exposure is on common ground, away from both cast and contact shadows.
    weight=(.5+.5*np.cos(np.clip((distance-44.)/76.,0.,1.)*np.pi)).astype('f')
    base=frame[y:b,x:r]
    delta=cv2.absdiff(base,v)
    edge=distance>101
    center=distance<=0
    print(f,'core %.3f'%float(delta[center].mean()/257.),'edge %.3f %.3f'%(delta[edge].mean()/257.,
          np.percentile(delta[edge],99.)/257.),x,y,r,b,flush=True)
    base[:]=np.rint(base.astype('f')+(v.astype('f')-base)*weight[:,:,None]).astype('uint16')
    assert np.array_equal(base[distance<=44],v[distance<=44])
    partial=out.with_suffix('.part.png')
    assert cv2.imwrite(str(partial),frame,[cv2.IMWRITE_PNG_COMPRESSION,1])
    partial.replace(out)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--master',type=Path,default=Path('work/master'))
    parser.add_argument('--new',type=Path,default=Path('work/parking/take2'))
    parser.add_argument('--watch',action='store_true')
    a=parser.parse_args()
    assert Path.cwd() in a.master.resolve().parents
    d=Path('work/parking')
    box=rects(d/'v2-extra.csv')
    ext=rects(d/'v2-exposure.csv')
    out=a.master/'walk24'
    out.mkdir(parents=True,exist_ok=True)
    while True:
        absent=[]
        for f in range(721,873):
            name='%04d.png'%f
            src=a.master/'turn23'/name
            patch=a.new/name
            dest=out/name
            if dest.exists():continue
            if not src.is_file() or (f in box and not patch.is_file()):
                absent.append(f)
                continue
            if f in box:composite(src,patch,dest,f,box[f],ext[f])
            else:os.link(src,dest)
        if not absent:break
        if not a.watch:raise FileNotFoundError(absent)
        time.sleep(9.)
    print('Ready',out,721,872,flush=True)
if __name__=='__main__':main()

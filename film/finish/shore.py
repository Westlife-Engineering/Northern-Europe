"""A second Cycles exposure through the identical camera, for the upper Bjoreio.
Run inside Blender with tools/frames.sh. No plate adjustments or resampling.
Outside Blender, assemble 16-bit negatives before any grade or optical effects.
"""
from pathlib import Path
import os, sys, csv, runpy, math, struct, argparse, time
root = Path(__file__).resolve().parents[2]
data = root/'work'
W,H = 3840,2160

def windows(version,lo,hi,area='seam'):
    with (data/area/(version+'-all.csv')).open() as f:
        rows = {int(row[0]):tuple(map(int,row[1:5])) for row in list(csv.reader(f))[1:]}
    if area=='fell':
        for f in range(175,529):rows.setdefault(f,(0,0,0,0))
    return {f:rows[f] for f in range(lo,hi+1) if rows[f][2]}

def rect(boxes):
    # Use exactly representable integer pixel boundaries. A slightly bigger
    # border gives the denoiser and scattering paths unchanged surroundings.
    l,t,r,b=zip(*boxes)
    def safe(v,d,side,flip=False):
        q = min(d,max(0,int((math.floor if side<0 else math.ceil)((v+side*144)/16))*16))
        def flt(x):return struct.unpack('f',struct.pack('f',x))[0]
        while 0<q<d:
            a=(1.-q/d) if flip else q/d
            k=d-q if flip else q
            if flt(a)*d>=k and flt(flt(a)*d)==k: break
            q+=16*side
        return q
    return safe(min(l),W,-1),safe(min(t),H,-1,True),safe(max(r),W,1),safe(max(b),H,1,True)

def expose():
    for name in ('DIAG','SEAM_LOCAL','SEAM_CPU','FOSS_BANKS','FELL_CPU','CHUTE_CPU','CHUTE_RAYS'):
        assert not os.getenv(name),name
    assert os.environ['FOSS_GPU_DENOISE']=='1'
    arg=lambda name:sys.argv[sys.argv.index('--'+name)+1]
    a,b=int(arg('start')),int(arg('end'))
    assert int(arg('width'))==W and int(arg('samples'))==28 and float(arg('shutter'))==.245
    area=os.getenv('SPLASH','seam')
    assert area in ['seam','chute','fell']
    version=os.environ[area.upper()]
    boxes=windows(version,a,b,area)
    assert len(boxes)==b-a+1
    region=rect(boxes.values())
    out=Path(arg('out')).resolve()
    assert root in out.parents
    for f in boxes:
        (out/'logs'/('%04d.crop'%f)).write_text(' '.join(map(str,region))+'\n')
    print('Second exposure',area,version,a,b,region,flush=True)
    sys.argv.extend(['--crop',*map(str,region)])
    runpy.run_path(str(data/area/'driver.py'),run_name='__main__')

def apply_region(a,box,path):
    import cv2,numpy as np
    cv2.setNumThreads(1)
    l,t,r,b=map(int,(path.parent/'logs'/path.with_suffix('.crop').name).read_text().split())
    v=cv2.imread(str(path),-1)
    assert a.shape==(H,W,3) and v.shape==(b-t,r-l,3),(path,a.shape,v.shape,l,t,r,b)
    assert a.dtype==v.dtype==np.uint16
    u=a[t:b,l:r]
    x0,y0,x1,y1=box
    assert l<=max(x0-144,0) and t<=max(y0-144,0) and r>=min(W,x1+144) and b>=min(H,y1+144)
    # 100% second exposure for geometry, spray, and the nearby indirect light.
    # Fade only over background containing the same static and animated meshes.
    y,x=np.ogrid[t:b,l:r]
    d=np.maximum(np.maximum(x0-x,x-x1+1),np.maximum(y0-y,y-y1+1))
    k=.5+.5*np.cos(np.clip((d-48.)/80.,0.,1.)*np.pi)
    edge=(d>=104)&(d<122)
    delta=cv2.absdiff(v,u)
    def metric(sel):
        sample=delta[sel].ravel().astype('f')/257.
        return ' '.join('%.3f'%v for v in [sample.mean(),np.percentile(sample,95),np.percentile(sample,99.9)]) if len(sample) else '-'
    print(path.parent.name,path.stem,l,t,r,b,'core',metric(d<=0),'apron',metric(edge),flush=True)
    u[:]=np.rint(u.astype('f')+(v.astype('f')-u)*k.astype('f')[:,:,None]).astype('uint16')
    assert not np.any(u[d<=48]!=v[d<=48])
    return l,t,r,b
def resolve(patches,source,target):
    import cv2
    cv2.setNumThreads(1)
    a=cv2.imread(str(source),-1)
    rects=[]
    for box,path in patches:
        l,t,r,b=apply_region(a,box,path)
        for x0,y0,x1,y1 in rects:
            # The two branches of the falls have no shared screen pixels.
            assert l>=x1 or t>=y1 or x0>=r or y0>=b
        rects.append((l,t,r,b))
    name=target.with_suffix('.part.png')
    assert cv2.imwrite(str(name),a,[cv2.IMWRITE_PNG_COMPRESSION,1])
    name.replace(target)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('version')
    p.add_argument('lo',type=int)
    p.add_argument('hi',type=int)
    p.add_argument('--blocks',type=int,default=0)
    p.add_argument('--source',type=Path,default=root/'work/master/west2')
    p.add_argument('--insert',type=Path,default=root/'work/master/insert')
    p.add_argument('--dest',type=Path,default=root/'work/master/west3')
    p.add_argument('--chute')
    p.add_argument('--fell')
    p.add_argument('--spray',type=Path,default=root/'work/master/spray')
    p.add_argument('--watch',action='store_true')
    args=p.parse_args()
    lo,hi=args.lo,args.hi
    boxes=windows(args.version,lo,hi)
    chute=windows(args.chute,lo,hi,'chute') if args.chute else {}
    fell=windows(args.fell,lo,hi,'fell') if args.fell else {}
    if args.blocks:
        for f in range(min(boxes),max(boxes)+1,args.blocks):
            z=min(max(boxes),f+args.blocks-1)
            print(f,z,*rect([boxes[i] for i in range(f,z+1)]))
        return
    assert root in args.dest.resolve().parents and args.dest.resolve()!=args.source.resolve()
    args.dest.mkdir(parents=True,exist_ok=True)
    while True:
        pending=[]
        for f in range(lo,hi+1):
            name='%04d.png'%f
            source=args.source/name
            patch=args.insert/name
            dest=args.dest/name
            if dest.exists(): continue
            patches=[]
            if f in boxes:patches.append((boxes[f],patch))
            if f in chute:patches.append((chute[f],args.spray/name))
            if f in fell:patches.append((fell[f],args.dest.parent/'mount'/name))
            if not source.exists() or not all(path.exists() for _,path in patches):
                pending.append(f)
                continue
            if patches:resolve(patches,source,dest)
            else:os.link(source,dest)
        if not pending:break
        if not args.watch:raise FileNotFoundError(pending)
        time.sleep(9.)
    print('Ready',args.dest,lo,hi,flush=True)

if __name__=='__main__':
    if 'bpy' in sys.modules:expose()
    else:main()

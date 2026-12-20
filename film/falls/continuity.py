"""Short, full pixel density QA clips. Tests, never part of the edit."""
from pathlib import Path
import argparse, subprocess
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

cv2.setNumThreads(2)
# Areas in the proof.py cropped frames, not screen coordinates.
DETAILS={
    'lip':(944,185,1544,585),
    'chute':(355,330,955,730),
    'pool':(632,425,1232,825),
    'shelf':(134,638,734,1038),
    'feeder':(110,468,710,868),
    'pair':(822,638,1422,1038),
}


def registration(a,b):
    # RANSAC on dark details removes pure camera rotation from the clip.
    mask=cv2.erode(((a>16)&(a<93)).astype('uint8'),np.ones((4,4),'uint8'))
    pts=cv2.goodFeaturesToTrack(a,850,.008,8,mask=mask)
    if pts is None or len(pts)<10:return None
    q,status,err=cv2.calcOpticalFlowPyrLK(a,b,pts,None,winSize=(21,21),maxLevel=4)
    use=(status[:,0]==1)&(err[:,0]<10)
    if use.sum()<10:return None
    h,inliers=cv2.findHomography(q[use],pts[use],cv2.RANSAC,1.2)
    if h is None or inliers.sum()<10:return None
    return h


def compare_centreline(line,flow,pred,cur,w,h):
    # Keep the native image units. Occluded and very dark portions are omitted.
    ny,nx=pred.shape
    scale=np.array([w/nx,h/ny])
    x,y=np.rint(line[:,:2]/scale).astype('i').T
    good=(pred[y,x]>115)&(cur[y,x]>110)
    if good.sum()<12:return None
    observed=flow[y[good],x[good]]*scale
    predicted=line[good,2:]
    return np.r_[np.median(predicted,axis=0),np.median(observed,axis=0),good.sum()]


def strip_correlation(files,line,target):
    """Resolve thin ribbons where 2D flow locks onto the surrounding rock."""
    if len(files)<4 or len(line)<40:return
    normal=line[:,[3,2]]*[-1.,1.]
    normal/=np.maximum(.05,np.linalg.norm(normal,axis=1)[:,None])
    pts=line[:,:2,None]+normal[:,:,None]*np.arange(-6.,6.1,2.)[None,None,:]
    pts=pts.astype('f')
    samples=[]
    for i,path in enumerate(files):
        img=cv2.imread(str(path),0)
        if not i:reference=img
        else:
            h=registration(reference,img)
            if h is None:return
            img=cv2.warpPerspective(img,h,(img.shape[1],img.shape[0]))
        samples.append(cv2.remap(img,pts[:,0],pts[:,1],cv2.INTER_LINEAR))
    values=np.array(samples,'f')
    use=(values.mean(0)>86)&(values.std(0)>2.)
    signal=values-values.mean(0)
    scores=['lag_steps,correlation']
    for shift in range(-10,11):
        i,j=max(0,-shift),max(0,shift)
        m=len(line)-abs(shift)
        visible=use[i:i+m]&use[j:j+m]
        if visible.sum()<12:continue
        a=signal[:-1,i:i+m][:,visible]
        b=signal[1:,j:j+m][:,visible]
        score=np.mean(a*b)/np.sqrt(max(1.e-12,np.mean(a*a)*np.mean(b*b)))
        scores.append(f'{shift},{score:.5f}')
    if len(scores)>1:
        target.with_suffix('.strip.csv').write_text('\n'.join(scores)+'\n')


def analyze(files,out,lines):
    name=files[0].parent.name
    first=int(files[0].stem)
    n=len(files)
    target=out/f'{name}-{first:04d}'
    key=f'{name}_{files[0].stem}'
    if key in lines:strip_correlation(files,lines[key],target)
    left,top,right,bot=DETAILS[name]
    sheet=Image.new('RGB',(4*378,((n+3)//4)*276),'#0f181a')
    draw=ImageDraw.Draw(sheet)
    old=None
    dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    stats=['frame,aligned_luma_mad,bright_mad,bright_mad_flow_compensated,dx,dy,bright_count']
    projections=['from_frame,projected_dx,projected_dy,observed_dx,observed_dy,points']
    for i,path in enumerate(files):
        with Image.open(path) as im:
            image=im.convert('RGB')
        thumb=image.crop((left,top,right,bot)).resize((372,248),Image.Resampling.LANCZOS)
        x,y=378*(i%4),276*(i//4)
        sheet.paste(thumb,(x,y))
        draw.text((x+8,y+251),path.stem,fill='#d1f1e3',font=ImageFont.load_default(size=16))
        a=np.asarray(image.convert('L'))
        h,w=a.shape
        if old is not None:
            transform=registration(old,a)
            if transform is not None:
                aligned=cv2.warpPerspective(a,transform,(w,h))
                ok=cv2.warpPerspective(np.ones_like(a),transform,(w,h))>0
                diff=cv2.absdiff(old,aligned)
                mad=np.mean(diff[ok])
                # Downscale for tractable optical flow and recover native px.
                dim=(w//2,h//2)
                tiny=lambda x:cv2.resize(x,dim,interpolation=cv2.INTER_AREA)
                pred,cur=tiny(old),tiny(aligned)
                flow=dis.calc(pred,cur,None)
                key=f'{name}_{files[i-1].stem}'
                if key in lines:
                    vector=compare_centreline(lines[key],flow,pred,cur,w,h)
                    if vector is not None:
                        projections.append(files[i-1].stem+','+','.join(f'{v:.3f}' for v in vector))
                x,y=np.meshgrid(np.arange(dim[0],dtype='f'),np.arange(dim[1],dtype='f'))
                moved=cv2.remap(cur,x+flow[:,:,0],y+flow[:,:,1],cv2.INTER_LINEAR,
                                borderMode=cv2.BORDER_REPLICATE)
                bright=(pred>146)&(cur>137)
                bright[:12]=bright[-12:]=False
                bright[:,:12]=bright[:,-12:]=False
                if bright.sum()>70:
                    before=np.mean(cv2.absdiff(pred,cur)[bright])
                    after=np.mean(cv2.absdiff(pred,moved)[bright])
                    dx,dy=2*np.median(flow[bright],axis=0)
                    stats.append(f'{path.stem},{mad:.3f},{before:.3f},{after:.3f},{dx:.3f},{dy:.3f},{bright.sum()}')
        old=a
    sheet.save(target.with_suffix('.jpg'),quality=94)
    target.with_suffix('.csv').write_text('\n'.join(stats)+'\n')
    if len(projections)>1:
        target.with_suffix('.motion.csv').write_text('\n'.join(projections)+'\n')
    subprocess.run(['ffmpeg','-loglevel','error','-threads','1','-framerate','24',
                    '-start_number',str(first),'-i',str(files[0].parent/'%04d.png'),
                    '-filter_threads','1','-vf','crop=trunc(iw/2)*2:trunc(ih/2)*2:0:0',
                    '-frames:v',str(n),'-c:v','libx264','-preset','fast','-crf','13',
                    '-pix_fmt','yuv420p','-threads','3','-y',str(target.with_suffix('.mp4'))],check=True)
    print(name,first,'frames',n,'registered pairs',len(stats)-1,flush=True)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('proof',type=Path)
    parser.add_argument('--only',choices=tuple(DETAILS),nargs='+')
    args=parser.parse_args()
    out=args.proof/'qa'
    out.mkdir(exist_ok=True)
    lines={}
    if (out/'centerline.npz').exists():
        with np.load(out/'centerline.npz') as saved:
            lines=dict(saved)
    for name in args.only or DETAILS:
        seq=sorted((args.proof/name).glob('[0-9][0-9][0-9][0-9].png'))
        ranges=[]
        for file in seq:
            if not ranges or int(file.stem)!=int(ranges[-1][-1].stem)+1:
                ranges.append([])
            ranges[-1].append(file)
        for files in ranges:
            if len(files)>1:analyze(files,out,lines)


if __name__=='__main__':
    main()

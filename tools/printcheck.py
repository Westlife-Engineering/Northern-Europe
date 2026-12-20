"""Verify optical timing, shot selection and local revisions from the decoded master.
Checks all pixels on 18 UHD frames and measures changes inside the affected regions.
The baseline image uses identical print timing and the earlier 3-D geometry.
"""
import argparse,csv,sys,subprocess,json,os
from pathlib import Path
import cv2,numpy as np
cv2.setNumThreads(1)
sys.path.insert(0,str(Path.cwd()))
from film.finish import online,shore
from film.finish.pavement import rects
ap=argparse.ArgumentParser()
ap.add_argument('--folder',type=Path,default=Path('work/finish/release'))
ap.add_argument('--out',type=Path,default=Path('work/review/readback'))
ap.add_argument('--stills',type=Path,default=Path('work/review/print-stills'))
ap.add_argument('--reel',type=int)
ap.add_argument('--baseline',action='store_true')
ap.add_argument('--present',action='store_true')
a=ap.parse_args()
d=a.out;d.mkdir(parents=True,exist_ok=True)
before=d/'before';before.mkdir(exist_ok=True)
regions={'banks':shore.windows('v6',1,528),'highland':shore.windows('v3',1,528,'fell'),
 'branch':shore.windows('v4',1,528,'chute'),'kerb':rects(Path('work/parking/v2-extra.csv'))}
rows=json.load(open('film/finish/print.json'))
frames=[29,106,132,175,342,388,415,528,577,706,721,742,775,795,869,917,997,1129]
movie=a.folder/'Impressions-of-Norway_4K-ProRes.mov'
if a.reel:
    lo,hi,s=next(row for row in rows if row[0]==a.reel)
    frames=[f for f in frames if lo<=f<=hi]
    movie,=list((a.folder/'reels').glob('%04d-*.mov'%lo))
    start=lo
else:start=1
def picture(f):
    # A ProRes frame is a random access point. Seek exactly to its display time.
    t=(f-start)/24.
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-xerror','-threads','2',
         '-ss','%.9f'%t,'-i',str(movie),'-an','-vframes','1','-filter_threads','2',
         '-vf','zscale=matrixin=709:matrix=gbr:rangein=limited:range=full,format=gbrp16le,format=bgr48le',
         '-c:v','rawvideo','-threads','1','-pix_fmt','bgr48le','-f','rawvideo','pipe:1']
    return np.frombuffer(subprocess.check_output(cmd),'<u2').reshape(2160,3840,3)
def gray(x):return cv2.cvtColor(x,cv2.COLOR_BGR2GRAY).astype('f')/257.
checks=[]
for f in frames:
    name='%04d.png'%f
    art=a.stills/name
    rect={k:area[f] for k,area in regions.items() if f in area}
    ref=before/name
    if rect and not ref.exists():
        first=Path('work/master')/('turn23' if f>=721 else 'west2')/name
        if not first.is_file() and a.present:continue
        old=online.resolve(online.source(first,3840),f,7)
        assert cv2.imwrite(str(ref),old,[cv2.IMWRITE_PNG_COMPRESSION,1])
        print('Before',f,flush=True)
    if a.baseline:continue
    if not art.is_file() and a.present:continue
    expected=cv2.imread(str(art),-1)
    assert expected.shape==(2160,3840,3) and expected.dtype==np.uint16
    actual=picture(f)
    diff=gray(actual)-gray(expected)
    e=float(np.mean(np.abs(diff)))
    err=float(np.sqrt(np.mean(diff*diff)))
    result={'frame':f,'luma_mae_255':round(e,4),'luma_rms_255':round(err,4),'rgb_mae_255':round(float(cv2.mean(cv2.absdiff(expected,actual))[0]+cv2.mean(cv2.absdiff(expected,actual))[1]+cv2.mean(cv2.absdiff(expected,actual))[2])/771,4)}
    assert e<2.8 and err<4.5,result
    if rect:
        old=cv2.imread(str(ref),-1)
        for key,(l,t,r,b) in rect.items():
            crop=np.s_[t:b,l:r]
            orig,goal,got=[gray(im[crop]) for im in (old,expected,actual)]
            mask=np.abs(goal-orig)>16.
            n=int(mask.sum())
            if n<32:
                result[key]={'changed_pixels':n}
                continue
            new=float(np.mean(np.abs(got-goal)[mask]))
            prior=float(np.mean(np.abs(got-orig)[mask]))
            result[key]={'changed_pixels':n,'old_error':round(prior,3),'new_error':round(new,3)}
            assert new*3.<prior,(f,key,new,prior)
    print(json.dumps(result),flush=True)
    checks.append(result)
if not a.baseline:
    assert len(checks)==len(frames)
    if not a.reel:
        for key in regions:assert any('old_error' in x.get(key,{}) for x in checks)
    (d/('stills-%04d.json'%start)).write_text(json.dumps(checks,indent=2)+'\n')

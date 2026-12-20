"""Check decoded timing, audio sync, assembly and encoded players against the print.
Run with py312. Subprocesses inherit the project's private TMPDIR and PATH.
"""
import argparse, json, struct, subprocess, hashlib, sys, re
from pathlib import Path
import numpy as np,cv2
from scipy.io import wavfile
from scipy.signal import correlate
cv2.setNumThreads(1)
BASE="Impressions-of-Norway_"
formats={"4K-ProRes.mov":("prores (HQ)","3840x2160","yuv422p10le","pcm_s24le"),
         "4K-HEVC.mp4":("hevc (Main 10)","3840x2160","yuv420p10le","aac"),
         "1080p.mp4":("h264 (High)","1920x1080","yuv420p","aac")}
ff=['ffmpeg','-hide_banner','-nostdin','-xerror','-nostats','-threads','4','-filter_threads','2']
def audit(msg,test):
    if not test: raise RuntimeError(msg)
def raster(movie):
    return subprocess.check_output(ff+['-loglevel','error','-i',str(movie),'-map','0:v:0','-c','copy','-f','framehash','-']).decode().splitlines()
def hashes(movie):
    return [x.split(',')[-1].strip() for x in raster(movie) if x and x[0]!='#']
def assembly(master,cut):
    v=[]
    for path in cut.read_text().splitlines():
        shot=cut.parent/path.split("'")[1]
        v.extend(hashes(shot))
    assert len(v)==1200
    assert v==hashes(master)
    return hashlib.sha256(''.join(v).encode()).hexdigest()
def ffinput(movie):
    return ff+['-i',str(movie)]
def picture(movie,dest,expect=None,n=1200):
    w,h=320,180
    log=dest/(movie.stem+'-video.log')
    graph='zscale=matrixin=709:matrix=gbr:rangein=limited:range=full,format=gbrp,format=bgr24,scale=320:180:flags=area+accurate_rnd,format=bgr24,showinfo'
    proc=ffinput(movie)+['-an','-filter_threads','2','-vf',graph,'-fps_mode','passthrough','-f','rawvideo','pipe:1']
    with log.open('wb') as s:
        pixels=subprocess.check_output(proc,stderr=s)
    assert len(pixels)==n*w*h*3, (movie,len(pixels)//(w*h*3))
    fields=log.read_text()
    inputs=fields.split('Stream mapping')[0]
    if expect:
        for t in (*expect,"24 fps","stereo","48000 Hz","bt709","00:00:50.00, start: 0.000000"):
            audit(('header',t,inputs),t in inputs)
        audit("reordered pictures",not re.search(r'type:B',fields))
    stamps=re.findall(r' n:\s*(\d+) pts:\s*(-?\d+) .*? duration:\s*(\d+)',fields)
    assert 'config in time_base: 1/24000, frame_rate: 24/1' in fields
    assert len(stamps)==n,len(stamps)
    for i,t in enumerate(stamps):assert list(map(int,t))==[i,1000*i,1000],t
    return np.frombuffer(pixels,np.uint8).reshape(n,h,w,3)
def sound(movie,dest,raw,exact):
    log=dest/(movie.stem+'-sound.log')
    with log.open('wb') as l:
        b=subprocess.check_output(ffinput(movie)+['-vn','-af','ebur128=peak=true','-c:a','pcm_f32le','-f','f32le','pipe:1'],stderr=l)
    y=np.frombuffer(b,'<f4').reshape(-1,2)
    n=len(raw)
    assert n==2400000 and n<=len(y)<n+1024 and np.isfinite(y).all()
    if exact:assert len(y)==n
    ext=len(y)-n;y=y[:n]
    err=np.abs(y-raw)
    xcorr=[]
    for k in (50000,1030000,1520000,2210000):
        for c in (0,1):
            x=correlate(y[k-1024:k+24000+1024,c],raw[k:k+24000,c],mode='valid',method='fft')
            xcorr.append(int(np.argmax(x))-1024)
    assert not any(xcorr),xcorr
    maxdelta=float(err.max())
    if exact:assert maxdelta<1.3e-7, maxdelta
    summary=log.read_text().split('Integrated loudness:')[-1]
    a=[float(re.search(p+r':\s*(-?[0-9.]+)',summary)[1]) for p in ('I','LRA','Peak')]
    assert a[-1]<-1.0 and -20<a[0]<-16
    snr=float(20*np.log10(np.linalg.norm(raw)/max(1.e-9,np.linalg.norm(err))))
    assert snr>22,snr
    return dict(sample_pairs=n,codec_tail=ext,shifts=xcorr,max_error=maxdelta,snr=round(snr,2),LUFS=a[0],LRA=a[1],true_peak=a[2])
def proof(plan,folder,output):
    from concurrent.futures import ThreadPoolExecutor
    inputs=[]
    for lo,hi,path in json.loads(plan.read_text()):
        assert lo==len(inputs)+1
        inputs.extend(Path(path)/('%04d.png'%i) for i in range(lo,hi+1))
    def single(filename):
        with filename.open('rb') as stream:
            header=stream.read(26)
        assert header[12:16]==b'IHDR'
        assert struct.unpack('>IIBB',header[16:26])==(3840,2160,16,2),(filename,header)
        proxy=cv2.imread(str(folder/filename.name),cv2.IMREAD_UNCHANGED)
        assert proxy is not None and proxy.shape==(1080,1920,3) and proxy.dtype==np.uint16,filename
        tiny=cv2.resize(proxy,(320,180),interpolation=cv2.INTER_AREA)
        return np.rint(tiny.astype('f')/257.).astype('u1')
    with ThreadPoolExecutor(4) as pool:
        frames=list(pool.map(single,inputs))
    assert len(frames)==1200
    small=np.asarray(frames)
    np.save(output/'witness.npy',small)
    return small
def metrics(y,x,log,starts,original=1):
    data=[]
    for j,(u,v) in enumerate(zip(y,x)):
        error=cv2.absdiff(u,v)
        delta=cv2.absdiff(u,y[j-1]) if j else np.zeros_like(u)
        lum=cv2.cvtColor(u,cv2.COLOR_BGR2GRAY)
        data.append([j+original,float(lum.mean()),float(lum.std()),np.mean(lum<6),np.mean(lum>249),
                     delta.mean(),error.mean(),cv2.norm(u,v,cv2.NORM_L2)/np.sqrt(u.size)])
    a=np.asarray(data)
    np.savetxt(log,a,fmt='%.5f',delimiter=',',header='frame,mean,sd,black,white,difference,mae,rms')
    top=np.argsort(-a[:,5])[:len(starts)]
    repeats=a[1:][a[1:,5]==0,0].astype(int).tolist()
    score=dict(cuts=sorted(a[top,0].astype(int).tolist()),identical=repeats,
        low=float(a[a[:,0]<1169,1].min()),white_fraction_max=float(a[:,4].max()),
        max_diff=float(a[:,6].max()),worst=int(a[a[:,6].argmax(),0]),mean_diff=float(a[:,6].mean()),
        rms_99=float(np.percentile(a[:,7],99)))
    assert not any(i<1198 for i in repeats),score
    assert score['max_diff']<4 and score['mean_diff']<1.7,score
    assert score['low']>2,score
    assert score['cuts']==starts,score
    return score
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("dir",type=Path)
    ap.add_argument("plan")
    ap.add_argument("small",type=Path)
    ap.add_argument("sound",type=Path)
    ap.add_argument("output",type=Path)
    ap.add_argument('--reels',type=Path)
    ap.add_argument('--only',choices=list(formats))
    a=ap.parse_args()
    d=a.output;d.mkdir(exist_ok=True,parents=True)
    fps,raw=wavfile.read(a.sound)
    assert fps==48000 and raw.dtype.kind=='f' and raw.shape==(2400000,2)
    plan=Path("film/finish")/(a.plan+".json")
    starts=[x[0] for x in json.loads(plan.read_text())][1:]
    info={}
    master=a.dir/(BASE+'4K-ProRes.mov')
    if a.reels:info['checked_packets']=assembly(master,a.reels/'cut.txt')
    if not a.only or a.only=='4K-ProRes.mov':
        ref=proof(plan,a.small,d)
    else:ref=np.load(d/'print.npy',mmap_mode='r')
    for key,expect in formats.items():
        if a.only and a.only!=key:continue
        movie=a.dir/(BASE+key)
        print('Checking',movie,flush=True)
        y=picture(movie,d,expect)
        p=metrics(y,ref,d/(key+'.csv'),starts)
        s=sound(movie,d,raw,key.endswith('.mov'))
        info[key]=dict(size=movie.stat().st_size,Mbit_s=round(movie.stat().st_size*8/50e6,2),picture=p,audio=s)
        print(json.dumps(info[key]),flush=True)
        if key.endswith('.mov'):
            ref=y
            np.save(d/'print.npy',y)
    (d/((a.only or 'readback')+'.json')).write_text(json.dumps(info,indent=2)+'\n')
if __name__=='__main__':main()

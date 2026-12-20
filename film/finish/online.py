"""Conform a 50 second timeline. All picture events are 24 fps, beginning on frame 1.

Working order is BGR. Full precision source PNGs are output by Blender's AgX
display transform. Do not normalize each frame or let the grain seed the light.
"""
import sys,argparse,json,time,math,os
from pathlib import Path
import cv2, numpy as np
from functools import lru_cache
from concurrent.futures import ThreadPoolExecutor
from .heading import finish
cv2.setNumThreads(1)
def down(v,size):
    if size==v.shape[1]:return v
    return cv2.resize(v,(size,size*9//16),interpolation=cv2.INTER_AREA)
def source(path,width):
    a=cv2.imread(str(path),cv2.IMREAD_UNCHANGED)
    if a is None:raise ValueError(path)
    h,w=a.shape[:2]
    if width>w or 16*h!=9*w:raise ValueError((path,a.shape,width))
    b=down(a,width)
    return b[:,:,:3].astype('f')*(1/(65535. if a.dtype==np.uint16 else 255.))
@lru_cache
def falloff(width):
    x=(np.arange(width,dtype='f')+.5)/width-.5
    y=(np.arange(width*9//16,dtype='f')+.5)/width-9/32
    r=(x*x+y[:,None]*y[:,None])*2.214
    return 1.-r*(.078+r*.067)
def merge(a,b,c):return cv2.merge((a,b,c))
def clamp(x):return np.clip(x,0.,1.)
def look(v,f,style=1):
    if not style:return v
    if style==7:
        from .skylight import return_light
        base=look(v,f,6)
        return return_light(base,f) if f<=528 else base
    if style==6:
        from .density import density
        return density(look(v,f,5),f)
    if style==5:
        from .light import print_light
        return print_light(look(v,f,4),f)
    rail_start=873 if style>=4 and not os.getenv("EARLY_TRAIN") else 853
    cliff=f<=528;macro=529<=f<=660;yard=661<=f<rail_start;train=rail_start<=f<=996
    h,w=v.shape[:2]; B,G,R=cv2.split(v)
    L=cv2.cvtColor(v,cv2.COLOR_BGR2GRAY)
    # The cast on wet ground belongs to the cloud. In the fields allow
    # afternoon highlights to go blond and small translucent leaves to glow.
    cover=clamp(1.43-L*1.684)
    if cliff:
        contrast=1.072;gamma=.96
        mid=1.033; sat=.978
        dark=(.024,.014,.007);white=(.002,.002,.008)
    elif macro:
        contrast=1.055;gamma=.976
        mid=1.042;sat=.966
        dark=(.016,.011,.006);white=(.002,.005,.013)
    else:
        contrast=1.055
        gamma=.975 if not train else .951
        mid=1.036 if yard else 1.097 if train else 1.061
        sat=.982 if not train else 1.027
        dark=(.024,.013,.004);white=(-.006,.001,.013)
    # Only add contrast through the midtones and preserve headroom.
    z=np.power(L,gamma)
    q=z*(contrast-1.)*(1.-z)*(z-.31)*4.+z
    q+=(mid-1.)*q*(1.-q)*1.678
    q*=falloff(w)
    b=(B-L)*sat+q+dark[0]*cover+white[0]*(1.-cover)
    g=(G-L)*sat+q+dark[1]*cover+white[1]*(1.-cover)
    r=(R-L)*sat+q+dark[2]*cover+white[2]*(1.-cover)
    # Retain the rock/leaf distinction in overcast conditions.
    yellow=clamp((G-B)*2.1)*clamp((G-R+.093)*6.)
    if cliff:
        b+=.018*yellow;g+=.036*yellow;r-=.006*yellow
    else:
        b+=.012*yellow;r+=.013*yellow
    # A small optical veil around the brightest specular returns, downsampled
    # before the wide blur. Bloom stays inside the film frame.
    c=cv2.resize(clamp((L-.65)*2.86),(w//8,h//8),interpolation=cv2.INTER_AREA)
    veil=cv2.resize(cv2.GaussianBlur(c,(0,0),w*.00184),(w,h))
    veil*=.058*(1.-L)
    b+=veil*.92;g+=veil;r+=veil*1.02
    if style>=2:
        # Local contrast at the scale of the light falling on pasture and
        # groups of trees. Keep deep shadow and open sky on a gentle curve.
        depth=(.17 if cliff else .091 if macro else .174 if yard else .382 if train else .231)
        strength=depth*(1.0 if style==2 else 1.64)
        if style==4:
            strength=(.141 if cliff else .052 if macro else .113 if yard else .361 if train else .173)
        lo=cv2.resize(L,(w//8,h//8),interpolation=cv2.INTER_AREA)
        soft=cv2.resize(cv2.GaussianBlur(lo,(0,0),w*.0038),(w,h))
        delta=(L-soft)
        shape=clamp(3.6*L)*clamp(3.25*(1.-L))
        contrast_local=delta*strength*shape*.723
        b+=contrast_local;g+=contrast_local;r+=contrast_local
        if cliff:
            b+=.003*shape
            b+=strength*.065*clamp((L-.44)*2.)*shape
            r-=strength*.04*cover*shape
        elif not macro:
            # Preserve the blue of the mountain shadows. Increase luminosity
            # through the pale yellow-green leaves in the sun and along roofs.
            sunlit=clamp((G-B)*3.97)*clamp((G-R+.167)*5.76)
            blade=clamp((G-B)*5.74)*clamp((R-B)*5.39)
            boost=clamp((L-.243)*3.7)*(blade*.69+sunlit*.49)
            shadow=clamp((.49-L)*3.75)
            source=clamp((L-.336)*2.73)
            lum=shape*strength
            r+=lum*(boost*.311-shadow*.058+source*.094)
            g+=lum*(boost*.186-shadow*.021+source*.075)
            b+=lum*(-boost*.119+shadow*.063+source*.045)
    rgb=merge(b,g,r)
    if style==4:
        # Smooth falloff for sunlit birches, train roofs and water highlights.
        # Apply the same attenuation to all channels to retain their hue.
        z=np.maximum(np.maximum(r,g),b)
        over=np.maximum(0.,z-.933)
        headroom=np.maximum(z,1.e-4)
        rgb*= (1.-over*over/((.067+over)*headroom))[:,:,None]
    return clamp(rgb)
def resolve(v,f,style,heading=0,edges=True):
    v=look(v,f,style)
    if edges:v=finish(v,f,heading)
    return np.rint(v*65535.).astype('uint16')
def script(name):
    path=Path('film/finish')/(name+'.json')
    edit=json.load(open(path))
    p={}
    for lo,hi,folder in edit:
        for f in range(lo,hi+1):
            assert f not in p
            p[f]=Path(folder)/('%04d.png'%f)
    assert list(p)==list(range(1,1201))
    return p
def conform():
    p=argparse.ArgumentParser()
    p.add_argument('name')
    p.add_argument('--first',type=int,default=1);p.add_argument('--last',type=int,default=1200)
    p.add_argument('--width',type=int,default=3840);p.add_argument('--workers',type=int,default=3)
    p.add_argument('--style',type=int,default=1);p.add_argument('--heading',type=int,default=0)
    p.add_argument('--save');p.add_argument('--skip',action='store_true');p.add_argument('--present',action='store_true')
    p.add_argument('--list');p.add_argument('--clean',action='store_true')
    a=p.parse_args();paths=script(a.name)
    if a.save:Path(a.save).mkdir(parents=True,exist_ok=True)
    if a.present or a.skip:assert a.save
    indexes=list(map(int,a.list.split(','))) if a.list else list(range(a.first,a.last+1))
    dest=lambda f:Path(a.save)/paths[f].name
    if a.skip:indexes=[f for f in indexes if not dest(f).exists()]
    if a.present:indexes=[f for f in indexes if paths[f].exists()]
    print(len(indexes),'frames',file=sys.stderr,flush=True)
    def output(f):
        img=resolve(source(paths[f],a.width),f,a.style,a.heading,not a.clean)
        if a.save:
            to=dest(f);tmp=to.with_suffix('.tmp.png')
            if not cv2.imwrite(str(tmp),img,[cv2.IMWRITE_PNG_COMPRESSION,1]):raise OSError(str(tmp))
            tmp.rename(to)
        else:return img
    t=time.monotonic()
    with ThreadPoolExecutor(a.workers) as pool:
        # Bound memory in UHD mode, while feeding the encoder in frame order.
        pending={}
        def submit(i):
            if i<len(indexes):pending[i]=pool.submit(output,indexes[i])
        n=a.workers+2
        for i in range(n):submit(i)
        for i,f in enumerate(indexes):
            result=pending.pop(i).result()
            submit(i+n)
            if not a.save:sys.stdout.buffer.write(result.data)
            if i%48==0 or i==len(indexes)-1:
                print(f,'%.2f'%(time.monotonic()-t),file=sys.stderr,flush=True)
if __name__=='__main__':conform()

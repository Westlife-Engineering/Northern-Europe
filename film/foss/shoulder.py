"""The last uphill bend. Relative metres, individually seated drainage stones."""
import numpy as np
from pathlib import Path
from scipy.ndimage import map_coordinates
from scipy.spatial.transform import Rotation
from prepare import dump,n,ramp,root
from ledge import line,surface,blend
import cv2
cv2.setNumThreads(2)
rng=np.random.default_rng(913773)
LEVEL=240.052
TILES={}
def field(key,x,y,period):
 if key not in TILES:
  im=cv2.imread(f'refs/foss/{key}_disp_2k.png',-1)
  if im.ndim==3:im=im[:,:,0]
  im=im.astype('f')/65535.
  im=(im-im.mean())/max(.005,im.std())
  TILES[key]=im
 q=TILES[key]
 return map_coordinates(q,[-y*(q.shape[0]/period),x*(q.shape[1]/period)],order=1,mode='grid-wrap')
def lane(x,t):
 # Thin slate edging on the exposed side, no kerb against the hill.
 spot=n(x*1.38,t*1.91,x*0+.6)
 grain=n(x*4.57,t*4.11,x*0+.17)
 dist=np.abs(t)-.947+.028*np.sin(x*1.91)+.019*spot+.008*grain
 dist+=(t<0)*(.10*np.sin(x*.81)+.069*spot+.047*grain)
 # Worn path descending from the hotel side, tapering into the main path.
 fork=np.abs(x-(8.61+.29*t+.33*np.sin(.94*t)))-.632+.072*spot+.036*grain
 fork=np.maximum(fork,np.maximum(t+.28,-6.24-t))
 return np.minimum(dist,fork)
def deformed(x,y):
 t=y-line(x)
 h,_,rim,grain=surface(x,y)
 gap=lane(x,t)
 lumps=n(x*1.3,y*1.6,x*0+.45)
 scuff=n(x*4.3,y*3.9,x*0+.79)
 grit=field('brown_mud_rocks_01',x,y,1.32)
 undulation=ramp(-.137,.44,gap)
 # Wear has cut back the peat on the smaller trail as well.
 branch=ramp(.42,-.02,gap)*ramp(-.63,-1.31,t)
 h-=branch*(.145*grain+.054*n(x*1.55,y*1.7,x*0+.11)+.048*n(x*4.2,y*4.1,y*0+.24)+.095)
 # Avoid the right angle of an artificial curb. The ground rolls over
 # a low mossy edge with a band of darker gravel around the soft shoulder.
 h+=ramp(17.6,16.7,x)*(.012*scuff+.048*lumps+.026*grain)*undulation
 h+=ramp(18.,17.,x)*(.0031*grit+.0021*scuff+.0026*lumps)
 h+=ramp(.87,1.7,rim)*(.093*grain+.057*scuff)
 trough=x-12.14+.055*lumps+.098*scuff
 center=.113+.135*np.sin(2.18*x)+.036*scuff-.033*lumps
 metric=(trough/1.145)**2+((t-center)/.439)**2
 diffuse=(trough/1.42)**2+((t-center)/.68)**2
 # The hollow has a level free surface over an irregular gravel bottom.
 rise=.024*(np.minimum(metric,3.)-1.)+.0033*grit+.0024*scuff
 rise+=.0087*n(x*2.93,y*2.36,x*0+.36)*ramp(.38,.79,metric)
 # Grit and scuffed ridges press in from the sides of the pool.
 rise+=.018*np.exp(-((x-12.31)/.19)**2-((t+.295)/.213)**2)
 rise+=.016*np.exp(-((x-11.86)/.265)**2-((t-.454)/.157)**2)
 h+=ramp(2.36,.91,metric)*((LEVEL+rise)-h)
 moist=ramp(2.33,.40,diffuse+.125*scuff)+ramp(11.2,12.6,x)*ramp(14.8,13.1,x)*.12
 # Rubble and flatter bedrock visible beneath the open turf.
 bed=field('rock_08',x,y,1.4)
 h+=ramp(-.32,.61,rim)*(.039*bed+.054*grain)
 return h,gap,rim,moist
def grid(keys):
 return np.concatenate([np.arange(a,b,s,dtype='f') for (a,s),(b,q) in zip(keys,keys[1:])])
def patch():
 xs=grid([(-36,.122),(-10,.073),(2.5,.048),(7.5,.031),(10.2,.015),(16.6,.026),(17.65,.062),(19,.113),(29,0.)])
 ts=grid([(-8.,.098),(-4.7,.052),(-2.15,.027),(-1.24,.013),(1.36,.027),(3.92,.046),(5.78,.092),(10.,0.)])
 x,t=np.meshgrid(xs,ts)
 y=t+line(x)
 z,gap,rim,moist=deformed(x,y)
 cover=blend(x,y,rim)
 z-=2.50*(1.-cover)**1.8
 co=np.stack([x,y,z],2).astype('f')
 dump('garden',dict(co=co,ledge=rim,path=gap,cover=cover,moist=moist,xs=xs,ts=ts))
 surface_cache(xs,ts,co)
 # Ripples in the last few millimetres of trapped water above the gravel.
 x,t=np.meshgrid(np.linspace(10.51,14.12,125,dtype='f'),np.linspace(-.82,.878,57,dtype='f'))
 y=t+line(x)
 z=np.full_like(x,LEVEL)
 z-=ramp(.755,.874,np.abs(t))*.042+ramp(1.41,1.61,np.abs(x-12.14))*.083
 dump('puddle',dict(co=np.stack([x,y,z],2),depth=(z-floor(x,y)).astype('f')))
 x=np.linspace(-27.4,17.369,530)
 # The three tubes terminate on the end post of the platform, below its
 # handrail. Ease the final approach into the side of the flat bar.
 y=line(x)+1.095
 y+=ramp(15.913,17.368,x)*(-104.301-y[-1])
 z=surface(x,y)[0]
 # The shaped rail is level over each stone, without millimetre-scale noise.
 from scipy.ndimage import gaussian_filter1d
 z=gaussian_filter1d(z,3.1)
 u=np.array([7.132])
 v=line(u)-1.226
 marker=np.array([u[0],v[0],floor(u,v)[0]])
 dump('gallery',dict(co=np.stack([x,y,z],1).astype('f'),marker=marker,offset=floor(x,y)-z))
 slate()
 gravel()
CACHE=None
def surface_cache(xs,ts,co):
 global CACHE
 CACHE=xs,ts,co[:,:,2]
def floor(x,y):
 # Interpolate the final triangulation, including the displacement. All
 # fiddly pieces (stems, moss, shingle) use this same diagonal at ground level.
 if CACHE is None:
  g=np.load(root/'garden.npz')
  surface_cache(g['xs'],g['ts'],g['co'])
 xs,ts,z=CACHE
 i=np.interp(y-line(x),ts,np.arange(len(ts)))
 j=np.interp(x,xs,np.arange(len(xs)))
 a=np.minimum(i.astype(int),len(ts)-2)
 b=np.minimum(j.astype(int),len(xs)-2)
 u=j-b;v=i-a
 return (z[a,b]*(1-np.maximum(u,v))+z[a+1,b+1]*np.minimum(u,v)+
         z[a,b+1]*np.maximum(u-v,0.)+z[a+1,b]*np.maximum(v-u,0.))
def slate():
 # Rubble-set gneiss slabs. Share joint centres, vary slab widths, drop
 # some stones completely beneath the grit. Corners are hand broken.
 stones=[];faces=[];shade=[]
 along=np.arange(-29.,17.43,.01)
 length=np.r_[0,np.cumsum(np.hypot(np.diff(along),np.diff(line(along))))]
 cursor=0.
 while cursor<length[-1]-.1:
  run=rng.uniform(.19,.59)
  first=cursor
  cursor+=run
  if rng.random()<.14:continue
  last=min(cursor,length[-1])
  h=rng.uniform(.169,.246)
  angle=rng.uniform(-.065,.065)
  t=.939+rng.uniform(-.043,.047)
  # Polygon vertices follow the outline of a water-worn flake.
  a=np.array([.11,.62,.88,.987,.991,.82,.29,.063,.013,.023])
  b=np.array([-.40,-.52,-.47,-.23,.36,.53,.42,.39,.14,-.27])
  x=np.interp(first+(last-first)*a+angle*b,length,along)
  y=line(x)+t+b*h-.175*ramp(15.913,17.368,x)
  h0=floor(x,y)
  C=np.c_[x-x.mean(),y-y.mean(),np.ones_like(x)]
  fit=np.linalg.lstsq(C,h0,rcond=None)[0]
  fit[:2]+=rng.normal(0,.022,2)
  offset=rng.uniform(-.003,.019)
  z=C@fit+offset
  rings=[]
  for shrink,dz in [(1.,-.061),(1.,-.009),(.94,0.),(.52,.0015)]:
   qx=x.mean()+(x-x.mean())*shrink
   qy=y.mean()+(y-y.mean())*shrink
   qz=z.mean()+(z-z.mean())*shrink+dz+rng.normal(0.,.0016,len(x))
   rings.append(np.stack([qx,qy,qz],1))
  k=len(x);i=np.arange(k)
  fa=[]
  for r in range(3):
   m=i+r*k;j=(i+1)%k+r*k
   fa.append(np.stack([m,j,j+k,m,j+k,m+k],1).reshape(-1,3))
  fa.append(np.stack([3*k+i,3*k+(i+1)%k,i*0+4*k],1))
  offset=sum(map(len,stones))
  vtx=np.vstack(rings+[np.array([x.mean(),y.mean(),z.mean()+.0014])])
  stones.append(vtx);faces.append(np.vstack(fa)+offset)
  shade.append(np.full(len(vtx),rng.uniform(.44,1.08),'f'))
 dump('slate',dict(co=np.vstack(stones).astype('f'),faces=np.vstack(faces).astype('i'),tone=np.concatenate(shade)))
def gravel():
 # Scatter grit near the edges and at the transition to exposed peat. The
 # main tread is packed down, with the smallest stones embedded nearly flush.
 from crags import chunks
 x=rng.uniform(-4.5,17.31,56300)
 t=rng.uniform(-1.57,1.53,len(x))
 d=lane(x,t)
 y=line(x)+t
 shade=n(x*1.37,y*1.74,x*0+.36)
 keep=rng.random(len(x))<(.032+ramp(2.5,11.,x)*(.18+.44*ramp(-.46,-.05,d))+.087*shade)
 x,y,d=x[keep],y[keep],d[keep]
 r=np.exp(rng.uniform(np.log(.0033),np.log(.017),len(x)))
 r*=1.+ramp(-.36,.25,d)*rng.uniform(-.26,1.37,len(d))
 # A few embedded stones breaking the sky reflection at its waterline.
 uv=np.array([[11.573,-.247],[12.19,-.056],[11.624,.433],[12.65,.462],[12.264,-.079],
              [11.706,.398],[12.37,-.036],[12.41,-.037],[12.752,.431],[12.01,.504],[12.87,-.17]])
 x=np.r_[x,uv[:,0]];y=np.r_[y,line(uv[:,0])+uv[:,1]]
 r=np.r_[r,[.043,.049,.036,.029,.032,.043,.029,.034,.027,.023,.034]]
 z=floor(x,y)-r*.11
 pos=np.stack([x,y,z],1)
 sc=r[:,None]*rng.uniform(.65,1.26,(len(pos),3))*[1.,.74,.41]
 tilt=rng.normal(0.,.175,sc.shape);tilt[:,2]=rng.uniform(0.,2*np.pi,len(sc))
 rot=Rotation.from_euler('xyz',tilt).as_matrix()
 co,f=chunks(pos,sc,rot,10,0,.093)
 tone=np.repeat(rng.uniform(.21,1.13,len(pos))**1.21,10)
 dump('grit',dict(co=co,faces=f,tone=tone.astype('f')))
if __name__=='__main__':patch()

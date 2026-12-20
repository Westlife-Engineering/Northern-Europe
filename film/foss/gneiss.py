"""Extra geometry on the exposed face and physical masks for the gorge floor."""
from prepare import root,n,ramp,dump
from placement import SIDE
from shape import LOWER,section
from scipy.ndimage import map_coordinates,gaussian_filter
from scipy.spatial import cKDTree
import numpy as np

def streamgap(co):
 route=np.asarray(SIDE['path'])
 apron=route[0]+np.array([(24.,16.,34.),(21.,15.,34.8),(19.,13.,34.1),
   (17.,10.3,31.),(15.,8.82,22.),(13.,7.02,10.),(11.,4.15,3.1),(9.,3.8,1.9),(5.,1.,.54)])
 guide=np.vstack([apron,route])
 s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(guide,axis=0),axis=1))]
 samples=np.arange(0.,s[-1],.25)
 path=np.stack([np.interp(samples,s,p) for p in guide.T],1)
 d,j=cKDTree(path).query(co.reshape(-1,3),distance_upper_bound=21.,workers=2)
 return np.minimum(21.,d.reshape(co.shape[:2])).astype('f')

def fracture(s,t,period,seed):
 # Splitting opens along discontinuous planes offset by a few decimetres.
 rng=np.random.default_rng(seed)
 v=np.arange(-680.,681.,dtype='f')
 origin=np.cumsum(rng.uniform(.54,1.66,len(v)))
 origin-=origin[680]
 u=np.interp(s/period,origin,v).astype('f')
 i=np.rint(u).astype('i')
 a=u-i
 k=rng.uniform(.33,1.,len(v)).astype('f')[i]
 width=rng.uniform(8.,27.,len(v)).astype('f')[i]
 f=np.exp(-(width*a)**2)
 exposed=ramp(-.73,.31,n((i+seed)*.218,t*.039,s*.032))
 f*=k*(.29+.71*exposed)
 jump=k*(np.tanh(a*48.)-2.*a)
 return (.57*jump-.65*f).astype('f'),f.astype('f')
def mineral(x,y,z):
 # Amber core of the rockfall, pale outer seams, and the thin unweathered
 # beds exposed at the upper break. The scar wraps around a convex spur.
 a=x*.39-y*.71+.38*z
 b=z-y*.29-.14*x
 q=n(.134*a,.103*b,.074*z)
 w=n(.46*a,.44*b,.35*y)
 t=n(.044*x,.064*y,.082*z)
 u=-y+2.85*q+.72*w+1.34*t
 # Several large planes meet above the rusted middle of the slab.
 top=np.interp(u,[0,10,16,23,31,39,46,53,63,78],[177,179,185,190,203,209,215,212,211,224])
 bottom=np.interp(u,[0,9,14,21,32,39,46,51,61,78],[145,146,140,151,162,172,173,181,191,202])
 v=z+2.32*q+.79*w+2.31*t
 edge=np.minimum.reduce([(v-bottom).astype('f'),(top-v).astype('f'),
  (u-8.-.115*(z-151.)).astype('f'),(80.-u).astype('f')])
 strength=ramp(68.,91.,x)*ramp(138.,116.,x)
 core=ramp(-2.6,2.4,edge)*strength
 seam=ramp(3.3,-.72,np.abs(edge+1.61))*strength
 oxid=ramp(-25.,-4.,edge)*strength
 # Subordinate planes shine through farther down the old talus.
 basal=ramp(-25.,-38.,y)*ramp(-86.,-69.,y)*ramp(68,96,x)*ramp(121,106,x)
 basal*=ramp(73.,102.,z)*ramp(163.,143.,z)*ramp(-.61,.46,q+.64*t)
 veining=z+.97*y-.41*x+.93*q+.22*w
 panel=n(veining*.173,x*.071,u*.042)
 feldspar=ramp(-.28,.74,panel+.51*t+.18*w)
 white=core*ramp(.47,1.58,panel+.44*w+.65*t)
 pale_line=ramp(6.91,.31,np.abs(z-185.-(u-30.)*1.16+1.44*q+.47*w))
 white=np.maximum(white,core*pale_line*.84)
 # Main diagonal black fault above the cream ridge,
 # with lower splays terminating in the pale fracture.
 fault0=ramp(1.42,.24,np.abs(v-top+.59))*strength
 fault1=ramp(1.48,.109,np.abs(z-181.-(u-30.)*1.31+.84*q+.31*w))*core*ramp(22.,33.,u)
 fault1+=ramp(1.21,.14,np.abs(z-171.-(u-38.)*1.41+.72*q+.19*w))*core*ramp(41.,51.,u)
 fault2=ramp(2.47,.61,np.abs(v-bottom-2.173))*core*ramp(-.32,.59,q+.45*w)
 return core,oxid,basal,feldspar,np.maximum(seam,white),np.maximum.reduce([fault0,fault1,fault2])

def shelfrock(x,y,z):
 return n(x*.062,y*.157,z*.108)

def fields(old,sculpt):
 co=old['co'].copy()
 xx,yy,zz=co.transpose(2,0,1)
 select=(xx>-216.)&(xx<268.)&(yy>-108.)&(yy<660.)&(zz>-64.)&(zz<323.)
 if sculpt:select[:]=True
 x,y,z=xx[select],yy[select],zz[select]
 steep=old['steep'][select]
 rough=old['fissure'][select]
 macro=n(x*.059,y*.048,z*.062)
 mid=n(x*.194,y*.224,z*.171)
 fine=n(x*.871,y*.725,z*.63)
 # The black fan follows the foliation rather than a vertical extrusion.
 warp=1.71*macro+.65*mid+.161*fine
 s=x*.49+y*.82+.116*z+.38*warp
 t=z+.754*y-.186*x+.31*warp
 swing=(z-177.)*.009
 vertical=y+.395*x+.075*z+.067*y*swing+.63*warp
 gash,black=fracture(vertical,t,12.75,881)
 crack,thin=fracture(t,s,7.24,652)
 splinter,line=fracture(1.6*y+.34*x+.185*z+.333*warp,x,5.11,942)
 core,oxid,basal,white,edge,fault=mineral(x,y,z)
 lip=ramp(10.,34.,z)*ramp(244.,203.,z)*ramp(214.,102.,y)
 east=ramp(40.,97.,x)*ramp(183.,130.,x)
 right=east*lip
 pale=np.maximum(core,.494*basal)
 joints=np.maximum.reduce([black,.63*rough,.46*thin,.71*line])
 fault=np.maximum(fault,.69*core*joints)
 # Pronounced inclined beds next to the spray channel. Do not change
 # the support of the airborne water or any of its contact points.
 along=np.zeros_like(x)
 if sculpt=='east':
  distance=streamgap(co).ravel()
  steepface=ramp(.18,.53,steep)
  weight=steepface*ramp(7.,13.,distance)*east*ramp(25.,68.,z)*ramp(243.,219.,z)
  u,v=np.meshgrid(np.linspace(0.,1.,co.shape[1]),np.linspace(0.,1.,co.shape[0]))
  fade=ramp(.0,.054,np.minimum.reduce([u,v,1.-u,1.-v])).ravel()
  weight*=fade
  along=ramp(6.31,1.74,distance+.86*mid+.39*fine)*ramp(94.,164.,z)*(.73+.2*macro+.09*mid)
  # The fault on the right exposes a smooth sloping slab below the
  # broken lip. Relieve the thick beds and finely chip their margins.
  slip,cut=fracture(z-.52*x+.34*y+.34*warp,y,6.23,789)
  variation=ramp(-.46,.39,macro+.37*mid)
  # Truncate several parallel runs on the near buttress.
  segment=.22+.81*ramp(-.61,.58,macro+.34*mid+.27*shelfrock(x,y,z))
  rise=(1.46*gash*segment+.72*crack+.42*splinter+.31*macro+.21*mid+.086*fine)
  rise+=slip*.963*variation*segment
  joints=np.maximum(joints,.78*cut*variation)*(.53+.43*segment)
  rise+=.47*core+.24*edge-1.41*fault
  rise*=weight
  ms=gaussian_filter(co,(3.25,3.25,0.))
  normal=np.cross(np.gradient(ms,axis=1),np.gradient(ms,axis=0))
  normal/=np.maximum(np.linalg.norm(normal,axis=2,keepdims=True),1e-7)
  co+=rise.reshape(co.shape[:2]+(1,))*normal
  co+=((ms-co)*(.39*weight*core)[:,None].reshape(co.shape[:2]+(1,)))
  stay=(distance<7.)
  assert np.array_equal(co.reshape(-1,3)[stay],old['co'].reshape(-1,3)[stay])
  print('Offset range in metres',np.min(rise),np.max(rise),'Protected stream vertices',int(stay.sum()))
 if sculpt=='west':
  v,u=np.meshgrid(np.linspace(0.,1.,co.shape[1]),np.linspace(0.,1.,co.shape[0]))
  fade=ramp(.0,.077,np.minimum.reduce([v,u,1.-v,1.-u])).ravel()
  weight=ramp(.21,.51,steep)*ramp(14.,54.,z)*ramp(192.,174.,z)
  weight*=fade*ramp(27.,35.,y)*ramp(-12.,-23.,x)
  split,bands=fracture(y-.192*z+.336*x+.38*warp,z,8.24,145)
  buttress,verticals=fracture(y+.119*z-.22*x+.26*warp,z,13.67,226)
  block,horizons=fracture(z+.34*x-.39*y+.47*warp,y,9.84,326)
  wav=ramp(-.38,.57,macro+.24*mid)
  rise=(1.81*split+.92*buttress+1.37*block*wav+.26*macro+.14*mid+.067*fine)*weight
  smooth=gaussian_filter(co,(2.37,3.08,0.))
  normal=np.cross(np.gradient(smooth,axis=1),np.gradient(smooth,axis=0))
  normal/=np.maximum(np.linalg.norm(normal,axis=2,keepdims=True),1e-7)
  co+=rise.reshape(co.shape[:2]+(1,))*normal
  joints=np.maximum.reduce([joints*.47,bands,verticals,.88*horizons])
  print('West exposure, range in metres',np.min(rise),np.max(rise))
 # The low cover thickens into green shelves in the lee of vertical seams.
 west=ramp(11.,-22.,x)*ramp(-174.,-90.,x)*ramp(10.,48.,z)*ramp(232.,186.,z)
 west*=ramp(-56.,-7.,y)*ramp(299.,151.,y)
 lipzone=ramp(-8.,-26.,x)*ramp(-84.,-56.,x)*ramp(-47.,-23.,y)*ramp(8.,-6.,y)
 lipzone*=ramp(93.,130.,z)*ramp(183.,147.,z)
 shelf=n(x*.18,y*.196,z*.614)
 column=n((x+.18*z)*.186,(y+.109*z)*.273,z*.049)
 leaf=ramp(.098,1.03,.87*column+.69*macro+.43*mid+.47*shelf-.30*steep)
 leaf*=ramp(.81,.36,steep)+.28
 wet=west*leaf
 if sculpt=='west':
  # Moss on the horizontal ledges and creeping along broken column edges.
  ledge=ramp(.19,.61,horizons)*ramp(-.71,.39,mid+.49*macro)
  wet=np.maximum(wet,ledge*west*ramp(.89,.42,steep))
  wet=np.maximum(wet,west*ramp(.44,.91,column+.37*macro)*ramp(.71,.12,steep))

 # Bright, well-watered moss patches on two near-vertical ribs.
 m=np.sqrt(((x+24.)/13.)**2+((y-76.)/19.)**2+((z-48.)/16.)**2)
 wet=np.maximum(wet,ramp(1.51,.612,m+.29*mid+.07*fine))
 wet=np.maximum(wet,right*leaf*(1.-oxid)*ramp(219.,181.,z))
 if sculpt=='east':
  # Moss grips the steps directly under the north ledge.
  crown=ramp(-.87,.03,mid+.38*macro)*ramp(.35,.68,cut)*right
  wet=np.maximum(wet,.72*crown*ramp(.89,.36,steep))
  wet*=1.-along*.92
 wet=np.maximum(wet,lipzone*ramp(-.21,.62,.61*mid+.84*macro+.34*fine+.52-.94*steep))
 # A fresh east-bank apron below the stream. The bare fan alternates
 # with grass in the shallow depressions at the next bend.
 center,bed,radius,_=section(y,LOWER)
 d=x-center-radius
 # Extend the coarse lobe into the shallow eastern margin. Its irregular
 # contact falls away before the first set of standing waves.
 bend=np.interp(y,[46.,62.,81.,96.,106.,123.],[0.,2.9,7.3,5.9,1.8,0.]).astype('f')
 reach=ramp(.0,1.81,bend)*ramp(7.3,1.63,d)*ramp(-1.81,.93,d+bend+1.28*mid+.61*fine)
 front=bed+.118+.146*(d+bend)+.26*mid+.16*fine+.097*macro
 target=z+reach*np.maximum(.0,front-z)
 co[:,:,2][select]=target
 z=target
 d+=bend
 south=center-x-radius
 rise=z-bed
 bench=ramp(.45,3.38,d)*ramp(57.,32.,d)*ramp(22.,4.6,rise)
 bench*=ramp(68.,115.,y)*ramp(365.,281.,y)
 lobe=ramp(179.,217.,y+.64*d+5.4*macro+2.62*mid)*ramp(338.,292.,y+.24*d+6.41*macro)
 lobe*=ramp(-.08,.71,.83+.25*mid+.22*fine)
 lobe*=ramp(1.92,9.28,d-.247*(y-241.)+3.3*mid+1.71*macro)
 island=ramp(1.1,.47,((d-32.)/15.)**2+((y-155.)/26.)**2+.31*mid)
 moss=lobe*bench*ramp(-1.61,-.21,mid+.46*macro+.35*fine)
 moss=np.maximum(moss,bench*island)
 wet=np.maximum(wet,.875*moss)
 # Exposed terrain inside the upper chute is polished, not a growing site.
 water=ramp(-89.,-60.,x)*ramp(-26.,-41.,x)*ramp(-4.,4.,y)*ramp(29.,23.,y)
 water*=ramp(123.,133.,z)*ramp(157.,146.,z)
 wet*=1.-water
 reach=ramp(33.,48.,y)*ramp(444.,303.,y)*ramp(.22,-.27,steep-.55)
 fan=ramp(31.,20.,rise)*ramp(-1.61,2.2,d)*ramp(64.,37.,d)
 fan=np.maximum(fan,ramp(-1.4,1.04,south)*ramp(37.,19.,south)*ramp(18.,6.,rise)*ramp(131.,216.,y))
 fan*=reach*(1.-.92*moss)
 fan*=ramp(79.,44.,d+7.27*macro+2.35*mid)
 # Keep the water edge clean and cast the old cleavage as bands of dark rock.
 apse=ramp(2.,9.,z)*ramp(235.,189.,z)*ramp(290.,103.,y)*ramp(-45.,-21.,y)*ramp(32.,86.,x)
 dark=np.maximum.reduce([fault,joints*(.831*apse+.69*west),.87*along])
 warm=np.maximum(pale,.19*oxid)
 texture=np.zeros_like(co);botany=np.zeros_like(co)
 texture[select]=np.stack([warm,white*core+edge*.438,dark],1)
 botany[select]=np.stack([np.clip(wet,0.,1.),fan,np.maximum(apse,.44*east)],1)
 return {**old,'co':co,'mineral':texture,'lichen':botany}

def generate():
 g=dict(np.load(root/'cut.npz'))
 i,j=np.searchsorted(g['ys'],[-76.,108.])
 k,l=np.searchsorted(g['xs'],[43.,152.])
 window=np.array([i,j,k,l],dtype='i')
 # Keep border vertices on the exact uncut perimeter. Additional rows
 # tessellate the taller, more strongly foreshortened face.
 coords=np.meshgrid(np.linspace(0.,j-i,2*(j-i)+1),np.linspace(0.,l-k,3*(l-k)+1),indexing='ij')
 def densify(a):
  local=a[i:j+1,k:l+1]
  if local.ndim==3:return np.stack([map_coordinates(grid,coords,order=1) for grid in local.transpose(2,0,1)],2)
  return map_coordinates(local,coords,order=1)
 tile={key:densify(g[key]) for key in g if key not in ['xs','ys']}
 result=fields(tile,"east")
 result['channelwet']=ramp(7.63,1.76,streamgap(result['co']))
 dump('fault',result)
 i,j=np.searchsorted(g['ys'],[25.6,183.])
 k,l=np.searchsorted(g['xs'],[-92.,-10.])
 west_window=np.array([i,j,k,l],dtype='i')
 coords=np.meshgrid(np.linspace(0.,j-i,2*(j-i)+1),np.linspace(0.,l-k,3*(l-k)+1),indexing='ij')
 tile={key:densify(g[key]) for key in g if key not in ['xs','ys']}
 result=fields(tile,'west')
 dump('jointed',result)
 joined=fields(g,False)
 import ranges
 ranges.shift(joined)
 dump('gorge',{**joined,'window':window,'west_window':west_window})
if __name__=='__main__':generate()

"""Rock ledge and edge plants in the camera foreground."""
import numpy as np
from forest import Flora,unit,Z
from prepare import n,ramp,dump,root
from scipy.spatial.transform import Rotation
rng=np.random.default_rng(1291)
from ledge import line,surface,blend
import shoulder, tundra
def sites(count,distal=False):
 x=rng.uniform(-30,13,count) if distal else rng.uniform(2.,16.7,count)
 t=rng.uniform(-4.,5.55,count)
 y=line(x)+t
 z,_,c,a=surface(x,y)
 d=shoulder.lane(x,t)
 hit=(d>np.where(t>0.,.127,.093))&(c<.09)&(x<16.45)&(blend(x,y,c)>.982)
 z=shoulder.floor(x,y)
 return np.stack([x,y,z],axis=1)[hit],a[hit]
def stems(pl,lines,radii,res,col):
 # Seamless tapered stalks and bark. Catching the highlights on a single
 # surface keeps the wet stems slender and attached through the stem nodes.
 k,n,d=lines.shape
 axis=unit(np.gradient(lines,axis=1))
 u=unit(np.cross(axis,[1.,0.,0.]))
 v=unit(np.cross(axis,u))
 t=np.linspace(0.,2*np.pi,res,endpoint=False)
 side=u[:,:,None,:]*np.cos(t)[None,None,:,None]+v[:,:,None,:]*np.sin(t)[None,None,:,None]
 co=lines[:,:,None,:]+side*radii[:,:,None,None]
 i=np.arange(k)[:,None,None]*n*res+np.arange(n-1)[None,:,None]*res+np.arange(res)
 j=np.roll(i,-1,axis=2)
 faces=np.stack([i,j,j+res,i,j+res,i+res],3)
 pl.add(co.reshape(-1,3),faces.reshape(-1,3),col)
def flowers():
 # Fireweed, marsh marigold and small white daisies.
 plant=Flora()
 offsets=[]
 seeds,a=sites(2025)
 seeds=seeds[(a>.13)&(seeds[:,0]<14.67)]
 for typ,sel in enumerate(np.array_split(seeds,3)):
  roots=np.repeat(sel,3,axis=0)
  roots[:,:2]+=rng.normal(0,.1,(len(roots),2))
  x,y=roots[:,:2].T
  levels,_,angle,_=surface(x,y)
  verge=shoulder.lane(x,y-line(x))
  roots[:,2]=shoulder.floor(x,y)-.021
  roots=roots[(angle<-.245)&(verge>.113)&(blend(x,y,angle)>.981)]
  k=len(roots)
  if not k:continue
  first=len(plant.co)
  h=rng.uniform(.404,.735,(k,1))*(1 if typ==0 else .52)
  stem=unit(Z+rng.normal(0,.125,roots.shape))
  tops=roots+stem*h
  curve=rng.normal(0.,.090,roots.shape)*h
  curve[:,2]=0.
  def axis_at(t):
   return roots[:,None,:]+(stem*h)[:,None,:]*t[:,:,None]+curve[:,None,:]*np.sin(np.pi*np.minimum(1.,t/.491))[:,:,None]
  path=axis_at(np.linspace(0,1,19)[None,:])
  radii=rng.uniform(.00176,.0031,(k,1))*np.linspace(1,.28,19)*(1. if typ==0 else .59)
  stems(plant,path,radii,5,(.167,.087,.033) if typ==0 else (.115,.141,.027))
  # Narrow lanceolate leaves twisted around the red stalk. Every leaf
  # springs from the centre of a ring, including those close to the soil.
  m=10 if typ==0 else 6
  order=np.linspace(2,10,m).astype(int)
  nodes=path[:,order].reshape(-1,3)
  angle=(np.arange(m)[None,:]*2.399+rng.uniform(0,6.28,(k,1))).ravel()
  forward=unit(tundra.circle(angle)+Z*rng.uniform(.34,1.,(len(angle),1)))
  lateral=unit(np.cross(Z,forward))
  down=unit(np.cross(lateral,forward))
  length=(h*np.linspace(.232,.129,m)[None,:]*rng.uniform(.74,1.24,(k,m))).reshape(-1,1)
  phi=np.linspace(0.,1.,8)
  slope=down*rng.uniform(.12,.96,(len(angle),1))
  centres=nodes[:,None,:]+length[:,None,:]*(forward[:,None,:]*phi[None,:,None]+slope[:,None,:]*phi[None,:,None]**2.33)
  angle=rng.uniform(-.97,.97,(len(nodes),1))*phi[None,:]**.76
  side=lateral[:,None,:]*np.cos(angle[:,:,None])+down[:,None,:]*np.sin(angle[:,:,None])
  width=length*rng.uniform(.044,.088,(len(nodes),1))*np.array([.09,.78,1.,.96,.76,.54,.28,.01])
  side*=width[:,:,None]
  mid=centres-down[:,None,:]*width[:,:,None]*.155
  co=np.stack([centres-side,mid,centres+side],2)
  i=np.arange(len(nodes))[:,None,None]*24+np.arange(7)[None,:,None]*3
  fa=i+np.array([0,1,3,1,4,3,1,2,4,2,5,4])
  intensity=rng.uniform(.63,1.38,(len(nodes),1))*np.array([.048,.102,.019])
  tone=intensity[:,None,None,:]*np.array([.86,1.21,1.])[None,None,:,None]*np.linspace(.82,1.18,8)[None,:,None,None]
  plant.add(co.reshape(-1,3),fa.reshape(-1,3),tone.reshape(-1,3))
  if typ==0:
   # Alternate four-petalled flowers about a long raceme. Upper flowers
   # are smaller and closed; the open lower flowers turn away from the stem.
   petal=np.random.default_rng(9371)
   steps=17
   phase=np.arange(steps)*2.399+petal.uniform(-3.14,3.14,(k,1))
   height=np.linspace(.0,.20,steps)*petal.uniform(.65,1.03,(k,1))
   origin=(tops[:,None,:]-stem[:,None,:]*height[:,:,None]).reshape(-1,3)
   phase=phase.ravel()
   span=np.tile(np.linspace(.28,1.,steps),k)[:,None]
   axis=np.stack([np.cos(phase),np.sin(phase),np.ones_like(phase)],1)
   axis[:,2]=1.42-span[:,0]*1.18
   axis=unit(axis)
   tip=origin+axis*span*.024
   plant.twigs(origin,tip,np.full(len(tip),.0013),3,(.25,.117,.069))
   tip=np.repeat(tip,4,axis=0)
   axis=np.repeat(axis,4,axis=0)
   u=unit(np.cross(axis,Z))
   v=unit(np.cross(u,axis))
   r=np.tile(np.arange(4)*np.pi*.5,len(tip)//4)[:,None]+.6
   fwd=u*np.cos(r)+v*np.sin(r)
   across=np.cross(fwd,axis)
   span=np.repeat(span,4,axis=0)
   length=petal.uniform(.011,.019,(len(tip),1))*(.68+.32*span)
   edge=np.repeat(tip[:,None,:],7,axis=1)
   phi=np.arange(7)*np.pi*2/7
   d=(1.-np.cos(phi))*.5
   edge+=length[:,None,:]*(fwd[:,None,:]*span[:,None,:]*d[None,:,None]+
      axis[:,None,:]*((1.20-span[:,None,:])*d[None,:,None]**1.4)+
      .36*across[:,None,:]*np.sin(phi)[None,:,None]*np.sqrt(span[:,None,:]))
   fa=np.arange(len(tip))[:,None]*7+np.array([0,1,6,1,2,5,1,5,6,2,3,4,2,4,5])
   color=np.array([.56,.084,.285])*petal.uniform(.71,1.28,(len(tip),1))
   shades=np.stack([color*.72,color*.9,color,color*1.3,color*1.27,color,color*.88],1)
   plant.add(edge.reshape(-1,3),fa.reshape(-1,3),shades.reshape(-1,3))
  else:
   # Open yellow and white flowers on the damp verges.
   petal=np.random.default_rng(14084+typ)
   petals=5 if typ==1 else 9
   axis=unit(stem+petal.normal(0.,.44,stem.shape))
   direction=unit(np.cross(axis,[1.,0.,0.]))
   cross=np.cross(axis,direction)
   origin=np.repeat(tops,petals,axis=0)
   orient=np.repeat(axis,petals,axis=0)
   angle=(np.arange(petals)*2*np.pi/petals+petal.uniform(0.,1.,(k,1))).ravel()
   forward=np.repeat(direction,petals,0)*np.cos(angle[:,None])+np.repeat(cross,petals,0)*np.sin(angle[:,None])
   across=np.cross(forward,orient)
   length=np.repeat(petal.uniform(.010,.019,(k,1)),petals,axis=0)*petal.uniform(.91,1.16,(k*petals,1))
   radius=.48 if typ==1 else .27
   phi=np.arange(8)*np.pi*2/8
   d=(1.-np.cos(phi))*.5
   petal_shape=(forward[:,None,:]*d[None,:,None]+radius*across[:,None,:]*np.sin(phi)[None,:,None]+
                orient[:,None,:]*(.31*d**1.89+.106*np.sin(phi)**2)[None,:,None])
   edge=origin[:,None,:]+length[:,None,:]*petal_shape
   fa=np.arange(len(origin))[:,None]*8+np.array([0,1,7,1,2,7,7,2,6,2,3,6,3,5,6,3,4,5])
   tint=petal.uniform(.73,1.14,(len(origin),1))*np.array([.94,.58,.031] if typ==1 else [.88,.84,.79])
   colors=np.repeat(tint[:,None,:],8,1)
   colors[:,0]=[.87,.42,.033]
   colors[:,3:6]*=1.18
   plant.add(edge.reshape(-1,3),fa.reshape(-1,3),colors.reshape(-1,3))
   plant.twigs(tops,tops+.0031*axis,np.full(k,.0047),8,col=(.70,.285,.014))
  for detail in plant.co[first:]:
   # The phase is constant over one rosette. A smooth bend field shared
   # by stems and petals preserves their join even in a gust.
   anchor=np.repeat(roots,len(detail)//k,0)
   offsets.append(np.c_[ramp(.017,.633,detail[:,2]-anchor[:,2]),anchor[:,0]*1.21+anchor[:,1]*.66])
 co=np.concatenate(plant.co)
 weight,phase=np.concatenate(offsets).astype('f').T
 dump('flowers',dict(co=co,faces=np.concatenate(plant.faces),pigment=np.concatenate(plant.tone),weight=weight,phase=phase))
def sapling(pl):
 # Forking silver stems and alternating elliptical leaflets on flexible sprays.
 origin=rng.uniform(-.09,.09,(3,3));origin[:,2]=-.11
 lean=unit(Z+rng.normal(0,.21,(3,3)))
 t=np.linspace(0,1,10)
 paths=origin[:,None,:]+t[None,:,None]*lean[:,None,:]*rng.uniform(.82,1.1,(3,1,1))+rng.normal(0,.012,(3,10,3))
 bark=np.array([.238,.232,.198])
 bow=rng.normal(0.,.062,(3,1,3))*[1.,1.,0.]
 paths+=bow*np.sin(t[None,:,None]*np.pi*1.6)
 widths=np.linspace(.016,.002,10)[None,:]*rng.uniform(.89,1.16,(3,10))
 stems(pl,paths,widths,11,bark)
 k=49
 j=rng.integers(0,3,k)
 step=rng.integers(3,10,k)
 roots=paths[j,step]
 ang=np.arange(k)*2.399+rng.normal(0,.21,k)
 r=np.stack([np.cos(ang),np.sin(ang),rng.uniform(.23,1.18,k)],1)
 b=roots+r*rng.uniform(.116,.31,(k,1))*(1.-step[:,None]*.047)
 pl.twigs(roots,b,rng.uniform(.0016,.0039,k),4)
 a=np.repeat(b,5,axis=0);k=len(a)
 sym=unit(np.repeat(r,5,axis=0)+rng.normal(0,.84,a.shape))
 b=a+sym*rng.uniform(.042,.149,(k,1))
 pl.twigs(a,b,rng.uniform(.0008,.0017,k),3)
 a=np.repeat(b,5,axis=0);k=len(a)
 d=unit(np.repeat(sym,5,axis=0)+rng.normal(0,.73,a.shape)-Z*.33)
 b=a+d*rng.uniform(.056,.147,(k,1))
 pl.twigs(a,b,rng.uniform(.0004,.0009,k),3)
 leaves=9
 a=np.repeat(a,leaves,axis=0)
 b=np.repeat(b,leaves,axis=0)
 d=np.repeat(d,leaves,axis=0)
 k=len(a)
 anchor=a+np.tile(np.linspace(.20,1.,leaves),k//leaves)[:,None]*(b-a)
 theta=np.tile(np.arange(leaves)*2.61,k//leaves)+rng.normal(0,.27,k)
 short=unit(np.cross(d,[1.,0.,0.]))
 head=unit(.39*d+np.cos(theta[:,None])*short+np.sin(theta[:,None])*np.cross(d,short)-.22*Z)
 lateral=unit(np.cross(head,.44*d+Z+rng.normal(0,.18,d.shape)))
 length=rng.uniform(.013,.026,(k,1))
 width=lateral*length*rng.uniform(.25,.42,(k,1))
 fold=unit(np.cross(lateral,head))*length*.075
 # Tapered birch leaf, curled margin and central ridge.
 span=np.array([0.,.13,.29,.47,.67,.875,1.,.81,.64,.47,.31,.14,.45])
 w=np.array([0.,.63,.925,1.,.73,.28,0.,-.34,-.83,-1.,-.92,-.68,0.])
 h=np.array([0.,.4,.86,.93,.82,.56,.31,.47,.73,.94,.91,.35,-.14])
 points=(anchor[:,None,:]+(length*head)[:,None,:]*span[None,:,None]+
         width[:,None,:]*w[None,:,None]+fold[:,None,:]*h[None,:,None])
 i=np.arange(12)
 face=np.stack([i,(i+1)%12,i*0+12],1)
 triangles=np.arange(k)[:,None,None]*13+face[None,:,:]
 col=np.array([.062,.109,.025])*rng.uniform(.60,1.25,(k,1))*rng.uniform(.86,1.13,(k,3))
 col+=rng.random((k,1))**9*np.array([.1,.063,.017])
 colors=np.repeat(col[:,None,:],13,1)
 colors[:,12]*=1.16
 colors[:,6]*=.82
 pl.add(points.reshape(-1,3),triangles.reshape(-1,3),colors.reshape(-1,3))

def birches():
 for i in range(6):
  pl=Flora();sapling(pl);pl.save('hero%d'%i)
 # Hand-placed edge saplings and additional low birch scrub.
 x=np.array([14.45,10.4,9.61,5.28,1.5,-4.8,-6.7,-11.6,-17.5,-20.,-26.])
 y=line(x)+np.array([1.73,2.58,-2.71,-2.84,2.68,3.25,1.83,-2.,2.1,2.98,1.74])
 z=shoulder.floor(x,y)
 h=np.array([.89,.74,1.08,1.23,2.08,2.54,3.91,4.35,3.39,2.51,2.06])
 pts=np.stack([x,y,z],1)
 more,shade=sites(2940,True)
 more=more[shade>-.12]
 low=rng.uniform(.122,.604,len(more))
 pts=np.vstack([pts,more])
 pts[:,2]-=.041
 heights=np.r_[h,low]
 scale=heights[:,None]*rng.uniform(.8,1.34,(len(pts),3))
 rot=np.zeros_like(scale);rot[:,2]=rng.uniform(-3.14,3.14,len(pts))
 index=np.r_[rng.integers(24,30,len(x)),rng.integers(10,15,len(more))]
 # Succession on the bank behind the path: a low wind-swept thicket and
 # grey boulders root in the measured terrain beyond the fine grass patch.
 from scipy.ndimage import map_coordinates
 data=np.load(root/'cut.npz')
 terrain=data['co'].transpose(2,0,1)
 def upground(x,y):
  ij=[np.interp(axis,data[key],np.arange(len(data[key]))) for axis,key in [(y,'ys'),(x,'xs')]]
  return np.stack([map_coordinates(grid,ij,order=1) for grid in terrain],1)
 x=rng.uniform(-54,14.9,3300)
 y=line(x)-rng.uniform(3.8,24.,len(x))
 b=upground(x,y)
 q=n(x*.18,y*.21,b[:,2]*.12)
 u=n(x*.74,y*.46,b[:,2]*.52)
 keep=(q+.43*u>-.76)&(shoulder.lane(x,y-line(x))>.27)
 grow=rng.uniform(.29,.97,len(x))*(.98+.27*q)
 tree=(q>.39)&(rng.random(len(q))>.931)&(x<6.5)
 grow[tree]*=rng.uniform(1.8,3.25,tree.sum())
 family=np.where(tree,rng.integers(24,30,len(x)),rng.integers(10,20,len(x)))
 family[(x>3)&(grow>.64)]=25
 b[:,2]-=.047*grow
 pts=np.vstack([pts,b[keep]])
 rot=np.vstack([rot,rng.uniform(-1.,1.,b[keep].shape)*[.15,.15,3.14]])
 scale=np.vstack([scale,grow[keep,None]*rng.uniform(.87,1.36,b[keep].shape)])
 index=np.r_[index,family[keep]]
 # Finest willow foliage appears within reaching distance of the path.
 near=(pts[:,0]>-7)&(pts[:,1]>-115.)&(index<20)
 index[near]=30+index[near]%5
 import spray
 # Open willow branches over the path, with soft margins and scattered crowns.
 for j in range(5):
  pl=Flora();spray.willow(pl,[0,1,2,5,1][j]);pl.save('hero%d'%(6+j))
 scale[near,:2]*=.914
 shade=(pts[:,0]>9.1)&(pts[:,0]<12.07)&(pts[:,1]>-104.0)&(pts[:,1]<-101.5)&near
 scale[shade,:]*=.783
 import crags
 x=rng.uniform(-31,13,293)
 y=line(x)-rng.uniform(4.52,14.,len(x))
 keep=shoulder.lane(x,y-line(x))>1.14
 x,y=x[keep],y[keep]
 origin=upground(x,y)
 r=rng.uniform(.11,1.41,len(x))**1.43
 # Keep the groundward face of a large boulder seated below the moss bed.
 origin[:,2]-=r*.28
 radius=r[:,None]*rng.uniform(.51,.94,origin.shape)*np.array([1.19,.88,.57])
 rot_rock=Rotation.from_euler('xyz',rng.normal(0.,.37,origin.shape)).as_matrix()
 ledge=np.array([[-1.94,3.21],[1.72,3.72],[4.65,3.88],[6.11,3.71],[8.87,3.94],[10.4,3.71],[12.47,3.49],[14.27,3.91],[15.02,4.28],[11.4,-3.59],[6.01,-2.21],[1.98,-2.94]])
 x=ledge[:,0];y=line(x)+ledge[:,1]
 ext=rng.uniform(.66,1.21,(len(x),3))*np.array([1.04,.71,.68])
 ext[9]=[.974,.71,.641]
 high=shoulder.floor(x,y)-ext[:,2]*rng.uniform(.79,.99,len(x))
 slab=np.stack([x,y,high],1)
 # The two blocks nearest the fireweed are partially buried into the ledge.
 slab[6:8,1]+=.298
 ext[6]*=[.84,.75,.68]
 ext[7]*=[.78,.71,.59]
 ext[2:4]*=[.94,.96,.85]
 tilt=Rotation.from_euler('xyz',rng.normal(0.,.161,slab.shape)).as_matrix()
 # Scan displacement breaks the faces of the closer stones at a finer scale.
 def stone(pos,r,angle,tess,sub):
  co,face=crags.chunks(pos,r,angle,tess,sub,.016)
  x,y,z=co.T
  bump=shoulder.field('rock_surface',x+.22*y+.37*z,-z+.62*y,1.67)
  offset=.023*bump+.043*n(x*1.2,y*1.4,z*.7)+.014*n(x*4.1,y*4.4,z*3.7)
  offset*=np.repeat(np.clip(r[:,0],0.,1.),len(co)//len(pos))
  co+=unit(co-np.repeat(pos,len(co)//len(pos),0))*offset[:,None]
  # Surface weathering has worn the sharpest corners off exposed faces.
  from scipy.sparse import csr_matrix
  i=face.ravel();j=np.roll(face,-1,1).ravel()
  counts=np.bincount(i)
  matrix=csr_matrix((1./counts[i],(i,j)),shape=(len(co),len(co)))
  for _ in range(3 if sub>1 else 1):
   co+=.416*(matrix@co-co)
  return co,face
 crags.combine([stone(origin,radius,rot_rock,31,1),stone(slab,ext,tilt,48,3)],'terrace')
 import rim
 a,b,c,d=rim.skin()
 pts=np.vstack([pts,a]);scale=np.vstack([scale,b]);rot=np.vstack([rot,c]);index=np.r_[index,d]
 dump('grove_fore',dict(co=pts.astype('f'),growth=scale.astype('f'),spin=rot.astype('f'),variant=index.astype('i')))
if __name__=='__main__':
 shoulder.patch();tundra.grass();tundra.glades();flowers();birches()

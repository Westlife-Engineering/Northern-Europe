"""Spruce fringe at the upper edge of the secondary spillway."""
import numpy as np
from scipy.spatial import cKDTree
from prepare import root,dump
from forest import Flora,unit,Z
from garden import stems
from positions import project
rng=np.random.default_rng(21573)
def spruce(idx):
 pl=Flora()
 t=np.linspace(-.093,1.,34)
 drift=rng.uniform(-.049,.064,2)
 trunk=t[:,None]*np.r_[drift,1.]
 trunk[:,:2]+=.013*np.sin(t[:,None]*rng.uniform(3.6,6.7,(1,2)))
 r=np.clip(.0182*(1.-t)**.84,.0013,.025)
 stems(pl,trunk[None,:,:],r[None,:],8,(.042,.029,.017))
 whorls=[19,23,17,18][idx]
 height=np.repeat(np.linspace(.076,.977,whorls),rng.integers(4,9,whorls))
 height+=rng.normal(.0,.011,len(height))
 m=len(height)
 rootlet=np.stack([np.interp(height,t,q) for q in trunk.T],1)
 yaw=np.arange(m)*2.39996+rng.normal(0.,.184,m)
 angle=np.stack([np.cos(yaw),np.sin(yaw),np.zeros(m)],1)
 w=[.224,.193,.24,.239][idx]
 spread=(w*rng.uniform(.57,1.28,m)*np.maximum(.024,1.-height)**.71)[:,None]
 slope=rng.normal(-.336,.174,(m,1))+height[:,None]*.331
 axis=angle+Z*slope
 u=np.linspace(.0,1.,11)[None,:,None]
 curl=np.cross(angle,Z)*rng.normal(0.,.096,(m,1))
 sag=.28*Z+curl
 branches=rootlet[:,None,:]+spread[:,None,:]*(u*axis[:,None,:]+u*(u-.92)*sag[:,None,:])
 thick=spread*np.linspace(.022,.0034,11)[None,:]
 stems(pl,branches,thick,4,(.044,.031,.021))
 tone=np.array([[.041,.076,.026],[.046,.094,.041],[.038,.068,.037],[.053,.082,.027]])[idx]
 # The lower sprays droop below bent branchlets. Multiple overlapping
 # needle-bearing tips catch the sky above the shaded undersides.
 for side in (-1.,1.):
  origins=branches[:,1:].reshape(-1,3)
  bearing=np.repeat(angle,10,0)
  tip=np.tile(np.linspace(.1,1.,10),m)[:,None]
  sideward=np.cross(bearing,Z)*side
  orientation=unit(bearing*(.27+.55*tip)+sideward-Z*rng.uniform(.12,1.14,(len(tip),1)))
  reach=np.repeat(spread,10,0)*(.48-.26*tip)*rng.uniform(.61,1.28,(len(tip),1))
  end=origins+reach*orientation
  pl.twigs(origins,end,np.clip(reach[:,0]*.039,.00046,.0017),3)
  count=7
  t2=(np.arange(count)[None,:,None]+.51)/count
  node=origins[:,None,:]+(end-origins)[:,None,:]*t2
  node=node.reshape(-1,3)
  tips=np.repeat(orientation,count,0)
  ends=unit(tips*.79+np.repeat(bearing,count,0)*.45-.24*Z+rng.normal(0.,.45,node.shape))
  extent=np.repeat(np.sqrt(reach),count,0)*rng.uniform(.064,.137,(len(node),1))
  ext=ends*extent
  edge=unit(np.cross(ends,Z))*extent*.22
  fold=np.cross(ends,edge)*.61
  co=np.stack([node,node+.42*ext+edge,node+ext,node+.69*ext-edge,node+.41*ext+fold],1)
  f=np.arange(len(node))[:,None]*5+np.array([0,1,4,4,1,2,3,2,4,3,4,0])
  c=tone*rng.uniform(.63,1.43,(len(node),1))*(.53+.83*node[:,2:])
  c=c[:,None,:]*np.array([.58,.82,1.39,.84,1.06])[None,:,None]
  pl.add(co.reshape(-1,3),f.reshape(-1,3),c.reshape(-1,3))
 pl.save('bank%d'%(10+idx))
def sites():
 d=np.load(root/'gorge.npz')
 co=d['co']
 x,y,z=co.transpose(2,0,1)
 eligible=(x>148.)&(x<206.)&(y>-35.)&(y<67.)&(z>245.)&(z<286.)&(d['steep']<.269)
 p=co[eligible]
 uv,depth=project(p,528)
 route=np.array([155.,5.,252.])
 danger=np.linalg.norm(p-route,axis=1)
 mask=(danger>11.2)&(depth>74.)&(depth<164.)
 p=p[mask];uv=uv[mask];depth=depth[mask]
 targets=[[.911,10.4],[.926,8.82],[.937,11.71],[.904,7.25],[.958,9.62],[.976,8.63],[.944,6.86],
  [.938,5.29],[.927,5.16],[.962,5.87],[.906,4.41],[.916,7.21],[.967,6.12],[.968,9.14],
  [.816,3.25],[.802,4.21],[.812,3.6]]
 positions=[];height=[]
 for u,h in targets:
  r=np.abs(uv[:,0]-u)*226.+np.abs(depth-118.)*.039+np.abs(uv[:,1]-.279)*51.
  if len(positions):
   a,j=cKDTree(positions).query(p)
   r+=np.maximum(0.,.152*(np.asarray(height)[j]+h)-a)*3.31
  i=int(np.argmin(r))
  if r[i]>13.:continue
  positions.append(p[i]);height.append(h)
 p=np.asarray(positions)
 p[:,2]-=.021*np.asarray(height)
 scales=np.asarray(height)[:,None]*rng.uniform(.87,1.12,p.shape)
 spin=rng.uniform(-1.,1.,p.shape)*[.051,.054,3.14]
 variants=rng.integers(10,14,len(p))
 dump('windbreak',dict(co=p.astype('f'),growth=scales.astype('f'),spin=spin.astype('f'),variant=variants.astype('i')))
 print('Spruce anchors',np.round(np.c_[p,scales[:,2],project(p,528)[0]],3))
if __name__=='__main__':
 for i in range(4):spruce(i)
 sites()

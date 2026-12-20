"""Twice-flooded scree terraces, boulder clusters, and strips of wet herbs."""
import numpy as np
from scipy.spatial.transform import Rotation
from prepare import root,n,ramp,dump
from shape import section,LOWER
rng=np.random.default_rng(910731)
def colonies():
 for k in ['mid','far','scrub','shelf','herb','moss']:
  data=dict(np.load(root/(('fringe_' if k in ['scrub','shelf','herb'] else 'grove_')+k+'.npz')))
  x,y,z=data['co'].T
  a,h,w,_=section(y,LOWER)
  bank=(np.abs(x-a)<w+74.)&(y>58.)&(y<649.)&(z<h+65.)
  above=(x>70.)&(x<157.)&(y>-68.)&(y<103.)&(z>33.)&(z<237.)
  colony=n(.061*x,.078*y,.038*z)+.31*n(.138*x,.146*y,.252*z)
  if k in ['mid','far']:
   keep=~bank|((colony>.66)&(rng.random(len(x))>.17))
   data['growth'][bank]*=rng.uniform(.27,.69,(np.count_nonzero(bank),1))
  elif k=='moss':
   keep=~bank|(rng.random(len(x))>.68)&(colony>.23)
  else:keep=~bank|((colony>-.04)&(rng.random(len(x))>.35))
  if k in ['far','mid']:
   # The outer valley shows the white channel between the trees.
   remote=(y>452.)&(y<1224.)&(z<h+184.)&(np.abs(x-a)<w+144.)
   keep&=~remote|((colony>-.19)&(rng.random(len(x))>.41)&(np.abs(x-a)>w+7.2))
   data['growth'][remote]*=rng.uniform(.46,.844,(np.count_nonzero(remote),1))
  keep&=~above
  dump('valley_'+k,{key:v[keep] for key,v in data.items()})

def banks():
 g=np.load(root/'gorge.npz')
 p=g['co']
 x,y,z=p.transpose(2,0,1)
 sh=g['lichen'][:,:,1]; turf=g['lichen'][:,:,0]
 a,h,w,_=section(y,LOWER)
 edge=np.abs(x-a)-w
 edge+=np.where(x>a,np.interp(y,[46.,62.,81.,96.,106.,123.],[0.,2.9,7.3,5.9,1.8,0.]),0.)
 loc=(y>53.)&(y<451.)&(edge>-1.46)&(edge<51.)&(z>h-.57)&(z<h+18.5)
 xi,yi=np.where(loc)
 x,y,z=x[loc],y[loc],z[loc]
 radius=edge[loc]
 bare=sh[loc]
 bog=turf[loc]
 variation=n(x*.11,y*.14,z*.22)+.49*n(x*.52,y*.47,z*.84)
 factors=.13+1.76*bare+.44*variation
 factors*=ramp(-1.6,1.36,radius)
 factors*=1.-.844*bog
 factors*=ramp(.52,.19,g['steep'][loc])
 # Each boulder is positioned by interpolation within its actual triangle.
 def sample(weights,count):
  likelihood=np.maximum(weights,.0).astype('d')
  ids=rng.choice(len(x),count,p=likelihood/likelihood.sum())
  i,j=xi[ids],yi[ids]
  b,c=rng.random((2,count,1))
  return p[i,j]*(1.-np.maximum(b,c))+p[i+1,j]*np.maximum(b-c,0.)+p[i,j+1]*np.maximum(c-b,0.)+p[i+1,j+1]*np.minimum(b,c)
 from crags import chunks,combine
 piles=[]
 for amount,lo,hi,tess in [(6700,.115,.31,10),(3140,.24,.68,15),(442,.68,1.18,21),(66,1.13,1.91,33)]:
  scale=np.exp(rng.uniform(np.log(lo),np.log(hi),amount))
  group=factors*(1.+ramp(13.,2.1,radius))
  group*=.54+2.*ramp(49.,66.,y)*ramp(173.,103.,y)
  centers=sample(group,amount)
  centers[:,2]-=scale*.172
  radii=scale[:,None]*rng.uniform(.76,1.23,centers.shape)*[1.,.8,.64]
  angles=rng.normal(0.,.195,centers.shape)
  angles[:,2]=rng.uniform(-2.9,2.9,amount)
  piles.append(chunks(centers,radii,Rotation.from_euler('xyz',angles).as_matrix(),tess,0,.047))
 # Fist-to-house-sized stones already stand midstream. The boulder piles
 # are concentrated on their upper, mostly exposed side, off the flow line.
 t=np.array([[22.2,110.7,3.06,2.27,1.99],[27.83,139.38,2.29,2.19,1.87],
    [39.72,151.,1.98,2.04,1.91],[37.14,188.15,1.65,1.17,.86],
    [22.64,118.66,1.79,1.61,1.19],[26.94,121.2,1.59,1.07,1.31],
    [20.91,112.2,1.51,1.46,.86],[16.12,90.9,1.57,1.26,1.17],
    [33.14,125.3,2.34,2.11,1.31],[26.17,108.22,1.95,1.52,1.17]])
 cx,cz,cw,_=section(t[:,1],LOWER)
 level=cz+.14*np.maximum(t[:,0]-cx-cw,0.)
 stone=np.c_[t[:,:2],level-.243]
 fac=Rotation.from_euler('xyz',rng.normal(0.,.24,stone.shape)).as_matrix()
 piles.append(chunks(stone,t[:,2:],fac,39,1,.025))
 combine(piles,'fans')
 herbs=sample((.067+bog)*ramp(-.44,.58,variation)*ramp(1.34,7.3,radius)*ramp(.75,.31,bare),4360)
 herbs[:,2]-=.021
 size=rng.uniform(.219,.697,(len(herbs),1))
 growth=size*rng.uniform(.74,1.12,herbs.shape)*[1.23,1.17,.81]
 spin=rng.uniform(-1.,1.,herbs.shape)*[.12,.12,3.14]
 variant=rng.integers(6,10,len(herbs))
 dump('fen',dict(co=herbs.astype('f'),growth=growth.astype('f'),spin=spin.astype('f'),variant=variant.astype('i')))

def broken():
 # The large, freshly delaminated face has no loose blocks perched on it.
 # Remove independent DTM scatter stones that intersect the new cut there.
 f=np.load(root/'crags.npz')
 co=f['co'];faces=f['faces']
 n=0
 keep=[]
 for number,vertices in [(1150,146),(3070,25),(2150,110)]:
  points=co[n:n+number*vertices].reshape(number,vertices,3)
  x,y,z=points.mean(1).T
  mask=(x>64.)&(x<155.)&(y>-83.)&(y<68.)&(z>47.)&(z<238.)
  keep.append(np.repeat(~mask,vertices))
  n+=number*vertices
 assert n==len(co)
 good=np.concatenate(keep)
 remap=np.cumsum(good,dtype=np.int32)-1
 dump('wedges',dict(co=co[good],faces=remap[faces[good[faces].all(1)]]))

if __name__=='__main__':
 colonies();banks();broken()

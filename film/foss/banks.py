"""Short arctic willow, heath, and carpets of assorted greens beside the spray."""
from prepare import dump,root,n,ramp
from forest import Flora,unit,Z
from tundra import circle,crowberry
from spray import willow
from scipy.spatial import cKDTree
import numpy as np
rng=np.random.default_rng(10577)

def herbs(pl,j):
 count=[27,17,34,22][j]
 a=rng.uniform(0.,6.28,count)
 rad=rng.uniform(.0,.21,(count,1))
 origins=rad*circle(a)-Z*.093
 stem=unit(circle(a)+Z*rng.uniform(.42,1.22,(count,1)))
 h=rng.uniform(.25,.845,(count,1))
 tips=origins+stem*h
 pl.twigs(origins,tips,rng.uniform(.0023,.0071,count),3,(.063,.101,.022))
 q=11
 start=(origins[:,None,:]+(tips-origins)[:,None,:]*np.linspace(.28,.963,q)[None,:,None]).reshape(-1,3)
 az=(a[:,None]+2.399*np.arange(q)).ravel()
 leaf=unit(circle(az)+np.repeat(stem,q,0)*.75+Z*rng.uniform(.06,.91,(len(az),1)))
 end=leaf*rng.uniform(.062,.21,(len(leaf),1))
 axis=unit(np.cross(leaf,Z))*rng.uniform(.023,.041,(len(leaf),1))
 bend=np.cross(leaf,axis)*.47
 p=np.stack([start,start+.33*end+.82*axis+bend,start+.67*end+axis+.82*bend,
  start+end,start+.68*end-axis+bend,start+.22*end-axis*.57+.63*bend,start+.39*end],1)
 k=np.arange(6)
 fa=np.arange(len(leaf))[:,None,None]*7+np.stack([k,(k+1)%6,k*0+6],1)
 base=np.array([[.071,.141,.024],[.089,.168,.038],[.041,.106,.036],[.095,.157,.046]])[j]
 c=base*rng.uniform(.51,1.57,(len(az),1))*rng.uniform(.87,1.16,(len(az),3))
 tone=c[:,None,:]*np.array([.63,.85,1.03,1.13,.91,.77,1.13])[None,:,None]
 pl.add(p.reshape(-1,3),fa.reshape(-1,3),tone.reshape(-1,3))

def modifications():
 for j in range(10):
  pl=Flora()
  if j<6:willow(pl,j)
  else:herbs(pl,j-6)
  if j<6:
   dye=np.array([[1.61,1.48,2.24],[1.32,1.51,1.77],[1.02,1.24,1.28],[1.24,1.32,1.26],[1.38,1.59,1.74],[1.17,1.18,1.32]],'f')[j]
   pl.tone=[q*dye for q in pl.tone]
  pl.save('bank%d'%j)
 water=np.load(root/'inlet.npz')
 stream=water['co']
 stream=stream[(stream[:,:,0]>-122.)&(np.abs(water['edge'])<1.62)]
 shore=cKDTree(stream[:,:2])
 groups=[]
 for k in ['spray','herb','scrub','shelf']:
  old=np.load(root/f'grove_{k}.npz')
  x,y,z=old['co'].T
  region=(x>-82)&(x<-11)&(y>-44)&(y<39)&(z>109)&(z<172)
  dump('fringe_'+k,{key:old[key][~region] for key in old.files})
  pos=old['co'][region]
  sc=old['growth'][region]
  spin=old['spin'][region]
  x,y,z=pos.T
  bank=n(x*.167,y*.17,z*.24)
  tone=n(x*.071,y*.073,z*.09)
  tint=n(x*.48,y*.68,z*.41)
  dry=bank+.38*tint+.27*tone
  gap,j=shore.query(pos[:,:2])
  low=(gap<1.54)|(z<stream[j,2]+.87)
  expose=(y>0.)&(y<24.)&(x>-64.)&(x<-36.)
  gap=gap-.91
  if k in ['spray','scrub']:
   sc[:,:2]*=.89
   sc[:,2]*=1.05
   sc*=rng.uniform(.74,1.04,sc.shape)
   sc*=ramp(-1.25,.31,dry[:,None])*.58+.46
   sc*=rng.uniform(.76,1.44,(len(x),1))
   # A scattering of fresh grey willow on the untrampled shoulder.
   salix=rng.random(len(x))<(.04+.16*ramp(-.27,.83,tone-.33*bank))
   salix&=(gap>4.13)&(y<0.)&(z>118.)
   sc[salix]*=rng.uniform(1.19,1.69,(salix.sum(),1))
   types=rng.integers(0,6,len(x))
   # Broad drooping silhouettes on the lower ledges, small pioneer plants
   # on the exposed knolls, a little pale young growth above the wet run.
   types[(dry>.38)&(tone>-.18)]=1
   types[(dry<-.16)]=2
   types[(tint<-.61)]=5
   types[salix]=rng.choice([0,1,4],salix.sum())
   use=(dry>-.88)&(rng.random(len(x))>.093)
  else:
   sc*=rng.uniform(.72,1.03,sc.shape)
   sc[:,2]*=.76
   types=rng.integers(6,10,len(x))
   types[(tone>.11)&(bank>.23)]=7
   types[tint<-.31]=8
   use=(dry>-1.06)&(rng.random(len(x))>.17)
  use&=(gap>.61*sc[:,:2].max(1))|((z>stream[j,2]+1.72)&~expose)
  spin[:,:2]+=rng.normal(0.,.114,(len(spin),2))
  groups.append((pos[use],sc[use],spin[use],types[use]))
 # Emergent low herbs break up the gaps between shrubs. Down-slope runners
 # root on the same measured and displaced bank as the upright plants.
 d=np.load(root/'cut.npz')
 pos=d['co'].reshape(-1,3)
 x,y,z=pos.T
 hit=(x>-75.)&(x<-14.)&(y>-39)&(y<32.)&(z>110)&(z<167.)
 hit&=d['steep'].ravel()<.53
 x,y,z=pos[hit].T
 patch=n(x*.177,y*.221,z*.163)
 detail=n(x*.77,y*.65,z*.44)
 wet=patch+.60*detail+.28*n(x*.071,y*.054,z*.127)
 gap,j=shore.query(pos[hit,:2])
 take=(wet>.07)&(rng.random(len(j))<.78)
 take&=(gap>1.14)&((z>stream[j,2]+1.63)|(gap>2.71))
 take&=~((y>3.)&(y<21.)&(x>-64.)&(x<-33.))
 pos=pos[hit][take].copy()
 pos[:,2]-=.026
 sc=rng.uniform(.17,.66,(len(pos),1))*rng.uniform(.76,1.28,pos.shape)*[1.08,1.05,.76]
 tilt=rng.uniform(-1.,1.,pos.shape)*[.28,.28,3.14]
 typ=rng.integers(6,10,len(pos))
 groups.append((pos,sc,tilt,typ))
 dump('bank_sites',dict(zip(['co','growth','spin','variant'],[np.concatenate(v).astype('i' if i==3 else 'f') for i,v in enumerate(zip(*groups))])))
if __name__=='__main__':modifications()

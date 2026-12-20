"""Sedges, moss cover, creeping heather and small alpine shrubs around the deck."""
import numpy as np
from forest import Flora,unit,Z
from ledge import line,blend,surface
from shoulder import floor,lane
from prepare import ramp,n,dump
rng=np.random.default_rng(31841)
def points(count):
 x=rng.uniform(-25.,17.1,count)
 d=rng.uniform(-5.,4.37,count)
 y=line(x)+d
 gap=lane(x,d)
 z,_,rim,_=surface(x,y)
 v=blend(x,y,rim)
 return x,y,gap,rim,v
def circle(a):
 return np.stack([np.cos(a),np.sin(a),np.zeros_like(a)],-1)
def arched(orig,direction,length,halfwidth,lean,curve,twist,knots):
 # A growing tip bends with the wind and under the weight of seed. Integrate
 # locally rather than moving the end of an otherwise straight blade.
 t=np.linspace(.0,1.,knots)
 wave=twist[:,None]*t
 e=np.cross(Z,direction)
 side=direction[:,None,:]*np.cos(wave[:,:,None])+e[:,None,:]*np.sin(wave[:,:,None])
 tangent=np.cross(Z,side)
 pitch=lean[:,None]+curve[:,None]*t**1.38
 v=side*np.sin(pitch[:,:,None])+Z*np.cos(pitch[:,:,None])
 d=np.cumsum((v[:,:-1]+v[:,1:])*.5,axis=1)
 centers=np.concatenate([np.zeros_like(d[:,:1]),d],1)*length[:,None,None]/(knots-1)+orig[:,None,:]
 # Keep the edge broadest just above soil. Flatten, then progressively twist.
 width=halfwidth[:,None]*np.array([.73,.96,1.,.91,.77,.48,.16,.018] if knots==8 else [.66,1.,.78,.40,.02])
 slant=twist[:,None]*np.sqrt(t)[None,:]*1.77
 plane=tangent*np.cos(slant[:,:,None])+np.cross(tangent,v)*np.sin(slant[:,:,None])
 pts=(centers[:,:,None,:]+plane[:,:,None,:]*width[:,:,None,None]*np.array([-1.,1.])[None,None,:,None])
 k=len(length)
 i=np.arange(k)[:,None,None]*(2*knots)+np.arange(knots-1)[None,:,None]*2
 fa=(i+np.array([0,1,2,1,3,2])).reshape(-1,3)
 return pts.reshape(-1,3),fa,centers
def grass():
 x,y,gap,rim,v=points(31500)
 clump=n(x*1.25,y*1.01,x*0+.47)
 shade=n(x*.62,y*.55,x*0+.08)
 variation=n(x*3.7,y*2.9,y*0+.12)
 active=(gap>.016)&(rim<.40)&(v>.99)
 threshold=np.where(y>line(x),.144,.047)
 active&=(gap>threshold)
 near=ramp(-5.,10.,x)
 prob=(.045+.62*near)*ramp(-1.64,-.04,clump+.42*variation)
 active&=rng.random(len(x))<prob
 x,y,gap,shade,clump=[a[active] for a in (x,y,gap,shade,clump)]
 patch=rng.uniform(.069,.365,len(x))
 patch*=.51+.78*ramp(-.56,1.11,shade+.46*clump)
 patch*=.39+.64*ramp(.002,.35,gap)
 seed=rng.uniform(0.,1.,len(x))
 k=14
 x,y,gap,shade,clump,patch,seed=[np.repeat(z,k) for z in (x,y,gap,shade,clump,patch,seed)]
 a=rng.uniform(0,2*np.pi,len(x))
 radius=rng.uniform(.002,.068,len(x))
 x+=radius*np.cos(a);y+=radius*np.sin(a)
 roots=np.stack([x,y,floor(x,y)],1)
 roots[:,2]-=rng.uniform(.008,.022,len(x))
 wind=circle(.67+.84*shade)
 direction=unit(circle(a+rng.normal(.0,.26,len(x)))+.35*wind)
 size=np.clip(patch*rng.uniform(.56,1.44,len(x)),.048,.69)
 upright=rng.random(len(x))<.09
 lean=rng.uniform(.014,.65,len(x))+.16*radius/.068
 lean[upright]*=.24
 # Each tuft contains upright stems, folded lateral blades and older leaves.
 curve=np.clip(rng.normal(1.16,.62,len(x))+.6*(seed>.91),.25,2.38)
 curve[upright]*=.32
 twist=rng.uniform(-.92,.92,len(x))
 width=rng.uniform(.00072,.00260,len(x))*(.78+.48*seed)
 width[upright]*=.65
 co,fa,centers=arched(roots,direction,size,width,lean,curve,twist,8)
 green=(.93+.37*ramp(-.81,.94,clump))[:,None]*np.array([.086,.214,.039])
 color=green*rng.uniform(.70,1.34,roots.shape)
 color+=ramp(.62,.97,seed)[:,None]*np.array([.057,.017,.017])
 old=rng.random(len(x))**7
 color=color*(1.-old[:,None])+old[:,None]*np.array([.303,.218,.091])
 bright=np.repeat(np.array([.19,.45,.69,.85,.99,1.13,1.25,1.22]),2)
 pigment=(color[:,None,:]*bright[None,:,None]).reshape(-1,3)
 phase=x*1.52+.63*y+seed*.32
 amount=(size/.44)**1.18
 weight=np.repeat(amount[:,None]*np.linspace(.0,1.,8)[None,:]**1.72,2,1)
 dump('grass',dict(co=co.astype('f'),faces=fa.astype('i'),pigment=pigment.astype('f'),weight=weight.ravel().astype('f'),phase=np.repeat(phase,16).astype('f')))
 sprout=upright&(size>.217)&(seed<.84)
 drops(centers[sprout],phase[sprout],amount[sprout],seed[sprout])
def drops(centers,phase,amount,seed):
 # Loose panicles growing out of the tip, their entire shape follows the stem.
 pl=Flora();k=len(centers)
 o=centers[:,-1,:]
 axis=unit(o-centers[:,-2,:]+rng.uniform(-.008,.008,o.shape))
 stem=axis*rng.uniform(.047,.142,(k,1))
 pl.twigs(o,o+stem,np.full(k,.00052),3,(.213,.205,.068))
 factor=[6]
 color=np.where((seed<.21)[:,None],np.array([.238,.122,.125]),np.array([.384,.326,.157]))
 j=9
 angle=(rng.uniform(0.,6.28,(k,1))+2.399*np.arange(j)).ravel()
 t=np.linspace(.28,1.,j)
 size=(1.32-t*.8)[None,:,None]
 roots=(o[:,None,:]+stem[:,None,:]*t[None,:,None]).reshape(-1,3)
 dirn=unit(np.repeat(axis,j,0)+circle(angle)*rng.uniform(.33,1.16,(k*j,1)))
 end=roots+dirn*rng.uniform(.017,.036,(k*j,1))*np.tile(size[0],(k,1))
 pl.twigs(roots,end,np.full(len(end),.00026),3,(.256,.202,.087));factor.append(6*j)
 side=.00132*unit(np.cross(dirn,circle(angle-.65)))
 fwd=dirn*rng.uniform(.006,.017,(k*j,1))
 co=np.stack([end,end+.41*fwd+side,end+fwd,end+.38*fwd-side],1)
 f=np.arange(len(end))[:,None]*4+np.array([0,1,2,2,3,0])
 pl.add(co.reshape(-1,3),f.reshape(-1,3),np.repeat(color,4*j,axis=0));factor.append(4*j)
 def repeat(q):return np.concatenate([np.repeat(q,t) for t in factor]).astype('f')
 dump('seedheads',dict(co=np.concatenate(pl.co),faces=np.concatenate(pl.faces),pigment=np.concatenate(pl.tone),phase=repeat(phase),weight=repeat(amount)))
def carpet(pl,j):
 # A small radial tussock spreads over the shoulder. All dimensions are metres.
 k=52
 a=rng.uniform(0.,np.pi*2,k)
 radius=rng.uniform(.0,.011,k)
 roots=circle(a)*radius[:,None]-.012*Z
 wet=j%2
 length=rng.uniform(.043,.179,k)*(1.+.17*wet)
 width=rng.uniform(.00078,.00202,k)
 pitch=rng.uniform(.11,.79,k)
 hang=rng.uniform(.43,1.96,k)
 co,fa,_=arched(roots,circle(a),length,width,pitch,hang,rng.normal(.0,.46,k),5)
 base=np.array([.116,.184,.046]) if wet else np.array([.105,.188,.026])
 color=base*rng.uniform(.49,1.19,(k,1))*rng.uniform(.78,1.26,(k,3))
 color+=rng.uniform(0.,1.,(k,1))**4*np.array([.135,.076,.044])
 bright=np.repeat([.12,.49,.75,.96,1.19],2)
 pl.add(co,fa,(color[:,None,:]*bright[None,:,None]).reshape(-1,3))
def crowberry(pl,j):
 # A few short runners bear densely spaced, variably faded oval leaves.
 k=11
 origins=np.zeros((k,3))-.025*Z
 a=rng.uniform(0.,6.28,k)
 lean=unit(circle(a)+Z*rng.uniform(.34,1.79,(k,1)))
 length=rng.uniform(.056,.174,(k,1))
 ends=origins+lean*length
 pl.twigs(origins,ends,rng.uniform(.00068,.00261,k),4,(.086,.041,.018))
 m=8
 anchor=(origins[:,None,:]+(lean*length)[:,None,:]*np.linspace(.21,.94,m)[None,:,None]).reshape(-1,3)
 phase=(a[:,None]+np.arange(m)*2.399).ravel()
 q=unit(np.repeat(lean,m,0)*.64+circle(phase)+.50*Z)
 tip=anchor+q*rng.uniform(.013,.057,(len(anchor),1))
 pl.twigs(anchor,tip,np.full(len(tip),.00075),3,(.084,.051,.018))
 r=5
 anchor=(anchor[:,None,:]+(tip-anchor)[:,None,:]*np.linspace(.24,1.,r)[None,:,None]).reshape(-1,3)
 count=len(anchor)
 flame=(phase[:,None]+np.arange(r)*2.399).ravel()
 vector=unit(.43*np.repeat(q,r,0)+circle(flame)+Z*rng.uniform(-.35,.85,(count,1)))
 length=rng.uniform(.008,.022,(count,1))
 width=length*unit(np.cross(vector,Z))*rng.uniform(.223,.417,(count,1))
 fwd=vector*length
 fold=.17*length*unit(np.cross(vector,width))
 phi=np.arange(12)*np.pi/6.
 t=(1.-np.cos(phi))*.5
 curl=np.sin(phi)**2*.78+.46*t**2
 plane=anchor[:,None,:]+fwd[:,None,:]*t[None,:,None]+width[:,None,:]*np.sin(phi)[None,:,None]
 plane+=fold[:,None,:]*curl[None,:,None]
 outline=np.concatenate([plane,(anchor+.46*fwd-.18*fold)[:,None,:]],1)
 ii=np.arange(12)
 fa=np.arange(count)[:,None,None]*13+np.stack([ii,(ii+1)%12,ii*0+12],1)
 palette=np.array([[.064,.159,.032],[.058,.14,.051],[.065,.146,.021],[.092,.197,.037]])
 color=palette[j%4]*rng.uniform(.42,1.31,(count,1))*rng.uniform(.81,1.16,(count,3))
 color+=rng.random((count,1))**(5+j%4)*[.114,.018,.012]
 tone=color[:,None,:]*np.r_[.63+.47*t+.18*np.sin(phi),1.22][None,:,None]
 pl.add(outline.reshape(-1,3),fa.reshape(-1,3),tone.reshape(-1,3))
def glades():
 for j in range(10):
  pl=Flora()
  if j<6:carpet(pl,j)
  else:crowberry(pl,j)
  pl.save(f'hero{11+j}')
 x,y,gap,rim,v=points(101000)
 age=n(x*.76,y*.61,x*0+.47)
 close=ramp(-19.,10.,x)
 spread=n(x*3.14,y*3.22,x*0+.21)
 prob=ramp(-.13,.18,gap)*(.027+.66*close)*ramp(-1.46,.21,.56*spread+.41*age)
 prob*=ramp(.71,.16,rim)*ramp(.75,.99,v)
 prob*=np.where((y>line(x))&(gap<.146),.0,1.)
 keep=rng.random(len(x))<prob
 x,y,gap,age,spread=[s[keep] for s in (x,y,gap,age,spread)]
 z=floor(x,y)
 co=np.stack([x,y,z],1)
 scrub=rng.random(len(x))<(.028+.366*ramp(-.44,.82,age+.49*spread))
 size=rng.uniform(.57,1.41,len(x))*(.7+.46*ramp(.01,.38,gap))
 size[scrub]*=1.17
 growth=size[:,None]*rng.uniform(.83,1.22,co.shape)
 tilt=rng.normal(.0,.17,co.shape)
 tilt[:,2]=rng.uniform(-3.14,3.14,len(x))
 co[:,2]-=.002*size
 types=np.where(scrub,rng.integers(41,45,len(x)),rng.integers(35,41,len(x)))
 dump('grove_cover',dict(co=co.astype('f'),growth=growth.astype('f'),spin=tilt.astype('f'),variant=types.astype('i')))
if __name__=='__main__':
 grass();glades()

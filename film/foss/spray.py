"""Willows, prostrate juniper and wet heaths around the last upper bend."""
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
from forest import Flora,unit,Z
from prepare import root,n,dump,ramp
from tundra import circle
from garden import stems
rng=np.random.default_rng(731903)

def willow(pl,idx):
 # One windward tree may produce a sparse break, a spreading crown, or
 # long pendulous sprays. All shoots belong to the same branching skeleton.
 k=[3,5,7,2,4,5][idx]
 size=[1.,.76,.407,.65,.92,.44][idx]
 lean=[.34,.67,.94,.46,.59,.91][idx]
 a=rng.uniform(0.,6.28,(k,))
 heading=circle(a)
 rate=np.linspace(0.,1.,14)[None,:,None]
 drift=np.array([.36,.39,0.])+.7*heading
 wind=Z*size+lean*drift*rng.uniform(.61,1.17,(k,1))
 axes=rate*wind[:,None,:]+.076*np.sin(rate*3.91)*heading[:,None,:]
 axes*=rng.uniform(.72,1.23,(k,1,1))
 axes+=rng.normal(0.,.014,axes.shape)
 axes[:,:,2]-=.031
 axes[:,0,:]=-.137*Z
 widths=rng.uniform(.011,.018,(k,1))*np.linspace(1.,.101,14)[None,:]
 stems(pl,axes,widths,7,(.091,.068,.042))
 count=11
 choice=np.arange(k)[:,None]*14+rng.integers(3,14,(k,count))
 origin=axes.reshape(-1,3)[choice.ravel()]
 direction=circle((a[:,None]+2.399*np.arange(count)).ravel())
 top=np.repeat(wind,count,axis=0)
 lateral=unit(direction+top*.72+rng.normal(0,.20,origin.shape))
 length=rng.uniform(.086,.337,(len(origin),1))
 ends=origin+lateral*length
 pl.twigs(origin,ends,rng.uniform(.0012,.0043,len(origin)),4,(.084,.051,.033))
 order=5
 shoots=(ends[:,None,:]-lateral[:,None,:]*length[:,None,:]*np.linspace(.0,.84,order)[None,:,None]).reshape(-1,3)
 vector=unit(rng.normal(0.,.68,shoots.shape)+np.repeat(lateral,order,axis=0)+Z*.28)
 age=rng.uniform(.076,.283,(len(shoots),1))
 curve=np.linspace(0.,1.,8)[None,:,None]
 bend=Z*rng.uniform(.033,.81,(len(shoots),1))
 tips=shoots[:,None,:]+age[:,None,:]*(curve*vector[:,None,:]-curve**2*bend[:,None,:])
 stems(pl,tips,np.broadcast_to(np.linspace(.00188,.00045,8),(len(shoots),8)),3,(.085,.074,.032))
 heading=np.gradient(tips,axis=1)
 nodes=tips[:,1:].reshape(-1,3)
 shaft=unit(heading[:,1:].reshape(-1,3))
 around=(rng.uniform(-3.14,3.14,(len(shoots),1))+np.arange(7)*2.399).ravel()
 across=unit(np.cross(shaft,[1.,0.,0.]))
 fwd=unit(.65*shaft+across*np.cos(around[:,None])+np.cross(shaft,across)*np.sin(around[:,None])-.16*Z)
 side=unit(np.cross(fwd,Z+rng.normal(0,.29,nodes.shape)))
 length=rng.uniform(.023,.058,(len(nodes),1))
 width=length*rng.uniform(.163,.31,(len(nodes),1))
 lead=length*fwd
 rim=width*side
 shear=unit(np.cross(side,fwd))*length*.156
 # Asymmetric leaf with a slightly curled rolled edge and a raised vein.
 phi=np.arange(14)*np.pi/7.
 t=(1.-np.cos(phi))*.5
 w=np.sin(phi)*np.clip(1.-.18*t,0.,1.)
 plane=nodes[:,None,:]+lead[:,None,:]*t[None,:,None]+rim[:,None,:]*w[None,:,None]
 plane+=shear[:,None,:]*(.66*np.sin(phi)**2+.51*t)[None,:,None]
 ridge=nodes+.48*lead-.135*shear
 co=np.concatenate([plane,ridge[:,None,:]],axis=1)
 i=np.arange(14)
 faces=np.arange(len(nodes))[:,None,None]*15+np.stack([i,(i+1)%14,i*0+14],1)
 tint=np.array([[.036,.094,.028],[.067,.129,.045],[.074,.117,.014],[.105,.147,.022],[.102,.142,.043],[.088,.11,.034]])[idx]
 color=tint*rng.uniform(.63,1.45,(len(nodes),1))
 color+=rng.random((len(nodes),1))**9*np.array([.116,.052,.018])
 shade=color[:,None,:]*np.r_[.66+.49*t+.12*np.sin(phi),1.27][None,:,None]
 pl.add(co.reshape(-1,3),faces.reshape(-1,3),shade.reshape(-1,3))

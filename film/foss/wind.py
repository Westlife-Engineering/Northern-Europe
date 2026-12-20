"""Rooted film grass and flower stems, with analytic damped response to gusts.

All poses depend only on time and the authored rest shape. Shuffled frame
blocks, reverse seeks and single-frame reprints therefore give the same pose.
The gust frequencies and spreading directions are artistic approximations.
"""
import numpy as np
from pathlib import Path

def _length(v):
 return np.sqrt(np.einsum('...i,...i->...',v,v))
def _unit(v):
 return v/np.maximum(1.e-12,_length(v))[...,None]
def _cross(a,b):
 return np.stack([a[...,1]*b[...,2]-a[...,2]*b[...,1],
                  a[...,2]*b[...,0]-a[...,0]*b[...,2],
                  a[...,0]*b[...,1]-a[...,1]*b[...,0]],-1)
def _turn(v,k,q):
 # Rodrigues' formula using the cross product of two unit directions.
 # When there is no bend, return the original cross-section exactly.
 u=_cross(k,v)
 return u+_cross(k,u)*q[...,None]

def _terrain(p,d):
 # Spatially filter the slope over 0.7 and 1.4 m. Individual pebbles
 # must not kink the wind over an otherwise uniform meadow.
 xs,ts,co=d
 x,y=p[:,:2].T
 def floor(a,b):
  row=np.interp(b-np.interp(a,xs,co[0,:,1])+ts[0],ts,np.arange(len(ts)))
  col=np.interp(a,xs,np.arange(len(xs)))
  i=np.minimum(row.astype(int),len(ts)-2);j=np.minimum(col.astype(int),len(xs)-2)
  v=row-i;u=col-j;z=co[:,:,2]
  return (z[i,j]*(1-np.maximum(u,v))+z[i+1,j+1]*np.minimum(u,v)+
      z[i,j+1]*np.maximum(u-v,0.)+z[i+1,j]*np.maximum(v-u,0.))
 dx=dy=0.
 for h in (.35,.71):
  dx=dx+(floor(x+h,y)-floor(x-h,y))/(4.*h)
  dy=dy+(floor(x,y+h)-floor(x,y-h))/(4.*h)
 return _unit(np.stack([-np.clip(dx,-.72,.72),-np.clip(dy,-.72,.72),np.ones(len(p))],1)).astype('f')

def _gust(roots,length,phase,amplitude,d,herb):
 # Exact steady-state response of a damped oscillator to four sinusoidal
 # loads. Short stems turn sooner. A common wave sweeps all species.
 x,y=roots[:,:2].T
 freq=1.04+(1.03 if herb else 1.42)*np.clip(1.-length/.82,0.,1.)**1.53
 omega0=2.*np.pi*freq
 damping=.549+.073*np.cos(.91*x-.43*y)
 omega=np.array([3.1,5.7,2.74,7.48],dtype='f')
 r=omega[None,:]/omega0[:,None]
 drag=2.*damping[:,None]*r
 real=1.-r*r
 gain=1./np.sqrt(real*real+drag*drag)
 lag=np.arctan2(drag,real)
 angles=np.stack([phase,1.7*phase,.78*phase+np.pi*.5,-2.87*phase],1)+lag
 normal=_terrain(roots,d)
 # The mean breeze follows the plateau, and its dominant gust travels
 # in the same direction. The cross-slope components break up synchrony.
 yaw=.397+.067*np.sin(.71*x-.21*y)
 axis=np.stack([np.cos(yaw),np.sin(yaw),x*0.],1)
 axis=_unit(axis-np.sum(axis*normal,axis=1,keepdims=True)*normal)
 side=_cross(normal,axis)
 amp=amplitude[:,None]
 primal=(axis*amp).astype('f')
 cross=(side*amp).astype('f')
 return (omega,angles.astype('f'),gain.astype('f'),primal,cross,normal,
         freq.astype('f'),damping.astype('f'))

def force(model,t):
 omega,angles,gain,primal,cross=model[:5]
 a,b,c,d=(gain*np.sin(angles-omega*t)).T
 return primal*(.176+.913*a+.334*b)[:,None]+cross*(.46*c+.199*d)[:,None]

def _chain(points,phase,weights,amplitude,d,herb=False):
 axis=points.mean(2,dtype='d')
 root=axis[:,0,:]
 dif=np.diff(axis,axis=1).astype('f')
 lengths=_length(dif)
 assert np.all(lengths>.0001)
 old=dif/lengths[:,:,None]
 original=(points-axis[:,:,None,:]).astype('f')
 model=_gust(root,lengths.sum(1),phase,amplitude,d,herb)
 return dict(points=points,axis=axis,delta=dif,old=old,length=lengths,
   step=np.diff(weights,axis=1).astype('f'),lateral=original,gust=model)

def _bend(rig,t):
 # Project the driven segment tangents onto their rest-length spheres.
 # Integrate the differences from the root to avoid cancellation errors
 # from the absolute elevation of the plateau.
 driven=rig['delta']+rig['step'][:,:,None]*force(rig['gust'],t)[:,None,:]
 new=_unit(driven)
 move=np.empty(rig['axis'].shape,dtype='f')
 move[:,0]=0.
 np.cumsum(new*rig['length'][:,:,None]-rig['delta'],axis=1,out=move[:,1:])
 k=np.zeros_like(move)
 k[:,1:]=_cross(rig['old'],new)
 q=np.full(move.shape[:2],.5,dtype='f')
 q[:,1:]=1./(1.+np.einsum('...i,...i->...',rig['old'],new))
 tip=rig['points']
 out=tip.copy()
 # A ribbon has just two folded edges. Transport its transverse offset
 # once, applying opposite rotations to the two sides.
 if tip.shape[2]==2:
  offset=_turn(rig['lateral'][:,:,0],k,q)
  out[:,:,0]+=move+offset
  out[:,:,1]+=move-offset
 else:
  out+=move[:,:,None,:]+_turn(rig['lateral'],k[:,:,None,:],q[:,:,None])
 return out,move,k,q

def _flowers(data,d):
 # Recover the ring and cluster order authored by garden.flowers().
 # A leaf or a pedicel with its petals receives one rigid rotation and
 # translation from its own attachment. Stalk rings remain five-sided.
 phase=data['phase']
 groups=np.r_[0,np.where(np.diff(phase)!=0.)[0]+1,len(phase)]
 begins=groups[:-1][np.diff(groups)==95]
 count=len(begins)
 points=data['co']
 index=begins[:,None,None]+np.arange(95).reshape(19,5)
 stem=points[index]
 heights=stem.mean(2,dtype='d')[:,:,2]
 u=np.clip((heights-heights[:,0:1]-.017)/.616,0.,1.)
 weights=u*u*(3.-2.*u)
 root=stem[:,0].mean(axis=1,dtype='d')
 phase0=root[:,0]*1.52+.63*root[:,1]+.153
 chain=_chain(stem,phase0,weights,np.full(count,.029),d,True)
 order=np.argsort(phase[begins]);key=phase[begins][order]
 assert np.min(np.diff(key))>0.
 parent=order[np.searchsorted(key,phase)]
 assert np.array_equal(key[np.searchsorted(key,phase)],phase)
 # Compute one continuous coordinate along the 18 stem segments for
 # each attached object. Leaves spring from an exact ring, while flower
 # clusters project onto the straight upper part of the stem.
 pos=np.zeros(len(phase),dtype='d')
 run=groups[:-1]
 ends=np.diff(groups)
 for first,length in zip(run,ends):
  if length==95:continue
  j=parent[first]
  if length in [240,144]:
   slots=np.linspace(2,10,length//24).astype(int)
   pos[first:first+length]=np.repeat(slots,24)
  elif length in [102,476]:
   # Pedicels and corresponding four-petalled blooms share their base.
   if length==102:
    base=points[first:first+length].reshape(17,2,3,3)[:,0].mean(1,dtype='d')
    p0=chain['axis'][j,0]
    arm=chain['axis'][j,-1]-p0
    anchor=np.clip((base-p0)@arm/(arm@arm)*18.,0.,18.)
    pos[first:first+length]=np.repeat(anchor,6)
   else:
    # Locate the correct earlier pedicel run by flower identity.
    idx=run[(ends==102)&(parent[run]==j)]
    assert len(idx)==1
    start=idx[0]
    pos[first:first+length]=np.repeat(pos[start:start+102:6],28)
  elif length in [16,40,72]:
   pos[first:first+length]=18.
  else:raise ValueError('Unexpected flowering plant group')
 start=np.minimum(pos.astype('i'),17)
 blend=(pos-start).astype('f')[:,None]
 a=parent*19+start
 axis=chain['axis'].reshape(-1,3)
 offset=(points-(axis[a]*(1.-blend)+axis[a+1]*blend)).astype('f')
 return (chain,index,points,a,blend,offset)

def blades(data):
 g=data['grass'];s=data['seedheads']
 terrain=np.load(Path('work/foss/garden.npz'))
 d=terrain['xs'],terrain['ts'],terrain['co']
 points=g['co'].reshape(-1,8,2,3)
 weights=g['weight'].reshape(-1,16)[:,::2]
 phase=g['phase'][::16]
 rig=_chain(points,phase,weights,phase*0.+.031,d)
 # The seed panicles are stored as three batches (stalk, twigs, grain).
 # Bind each entire panicle to the last tangent of its parent blade.
 count=len(s['co'])//96
 key={(a,h):i for i,(a,h) in enumerate(zip(phase,weights[:,-1]))}
 stem=np.array([key[(a,h)] for a,h in zip(s['phase'][:count*6:6],s['weight'][:count*6:6])])
 com=s['co'][:count*6].reshape(-1,2,3,3)[:,0].mean(axis=1,dtype='d')
 assert np.max(_length(com-rig['axis'][stem,-1]))<.0001
 parents=np.concatenate([np.repeat(stem,width) for width in (6,54,36)])
 offset=(s['co']-rig['axis'][parents,-1]).astype('f')
 herbs=_flowers(data['flowers'],d)
 return rig,(s['co'],parents,offset),herbs

def deform(setup,frame):
 grass,panicles,herbs=setup
 t=frame/24.
 out,shift,k,q=_bend(grass,t)
 raw,index,v=panicles
 heads=raw+shift[index,-1]+_turn(v,k[index,-1],q[index,-1])
 petals,order,points,a,weight,offset=herbs
 stem,delta,axis,s=_bend(petals,t)
 vec=delta.reshape(-1,3)
 u=axis.reshape(-1,3)
 motion=vec[a]+weight*(vec[a+1]-vec[a])
 rot=u[a]+weight*(u[a+1]-u[a])
 # Interpolate rotation coordinates only within a rigid attachment.
 q=1./(1.+np.sqrt(np.maximum(0.,1.-np.einsum('ij,ij->i',rot,rot))))
 flat=points+motion+_turn(offset,rot,q)
 flat[order]=stem
 return dict(grass=out.reshape(-1,3),seedheads=heads,flowers=flat)

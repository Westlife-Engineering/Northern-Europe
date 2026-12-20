"""Check the actual free and rooted ends of every foreground stalk in metres."""
from pathlib import Path
from time import monotonic
import numpy as np
import wind

root=Path('work/foss')
data={name:dict(np.load(root/(name+'.npz'))) for name in ['grass','seedheads','flowers']}
setup=wind.blades(data)
rig,head,plant=setup
def norm(v):
 return np.linalg.norm(v,axis=-1)
def span(v):
 return norm(np.diff(v,axis=1)).sum(1)
def summarize(x,label):
 print(label,np.round(np.percentile(x,[0,50,95,99,100]),8))
def shape(vertices):
 g=vertices['grass'].reshape(-1,8,2,3).mean(2,dtype='d')
 f=vertices['flowers'][plant[1]].mean(2,dtype='d')
 count=len(head[0])//96
 # One axial stalk, nine side branches and nine grains per panicle.
 p=vertices['seedheads'].astype('d')
 stem=p[:6*count].reshape(count,2,3,3).mean(2)
 forks=p[6*count:60*count].reshape(count,9,2,3,3).mean(3)
 seed=p[60*count:].reshape(count,9,4,3)
 return g,f,stem,forks,seed
def attachments(v):
 g,f,axis,branches,seed=v
 stem_tip=axis[:,1]
 stem_root=axis[:,0]
 stem_growth=stem_tip-stem_root
 join=norm(g[head[1][:6*len(axis):6],-1]-stem_root)
 anchors=stem_root[:,None,:]+np.linspace(.28,1.,9)[None,:,None]*stem_growth[:,None,:]
 fork_gap=norm(branches[:,:,0]-anchors)
 grain_gap=norm(seed[:,:,0]-branches[:,:,1])
 return np.array([join.max(),fork_gap.max(),grain_gap.max()])
def flower_gap(raw,stem):
 phase=data['flowers']['phase']
 runs=np.r_[0,np.where(np.diff(phase)!=0.)[0]+1,len(phase)]
 length=np.diff(runs)
 start=runs[:-1]
 leaves=[];contacts=[]
 identifiers={phase[i]:j for j,i in enumerate(start[length==95])}
 for width in [240,144]:
  ids=start[length==width]
  j=[identifiers[phase[idx]] for idx in ids]
  groups=raw[ids[:,None]+np.arange(width)].reshape(len(j),-1,8,3,3)
  center=groups[:,:,0,[0,2]].mean(2,dtype='d')
  ring=np.linspace(2,10,width//24).astype(int)
  leaves.append(norm(center-stem[j][:,ring]).max())
 ids=start[length==102]
 pedicel=raw[ids[:,None]+np.arange(102)].reshape(len(ids),17,2,3,3).mean(3,dtype='d')
 ids=start[length==476]
 petals=raw[ids[:,None]+np.arange(476)].reshape(len(ids),17,4,7,3)
 contacts.append(norm(pedicel[:,:,1,None,:]-petals[:,:,:,0]).max())
 for width in [40,72]:
  ids=start[length==width]
  j=[identifiers[phase[idx]] for idx in ids]
  rim=raw[ids[:,None]+np.arange(width)].reshape(len(ids),-1,8,3)
  contacts.append(norm(stem[j,-1,None,:]-rim[:,:,0]).max())
 return np.r_[max(leaves),max(contacts)]
def print_damping(model):
 omega,_,gain,_,_,normal,freq,zeta=model
 decay=1./(zeta*2*np.pi*freq)
 assert zeta.min()>0 and zeta.max()<1.
 for signal,name in zip([freq,zeta,decay,gain],['natural Hz','damping ratio','decay time s','transfer gain']):
  summarize(signal,name)
 tangent=np.array([wind.force(model,t) for t in [.0,.9,1.8,3.07,4.14,5.92,6.45,7.2]])
 err=np.max(np.abs(np.einsum('ijk,jk->ij',tangent,normal)))
 assert err<1.e-6
 print('Slope plane orthogonality residual',err)
old=shape({name:d['co'] for name,d in data.items()})
lengths=[span(old[0]),span(old[1])]
for target in (rig,plant[0]):print_damping(target['gust'])
print('Rest panicle gap mm',attachments(old)*1000.)
errors=[];length_error=[];begin=monotonic()
chosen={};tips=[];hist=[]
for frame in range(1,175):
 pose=wind.deform(setup,frame)
 body=shape(pose)
 if frame in [1,76,131,174]:chosen[frame]={k:v.copy() for k,v in pose.items()}
 for fresh,baseline in zip(body[:2],old[:2]):assert np.array_equal(fresh[:,0],baseline[:,0])
 errors.append(np.r_[attachments(body),flower_gap(pose['flowers'],body[1])])
 length_error.append([np.abs(span(v)/q-1.) for v,q in zip(body[:2],lengths)])
 tips.append(body[0][:,-1].copy())
 # The last grain point of a whole panicle rotates with its parent blade.
 hist.append(np.abs(norm(body[4][:,-1,2]-body[2][:,0])-norm(old[4][:,-1,2]-old[2][:,0])))
 if frame%48==0:print(frame,'frames',round(monotonic()-begin,2),'s',flush=True)
max_gap=np.max(errors,axis=0)*1000.
print('Absolute maximum gaps mm, stem / panicle branches / grain / leaves / blooms',max_gap)
assert np.all(max_gap<.05)
summarize(np.asarray(hist)*1000.,'Seed-axis-to-grain length change mm')
for i,label in enumerate(['grass','flowers']):
 e=np.array([v[i] for v in length_error])
 summarize(e*100.,label+' arc length error %')
 assert e.max()<.0005
for frame in [174,76,131,1,76]:
 replay=wind.deform(setup,frame)
 for key in replay:assert np.array_equal(replay[key],chosen[frame][key])
 print('Replay exact',frame)
v=np.diff(np.array(tips),axis=0)*24.
summarize(norm(v),'tip speed m/s')
summarize(norm(np.diff(v,axis=0)*24.),'tip acceleration m/s²')
print('PASS',round(monotonic()-begin,2),'s')

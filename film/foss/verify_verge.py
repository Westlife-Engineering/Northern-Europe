"""Numerical preflight for the walking shot without touching the renderer."""
import numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
from shoulder import floor,line,lane
from forest import unit
root=Path('work/foss')
def load(k):
 return np.load(root/(k+'.npz'))
for k in ['garden','puddle','grit','slate','grass','seedheads','flowers','rim','terrace','grove_cover','grove_fore']+[f'hero{i}' for i in range(21)]:
 data=load(k)
 co=data['co'].reshape(-1,3)
 for key in data.files:
  assert np.isfinite(data[key]).all(),(k,key)
 if 'faces' in data:
  f=data['faces']
  assert f.max()<len(co) and f.min()>=0, k
  if k in ['grass','flowers','seedheads','rim','terrace','slate']:
   a,b,c=co[f].transpose(1,0,2)
   area=np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5
   print(k,len(co),len(f),'degenerate',np.sum(area<1e-11),'triangles smaller than 1 mm²',np.sum(area<1e-6))
 if 'weight' in data:
  assert len(co)==len(data['weight'])==len(data['phase'])
  assert data['weight'].min()>=0
 if 'variant' in data:
  assert data['variant'].min()>=0 and data['variant'].max()<45
 if k=='puddle':
  wet=data['depth']>.0006
  print('pond depth max cm',np.round(data['depth'].max()*100,1),'extent m',np.round(np.ptp(data['co'][wet],axis=0),3))
grass=load('grass')
roots=grass['co'].reshape(-1,8,2,3)[:,0].mean(1)
height=roots[:,2]-floor(*roots[:,:2].T)
print('grass roots relative to footway, mm',np.percentile(height,[0,50,100])*1000,'roots not seated',np.sum(height>0.))
assert np.max(height)<-.003
tips=grass['co'].reshape(-1,8,2,3)[:,-1].mean(1)
seed=load('seedheads')
k=len(seed['co'])//96
seedbase=seed['co'][:k*6].reshape(-1,2,3,3)[:,0].mean(1)
d,i=cKDTree(tips).query(seedbase)
print('seedheads',k,'max gap mm',np.max(d)*1000)
assert np.max(d)<.0001
for key in ['phase','weight']:
 delta=seed[key][:k*6:6]-grass[key][15::16][i]
 print('wind',key,'largest difference',np.abs(delta).max())
 assert np.abs(delta).max()<1e-6
pool=load('puddle')
assert pool['depth'].max()>.01
data=load('grove_cover')
print('cover roots',len(data['co']))
r=data['co']
print('carpet above soil mm',np.round(np.percentile(r[:,2]-floor(*r[:,:2].T),[0,50,100])*1.e3,2))
for k in ['grove_cover','grove_fore']:
 data=load(k)
 x,y,z=data['co'].T
 gap=lane(x,y-line(x))
 mark=(gap<-.03)&(x>-30)&(x<17)&(y>line(x)-6.24)
 print(k,'inside lane',np.sum(mark))
 if mark.any():print(data['co'][mark][:8])
print('PASS')

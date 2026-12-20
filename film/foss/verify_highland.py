"""Final assembly checks for the valley, lookouts and the two fall contacts."""
from pathlib import Path
import numpy as np
from gneiss import streamgap
from basin import enlarge
root=Path('work/foss')

def check():
 cliff=np.load(root/'fault.npz')['co']
 cut=np.load(root/'exposure.npz')['offset']
 warped=enlarge(cliff+cut)
 mask=streamgap(cliff)<7.6
 assert np.array_equal(warped[mask],cliff[mask])
 print('Protected east channel points',mask.sum(),'maximum change',np.abs(warped[mask]-cliff[mask]).max())
 g=np.load(root/'gorge.npz')
 terrain=enlarge(g['co'])
 for key,local in [('window',warped),('west_window',enlarge(np.load(root/'jointed.npz')['co']))]:
  row,last,column,right=g[key]
  lip=terrain[row:last+1,column:right+1]
  seam=np.zeros(lip.shape[:2],bool)
  seam[[0,-1]]=True;seam[:,[0,-1]]=True
  co=local[::2,::3]
  assert np.array_equal(lip[seam],co[seam])
  print('Joined',key,'original perimeter positions',seam.sum())
 for label in ['river','blocks','inlet']:
  old=np.load(root/(label+'.npz'))['co'].reshape(-1,3)
  q=enlarge(old)
  x,y,z=old.T
  fixed=(y<64.)|((x<-24.)&(z>122.))
  assert np.array_equal(q[fixed],old[fixed]),label
  print('Channel',label,'fixed',fixed.sum(),'total',len(old))
 d=np.load(root/'spurs.npz')
 p=enlarge(d['co'])
 triangles=d['faces']
 assert np.isfinite(p).all() and (triangles>=0).all() and triangles.max()<len(p)
 lengths=p[triangles]
 a,b,c=lengths.transpose(1,0,2)
 size=.5*np.linalg.norm(np.cross(b-a,c-a),axis=1)
 print('Rock spurs',len(p),'vertices',len(size),'triangles. Area extremes',size.min(),size.max())
 assert size.min()>0.
 edges=np.sort(np.stack([triangles,np.roll(triangles,-1,axis=1)],axis=-1),axis=-1)
 ids=edges[:,:,0].astype(np.int64)*len(p)+edges[:,:,1]
 _,freq=np.unique(ids,return_counts=True)
 assert np.all(freq==2)
 print('Closed rock edges',len(freq))
 flats=0
 for file in sorted(root.glob('heath_*.npz'))+[root/'dressed_greenery.npz',root/'dressed_copse.npz',root/'cornice.npz']:
  inst=np.load(file)
  co=enlarge(inst['co'])
  assert np.isfinite(co).all() and np.isfinite(inst['spin']).all() and np.all(inst['growth']>0.)
  assert len(inst['growth'])==len(co)==len(inst['variant'])
  assert np.all((inst['variant']>=0)&(inst['variant']<24))
  flats+=len(co)
 print('Checked plant sites',flats)
 print('PASS')
if __name__=='__main__':check()

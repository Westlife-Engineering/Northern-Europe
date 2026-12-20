"""Cut a small split in the moss-covered spur beside the main fall."""
from scipy.spatial.transform import Rotation
from scipy.spatial import cKDTree
from ledges import positions,scatter,save
import numpy as np
from prepare import root,n,dump,ramp
from crags import chunks,combine
rng=np.random.default_rng(75046)
def crest():
 d=np.load(root/'gorge.npz')
 p,norm,area=positions(d)
 k=(p[:,:,0]>-56.)&(p[:,:,0]<-18.)&(p[:,:,1]>-42.)&(p[:,:,1]<-15.)&(p[:,:,2]>141.)
 p,norm,area=p[k],norm[k],area[k]
 x,y,z=p.T
 a=n(.34*x,.29*y,.42*z)
 b=n(.72*x,.69*y,.94*z)
 q=n(.118*x,.16*y,.083*z)
 # Three pitted slabs on top, then an intermittent ridge to the near side.
 targets=np.array([
  [-45.89,-28.61,167.97,1.17,.87,.59],[-44.1,-28.63,168.17,.934,.75,.53],
  [-42.2,-28.4,168.1,.73,.71,.38],[-39.64,-28.8,167.6,1.55,.81,.42],
  [-38.43,-29.1,167.48,.71,.72,.54],[-43.71,-30.2,167.83,.92,.84,.35],
  [-46.37,-29.7,166.7,.57,.36,.4],[-46.1,-31.8,166.76,.9,.57,.28],
  [-34.3,-27.07,165.2,1.29,.63,.67],[-33.54,-26.81,164.7,.62,.53,.47],
  [-32.39,-26.83,164.62,.87,.49,.23],[-33.38,-26.52,164.82,.51,.39,.32],
  [-28.2,-29.,161.,1.23,.48,.42],[-27.2,-28.8,160.5,.8,.36,.53],
  [-29.4,-28.2,162.5,.59,.56,.37],[-28.4,-31.,160.,.83,.52,.39],
  [-44.,-34.3,165.,1.22,.66,.49],[-42.7,-34.,165.,.91,.61,.8],
  [-41.6,-33.5,165.,1.27,.49,.74],[-41.03,-34.4,164.6,.84,.51,.49]])
 near=cKDTree(p)
 distance,index=near.query(targets[:,:3])
 center=p[index].copy()
 center[:,2]-=targets[:,5]*rng.uniform(.23,.67,len(index))
 angles=rng.normal([.12,.17,.29],[.28,.21,.37],center.shape)
 # Their supporting shoulders break into smaller, differently tilted plates.
 angles[:2]+=[[.18,-.31,.47],[-.21,.23,-.89]]
 center[:2,2]-=[.13,.16]
 angles[-4:]+=[[.13,.16,-.2],[-.28,.21,.83],[.36,-.27,.41],[.11,.19,.86]]
 rock=chunks(center,targets[:,3:],Rotation.from_euler('xyz',angles).as_matrix(),67,2,.024)
 wet=np.exp(-((x+39.)/10.3)**2-((y+29.)/4.3)**2-((z-166.)/4.4)**2)
 wet+=.66*np.exp(-((x+33.4)/5.31)**2-((y+32.)/4.37)**2-((z-161.)/5.49)**2)
 edge=np.abs(np.min(np.linalg.norm((p[:,None,:]-center[None,:,:])/targets[None,:,3:],axis=2),axis=1)-1.)
 choice=wet*(.68+1.18*ramp(1.98,.44,edge))*area
 choice*=ramp(.17,.51,norm[:,2])*ramp(-.83,.65,.73*a+.56*b+.36*q)
 count=288
 ids=rng.choice(len(x),count,p=choice.astype(float)/choice.sum(dtype=float),replace=False)
 size=np.exp(rng.uniform(np.log(.075),np.log(.362),(count,1)))
 dims=size*rng.uniform(.68,1.07,(count,3))*[1.15,.94,.68]
 tilt=rng.normal([.16,.29,.32],[.34,.36,.77],dims.shape)
 pos=p[ids]-norm[ids]*size*.29
 small=chunks(pos,dims,Rotation.from_euler('xyz',tilt).as_matrix(),26,1,.031)
 combine([rock,small],'dihedrals')
 fresh=[]
 cut=ramp(.72,.18,edge)
 key=wet*ramp(.14,.68,norm[:,2])*ramp(-.83,.38,q+.45*b)
 scatter(p,norm,key*(.32+.68*ramp(-.57,.41,a)),1060,(.21,.69),[6,7,8,8,9],[1.14,.94,.92],fresh)
 scatter(p,norm,key*(.34+.71*cut)*ramp(-.64,.56,a+.36*q),414,(.22,.89),[0,1,1,2,4,5],[1.11,.78,.84],fresh)
 # Pale willow sprays rise beside the bare rock at the end of the moss band.
 low=ramp(168.4,166.3,z)*ramp(-.37,.84,b-.29*q)
 scatter(p,norm,key*low,106,(.74,1.67),[0,0,1,4,4],[1.24,1.04,1.],fresh)
 save(fresh,'tarn')
if __name__=='__main__':crest()

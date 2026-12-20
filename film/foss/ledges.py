"""Small, rooted colonies on stone shelves, and light birches on older scree."""
import numpy as np
from scipy.spatial import cKDTree
from prepare import n,ramp,root,dump
from shape import section,LOWER
from gneiss import streamgap
rng=np.random.default_rng(190355)
medium,near=[],[]
def positions(data):
 p=data['co']
 # Work on the forward slopes of the final mesh. Place each cutting at a
 # vertex shared by at least one upward triangle. Keep roots just inside.
 east=p[1:-1,2:]-p[1:-1,1:-1]
 north=p[2:,1:-1]-p[1:-1,1:-1]
 normal=np.cross(east,north)
 area=np.linalg.norm(normal,axis=2)
 normal/=np.maximum(area[:,:,None],1.e-6)
 return p[1:-1,1:-1],normal,area

def scatter(p,nrm,prob,num,span,types,scale,target):
 candidate=np.flatnonzero(prob>0.)
 if not len(candidate):raise ValueError('No exposed growing sites')
 weights=prob.ravel()[candidate].astype(float)
 idx=rng.choice(candidate,min(len(candidate),num),p=weights/weights.sum(),replace=False)
 n=len(idx)
 points=p.reshape(-1,3)[idx].copy()
 normals=nrm.reshape(-1,3)[idx]
 growth=np.exp(rng.uniform(np.log(span[0]),np.log(span[1]),(n,1)))*rng.uniform(.74,1.23,(n,3))*scale
 # The main axis inclines away from the face then bends toward the light.
 points-=growth[:,2:3]*(normals*.063+[0.,0.,.044])
 spin=rng.normal(.0,.124,(n,3))
 spin[:,2]=rng.uniform(-np.pi,np.pi,n)
 tilt=np.stack([-normals[:,1],normals[:,0]],1)
 a,b=tilt.T
 c,s=np.cos(spin[:,2]),np.sin(spin[:,2])
 spin[:,:2]+=rng.uniform(.12,.56,(n,1))*np.stack([a*c+b*s,b*c-a*s],1)
 variant=rng.choice(types,n)
 target.append([points,growth,spin,variant])
 print('Terrace',n,'contacts',points.mean(0).round(1),'median height',round(float(np.median(growth[:,2])),2))

def cover(tile):
 data=np.load(root/(tile+'.npz'))
 p,nrm,area=positions(data)
 x,y,z=p.transpose(2,0,1)
 nx,ny,nz=nrm.transpose(2,0,1)
 q=data['lichen'][1:-1,1:-1,0]
 dark=data['mineral'][1:-1,1:-1,2]
 panel=data['mineral'][1:-1,1:-1,0]
 # Distinct draped bands follow either dipping foliation or a major fissure.
 a=n(.082*x,.054*y,.12*z)
 b=n(.25*x,.31*y,.29*z)
 c=n(.74*x,.66*y,.71*z)
 s=n(.18*x+.09*y,.18*y+.033*z,.051*z)
 substrate=ramp(-.78,.66,b+.42*c+.53*a)
 distal=ramp(.21,.59,nz)*np.minimum(area,.23)
 if tile=='fault':
  water=streamgap(p)
  margin=ramp(4.27,8.52,water)*ramp(.46,.13,panel)*ramp(66.,94.,x)
  margin*=ramp(-61.,-44.,y)*ramp(18.,47.,z)*ramp(246.,218.,z)
  # A stair of receding green seams on the dark side of the saddle.
  ledge=z+.44*y-.27*x+1.26*a+.76*b
  t=np.maximum.reduce([ramp(8.7,2.,np.abs(ledge-u)) for u in (110.,133.,182.,194.,213.)])
  wall=ramp(-4.,27.,y)*ramp(240.,182.,z)
  strips=t*wall*ramp(-.62,.42,a+.51*s)
  strip=ramp(.32,.92,s-.15*b+.38*a)*ramp(235.,192.,z)
  score=np.maximum.reduce([q,strips,strip,.47*dark])
  prob=distal*margin*ramp(.12,.94,score)*(.22+.78*substrate)
  scatter(p,nrm,prob*ramp(-.59,.41,b),2600,(.34,1.14),[6,7,8,9],[1.16,1.07,.83],near)
  scatter(p,nrm,prob*ramp(-.61,.51,s+.63*b),1080,(.34,1.84),[0,0,1,1,3,4,5],[1.,1.04,1.2],near)
  scatter(p,nrm,prob*ramp(.45,.87,nz)*ramp(3.,42.,y)*ramp(-.26,.86,a),320,(1.11,3.76),[10,11,12,13,14],[1.28,1.11,.78],medium)
 else:
  margin=ramp(8.,26.,z)*ramp(173.,137.,z)*ramp(24.,47.,y)*ramp(-78.,-49.,x)
  margin*=ramp(183.,136.,y)
  strip=ramp(.19,.94,s+.46*a+.12*c)*ramp(-.5,.33,b)
  green=(((x+24.)/13.)**2+((y-76.)/22.)**2+((z-48.)/19.)**2)
  wet=ramp(1.67,.41,green+.32*b+.18*c)
  prob=distal*margin*substrate*(q+.61*strip+.85*wet)
  scatter(p,nrm,prob,2650,(.29,1.19),[6,7,8,9],[1.1,.95,.86],near)
  scatter(p,nrm,prob*(.17+.83*strip+.29*wet),940,(.41,1.69),[0,1,1,2,4,5],[1.23,1.09,1.09],near)
  scatter(p,nrm,prob*ramp(.34,.83,nz)*ramp(-.48,.49,a),190,(.82,2.33),[10,11,12,13,14],[1.13,1.06,.85],medium)

def ravine():
 data=np.load(root/'gorge.npz')
 p,nrm,area=positions(data)
 x,y,z=p.transpose(2,0,1)
 east,h,width,_=section(y,LOWER)
 distance=np.abs(x-east)-width
 height=z-h
 keep=(y>235.)&(y<1180.)&(height>2.)&(height<205.)&(distance>4.)&(distance<211.)
 k=np.where(keep)
 p,nrm,area=p[k],nrm[k],area[k]
 x,y,z=p.T
 nz=nrm[:,2]
 distance=distance[k];height=height[k]
 weight=ramp(298.,572.,y)*ramp(1146.,852.,y)*ramp(32.,76.,x)*ramp(5.,39.,distance)
 weight*=ramp(175.,113.,height)*ramp(.56,.91,nz)*ramp(209.,108.,distance)
 b=n(.092*x,.054*y,.18*z)
 d=n(.026*x,.023*y,.032*z)
 h=n(.084*x,.063*y,.071*z)
 weight*=ramp(-.79,.55,d+.49*b+.47*h)*np.minimum(18.,area)
 scatter(p,nrm,weight,2430,(1.7,6.21),[5,6,7,8,9],[1.43,1.21,.83],medium)
 scatter(p,nrm,weight*ramp(-.94,.49,h),1070,(1.1,3.29),[10,11,12,13,14],[1.69,1.48,.83],medium)

def realign():
 # Sculpting an outcrop can move the rooting surface. Find the original
 # support and transfer existing colonies to the corresponding new vertex.
 base=np.load(root/'cut.npz')['co']
 g=np.load(root/'gorge.npz')
 regions=[]
 for name,key in [('jointed','west_window'),('fault','window')]:
  i,j,k,l=g[key]
  source=base[i:j+1,k:l+1].reshape(-1,3)
  final=np.load(root/(name+'.npz'))['co'][::2,::3].reshape(-1,3)
  regions.append((cKDTree(source),source,final))
 for key in ['mid','scrub','shelf','herb','moss','spray','bank_sites']:
  fname='valley_'+key if key not in ['spray','bank_sites'] else 'fringe_spray' if key=='spray' else key
  data=dict(np.load(root/(fname+'.npz')))
  co=data['co']
  for tree,before,after in regions:
   distance,idx=tree.query(co,distance_upper_bound=1.82,workers=2)
   candidate=np.flatnonzero(np.isfinite(distance))
   support=idx[candidate]
   active=np.linalg.norm(after[support]-before[support],axis=1)>.052
   match=candidate[active]
   co[match]=after[support[active]]
   co[match,2]-=.063*data['growth'][match,2]
   if len(match):print('Moved',fname,len(match),'onto their corrected ledges')
  dump('rooted_'+key,data)
def save(groups,out):
 fields=['co','growth','spin','variant']
 dump(out,{k:np.concatenate(d).astype('i' if k=='variant' else 'f') for k,d in zip(fields,zip(*groups))})
if __name__=='__main__':
 cover('fault');cover('jointed');ravine();realign()
 save(medium,'copse');save(near,'greenery')

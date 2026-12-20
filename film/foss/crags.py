"""Fractured cliff outcrops, talus, wet boulders, major lip partitions."""
from prepare import profile,LOWER,UPPER,n,np,dump,root,ramp
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
from scipy.ndimage import map_coordinates,gaussian_filter
rng=np.random.default_rng(47841)
def unit(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-5)
def chunks(pos,radii,rot,count=42,splits=0,erosion=.036):
 # Points sampled on sphere then clipped to variably oriented fracture planes.
 # Uniform topology permits batching tens of thousands of individual stones.
 i=np.arange(count)
 a=2.39996323*i
 k=1-2*(i+.5)/count
 q=np.sqrt(1-k*k)
 p=np.stack([q*np.cos(a),q*np.sin(a),k],1)
 hull=ConvexHull(p)
 f=hull.simplices.copy()
 flip=(np.linalg.det(p[f])<0)
 f[flip]=f[flip,::-1]
 for _ in range(splits):
  e=np.stack([f,np.roll(f,-1,1)],axis=-1)
  ids=np.sort(e.reshape(-1,2),axis=1)
  uniq,inv=np.unique(ids,axis=0,return_inverse=True)
  ab,bc,ca=inv.reshape(-1,3).T+len(p)
  p=np.vstack([p,unit(p[uniq].sum(1))])
  a,b,c=f.T
  f=np.vstack([np.stack(t,1) for t in [(a,ab,ca),(b,bc,ab),(c,ca,bc),(ab,bc,ca)]])
 nobj=len(pos)
 base=np.r_[np.eye(3),-np.eye(3),np.zeros((6,3))]
 blocks=[]
 for start in range(0,nobj,1400):
  sel=slice(start,start+1400)
  m=len(pos[sel])
  planes=unit(base+rng.standard_normal((m,len(base),3))*.18)*rng.uniform(.74,1.25,(m,len(base),1))
  scale=(p@planes.transpose(0,2,1)).max(axis=2)
  stone=p*(1/scale+rng.standard_normal(scale.shape)*erosion)[...,None]
  stone+=rng.standard_normal(stone.shape)*.012
  co=((stone*radii[sel,None,:])@rot[sel].transpose(0,2,1))+pos[sel,None,:]
  blocks.append(co.astype('f'))
 co=np.concatenate(blocks)
 face=(f+np.arange(nobj)[:,None,None]*len(p)).reshape(-1,3).astype('i')
 return co.reshape(-1,3),face
data=np.load(root/'terrain.npz')
co=data['co']; xs,ys=data['xs'],data['ys']
x,y,z=co.transpose(2,0,1)
zx,zy=np.gradient(z,ys,xs)
L=np.sqrt(zx*zx+zy*zy+1)
nx=gaussian_filter(-zy/L,2.)
ny=gaussian_filter(-zx/L,2.)
nz=gaussian_filter(1/L,2.)
rail=data['river']
steep=data['steep']
density=np.outer(np.gradient(ys),np.gradient(xs))
def sample(prob,number,sz,typ='cliff',detail=30,sub=0):
 idx=rng.choice(prob.size,size=number,p=(prob.ravel()/prob.sum()).astype('d')/np.sum(prob.ravel()/prob.sum(),dtype='d'))
 ij=np.array(np.unravel_index(idx,prob.shape))+rng.uniform(-.48,.48,(2,number))
 pos=np.stack([map_coordinates(a,ij,order=1) for a in (x,y,z)],1)
 norm=unit(np.stack([map_coordinates(a,ij,order=1) for a in (nx,ny,nz)],1))
 size=np.exp(rng.uniform(np.log(sz[0]),np.log(sz[1]),(number,1)))
 if typ=='cliff':
  # Gneiss schistosity and cross fractures. Wide horizontal ledges on the east wall.
  long=rng.random(number)<.43
  seed=n(*(pos.T/42))
  radii=np.stack([rng.uniform(.45,.91,number),rng.uniform(.65,1.24,number),np.where(long,rng.uniform(1.1,3.5,number),rng.uniform(.23,.64,number))],1)*size
  lip=ramp(49,19,np.hypot(pos[:,0]+33,pos[:,1]-7))*ramp(86,129,pos[:,2])
  radii[:,2]=np.minimum(radii[:,2],(1.-.58*lip)*size[:,0]*2.13)
  radii[:,2]*=1.-.39*lip
  angles=np.stack([.12+.20*seed+rng.normal(0,.12,number),-.21+.11*seed+rng.normal(0,.14,number),.41+.38*seed+rng.normal(0,.24,number)],1)
  rot=Rotation.from_euler('xyz',angles).as_matrix()
  pos-=norm*size*.58
 else:
  rot=Rotation.random(number,random_state=rng).as_matrix()
  radii=size*rng.uniform(.5,1.0,(number,3))
  pos[:,2]-=size[:,0]*.1
 return chunks(pos,radii,rot,detail,sub)
def combine(items,name):
 co=[]; faces=[];offset=0
 for a,b in items:
  co.append(a);faces.append(b+offset);offset+=len(a)
 dump(name,dict(co=np.vstack(co),faces=np.vstack(faces)))
def crags():
 mi=(x>-165)&(x<196)&(y>-80)&(y<425)&(z>7)&(z<215)
 near=(x>-83)&(x<55)&(y>-58)&(y<85)&(z>17)&(z<187)
 clear=((np.hypot(x+46,y-11)>13)|(z<123))&((x<42)|(x>130)|(np.abs(y+.31*x-15)>9))
 cliff=density*ramp(.25,.69,steep)*np.minimum(6,L)*mi*clear*rail
 # Concentrate loose blocks on terraces and leave the upper slabs bare.
 broad=ramp(-10,-40,x)*ramp(20,38,y)*ramp(70,96,z)*ramp(228,180,y)
 cliff*=1.-.93*broad
 cliff*=.22+ramp(-.18,.52,n(.066*x,.072*y,.059*z))
 fields=[sample(cliff,1150,(.81,3.6),'cliff',38,1),
         sample(cliff,3070,(.28,1.15),'cliff',25),
         sample(cliff*near,2150,(.24,1.55),'cliff',29,1)]
 combine(fields,'crags')
def scree():
 from bjoreio import STONES
 a,h,w,f=profile(y,LOWER)
 dry=data['sand']; meadow=data['meadow']
 side=np.abs(x-a)-w
 area=density*(y>21)*(y<548)*(side<51)*(z-h>-.6)*(z-h<29)*(steep<.54)
 bank=area*(.135+dry)*(1.-.94*meadow)
 cluster=bank*(.29+ramp(-.4,.54,n(x*.25,y*.18,z*.27)))
 beach=cluster*ramp(33,15,side)*ramp(382,226,y)
 rapids=density*(y>275)*(y<1470)*(np.abs(x-a)<w*1.31)*(z-h<1.7)*(z-h>-2.25)
 fields=[sample(cluster,26800,(.142,.54),'rock',14),
         sample(beach,42600,(.071,.31),'rock',9),
         sample(cluster,1750,(.51,1.11),'rock',19),
         sample(area*ramp(4,16,side)*(1.-.94*meadow),640,(.62,1.68),'rock',28),
         sample(rapids,1820,(.42,2.17),'rock',17)]
 combine(fields,'scree')
 ang=rng.uniform(-.57,.57,(len(STONES),3))
 rot=Rotation.from_euler('xyz',ang).as_matrix()
 pos=STONES[:,:3].copy()
 pos[:,2]+=np.interp(pos[:,1],LOWER[:,0],LOWER[:,2])
 combine([chunks(pos,STONES[:,3:],rot,44,1,.056)],'shallows')
def wash(vertices,faces):
 # Erode the exposed corners and retain the large planes of the original rock.
 per=len(vertices)//19
 tri=faces[:len(faces)//19]
 e=np.stack([tri,np.roll(tri,-1,1)],axis=-1)
 pair,inv=np.unique(np.sort(e.reshape(-1,2),axis=1),axis=0,return_inverse=True)
 co=vertices.reshape(19,per,3)
 def soften(co,pair,amount):
  q=np.zeros_like(co)
  degree=np.bincount(pair.ravel(),minlength=co.shape[1])
  for i in range(len(co)):
   for a,b in ((0,1),(1,0)): np.add.at(q[i],pair[:,a],co[i,pair[:,b]])
  return co+amount*(q/degree[None,:,None]-co)
 co=soften(co,pair,.47)
 points=co[:,pair].mean(2)
 co=np.concatenate([co,points],axis=1)
 ab,bc,ca=inv.reshape(-1,3).T+per
 a,b,c=tri.T
 f=np.vstack([np.stack(t,1) for t in [(a,ab,ca),(b,bc,ab),(c,ca,bc),(ab,bc,ca)]])
 edges=np.stack([f,np.roll(f,-1,1)],axis=-1).reshape(-1,2)
 co=soften(co,edges,.33)
 ax,ay,az=co.transpose(2,0,1)
 wear=.052*np.tanh(2.3*n(.97*ax,1.33*ay,2.3*az))+.021*n(4.61*ax,3.62*ay,5.35*az)
 bedding=.038*np.tanh(3.2*n(.62*ax,.87*ay,3.12*(az+.31*ax-.09*ay)))
 wave=wear+bedding
 co+=unit(co-co.mean(1,keepdims=True))*wave[:,:,None]
 faces=(f+np.arange(19)[:,None,None]*co.shape[1]).reshape(-1,3)
 return co.reshape(-1,3).astype('f'),faces.astype('i')

def fixed():
 # Keep the stream that generated the measured obstacle layout independent
 # of later changes to the number of cliff faces and gravel particles.
 rng.bit_generator.state={'bit_generator':'PCG64','state':{
  'state':193710159022984098929140491741641973960,'inc':247688773416802206698602269064033407645},
  'has_uint32':0,'uinteger':0}

 # In-channel boulders split the upper flow before the last third.
 a=np.array([
 (-48,9,138.4,2.55,1.96,2.16),(-41,17,137.4,2.06,1.51,1.97),
 (-53,4.0,140.1,6.12,2.21,3.98),(-57,7,142.1,2.25,1.61,1.53),
 (-58,12.1,140.4,3.21,1.71,1.26),(-59.7,5.9,141.23,1.1,1.6,1.1),(-60,2.2,140.4,2.6,1.55,1.88),
 (-70,1.8,143.6,2.8,2.12,2.61),(-69,7.7,143.2,1.54,1.38,1.88),
 (-79,4.2,145.1,2.51,1.35,2.26),(-84,-3,145.6,1.62,1.23,2.21),
 (-56,19,139.68,3.31,1.84,3.9),(-52.1,19.5,139.8,3.46,1.98,2.15),
 (-45,5.1,137.8,3.05,1.84,2.82),
 (22,136,-1.,3.81,2.8,2.94),(14,110,-.3,2.31,2.63,1.37),(10.5,108,-.7,2.34,1.71,1.8),
 (7,104,-.3,1.31,1.23,1.92),(1.2,62,-.3,4.32,3.17,2.81)])
 rot=Rotation.from_euler('xyz',rng.uniform(-.41,.41,(len(a),3))).as_matrix()
 # A few large noses split the current; smaller neighbours barely break it.
 a[:14,3:]*=np.array([.83,.95,.86,.71,.85,.76,.78,.67,.80,.64,.57,.83,.77,.89])[:,None]
 a[:14,2]-=[.33,.12,.34,.43,.11,.16,.13,.51,.43,.32,.46,.33,.43,.21]
 a[12,1]+=1.44
 a[11,1]+=.67
 a[8,0]-=.81
 a[7,1]+=1.68
 combine([wash(*chunks(a[:,:3],a[:,3:],rot,52,2,.031))],'blocks')
if __name__=='__main__':
 crags();scree();fixed()

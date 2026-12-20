"""Clustered mountain birch, scrub willow and spray-zone herbs; all geometry local."""
import numpy as np
from pathlib import Path
from prepare import n,root,profile,LOWER,UPPER,dump,ramp
from scipy.ndimage import map_coordinates
from scipy.spatial.transform import Rotation
rng=np.random.default_rng(612)
Z=np.array([0.,0.,1.])
def unit(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-8)
class Flora:
 def __init__(self):self.co=[];self.faces=[];self.tone=[];self.verts=0
 def add(self,co,faces,col):
  self.co.append(co.astype('f'));self.faces.append((faces+self.verts).astype('i'))
  self.tone.append(np.broadcast_to(col,co.shape).copy().astype('f'));self.verts+=len(co)
 def twigs(self,origin,ends,r,thickness=4,col=(.055,.044,.032)):
  d=unit(ends-origin)
  h=unit(np.cross(d,[1,0,0]));v=np.cross(d,h)
  a=np.arange(thickness)*np.pi*2/thickness
  curve=(np.cos(a)[None,:,None]*h[:,None,:]+np.sin(a)[None,:,None]*v[:,None,:])*np.asarray(r)[:,None,None]
  co=np.stack([origin[:,None,:]+curve,ends[:,None,:]+.46*curve],axis=1).reshape(-1,3)
  i=np.arange(len(origin))[:,None]*2*thickness+np.arange(thickness)
  j=np.roll(i,-1,1)
  face=np.stack([i,j,j+thickness,i,j+thickness,i+thickness],2).reshape(-1,3)
  self.add(co,face,col)
 def leaves(self,centers,density,radius,tip,size,color):
  # Sprays of folded leaves on opposing nodes at the ends of drooping branches
  centers=np.repeat(centers,density,axis=0)
  k=len(centers)
  scatter=unit(rng.standard_normal(centers.shape))*rng.random((k,1))**.42*radius
  a=centers+scatter
  heading=unit(scatter+tip*Z+rng.normal(0,.07,a.shape))
  a1=unit(np.cross(heading,rng.normal(0,1,a.shape)))
  magn=size*rng.uniform(.55,1.44,(k,1))
  ext=magn*heading
  cross=magn*a1*rng.uniform(.19,.61,(k,1))
  fold=np.cross(a1,heading)*magn*.15
  off=rng.normal(.52,.075,(k,1))
  co=np.stack([a,a+ext*off+cross+fold,a+ext,a+ext*off-cross+fold],1).reshape(-1,3)
  f=(np.arange(k)[:,None]*4+np.array([0,1,2,0,2,3])).reshape(-1,3)
  diff=(.48+.85*np.clip(a[:,2:],0,1))*rng.uniform(.55,1.56,(k,1))
  leaf=color*diff*rng.uniform(.89,1.12,(k,3))
  if getattr(self,'detail',False):
   self.twigs(centers,a,np.full(k,.00084),3,(.088,.096,.029))
   cross*=.67
   co=np.stack([a,a+.21*ext+cross*.77+fold*.6,a+.57*ext+cross+fold,
     a+.87*ext+cross*.54+fold*.9,a+ext+fold*.46,
     a+.87*ext-cross*.54+fold*.9,a+.57*ext-cross+fold,
     a+.21*ext-cross*.77+fold*.6,a+ext*.46],1)
   ii=np.arange(8)
   fa=np.stack([ii,(ii+1)%8,ii*0+8],1)
   fa=fa[None,:,:]+np.arange(k)[:,None,None]*9
   tone=np.repeat(leaf[:,None,:],9,1)
   tone[:,8]*=1.14
   self.add(co.reshape(-1,3),fa.reshape(-1,3),tone.reshape(-1,3))
   return
  self.add(co,f,np.repeat(leaf,4,0))
 def tree(self,kind):
  shrub=kind in ('scrub','herb')
  nstem=3 if shrub else 1
  for _ in range(nstem):
   g=rng.uniform(-.43,.43,2) if shrub else rng.uniform(-.26,.22,2)
   tilt=np.array([*g,rng.uniform(.52,.78) if shrub else .96])
   t=np.linspace(0,1,7)[:,None]
   trunk=tilt*t+rng.normal(0,.018,(7,3))
   trunk[0]=-Z*.12
   self.twigs(trunk[:-1],trunk[1:],np.linspace(.019 if not shrub else .012,.005,6),col=(.128,.122,.11))
   num={'mid':31,'far':19,'scrub':12,'herb':5,'hero':56}[kind]
   ang=np.arange(num)*2.39996+rng.random(num)+rng.random()*6
   t=rng.uniform(.14 if shrub else .28,1.,(num,1))
   a=np.stack([np.interp(t[:,0],np.linspace(0,1,7),s) for s in trunk.T],axis=1)
   r=rng.uniform(.081,.29,(num,1))*(1.-.78*t**2.1)
   r*=1.+.23*np.sin(ang[:,None]*2.1)+.18*np.sin(ang[:,None]*3.24)
   b=a+np.stack([np.cos(ang),np.sin(ang),rng.uniform(.15,.87,num)],1)*r
   if kind!='herb':self.twigs(a,b,.007-.0048*t[:,0],3)
   rr={'mid':5,'far':3,'scrub':3,'herb':3,'hero':9}[kind]
   b1=np.repeat(b,rr,axis=0)
   m=len(b1)
   direction=unit(b1-np.repeat(a,rr,axis=0))
   c=b1+unit(rng.normal(0,.71,b1.shape)+Z*.39+direction*.63)*rng.uniform(.052,.166,(m,1))
   if kind in ['mid','hero'] or getattr(self,'detail',False):self.twigs(b1,c,rng.uniform(.001,.0028,m),3)
   base=np.array([.079,.137,.029]) if not shrub else np.array([.122,.18,.032])
   if kind=='hero':base=np.array([.092,.172,.033])
   base=base*rng.uniform(.78,1.18,3)
   density,radius,size={'mid':(25,.114,.057),'far':(10,.108,.103),'scrub':(25,.091,.062),'herb':(18,.11,.084),'hero':(64,.084,.029)}[kind]
   self.leaves(c,density,radius,.027,size,base)
 def spruce(self):
  lean=rng.uniform(-.068,.068,2)
  tip=np.r_[lean,1.]
  self.twigs(-Z[None,:]*.06,tip[None,:],[.018],6,(.092,.072,.062))
  k=79
  height=(np.linspace(.135,.97,k)+rng.normal(0.,.016,k))[:,None]
  origins=height*tip
  direction=np.arange(k)*2.39996+rng.normal(0.,.21,k)
  heading=np.stack([np.cos(direction),np.sin(direction),rng.uniform(-.44,.07,k)],1)
  span=(1.-height)**.75*rng.uniform(.11,.32,(k,1))
  finish=origins+span*heading
  self.twigs(origins,finish,np.clip((1.-height[:,0])*.006,.001,.005),3)
  for side in (-1.,1.):
   m=7
   phase=np.tile(np.linspace(.23,.96,m),k)[:,None]
   point=np.repeat(origins,m,0)+phase*np.repeat(span*heading,m,0)
   direction=np.repeat(unit(heading*.51+np.cross(heading,Z)*side-.58*Z),m,0)
   direction+=rng.normal(0.,.15,direction.shape)
   sprig=direction*np.repeat(span*.42,m,0)*(1.2-.73*phase)
   edge=np.repeat(heading,m,0)*.019
   co=np.stack([point-edge,point+edge,point+sprig,point-.013*Z],1).reshape(-1,3)
   triangles=np.arange(k*m)[:,None]*4+np.array([0,1,2,0,3,2])
   tint=rng.uniform(.67,1.32,(k*m,1))*np.array([.036,.071,.026])*(.64+point[:,2:])
   self.add(co,triangles.reshape(-1,3),np.repeat(tint,4,0))
 def save(self,name):
  dump(name,dict(co=np.concatenate(self.co),faces=np.concatenate(self.faces),pigment=np.concatenate(self.tone)))

# Vary the growing conditions at the scale of groves, not individual trees.
def terrain():
 data=np.load(root/'cut.npz')
 co=data['co'];xs,ys=data['xs'],data['ys']
 x,y,z=co.transpose(2,0,1)
 keep=(x>-1900)&(x<1900)&(y>-700)&(y<2900)&(z>-145)
 ix,iy=np.where(keep)
 x,y,z=co[ix,iy,:].T
 steep=data['steep'][ix,iy]
 area=np.outer(np.gradient(ys),np.gradient(xs))[ix,iy]
 radius=np.hypot(x-20,y+95)
 w=n(x*.019,y*.02,z*.011)
 q=n(x*.055,y*.065,z*.07)
 f=n(x*.15,y*.15,z*.18)
 cx,h,bw,_=profile(y[None,:],LOWER)
 cy,hh,ww,_=profile(x[None,:],UPPER)
 from routes import mask
 away=(y<5)|(y>1720)|(np.abs(x-cx[0])>bw[0]+4.)
 away&=mask(x,y)
 away&=(x<-609)|(x>-16)|(np.abs(y-cy[0])>ww[0]+2.4)
 away&=~((x>-40)&(x<33)&(y<-83))
 away&=~((x>-65)&(x<-42)&(y>89)&(y<104))
 away&=~((x>26)&(x<146)&(np.abs(y+.30*x-15)<12))
 away&=~((x>-78)&(x<12)&(np.abs(y-cy[0])<ww[0]+4)&(z>119)&(z<165))
 away&=~((x>-55)&(x<39)&(z>128)&(z<149)&(y>2)&(y<27))
 tree=area*away*(radius>26)*ramp(.40,.104,steep)*ramp(525,278,z)*ramp(2300,1050,radius)
 # Rough islands of tree cover. Use very broad and very fine scales together,
 # with ribbons of scrub following steeper terraces.
 sway=n((x+37*q)*.009,(y+26*f)*.008,z*.017)
 tree*=ramp(-.73,.62,w+.62*q+.21*f+.67*sway)
 tree*=.21+.94*ramp(-.59,.54,sway+.36*q)
 tree*=1.-.91*ramp(-245,-160,x)*ramp(-93,-165,x)*ramp(108,188,y)*ramp(265,243,y)
 tree*=1.-.88*ramp(-390,-325,x)*ramp(-228,-275,x)*ramp(49,104,y)*ramp(163,144,y)
 tree*=.022+.978*np.maximum(ramp(150,188,z),ramp(302,590,y))
 tree*=1.-.86*ramp(-320,-40,x)*ramp(288,90,y)
 scrub=area*away*(radius>18)*ramp(650,290,radius)*ramp(.65,.25,steep)*ramp(-.70,.62,q+.6*w)
 scrub*=ramp(5,42,z)*ramp(295,173,z)
 # Lateral benches near the lip and around the platforms.
 herbs=area*away*(radius>16)*ramp(232,109,radius)*ramp(.68,.26,steep)*ramp(-.64,.39,f+.35*q)
 herbs*=ramp(6,30,z)*ramp(255,187,z)
 # The final inlet runs obliquely to the station profiles above. Its far bank
 # includes a shoulder submerged by the chute and the 3-D whitewater layer.
 # Test every wet-zone crown against those actual stream coordinates.
 from scipy.spatial import cKDTree
 inlet=np.load(root/'inlet.npz')
 water=inlet['co']
 water=water[(water[:,:,0]>-130.)&(np.abs(inlet['edge'])<1.65)]
 shore=cKDTree(water[:,:2])
 def scatter(label,prob,num,size,variants,offset):
  prob=prob.astype('d')
  ids=rng.choice(len(prob),num,p=prob/prob.sum())
  i,j=ix[ids],iy[ids]
  ij=np.array([i,j])+rng.uniform(-.50,.50,(2,len(ids)))
  pos=np.stack([map_coordinates(a,ij,order=1) for a in co.transpose(2,0,1)],1)
  r=np.exp(rng.uniform(np.log(size[0]),np.log(size[1]),(len(pos),1)))
  # Shade uphill understory and allow continental variation in height
  r*=1+.14*np.tanh(w[ids,None])
  if label in ('spray','shelf','herb','scrub'):
   # Recheck actual positions after jitter on steep or overhanging faces.
   a,b,hgt=pos.T
   center,level,width,_=profile(a[None,:],UPPER)
   clear=(a<-158)|(a>-23)|(np.abs(b-center[0])>width[0]*1.15+1.)|(hgt>level[0]+2.)
   pos=pos[clear];r=r[clear]
  sc=r*rng.uniform(.80,1.20,(len(pos),3));sc[:,:2]*=1.34
  rot=rng.normal(0.,.096,(len(pos),3))
  rot[:,2]=rng.uniform(-np.pi,np.pi,len(pos))
  pos[:,2]-=r[:,0]*.053
  variant=rng.integers(offset,offset+variants,len(pos),dtype='i')
  x0,y0,z0=pos.T
  clear=np.ones(len(x0),bool)
  hit=(x0>-105.)&(x0<-39.)&(y0>-22.)&(y0<34.)&(z0>125.)&(z0<162.)
  distance,index=shore.query(pos[hit,:2])
  clear[hit]=(distance>1.20+.53*r[hit,0])|(z0[hit]>water[index,2]+1.52)
  clear&=~((x0>-81.)&(x0<-51.)&(y0>13.)&(y0<28.)&(z0>134.)&(z0<147.))
  dump('grove_'+label,dict(co=pos[clear].astype('f'),growth=sc[clear].astype('f'),spin=rot[clear].astype('f'),variant=variant[clear]))
 # Narrow conifer groups at the skyline and behind the low birch canopy.
 pine=tree*(radius<642)*ramp(175,234,z)*ramp(.06,.87,q)*ramp(-.28,.51,w)
 ridge=area*ramp(139,163,x)*ramp(234,195,x)*ramp(-65,-40,y)*ramp(72,24,y)*ramp(.41,.15,steep)
 scatter('spruce',pine,1720,(3.4,8.85),4,20)
 scatter('ridge',ridge,74,(3.25,6.42),4,20)
 scatter('mid',tree*(radius<465),8850,(2.09,6.49),5,0)
 scatter('far',tree*(radius>=465),47000,(4.12,10.6),5,5)
 scatter('scrub',scrub,11200,(.45,1.71),5,10)
 scatter('herb',herbs,25800,(.19,.94),5,15)
 # Small leafy willow clumps occupy the fractured, wet ledges below the lookout.
 lip=area*ramp(-83,-62,x)*ramp(-3,-26,x)*ramp(-49,-17,y)*ramp(8,2,y)*ramp(85,116,z)*ramp(191,148,z)
 lip*=ramp(.81,.30,steep)*ramp(-.91,.22,q+.51*f)
 # Keep shrub crowns above the wet lip. An oblique channel turns before the drop.
 lip*=(y<cy[0]-1.12*ww[0]-1.35)|(z>hh[0]+2.2)
 lip*=~((x>-47)&(x<-19)&(y>-2.)&(z>122)&(z<141.3))
 scatter('spray',lip,1110,(.39,1.88),5,10)
 halo=area*ramp(3,23,y)*ramp(232,132,y)*ramp(59,-16,x)*ramp(-101,-72,x)
 halo*=ramp(2,24,z)*ramp(190,129,z)*ramp(.81,.35,steep)*ramp(-.41,.26,q+.81*f)
 halo*=away
 scatter('shelf',halo,3240,(.22,1.24),5,15)
 green=data['meadow'][ix,iy]
 bank=area*green*ramp(.61,.25,steep)*ramp(-.57,.15,f+.4*q)
 scatter('moss',bank,7800,(.082,.34),5,15)
 # Crowns overlap more densely on the hillside in the direction of Måbødalen.
 area_n=area*away*ramp(154,230,x)*ramp(645,475,x)*ramp(-173,-21,y)*ramp(754,611,y)*ramp(.55,.20,steep)*ramp(198,254,z)*ramp(425,342,z)
 scatter('north',area_n*ramp(-1.24,.28,q+.61*f+.36*sway),4400,(2.5,6.15),5,0)
 scatter('juniper',area_n*ramp(-.22,.66,q+.51*sway),1120,(1.55,5.6),4,20)
 # Small wind-battered conifers punctuate the ridge above the river.
 south=area*away*ramp(-368,-263,x)*ramp(-61,-107,x)*ramp(38,86,y)*ramp(213,132,y)*ramp(.41,.19,steep)*ramp(-.35,.84,w+.4*f)
 scatter('south',south,275,(3.8,7.12),4,20)

if __name__=='__main__':
 for idx in range(24):
  plant=Flora()
  if idx<20:plant.tree(['mid','far','scrub','herb'][idx//5])
  else:plant.spruce()
  plant.save(f'plant{idx:02d}')
 terrain()

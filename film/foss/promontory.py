"""Two split rock spurs. Profiles are in metres in the terrain coordinate system."""
import numpy as np
from prepare import root,n,ramp,dump
from gneiss import fracture,streamgap
from ledges import scatter,save
groups=[]
solids=[]

def spur(label,levels,polygon,west,seed,cliff=1.):
 # Level sections shared by broad interlocking slabs. The surrounding wall
 # embeds the back of each prism. Close both ends and fracture the crown.
 levels=np.asarray(levels,float)
 z0=levels[0,0];top=levels[-1,0]
 rows=np.linspace(z0,top,round((top-z0)/.34)+1)
 z=np.r_[rows,np.full(38,top),top]
 cx,cy,a,b=[np.interp(z,levels[:,0],t) for t in levels.T[1:]]
 radial=np.r_[np.ones(len(rows)),np.linspace(.975,.047,38),.023]
 contour=np.array([*polygon,polygon[0]])
 arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(contour,axis=0)*[a.max(),b.max()],axis=1))]
 dim=int(np.ceil(arc[-1]/.28))
 uv=np.linspace(0.,arc[-1],dim,endpoint=False)
 u,v=[np.interp(uv,arc,q)[None,:] for q in contour.T]
 x=cx[:,None]+a[:,None]*radial[:,None]*u
 y=cy[:,None]+b[:,None]*radial[:,None]*v
 z=z[:,None]+0.*y
 cap=ramp(top-2.,top,z)
 # Several intersecting families of joints. Offset the thick beds around
 # their open seams, with intermittent patches of smaller weathered flakes.
 m=n(.084*x,.071*y,.067*z)
 k=n(.21*x,.22*y,.213*z)
 r=n(.708*x,.659*y,.786*z)
 lean=x+.51*y-.107*z+.013*(z-199.)*m
 tilt=z-.231*x+.414*y+.33*k
 if west:
  lean=x-.389*y+.104*z
  tilt=z-.275*x-.328*y
 dev=1.28*m+.56*k+.28*r
 j,p=fracture(lean+.44*dev,tilt,6.32,seed)
 h,q=fracture(tilt+.69*dev,lean,12.61,seed+3)
 t,l=fracture(y-.28*x-.076*z+.38*dev,x,9.17,seed+7)
 c,f=fracture(z+.53*y+.16*x+.25*dev,y,3.48,seed+11)
 large=ramp(-.81,.58,m+.52*k+.35*r)
 bite=.07+.93*ramp(.13,.84,k+.71*m+.31*r)
 slot=np.maximum.reduce([p,.61*q*bite,.56*l,f*.47*large])
 wear=j*.746+t*.593+h*.614*bite+c*.461*large-.42*slot+.587*dev
 if west:
  # A narrow notch beneath the quartz cap dissects the central projection.
  line=y-94.-.154*(z-139.)+.61*dev
  hole=ramp(1.7,.65,np.abs(line))*ramp(top-.4,top-2.,z)
 else:
  line=y-31.-.083*(z-207.)+.49*dev
  hole=ramp(1.71,.31,np.abs(line))*ramp(top-.15,top-1.29,z)
 slot=np.maximum(slot,hole*(.66+.32*large))
 chisel,bruise=fracture(.43*x+.83*y+.49*z+.51*dev,lean,5.62,seed+35)
 stagger,frost=fracture(y-.24*x-.19*z+.46*dev,tilt,8.44,seed+43)
 lamina=ramp(-.23,.671,large-.7*m+.43*k)
 wear+=(.83*chisel-.47*bruise)*lamina+.617*stagger-.33*frost
 slot=np.maximum(slot,np.maximum(.587*bruise*lamina,.481*frost))
 tear,curve=fracture(.644*x-.314*y+.303*z+.73*dev,tilt,7.13,seed+57)
 hard=n(x*.327,y*.347,z*.46)
 wave=n(x*.11,y*.072,z*.197)
 wear=wear*(.24+.39*bite)+tear*(.49+.61*large)-curve*.72
 wear=wear*cliff-hole*.71+.384*hard+.96*wave
 slot=np.maximum(slot*(.63+.21*large),curve)
 if not west:
  # The northern joint wraps around a nose with two retreating shoulders.
  # Widen toward the side away from the water. Keep the high cleft narrow.
  y+=ramp(19.,48.,y)*6.5
  x+=ramp(25.,41.,y)*(2.87+2.14*wave)
  x-=ramp(32.,17.,y)*ramp(10.,18.,y)*ramp(185.,221.,z)*1.64
  x+=ramp(201.,162.,z)*2.46
 if west:
  y+=ramp(93.,81.,y)*ramp(125.,168.,z)*.814
  x+=ramp(94.,81.,y)*(1.69+.53*wave)
  x-=ramp(128.,183.,z)*.931
 drift=wear*radial[:,None]*(1.-.36*cap)
 x+=drift*u
 y+=drift*v
 z+=cap*(.64*k+.243*r-.49*slot-.393*m)+.116*k+.186*stagger+.129*m
 # Each face follows the outward winding of the hand-drawn section.
 if not west:y+=3.91*ramp(23.,8.,y)*ramp(202.,241.,z)
 co=np.stack([x,y,z],axis=2)
 assert np.all(np.isfinite(co))
 if not west:
  gap=streamgap(co)
  print(label,'nearest water',gap.min())
  assert gap.min()>5.5
 normal=np.cross(np.roll(co,-1,1)-np.roll(co,1,1),np.gradient(co,axis=0))
 normal/=np.maximum(np.linalg.norm(normal,axis=2,keepdims=True),1e-7)
 upward=normal[:,:,2]
 green=ramp(.07,.54,upward+.17*k+.21*m)*ramp(-.52,.46,m+.46*r+.22*k)
 green=np.maximum(green,.81*ramp(.13,.96,.41*m+.61*r+.39*k+.46*upward))
 if west:
  quartz=(ramp(165.,185.,z)*ramp(-55.,-41.,x)+.33*ramp(-.33,.79,k+.39*m))
  quartz=np.maximum(quartz,.96*ramp(132.,163.,z)*ramp(87.,96.,y)*ramp(-46.,-43.,x))
  green*=.77-.73*cap*ramp(-57.,-47.,x)
  face=ramp(86.,97.,y)*ramp(-48.,-43.,x)
  pale=.437*cap+.094*face
  strength=.721
 else:
  face=ramp(33.,16.,y+.92*k+.48*m)
  quartz=ramp(.16,.71,.52*large+.39*m+.61*k)*face
  pale=.13*cap+.07*face
  green*=.61+.52*cap
  strength=.452
  # A shadowed cleft separates the tilted plates from the broad face.
  slot=np.maximum(slot,.69*ramp(6.4,1.51,np.abs(line+.695*m))*(.33+.29*large))
  slot=np.maximum(slot,.589*ramp(18.,6.,y+.69*k+.454*m))
 # Reduce vegetation on the exposed face with scattered small ledge tufts.
 leaf=green*ramp(.15,.61,upward)
 weight=leaf*ramp(.98,.73,slot)
 weight[len(rows)+21:]=0.
 if not west:weight*=ramp(13.,26.,y)
 if label!='spur':
  scatter(co,normal,weight,380 if west else 690,(.37,1.47),[0,1,3,5,6],[1.1,1.37,.96],groups)
  scatter(co,normal,weight,2110 if west else 1660,(.19,.82),[6,7,8,9],[1.19,.98,.87],groups)
 pigment=np.stack([np.clip(quartz,0.,1.),np.clip(slot,0.,1.),green],2)
 mineral=np.stack([pale,face,np.full_like(pale,strength)],2)
 a=np.arange(z.size,dtype='i').reshape(z.shape)
 i=a[:-1].ravel();j=np.roll(a,-1,1)[:-1].ravel()
 side=np.vstack([np.stack([i,j,i+dim],1),np.stack([i+dim,j,j+dim],1)])
 rim=a[-1]
 floor=a[0]
 lid=np.stack([rim[0]*np.ones(dim-2,dtype='i'),rim[1:-1],rim[2:]],1)
 buried=np.stack([floor[0]*np.ones(dim-2,dtype='i'),floor[2:],floor[1:-1]],1)
 faces=np.vstack([side,lid,buried])
 solids.append((co.reshape(-1,3),faces,pigment.reshape(-1,3),mineral.reshape(-1,3)))
 print(label,co.shape,'height',z.min(),z.max())
def build():
 spur('lookout',[
   [81,-45,89,7,11],[99,-48,92,9,12],[117,-51.,94.,10.,14.],
   [137,-50.6,96.,10.8,14.4],[151,-49.,96.,11.7,14.],[157,-49.,96.,12.3,13.],
   [161,-50.,97.,11.75,14.],[175,-51.6,97.,11.1,14.],[186,-51.71,97.,11.64,13.72],
   [188.5,-51.21,97.63,11.97,13.58],[190.6,-51.78,97.84,11.09,12.6]],
   [(-.83,-.49),(-.39,-.92),(.19,-.893),(.29,-.71),(.61,-.6),(.46,-.36),
    (.81,-.38),(.954,-.118),(.83,.05),(1.03,.17),(.95,.57),(.87,.72),
    (.58,.84),(.48,.79),(.21,1.04),(-.78,.86)],True,747)
 spur('crag',[
   [149,142,32,6,10],[162,142,32,8,14],[174,140,30,12,16],[187,139,29,14,19],
   [198,140,28,15,21],[208,141,29,14,21],[211,143,29,14,21],[221,145,30,16,22],
   [237,146,30,15.3,21.5],[243,147,30,16.7,21.2],[249.1,148,30,16.1,21.7]],
   [(-.99,.46),(-1.03,.26),(-.81,.16),(-.917,-.03),(-.963,-.34),(-.824,-.46),
    (-.79,-.82),(-.66,-.907),(-.20,-.93),(-.025,-.758),(.039,-.964),(.67,-.89),
    (.66,.74),(-.008,.98),(-.46,.86),(-.58,.96),(-.86,.77)],False,121,1.16)
 offset=0;faces=[]
 for solid in solids:
  faces.append(solid[1]+offset)
  offset+=len(solid[0])
 arrays=[np.vstack([s[i] for s in solids]).astype('f') for i in [0,2,3]]
 dump('spurs',dict(co=arrays[0],faces=np.vstack(faces).astype('i'),split=arrays[1],cap=arrays[2]))
 save(groups,'cornice')
if __name__=='__main__':build()

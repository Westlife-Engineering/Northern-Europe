"""Fossli rail, galvanized expanded-mesh infill, lookout decking and steel fascia."""
import numpy as np
from math import pi,ceil
from nodes import Graph

def materials():
 steel=Graph('Hot-dip galvanized steel')
 p=steel.node('NewGeometry').outputs['Position']
 stain=steel.noise(p,6.74,5,.63,.29)
 grain=steel.noise(p,116.,3,.57)
 fleck=steel.noise(p,536,2)
 scale=steel.node('TexVoronoi',p,feature='F1')
 steel.set(scale,Scale=371,Randomness=.93)
 flake=steel.node('RGBToBW',scale.outputs['Color']).outputs[0]
 oxide=steel.fac(steel.add(stain,steel.mul(.21,grain)),.46,.87)
 c=steel.mix(oxide,(.284,.294,.304,1),(.47,.484,.498,1))
 c=steel.prod(c,steel.add(.82,steel.add(steel.mul(.135,flake),steel.mul(.173,fleck))))
 hairline=steel.noise(steel.v('MULTIPLY',p,(25.,24.,712.)),1.,3)
 shine=steel.add(steel.mul(.097,hairline),steel.add(.242,steel.mul(.141,stain)))
 height=steel.add(steel.mul(.45,flake),steel.add(fleck,steel.mul(.43,hairline)))
 rail=steel.surface(c,shine,steel.bump(height,.29,.00021),.736,.58)
 plate=Graph('Rain on cast concrete')
 p=plate.node('NewGeometry').outputs['Position']
 drain=plate.noise(p,.83,5,.64,.29)
 rough=plate.noise(p,198,3)
 pitting=plate.noise(p,24.,4,.62,.22)
 wet=plate.fac(plate.add(drain,plate.mul(.153,pitting)),.495,.683)
 base=plate.mix(wet,(.241,.245,.237,1),(.104,.103,.097,1))
 aggregate=plate.tex(plate.scale(p,.69),'concrete_floor_worn_02')
 linear=plate.tex(plate.scale(p,.61),'brushed_concrete_03')
 cast=plate.tex(plate.scale(p,3.72),'anti_slip_concrete')
 pavement=plate.mix(.115,plate.mix(.36,linear,aggregate),cast)
 shade=plate.node('RGBToBW',pavement).outputs[0]
 tint=plate.prod(base,plate.mul(6.81,shade))
 relief=plate.add(shade,plate.mul(.113,rough))
 floor=plate.surface(tint,plate.add(.72,plate.mul(-.49,wet)),plate.bump(relief,.49,.0096),spec=.43)
 matt=Graph('Gunmetal in shade')
 dark=matt.surface((.098,.115,.127,1),.49,metal=.45)
 cable=Graph('Stainless mesh')
 wire=cable.surface((.23,.256,.26,1),.39,metal=.59)
 return rail,floor,dark,wire
class Batch:
 def __init__(self):
  self.co=[];self.faces=[];self.count=0
 def tube(self,a,b,r,n=12):
  a=np.asarray(a,float).reshape(-1,3);b=np.asarray(b,float).reshape(-1,3)
  d=b-a;d/=np.linalg.norm(d,axis=1,keepdims=True)
  unit=np.zeros_like(d);unit[np.arange(len(d)),np.argmin(abs(d),axis=1)]=1
  e=np.cross(d,unit);e/=np.linalg.norm(e,axis=1,keepdims=True)
  f=np.cross(d,e)
  ang=np.arange(n)*(2*pi/n)
  off=r*(e[:,None,:]*np.cos(ang)[None,:,None]+f[:,None,:]*np.sin(ang)[None,:,None])
  co=(np.stack([a,b],axis=1)[:,:,None,:]+off[:,None,:,:]).reshape(-1,3)
  ind=np.arange(n)[None,:]+np.arange(len(d))[:,None]*2*n
  nxt=np.roll(ind,-1,1)
  fa=np.stack([ind,nxt,nxt+n,ind+n],2).reshape(-1,4)
  self.add(co,fa)
 def sweep(self,path,r,n=12):
  # Smooth tube with the local section normal to the curve. For a bank
  # of vertical wires use the direction across a panel for the normal.
  pts=np.asarray(path).reshape(-1,path.shape[-2],3)
  d=np.gradient(pts,axis=1)
  d/=np.linalg.norm(d,axis=2,keepdims=True)
  u=np.cross(d,[1.,0.,0.] if pts.shape[0]>1 else [0.,0.,1.])
  u/=np.linalg.norm(u,axis=2,keepdims=True)
  v=np.cross(d,u)
  a=np.arange(n)*2*pi/n
  shell=u[:,:,None,:]*np.cos(a)[None,None,:,None]+v[:,:,None,:]*np.sin(a)[None,None,:,None]
  co=pts[:,:,None,:]+shell*r
  i=np.arange(pts.shape[0])[:,None,None]*pts.shape[1]*n+np.arange(pts.shape[1]-1)[None,:,None]*n+np.arange(n)
  j=np.roll(i,-1,axis=2)
  self.add(co.reshape(-1,3),np.stack([i,j,j+n,i+n],3).reshape(-1,4))
 def screw(self,center,axis,r,sides=6):
  # Closed hex head and chamfered face.
  u=np.cross(axis,[0.,0.,1.])
  v=np.cross(axis,u)
  a=np.arange(sides)*2*pi/sides
  section=np.cos(a)[:,None]*u+np.sin(a)[:,None]*v
  loops=[]
  for h,w in [(-.12,1.),(.45,1.),(.59,.84),(.61,.01)]:
   loops.append(center+r*(w*section+h*axis))
  i=np.arange(sides)+np.arange(3)[:,None]*sides
  j=np.roll(i,-1,axis=1)
  self.add(np.vstack(loops),np.stack([i,j,j+sides,i+sides],2).reshape(-1,4))
 def bend(self,center,radius,angle0,angle1,r=.033,n=36):
  # Constant-radius cold bend with smooth tangency at each weld.
  theta=np.linspace(angle0,angle1,19)
  axis=np.stack([np.cos(theta),np.sin(theta),np.zeros_like(theta)],1)
  a=np.arange(n)*2*pi/n
  co=(center+axis[:,None,:]*(radius+r*np.cos(a)[None,:,None])+
      r*np.sin(a)[None,:,None]*np.array((0.,0.,1.)))
  i=np.arange(n)[None,:]+np.arange(len(theta)-1)[:,None]*n
  j=np.roll(i,-1,axis=1)
  fa=np.stack([i,i+n,j+n,j],2).reshape(-1,4)
  if angle1<angle0:fa=fa[:,::-1]
  self.add(co.reshape(-1,3),fa)
 def plate(self,center,r=.033,n=36):
  # A rolled cap fitted over the open end of the tubular handrail.
  angle=np.linspace(0.,np.pi*2,n,endpoint=False)
  axis=np.stack([np.cos(angle),np.zeros_like(angle),np.sin(angle)],1)
  arc=np.linspace(.0,np.pi*.499,11)
  co=center+axis[None,:,:]*r*np.cos(arc)[:,None,None]+np.array([0.,-1.,0.])*r*np.sin(arc)[:,None,None]*.71
  i=np.arange(len(arc)-1)[:,None]*n+np.arange(n)[None,:]
  j=np.roll(i,-1,axis=1)
  fa=np.stack([i,j,j+n,i+n],2).reshape(-1,4)
  self.add(co.reshape(-1,3),fa)
 def add(self,co,faces):
  self.co.append(co);self.faces.append(faces+self.count);self.count+=len(co)
 def beam(self,a,b,width,height):
  a=np.array(a);b=np.array(b);x=b-a;x=x/np.linalg.norm(x)
  y=np.cross([0,0,1],x)
  if np.linalg.norm(y)<.00001:y=np.array([0.,1.,0.])
  y/=float(np.linalg.norm(y))
  z=np.cross(x,y)
  self.box((a+b)*.5,(x*np.linalg.norm(b-a),y*width,z*height))
 def box(self,center,axes):
  v=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],
              [-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])*.5
  f=np.array([[3,2,1,0],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])
  self.add(v@axes+center,f)
 def emit(self,name,material,mesh,smooth=False,bevel=0.):
  if not self.count:return
  ob=mesh(name,np.concatenate(self.co),np.concatenate(self.faces),material,smooth=smooth)
  if bevel:
   b=ob.modifiers.new('Eased steel corners','BEVEL');b.width=bevel;b.segments=2;b.harden_normals=True
  return ob

def build(mesh):
 rail,floor,dark,wire=materials()
 tubes,posts,cap,wires,deck,joist,fasteners,sockets=[Batch() for _ in range(8)]
 Z=np.array((0.,0.,1.))
 def guard(a,b,detailed=True,cable=True):
  a=np.array(a);b=np.array(b)
  x=b-a;length=np.linalg.norm(x);x=x/length
  if detailed:
   if abs(a[1]+94.97)<.0001:a=a+x*.097
   if abs(b[1]+94.97)<.0001:b=b-x*.097
   length=np.linalg.norm(b-a)
  y=np.cross(Z,x)
  count=ceil(length/1.28)
  top=1.16
  sleeves=.0005 if detailed else .012
  tubes.tube(a+top*Z-x*sleeves,b+top*Z+x*sleeves,.033,36 if detailed else 8)
  posts.beam(a+.047*Z,b+.047*Z,.027,.046)
  if detailed:
   posts.beam(a+1.097*Z,b+1.097*Z,.017,.032)
   posts.beam(a+1.113*Z,b+1.113*Z,.039,.009)
   posts.beam(a+.068*Z,b+.068*Z,.039,.009)
  for p in np.linspace(a,b,count+1):
   posts.box(p+Z*.497,[x*.037,y*.051,Z*1.284])
   joist.box(p-Z*.104,[x*.050,y*.245,Z*.055])
   if detailed:
    # Flat-bar lug straddles the post heel and the box girder.
    posts.box(p+.137*Z-y*.034,[x*.061,y*.019,Z*.476])
    for edge in [-1.,1.]:
     posts.box(p+.138*Z+x*edge*.023,[x*.009,y*.065,Z*.478])
    cap.tube(p+Z*1.16-x*.018,p+Z*1.16+x*.018,.0342,32)
    for shift in [-.016,.016]:
     q=p+Z*1.16+x*shift
     cap.tube(q-x*.0012,q+x*.0012,.03478,32)
    for level in [.115,.316,1.038]:
     q=p+Z*level
     cap.tube(q-y*.044,q+y*.0265,.0075,10)
     for sign in (-1.,1.):
      seat=q+sign*y*(.026 if sign>0 else (.0426 if level<.50 else .026))
      cap.tube(seat,seat+y*sign*.0025,.0123,16)
      fasteners.screw(seat+sign*y*.0025,sign*y,.0086)
  if not cable:
   for h in [.43,.79]:tubes.tube(a+Z*h,b+Z*h,.012,6)
   return
  if not detailed:
   for h in np.linspace(.14,1.06,9):wires.tube(a+Z*h,b+Z*h,.0058,4)
   return
  dx=length/count
  for i in range(count):
   # Each helix makes a shallow turn around its neighbour. Crossing
   # strands occupy opposite sides of the panel instead of intersecting.
   o=a+x*(i*dx+.018)+Z*.065
   w=dx-.036;h=1.024
   width=round(w/.072)
   steps=round(2*h*width/w)
   pitch=w/width
   t=np.r_[(np.arange(steps)[:,None]+np.array([0.,.08,.35,.65,.92])).ravel(),float(steps)]
   phase=(np.arange(width)[:,None]+t[None,:])*pi
   wave=np.arcsin(np.cos(phase))*2/pi
   across=(np.arange(width)[:,None]+.5)*pitch+wave*(pitch*.5+.0036)
   front=.00472*np.tanh(2.76*np.sin(phase))
   path=o+x*across[:,:,None]+y*front[:,:,None]+Z*h*t[None,:,None]/steps
   wires.sweep(path,.00131,5)
   for h0 in (.051,1.096):
    along=np.arange(1,width)*pitch
    fast=o+x*along[:,None]+Z*(h0-.065)
    sockets.tube(fast-y*.010,fast+y*.010,.0037,7)
    cap.tube(fast-y*.0106,fast+y*.0106,.0021,7)
 def platform(x0,x1,y0,y1,z,detail):
  # Thermal expansion gap separating the non-slip panels
  nx=ceil((x1-x0)/1.04);ny=ceil((y1-y0)/1.73)
  w=(x1-x0)/nx;d=(y1-y0)/ny
  for i in range(nx):
   for j in range(ny):
    c=(x0+w*(i+.5),y0+d*(j+.5),z-.034)
    deck.box(c,np.diag([w-.004,d-.004,.068]))
  joist.box(((x0+x1)*.5,(y0+y1)*.5,z-.25),np.diag([x1-x0-.02,y1-y0-.02,.38]))
  a=(x0,y0,z);b=(x0,y1,z);c=(x1,y1,z);d=(x1,y0,z)
  guard(a,b,detail);guard(b,c,detail);guard(c,d,detail)
  if detail:
   tubes.bend([x0+.097,y1-.097,z+1.16],.097,pi,.5*pi)
   tubes.bend([x1-.097,y1-.097,z+1.16],.097,.5*pi,0)
   for x in [x0,x1]:
    cap.plate([x,y0-.01804,z+1.16],.03424)
   for side,x in [(-1,x0),(1,x1)]:
    joist.box([x-.052*side,y1-.052,z-.115],np.diag([.228,.228,.051]))
 platform(17.38,22.37,-104.3,-94.97,240.35,True)
 platform(-32,-27,-96,-85.95,244.2,False)
 # The lower deck on the other side of the falls
 platform(-60.5,-45.6,93.5,99.6,193.25,False)
 tubes.emit('Rounded handrail & bolt shanks',rail,mesh,True)
 cap.emit('Post clamps',rail,mesh,True)
 posts.emit('Galvanized uprights',rail,mesh,bevel=.0026)
 wires.emit('Interlocking diamond infill',wire,mesh,True)
 fasteners.emit('M10 galvanised bolts',rail,mesh)
 sockets.emit('Infill retaining strip perforations',dark,mesh,True)
 deck.emit('Concrete panels',floor,mesh,bevel=.0021)
 joist.emit('Cantilevered box girder',dark,mesh)

def approaches(mesh):
 steel,concrete,dark,wire=materials()
 road,posts,tubes,path,beams,paint,glass,walls=[Batch() for _ in range(8)]
 Z=np.array((0.,0.,1.))
 def strip(batch,track,lateral,radius):
  co=np.stack([track-lateral*radius,track+lateral*radius],axis=1).reshape(-1,3)
  i=np.arange(len(track)-1)*2
  batch.add(co,np.stack([i,i+2,i+3,i+1],1))
 def sides(line,lateral,width,step,full):
  i=np.r_[np.arange(0,len(line)-1,step),len(line)-1]
  for sign in (-1.,1.):
   p=line[i]+lateral[i]*width*sign
   for h in ([.34,.73,1.09] if full else [.62]):
    a=p+Z*h
    tubes.tube(a[:-1],a[1:],.034 if full else .072,6)
   tubes.tube(p-.14*Z,p+Z*(1.09 if full else .68),.041,5)
 def tangent(t):
  l=np.cross(Z,np.gradient(t,axis=0))
  return l/np.linalg.norm(l,axis=1,keepdims=True)
 import crossings
 tracks=np.load('work/foss/routes.npz')
 for key,w in [('Rv7',4.1),('parking',7.5),('turnoff',2.95),('lookout',1.55),('trail',1.4)]:
  pts=tracks[key];lat=tangent(pts)
  foot=key in ('lookout','trail')
  strip(path if foot else road,pts,lat,w)
  crossings.roads(key,pts,lat,path,posts,tubes)
  if key=='Rv7':
   for s in (-1.,1.):strip(paint,pts+lat*(w-.27)*s+Z*.024,lat,.093)
   sides(pts,lat,w,7,False)
  if foot:sides(pts,lat,w-.05,3,True)
 # Two small car parks. Each surface follows the slope of its own turnout.
 rng=np.random.default_rng(12147)
 for idx,(center,h,t) in enumerate(tracks['pads']):
  road.box(center-.044*Z,[2*h,2*t,.103*Z])
  span=np.linalg.norm(h);h=h/span
  depth=np.linalg.norm(t);t=t/depth
  for k in [-.64,.66]:
   along=np.arange(-span+3.,span-1.,2.68)
   for i,x in enumerate(along):
    p=center+h*x+t*depth*k
    if idx==0:
     paint.box(p+.026*Z,[.136*h,5.14*t,.026*Z])
    if i==0 or rng.random()>(.74 if idx==0 else .19):continue
    camper=(rng.random()<.23)
    body=paint if camper else [beams,beams,paint,paint,posts,walls][rng.integers(6)]
    a=p-h*(1.34+rng.uniform(-.19,.19))+rng.uniform(-.29,.29)*t
    body.box(a+.59*Z,[1.87*h,(5.27 if camper else 4.37)*t,.86*Z])
    glass.box(a+1.21*Z,[1.75*h,3.19*t,.55*Z])
    if camper:
     body.box(a+1.85*Z+t*.56,[1.944*h,4.15*t,1.63*Z])
    body.box(a+1.51*Z,[1.78*h,2.97*t,.14*Z])
    for d in [-1.,1.]:
     c=a+t*1.46*d+.33*Z
     glass.tube(c-h*.987,c+h*.987,.31,7)
 crossings.stairs(tracks['stair'],path,posts,beams,tubes)
 # Huts and pasture barns on the flats above the car park.
 for i,a in enumerate(tracks['huts']):
  angle=rng.uniform(-.65,.65)
  u=np.array((np.cos(angle),np.sin(angle),0.))
  v=np.cross(Z,u)
  w=rng.uniform(4.6,8.2)
  d=rng.uniform(2.96,4.34)
  ht=rng.uniform(2.9,4.52)
  material=walls if rng.random()>.22 else beams
  material.box(a+(ht*.5-.86)*Z,[w*2*u,d*2*v,(ht+1.72)*Z])
  for sign in (-1,1):
   beams.beam(a+Z*(ht+1.96),a+v*(d+.53)*sign+Z*(ht-.09),2*w+.67,.29)
   for x in np.arange(-w+1.7,w-1.1,2.81):
    p=a+u*x+v*sign*(d+.061)+Z*1.72
    paint.box(p,[u*1.18,v*.164,Z*1.40])
    glass.box(p+v*sign*.081,[u*1.02,v*.085,Z*1.17])
   material.box(a+Z*(ht+.36)+u*sign*(w-.1),[u*.22,v*d*1.43,Z*.92])
 road.emit('Route 7',Graph('Asphalt').surface((.157,.145,.139,1),.69),mesh)
 walls.emit('Plateau huts',Graph('Red ochre').surface((.23,.045,.022,1),.69),mesh)
 posts.emit('Guard and cars',steel,mesh)
 tubes.emit('Cables and safety barriers',steel,mesh,True)
 path.emit('Lower lookout paths and step bridge',concrete,mesh)
 paint.emit('Road markings',Graph('White paint').surface((.76,.76,.72,1)),mesh)
 beams.emit('Bridge stringers and vehicles',dark,mesh)
 glass.emit('Windscreens',Graph('Windscreen').surface((.014,.022,.037,1),.22,metal=.55),mesh)

def dew(mesh):
 # Liquid caps retained on the rounded top side of the brushed handrail.
 rng=np.random.default_rng(7531)
 count=4230
 t=rng.uniform(-1.72,1.65,count)
 normal=np.stack([np.zeros(count),np.sin(t),np.cos(t)],1)
 o=np.array([17.4,-94.97,241.51])+rng.uniform(.14,4.79,(count,1))*np.array([1.,0,0])+normal*.03289
 o[2260:,0]=17.38
 o[2260:,1]=rng.uniform(-104.1,-95.1,count-2260)
 normal[2260:,:2]=normal[2260:,1::-1]
 o[2260:,0]+=normal[2260:,0]*.03289
 r=rng.uniform(.00025,.00174,count)**1.02
 axis=np.zeros_like(normal);axis[:2260,0]=1.;axis[2260:,1]=-1.
 u=np.cross(normal,axis)
 angle=np.linspace(0,np.pi*2,11,endpoint=False)
 v=r[:,None,None]*(np.cos(angle)[None,:,None]*axis[:,None,:]+np.sin(angle)[None,:,None]*u[:,None,:]*rng.uniform(.85,1.27,(count,1,1)))
 rings=[]
 for a in np.linspace(.0,1.53,4):
  rings.append(o[:,None,:]+v*np.cos(a)+.68*r[:,None,None]*normal[:,None,:]*np.sin(a))
 co=np.stack(rings,1).reshape(-1,3)
 i=np.arange(count)[:,None,None]*44+np.arange(3)[None,:,None]*11+np.arange(11)[None,None,:]
 j=np.roll(i,-1,axis=2)
 f=np.stack([i,j,j+11,i+11],3).reshape(-1,4)
 g=Graph('Dew on metal')
 b=g.set(g.node('BsdfPrincipled'),Base_Color=(.64,.69,.73,1),IOR=1.34,Roughness=.065,Transmission_Weight=.91)
 from nodes import bind
 bind(g.tree,g.out.inputs['Surface'],b.outputs[0])
 ob=mesh('Retained mist beads',co,f,g.mat)
 ob.visible_shadow=False

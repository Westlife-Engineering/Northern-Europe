"""Step bridge, old arch upstream and Route 7 overpass in metre units."""
import numpy as np
Z=np.array([0.,0.,1.])
def normalize(p):return p/np.linalg.norm(p)
def stairs(track,path,steel,beams,cables):
 a,b=track
 y=normalize((b-a)*(1.-Z));x=np.cross(y,Z)
 # Flights with landings; rails follow the breaks in pitch continuously.
 depth=np.linalg.norm((b-a)*(1-Z))
 flights=np.array([14,17,16,17,18,17,16,17,17,18,14])
 h=(a[2]-b[2])/flights.sum()
 rests=np.array([1.84,2.7,2.78,2.6,2.42,4.4,2.58,2.64,2.98,3.1,2.51,2.04])
 d=(depth-rests.sum())/flights.sum()
 p=a.copy()
 def run(p,q):
  length=np.linalg.norm(q-p)
  for s in (-1,1):
   off=x*1.14*s
   beams.beam(p+off-Z*.39,q+off-Z*.39,.11,.78)
   beams.beam(p+off-Z*.724,q+off-Z*.724,.26,.1)
   steel.beam(p+off+Z*.085,q+off+Z*.085,.045,.087)
   pt=np.linspace(p,q,int(np.ceil(length/1.22))+1)+off
   cables.tube(pt-Z*.37,pt+Z*1.18,.026,6)
   cables.tube(p+off+1.17*Z,q+off+1.17*Z,.044,9)
   for z in np.linspace(.25,1.045,9):
    cables.tube(p+off+z*Z,q+off+z*Z,.006,4)
  for o in np.linspace(p,q,max(2,int(length/1.24))):
   beams.box(o-Z*.56,[x*2.37,y*.19,Z*.33])
  beams.beam(p-.35*Z,q-.35*Z,2.26,.31)
  return q
 for i,length in enumerate(rests):
  q=p+length*y
  path.beam(p-Z*.093,q-Z*.093,2.28,.182)
  p=run(p,q)
  if i==len(flights):break
  for j in range(flights[i]):
   t=p+(d*y-h*Z)*j
   path.box(t+.5*d*y-Z*h*1.15,[2.26*x,y*(d+.02),Z*1.78*h])
   steel.box(t+.051*y-Z*h*.24,[2.28*x,y*.052,Z*.03])
  p=run(p,p+flights[i]*(d*y-h*Z))
 for t,end in [(.413,[-105.73,-42.,193.2]),(.664,[-94.27,12.2,181.9])]:
  p=a+(b-a)*t
  end=np.array(end)
  for s in [-1,1]:
   low=end+x*1.06*s
   high=p+x*.94*s
   beams.beam(high,low,.43,.62)
   steel.box(low,[x*.8,y*1.1,Z*.94])
   beams.box(high-Z*.57,[x*.63,y*2.04,Z*.87])
  for k in [.14,.68,.87]:
   mid=p+(end-p)*k
   beams.beam(mid-x,mid+x,.34,.28)

def roads(key,track,lat,concrete,steel,cables):
 X,Y,H=track.T
 if key=='Rv7':
  ix=np.where((X<-498)&(Y>68)&(Y<146))[0]
  line=track[ix]
  for p,q in zip(line[::3],line[3::3]):
   concrete.beam(p-Z*.53,q-Z*.53,8.36,1.)
  for j in ix[16::30]:
   t=np.cross(lat[j],Z)
   c=track[j]-Z*1.37
   concrete.box(c,[lat[j]*8.52,t*1.65,Z*.99])
   for s in [-1,1]:
    o=c+2.6*s*lat[j]
    concrete.tube(o,o-Z*11.,.66,9)
 elif key=='turnoff':
  js=np.where((Y>11)&(Y<67))[0]
  def dz(y):return np.clip(11.4-10.2*np.sqrt(max(0.,1.-((y-37)/16.6)**2)),1.,11.4)
  # Solid spandrel above the barrel. Use wedges so the intrados remains continuous.
  for j in js[:-1]:
   p,q=track[j:j+2]
   u,v=lat[j:j+2]*2.91
   m=p-Z*dz(p[1]);n=q-Z*dz(q[1])
   co=np.array([m-u,m+u,n+v,n-v,p-u-Z*.06,p+u-Z*.06,q+v-Z*.06,q-v-Z*.06])
   concrete.add(co,np.array([[0,1,2,3],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]]))
  for s in (-1.,1.):
   pts=track[js]+lat[js]*s*2.86
   for p,q in zip(pts,pts[1:]):
    concrete.beam(p+Z*.16,q+Z*.16,.31,.41)
   cables.tube(pts[:-1]+Z,pts[1:]+Z,.061,8)
   cables.tube(pts[::3],pts[::3]+Z,.063,7)

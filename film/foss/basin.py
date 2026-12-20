"""Low gorge cross-sections. Keep the original fall contacts and rim elevations."""
import numpy as np
from shape import ramp,section,LOWER
def enlarge(points):
 p=np.ascontiguousarray(points,dtype='f').copy()
 x,y,z=p.reshape(-1,3).T
 keep=(y>64.)&(y<704.)&(x>-178.)&(x<368.)&(z<162.)
 if not np.any(keep):return p
 a,b,h=x[keep],y[keep],z[keep]
 center,bed,half,_=section(b,LOWER)
 height=h-bed
 dx=a-center
 # The small point bars and the river bend shear together. Project the
 # stations perpendicular to the original stream rather than in screen space.
 u=np.array([64,84,97,121,138,151,164,172,184,206,229,254,271,295,329,372,409,474,528,620],float)
 scale=np.interp(b,u,[1.,1.03,.91,.85,.92,.81,.87,1.04,1.12,1.08,.95,1.15,1.17,.92,.845,.81,.89,.94,1.,1.])
 move=np.interp(b,u,[0.,0.,-1.,-1.54,-2.81,-3.81,-4.42,-3.51,-1.4,1.38,3.27,4.08,2.9,1.6,-1.,.53,1.49,0.,0.,0.])
 along=move+dx*(scale-1.)
 side=np.abs(dx)-half
 key=ramp(0.,31.,side)
 along*=ramp(33.,.1,side)
 east=ramp(-.3,.3,dx)
 # The eroded lower hollows are broader than the topographic saddle.
 # Behind the hanging buttress the right-bank fan extends to the foot of
 # the bedrock, and a low grassy bench remains above the second rapid.
 dome=ramp(64.,148.,b)*ramp(704.,448.,b)*ramp(162.,51.,h)
 dome*=ramp(244.,92.,side)*ramp(-178.,-113.,a)*ramp(368.,305.,a)
 right=12.9+6.07*ramp(186.,274.,b)+4.73*ramp(178.,114.,b)
 left=-5.91-3.71*ramp(181.,294.,b)
 span=dome*key*(east*right+(1.-east)*left)
 shift=along*ramp(19.,3.,height)+span
 x[keep]=a+shift
 return p

def check():
 from pathlib import Path
 root=Path('work/foss')
 for key in ['fault','gorge','jointed','blocks','inlet','spurs','river','fans']:
  p=np.load(root/(key+'.npz'))['co']
  q=enlarge(p)
  d=(q-p).reshape(-1,3)
  change=np.linalg.norm(d,axis=1)
  print(key,int(np.count_nonzero(change)),change.max(),'m')
  assert np.all(np.isfinite(q))
  assert not np.any(change[p.reshape(-1,3)[:,1]<64.])
 # Check lateral ordering at river level and above the talus. Reversed
 # sections would fold the bank geometry on top of the water.
 for height in [-21.,2.,35.,78.,120.]:
  x,y=np.meshgrid(np.arange(-187,362,.75),np.arange(63,710,.95))
  a=enlarge(np.stack([x,y,x*0.+height],axis=2))
  gap=np.diff(a[:,:,0],axis=1)/.75
  print('height',height,'lateral derivative',gap.min(),gap.max())
  assert gap.min()>.17
if __name__=='__main__':check()

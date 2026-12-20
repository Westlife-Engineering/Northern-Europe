"""Wind-pruned slopes above the falls. Keep the spruce groups and lower valley."""
import numpy as np
from scipy.ndimage import map_coordinates
from prepare import root,n,ramp,dump
R=np.random.default_rng(99253)
def climate(x,y,z):
 # Exposure increases uphill. Pockets of birch grow along shallow oblique
 # hollows, passing into willow scrub and open heath above the timberline.
 exposure=ramp(81.,151.,x)*ramp(189.,264.,z)*ramp(2873.,1735.,y)
 plain=n(.014*x,.011*y,.018*z)
 layer=n(.042*x,.024*y,.186*(z-.27*x+.043*y))
 field=n(.025*x,.029*y,.043*z)
 rough=n(.135*x,.096*y,.126*z)
 pocket=ramp(-.29,.69,.76*plain+.71*layer+.45*field+.33*rough)
 ribbon=ramp(-.53,.51,.52*plain+.91*layer+.29*field+.58*rough)
 return exposure,pocket,ribbon
def low(label,source):
 d=dict(np.load(root/(source+'_'+label+'.npz')))
 p=d['co']
 x,y,z=p.T
 exposure,pocket,ribbon=climate(x,y,z)
 # A few mature birches remain on the first terrace. Keep the two dark
 # groups of spruce at the cliff lip as separate, individually sited trees.
 refuge=ramp(374.,244.,z)*pocket**2
 retain=(.092 if label in ['mid','north'] else .041)*refuge
 if label=='ridge':retain=.076*refuge
 use=R.random(len(p))<exposure*(1.-retain)
 new=use&(R.random(len(p))<(.44+.56*ribbon))
 count=int(new.sum())
 scale=d['growth']
 h=R.uniform(.78,2.37,count)*(.714+.415*ribbon[new])
 h*=1.+.37*refuge[new]
 z[new]+=.039*(scale[new,2]-h)
 scale[new]=h[:,None]*R.uniform(.78,1.17,(count,3))*[1.57,1.42,.88]
 d['variant'][new]=R.integers(10,15,count)
 keep=new|~use
 dump('heath_'+label,{key:val[keep] for key,val in d.items()})
 print('Lowered',label,count,'removed',(use&~new).sum())
def slope():
 d=np.load(root/'gorge.npz')
 p=d['co']
 x,y,z=p.transpose(2,0,1)
 good=(x>122.)&(x<1070.)&(y>-148.)&(y<1380.)&(z>207.)&(z<594.)&(d['steep']<.56)
 a,b=np.nonzero(good)
 x,y,z=p[a,b].T
 exposure,pocket,ribbon=climate(x,y,z)
 soft=ramp(.53,.18,d['steep'][a,b])
 edge=ramp(-143.,-61.,y)*ramp(1165.,703.,y)*ramp(127.,171.,x)*ramp(545.,352.,z)
 area=np.gradient(d['ys'])[a]*np.gradient(d['xs'])[b]
 band=ramp(229.,149.,x)*ramp(-65.,-22.,y)*ramp(188.,43.,y)
 wet=ramp(9.,16.,np.sqrt((x-155.)**2+(y-5.)**2+(z-252.)**2))
 key=area*wet*soft*exposure*edge*(.031+.139*pocket+.83*ribbon**1.91)
 key*=.91+1.87*band+1.11*ramp(437.,161.,x)
 idx=R.choice(len(a),13621,p=key.astype(float)/key.sum(dtype=float))
 coord=np.stack([a[idx],b[idx]])+R.uniform(-.5,.5,(2,len(idx)))
 co=np.stack([map_coordinates(plane,coord,order=1) for plane in p.transpose(2,0,1)],axis=1)
 assert np.isfinite(co).all()
 h=np.exp(R.uniform(np.log(.62),np.log(2.58),len(idx)))
 h*=(.71+.49*ribbon[idx]+.35*pocket[idx])*(.97-.41*band[idx])
 co[:,2]-=.036*h
 spin=R.normal(0.,.18,co.shape)
 spin[:,2]=R.uniform(-np.pi,np.pi,len(co))
 scale=h[:,None]*R.uniform(.85,1.16,co.shape)*[1.39,1.51,.84]
 variant=R.choice([10,11,12,13,14,10,11,12,13,14,15,16,17,18,19],len(co))
 dump('heath_folds',dict(co=co.astype('f'),growth=scale.astype('f'),spin=spin.astype('f'),variant=variant.astype('i')))
if __name__=='__main__':
 for key,source in [('spruce','grove'),('ridge','grove'),('juniper','grove'),('north','grove'),('far','valley'),('mid','rooted')]:
  low(key,source)
 slope()

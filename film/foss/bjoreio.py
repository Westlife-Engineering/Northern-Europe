"""Bjoreio below the falls. The low bank and the bedrock bank have different profiles."""
import numpy as np
from shape import ramp,clamp,LOWER
from scipy.interpolate import PchipInterpolator
from scipy.integrate import cumulative_trapezoid
# Important outcrops and riffle stones, above submerged terrain.
# x, y, height of centre relative to water, three local radii.
STONES=np.array([
 (17.5,105.,-.66,1.91,2.56,1.58),(12.5,108.,-.33,2.15,1.56,1.06),
 (14.,111.8,-.55,1.21,1.74,1.01),(16.2,113.,-.66,1.35,1.69,.74),
 (20.7,135.,-.81,3.86,2.06,1.41),(20.9,137.,-.33,1.52,1.84,1.31),
 (26.,154.5,-.51,.7,1.,.85),(29.4,155.,-.41,.81,1.23,1.1),
 (29.4,162.6,-.46,.72,1.65,.85),(30.2,167.7,-.32,.84,1.3,.61),
 (24.1,190.9,-.41,.79,.81,.66),(21.1,195.7,-.46,.84,1.02,.97),
 (19.3,207.2,-.71,1.34,1.19,.99),(9.4,208.3,-.55,1.28,1.08,.91),
 (-1.9,224.7,-.66,1.32,1.68,1.18),(-6.1,229.7,-.4,.85,1.18,.91),
 (-1.6,234.7,-.77,1.87,1.38,1.17),(-6.2,240.4,-.8,1.39,1.75,1.23),
 (-5.4,251.3,-.31,.75,.69,.97),(-11.4,264.2,-.67,1.76,1.28,1.08),
 (5.9,288.2,-.53,1.31,1.39,.71),(7.1,290.5,-.55,1.26,2.04,1.8),
 (8.5,291.9,-.52,1.58,1.84,1.51),(11.8,294.9,-.49,1.43,1.56,1.17),
 (25.2,306.,-.4,1.21,1.75,1.05),(26.,309.2,-.59,1.21,1.38,1.41),
 (30.5,311.6,-.64,1.8,2.51,1.18),(32.1,313.8,-.43,.95,1.34,.87)])
def carve(x,y,z,profile,n):
 cx,h,w,energy=profile(y,LOWER)
 dist=x-cx;ad=np.abs(dist)
 wav=1.3*n(.064*x,.078*y,y*0+2)+.66*n(.25*x,.22*y,x*0+3)
 shore=ad-w+wav
 right=ramp(-2,1,dist)
 left=1.-right
 mid=ramp(-11,15,y)*ramp(1730,1602,y)
 sediment=ramp(19,64,y)*ramp(665,442,y)
 bed=shore*.37-.16
 # The left rock wall meets the water nearly vertically for 155 metres.
 # A low shingle fan laps onto the right bank, grading to a moist grass shelf.
 bed=np.clip(bed,-4.25,0.)
 cliff=left*ramp(254,176,y)
 bank=np.maximum(shore,0.)
 slope=cliff*.91+(1.-cliff)*(.11+.005*bank)
 surface=h+bed+slope*bank
 k=mid*ramp(6.+(1.-cliff)*30,-.94,shore)
 z+=k*(surface-z)
 # Keep the riverbed clear at the impact and extend the scree on the right.
 fill=mid*ramp(4,21,y)*ramp(218,140,y)*ramp(44-36*cliff,1.5,shore)
 z+=fill*np.minimum(0.,surface+.15-z)
 reach=ramp(11,36,y)*ramp(640,404,y)
 z+=.85*reach*ramp(-2,3,shore)*ramp(65,26,shore)*np.maximum(0.,h+.13*bank-z)
 z+=ramp(5,9,shore)*ramp(55,21,shore)*reach*n(x*.12,y*.18,h*.48)*.42
 sand=ramp(36,19,shore)*ramp(-1.2,1.5,shore)*sediment*(1.-cliff)
 moss=n(x*.052,y*.04,h*.06)
 wet_grass=right*ramp(123,172,y+8*moss)*ramp(510,391,y)*ramp(3,16,shore+4.6*moss)
 wet_grass+=left*ramp(174,201,y)*ramp(305,243,y)*ramp(0,18,shore+6*moss)
 wet_grass*=ramp(51,22,shore)*ramp(28,8,z-h)
 dry=ramp(-2.8,6.5,shore)*mid+1.-mid
 return z,dry,sand,wet_grass

def riffles(t,x,d,z,w,u,foam,n):
 route=PchipInterpolator(LOWER[:,0],LOWER[:,1:],axis=0)
 # Integrated travel time avoids the stretched patterns made by x - v(x)*t.
 q=t[:,0]
 speed=np.clip(1.38+5.1*foam[:,0]+.26*np.abs(route(q,nu=1)[:,0]),.92,7.2)
 speed*=.45+.55*ramp(22,82,q)
 clock=cumulative_trapezoid(1./speed,q,initial=0).astype('f')
 clock=clock[:,None]+.035*np.sin(u*5.1)
 shock=np.zeros_like(t);tail=np.zeros_like(t)
 lateral=d.copy()
 strength=foam.copy()
 # Hydraulic pile-up at a rock; paired spreading wedges behind it.
 for X,Y,_h,a,b,_c in STONES:
  c=route(Y)[0]
  m=np.s_[np.searchsorted(q,Y-7):np.searchsorted(q,Y+19),:]
  y=t[m]-Y
  dx=d[m]-(X-c)
  delta=(y/b)**2+(dx/a)**2
  pulse=np.exp(-((np.sqrt(delta)-1.)/.42)**2)*ramp(1.15,-.6,y/b)
  adv=np.maximum(0.,y)
  rough=n(.65*x[m],.53*t[m],t[m]*.37)
  dx2=dx+.33*rough+.14*adv*np.sin(.47*Y)
  offset=np.abs(dx2)-.86*a-(.16+.08*np.sin(.65*Y))*adv
  wake=(np.exp(-(offset/(.48+.14*adv))**2)*
        ramp(-.33,.48,y)*ramp(7.81+.84*rough,1.35,y))
  wake*=np.clip(.78+.26*rough+.25*np.tanh(dx2)*np.cos(Y*2.2),.21,1.)
  shock[m]=np.maximum(shock[m],pulse)
  tail[m]=np.maximum(tail[m],wake)
  lateral[m]-=.69*dx/np.maximum(.98,delta)
  clock[m]+=np.sign(y)*.22/np.maximum(.7,delta)
 # Narrow transverse ledges break the surface of the river.
 for at,dx,spread,energy in [(110,-3.,2.8,.33),(151.,-.5,2.25,.98),(156,1.,1.73,.77),
                              (194,2.,1.75,.25),(230.,-3.2,2.12,.33),(258.,4.,1.24,.33),
                              (277,-2.,1.65,.4),(292.,2.,3.47,.44),(310.,-3.,3.1,.41)]:
  wt=1/(1+((t-at-.12*d-.24*n(.11*t,.35*d,x*.4))/spread)**2)
  strength+=energy*wt*ramp(9.,2.,np.abs(d-dx))
 z+=.195*shock+.084*tail+.162*np.maximum(strength-foam,0.)
 strength=np.minimum(strength,.69)
 strength+=.22*shock+.17*tail
 strength*=.89+.14*n(.34*x,.24*t,.16*t)
 # Prevent a straight cut where water meets an irregular bank.
 z-=ramp(1.21,1.84,np.abs(u))*3.6
 return z,np.stack([clock,lateral,strength],2),np.stack([strength,shock,tail],2)

"""Continuous section through the shoulder of the lookout to the main terrain."""
import numpy as np
from prepare import n,ramp

def line(x):
 running=-100.72-.218*(x-12)+1.16*np.sin((x+3)*.22)
 # Cubic entry curve, tangent to the approach and the back of the deck.
 t=np.clip((x-11.5)/5.95,0.,1.)
 edge=-100.66713-4.39287*t*t*(3.-2.*t)-2.81*t*(1.-t)**2
 return np.where(x>11.5,edge,running)
def surface(x,y):
 d=y-line(x)
 a=n(x*.29,y*.33,x*0+.5)
 b=n(x*1.55,y*1.7,x*0+.11)
 c=n(x*4.2,y*4.1,y*0+.24)
 cliff=d-(3.96+.60*np.sin(.43*x)+.34*a)
 ground=239.99+np.clip(.074*(14-x),0,2.85)+ramp(5,-12,x)*1.6
 ground+=.15*np.sin(x*.52-.46)
 ground+=(244.12-ground)*ramp(-22,-28,x)
 end=ramp(12.8,16.6,x)
 ground+=(240.327-ground)*end
 # Taper into the concrete at the back of the cantilever.
 dist=np.abs(d)-.96+.09*b+.066*a
 dist+=np.maximum(x-22.45,0.)
 hummock=ramp(-.11,.8,dist)*(.145*a+.054*b+.048*c+.095)
 drop=np.maximum(0.,cliff)**1.46*2.3
 drop+=ramp(14.67,17.02,x)*np.maximum(0.,d-1.07)**1.58*1.05
 return ground+hummock*ramp(17.7,16.6,x)-drop,dist,cliff,a
def blend(x,y,cliff):
 t=y-line(x)
 return (ramp(-36,-30,x)*ramp(29,24,x)*ramp(-8,-4.,t)*ramp(1.20,.16,cliff)*ramp(1.7,1.2,t+5.*(1.-ramp(14.67,17.02,x))*(-1)))
def buttress(xs,ys,co,fields):
 I=np.searchsorted(ys,[-139,-66]);J=np.searchsorted(xs,[-51,48])
 idx=np.s_[I[0]:I[1],J[0]:J[1]]
 x,y=np.meshgrid(xs[J[0]:J[1]],ys[I[0]:I[1]])
 t=y-line(x)
 h,_,c,_=surface(x,y)
 w=ramp(-47,-34,x)*ramp(41,28,x)*ramp(-19.,-7.,t)*ramp(11.,3.52,c)
 # Retain angular facets on the lower rock face.
 stone=n(x*.34,y*.24,h*.15)+.37*n(x*.86,y*.88,h*.62)
 h+=ramp(.33,4.2,c)*stone
 h-=.203
 a,b,z=co[idx].transpose(2,0,1)
 a+=w*(x-a); b+=w*(y-b)
 z+=w*(h-z)
 fields['steep'][idx]+=w*(ramp(-.8,1.8,c)-fields['steep'][idx])

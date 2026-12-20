"""Foliation, two fracture sets and broken schist ledges in local metres."""
import numpy as np
from shape import ramp

def reshape(x,y,z,steep,river,rugged,dx,dy,delta,scale,n):
 # A metre-scale DTM rounds the crest of the pale face above the spillway.
 # Align the exposed planar sections by the measured 130-m contour.
 front=ramp(24.,41.,y)*ramp(214.,146.,y)*ramp(-8.,-36.,x)*ramp(-92.,-56.,x)
 front*=ramp(44.,89.,z)*ramp(194.,166.,z)
 contour=np.interp(y,[19.,34.,44.,51.,63.,78.,92.,101.,116.,130.,142.,159.,181.],
                    [-62.,-50.,-51.,-47.,-44.,-40.,-41.,-42.,-47.,-49.,-48.,-52.,-62.]).astype('f')
 x=x+.69*front*(contour-.124*(z-130)-x)
 mask=ramp(5.,26.,z)*ramp(297.,238.,z)*ramp(970.,342.,np.hypot(x,y))*ramp(.16,.55,steep)
 mask*=river
 # Long north-east trending planes; the much shorter transverse joints terminate
 # into these. The secondary joints are slightly offset between strata.
 a=x*.603+y*.811
 b=y*.568-x*.772
 bed=z+.19*x-.23*y
 warping=n(.058*a,.032*b,.023*z)
 micro=n(.46*a,.41*b,.34*z)
 q=a+.145*z+2.4*warping+.21*micro
 g=b-.226*z+1.78*warping+.24*micro
 rng=np.random.default_rng(192399)
 def joints(q,g,spacing,phase):
  # Measured clefts vary in spacing, width and continuity down the face.
  k=np.arange(-3600,3600,dtype='f')
  pos=np.cumsum(rng.uniform(.55,1.72,len(k)))
  pos=(pos-pos[len(k)//2])*spacing
  shear=.096*np.sin(q/7.)+.123*np.sin(g/19.)+phase
  tone=np.interp(q,pos,k).astype('f')+shear
  nearest=np.floor(tone+.5).astype('i')
  offset=tone-nearest
  factor=rng.uniform(.24,1.08,len(k)).astype('f')[nearest]
  width=rng.uniform(12.,28.,len(k)).astype('f')[nearest]
  fissure=np.exp(-(offset*width)**2).astype('f')
  jump=np.tanh(offset*29.)-2.*offset
  return (factor*(.42*jump-.83*fissure)).astype('f'),factor*fissure
 slope,black=joints(q,b,13.1,.43)
 splinter,secondary=joints(g,q,7.35,.61)
 band,ledge=joints(bed+warping*1.25+micro*.25,b,12.75,.12)
 hard=n(.061*a,.076*b,.015*z)
 erosion=ramp(-.28,.46,hard)
 black*=.23+.77*ramp(-.67,.39,n(.104*a,.063*b,.042*z))
 seams=np.maximum(black,.77*secondary*erosion)
 seams=np.maximum(seams,.67*ledge*(1.-erosion))
 field=1.55*slope+1.17*splinter*erosion+1.18*band*(1.-erosion)
 block=1.74*np.tanh(hard*2.61)+.61*hard
 # Retain the rough broken relief on the lower shelves and the measured cascade.
 k=mask*(.47+.41*front)*rugged
 width=1.01*field+.94*block+.31*warping+.079*micro
 ds=delta*(1.-.43*mask-.21*front)+width*k
 # Stable fracture relief on almost vertical faces, without lifting the lip.
 return x-ds*dx,y-ds*dy,z+ds/scale,seams*mask

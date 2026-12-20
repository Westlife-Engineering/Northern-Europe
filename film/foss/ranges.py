"""Model the dark and light cliff bands in the longer view to Måbødalen."""
import numpy as np
from prepare import root,n,ramp
from scipy.spatial import cKDTree
def shift(g):
 p=g['co']
 x,y,z=p.transpose(2,0,1)
 eligible=(x>126.)&(x<873.)&(y>335.)&(y<2204.)&(z>40.)&(z<530.)
 x,y,z=p[eligible].T
 steep=g['steep'][eligible]
 a=n(.0113*x,.0098*y,.0121*z)
 b=n(.0184*x,.0241*y,.0216*z)
 c=n(.072*x,.076*y,.058*z)
 # The outer cliff appears as an oblique series of narrow bright planes
 # over a much darker band, interrupted by gullies that run to the trees.
 u=y+.72*z-.32*x+6.8*a+1.37*b
 w=z-.23*x+.17*y+11.46*a+4.11*b+1.81*c
 v=x-.48*y-.36*z+5.27*a+.74*b
 joint=n(.032*u,.013*v,.007*w)
 flank=n(.078*v,.012*u,.004*w)
 quartz=n(.019*u,.031*v,.012*w)
 western=ramp(417.,706.,y)*ramp(2160.,1837.,y)
 exposure=ramp(139.,231.,x)*ramp(752.,621.,x)
 high=ramp(43.,115.,z)*ramp(479.,333.,z)
 band=western*exposure*high
 steepface=ramp(.264,.55,steep)*band
 # A thin dark rib under the highest limestone-coloured exposure.
 cap=ramp(48.,4.,np.abs(z-(296.-.061*(y-1235.))+14.*a+8.21*b))
 cap*=ramp(1107.,743.,y)*ramp(365.,581.,y)
 blade=ramp(.13,1.05,joint+.42*flank+.51*a+.36*c)
 hot=ramp(.12,1.04,.61*joint+.72*quartz+.31*flank+.28*c)
 lower=z-.099*(y-1146.)+.094*(x-379.)
 pale=ramp(71.,13.,np.abs(lower-203.+12.*a+8.*b))*ramp(238.,76.,np.abs(y-1172.+35.*a+11.*b))
 black=ramp(85.,21.,np.abs(lower-129.+13.*b+5.*c))*ramp(282.,122.,np.abs(y-1240.+58.*a))
 dark=np.maximum.reduce([ramp(-.67,.38,-.61*joint+.69*flank-.61*b),.91*cap,black])
 light=np.maximum.reduce([.74*hot,.74*blade,.97*pale])
 light*=1.-.77*black
 rock=ramp(.221,.614,steep)*band*.925
 pigment=np.zeros_like(p)
 pigment[eligible]=np.stack([rock,light,np.maximum(.78*dark,black)],1)
 # Avoid moving the foothill trees, river or the ridge-line silhouette.
 sculpt=band*ramp(.44,.73,steep)
 buffer=[]
 for key in ('mid','far','spruce','north','juniper'):
  trees=np.load(root/('grove_'+key+'.npz'))['co']
  xx,yy,zz=trees.T
  q=(xx>102.)&(xx<900.)&(yy>303.)&(yy<2242.)&(zz>14.)&(zz<542.)
  buffer.append(trees[q])
 d,_=cKDTree(np.concatenate(buffer)).query(p[eligible],distance_upper_bound=23.,workers=2)
 sculpt*=ramp(9.,20.,np.minimum(d,23.))
 rise=(6.21*blade+2.11*hot-6.79*dark+1.49*b+1.21*c)*sculpt
 p[eligible]+=rise[:,None]*np.array([-.672,.227,.594])
 g['banding']=pigment
 print('Outer bands',int((rock>.05).sum()),'oblique face offsets',np.round([rise.min(),rise.max()],2))

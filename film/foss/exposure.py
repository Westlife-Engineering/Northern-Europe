"""Mineral zoning on the broken cliff, in local tangent coordinates."""
from prepare import root,n,ramp,dump
import numpy as np

def material():
 src=np.load(root/'fault.npz')
 x,y,z=src['co'].transpose(2,0,1)
 quartz,fresh,black=src['mineral'].transpose(2,0,1)
 # The white flake beside the secondary fall recedes obliquely under the
 # oxidized rock. Irregular contacts, and smaller stepped laminae either side.
 s=-y-.1*(x-118.)
 v=z-.31*(x-115.)
 joint=n(.17*s,.096*(v-s),.077*x)
 medium=n(.337*x,.693*s,.216*v)
 rough=n(1.142*x,.921*s,.984*v)
 lever=n(.089*x,.049*y,.061*z)
 seam=n(.11*s,.348*(v-1.16*s),.099*x)
 drag=n(.029*z,.14*(s-.68*x),.072*y)
 s=s+1.67*joint+.65*medium+.27*rough
 v=v+1.19*lever+.92*joint+.81*medium+.31*rough
 head=np.interp(s,[2,11,20,24,28,32,41,46,50,57,66,75],[155,175,187,190,199,202,206,205,209,210,207,204])
 foot=np.interp(s,[3,11,15,28,35,41,44,53,61,68,76],[157,158,154,159,164,173,172,186,188,201,202])
 margin=np.minimum.reduce([head-v,v-foot,s-7.9-.14*(v-163.),69.-s])
 local=ramp(78.,93.,x)*ramp(144.,121.,x)*ramp(1.,11.,s)*ramp(74.,61.,s)*ramp(109.,152.,z)
 local*=ramp(235.,206.,z)
 copper=ramp(-.89,1.33,margin)
 shell=ramp(-9.61,.35,margin)
 q=np.maximum(copper,.21*shell)
 quartz=quartz+local*(q-quartz)
 rear=ramp(.58,1.18,lever+.39*seam+.29*rough)
 quartz+=.165*local*rear
 # A dark cavity underneath the overhanging toe. A lighter tab displaces
 # the grey margin either side where coarse fresh granite is exposed.
 cavity=ramp(-15.,-5.,v-foot)*ramp(5.8,-.8,v-foot)*ramp(21.,34.,s)*ramp(71.,61.,s)
 cave=np.maximum(cavity*ramp(-.7,.28,joint+.38*seam),.731*cavity)
 vein=np.abs(v-153.-.58*(s-18.)-.76*seam-1.17*lever)
 rim=ramp(5.87,.95,vein)*ramp(46.,26.,s)*ramp(9.,15.,s)
 rift=ramp(2.44,.54,np.abs(margin+.91))
 rift*=ramp(-.86,.21,medium+.58*seam)
 blade=ramp(1.81,.41,np.abs(v-184.-1.21*(s-28.)+.42*medium-.71*seam))
 blade*=ramp(17.,29.,s)*ramp(49.,43.,s)
 # The upper diagonal and a small sliver of near-black schist interrupt
 # the fresh scar. Break the very long runs of parallel dark seams.
 dip=ramp(.16,.78,joint+.41*seam+.24*rough)
 black*=1.-.55*local
 shadow=np.maximum.reduce([.404*cave,.86*rift,blade*(.53+.47*dip)])
 black=np.maximum(black,local*shadow)
 base=ramp(4.,.86,np.abs(margin-2.94))*ramp(-.39,.77,medium+.41*seam)
 fancy=np.maximum.reduce([.413*base,rim,copper*.59*ramp(.129,.92,seam+.31*joint+.48*medium)])
 fresh=fresh*(1.-local*.67)+local*fancy
 # Beyond the water the top buttress shows a higher, cool, pale fracture
 # enclosed by a darker fold. Let several pale laminae cross to its left.
 a=n((z+.36*x)*.108,y*.12,.094*x)
 slide=y-.124*(z-202.)+1.91*lever+.95*joint+.32*rough
 low=167.+.38*slide+5.14*a
 high=238.+1.81*lever+.93*medium
 north=ramp(104.,132.,x)*ramp(165.,152.,x)*ramp(low-3.,low+3.,z)*ramp(high+.52,high-1.11,z)
 brk=ramp(-3.,11.,slide)*ramp(38.,23.,slide)
 fold=ramp(-.85,.75,a+.62*medium+.37*seam)
 upper=north*brk*(.16+.79*fold)
 column=ramp(5.,1.,np.abs(slide-33.-1.19*a))*north
 shadow=column
 black=np.maximum(black,shadow*(.831-.51*dip))
 # Work out a second, more angular flake crossing the weathered beds.
 # Two conjugate fracture families have different attitudes. On the lower
 # edge the granite bends forward with a hard wet shadow inside the notch.
 diagonal=s-.234*(v-173.)+.448*drag+.274*rough
 notch=diagonal-11.4-.72*lever
 left=ramp(5.,.31,np.abs(notch))*ramp(123.,145.,z)*ramp(204.,179.,z)
 flange=ramp(-.17,3.16,notch)*ramp(10.87,4.65,notch)
 flank=ramp(3.21,.49,np.abs(notch-5.38-.44*joint))
 toe=ramp(15.8,32.2,s)*ramp(66.,49.,s)*ramp(-23.,-9.,v-foot)*ramp(4.,-1.48,v-foot)
 blade2=ramp(1.9,.31,np.abs(v-166.-.46*(s-30.)+.41*joint))
 blade2*=ramp(21.,29.,s)*ramp(49.,36.,s)
 black=np.maximum(black,np.maximum.reduce([.89*left,.68*blade2,.44*toe]) * local)
 rim=np.maximum(.41*rim,flank*ramp(132.,151.,z)*ramp(181.,167.,z))
 quartz*=1.-.72*local*ramp(21.,47.,s)*ramp(1.91,-4.23,v-foot)
 fresh*=1.-.42*local*ramp(24.,42.,s)
 # A tall remnant of white pegmatite forms the inner lip of the break.
 # Beneath it a bluish plane cuts diagonally across the rusted shoulder.
 tab=np.interp(s,[3.,8.,15.,21.,26.,32.,38.,44.],[164.,165.,162.,158.,157.,159.,162.,167.])
 front=v-tab+.57*lever-.48*seam
 reach=ramp(4.1,10.,s)*ramp(43.,32.,s)
 upright=ramp(-4.72,-1.04,front)*ramp(4.6,1.16,front)*reach
 blackline=ramp(3.1,.49,np.abs(front+5.94))*reach
 wall=ramp(-5.,1.3,v-170.-.45*(s-27.)+1.13*lever)
 wall*=ramp(9.1,5.1,v-170.-.45*(s-27.)+.61*joint)
 panel=wall*ramp(20.,29.,s)*ramp(47.,38.,s)
 thin=ramp(2.6,.27,np.abs(v-200.+.521*(s-38.)-.74*seam))*ramp(29.,34.,s)*ramp(62.,53.,s)
 rift2=ramp(3.38,.38,np.abs(v-195.-.539*(s-26.)-.47*seam))
 cross=s-.133*(v-190.)+.51*joint+.37*medium
 breaks=np.interp(cross,[20.,26.,31.,33.,35.,38.,39.,42.,44.,46.,47.,51.,54.,62.],
   [.29,.796,.96,.481,.134,.14,.496,.94,.43,.111,.09,.86,.33,.19])
 rift2*=ramp(24.,29.,s)*ramp(57.,47.,s)*breaks
 crown=ramp(-.21,4.21,v-198.-.24*(s-42.))*ramp(19.,34.,s)
 black*=1.-.836*local*upright
 black=np.maximum(black,np.maximum.reduce([panel*.496,blackline*.822,rift2*.887])*local)
 weather=ramp(185.,199.,v)*ramp(225.,216.,v)
 black*=1.-.91*local*weather*(1.-breaks)
 rim=np.maximum(.56*rim,.827*upright)
 fresh=np.maximum(fresh,thin*local)
 quartz*=1.-.84*local*np.maximum(panel,crown)
 # Fade the additional material, including its upper chalk bands, before
 # meeting the original mesh. Preserve all the water contacts and tile joins.
 edge=np.ones_like(x)
 edge[[0,-1]]=0.;edge[:,[0,-1]]=0.
 from scipy.ndimage import distance_transform_edt
 fade=ramp(.0,14.,distance_transform_edt(edge))
 mineral=np.stack([quartz,fresh,black],axis=2)
 mineral=src['mineral']+(mineral-src['mineral'])*fade[:,:,None]
 detail=np.stack([upper,local*rim,local*np.maximum.reduce([.61*cave,.648*toe,.96*panel])],axis=2)*fade[:,:,None]
 from gneiss import streamgap
 from scipy.ndimage import gaussian_filter
 gap=streamgap(src['co'])
 guard=ramp(7.6,13.8,gap)*fade*local
 block=ramp(-.47,2.09,margin)*ramp(.24,1.52,notch)
 blade3=ramp(1.04,.18,np.abs(margin-3.47-.51*seam))
 width=block*(1.78+.65*seam+.34*rough+.43*dip-1.11*blade-.74*blade3)
 width+=.77*flange*ramp(140.,161.,z)*ramp(190.,176.,z)-1.77*left-.87*toe
 width-=.44*blade2
 width+=1.47*upright-1.08*blackline-.77*rift2-.62*panel
 width*=.69+.313*ramp(48.,17.,s)
 offset=gaussian_filter(width,.56)*guard
 amt=np.stack([-offset*.93,-offset*.286,offset*.257],axis=2)
 # The arm above the spray zone has no exposed roots in the orange centre.
 # Update sites on the lower ledges when its supporting vertex has moved.
 from scipy.spatial import cKDTree
 hit=np.abs(offset)>.001
 tree=cKDTree(src['co'][hit])
 for label in ['greenery','copse']:
  sites=dict(np.load(root/(label+'.npz')))
  d,i=tree.query(sites['co'],distance_upper_bound=.513,workers=2)
  sel=np.isfinite(d)
  sites['co'][sel]+=amt[hit][i[sel]]
  print(label,'realign',int(sel.sum()))
  dump('dressed_'+label,sites)
 assert np.abs(amt[gap<7.6]).max()==0.
 assert np.abs(amt[edge==0]).max()==0.
 print('Broken slabs',hit.sum(),'range',offset.min(),offset.max(),'protected contact points',(gap<7.6).sum())
 assert np.array_equal(mineral[edge==0],src['mineral'][edge==0])
 dump('exposure',dict(mineral=mineral.astype('f'),spall=detail.astype('f'),offset=amt.astype('f')))
if __name__=='__main__':material()

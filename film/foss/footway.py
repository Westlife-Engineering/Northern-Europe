"""Approach to the deck: gravel, rainwater, foot-worn stone and birch bark."""
import numpy as np
from pathlib import Path
from nodes import Graph
CACHE=Path('work/foss')

def pale_stems():
 g=Graph('Mountain birch • papery bark and lenticels')
 p=g.node('NewGeometry').outputs['Position']
 bark=g.tex(g.v('MULTIPLY',p,(1.37,1.37,1.04)),'bark_brown_02')
 age=g.noise(g.v('MULTIPLY',p,(13.,13.,3.4)),1.,5,.67)
 curl=g.noise(g.v('MULTIPLY',p,(13.,15.,128.)),1.,4,.62,.33)
 lenticel=g.fac(curl,.635,.688)
 dark=g.fac(g.add(age,g.mul(.28,curl)),.63,.786)
 scale=g.mix(g.fac(age,.28,.62),(.21,.189,.13,1),(.56,.52,.44,1))
 peel=g.mix(g.math('MAXIMUM',lenticel,dark),scale,g.prod(bark,(.53,.41,.35,1)))
 return g.surface(peel,.53,g.bump(g.add(bark,g.mul(.12,curl)),.54,.0068),spec=.31)

def stone(spray=False):
 g=Graph('Oxidised gneiss slabs and weathering crust')
 p=g.node('NewGeometry').outputs['Position']
 normal=g.node('NewGeometry').outputs['Normal']
 nz=g.node('SeparateXYZ',normal).outputs[2]
 field=g.v('ADD',p,g.scale(g.noise(p,.78,4,.61,.11,True),.132))
 split=g.v('MULTIPLY',field,(1.66,1.37,4.6))
 seam=g.noise(split,1.,5,.58,.25)
 sand=g.tex(g.scale(p,.723),'rock_08')
 crag=g.tex(g.scale(p,.48),'rock_surface')
 vein=g.tex(g.scale(field,.438),'marble_rock_02')
 lichen=g.tex(g.scale(field,.661),'lichen_rock')
 moss=g.tex(g.scale(p,.611),'mossy_rock')
 wet=g.noise(p,.81,5,.63,.36)
 weathered=g.mix(g.fac(wet,.41,.58),g.prod(sand,(.72,.87,1.18,1)),g.prod(crag,(.79,.99,1.31,1)))
 veins=g.fac(g.add(seam,g.mul(.3,wet)),.64,.72)
 weathered=g.mix(g.mul(.6,veins),weathered,g.prod(vein,(.53,.56,.69,1)))
 pores=g.noise(p,66.,4,.64)
 dust=g.noise(p,8.,4,.62,.39)
 rust=g.mul(g.fac(g.add(dust,g.mul(.64,pores)),.881,.936),g.fac(wet,.314,.59))
 weathered=g.mix(rust,weathered,g.prod(lichen,(3.62,4.27,3.44,1)))
 shade=g.fac(g.add(wet,g.mul(.22,dust)),.45,.738)
 stain=g.mix(shade,(.65,.72,.83,1),(1.13,1.17,1.24,1))
 weathered=g.prod(weathered,stain)
 mat=g.mul(g.fac(nz,.085,.719),g.fac(g.add(seam,g.mul(.58,dust)),.827,.923))
 c=g.mix(mat,weathered,g.prod(moss,(.68,.91,.67,1)))
 joint=g.attrib('joint')
 c=g.prod(c,g.mix(joint,(1.,1.,1.,1),(.196,.213,.247,1)))
 coat=g.fac(g.add(dust,g.mul(.47,seam)),.644,.856)
 c=g.prod(c,g.mix(coat,(.31,.293,.291,1),(.656,.722,.571,1)))
 if spray:
  # Green on the sheltered side and a paler wet grain where spray strikes.
  patches=g.fac(g.add(wet,g.mul(.39,shade)),.572,.885)
  mossy=g.tex(g.scale(field,.293),'aerial_grass_rock')
  flank=g.mul(g.fac(g.add(nz,g.mul(.71,wet)),.17,.814),patches)
  c=g.prod(c,(1.59,1.33,1.31,1))
  c=g.mix(g.mul(.86,flank),c,g.prod(mossy,(.83,1.033,.94,1)))
 micro=g.add(g.add(crag,g.mul(.14,pores)),g.mul(.35,weathered))
 return g.surface(c,g.add(.39,g.mul(.29,wet)),g.bump(micro,.62,.029),spec=.39)

def soil():
 g=Graph('Crushed gravel, saturated peat and turf')
 p=g.node('NewGeometry').outputs['Position']
 track=g.attrib('path');rim=g.attrib('ledge');hollow=g.attrib('moist')
 coarse=g.tex(g.scale(p,1/1.32),'brown_mud_rocks_01')
 fine=g.tex(g.scale(p,.43),'gravel_floor_03')
 packed=g.tex(g.scale(p,.61),'grass_path_3')
 peat=g.tex(g.scale(p,.40),'mud_forest')
 turf=g.tex(g.scale(p,.47),'sparse_grass')
 stone=g.tex(g.scale(p,1/1.4),'rock_08')
 moss=g.tex(g.scale(p,.52),'mossy_rock')
 grade=g.noise(p,1.12,4,.61,.51)
 wash=g.noise(p,6.83,5,.64,.42)
 grain=g.noise(p,114,3,.62)
 dist=g.add(track,g.add(g.mul(.26,wash),g.mul(.132,grain)))
 expose=g.fac(dist,-.28,.24)
 verge=g.fac(dist,.10,.347)
 scar=g.fac(g.add(grade,g.mul(.34,wash)),.54,.823)
 brushed=g.mix(g.mul(.38,scar),g.prod(fine,(.94,.97,1.09,1)),g.prod(packed,(1.06,1.08,1.47,1)))
 ground=g.mix(g.add(.24,g.mul(.47,expose)),brushed,g.prod(coarse,(1.13,1.24,1.64,1)))
 bare=g.fac(g.add(dist,g.mul(.12,scar)),.12,.256)
 ground=g.mix(g.mul(.39,bare),ground,g.prod(peat,(1.63,2.04,3.46,1)))
 tint=g.mix(scar,(.45,.94,1.43,1),(1.15,2.43,4.05,1))
 under=g.mix(.30,g.prod(turf,tint),peat)
 ground=g.mix(verge,ground,under)
 crag=g.mix(scar,g.prod(stone,(.72,.87,1.21,1)),g.prod(moss,(.85,.95,.87,1)))
 ground=g.mix(g.fac(g.add(rim,g.mul(.54,wash)),-.19,.531),ground,crag)
 wet=g.fac(g.add(grade,g.add(g.mul(.21,wash),g.mul(.13,grain))),.598,.797)
 moist=g.fac(g.add(hollow,g.mul(.22,wash)),.31,.71)
 water=g.math('MAXIMUM',g.mul(.63,wet),moist)
 ground=g.prod(ground,g.mix(water,(.83,.753,.664,1),(.182,.162,.139,1)))
 rough=g.add(.706,g.mul(-.33,water))
 relief=g.add(g.add(fine,g.mul(.53,coarse)),g.add(g.mul(.12,grain),ground))
 return g.surface(ground,rough,g.bump(relief,.52,.0174),spec=.36)

def gravel(slate):
 g=Graph('Verge gneiss' if slate else 'Loose grit')
 p=g.node('NewGeometry').outputs['Position']
 tone=g.attrib('tone')
 weather=g.noise(p,4.18,5,.63,.13)
 fleck=g.noise(p,63.,3,.63)
 stone=g.tex(g.scale(p,.84 if slate else 2.3),'rock_surface')
 mineral=g.tex(g.scale(p,.58),'marble_rock_02')
 damp=g.fac(g.add(weather,g.mul(.22,fleck)),.46,.683)
 c=g.mix(.139 if slate else .22,stone,mineral)
 tint=g.mix(damp,(.48,.53,.67,1),(1.22,1.46,1.83,1))
 c=g.prod(g.prod(c,tone),tint)
 return g.surface(c,g.add(.29,g.mul(.42,damp)),g.bump(g.add(stone,g.mul(.29,fleck)),.58,.009),spec=.36)

def pool():
 g=Graph('Pooled rain over a dark gravel bottom')
 p=g.node('NewGeometry').outputs['Position']
 surface=g.noise(g.v('MULTIPLY',p,(11.,8.4,2.)),1.,3,.57,.16)
 wind=g.noise(p,1.31,3)
 # Wind combs a faint pattern onto open water. The darkest part is deep,
 # with brighter translucent brown pebbles visible at the edge.
 depth=g.attrib('depth')
 grain=g.tex(g.scale(p,1/1.32),'brown_mud_rocks_01')
 top=g.mix(g.fac(depth,.001,.024),g.prod(grain,(.235,.274,.32,1)),(.008,.007,.006,1))
 return g.surface(top,.13,g.bump(surface,g.mul(.49,wind),.0037),spec=.069)

def build(mesh,gridmesh):
 gridmesh('garden',soil(),['ledge','path','moist'])
 gridmesh('puddle',pool(),['depth'])
 for name in ['grit','slate']:
  data=np.load(CACHE/(name+'.npz'))
  mesh(name,data['co'],data['faces'],gravel(name=='slate'),{'tone':data['tone']},smooth=(name=='grit'))
 # Continuous welded rail on the exposed side of the gravel footpath.
 from deck import Batch,materials
 upper,plate,dark,wire=materials()
 rail,posts,bases=Batch(),Batch(),Batch()
 gallery=np.load(CACHE/'gallery.npz')
 path=gallery['co']
 z=np.array((0.,0.,1.))
 dx=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
 pick=np.searchsorted(dx,np.linspace(0.,dx[-1],int(dx[-1]/1.14)+2))
 tangent=np.gradient(path,axis=0)[pick]
 tangent[:,2]=0.
 tangent/=np.linalg.norm(tangent,axis=1,keepdims=True)
 for o,u,dz in zip(path[pick[:-1]],tangent,gallery['offset'][pick]):
  y=np.cross(z,u)
  posts.box(o+.433*z,[.014*u,.041*y,1.155*z])
  posts.box(o+(dz+.006)*z,[.074*u,.079*y,.013*z])
  bases.tube(o-.116*z,o+(dz+.009)*z,.033,12)
  for h in (.41,.72,1.008):
   bases.tube(o+z*h-u*.011,o+z*h+u*.011,.015 if h<1. else .024,14)
 for h,r in [(.41,.0115),(.72,.0115),(1.009,.023)]:
  rail.sweep(path+h*z,r,18)
 # Small waymarker at the junction, seen from the back in the wide shot.
 marker=gallery['marker']
 rail.tube(marker-.12*z,marker+1.216*z,.022,14)
 board=Batch()
 board.box(marker+z*1.113,[np.array([.183,.165,0.]),np.array([-.014,.014,0.]),.127*z])
 for h in (1.09,1.145):
  o=marker+z*h
  bases.tube(o-.022*z,o+.022*z,.0265,14)
 sign=Graph('Light enamel backing')
 board.emit('Junction marker',sign.surface((.49,.492,.457,1),.57),mesh,bevel=.0031)
 posts.emit('Uprights and anchors',upper,mesh,bevel=.002)
 bases.emit('Welds on the curved parapet',dark,mesh,True)
 rail.emit('Exposed edge of the path',upper,mesh,True)

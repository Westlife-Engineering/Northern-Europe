"""Low cloud bank and a grey-violet veil over the distant plateau."""
import os
MODE=int(os.getenv('FOSS_RAIN','4'))

def undercloud(g,visible,normal,drift,arc):
 if not MODE:return visible
 x,y,z=g.node('SeparateXYZ',normal).outputs
 # This broad bank is seen lengthwise from Fossli across the western valley.
 # Preserve some of the existing upper-deck texture above the new lower deck.
 focus=g.fac(g.math('ABSOLUTE',y),.33,.87)
 source=g.v('ADD',normal,g.scale(drift,.47))
 mass=g.noise(g.v('MULTIPLY',source,(1.54,1.44,4.89)),1.,4,.51,.14)
 core=g.noise(g.v('MULTIPLY',source,(1.91,2.38,3.35)),.97,4,.52,.19)
 rags=g.noise(g.v('MULTIPLY',source,(4.26,4.15,19.4)),1.1,3,.52,.09)
 low=g.noise(g.v('MULTIPLY',source,(1.36,1.8,12.47)),1.,3,.46,.15)
 # The low shelf deepens over the distant rim. Cooler underbellies lift
 # to a softly backlit opening along the horizon behind the upper valley.
 edge=g.add(g.mul(.108,mass),g.add(g.mul(.049,rags),g.mul(.102,low)))
 level=g.add(arc,g.mul(-1.,edge))
 shelf=g.fac(level,.033,-.031)
 bank=g.mix(g.fac(g.add(core,g.mul(.44,low)),.46,.89),(.221,.234,.306,1),(.576,.542,.628,1))
 bank=g.prod(bank,g.mix(g.fac(level,-.086,-.013),(.525,.585,.739,1),(1.08,1.08,1.1,1)))
 near=g.add(g.mul(1.03,mass),g.add(g.mul(.384,core),g.mul(.179,rags)))
 light=g.fac(near,.54,.889)
 thick=g.mix(light,(.243,.264,.321,1),(.998,.968,.951,1))
 breakline=g.fac(g.math('ABSOLUTE',g.add(level,-.071)),.142,.024)
 beam=g.mul(g.fac(g.add(core,g.mul(.39,mass)),.54,.843),breakline)
 late=g.mix(beam,thick,(1.87,1.849,1.892,1))
 if MODE==2:
  # A deeper overhang and a stronger low mauve band.
  edge=g.add(g.mul(.154,mass),g.add(g.mul(.061,rags),g.mul(.111,low)))
  level=g.add(arc,g.mul(-1.,edge))
  shelf=g.fac(level,.013,-.028)
  bank=g.mix(g.fac(g.add(mass,g.mul(.21,rags)),.412,.79),(.132,.153,.233,1),(.534,.461,.516,1))
  billow=g.fac(g.add(g.add(mass,g.mul(.45,low)),g.mul(.19,rags)),.581,.94)
  late=g.mix(billow,(.214,.221,.298,1),(1.079,1.076,1.18,1))
  opening=g.mul(g.fac(g.math('ABSOLUTE',g.add(level,-.036)),.138,.011),g.fac(g.add(core,g.mul(.16,rags)),.33,.625))
  late=g.mix(opening,late,(2.12,2.031,1.986,1))
 if MODE>=3:
  # Larger hanging lobes occupy the centre of the overcast and catch a
  # rim light from the opening to the west. Horizontally spaced folds
  # fall into the lower cool layer that drifts across the highland.
  shelfwarp=g.noise(g.v('MULTIPLY',source,(3.71,4.37,5.26)),.92,3,.49,.11)
  shadow=g.noise(g.v('MULTIPLY',source,(3.93,3.24,6.33)),1.13,4,.53,.17)
  wave=g.add(g.mul(.217,shelfwarp),g.mul(.088,rags))
  rise=g.add(arc,g.mul(-1.,wave))
  shelf=g.fac(rise,.019,-.027)
  bank=g.mix(g.fac(g.add(low,g.mul(.57,core)),.62,.87),(.159,.179,.274,1),(.487,.454,.539,1))
  light=g.fac(g.add(g.add(shadow,g.mul(.52,mass)),g.mul(.39,core)),.68,1.12)
  layer=g.mix(light,(.246,.269,.338,1),(1.19,1.164,1.203,1))
  glow=g.fac(g.math('ABSOLUTE',g.add(rise,-.067)),.128,.031)
  arch=g.mul(glow,g.fac(g.add(g.add(core,g.mul(.24,low)),g.mul(.38,shelfwarp)),.63,.87))
  late=g.mix(arch,layer,(1.83,1.79,1.79,1))
  ceiling=g.fac(g.add(g.add(shadow,g.mul(.37,shelfwarp)),g.mul(-.61,arc)),.644,.466)
  overhang=g.mul(g.fac(rise,.017,.106),ceiling)
  late=g.mix(g.mul(.76,overhang),late,(.196,.208,.261,1))
 sky=g.mix(shelf,late,bank)
 if MODE==4:
  # A cooler, lower curtain of rain behind the opening. The shelf breaks
  # against lighter cloud overhead and gradually fades at the flanks.
  edges=g.add(arc,g.add(g.mul(.067,rags),g.mul(.074,shelfwarp)))
  curtain=g.fac(edges,.193,.106)
  underlay=g.mix(g.fac(g.add(core,g.mul(.59,rags)),.599,.85),(.108,.14,.227,1),(.361,.362,.46,1))
  sky=g.mix(g.mul(.904,curtain),sky,underlay)
 density={1:.813,2:.906,3:.664,4:.711}[MODE]
 return g.mix(g.mul(focus,density),visible,sky)

def veil(g,fog,dust,xyz,light):
 if not MODE:return fog,dust
 x,y,z=xyz
 # The air below the upper valley stays transparent. Blend the elevated
 # distant slopes with a lower hanging band of rain. At this range only
 # a long wavelength, wind-driven undulation is visible.
 flow=g.node('CombineXYZ',g.mul(x,.00092),g.mul(y,.00066),g.add(g.mul(z,.0031),g.time(.0014))).outputs[0]
 folds=g.noise(flow,.94,3,.51,.22)
 far=g.fac(y,876.,2206.)
 high=g.fac(g.add(z,g.mul(folds,158.)),266.,531.)
 cloud=g.mul(far,high)
 blue=g.mix(g.fac(z,128.,437.),(.147,.177,.306,1),(.336,.318,.399,1))
 intensity=.461
 if MODE==2:
  cloud=g.mul(g.fac(y,790.,1972.),g.fac(g.add(z,g.mul(folds,184.)),216.,448.))
  blue=g.mix(g.fac(z,141.,392.),(.129,.155,.286,1),(.422,.381,.464,1))
  intensity=.583
 if MODE>=3:
  cloud=g.mul(g.fac(y,869.,2137.),g.fac(g.add(z,g.mul(folds,219.)),264.,604.))
  blue=g.mix(g.fac(z,182.,437.),(.125,.147,.258,1),(.295,.279,.363,1))
  intensity=.402
 if MODE==4:
  wet=g.fac(g.add(z,g.mul(folds,237.)),217.,539.)
  cloud=g.mul(g.fac(y,871.,2151.),wet)
  # The southern slopes remain visible through an opening in the low cloud.
  cloud=g.mul(cloud,g.add(1.,g.mul(-.413,g.fac(x,163.,-219.))))
  blue=g.mix(g.fac(z,191.,437.),(.116,.138,.243,1),(.265,.25,.352,1))
  intensity=.474
 dust=g.mix(cloud,dust,blue)
 weight=g.mul(g.mul(intensity,cloud),light['Is Camera Ray'])
 fog=g.add(fog,g.mul(weight,g.add(1.,g.mul(-1.,fog))))
 return fog,dust

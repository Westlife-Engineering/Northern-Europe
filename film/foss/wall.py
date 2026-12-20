"""Gorge-specific mineral veins, contact oxidation and spray-zone vegetation."""
def material(g,p,c,rock,base,detail):
 quartz,fresh,black=g.node('SeparateXYZ',g.attrib('mineral','Vector')).outputs
 head,rim,toe=g.node('SeparateXYZ',g.attrib('spall','Vector')).outputs
 lichen,fan,surface=g.node('SeparateXYZ',g.attrib('lichen','Vector')).outputs
 x,y,z=g.node('SeparateXYZ',p).outputs
 # The split face shows a buff-coloured centre grading into an old,
 # orange-stained surface. Dipping layers intersect the exposed margin.
 warp=g.noise(p,.37,4,.57,.22,True)
 trace=g.v('ADD',p,g.scale(warp,1.68))
 lean=g.node('CombineXYZ',g.add(x,g.mul(z,.18)),g.add(y,g.mul(z,.27)),g.add(z,g.add(g.mul(x,-.51),g.mul(y,1.19)))).outputs[0]
 u=g.v('ADD',lean,g.scale(warp,1.45))
 plane=g.v('MULTIPLY',u,(.086,.51,.071))
 micro=g.noise(plane,1.,4,.62,.14)
 field=g.noise(g.v('MULTIPLY',u,(.031,.039,.212)),1.,5,.58,.09)
 shine=g.fac(g.add(field,g.mul(.36,micro)),.589,.83)
 dull=g.tex(g.v('MULTIPLY',trace,(.094,.064,.041)),'rock_surface')
 marble=g.tex(g.v('MULTIPLY',trace,(.031,.041,.052)),'marble_rock_02')
 feldspar=g.tex(g.v('MULTIPLY',u,(.041,.032,.082)),'marble_cliff_06')
 broken=g.tex(g.v('MULTIPLY',u,(.074,.083,.133)),'rock_08')
 warmth=g.mix(shine,g.prod(feldspar,(1.51,1.21,1.158,1)),g.prod(marble,(1.38,1.45,1.52,1)))
 warm=g.mix(g.mul(.38,micro),warmth,g.prod(broken,(1.72,1.31,1.18,1)))
 seam=g.fac(g.add(fresh,g.mul(.25,micro)),.37,1.01)
 warm=g.mix(seam,warm,g.prod(marble,(1.61,1.99,2.26,1)))
 # Splayed grains and vertical joints are intentionally different scales.
 crease=g.fac(g.add(micro,g.mul(.31,field)),.818,.892)
 streak=g.fac(g.add(micro,g.mul(.26,detail)),.427,.299)
 warm=g.prod(warm,g.mix(streak,(1.,1.,1.,1),(.43,.39,.379,1)))
 warm=g.mix(g.mul(.37,crease),warm,g.prod(marble,(1.17,1.65,2.,1)))
 # Broad, cool pink tints flank a darker wet gorge. Keep the cliff and
 # lighter streaks visible where a near-vertical wall faces away from sky.
 lie=g.fac(g.add(field,g.mul(.41,detail)),.63,.892)
 dark=g.mix(.49,c,g.prod(dull,(.77,.90,1.15,1)))
 wet=g.mix(lie,dark,g.prod(g.mix(.57,dull,feldspar),(.813,.87,1.05,1)))
 wet=g.prod(wet,g.mix(streak,(1.,1.,1.,1),(.29,.274,.286,1)))
 c=g.mix(g.mul(.724,surface),c,wet)
 blend=g.fac(g.add(quartz,g.mul(.144,micro)),.132,.934)
 # Irregular tears in fresher stone cross a broad, sloping exposure.
 # The second scan is angled differently to avoid a polished, repeated slab.
 scars=g.tex(g.v('MULTIPLY',trace,(.038,.047,.052)),'aerial_rocks_02')
 rib=g.noise(g.v('MULTIPLY',u,(.123,.231,.134)),1.1,6,.67,.51)
 grain=g.noise(p,1.86,3,.67,.23)
 fleck=g.fac(g.add(rib,g.mul(.46,grain)),.702,.866)
 scale=g.mix(fleck,(.641,.596,.613,1),(1.651,1.508,1.441,1))
 warm=g.prod(warm,scale)
 warm=g.mix(.285,warm,g.prod(scars,(2.34,2.15,2.32,1)))
 tint=g.mix(g.fac(micro,.32,.61),(.863,.816,.848,1),(1.091,1.058,1.14,1))
 warm=g.prod(warm,tint)
 # Bright dry plagioclase within the fresh scar. The wet foot returns
 # to the violet-grey tones of the north wall.
 warm=g.prod(warm,(1.036,1.019,1.146,1))
 # Fresh-granite edge of the lower break. The hanging tab and a group of
 # older, paler beds on the upper buttress have different mineral colours.
 tooth=g.fac(g.add(rib,g.add(g.mul(.55,grain),g.mul(.39,field))),.779,1.128)
 highrock=g.prod(g.mix(.46,feldspar,marble),g.mix(tooth,(.47,.56,.71,1),(1.49,1.79,2.01,1)))
 tip=g.prod(g.mix(.35,marble,scars),g.mix(tooth,(1.09,1.19,1.39,1),(2.49,2.81,3.17,1)))
 low=g.mul(surface,g.mul(g.fac(z,184.,122.),g.fac(y,5.,-32.)))
 c=g.prod(c,g.mix(low,(1.,1.,1.,1),(.673,.71,.795,1)))
 c=g.mix(blend,c,warm)
 c=g.mix(rim,c,g.prod(tip,(1.13,1.22,1.29,1)))
 c=g.prod(c,g.mix(toe,(1.,1.,1.,1),(.44,.45,.535,1)))
 shadow=g.fac(g.add(black,g.mul(.179,detail)),.181,.946)
 c=g.prod(c,g.mix(shadow,(1.,1.,1.,1),(.083,.087,.104,1)))
 # Sharpen exfoliation and preserve broad silver flakes between dark ribs.
 sheen=g.mul(surface,g.fac(g.add(field,g.mul(.47,grain)),.81,.966))
 c=g.mix(g.mul(.23,sheen),c,g.prod(marble,(.87,.944,1.08,1)))
 # A darker rib separates the fresh break from the old tilted wall.
 # Parallel cleavage changes direction on the near buttress. Higher planes
 # catch the sky in loose, narrow, silvery slivers.
 region=g.mul(g.fac(x,86.,123.),g.fac(x,199.,137.))
 region=g.mul(region,g.fac(y,148.,68.))
 region=g.mul(region,g.mul(g.fac(z,105.,155.),g.fac(z,264.,243.)))
 tilt=g.node('CombineXYZ',g.add(x,g.mul(y,-.31)),g.add(y,g.mul(z,.46)),g.add(z,g.mul(x,-.85))).outputs[0]
 rake=g.v('ADD',tilt,g.scale(warp,1.87))
 rake=g.v('MULTIPLY',rake,(.084,.196,.072))
 chip=g.noise(rake,.91,5,.56,.14)
 crack=g.node('TexVoronoi',rake,feature='DISTANCE_TO_EDGE')
 g.set(crack,Scale=.768,Randomness=.83)
 line=g.fac(crack.outputs[0],.059,.022)
 split=g.mul(g.fac(g.add(chip,g.mul(.51,field)),.614,.87),line)
 split=g.mul(split,g.add(.21,g.mul(.79,tooth)))
 drape=g.fac(g.add(chip,g.mul(.57,micro)),.64,.943)
 opacity=g.mul(region,g.fac(blend,.89,.12))
 vein=g.mix(drape,(.322,.299,.353,1),(1.29,1.24,1.39,1))
 c=g.prod(c,g.mix(opacity,(1.,1.,1.,1),vein))
 c=g.prod(c,g.mix(g.mul(region,split),(1.,1.,1.,1),(.137,.13,.173,1)))
 c=g.mix(g.mul(.612,head),c,highrock)
 flecks=g.fac(g.add(field,g.add(g.mul(.55,micro),g.mul(.46,grain))),1.137,1.286)
 ice=g.prod(marble,(.621,.775,1.04,1))
 c=g.mix(g.mul(.74,g.mul(flecks,opacity)),c,ice)
 # Grey-to-brown coarse shingle. Leave a strip of bright grass on the
 # upper margin instead of colouring the sediment with the same texture.
 grit=g.tex(g.v('MULTIPLY',p,(.078,.066,.054)),'gray_rocks')
 cliff=g.tex(g.v('MULTIPLY',trace,(.074,.061,.065)),'aerial_rocks_04')
 floor=g.mix(.33,g.prod(grit,(.69,.72,.881,1)),g.prod(cliff,(.91,.934,1.09,1)))
 matter=g.fac(g.add(g.mul(.52,grain),g.mul(.75,rib)),.541,.786)
 fan=g.fac(g.add(fan,g.mul(.286,matter)),.291,1.13)
 c=g.mix(fan,c,floor)
 # Lichens and grasses are interrupted by small mineral outcrops.
 v=g.noise(p,2.7,3,.64,.39)
 w=g.noise(p,.37,4,.68,.16)
 grass=g.tex(g.scale(trace,.117),'aerial_grass_rock')
 cover=g.fac(g.add(lichen,g.add(g.mul(.61,w),g.mul(.53,v))),.743,1.091)
 shelf=g.mul(g.fac(z,21.,6.),g.mul(g.fac(y,79.,164.),g.fac(y,465.,311.)))
 cover=g.mul(cover,g.fac(g.add(g.node('RGBToBW',grit).outputs[0],v),.95,.51))
 pasture=g.mix(g.fac(g.add(w,g.mul(.25,v)),.47,.748),(.47,1.02,1.34,1),(.87,1.36,1.3,1))
 pasture=g.prod(pasture,g.mix(shelf,(1.,1.,1.,1),(1.23,1.29,1.88,1)))
 turf=g.prod(grass,pasture)
 old=g.mix(g.mul(.53,detail),turf,g.prod(grit,(.36,.738,.21,1)))
 turf=g.mix(g.fac(black,.19,.77),turf,old)
 c=g.mix(cover,c,turf)
 # Wet cleavage catches a ragged pale rim near the channel.
 splash=g.mul(surface,g.fac(g.add(micro,g.mul(.64,grain)),.993,1.084))
 c=g.mix(g.mul(splash,.319),c,g.prod(feldspar,(1.31,1.76,1.93,1)))
 # This is the bare wall on the far side of the valley. Its scarred
 # ledges slope towards the northwest. Middle-distance foliage below the
 # hanging valley remains in the diffuse light from the cloud opening.
 face,white,shade=g.node('SeparateXYZ',g.attrib('banding','Vector')).outputs
 outlook=g.node('CombineXYZ',g.add(x,g.mul(y,-.33)),g.add(y,g.mul(z,.77)),g.mul(z,.31)).outputs[0]
 oblique=g.noise(outlook,.108,5,.637,.31)
 flash=g.fac(g.add(oblique,g.mul(.72,white)),.727,.992)
 ink=g.fac(g.add(shade,g.mul(.41,oblique)),.79,.99)
 bare=g.prod(feldspar,g.mix(flash,(.257,.306,.48,1),(1.224,1.414,1.768,1)))
 bare=g.prod(bare,g.mix(ink,(1.,1.,1.,1),(.15,.176,.268,1)))
 c=g.mix(face,c,bare)
 # The upper feeder crosses a fractured, wet bench before the final fall.
 bench=g.v('MULTIPLY',g.v('ADD',p,(-134.,9.,-218.)),(.056,.121,.138))
 hollow=g.fac(g.node('VectorMath',bench,operation='LENGTH').outputs['Value'],1.56,.42)
 hard=g.tex(g.v('MULTIPLY',trace,(.197,.145,.134)),'rock_face_04')
 stain=g.prod(hard,g.mix(g.fac(g.add(grain,g.mul(.55,rib)),.571,.913),(.33,.31,.365,1),(1.21,1.15,1.19,1)))
 c=g.mix(g.mul(.71,hollow),c,stain)
 run=g.fac(g.add(g.attrib('channelwet'),g.mul(.34,grain)),.196,.877)
 run=g.mul(run,g.fac(z,128.,179.))
 shade=g.mix(g.fac(g.add(chip,g.mul(.67,grain)),.62,.995),(.191,.211,.283,1),(.638,.679,.755,1))
 c=g.prod(c,g.mix(run,(1.,1.,1.,1),shade))
 slot=g.mul(g.fac(z,166.,219.),run)
 throat=g.mul(g.fac(z,194.,233.),g.fac(g.attrib('channelwet'),.031,.78))
 c=g.prod(c,g.mix(throat,(1.,1.,1.,1),(.267,.268,.321,1)))
 c=g.prod(c,g.mix(slot,(1.,1.,1.,1),(.266,.223,.312,1)))
 c=g.mix(g.mul(.21,g.mul(run,flecks)),c,ice)
 # The watercourse follows a narrow vertical fissure. The intervening
 # buttress catches light on small dry scales above the rain-black bases.
 lower=g.v('MULTIPLY',g.v('ADD',p,(-119.,-17.,-158.)),(.047,.033,.036))
 wing=g.fac(g.node('VectorMath',lower,operation='LENGTH').outputs['Value'],1.85,.61)
 darken=g.fac(g.add(chip,g.add(g.mul(.628,field),g.mul(.54,detail))),1.21,.85)
 capillary=g.fac(g.add(micro,g.add(g.mul(.694,rib),g.mul(.41,grain))),1.19,1.36)
 scale=g.mix(darken,(1.01,.991,1.06,1),(.206,.207,.286,1))
 c=g.prod(c,g.mix(wing,(1.,1.,1.,1),scale))
 c=g.mix(g.mul(g.mul(.49,wing),capillary),c,ice)
 # Mossy steps break up the upper mantle and the small opposite lookout.
 north=g.mul(g.fac(x,108.,132.),g.fac(x,162.,149.))
 north=g.mul(north,g.mul(g.fac(y,1.,19.),g.fac(y,57.,38.)))
 north=g.mul(north,g.fac(z,168.,198.))
 south=g.v('MULTIPLY',g.v('ADD',p,(51.,-92.,-178.)),(.073,.064,.054))
 south=g.fac(g.node('VectorMath',south,operation='LENGTH').outputs['Value'],1.48,.364)
 beds=g.mul(g.math('MAXIMUM',north,south),g.fac(g.add(chip,g.add(g.mul(.73,field),g.mul(.39,v))),1.22,1.38))
 c=g.mix(g.mul(.68,beds),c,turf)
 # Two grassy ledges either side of the narrow reach. Their lobes slope
 # diagonally across the layers of bare brown scree.
 outcrop=g.v('MULTIPLY',g.v('ADD',p,(23.,-91.,-48.)),(.086,.039,.046))
 tuft=g.fac(g.node('VectorMath',outcrop,operation='LENGTH').outputs['Value'],1.54,.53)
 toe=g.v('MULTIPLY',g.v('ADD',p,(-63.,-192.,-12.)),(.040,.024,.072))
 apron=g.fac(g.node('VectorMath',toe,operation='LENGTH').outputs['Value'],1.44,.58)
 basin=g.math('MAXIMUM',apron,tuft)
 knee=g.fac(g.add(w,g.add(g.mul(.61,rib),g.mul(.54,v))),.873,1.317)
 clumps=g.mul(basin,g.add(.23,g.mul(.475,knee)))
 c=g.mix(clumps,c,g.prod(g.mix(.4,turf,grass),(.763,1.049,1.009,1)))
 # Small transverse scales and two intersecting sets of joints interrupt
 # the long grain at the foot of the orange face.
 edge=g.v('MULTIPLY',g.v('ADD',p,(-109.,34.,-174.)),(.039,.026,.028))
 face=g.fac(g.node('VectorMath',edge,operation='LENGTH').outputs['Value'],1.47,.66)
 slant=g.node('CombineXYZ',g.add(x,g.mul(y,-.57)),g.add(y,g.mul(z,-.24)),g.add(z,g.mul(x,.86))).outputs[0]
 bands=g.v('ADD',slant,g.scale(warp,1.11))
 bands=g.v('MULTIPLY',bands,(.099,.136,.261))
 scales=g.noise(bands,.942,5,.619,.16)
 cuts=g.node('TexVoronoi',bands,feature='DISTANCE_TO_EDGE')
 g.set(cuts,Scale=1.073,Randomness=.92)
 tear=g.mul(g.fac(cuts.outputs[0],.069,.012),g.fac(g.add(scales,g.mul(.66,v)),.763,.893))
 nodules=g.fac(g.add(scales,g.add(g.mul(.71,rib),g.mul(.51,v))),.967,1.31)
 tone=g.mix(nodules,(.57,.554,.608,1),(1.41,1.39,1.42,1))
 tone=g.prod(tone,g.mix(tear,(1.,1.,1.,1),(.298,.286,.355,1)))
 c=g.prod(c,g.mix(face,(1.,1.,1.,1),tone))
 chip=g.mul(face,g.fac(g.add(grain,g.add(g.mul(.69,field),g.mul(.47,v))),1.321,1.446))
 c=g.mix(g.mul(.59,chip),c,g.prod(marble,(.81,1.09,1.31,1)))
 # On shielded rock the spray zone carries brighter small fern tufts.
 front=g.v('MULTIPLY',g.v('ADD',p,(35.,20.,-146.)),(.028,.025,.027))
 lip=g.fac(g.node('VectorMath',front,operation='LENGTH').outputs['Value'],1.27,.57)
 c=g.prod(c,g.mix(lip,(1.,1.,1.,1),(1.028,1.15,1.19,1)))
 em=g.add(g.mul(.193,cover),g.mul(.071,blend))
 em=g.add(em,g.add(g.mul(lip,.135),g.mul(.132,clumps)))
 em=g.add(em,g.mul(.23,g.mul(shelf,g.math('MAXIMUM',cover,fan))))
 height=g.add(g.mul(.36,broken),g.add(c,g.add(g.mul(.14,grain),g.mul(.18,micro))))
 return c,em,height

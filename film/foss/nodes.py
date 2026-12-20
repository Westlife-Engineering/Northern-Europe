"""Cycles node construction for the uplands."""
import bpy, os
import numpy as np
import front as raincloud

clock=[]
OVERCAST=os.getenv("FOSS_OVERCAST","1")=="1"
def bind(tree,socket,value):
 if isinstance(value,bpy.types.NodeSocket): tree.links.new(value,socket)
 elif value is not None: socket.default_value=value
class Graph:
 def __init__(self,name,world=None):
  self.mat=world if world else bpy.data.materials.new(name)
  self.mat.use_nodes=True
  self.tree=self.mat.node_tree
  self.tree.nodes.clear()
  self.count=0
  self.out=self.node('OutputWorld' if world else 'OutputMaterial')
 def node(self,key,*args,**kwargs):
  node=self.tree.nodes.new('ShaderNode'+key)
  for k,v in kwargs.items():setattr(node,k,v)
  for s,v in zip(node.inputs,args): bind(self.tree,s,v)
  node.location=(-200*(self.count%10),320*(self.count//10))
  self.count+=1
  return node
 def set(self,node,**kw):
  for k,v in kw.items(): bind(self.tree,node.inputs[k.replace('_',' ')],v)
  return node
 def math(self,op,*a,cl=False):return self.node('Math',*a,operation=op,use_clamp=cl).outputs[0]
 def mul(self,x,y): return self.math('MULTIPLY',x,y)
 def add(self,x,y): return self.math('ADD',x,y)
 def fac(self,x,a,b):
  return self.math('MULTIPLY_ADD',x,1/(b-a),-a/(b-a),cl=True)
 def v(self,op,*a):return self.node('VectorMath',*a,operation=op).outputs[0]
 def scale(self,a,b):return self.v('SCALE',a,None,None,b)
 def mix(self,f,a,b,op='MIX'):return self.node('MixRGB',f,a,b,blend_type=op).outputs[0]
 def prod(self,a,b):return self.mix(1.,a,b,'MULTIPLY')
 def noise(self,p,s,detail=3,r=.56,d=0,col=False):
  n=self.set(self.node('TexNoise',p),Scale=s,Detail=detail,Roughness=r,Distortion=d)
  return n.outputs[1 if col else 0]
 def tex(self,p,name):
  im=bpy.data.images.load(os.path.abspath('refs/foss/'+name+'_diff_2k.jpg'),check_existing=True)
  return self.node('TexImage',p,image=im,projection='BOX',projection_blend=.20).outputs[0]
 def attrib(self,name,key='Fac'):return self.node('Attribute',attribute_name=name).outputs[key]
 def bump(self,a,s,d):
  return self.set(self.node('Bump'),Strength=s,Distance=d,Height=a).outputs['Normal']
 def surface(self,c,rough=.8,normal=None,metal=0.,spec=.3,em=0.,upland=False):
  if OVERCAST and upland:
   # The opening looks under a bank of cloud toward the southern upland.
   # Keep the clear strip of light on the west side of the gorge.
   xyz=self.node('SeparateXYZ',self.node('NewGeometry').outputs['Position']).outputs
   south=self.mul(self.fac(xyz[0],-76.,-431.),self.fac(xyz[2],114.,217.))
   c=self.prod(c,self.mix(south,(1.,1.,1.,1),(.596,.543,.469,1)))
   spec=self.mul(spec,self.add(1.,self.mul(-.39,south)))
  bsdf=self.set(self.node('BsdfPrincipled'),Base_Color=c,Roughness=rough,Metallic=metal,
     Normal=normal,Specular_IOR_Level=spec,Emission_Color=c,Emission_Strength=em)
  light=self.node('LightPath').outputs
  fog=self.mul(self.mul(.84,light['Is Camera Ray']),self.fac(light['Ray Length'],235,7360))
  dust=(.206,.242,.41,1)
  if OVERCAST and upland:
   dust=self.mix(south,dust,(.115,.122,.148,1))
   # Diffuse light in the narrowing valley, with a cooler sky beyond the rim.
   view=self.mul(self.fac(xyz[1],219.,963.),self.fac(xyz[0],-367.,-72.))
   milk=self.mul(view,self.fac(xyz[2],411.,41.))
   cloud=self.mul(self.fac(xyz[1],618.,2045.),self.fac(xyz[2],141.,414.))
   dust=self.mix(milk,dust,(.295,.309,.371,1))
   dust=self.mix(cloud,dust,(.206,.239,.389,1))
   north=self.mul(self.fac(xyz[0],129.,266.),self.fac(xyz[2],46.,204.))
   north=self.mul(north,self.fac(xyz[1],496.,714.))
   dust=self.mix(north,dust,(.137,.165,.272,1))
   extra=self.add(self.mul(.038,milk),self.mul(.082,cloud))
   fog=self.math('ADD',fog,self.mul(light['Is Camera Ray'],extra),cl=True)
   fog,dust=raincloud.veil(self,fog,dust,xyz,light)
  haze=self.node('Emission',dust,1.)
  bind(self.tree,self.out.inputs['Surface'],self.node('MixShader',fog,bsdf.outputs[0],haze.outputs[0]).outputs[0])
  return self.mat
 def time(self,speed=1):
  t=self.node('Value').outputs[0]
  clock.append((t,speed))
  return t

def landscape(crag=False,gravel_only=False,lip=False):
 g=Graph("Gneiss · spray zone, exposed joints & low birch")
 geo=g.node('NewGeometry')
 p=geo.outputs['Position']
 nz=g.node('SeparateXYZ',geo.outputs['Normal']).outputs[2]
 xyz=g.node('SeparateXYZ',p).outputs
 steep=g.attrib('steep') if not crag else .59
 river=g.attrib('river') if not crag else 1.
 sand=g.attrib('sand')
 beds=g.v('MULTIPLY',p,(1.,1.,.42))
 macro=g.noise(beds,.037,5,.55,.22)
 mid=g.noise(p,.21,5,.56,.29)
 detail=g.noise(p,1.52,3)
 shade=g.fac(g.add(macro,g.mul(.35,mid)),.48,.82)
 warp=g.v('ADD',p,g.scale(g.noise(p,.18,4,.56,0,True),1.35))
 a=g.tex(g.v('MULTIPLY',warp,(.027,.027,.015)),'aerial_rocks_02')
 b=g.tex(g.v('MULTIPLY',warp,(.039,.039,.075)),'marble_cliff_06')
 c=g.tex(g.scale(p,.16),'mossy_rock')
 d=g.tex(g.scale(p,.18),'gray_rocks')
 e=g.tex(g.scale(p,.029),'aerial_grass_rock')
 tint=g.mix(shade,(.31,.315,.345,1),(1.25,1.28,1.35,1))
 rock=g.prod(g.mix(.38,a,g.prod(b,(.53,.62,.69,1))),tint)
 rock=g.mix(.18,rock,c)
 gray=g.node('RGBToBW',rock).outputs[0]
 rock=g.mix(.55,rock,g.prod(gray,(1.11,1.08,1.11,1)))
 X,Y,H=xyz
 # Metamorphic fabric deviates in opposing directions on the two sides.
 xoff=g.mul(H,g.add(-.12,g.mul(.25,g.fac(X,0,66))))
 lean=g.v('ADD',warp,g.node('CombineXYZ',xoff,g.mul(H,.128),g.mul(X,.26)).outputs[0])
 vertical=g.noise(g.v('MULTIPLY',lean,(.30,.27,.024)),1.,5,.57,.09)
 dry=g.fac(g.add(vertical,g.mul(.42,mid)),.47,.98)
 # Pale fresh fracture on the eastern wall, flanked by dark wet seams.
 rust=g.mul(g.fac(X,81,112),g.mul(g.fac(Y,7,-34),g.fac(g.add(macro,g.mul(.43,mid)),.56,.76)))
 side=g.mul(g.fac(X,53,85),g.fac(g.math('ABSOLUTE',g.add(Y,10)),19,6))
 lipfield=g.v('MULTIPLY',g.v('ADD',p,(49,-13,-140)),(.042,.073,.091))
 fall=g.fac(g.node('VectorMath',lipfield,operation="LENGTH").outputs['Value'],1.56,.72)
 wet=g.math('MAXIMUM',fall,side)
 rust=g.mul(rust,g.fac(wet,1,.2))
 rust=g.mul(rust,g.mul(g.fac(H,203,146),g.fac(H,36,65)))
 # Irregular outer edge of the pale salmon scar.
 rust=g.mul(rust,g.fac(g.add(macro,g.mul(.25,mid)),.49,.63))
 feldspar=g.tex(g.v('MULTIPLY',lean,(.018,.021,.025)),'marble_cliff_06')
 oxid=g.mix(.43,g.prod(b,(1.45,1.21,1.11,1)),g.prod(feldspar,(1.58,1.40,1.43,1)))
 rock=g.mix(rust,rock,oxid)
 rock=g.prod(rock,g.mix(dry,(.43,.43,.44,1),(1.73,1.69,1.65,1)))
 # Broad fresh face below Fossatromma and darker wet buttresses near the pool.
 daylight=g.mul(g.fac(X,20,-35),g.mul(g.fac(Y,16,56),g.fac(Y,409,275)))
 rockface=g.tex(g.v('MULTIPLY',lean,(.042,.033,.018)),'rock_face_04')
 slab=g.prod(g.mix(.57,g.prod(rockface,(2.64,2.8,2.93,1)),g.prod(feldspar,(.92,.95,.96,1))),(1.23,1.34,1.39,1))
 slab=g.mix(.82,slab,g.prod(g.node('RGBToBW',slab).outputs[0],(1.02,1.01,1.04,1)))
 rock=g.mix(g.mul(daylight,g.fac(vertical,.29,.56)),rock,g.prod(slab,(1.43,1.38,1.38,1)))
 if not crag:
  joint=g.attrib('fissure')
  rock=g.prod(rock,g.mix(g.fac(joint,.17,.87),(1.,1.,1.,1),(.26,.275,.30,1)))
 # Sparse secondary fractures follow the same inclined plane.
 split=g.node('TexVoronoi',g.v('MULTIPLY',lean,(.20,.21,.053)),feature='DISTANCE_TO_EDGE')
 g.set(split,Scale=1.13,Randomness=.82)
 crack=g.mul(g.fac(split.outputs[0],.023,.004),g.fac(mid,.45,.56))
 rock=g.prod(rock,g.mix(crack,(1.,1.,1.,1),(.41,.45,.49,1)))
 damp=g.mul(g.fac(X,-16,42),g.mul(g.fac(H,211,117),g.fac(Y,249,86)))
 damp=g.math('MAXIMUM',damp,g.mul(g.fac(H,42,5),g.fac(Y,252,118)))
 rock=g.prod(rock,g.mix(g.mul(damp,g.fac(vertical,.68,.42)),(1.,1.,1.,1),(.32,.29,.34,1)))
 if lip:
  grain=g.tex(g.scale(p,.58),'dark_rock_02')
  face=g.mix(.47,rock,g.prod(grain,(1.41,1.50,1.75,1)))
  strata=g.noise(g.v('MULTIPLY',p,(3.,1.,9.)),.97,4,.56)
  face=g.prod(face,g.mix(g.fac(strata,.31,.62),(.28,.34,.34,1),(.86,.91,1.,1)))
  edge=g.fac(g.add(nz,g.mul(.61,detail)),.66,1.33)
  veins=g.tex(g.v('MULTIPLY',p,(.35,.31,.37)),'rock_face_04')
  face=g.mix(g.mul(edge,.53),face,g.prod(veins,(.73,.86,.93,1)))
  face=g.prod(face,g.mix(g.fac(detail,.32,.72),(.74,.77,.81,1),(1.21,1.16,1.13,1)))
  return g.surface(face,g.add(.145,g.mul(.26,detail)),g.bump(g.add(strata,face),.46,.048),spec=.49)

 if gravel_only:
  return g.surface(g.prod(g.mix(.57,rock,d),(.445,.397,.38,1)),.63,g.bump(detail,.65,.25),spec=.24)

 base=g.mix(g.fac(g.add(mid,g.mul(nz,.34)),.54,.88),(.47,.83,.45,1),(.98,1.46,.79,1))
 moss=g.prod(g.mix(.23,e,c),base)
 moss=g.prod(moss,g.mix(g.fac(g.add(mid,macro),.77,1.19),(.48,.51,.54,1),(1.11,1.13,1.28,1)))
 gmix=g.fac(g.add(g.add(g.mul(steep,-.47),g.mul(nz,.27)),g.add(mid,g.mul(.38,detail))),.55,.76)
 # Layered vegetation on slopes and talus, with isolated streaks in joints.
 overhang=g.mul(g.fac(X,44,-14),g.mul(g.fac(H,16,85),g.fac(H,228,191)))
 ledges=g.mul(g.fac(g.add(g.add(mid,g.mul(.34,nz)),g.mul(.41,macro)),.805,.965),overhang)
 gmix=g.math('MAXIMUM',gmix,ledges)
 gmix=g.mul(gmix,g.fac(g.add(xyz[2],g.mul(macro,32)),16,46))
 gmix=g.mul(gmix,g.fac(wet,.79,.14))
 gravel=g.fac(g.add(g.mul(sand,.45),g.add(g.mul(river,-.65),.63)),.35,.78)
 color=g.mix(gmix,rock,moss)
 # Cloud shadow moves very slowly across the distant uplands.
 veil=g.noise(g.v('ADD',p,g.node('CombineXYZ',g.time(-1.5),g.time(.98),0.).outputs[0]),.0047,4,.53,.29)
 shadow=g.mul(g.fac(H,162,363),g.fac(g.add(veil,g.mul(.23,macro)),.397,.719))
 color=g.prod(color,g.mix(shadow,(1.,1.,1.,1),(.43,.394,.341,1)))
 # The open, wind-exposed eastern heath is a softer olive than the
 # moss on the vertical cliff. Keep bare scarps and dark rock outcrops.
 heath=g.mul(g.fac(X,126.,188.),g.fac(H,239.,274.))
 heath=g.mul(heath,g.mul(g.fac(H,616.,425.),g.fac(Y,1583.,792.)))
 heath=g.mul(heath,g.fac(g.add(nz,g.mul(.35,mid)),.82,1.1))
 scrub=g.mix(g.fac(g.add(macro,g.mul(.46,mid)),.49,.91),(.052,.058,.032,1),(.123,.127,.065,1))
 scrub=g.prod(scrub,g.mix(shadow,(1.17,1.2,1.17,1),(.69,.686,.653,1)))
 color=g.mix(g.mul(.727,heath),color,scrub)
 color=g.mix(gravel,color,g.prod(d,(.65,.58,.505,1)))
 if not crag:
  meadow=g.attrib('meadow')
  fresh=g.prod(e,g.mix(g.fac(g.add(mid,g.mul(detail,.22)),.45,.68),(.85,1.59,.71,1),(1.53,2.19,.97,1)))
  color=g.mix(g.fac(g.add(meadow,g.mul(.45,detail)),.43,.81),color,fresh)
 color=g.prod(color,g.mix(g.fac(g.add(detail,g.mul(.4,mid)),.5,.87),(.65,.68,.69,1),(1.32,1.33,1.31,1)))

 wear=g.fac(g.add(vertical,g.mul(.26,mid)),.42,.79)
 color=g.prod(color,g.mix(wet,(1.,1.,1.,1),(.26,.31,.33,1)))
 height=color
 em=0.
 if not crag and os.getenv('FOSS_GORGE','1')=='1':
  import wall
  color,em,height=wall.material(g,p,color,rock,base,detail)
 return g.surface(color,g.add(.74,g.mul(-.34,g.math('MAXIMUM',damp,wet))),g.bump(g.add(g.mul(.40,detail),height),.61,.39),spec=.29,em=em,upland=True)

def deep_water():
 g=Graph('Bjoreio · pool, standing waves and breaking riffles')
 p=g.attrib('channel','Vector')
 t,d,speed=g.node('SeparateXYZ',p).outputs
 pos=g.node('NewGeometry').outputs['Position']
 y=g.node('SeparateXYZ',pos).outputs[1]
 # Local time of travel, cross-stream label and water-air turbulence.
 tick=g.add(t,g.time(-1.0))
 drift=g.node('CombineXYZ',g.mul(tick,2.21),d,g.time(.125)).outputs[0]
 ripple=g.node('CombineXYZ',g.mul(tick,2.66),g.mul(d,1.74),g.time(-.60)).outputs[0]
 swell=g.noise(drift,.46,4,.52,.19)
 ripple=g.noise(ripple,1.76,3,.59,.27)
 fixed=g.noise(g.v('MULTIPLY',pos,(.29,.26,.38)),1.,4)
 shoal=g.noise(pos,.79,3,.59)
 speed=g.mul(speed,1.28)
 air=g.add(g.add(g.mul(1.56,swell),g.mul(1.18,ripple)),g.add(g.mul(1.25,shoal),g.mul(.81,fixed)))
 foam=g.fac(g.add(speed,air),2.89,3.34)
 foam=g.mul(foam,g.fac(y,49,86))
 # The submerged gneiss gives the quiet water its steel-green reflection.
 base=g.mix(g.fac(g.add(fixed,g.mul(.46,swell)),.46,.97),(.015,.019,.022,1),(.045,.055,.056,1))
 # Between two shaded rapids the widened channel reflects the open sky.
 # A standing eddy and the passing ripples disrupt this bright strip.
 bright=g.mul(g.fac(y,73.,146.),g.fac(y,281.,216.))
 sky=g.fac(g.add(swell,g.add(g.mul(.45,fixed),g.mul(.39,ripple))),.716,1.16)
 shine=g.mix(sky,(.037,.047,.057,1),(.126,.146,.167,1))
 base=g.mix(g.mul(.78,bright),base,shine)
 glints=g.fac(g.add(g.add(fixed,g.mul(.47,shoal)),g.mul(.72,swell)),1.44,1.66)
 foam=g.math('MAXIMUM',foam,g.mul(.71,g.mul(glints,bright)))
 cut=g.mul(g.fac(y,283.,319.),g.fac(y,459.,401.))
 foam=g.mul(foam,g.add(1.,g.mul(cut,g.mul(-.647,g.fac(fixed,.54,.18)))))
 white=g.mix(swell,(.44,.58,.58,1),(.88,.92,.94,1))
 color=g.mix(foam,base,white)
 contact=g.set(g.node('AmbientOcclusion',samples=2),Distance=2.41).outputs['AO']
 color=g.prod(color,g.add(.23,g.mul(.77,contact)))
 r=g.add(.214,g.add(g.mul(.095,ripple),g.mul(.38,foam)))
 strength=g.add(.35,g.mul(.39,g.fac(speed,.02,.69)))
 normal=g.bump(g.add(swell,g.mul(.38,ripple)),strength,.15)
 return g.surface(color,r,normal,spec=.42,em=g.add(g.mul(.119,foam),g.mul(.147,bright)))

def water(inlet):
 if not inlet:return deep_water()
 g=Graph('Vøringsfossen · broken upper run')
 p=g.attrib('channel','Vector')
 _,d,v=g.node('SeparateXYZ',p).outputs
 uv=g.v('ADD',p,g.node('CombineXYZ',g.time(-5.6),0,0).outputs[0])
 flow=g.v('MULTIPLY',uv,(.62,1.25,1.))
 a=g.noise(flow,.76,4,.56,.32)
 b=g.noise(uv,3.5,3,.54)
 static=g.noise(p,.62,4,.55)
 br=g.noise(g.v('MULTIPLY',p,(.27,.61,1.)),.3,3,.57)
 v=g.mul(v,.48)
 f=g.fac(g.add(g.add(v,g.mul(.98,a)),g.add(g.mul(.52,b),g.add(g.mul(1.4,static),g.mul(.75,br)))),2.03,2.44)
 f=g.mix(g.fac(g.node('SeparateXYZ',p).outputs[0],-60,-51),f,(.88,.88,.88,1))
 base=g.mix(a,(.008,.011,.012,1),(.027,.031,.029,1))
 color=g.mix(f,base,(.84,.90,.94,1))
 if inlet:
  contact=g.set(g.node('AmbientOcclusion',samples=2),Distance=2.36).outputs['AO']
  color=g.prod(color,g.add(.14,g.mul(.86,contact)))
 return g.surface(color,g.add(.235,g.mul(f,.38)),g.bump(g.add(a,g.mul(b,.48)),.54,.065),spec=.22,em=g.mul(f,.12))

def lighting(s):
 g=Graph(None,s.world)
 normal=g.node('TexCoord').outputs['Generated']
 z=g.node('SeparateXYZ',normal).outputs[2]
 dome=g.scale(normal,g.math('DIVIDE',1,g.add(.27,g.math('ABSOLUTE',z))))
 drift=g.node('CombineXYZ',g.time(.0031),g.time(-.0014),0.).outputs[0]
 cloud=g.noise(g.v('ADD',drift,g.v('MULTIPLY',dome,(1.,1.25,2.))),1.04,6,.54,.16)
 low=g.noise(g.v('MULTIPLY',normal,(4.,2.,11.)),1.28,6,.57,.34)
 sunlit=g.fac(g.node('VectorMath',normal,(-.68,.67,.26),operation='DOT_PRODUCT').outputs['Value'],.49,.95)
 cloud=g.add(g.add(cloud,g.mul(.54,low)),g.mul(.128,sunlit))
 sky=g.mix(g.fac(cloud,.685,1.024),(.24,.278,.369,1),(2.47,2.45,2.46,1))
 # Low, flat shelf of cloud just beyond the exposed highland.
 base=g.noise(g.v('ADD',drift,g.v('MULTIPLY',normal,(1.77,2.91,8.7))),1.63,5,.55,.19)
 az=g.node('SeparateXYZ',normal).outputs[1]
 horizon=g.fac(g.add(g.math('ABSOLUTE',z),g.mul(.184,base)),.254,.097)
 lowbank=g.mix(base,(.196,.24,.344,1),(.76,.754,.77,1))
 sky=g.mix(g.mul(horizon,.78),sky,lowbank)
 # Extended grey cloud deck, underlit by an opening low over the west ridge.
 deck=g.noise(g.v('ADD',g.scale(drift,.41),g.v('MULTIPLY',dome,(1.3,1.58,1.9))),1.05,5,.59,.29)
 contour=g.add(cloud,g.mul(.52,deck))
 cover=g.fac(contour,.98,1.455)
 lowdeck=g.mix(g.fac(g.add(g.mul(deck,.83),base),.65,1.15),(.171,.217,.278,1),(.78,.82,.87,1))
 visible=g.mix(cover,lowdeck,(2.06,2.05,2.03,1))
 veil=g.fac(g.add(g.math('ABSOLUTE',z),g.mul(.092,base)),.20,.064)
 lowbank=g.prod(lowbank,(.89,.91,.97,1))
 visible=g.mix(g.mul(veil,.88),visible,lowbank)
 # Darker overhead stratocumulus and a brighter break close to the skyline.
 arc=g.math('ABSOLUTE',z)
 shadow=g.fac(g.add(arc,g.mul(-.37,deck)),-.152,.191)
 strong=g.fac(g.add(contour,g.mul(-.35,deck)),.77,1.25)
 warm=g.mix(strong,(.146,.167,.223,1),(1.97,1.94,1.97,1))
 visible=g.mix(.51,visible,warm)
 visible=g.prod(visible,g.mix(shadow,(1.28,1.24,1.2,1),(.29,.302,.32,1)))
 if OVERCAST:
  # Long underside of an approaching front with a broken lower edge.
  body=g.noise(g.v('MULTIPLY',g.v('ADD',normal,g.scale(drift,.31)),(1.43,1.85,7.91)),1.,4,.57,.14)
  edge=g.add(arc,g.add(g.mul(.143,body),g.mul(.047,deck)))
  front=g.fac(edge,.194,.354)
  dark=g.mix(g.fac(body,.29,.691),(.337,.314,.306,1),(.67,.616,.604,1))
  visible=g.prod(visible,g.mix(front,(.952,.917,.924,1),dark))
  bank=g.mix(g.fac(g.add(base,g.mul(.32,deck)),.484,.91),(.094,.104,.122,1),(.806,.776,.751,1))
  visible=g.mix(g.mul(.314,front),visible,bank)
  visible=raincloud.undercloud(g,visible,normal,drift,arc)
 sky=g.mix(g.node('LightPath').outputs['Is Camera Ray'],sky,visible)
 bg=g.node('Background',sky,1.16)
 bind(g.tree,g.out.inputs[0],bg.outputs[0])
 sun=bpy.data.lights.new("Cloudbreak",type='SUN')
 sun.energy=1.28
 sun.angle=.71
 sun.color=(1,.92,.854)
 obj=bpy.data.objects.new('Diffuse west sky',sun)
 s.collection.objects.link(obj)
 obj.rotation_euler=(.61,.29,.18)
 # Large diffuse lobe opposite the break, reaching into the spray zone.
 fill=bpy.data.lights.new("Return from the low cloud",type='SUN')
 fill.energy=.426
 fill.angle=1.13
 fill.color=(.92,.951,1.)
 obj=bpy.data.objects.new('Fossatromma skylight',fill)
 s.collection.objects.link(obj)
 obj.rotation_euler=(.439,-.941,-.063)

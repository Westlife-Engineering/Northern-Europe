"""Instance mountain vegetation without realizing the high-resolution crowns."""
import os,bpy,numpy as np
import wind
from pathlib import Path
from nodes import Graph
CACHE=Path('work/foss')

def build(mesh,foreground):
 coll=bpy.data.collections.new("Mountain birch • Salix • herb patches")
 graph=Graph('Birch leaves and spray-zone willow')
 pig=graph.attrib('pigment','Vector')
 profile=graph.node('ObjectInfo').outputs['Random']
 p=graph.node('NewGeometry').outputs['Position']
 season=graph.noise(p,.036,3,.57,.18)
 altitude=graph.noise(p,.011,4,.59,.29)
 faded=graph.fac(graph.add(season,graph.mul(.49,altitude)),.655,.824)
 tint=graph.mix(profile,(.74,.76,.72,1),(1.52,1.21,1.16,1))
 tint=graph.prod(tint,graph.mix(faded,(.84,.91,1.15,1),(1.19,.91,.76,1)))
 x,y,z=graph.node('SeparateXYZ',p).outputs
 garden=graph.mul(graph.fac(z,212.,164.),graph.fac(z,18.,68.))
 back=graph.mul(graph.fac(y,237.,535.),graph.fac(z,194.,59.))
 mid=graph.math('MAXIMUM',garden,back)
 tint=graph.prod(tint,graph.mix(mid,(1.,1.,1.,1),(1.072,1.174,1.163,1)))
 edge=graph.mul(graph.fac(x,108.,228.),graph.fac(z,194.,264.))
 pearl=graph.prod(graph.node('RGBToBW',pig).outputs[0],(.93,1.04,.69,1))
 pig=graph.mix(graph.mul(.39,edge),pig,pearl)
 # Upper willow scrub catches the grey sky on silver-backed leaves.
 heath=graph.mul(graph.fac(x,137.,204.),graph.fac(z,227.,266.))
 pig=graph.mix(graph.mul(.41,heath),pig,graph.prod(pearl,(1.14,1.09,1.13,1)))
 tint=graph.mix(graph.mul(.46,heath),tint,(1.14,1.09,1.02,1))
 local=graph.add(.149,graph.mul(.164,mid))
 plant=graph.surface(graph.prod(pig,tint),.61,spec=.29,em=local,upland=True)
 import footway
 bark=footway.pale_stems()
 bank=os.getenv('FOSS_BANKS','1')=='1'
 start=45 if foreground else 24
 for i in range(start+(14 if bank else 0)):
  filename=(f'bank{i-start}.npz' if i>=start else f'plant{i:02d}.npz' if i<24 else f'hero{i-24}.npz')
  data=np.load(CACHE/filename)
  ob=mesh(f'Birch {i:02d}',data['co'],data['faces'],plant,{'pigment':data['pigment']},smooth=False)
  bpy.context.scene.collection.objects.unlink(ob)
  coll.objects.link(ob)
  if foreground and 24<=i<30:
   ob.data.materials.append(bark)
   wood=(data['pigment'][data['faces'][:,0],2]>.181)
   ob.data.polygons.foreach_set('material_index',wood.astype('i'))
   ob.data.polygons.foreach_set('use_smooth',wood)
  if foreground and 24<=i<35:
   co=data['co'];w=np.clip(co[:,2],0,1)**1.7
   breeze.append(('birch',ob,co,w,co[:,0]*2.3+co[:,1]*2+i*.52))

 def grove(k):
  prefix='fringe_' if bank and k in ['herb','scrub','spray','shelf'] else 'grove_'
  if bank and k in ['mid','far','scrub','shelf','herb','moss']:prefix='valley_'
  if bank and k in ['mid','scrub','shelf','herb','moss','spray']:prefix='rooted_'
  if bank and k in ['north','juniper','ridge','spruce','mid','far']:prefix='heath_'
  return np.load(CACHE/(prefix+k+'.npz'))
 patches=[grove(k) for k in ['mid','far','scrub','herb','spruce','ridge','spray','shelf','moss','north','juniper','south']+(['fore','cover'] if foreground else [])]
 if bank:
  patches.append(np.load(CACHE/'heath_folds.npz'))
  patches.append(np.load(CACHE/'dressed_copse.npz'))
  for source in ['rooted_bank_sites','fen','dressed_greenery','tarn','windbreak','cornice']:
   extra=dict(np.load(CACHE/(source+'.npz')))
   extra['variant']=extra['variant']+start
   patches.append(extra)
 m=bpy.data.meshes.new('Growing sites')
 obj=bpy.data.objects.new('Upper grove and scree shrubs',m)
 bpy.context.scene.collection.objects.link(obj)
 co=np.concatenate([p['co'] for p in patches])
 import basin
 co=basin.enlarge(co)
 m.vertices.add(len(co));m.vertices.foreach_set('co',co.ravel())
 m.update()
 for key in ['variant','spin','growth']:
  data=np.concatenate([p[key] for p in patches])
  attr=m.attributes.new(key,'INT' if key=='variant' else 'FLOAT_VECTOR','POINT')
  attr.data.foreach_set('value' if key=='variant' else 'vector',data.ravel())
 ng=bpy.data.node_groups.new("Cliff forest • scatter",'GeometryNodeTree')
 for io in ['INPUT','OUTPUT']:ng.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 inp=ng.nodes.new('NodeGroupInput')
 out=ng.nodes.new('NodeGroupOutput')
 inst=ng.nodes.new('GeometryNodeInstanceOnPoints')
 source=ng.nodes.new('GeometryNodeCollectionInfo')
 source.inputs['Collection'].default_value=coll
 source.inputs['Separate Children'].default_value=True
 inst.inputs['Pick Instance'].default_value=True
 ng.links.new(inp.outputs[0],inst.inputs['Points'])
 ng.links.new(source.outputs[0],inst.inputs['Instance'])
 for i,(key,sock) in enumerate([('variant','Instance Index'),('growth','Scale'),('spin','Rotation')]):
  node=ng.nodes.new('GeometryNodeInputNamedAttribute')
  node.data_type='INT' if key=='variant' else 'FLOAT_VECTOR'
  node.inputs['Name'].default_value=key
  node.location=(-320,-490-i*160)
  ng.links.new(node.outputs['Attribute'],inst.inputs[sock])
 ng.links.new(inst.outputs[0],out.inputs[0])
 inp.location=(-320,0);source.location=(-320,-170);out.location=(300,0)
 obj.modifiers.new('Tree groups','NODES').node_group=ng

breeze=[]
stalks=None
def animate(mesh):
 # Wind is evaluated in absolute scene time, including after reverse seeks.
 bent=wind.deform(stalks,mesh) if stalks is not None else {}
 for name,ob,base,weight,phase in breeze:
  if name in bent:
   ob.data.vertices.foreach_set('co',bent[name].ravel())
   ob.data.update()
   continue
  # The young birches retain their own lower-amplitude motion.
  t=mesh/24.
  strength=.018
  wiggle=np.sin(phase-3.1*t)+.44*np.sin(phase*1.7-5.7*t)
  wobble=.57*np.cos(phase*.78-2.74*t)+.26*np.sin(phase*2.87+7.48*t)
  co=base.copy()
  co[:,0]+=strength*weight*wiggle
  co[:,1]+=strength*weight*wobble
  co[:,2]-=.004*weight*wiggle**2
  ob.data.vertices.foreach_set('co',co.ravel())
  ob.data.update()
def edge(mesh,gridmesh,fg):
 global stalks
 stalks=None
 import footway
 footway.build(mesh,gridmesh)
 if not fg:return
 plant=Graph('Pink fireweed and grass')
 color=plant.attrib('pigment','Vector')
 p=plant.node('NewGeometry').outputs['Position']
 variation=plant.noise(p,23.,3,.58)
 tint=plant.mix(plant.fac(variation,.22,.71),(.74,.82,.86,1),(1.16,1.12,1.03,1))
 leaf=plant.surface(plant.prod(color,tint),.51,spec=.28,em=.106)
 plants={}
 for k in ['grass','flowers','seedheads']:
  data=np.load(CACHE/(k+'.npz'))
  co=data['co']
  ob=mesh(k,co,data['faces'],leaf,{'pigment':data['pigment']},smooth=False)
  weight=data['weight'];phase=data['phase']
  breeze.append((k,ob,co,weight,phase))
  plants[k]=dict(co=co,weight=weight,phase=phase)
 stalks=wind.blades(plants)

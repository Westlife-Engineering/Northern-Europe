"""Sunlight, rain, the sky and slope-dependent aerial perspective."""
import bpy, math
from .common import *
def air(s,density=.000104,color=(.476,.604,.735)):
    # Depth from Cycles is filtered at sample level by the Mist pass, including
    # fine grass, distant leaves, transparent objects and depth of field.
    s.render.compositor_device="CPU"
    w=s.world.mist_settings
    w.start=0.;w.depth=1/density;w.falloff='LINEAR'
    s.view_layers[0].use_pass_mist=True
    g=bpy.data.node_groups.new("Air • Flåmsdalen","CompositorNodeTree")
    s.compositing_node_group=g
    g.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    def new(n,x,y):
        t=g.nodes.new(n);t.location=(x,y);return t
    def put(socket,b,p):
        if isinstance(socket,bpy.types.NodeSocket):g.links.new(socket,b.inputs[p])
        else:b.inputs[p].default_value=socket
    view=new('CompositorNodeRLayers',-610,80)
    view.scene=s
    lift=new('ShaderNodeMath',-380,-200)
    lift.operation='POWER';put(view.outputs['Mist'],lift,0);put(.863,lift,1)
    haze=new('ShaderNodeMath',-180,-200)
    haze.operation='MULTIPLY';put(lift.outputs[0],haze,0);put(.76,haze,1)
    mix=new('ShaderNodeMix',80,20)
    mix.data_type='RGBA';mix.blend_type='MIX'
    put(haze.outputs[0],mix,0)
    put(view.outputs['Image'],mix,6);put(rgba(color),mix,7)
    put(mix.outputs[2],new('NodeGroupOutput',380,0),0)
def create(s,f):
    k=0 if os.getenv("WALK") or f<853 else 1 if f<997 else 2
    # Weather tests in the same exposure space as the final negative.
    mode=int(os.getenv("FLAM_SKY",(3,2,1)[k]))
    key,ambient,sky,da,air_gain=[
        (6.88,.575,3.18,.0,1.),
        (8.74,.476,3.4,-.026,1.12),
        (10.4,.624,3.23,-.156,1.21),
        (7.1,.696,2.77,-.058,.89),
        (9.64,.412,3.75,.012,1.28),
        (7.87,.532,3.133,-.046,1.07)
    ][mode]
    sunny=os.getenv('FLAM_LIGHT','sunny')=='sunny'
    directory=ROOT/'work/flam'/('parting' if sunny else 'weather')
    n=Nodes(s.world)
    bg=n.g.nodes['Background']
    ray=n.N('LightPath')
    dome=n.N('TexEnvironment')
    dome.image=bpy.data.images.load(str(directory/'sky.hdr'),check_existing=True)
    v=n.vec('SCALE',n.N('TexCoord').outputs['Normal'],-1)
    # To first order a cloud at altitude h shifts by dx * direction.z / h.
    # Advect only the directional field seen by the camera, keeping the table
    # of diffuse-environment samples stable throughout the take.
    slide=n.N('CombineXYZ')
    slide.label='Cloud layer advection'
    shifted=n.vec('SUBTRACT',v,n.vec('SCALE',slide.outputs[0],n.xyz(v)[2]))
    n.set(dome,0,shifted)
    n.set(bg,0,dome.outputs[0])
    n.set(bg,1,n.mix(ray.outputs['Is Camera Ray'],ambient,sky))
    n.layout()
    if sunny:
        sun((.495,-.621,.827),key,.018,(1.,.898,.718))
        s.view_settings.exposure=(.429,.554,.449)[k]+da
    else:sun((.64,-.55,.864),5.51,.039,(1.,.908,.736))
    # Sample the optical depth of the cloud field using the same light direction
    # used in weather.cu. Only rays sampling the sun encounter the attenuator.
    m=Material('Clouds • solar transmittance')
    uv=m.vec('ADD',m.vec('SCALE',m.N('TexCoord').outputs['Object'],1/16000),(.5,.5,0))
    k=m.tex(directory/'sun.png',uv,linear=True)
    t=m.N('BsdfTransparent')
    m.set(t,0,m.range(k,.03,1.,.104,1.))
    m.set(m.out,'Surface',t.outputs[0])
    size=7975.
    me=mesh('Column density',[(-size,-size,0),(size,-size,0),(size,size,0),(-size,size,0)],[(0,1,2,3)],m.finish(),False)
    layer=obj('Clouds • 2270 m',me)
    layer.visible_camera=False;layer.visible_glossy=False;layer.visible_diffuse=False
    layer.visible_volume_scatter=False;layer.visible_transmission=False
    if not os.getenv("WALK") and 853<=f<=996:air(s,.000051*air_gain,(.266,.379,.534))
    elif f>=997:air(s,.000071*air_gain,(.32,.469,.561))
    else:air(s,.000097*air_gain,(.436,.543,.655))
    def tick(k):
        dt=(k-776)/24.
        dx=12.3*dt;dy=3.8*dt
        layer.location=dx,dy,2270.
        slide.inputs[0].default_value=dx/2270.
        slide.inputs[1].default_value=dy/2270.
    tick(f)
    return tick

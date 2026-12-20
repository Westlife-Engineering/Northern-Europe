import bpy, numpy as np
from . import terrain as t
def mesh(name,coords,faces=None,mat=None,color=None,collection=None,smooth=True):
    col=collection or bpy.context.collection
    me=bpy.data.meshes.new(name)
    ob=bpy.data.objects.new(name,me)
    col.objects.link(ob)
    me.vertices.add(len(coords))
    me.vertices.foreach_set('co',np.asarray(coords,dtype='f',order='C').ravel())
    if faces is not None:
        m,k=faces.shape
        me.loops.add(m*k)
        me.polygons.add(m)
        me.loops.foreach_set('vertex_index',np.asarray(faces,dtype=np.int32,order='C').ravel())
        me.polygons.foreach_set('loop_start',np.arange(m,dtype=np.int32)*k)
        if smooth: me.polygons.foreach_set('use_smooth',np.ones(m,dtype=bool))
    if color is not None:
        a=me.color_attributes.new('Stone','FLOAT_COLOR','POINT')
        a.data.foreach_set('color',np.column_stack((color,np.ones(len(coords),dtype='f'))).astype('f').ravel())
    if mat is not None: me.materials.append(mat)
    me.update()
    return ob
class Shader:
    def __init__(self,name):
        self.mat=bpy.data.materials.new('Flåmsdalen • '+name)
        self.mat.use_nodes=True
        self.tree=self.mat.node_tree
        self.tree.nodes.clear()
        self.out=self.node('OutputMaterial',860,0)
    def node(self,kind,x,y):
        n=self.tree.nodes.new('ShaderNode'+kind)
        n.location=x,y
        return n
    def to(self,value,input):
        if isinstance(value,bpy.types.NodeSocket):self.tree.links.new(value,input)
        else:input.default_value=value
    def math(self,op,a,b,x,y,clamp=False):
        n=self.node('Math',x,y)
        n.operation=op
        n.use_clamp=clamp
        self.to(a,n.inputs[0]);self.to(b,n.inputs[1])
        return n.outputs[0]
    def vec(self,op,a,b,x,y):
        n=self.node('VectorMath',x,y)
        n.operation=op
        self.to(a,n.inputs[0]);self.to(b,n.inputs[1])
        return n.outputs[0]
    def noise(self,p,scale,detail,rough,x,y):
        n=self.node('TexNoise',x,y)
        for v,inp in [(p,'Vector'),(scale,'Scale'),(detail,'Detail'),(rough,'Roughness')]:self.to(v,n.inputs[inp])
        return n.outputs['Fac']
    def attr(self,name,x,y):
        a=self.node('Attribute',x,y);a.attribute_name=name
        return a.outputs['Color']
    def diffuse(self,tint,normal=None):
        n=self.node('BsdfDiffuse',610,0)
        self.to(tint,n.inputs['Color'])
        if normal:self.to(normal,n.inputs['Normal'])
        self.to(n.outputs[0],self.out.inputs['Surface'])
        return self.mat
def rock_shader():
    s=Shader('Foliated bedrock, wet seams and lichens')
    surface=s.node('NewGeometry',-2210,-10)
    p=surface.outputs['Position']
    def vector_noise(p,scale,detail,x,y):
        n=s.node('TexNoise',x,y)
        s.to(p,n.inputs['Vector'])
        s.to(scale,n.inputs['Scale']);s.to(detail,n.inputs['Detail'])
        s.to(.62,n.inputs['Roughness'])
        return n.outputs['Color']
    shear=s.vec('MULTIPLY',p,(.17,.21,.13),-2010,-60)
    tilt=s.node('VectorRotate',-1800,-60)
    tilt.rotation_type='EULER_XYZ'
    s.to(p,tilt.inputs['Vector']);s.to((-.156,.106,.14),tilt.inputs['Rotation'])
    wiggle=vector_noise(shear,.55,5,-1790,-440)
    skew=s.vec('MULTIPLY',wiggle,(3.9,3.7,2.8),-1575,-390)
    stone=s.vec('ADD',tilt.outputs[0],skew,-1360,-220)
    strata=s.vec('MULTIPLY',stone,(.36,.46,1.55),-1140,-200)
    fault=s.vec('MULTIPLY',stone,(1.05,1.16,.36),-1140,220)
    # Layer ridges, flutes, and mineral inclusions without closed polygonal cells
    def crest(v,x,y):
        bipolar=s.math('SUBTRACT',v,.483,x,y)
        ab=s.math('ABSOLUTE',bipolar,0,x+180,y)
        return s.math('MULTIPLY',ab,8,x+365,y,True)
    ridges=crest(s.noise(fault,.19,4,.62,-980,440),-740,440)
    shift=crest(s.noise(strata,.19,4,.61,-980,100),-740,114)
    seams=s.math('MULTIPLY',ridges,shift,-141,121)
    # Only accentuate fractures where foliage is absent.
    attr=s.node('Attribute',-391,613)
    attr.attribute_name='Bare'
    only_rock=s.math('SUBTRACT',1,attr.outputs['Fac'],-134,550)
    floor=s.math('MAXIMUM',seams,only_rock,42,194)
    layers=s.noise(strata,.78,4,.64,-900,-282)
    grain=s.noise(fault,.45,5,.58,-900,-650)
    grit=s.math('ADD',grain,layers,-502,-270)
    mixed=s.math('MULTIPLY',floor,.56,240,70)
    relief=s.math('ADD',mixed,grit,423,-56)
    value=s.math('SUBTRACT',relief,.458,626,-48)
    c=s.attr('Stone',609,262)
    # Three CC0 texture channels describe fissure luminance, independent of
    # the hues inferred from the Flåm references and of the geometry above.
    def scan(name,scale,angle,loc):
        from . import ROOT
        x,y=loc
        rot=s.node('VectorRotate',x,y)
        rot.rotation_type='EULER_XYZ'
        s.to(stone,rot.inputs['Vector']);s.to(angle,rot.inputs['Rotation'])
        coord=s.vec('MULTIPLY',rot.outputs[0],scale,x+195,y)
        tex=s.node('TexImage',x+375,y);tex.name='Mineral texture • '+name
        tex.image=bpy.data.images.load(str(ROOT/'refs'/'valley'/'ph'/(name+'.jpg')),check_existing=True)
        tex.image.colorspace_settings.name='Non-Color'
        tex.projection='BOX';tex.projection_blend=.32
        s.to(coord,tex.inputs[0])
        bw=s.node('RGBToBW',x+645,y)
        s.to(tex.outputs[0],bw.inputs[0])
        return bw.outputs[0]
    diagonal=scan('marble_cliff_02',(.021,.018,.024),(.22,-.39,.15),(-857,-990))
    steps=scan('marble_cliff_03',(.013,.012,.018),(-.25,.17,.38),(-857,-1410))
    lichen=scan('mossy_rock',(.05,.058,.076),(.09,-.12,-.36),(-857,-1830))
    fractures=s.math('ADD',diagonal,steps,40,-1044)
    extreme=s.math('MULTIPLY',fractures,2.25,231,-1109)
    contrast=s.math('SUBTRACT',extreme,1.18,410,-1043)
    fine=s.math('MULTIPLY',lichen,1.68,214,-1684)
    rock=s.math('MAXIMUM',contrast,.27,641,-1007)
    lichen_gain=s.math('ADD',fine,.29,421,-1614)
    width=s.math('MULTIPLY',rock,lichen_gain,885,-1133)
    gain=s.math('MULTIPLY',width,attr.outputs['Fac'],1092,-1039)
    total=s.math('ADD',gain,only_rock,1330,-985)
    scale=s.math('MULTIPLY',value,total,1553,-233)
    color=s.vec('MULTIPLY',c,scale,1756,130)
    small=s.math('MULTIPLY',total,.51,1569,-677)
    fracture_height=s.math('ADD',small,relief,1750,-783)
    bump=s.node('Bump',1937,-398)
    s.to(.74,bump.inputs['Strength']);s.to(.88,bump.inputs['Distance'])
    s.to(fracture_height,bump.inputs['Height'])
    # A partial geometric normal catches broad angular faces under overcast sky.
    faceted=s.math('MULTIPLY',attr.outputs['Fac'],.34,884,-1912)
    delta=s.vec('SUBTRACT',surface.outputs['True Normal'],surface.outputs['Normal'],687,-2167)
    mix=s.vec('MULTIPLY',delta,faceted,1098,-2098)
    face=s.vec('ADD',surface.outputs['Normal'],mix,1271,-2040)
    s.to(face,bump.inputs['Normal'])
    # Sharpen only the top of the wet snow distribution. A few metres of
    # meltwater boundary would be smoothed out on the coarser summit rings.
    height=s.node('SeparateXYZ',878,-2357)
    s.to(p,height.inputs[0])
    rise=s.math('SUBTRACT',height.outputs[2],828,1082,-2326)
    above=s.math('MULTIPLY',rise,.009,1256,-2313,True)
    snow=s.node('RGBToBW',852,-2599)
    s.to(c,snow.inputs[0])
    # Irregular load-bearing firn with a narrow wet rim in each couloir.
    field=s.noise(p,.116,3,.56,812,-2968)
    chips=s.noise(p,.334,2,.63,812,-3370)
    snowNoise=s.math('SUBTRACT',field,.5,1085,-2816)
    block=s.math('SUBTRACT',chips,.5,1085,-3290)
    rough=s.math('MULTIPLY',snowNoise,1.78,1250,-2770)
    scatter=s.math('MULTIPLY',block,.64,1250,-3131)
    combined=s.math('ADD',rough,scatter,1434,-2923)
    edge=s.math('ADD',snow.outputs[0],combined,1608,-2659)
    cols=s.math('SUBTRACT',edge,.47,1778,-2568)
    crust=s.math('MULTIPLY',cols,8.,1950,-2444,True)
    cold=s.math('MULTIPLY',crust,2.19,2120,-2538)
    mineral=s.math('SUBTRACT',snow.outputs[0],.17,1280,-1987)
    clean=s.math('MULTIPLY',mineral,4.93,1451,-1986,True)
    deposit=s.math('MULTIPLY',clean,above,1631,-2160)
    wash=s.math('SUBTRACT',cold,.69,2320,-2590)
    ridge=s.math('MULTIPLY',wash,deposit,2487,-2335)
    gain=s.math('ADD',ridge,1.,2675,-1611)
    sharp=s.vec('MULTIPLY',color,gain,2567,-421)
    mat=s.diffuse(sharp,bump.outputs['Normal'])
    s.out.location=(3136,15)
    s.tree.nodes.get('Diffuse BSDF').location=(2850,30)
    return mat
def terrain(quality,mask):
    from . import cache
    mat=rock_shader()
    inner=0
    rings=t.rings(quality)
    objects=[]
    for radius,step in rings:
        coords,faces,color,bare=cache.load(radius,step,inner,radius==rings[-1][0],mask)
        print('Flåmsdalen',radius,len(coords),len(faces),flush=True)
        if len(coords):
            if radius==800:
                from . import west
                west.surface_colour(coords,color,bare)
            ob=mesh('Flåmsdalen • %d m'%radius,coords,faces,mat,color)
            ob.data.attributes.new('Bare','FLOAT','POINT').data.foreach_set('value',bare)
            objects.append(ob)
            # A shared mesh selects Cycles' reusable per-object acceleration structure.
            # Without the hidden second user, BVH2 flattens several million static
            # triangles into the same BVH as the moving water, rebuilt on each frame.
            pin=ob.copy()
            pin.name='BVH cache • '+ob.name
            pin.location.z=-87
            pin.scale=(1e-5,)*3
            pin.hide_select=True
            pin.display_type='BOUNDS'
            pin.visible_camera=False
            pin.visible_shadow=False
            bpy.context.collection.objects.link(pin)
            objects.append(pin)
            if radius==800:
                from . import outcrop
                stone=outcrop.build(quality,mat,coords,faces)
                if stone is not None:objects.append(stone)
                plates=west.joints(mat,coords,faces,color)
                if plates is not None:objects.append(plates)
        inner=radius
    return objects

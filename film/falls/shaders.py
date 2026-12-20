"""Shading for white water, suspended spray and atomised veils."""
import bpy

def connect(nt, value, port):
    if hasattr(value, 'node'):
        nt.links.new(value, port)
    else:
        port.default_value=value

class Shader:
    def __init__(self,name):
        self.mat=bpy.data.materials.new(name)
        self.mat.use_nodes=True
        self.mat.cycles.emission_sampling='NONE'
        self.nt=self.mat.node_tree
        self.nt.nodes.clear()
        self.out=self.node('OutputMaterial')
        self.param=self.node('Attribute')
        self.param.attribute_name='hydro'
        self.geom=self.node('NewGeometry')
        self.clock=self.node('Value').outputs[0]

    def node(self,tag,*args,**kwargs):
        a=self.nt.nodes.new('ShaderNode'+tag)
        for i,val in enumerate(args):
            if val is not None:connect(self.nt,val,a.inputs[i])
        for key,val in kwargs.items():
            connect(self.nt,val,a.inputs[key])
        return a

    def calc(self,fn,*args,clip=False):
        a=self.node('Math',*args)
        a.operation=fn
        a.use_clamp=clip
        return a.outputs[0]

    def affine(self,x,a,b,clip=False):
        return self.calc('MULTIPLY_ADD',x,a,b,clip=clip)

    def vec(self,fn,*args):
        a=self.node('VectorMath',*args)
        a.operation=fn
        return a.outputs[0]

    def noise(self,pos,scale,detail=3,rough=.62,distort=.22):
        return self.node('TexNoise',Vector=pos,Scale=scale,Detail=detail,Roughness=rough,Distortion=distort).outputs['Fac']

    def emit(self,intensity,color=(.83,.92,1.,1.)):
        return self.node('Emission',color,intensity).outputs[0]

    def finish(self,shader,alpha=None):
        if alpha is not None:
            shader=self.node('MixShader',alpha,self.node('BsdfTransparent').outputs[0],shader).outputs[0]
        connect(self.nt,shader,self.out.inputs['Surface'])
        # Give generated node graphs a legible layout.
        depths={}
        def visit(n,d):
            if n in depths and d<=depths[n]: return
            depths[n]=d
            for p in n.inputs:
                for l in p.links: visit(l.from_node,d+1)
        visit(self.out,0)
        pos={}
        for n,d in depths.items():
            y=pos.get(d,0)
            n.location=(-235*d,-y)
            pos[d]=y+145+len(n.inputs)*26
        return self

    def advect(self,rate):
        return self.vec('ADD',self.param.outputs['Vector'],self.vec('SCALE',rate,None,None,self.clock))

    def water(self,spray=False):
        pos=self.advect((0,0,-12.0))
        n=self.noise(pos,.67,4,.62,.40)
        # Two-point Gauss quadrature of the high-frequency field over a
        # 1/48 s exposure. Longitudinal coordinates move at 12 units per s.
        shutter=.5*12./48./(3.**.5)
        f0=self.noise(self.vec('ADD',pos,(0,0,-shutter)),3.74,3,.65,.23)
        f1=self.noise(self.vec('ADD',pos,(0,0,shutter)),3.74,3,.65,.23)
        f=self.affine(self.calc('ADD',f0,f1),.5,0.)
        d=self.calc('ADD',self.affine(n,.68,0),self.affine(f,.32,0))
        pressure=self.noise(self.vec('MULTIPLY',pos,(1.2,.75,.54)),.28,3,.62,.32)
        aeri=self.affine(pressure,3.2,-.77,True)
        if spray:
            a=self.affine(d,5.8,-2.24,clip=True)
            a=self.calc('MULTIPLY',a,self.param.outputs['Alpha'])
            fac=self.node('LayerWeight').outputs['Facing']
            a=self.calc('MULTIPLY',a,self.affine(fac,-1.,1.,True))
            return self.finish(self.emit(self.affine(d,.63,.41)),a)
        base=self.affine(d,3.7,-1.22,True)
        # Shadow lower reaches and allow less dense side streams to darken.
        depth=self.affine(self.param.outputs['Alpha'],.67,.33)
        base=self.calc('MULTIPLY',base,depth)
        diffuse=self.node('BsdfDiffuse',(.27,.31,.37,1.),.62).outputs[0]
        # More sky light reaches the feeder and crest than the shaft.
        z=self.node('SeparateXYZ',self.geom.outputs['Position']).outputs[2]
        light=self.affine(z,.013,-.61,True)
        light=self.affine(light,.64,.8)
        energy=self.calc('MULTIPLY',self.affine(base,.86,.015),light)
        # Darker lines of water at the lip before the films fill with air.
        lip=self.affine(z,.14,-17.95,True)
        shade=self.calc('MULTIPLY',lip,self.affine(pressure,-5.04,2.48,True))
        energy=self.calc('MULTIPLY',energy,self.affine(shade,-.83,1.))
        shade=self.node('AddShader',self.emit(energy),diffuse).outputs[0]
        a=self.calc('MULTIPLY',self.affine(d,5.9,-2.24,True),self.param.outputs['Alpha'])
        fac=self.node('LayerWeight').outputs['Facing']
        a=self.calc('MULTIPLY',a,self.affine(fac,-1.47,1.37,True))
        a=self.calc('MULTIPLY',a,aeri)
        return self.finish(shade,a)

    def fog(self,wind,alpha=1.,boost=1.):
        # Approximate optical depth by the chord in the unit sphere. Transform
        # to local space so an elongated plume fades just like a round one.
        coord=self.node('TexCoord').outputs['Generated']
        radial=self.vec('NORMALIZE',self.vec('SUBTRACT',coord,(.5,.5,.5)))
        view=self.node('VectorTransform',self.geom.outputs['Incoming'])
        view.vector_type='VECTOR'
        view.convert_from='WORLD'
        view.convert_to='OBJECT'
        v=self.vec('NORMALIZE',view.outputs[0])
        dp=self.node('VectorMath',v,radial)
        dp.operation='DOT_PRODUCT'
        chord=self.calc('ABSOLUTE',dp.outputs['Value'])
        profile=self.calc('POWER',chord,6.4)
        pos=self.advect(wind)
        n=self.noise(pos,.085,5,.65,.4)
        f=self.noise(pos,.31,3,.63,.28)
        d=self.calc('ADD',self.affine(n,.79,0),self.affine(f,.21,0))
        a=self.affine(d,3.25,-1.19,True)
        a=self.calc('MULTIPLY',a,self.param.outputs['Alpha'])
        cap=self.affine(self.geom.outputs['Backfacing'],-1.65,1.65)
        a=self.calc('MULTIPLY',a,self.calc('MULTIPLY',profile,cap))
        return self.finish(self.emit(self.affine(d,.47*boost,.72*boost),((1.,.98,.92,1.) if boost>1.6 else (.89,.94,1.,1.))),self.affine(a,alpha,0,True))

    def drops(self):
        uv=self.param.outputs['Vector']
        r2=self.node('VectorMath',uv,uv)
        r2.operation='DOT_PRODUCT'
        envelope=self.affine(r2.outputs['Value'],-1.95,1.,True)
        softness=self.calc('POWER',envelope,1.4)
        return self.finish(self.emit(1.09),self.calc('MULTIPLY',softness,self.param.outputs['Alpha']))

    def surface(self):
        pos=self.advect((0,0,-3.8))
        n=self.noise(pos,.49,5,.67,.65)
        f=self.noise(pos,1.93,2,.69,.42)
        d=self.calc('ADD',self.affine(n,.53,0),self.affine(f,.47,0))
        a=self.calc('MULTIPLY',self.affine(d,5.1,-1.98,True),self.param.outputs['Alpha'])
        return self.finish(self.emit(self.affine(d,.86,.52)),a)

    def rapids(self):
        pos=self.advect((0,0,-12.))
        n=self.noise(pos,.67,4,.63,.49)
        f=self.noise(pos,3.2,3,.68,.41)
        # A shorter-lived wave train moves obliquely through the broad stream
        # pattern. Keep bubbles visible even at large streamline stretches.
        drift=self.vec('SCALE',(-6.42,-1.91,.81),None,None,self.clock)
        ripples=self.vec('ADD',self.geom.outputs['Position'],drift)
        grain=self.noise(ripples,1.79,3,.64,.46)
        crest=self.calc('ADD',self.affine(n,.66,0),self.affine(f,.34,0))
        crest=self.calc('ADD',self.affine(crest,.68,0),self.affine(grain,.32,0))
        masses=self.noise(self.vec('MULTIPLY',pos,(1.26,.62,.41)),.32,3,.62,.21)
        breakup=self.calc('ADD',self.affine(crest,.62,0.),self.affine(masses,.38,0.))
        shelter=self.node('Attribute')
        shelter.attribute_name='shelter'
        breakup=self.calc('ADD',breakup,self.affine(shelter.outputs['Fac'],-.132,.005))
        border=self.node('Attribute')
        border.attribute_name='wetEdge'
        bow=self.node('Attribute')
        bow.attribute_name='bow'
        breakup=self.calc('ADD',breakup,self.affine(border.outputs['Fac'],-.189,0.))
        breakup=self.calc('ADD',breakup,self.affine(bow.outputs['Fac'],.082,0.))
        foam=self.affine(breakup,6.3,-2.456,True)
        # Fine, short streaks detached from the foam skirt circulate inside
        # the slower lee. The sharpest half of each front remains aerated.
        fine=self.noise(self.vec('MULTIPLY',pos,(1.65,.71,.39)),3.6,3,.64,.26)
        traces=self.calc('ADD',self.affine(fine,.61,0),self.affine(f,.39,0))
        traces=self.affine(traces,5.35,-2.79,True)
        foam=self.calc('MAXIMUM',foam,self.affine(traces,.84,.015))
        bank=self.node('Attribute')
        bank.attribute_name='pocket'
        pocket=bank.outputs['Fac']
        dark=self.calc('MULTIPLY',pocket,self.affine(masses,-2.61,2.22,True))
        quiet=self.affine(dark,-.942,1.)
        foam=self.calc('MULTIPLY',foam,quiet)
        light=self.affine(crest,3.63,-1.02,True)
        water=self.node('BsdfPrincipled')
        tint=self.node('MixRGB',self.affine(masses,3.31,-1.26,True),
                       (.038,.059,.062,1.),(.088,.159,.143,1.))
        water_tint=self.node('MixRGB',dark,tint.outputs[0],(.017,.031,.033,1.))
        self.nt.links.new(water_tint.outputs[0],water.inputs['Base Color'])
        water.inputs['Roughness'].default_value=.22
        water.inputs['IOR'].default_value=1.33
        height=self.calc('ADD',self.affine(crest,.83,0),self.affine(fine,.17,0))
        bump=self.node('Bump',Height=height,Distance=.081,Strength=.56).outputs[0]
        self.nt.links.new(bump,water.inputs['Normal'])
        diffuse=self.node('BsdfDiffuse',(.33,.37,.38,1.),.62,Normal=bump).outputs[0]
        ao=self.node('AmbientOcclusion',Distance=1.85)
        ao.samples=2
        occlusion=self.affine(ao.outputs['AO'],.85,.15)
        strength=self.calc('MULTIPLY',self.affine(light,.86,.02),occlusion)
        strength=self.calc('MULTIPLY',strength,self.affine(bow.outputs['Fac'],.70,1.))
        air=self.node('AddShader',self.emit(strength),diffuse).outputs[0]
        layer=self.node('MixShader',foam,water.outputs[0],air).outputs[0]
        return self.finish(layer,self.param.outputs['Alpha'])

    def trail(self):
        pos=self.advect((0.,0.,-7.3))
        w=self.vec('MULTIPLY',pos,(1.18,1.18,.71))
        n=self.noise(w,.096,5,.65,.37)
        f=self.noise(w,.37,3,.66,.36)
        d=self.calc('ADD',self.affine(n,.82,0.),self.affine(f,.18,0.))
        a=self.affine(d,4.1,-1.61,True)
        dp=self.node('VectorMath',self.geom.outputs['Incoming'],self.geom.outputs['Normal'])
        dp.operation='DOT_PRODUCT'
        chord=self.calc('MAXIMUM',dp.outputs['Value'],0.)
        profile=self.calc('POWER',chord,3.3)
        a=self.calc('MULTIPLY',a,profile)
        a=self.calc('MULTIPLY',a,self.param.outputs['Alpha'])
        return self.finish(self.emit(self.affine(d,.56,.38)),a)

    def billows(self,brightness=1.):
        pos=self.advect((.19,-.07,-.83))
        n=self.noise(pos,.68,4,.64,.37)
        f=self.noise(pos,2.41,3,.60,.41)
        d=self.calc('ADD',self.affine(n,.79,0),self.affine(f,.21,0))
        a=self.affine(d,3.41,-1.24,True)
        dp=self.node('VectorMath',self.geom.outputs['Incoming'],self.geom.outputs['Normal'])
        dp.operation='DOT_PRODUCT'
        chord=self.calc('MAXIMUM',dp.outputs['Value'],0.)
        profile=self.calc('POWER',chord,3.6)
        cap=self.affine(self.geom.outputs['Backfacing'],-1.,1.)
        a=self.calc('MULTIPLY',a,self.calc('MULTIPLY',profile,cap))
        a=self.calc('MULTIPLY',a,self.param.outputs['Alpha'])
        return self.finish(self.emit(self.affine(d,.52*brightness,.4*brightness)),a)

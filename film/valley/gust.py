"""Small canopy deflections advected northeast. All animations survive .blend reload."""
from math import pi
import numpy as np
from .stone import fb
from .terrain import smooth

def stem(node,link,attribute,r,target,data):
    """Rotate the stem about its foot, in wind-aligned local coordinates."""
    x,y,z,kind,a,width,height=data.T
    reach=smooth((1040-np.hypot(x-15,y-180))/560)
    grace=np.where(kind>8,.72,1.)*(.59+.41*smooth((height-.13)/.45))
    strength=.0086*reach*grace
    along=.87*x+.49*y
    drift=fb(x/22,y/27,True)+.78*fb((x+z*.7)/8,y/8)
    phase=-2*pi*.27*(along-2.2*drift)/3+.19*np.sin(a*3.8)
    phase2=-2*pi*.714*(along-2.2*drift)/3+np.sin(a)*1.14+z*.061
    local=a-np.arctan2(.49,.87)
    axis=np.column_stack([np.sin(local),np.cos(local),np.zeros_like(a)])
    attribute('WindAxis','FLOAT_VECTOR',(axis*strength[:,None]).astype('f'))
    attribute('WindTimes','FLOAT_VECTOR',np.column_stack([phase%(2*pi),phase2%(2*pi),np.zeros_like(a)]).astype('f'))
    def field(name,x,y):
        obj=node('GeometryNodeInputNamedAttribute',x,y)
        obj.data_type='FLOAT_VECTOR'
        obj.inputs['Name'].default_value=name
        return obj.outputs[0]
    def op(name,u,v,x,y):
        n=node('ShaderNodeMath',x,y);n.operation=name
        link(u,n.inputs[0])
        if isinstance(v,float):n.inputs[1].default_value=v
        elif v is not None:link(v,n.inputs[1])
        return n.outputs[0]
    phase=field('WindTimes',-1540,-874)
    clocks=node('ShaderNodeSeparateXYZ',-1330,-872)
    link(phase,clocks.inputs[0])
    tick=node('GeometryNodeInputSceneTime',-1550,-658)
    primary,flutter=[op('SINE',op('ADD',op('MULTIPLY',tick.outputs[0],2*pi*freq,-1320,h),clocks.outputs[i],-1130,h),None,-946,h) for i,(freq,h) in enumerate([(.27,-531),(.714,-712)])]
    flutter=op('MULTIPLY',flutter,.29,-766,-722)
    value=op('ADD',primary,flutter,-579,-594)
    tilt=node('ShaderNodeVectorMath',-351,-710);tilt.operation='SCALE'
    link(field('WindAxis',-564,-804),tilt.inputs[0])
    link(value,tilt.inputs['Scale'])
    total=node('ShaderNodeVectorMath',-73,-553);total.operation='ADD'
    link(r,total.inputs[0]);link(tilt.outputs[0],total.inputs[1]);link(total.outputs[0],target)

def flex(ob,index):
    """Additional motion only at the ends of branchlets and crowns."""
    pos=np.empty(len(ob.data.vertices)*3,np.float32)
    ob.data.vertices.foreach_get('co',pos)
    verts=pos.reshape(-1,3)
    x,y,z=verts.T
    branch=smooth((np.hypot(x,y)-.53)/1.8)*smooth((z-1.2)/3.4)
    angle=np.arctan2(y,x)+.16*z
    phase=index*1.42
    amp=(.048 if index<9 else .026)*branch
    direction=np.column_stack([np.cos(angle)*amp,np.sin(angle)*amp,.47*amp])
    ob.shape_key_add(name='Rest pose',from_mix=False)
    for offset,fn in ((0,np.sin),(.5*pi,np.cos)):
        flex=ob.shape_key_add(name='Branch tips',from_mix=False)
        flex.slider_min=-1
        pts=verts+direction*fn(angle*1.3-.415*z)[:,None]
        flex.data.foreach_set('co',pts.astype('f').ravel())
        for frame in range(0,1213,3):
            flex.value=np.cos(2*pi*frame*.697/24+phase-offset)
            flex.keyframe_insert('value',frame=frame)
    action=ob.data.shape_keys.animation_data.action
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for key in fc.keyframe_points:key.interpolation='LINEAR'

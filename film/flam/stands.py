"""Lightweight geometry instancing for the gardens, roadside and riverbanks."""
from .common import *

def batch(name,data,positions,which=None,size=1.,angle=0.,lean=None):
    """Set point rotations in ZYX (angles supplied as XYZ radians). Order stable."""
    pts=np.asarray(positions,dtype='f')
    if not len(pts):return None
    if pts.shape[1]!=3:raise ValueError(name)
    lib=bpy.data.collections.new(name+' • variants')
    for i,a in enumerate(data):
        o=bpy.data.objects.new(f'{name} • {i:03}',a)
        lib.objects.link(o)
    me=mesh(name,pts,[],smooth=False)
    n=len(pts)
    if which is None:which=np.zeros(n,'i')
    which=np.asarray(which,'i')
    me.attributes.new('variant','INT','POINT').data.foreach_set('value',which.ravel())
    sc=np.asarray(size,'f')
    if sc.ndim==1:sc=sc[:,None]
    attr(me,'dimensions',np.broadcast_to(sc,(n,3)),'FLOAT_VECTOR')
    rot=np.zeros((n,3),'f')
    rot[:,2]=angle
    if lean is not None:rot[:,:2]=lean
    attr(me,'rotation',rot,'FLOAT_VECTOR')
    ob=obj(name,me)
    gn=bpy.data.node_groups.new(name+' • grouped plants','GeometryNodeTree')
    for direction in ['INPUT','OUTPUT']:
        gn.interface.new_socket(name='Geometry',in_out=direction,socket_type='NodeSocketGeometry')
    def new(typ,x,y):
        a=gn.nodes.new(typ);a.location=x,y
        return a
    src=new('NodeGroupInput',-422,229)
    result=new('NodeGroupOutput',306,206)
    libnode=new('GeometryNodeCollectionInfo',-425,60)
    libnode.inputs['Collection'].default_value=lib
    libnode.inputs['Separate Children'].default_value=True
    libnode.inputs['Reset Children'].default_value=True
    grow=new('GeometryNodeInstanceOnPoints',50,200)
    grow.inputs['Pick Instance'].default_value=True
    link=gn.links.new
    link(src.outputs[0],grow.inputs['Points']);link(libnode.outputs[0],grow.inputs['Instance'])
    for i,(var,slot) in enumerate([('variant','Instance Index'),('dimensions','Scale'),('rotation','Rotation')]):
        read=new('GeometryNodeInputNamedAttribute',-434,-247-i*186)
        read.data_type='INT' if not i else 'FLOAT_VECTOR'
        read.inputs['Name'].default_value=var
        link(read.outputs[0],grow.inputs[slot])
    link(grow.outputs[0],result.inputs[0])
    ob.modifiers.new(name+' • instances','NODES').node_group=gn
    return ob

def nrm(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-5)
def triad(x):
    u=nrm(np.cross(x,[.038,.004,1.]))
    return u,nrm(np.cross(x,u))
def polar(t):return np.column_stack((np.cos(t),np.sin(t),np.zeros_like(t)))
def scatter(rng,pos,amp,aspect=1):
    return pos+rng.normal(size=np.shape(pos))*np.asarray(amp)*np.asarray(aspect)
def sat(v):return np.clip(v,0.,1.)
def variation(x,y):
    return .33*np.sin(x*.21+y*.37)+.165*np.cos(x*.713-y*.51)+.213*np.sin(.114*x-y*.18+np.sin(y*.161+x*.234)*1.6)+.127*np.sin(x*.6+y*.38)+.22*np.sin(.059*y+.1*x)

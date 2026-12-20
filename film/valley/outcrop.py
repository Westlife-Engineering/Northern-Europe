"""Local angular outcrops and heather on the talus. Geometry follows the slope aspect."""
import numpy as np
from . import terrain as t
from .stone import fb
from .blend import mesh

def samples(quality,xyz,faces):
    # Centre on actual displaced triangles, so no slabs float off the cliff.
    rng=np.random.default_rng(7381)
    a,b,c=xyz[faces[:,0]],xyz[faces[:,1]],xyz[faces[:,2]]
    cent=(a+b+c)/3
    normal=np.cross(b-a,c-a)
    area=np.linalg.norm(normal,axis=1)
    normal/=np.maximum(area,1.e-6)[:,None]
    x,y,z=cent.T
    n=normal[:,2]
    strata=z-.21*y+.06*x
    cluster=fb((x+.46*y)/28,strata/8)+.62*fb(x/27,y/16)
    shelf=(x+416)**2/39**2+(y-171)**2/28**2<1
    stream=((x+556)**2/55**2+(y-225)**2/35**2<1)
    wet=(abs(t.flow(x,y))<18)&(x>-633)&(x<-460)
    rare=(n<.4)&(n>-.15)&(cluster>.37)
    chance=np.where(shelf,.063,np.where(stream,.064,.007))
    south=(x>100)&(x<286)&(y<-340)&(y>-615)&(z>35.14)&(z<69)&(n>.03)&(n<.72)
    chance=np.where(south,.163,chance)
    good=(((rare|shelf|stream)&(z>86))|south)&~wet
    good&=rng.random(len(faces))<np.clip(chance*area/8,0,.32)
    x,y,z,n,shelf,stream=[a[good] for a in [x,y,z,n,shelf,stream]]
    aspect=np.arctan2(normal[good,1],normal[good,0])
    k=len(x)
    size=np.clip(rng.lognormal(.45,.56,k),.44,3.55)
    size*=np.where(shelf,.51,np.where(stream,.49,.69))
    return np.column_stack([x,y,z,aspect,size,n,shelf,stream])
def build(quality,mat,xyz,faces):
    from . import stone
    rng=np.random.default_rng(621)
    raw=samples(quality,xyz,faces)
    x,y,z,aspect,size,n,shelf,stream=raw.T
    count=len(x)
    if not count:return None
    # Folded, tapered face plates. The long edge is subhorizontal; the short edge
    # steps against slope, with a second joint family dipping diagonally.
    w=size*rng.uniform(1.56,3.21,count)
    depth=size*rng.uniform(.46,.97,count)
    h=size*rng.uniform(.31,.89,count)
    h*=1-.75*shelf
    w*=1-.45*shelf
    depth*=1-.47*shelf
    roll=rng.normal(.03,.12,count)+.27*fb(x/30,y/24)
    aspect+=rng.normal(0,.20,count)
    x-=depth*.38*np.cos(aspect)
    y-=depth*.38*np.sin(aspect)
    sides=7
    a=np.arange(sides)[None,:]*(2*np.pi/sides)+rng.uniform(-.21,.21,(count,sides))
    rings=np.array([[-1,.64],[-.65,.95],[.78,.9],[1,.59]])
    d=np.sign(np.cos(a))*abs(np.cos(a))**.68
    b=np.sign(np.sin(a))*abs(np.sin(a))**.64
    leans=rng.uniform(-.24,.19,(count,1))
    xx=[];yy=[];zz=[]
    for t0,r in rings:
        scale=rng.uniform(.82,1.18,(count,sides))
        u=depth[:,None]*(r*d*scale+t0*leans)
        v=w[:,None]*r*b*scale
        yy.append(y[:,None]+np.sin(aspect[:,None])*u+np.cos(aspect[:,None])*v)
        xx.append(x[:,None]+np.cos(aspect[:,None])*u-np.sin(aspect[:,None])*v)
        zz.append(z[:,None]+h[:,None]*(t0+rng.normal(0,.046,(count,sides)))+roll[:,None]*v-depth[:,None]*n[:,None]*.31)
    xyz=np.stack([np.stack(q,axis=1) for q in [xx,yy,zz]],axis=3)
    base=np.arange(count,dtype=np.int32)[:,None,None]*sides*4
    i,j=np.meshgrid(np.arange(sides),np.arange(3))
    a=base+sides*j+i
    b=base+sides*j+(i+1)%sides
    faces=np.stack([a,b,b+sides,a,b+sides,a+sides],axis=3).reshape(-1,3)
    i=np.arange(1,sides-1)
    caps=np.stack([i*0,i+1,i],axis=1)
    f=base+caps[None,:,:]
    faces=np.concatenate([faces,f.reshape(-1,3),(f[:,:,::-1]+3*sides).reshape(-1,3)])
    color=rng.uniform(.67,1.33,count)[:,None]*np.array([.143,.142,.133])
    color+=rng.uniform(.0,.026,(count,1))*np.array([1,.45,.26])
    color+=shelf[:,None]*np.array([.024,-.006,-.033])
    # Lichen is confined to upward faces.
    lichen=np.clip(.55+fb(x/11,y/11),0,1)
    c=np.tile(color[:,None,None,:],(1,4,sides,1))
    c*=rng.uniform(.78,1.16,(count,4,sides,1))
    c[:,3]*=1-lichen[:,None,None]*np.array([.16,.03,.52])
    c[:,0]*=.48
    # Use a mix of smoothed and broken surface normals.
    ob=mesh('Flåmsdalen • rock ledges',xyz.reshape(-1,3),faces,mat,c.reshape(-1,3),smooth=False)
    ob.data.attributes.new('Bare','FLOAT','POINT').data.foreach_set('value',np.ones(len(ob.data.vertices),'f'))
    print('Flåmsdalen outcrops',count,flush=True)
    return ob

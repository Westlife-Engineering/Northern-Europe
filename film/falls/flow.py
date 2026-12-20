"""Travel-time meshes, ballistic droplets, foam and suspended aerosol."""
import numpy as np
import bpy
from .shaders import Shader

_jobs=[]
_materials={}
_group=None
Z=np.array([0.,0.,1.])
PI=np.pi

def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),.0001)

def smooth(u):
    x=np.clip(u,0,1)
    return x*x*(3-2*x)

def grid(n,m):
    i=np.arange((n-1)*m,dtype='i')
    j=(i//m)*m+(i+1)%m
    return np.stack([i,j,j+m,i+m],1)

def mesh(name,co,faces,rgba,material):
    me=bpy.data.meshes.new(name)
    obj=bpy.data.objects.new(name,me)
    _group.objects.link(obj)
    me.vertices.add(co.size//3)
    me.vertices.foreach_set('co',np.asarray(co,dtype='f').ravel())
    nf,nv=faces.shape
    me.loops.add(nf*nv)
    me.polygons.add(nf)
    me.polygons.foreach_set('loop_start',np.arange(nf,dtype='i')*nv)
    me.loops.foreach_set('vertex_index',np.asarray(faces,dtype='i').ravel())
    me.polygons.foreach_set('use_smooth',np.ones(nf,dtype=bool))
    me.update()
    if material=='wetrock':
        me.materials.append(bpy.data.objects['blocks'].data.materials[0])
    else:
        me.materials.append(_materials[material].mat)
    col=me.attributes.new('hydro','FLOAT_COLOR','POINT')
    col.data.foreach_set('color',np.asarray(rgba,dtype='f').ravel())
    if material=='wetrock': return me
    obj.visible_shadow=material=='water'
    obj.visible_diffuse=False
    obj.visible_glossy=material=='water'
    obj.visible_transmission=False
    obj.visible_volume_scatter=False
    return me

def anim(name,co,faces,rgba,material,fn):
    me=mesh(name,co,faces,rgba,material)
    def move(t):
        arr=fn(t)
        me.vertices.foreach_set('co',np.asarray(arr,dtype='f').ravel())
        me.update()
    _jobs.append(move)
    return me

def curve(points,n,weights=None):
    """Monotone Hermite interpolation, with independent travel times per segment."""
    p=np.array(points,dtype=float)
    d=np.linalg.norm(np.diff(p,axis=0),axis=1)
    t=np.r_[0,np.cumsum(d if weights is None else weights)]
    clock=np.linspace(0,t[-1],n)
    u=np.interp(clock,t,np.arange(len(t)))
    i=np.minimum(u.astype(int),len(t)-2)
    v=(u-i)[:,None]
    a=p[i]; b=p[i+1]
    # Coordinate-wise monotone cubic Hermite slopes. Preserve wet contact at
    # ledges when a free-falling stream enters a nearly horizontal channel.
    speed=np.diff(p,axis=0)/np.diff(t)[:,None]
    tang=np.zeros_like(p)
    tang[0],tang[-1]=speed[0],speed[-1]
    left,right=speed[:-1],speed[1:]
    np.divide(2*left*right,left+right,out=tang[1:-1],where=(left*right>0))
    dt=(t[i+1]-t[i])[:,None]
    xyz=a+(b-a)*smooth(v)+v*(1-v)*dt*((1-v)*tang[i]-v*tang[i+1])
    return xyz,clock,u

def frames(co,axis):
    tangent=unit(np.gradient(co,axis=0))
    normal=unit(np.cross(tangent,axis))
    side=unit(np.cross(normal,tangent))
    return side,normal

def main_path(main,n):
    lip,pool=np.array(main['lip'],float),np.array(main['pool'],float)
    direction=unit(np.r_[main['direction'],0.])
    axis=np.cross(Z,direction)
    h=lip[2]-pool[2]
    v0=1.85
    g=9.81
    k=.034
    duration=5.4
    for _ in range(4):
        duration=(np.sqrt(v0*v0+2*g*(1-k*duration)*h)-v0)/(g*(1-k*duration))
    delta=pool-lip+h*Z
    launch=np.linalg.norm(delta)/duration*1.095
    t=np.linspace(0.,duration+.06,n)
    r=t/duration
    co=lip+delta*(r*(1+.095*(1-r)))[:,None]-(v0*t+.5*g*t*t*(1-k*t))[:,None]*Z
    co+=(direction-unit(delta))*((t*launch)*np.exp(-t/.72))[:,None]
    upstream=main.get('upstream',[lip-15*direction+2.3*Z,lip-6*direction+1.05*Z,lip])
    lead,clock,u=curve(upstream,int(n*.36))
    lead+=Z*(-1.5*(1-smooth(u*2.1)))[:,None]
    travel=(clock-clock[-1])/launch*1.16
    return np.vstack((lead[:-1],co)),np.r_[travel[:-1],t],np.r_[travel[:-1],t]/duration,axis

def side_path(side,n):
    points=np.array(side['path'],float)
    speeds=np.array((7,20,20,9,9,13,20,22,14,13,12,14,18))
    d=np.linalg.norm(np.diff(points,axis=0),axis=1)
    pos,clock,u=curve(points,n,d/speeds)
    # Bank erosion, shelf ricochets and a thin spray thrown past each bend.
    pos[:,2]-=np.interp(u,np.arange(14),[1.6,1.,2.2,.53,.78,1.2,.5,1.,2.,2.,1.2,1.6,1.,0.])
    # Bring the skim down onto the inclined shelf, leaving the drops airborne.
    pos[:,2]-=np.interp(u,[0.,.35,.78,1.24,1.82,1.98,2.4,3.,3.3,3.69,4.,4.6,5.,6.,7.8,8.6,9.6,10.4,11.,12.,13.],
                          [.66,2.1,3.2,.44,.08,1.21,1.1,1.,.36,1.07,.96,.65,.44,.03,.25,.68,.74,.23,.57,.06,0.])
    # The exposed part fans towards the cliff face before the shelf turns west.
    fan=np.exp(-((u-1.68)/.196)**2)*smooth((2.-u)*4.4)
    pos[:,0]+=2.51*fan
    pos[:,1]+=1.06*fan
    # Shallow convex tongues accelerate over a succession of stone risers.
    pos[:,2]+=np.interp(u,[2.,2.32,2.93,3.18,3.26,3.46,3.54,3.69,3.78,3.98,4.11,4.38,4.85,5.09,5.37],
                          [0.,.32,.19,.37,-.05,.16,-.18,.08,-.08,.28,-.065,.23,.11,.16,0.])
    pos[:,1]+=np.interp(u,[2.,2.61,3.01,3.27,3.46,3.68,3.78,3.96,4.22,4.76,5.21],
                          [0.,-.42,.06,.47,.28,-.37,-.11,.38,.13,-.26,0.])
    # A steep first pitch, a partly screened middle and a flare at the shelf.
    pitch=np.exp(-((u-1.14)/.155)**2)*smooth((u-.52)/.53)
    notch=np.exp(-((u-1.37)/.128)**2)
    pos[:,0]+=1.29*pitch-.82*notch
    pos[:,1]+=-.97*pitch+1.08*notch
    pos[:,1]+=(.38*np.sin(4.*u)+.22*np.sin(11.3*u))*smooth(13.-u)
    # Between the two rock shelves the jet is in the air. Integrate a
    # constant horizontal speed and a 3.7 m/s downward launch. Fit flight
    # time to the measured heights, merging back into the lower runnel.
    at=lambda v:np.array([np.interp(v,u,q) for q in pos.T])
    takeoff,landing=at(4.96),at(8.02)
    drop=takeoff[2]-landing[2]
    gravity=9.81
    launch=3.7
    duration=(np.sqrt(launch**2+2.*gravity*drop)-launch)/gravity
    reach=landing[:2]-takeoff[:2]
    progress=np.clip((pos[:,:2]-takeoff[:2])@reach/(reach@reach),0.,1.)
    flight=progress*duration
    target=takeoff[None,:]+(landing-takeoff)[None,:]*progress[:,None]
    target[:,2]=takeoff[2]-launch*flight-.5*gravity*flight**2
    mask=smooth((u-4.96)/.31)*smooth((8.02-u)/.36)
    pos+=(target-pos)*mask[:,None]
    axis=unit(np.cross(Z,np.r_[side['direction'],0.]))
    # A thin feeder drops down the high fissure before the visible 218 m lip.
    # Follow the joint in the cliff and disappear under the short overhangs.
    above=points[0]+np.array([(24.,15.,34.),(22.,12.8,33.8),(21.5,11.6,32.4),
                              (20.6,11.2,30.8),(19.22,10.81,22.),(17.41,10.22,10.),
                              (13.89,6.66,3.1),(9.41,4.06,1.9),(5.,1.,.54),(0.,0.,-1.6)])
    above[-1]=pos[0]
    delta=np.linalg.norm(np.diff(above,axis=0),axis=1)
    lead,t,v=curve(above,163,delta/np.array([4.,5.,7.,13.,18.,16.,7.,5.7,6.6]))
    # Use the guide times only for placement. Kinetic energy increases as the
    # water falls, then dissipates as it hits rock and negotiates the shelf.
    path=np.vstack((lead[:-1],pos))
    phase=np.r_[(v[:-1]-9.)/9.,u]
    # Smooth over roughly a metre of channel before measuring the steps.
    arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    delta=arc[None,:]-arc[:,None]
    weight=np.exp(-.5*(delta/1.18)**2)*np.gradient(arc)[None,:]
    averaged=(weight@path)/weight.sum(1)[:,None]
    path+=(averaged-path)*smooth(np.minimum(arc,arc[-1]-arc)/4.)[:,None]
    step=np.diff(path,axis=0)
    loss=np.interp(phase,[-1.,-.87,-.72,-.48,-.39,-.31,-.27,-.09,.07,.68,.94,1.11,1.76,1.85,1.97,2.07,2.71,3.1,4.7,5.1,5.6,6.6,7.6,8.05,8.52,9.7,10.9,12.,13.],
                         [.07,.04,.016,.024,.052,.59,.2,.16,.08,.12,.052,.021,.018,.044,.16,.24,.23,.12,.078,.066,.026,.017,.024,.135,.093,.090,.101,.036,.022])
    lengths=np.linalg.norm(step,axis=1)
    attenuation=np.exp(-loss[:-1]*lengths)
    speed=np.empty(len(path))
    speed[0]=5.7
    for i,(gain,dz) in enumerate(zip(attenuation,step[:,2])):
        speed[i+1]=np.sqrt(max(3.5**2,(speed[i]**2-19.62*dz)*gain))
    times=np.r_[0.,np.cumsum(2.*lengths/(speed[:-1]+speed[1:]))]
    return path,times-times[len(lead)-1],phase,axis

def plume(name,path,w,h,offset,depth,amp,opacity,m,seed,spray=False):
    """Each stream has its own momentum, advected eddies and cross-section."""
    co,t,u,axis=path
    side,normal=frames(co,axis)
    n=len(co)
    theta=2*PI*np.arange(m)/m
    center=co+offset[:,None]*side+depth[:,None]*normal
    width=w[:,None]*np.cos(theta)
    thick=h[:,None]*np.sin(theta)
    shape=width[:,:,None]*side[:,None]+thick[:,:,None]*normal[:,None]
    base=center[:,None]+shape
    rgba=np.empty((n,m,4),'f')
    rgba[:,:,0]=width+seed*4.
    rgba[:,:,1]=thick+seed
    timing=1.+(.077 if spray else .018)*np.sin(seed*2.9)
    rgba[:,:,2]=t[:,None]*12*timing
    rgba[:,:,3]=opacity[:,None]
    rng=np.random.default_rng(seed)
    # Circular harmonics with decorrelated time domains following fluid age.
    parts=[]
    for freq,count,gain in [(1.2,2,.28),(2.35,3,.21),(4.75,6,.15),(9.25,10,.09),(14,14,.06)]:
        phase=rng.uniform(0,2*PI,3)
        parts.append(((np.cos(theta*count+phase[0])*gain)[None,:],
                      (np.sin(theta*(count+1)+phase[1])*gain)[None,:],
                      2*PI*freq*rng.uniform(.76,1.18),phase[2]))
    scale=amp[:,None,None]
    axis1=side[:,None,:]
    axis2=normal[:,None,:]
    radial=axis1*np.cos(theta)[None,:,None]+axis2*np.sin(theta)[None,:,None]
    def deform(sec):
        age=t*timing-sec
        disp=0.
        for a,b,f,p in parts:
            disp=disp+a*np.sin(age*f+p)[:,None]+b*np.sin(age*(f*.8)+p*.45)[:,None]
        lateral=.57*np.sin(age*4.15+seed)+.26*np.sin(age*9.7+seed*1.8)
        out=.42*np.sin(age*7.0-seed)+.26*np.sin(age*13.2+seed*2.9)
        return base+scale*(disp[:,:,None]*radial+lateral[:,None,None]*axis1+out[:,None,None]*axis2)
    anim(name,base,grid(n,m),rgba,'spray' if spray else 'water',deform)

def shelf_rocks(path):
    """Seat fragments of the local dark gneiss under the shallow falls."""
    from pathlib import Path
    src=Path('work/foss/blocks.npz')
    if bpy.data.objects.get('blocks') is None or not src.exists(): return
    with np.load(src) as data:
        verts,faces=data['co'],data['faces']
    # Reuse procedural rock shapes from this scene, adjusted for the side stream.
    span=np.bincount(faces.min(1),minlength=len(verts))-np.bincount(faces.max(1),minlength=len(verts))
    boundaries=np.r_[0,np.flatnonzero(np.cumsum(span)==0)+1]
    points,times,u,axis=path
    side,normal=frames(points,axis)
    rng=np.random.default_rng(540)
    # Path coordinate, bank offset, height above water, half length, half width.
    plan=[
        (2.24,-.98,.30,1.2,.6),(2.7,.61,.50,1.27,.91),(2.94,-.84,.36,1.12,.88),
        (3.1,.84,.18,.87,.46),(3.28,-.35,.54,.71,.37),(3.46,.13,.45,1.14,.52),
        (3.54,1.16,.25,1.18,.41),(3.78,-.78,.56,.85,.81),(3.94,.92,.21,1.01,.59),
        (4.15,-.20,.42,.66,.45),(4.54,.39,.23,.53,.25),(4.74,-.53,.21,.8,.35),
        (8.34,.85,.31,.85,.63),(8.85,.07,.38,.92,.24),(9.56,-.14,.55,.73,.42),
        (10.44,.15,.68,1.12,.50),(10.91,-.52,.42,.83,.42),(11.04,.78,.26,.68,.34)]
    for k in range(86):
        x=rng.uniform(2.45,4.91) if k<57 else rng.uniform(8.13,11.12)
        h=rng.uniform(.09,.43)
        plan.append((x,rng.choice([-1,1])*rng.uniform(.82,3.5),h,rng.uniform(.54,1.18),rng.uniform(.37,.81)))
    plan.extend([
        (-.31,-.62,.56,1.68,1.16),(-.26,.58,.47,1.35,.69),(-.241,-.42,.31,.85,.57),
        (-.19,-.28,.44,.81,.48),(-.16,-1.01,.63,1.04,.74),(-.09,.47,.55,1.26,.53),
        (.06,.78,.73,1.22,.92),(.21,-.14,.48,.73,.66),(.32,-.91,.68,1.33,.73),
        (.56,.58,.37,.95,.58),(.78,-.43,.48,.94,.63)])
    # Seat the stones in the actual fissure, including on near-vertical
    # faces where lowering a boulder in Z alone would leave it hanging.
    plan.extend([
        (2.25,-.39,.84,1.91,1.25),(2.63,1.,1.23,1.48,.91),
        (2.97,-1.18,.86,1.43,.88),(3.05,.59,.89,1.4,.63),
        (3.29,-.18,.85,1.48,.79),(3.52,.89,.84,1.42,1.06),
        (3.74,-.8,1.22,1.73,.94),(3.92,.67,.96,1.19,.74),
        (4.22,-.41,.78,.94,.68),(4.8,.74,.82,1.1,.68),
        (5.18,-.74,.89,1.5,1.33),(5.24,.92,.73,1.06,.77),
        (8.99,.46,.82,1.11,.82),(9.75,-1.48,.77,.89,.84),
        (10.71,-.74,.82,1.39,.93)])
    # Slabs of schist extend beyond the dark, wetted stone noses.
    plan.extend([
        (-.296,1.21,.36,1.76,.93),(-.245,-1.23,.31,1.66,.92),
        (-.218,-.62,.29,1.17,.57),(-.137,.51,.41,1.14,.92),
        (-.107,-.81,.29,.97,.61),(-.072,-.52,.47,1.54,.61),
        (.032,1.15,.34,1.64,.87),(.149,1.56,.41,1.45,.83),
        (.14,-.53,.27,1.16,.48),(.354,-1.44,.24,1.92,1.14),
        (.456,.33,.23,1.86,1.18),(.624,.79,.32,1.73,.56),
        (.76,-.57,.27,1.92,.84),(.95,.83,.42,1.31,.51),
        (2.78,1.34,.56,2.36,1.18),(2.94,-1.72,.74,1.47,.97),
        (3.11,.11,.86,1.41,.66),(3.6,-.12,.81,1.73,.95),
        (3.82,1.42,.68,2.34,1.51),(4.56,-1.51,.66,1.32,.83),
        (4.97,-.94,.41,1.67,.76),(5.11,.23,.33,1.33,.47),
        (8.02,.46,.93,1.62,.93),(8.09,-1.27,.87,1.53,1.04)])
    cliff=src.with_name('fault.npz')
    tree=None
    if cliff.exists():
        from mathutils.bvhtree import BVHTree
        with np.load(cliff) as f:
            xyz=f['co']
        rows,cols,_=xyz.shape
        xyz=xyz.reshape(-1,3)
        ok=(xyz[:,0]>33)&(xyz[:,0]<157)&(xyz[:,2]>21)&(xyz[:,1]<24)&(xyz[:,1]>-26)
        i=np.arange(rows*cols,dtype='i').reshape(rows,cols)[:-1,:-1].ravel()
        i=i[ok[i]&ok[i+1]&ok[i+cols]&ok[i+cols+1]]
        index=np.cumsum(ok)-1
        faces4=index[np.stack((i,i+1,i+1+cols,i+cols),1)]
        if len(i):
            tree=BVHTree.FromPolygons(xyz[ok].tolist(),faces4.tolist())
    result=[]
    indices=[]
    offset=0
    for x,y,h,l,w in plan:
        i=rng.integers(0,len(boundaries)-1)
        a,b=boundaries[i:i+2]
        q=verts[a:b].copy()
        tris=faces[(faces[:,0]>=a)&(faces[:,0]<b)]-a
        q-=q.mean(0)
        scale=np.maximum(.05,np.max(np.abs(q),0))
        idx=np.searchsorted(u,x)
        loc=points[idx]+side[idx]*y
        surface=tree.find_nearest(loc,4.5) if tree else None
        if surface and surface[0] is not None:
            foot,outside,_,gap=surface
            up=np.asarray(outside)
            if up@np.array([-.53,-.47,.81])<0.:up=-up
            along=unit(np.cross(side[idx],up))
            across=unit(np.cross(up,along))
            loc=np.asarray(foot)
            if x<1.5:
                l*=1.08
                w*=.94
                h*=.55
            height=h+min(.31,gap*.29)
            q*=np.array([l,w,.66*height+.22])/scale
            q[:,2]+=height-q[:,2].max()-(.284 if x<1.5 else .062)
            q[:,1]-=.19*q[:,0]
            q[:,2]+=.093*np.sin(q[:,0]*3.41+q[:,1]*1.65)*np.cos(q[:,1]*2.9)
            q[:,0]+=.17*np.sin(q[:,1]*1.47+q[:,2]*1.54)
            q=q@np.stack((along,across,up))
        else:
            q*=np.array([l,w,1.55])/scale
            q[:,2]+=h-q[:,2].max()
            q[:,1]-=.24*q[:,0]
        result.append(q+loc)
        indices.append(tris+offset)
        offset+=len(q)
    xyz=np.vstack(result)
    faces=np.vstack(indices)
    bed=mesh('Tysvikjo · broken bed',xyz,faces,np.zeros((offset,4),'f'),'wetrock')
    # Shade the exposed noses of the stones in the upper cleft. Keep the
    # material shared by the main lip and all lower shelf stones untouched.
    if bed.materials[0].use_nodes and bed.materials[0].node_tree:
        wet=bed.materials[0].copy()
        wet.name='Gneiss · permanently wet recess'
        tree=wet.node_tree
        outlet=next(node for node in tree.nodes if node.type=='OUTPUT_MATERIAL')
        source=outlet.inputs['Surface'].links[0].from_socket
        dim=tree.nodes.new('ShaderNodeBsdfDiffuse')
        dim.inputs['Color'].default_value=(.017,.016,.019,1.)
        dim.inputs['Roughness'].default_value=.77
        mix=tree.nodes.new('ShaderNodeMixShader')
        mix.inputs[0].default_value=.76
        tree.links.new(source,mix.inputs[1])
        tree.links.new(dim.outputs[0],mix.inputs[2])
        tree.links.new(mix.outputs[0],outlet.inputs['Surface'])
        mix.location=outlet.location
        dim.location=(mix.location.x-270,mix.location.y-310)
        outlet.location.x+=270
        bed.materials.append(wet)
        bed.polygons.foreach_set('material_index',(xyz[faces[:,0],2]>200.).astype('i'))

def streams(main,side):
    path=main_path(main,384)
    co,t,u,axis=path
    def profile(*values):
        return np.interp(u,[-1.,-.17,0,.16,.38,.66,1.],values)
    w=main['width']*.5*profile(1.1,1.11,1.03,.69,.55,.64,.79)
    h=profile(.62,.79,.76,1.20,1.89,2.22,2.64)
    amp=profile(.39,.48,.51,.66,.94,1.31,1.87)
    alpha=profile(.98,1.,1.,.95,.9,.78,.66)
    for i,(cx,dx,dw,dh) in enumerate(((-.70,-1.54,.34,.68),(-.04,.02,.435,.94),(.66,1.47,.358,.69))):
        delta=h*dx*smooth(u*4.2)
        breakup=1.-smooth(u*2.7)*(.17 if i==1 else .33)
        plume('Bjoreio · chute %d'%i,path,w*dw*breakup,h*dh,w*cx,delta,amp,alpha*(1. if i==1 else breakup*(1.-.52*smooth(u*3.6))),38,13+i)
    plume('Bjoreio · spindrift',path,w*1.12,h*1.81,w*.015,h*.22,amp*1.79,alpha*.15,50,41,True)
    # Thin outer strands split from rocks either side of the main cascade.
    for i,(cx,dx) in enumerate(((-1.17,.12),(.93,2.27),(-.48,1.04),(.49,-2.26))):
        widen=smooth(u*2.4)
        off=w*cx*(.78+.25*widen)
        thick=(.13+.21*widen)*h
        plume('Bjoreio · fringe %d'%i,path,thick*1.2,thick,off,h*dx*widen,
              amp*.67,alpha*(.14+.12*widen),14,67+i,True)
    spindrift(path,w,h,54000,18)
    billows(path,w,h,530,431)
    path2=side_path(side,650)
    shelf_rocks(path2)
    co,t,u,axis=path2
    def profile2(*values):
        return np.interp(u,np.arange(14),values)
    w=profile2(.76,.59,.98,.87,.50,.71,.45,.74,.91,.73,.55,.79,.63,.94)*side['width']*.5
    h=profile2(.32,.32,.42,.5,.27,.41,.37,.41,.57,.42,.36,.45,.51,.80)
    alpha=profile2(.55,.31,.29,.78,.56,.72,.61,.29,.35,.55,.32,.42,.38,.31)
    # The chute abrades the cliff, colliding with leads of resistant rock.
    variance=.51*np.cos(2.14*u+.9)+.19*np.sin(5.6*u+.21)+.18*np.sin(8.4*u-1.8)+.09*np.cos(13.*u)
    alpha*=1.+variance*.39
    w*=.90+.19*variance
    taper=np.interp(u,[-1,-.75,-.41,-.17,0,.76,1.53,1.89,2.2],
                       [.23,.21,.16,.34,.32,.31,.68,.85,1.])
    w*=taper
    h*=taper**.68
    alpha*=.70+.30*taper
    amp=h*1.61
    # Fan the upper race into a skim of separate rock-following films.
    spread=np.exp(-((u-1.62)/.29)**2)
    w+=.41*spread
    erosion=np.interp(u,[-1.,-.33,.13,1.02,1.36,1.64,1.84,2.05,2.63,3.16,4.,5.,6.,8.,10.,13.],
                       [.71,.71,.65,.58,.29,.33,.43,.72,.54,.61,.72,.75,.63,.59,.51,.64])
    shoulder=np.exp(-((u-1.78)/.133)**2)+.57*np.exp(-((u-1.97)/.23)**2)
    shelf=smooth((u-1.9)/.4)*smooth((5.1-u)/.46)
    erosion*=1.+.54*shoulder+.43*shelf
    w*=erosion
    h*=erosion
    amp*=erosion**.64
    alpha*=(1.-.15*spread)*np.interp(u,[-1.,.1,1.2,1.65,1.84,2.,3.,6.,12.],
                                    [1.,.95,.82,.81,.94,1.,.98,1.,.81])
    split=profile2(.13,.26,.31,.26,.45,.26,.23,.68,.59,.62,.93,1.31,.96,.82)
    # Flow splits at the large stones and merges under the last lip.
    islands=np.exp(-((u-3.45)/.12)**2)+np.exp(-((u-4.12)/.19)**2)
    islands+=np.exp(-((u-10.43)/.31)**2)
    split+=islands*.87
    alpha*=np.interp(u,[-1.,-.59,-.4,-.25,.1,.65,.91,1.07,1.31,1.54,1.68,1.88,2.26,3.,4.,8.,9.],
                        [.68,.89,.73,.45,.63,.42,.82,.91,.37,.54,.41,.96,1.17,1.11,1.19,1.,.87])
    alpha*=(1.+.52*shoulder+.16*shelf)
    alpha*=1.-.83*np.exp(-((u-1.45)/.149)**2)
    amp*=1.+.19*shoulder+.32*shelf
    split+=.25*shoulder+.31*np.sin(u*9.82)*shelf
    heel=smooth((u-8.1)/1.75)*smooth((13.4-u)/1.6)
    w*=1.+.66*heel
    split+=.19*heel
    amp*=1.+.35*heel
    cleft=np.interp(u,[-1.,-.70,-.52,-.30,-.20,-.11,.08,.33,.61,.88,1.07,1.20,1.32,1.44,1.52,1.63,1.76,1.95],
                        [.93,.87,.74,.81,.21,.42,.14,.51,.63,.89,.76,.52,.12,.28,.47,.32,.86,1.])
    alpha*=cleft
    w*=.41+.59*cleft
    h*=.61+.39*cleft
    # Breaks at the hidden source, at each glancing contact and after the lip.
    shadow=np.interp(u,[-1.,-.69,-.627,-.56,-.51,-.46,-.39,-.35,-.29,-.26,-.13,.27,.42,.87,1.16,1.33,1.43,1.61,1.74],
                       [.03,.08,.58,.80,.73,.49,.79,.85,.42,.22,.89,.87,.52,1.2,1.1,.8,.61,1.05,1.])
    shelf_contact=smooth((u+.26)/.11)*smooth((.58-u)/.46)
    split+=.61*shelf_contact
    w*=1.+.29*shelf_contact
    amp*=1.+.51*shelf_contact
    alpha*=shadow*(1.+.21*shelf_contact)
    upper=smooth((u+.73)/.13)*smooth((-.28-u)/.12)
    # Accumulated spray sheds a subsidiary thread during each long free fall.
    split+=upper*(1.41+.56*np.sin(26.*u))
    amp*=1.+.56*upper
    ledge=smooth((u-1.84)/.21)*smooth((5.34-u)/.39)
    split+=.38*ledge
    w*=1.-.083*ledge
    amp*=1.+.16*ledge
    alpha*=1.-.084*ledge
    jet=smooth((u-1.53)/.21)*smooth((2.08-u)/.18)
    # Preserve one sturdy thread with a faint, irregular companion through
    # the long pitch. The fine branch is briefly lost in shadow.
    split-=.32*jet
    # The two overflows stretch apart after passing different edges of
    # the stone, then meet again when the main one strikes the lower shelf.
    arch=smooth((u-4.94)/.76)*smooth((8.12-u)/1.36)
    alpha*=1.+.087*arch
    split+=.32*arch
    amp*=1.+.18*arch
    for i,c in enumerate((-.63,.46)):
        relative=(.64+i*.28)*(1.+(.31 if i else -.49)*jet)
        fringe=jet*(.19*np.sin(32.*u)+.12*np.cos(48.*u))
        plume('Tysvikjo · race %d'%i,path2,w*(.51+i*.13+(.076 if i else -.11)*jet),h,
              w*c*(.81+split+fringe),h*(.38-i*.55)+arch*(.23 if i else -.63),amp,alpha*relative,20,i+35)
    offset=profile2(.02,.53,4.6,2.9,.61,.24,.1,1.6,1.,2.1,2.8,2.7,1.4,.65)
    offset*=smooth((u-1.58)/.54)
    offset+=1.14*np.exp(-((u-1.92)/.12)**2)+.25*variance
    split_alpha=smooth((u-1.69)/.22)*(.32+.17*np.sin(u*11.3)+.08*np.sin(u*6.2))
    offset*=.83+.3*np.sin(u*2.4)+.14*np.sin(u*8.3)
    split_alpha+=.17*ledge
    plume('Tysvikjo · rock runnel',path2,w*.41,h*.64,-offset,-h*.32,amp*.68,alpha*split_alpha,14,74)
    plume('Tysvikjo · carrier spray',path2,w*.61,h*.56,-offset*.40,-h*.52,
          amp*.85,alpha*spread*.58*smooth((u-1.62)*4.6),16,83,True)
    plume('Tysvikjo · veil',path2,w*1.36,h*1.47,w*.03,h*.34,amp*1.26,alpha*.24,24,57,True)
    # A thinner branch breaks to the near side on the final run of ledges.
    plume('Tysvikjo · spill',path2,w*.49,h*.59,(.72+2.56*heel)*w,h*.21,
          amp*.94,alpha*heel*.79,16,92)
    trace=arch*(.48+.17*np.cos(3.8*u))+.65*heel
    plume('Tysvikjo · stone edge',path2,w*.36,h*.47,-w*(.88+1.28*heel),
          -.35*h-.94*arch,.87*amp,alpha*trace,14,98)
    spindrift(path2,w,h,15000,41)
    billows(path2,w,h,334,164,True)

def spindrift(path,w,h,count,seed):
    co,t,u,axis=path
    rng=np.random.default_rng(seed)
    first=t[0]; last=t[-1]
    side,normal=frames(co,axis)
    tangent=unit(np.gradient(co,axis=0))
    rate=np.linalg.norm(np.gradient(co,t,axis=0),axis=1)
    # Droplets are clustered at emission and fan out as air drag tears
    # ligaments off the sides. Advance in the same clock as the water mesh.
    clusters=count//8
    start=np.repeat(rng.random(clusters),8)+rng.normal(0,.004,count)
    az=np.repeat(rng.uniform(0,PI*2,clusters),8)+rng.normal(0,.09,count)
    lean=rng.normal(0,.13,count)
    spread=np.repeat(rng.uniform(.05,.88,clusters)**2,8)+rng.normal(0,.105,count)
    radius=.47 if seed==41 else 1.
    sz=radius*(.017+.091*rng.random(count)**3.)
    timing=1.-np.clip(spread*.24,0,.29)+rng.normal(0,.011,count)
    q=np.zeros((count,4,4),'f')
    q[:,:,:2]=((1.,0.),(0.,1.),(-1.,0.),(0.,-1.))
    q[:,:,3]=rng.uniform(.19,.49,(count,1))
    def move(sec):
        tau=((start+timing*sec/(last-first))%1.)*(last-first)+first
        ix=np.interp(tau,t,np.arange(len(t)))
        j=np.minimum(ix.astype('i'),len(t)-2)
        k=ix-j
        def lerp(q):
            s=k[:,None] if q.ndim==2 else k
            return q[j]+(q[j+1]-q[j])*s
        age=np.clip(tau/last,0,1)
        thick=lerp(h)
        a=az+lean*age
        wide=lerp(w)*(1.+spread*(.35+age))+.28*thick*np.sin(tau*4.5-sec*3.)
        depth=thick*(1.25+spread*2.6)
        right,up=lerp(side),lerp(normal)
        xyz=lerp(co)+right*(wide*np.cos(a))[:,None]+up*(depth*np.sin(a))[:,None]
        along=lerp(tangent)*(lerp(rate)*(1/75.+sz*.036))[:,None]
        ortho=(right*np.sin(a)[:,None]+up*np.cos(a)[:,None])*(sz*smooth((tau-first)*2))[:,None]
        if seed==18:
            # The first metre throws a fine veil. Large torn drops appear
            # later, when the shaft picks up speed below the crest.
            exposure=(.48+.52*smooth((lerp(u)-.04)/.36))[:,None]
            ortho*=exposure
            along*=.47+.53*exposure
        if seed==41:
            exposure=np.interp(lerp(u),[-1.,-.65,-.41,-.28,-.03,.34,.76,.95,1.14,1.32,1.42,1.54,1.63,1.8,2.],
                               [.6,.53,.62,.25,.08,.36,.54,.71,.53,.22,.15,.58,.36,.91,1.])[:,None]
            ortho*=exposure
            along*=.38+.62*exposure
        return np.stack([xyz+ortho,xyz+along,xyz-ortho,xyz-along],1)
    anim('Torn ligaments · %s'%seed,move(0),np.arange(count*4).reshape(-1,4),q,'drops',move)

def billows(path,w,h,count,seed,minor=False):
    """Low-density parcels stripped off both flanks by entrained air."""
    co,t,u,axis=path
    rng=np.random.default_rng(seed)
    sides,normals=frames(co,axis)
    tangents=unit(np.gradient(co,axis=0))
    n,m=9,12
    lat=np.linspace(-.499*PI,.499*PI,n)[:,None]
    az=np.linspace(0,2*PI,m,endpoint=False)[None,:]
    sphere=np.stack([np.cos(lat)*np.cos(az),np.cos(lat)*np.sin(az),np.sin(lat)*np.ones_like(az)],2)
    span=t[-1]
    phase=rng.random(count)
    lean=rng.normal(0,.48,count)
    theta=rng.integers(0,2,count)*PI+rng.normal(0,.57,count)
    offset=rng.uniform(.62,1.46,count)
    momentum=rng.uniform(.63,.95,count)
    size=rng.uniform(.38,1.27,count)
    shape=rng.uniform(1.06,1.96,count)
    strength=rng.uniform(.22,.59,count)
    tex=np.empty((count,n,m,4),'f')
    tex[:,:,:,:3]=sphere[None,:,:,:]*(2.4 if minor else 3.7)+rng.uniform(0.,42.,(count,1,1,3))
    faces=(grid(n,m)[None,:,:]+np.arange(count)[:,None,None]*n*m).reshape(-1,4)
    def evaluate(sec):
        life=(phase+sec*momentum/span)%1.
        tau=life*span
        ix=np.interp(tau,t,np.arange(len(t)))
        j=np.minimum(ix.astype('i'),len(t)-2)
        def value(q):
            s=(ix-j)[:,None] if q.ndim==2 else ix-j
            return q[j]+(q[j+1]-q[j])*s
        side=value(sides)
        normal=value(normals)
        along=value(tangents)
        w1,h1=value(w),value(h)
        a=theta+lean*life
        if minor:
            f=value(u)
            exposure=np.interp(f,np.arange(14),[.15,.75,1.,.95,.45,.7,.95,1.,.88,.94,.65,1.,1.,1.])
            rad=(.27+1.54*h1)*size
            alpha=.84*exposure*np.interp(f,[-1.,-.1,.19,.47,.9,1.2,1.43,1.6,1.79,2.],
                                          [.61,.16,.23,.44,.62,.42,.16,.29,.81,1.])
        else:
            rad=(.99+3.86*life)*size
            # As the plume strikes the pool its airborne fringe mixes into
            # the outward spray. Avoid stacking both aerosol populations.
            alpha=(.51+.38*smooth(life*2.))*(1.-.83*smooth((life-.89)/.085))
            rad*=1.-.24*smooth((life-.91)/.085)
        arm=offset*(1.+.22*np.sin(tau*4.+lean))+lean*.12
        center=(value(co)+side*(w1*np.cos(a)*arm)[:,None]
                +normal*(h1*np.sin(a)*1.97+lean*rad)[:,None])
        gain=smooth(life/.18)*smooth((1.-life)/.04)
        rad*=.23+.77*gain
        tex[:,:,:,3]=(gain*alpha*strength)[:,None,None]
        basis=np.stack((side,normal,along*shape[:,None]),1)
        local=(sphere.reshape(1,-1,3)@basis)*rad[:,None,None]
        return center[:,None,:]+local
    me=mesh('Aerated wisps · %d'%seed,evaluate(0.),faces,tex,'billows')
    col=me.attributes['hydro']
    def move(sec):
        xyz=evaluate(sec)
        me.vertices.foreach_set('co',np.asarray(xyz,dtype='f').ravel())
        col.data.foreach_set('color',tex.ravel())
        me.update()
    _jobs.append(move)

def upstream_wakes(co,src,dirxy):
    """Distort streamlines around boulders, raise hydraulic jumps and seed spray."""
    flow=unit(np.asarray(dirxy))
    across=np.array([-flow[1],flow[0]])
    psi=np.zeros(co.shape[:2])
    phi=np.zeros_like(psi)
    head=np.zeros_like(psi)
    if not src.exists(): return psi,phi,head
    with np.load(src) as data:
        verts,faces=data['co'],data['faces']
    # The bank mesh concatenates pieces with disjoint vertex ranges.
    span=np.bincount(faces.min(1),minlength=len(verts))-np.bincount(faces.max(1),minlength=len(verts))
    breaks=np.flatnonzero(np.cumsum(span)==0)+1
    rng=np.random.default_rng(310)
    origins=[]
    for rock in np.split(verts,breaks[:-1]):
        center=rock.mean(0)
        if center[2]<100: continue
        radius=np.clip(np.ptp(rock[:,:2]@across)*.435,.7,2.9)
        extent=np.clip(np.ptp(rock[:,:2]@flow)*.45,.9,3.5)
        delta=co[:,:,:2]-center[:2]
        down=delta@flow
        side=delta@across
        norm=(down/extent)**2+(side/radius)**2
        # Potential and stream function outside an elliptical obstacle.
        gain=.59*smooth((12.-norm)/9.)/np.maximum(.74,norm)
        psi-=gain*side
        phi+=gain*down
        jam=np.exp(-((np.sqrt(norm)-1.)/.33)**2)*smooth(.62-down/extent*.65)
        wake=np.exp(-((abs(side)-radius-.21*down)/.57)**2)*smooth(down/extent)*smooth(2.1-down*.23)
        head=np.maximum(head,jam+.52*wake)
        # Launch just upstream where the crest meets the obstacle.
        wet=np.abs(co[:,:,2]-center[2])<np.ptp(rock[:,2])*.45
        idx=np.flatnonzero((jam>.51)&wet)
        if len(idx)>3:
            origins.append(co.reshape(-1,3)[rng.choice(idx,460)])
    if origins:
        origin=np.vstack(origins)
        count=len(origin)
        v=np.zeros_like(origin)
        v[:,:2]=flow*rng.uniform(.4,3.,(count,1))+across*rng.normal(0,1.25,(count,1))
        v[:,2]=rng.uniform(1.3,4.8,count)
        life=2.*v[:,2]/9.81
        start=rng.random(count)
        size=rng.uniform(.011,.059,(count,1))
        q=np.zeros((count,4,4),'f')
        q[:,:,:2]=((1.,0.),(0.,1.),(-1.,0.),(0.,-1.))
        q[:,:,3]=rng.uniform(.15,.51,(count,1))
        def launch(sec):
            age=((start+sec/life)%1.)*life
            pos=origin+v*age[:,None]-Z*(4.905*age*age)[:,None]
            a=np.r_[flow,0.]*size
            b=Z*size*1.7
            return np.stack([pos+a,pos-b,pos-a,pos+b],1)
        anim('Bjoreio · hydraulic jumps',launch(0.),np.arange(count*4).reshape(-1,4),q,'drops',launch)
    return psi,phi,head

def rock_contact(co,src,direction,weight):
    """Rock-facing bow waves, spray and lee eddies on the actual waterline."""
    from mathutils.bvhtree import BVHTree
    if not src.exists():
        empty=np.zeros(co.shape[:2])
        return empty,empty
    with np.load(src) as blocks:
        verts,faces=blocks['co'],blocks['faces']
    tree=BVHTree.FromPolygons(verts.tolist(),faces.tolist(),all_triangles=True)
    shape=co.shape[:2]
    signed=np.full(shape,3.,'f')
    normals=np.zeros(co.shape,'f')
    for i,j in np.argwhere(weight>.09):
        point=co[i,j]
        hit,normal,_,distance=tree.find_nearest(point,1.6)
        if hit is None:continue
        normals[i,j]=normal
        signed[i,j]=distance if (point-np.asarray(hit))@normals[i,j]>0. else -distance
    flow=unit(np.array(direction))
    attack=smooth(.41-.59*(normals[:,:,:2]@flow))
    shadow=np.exp(-(signed/.62)**2)*(1.-.51*attack)
    wave=np.exp(-((signed-.39)/.41)**2)*(.32+.68*attack)
    # Launch above the nearest wetted facets, biased towards upstream faces.
    shore=(abs(signed-.13)<.22)&(normals[:,:,2]<.80)&(weight>.52)
    if not shore.any():return shadow,wave
    rng=np.random.default_rng(8132)
    prob=(.18+attack[shore]).astype('d')
    n=len(prob)*12
    ix=rng.choice(len(prob),n,p=prob/prob.sum())
    outward=unit(normals[shore][ix,:2].astype('d'))
    drift=np.stack((-outward[:,1],outward[:,0]),1)
    origin=co[shore][ix].copy()
    origin[:,:2]+=drift*rng.normal(0.,.14,(n,1))
    origin[:,2]+=.12*attack[shore][ix]+rng.normal(0.,.065,n)
    v=np.empty_like(origin)
    speed=attack[shore][ix,None]
    v[:,:2]=outward*rng.uniform(.12,1.2,(n,1))+drift*rng.normal(0.,1.1,(n,1))
    v[:,:2]+=flow*rng.uniform(.3,2.15,(n,1))
    v[:,2]=rng.uniform(1.62,4.25,n)*(.59+.48*speed[:,0])
    life=2.*v[:,2]/9.81
    start=rng.random(n)
    jitter=rng.uniform(0.,2.*PI,(n,1))
    # Fine jets are embedded in a wider spray of low optical density.
    air=rng.random((n,1))<.26
    size=np.where(air,rng.uniform(.16,.44,(n,1)),rng.uniform(.015,.074,(n,1)))*(.69+.43*speed)
    q=np.zeros((n,4,4),'f')
    q[:,:,:2]=((1.,0.),(0.,1.),(-1.,0.),(0.,-1.))
    q[:,:,3]=np.where(air,rng.uniform(.051,.175,(n,1)),rng.uniform(.17,.52,(n,1)))
    pulse=(origin[:,0]*1.41+origin[:,1]*2.29)[:,None]
    def launch(sec):
        age=((start+sec/life)%1.)*life
        pos=origin+v*age[:,None]-Z*(4.905*age*age)[:,None]
        radius=size*smooth(np.minimum(age,life-age)[:,None]*8.1)
        radius*=.79+.27*np.sin(sec*8.9+pulse)+.13*np.cos(sec*13.6+jitter)
        a=radius*np.r_[flow,0.]
        b=radius*Z*1.47
        return np.stack([pos+a,pos-b,pos-a,pos+b],1)
    anim('Bjoreio · boulder spray',launch(0.),np.arange(n*4).reshape(-1,4),q,'drops',launch)
    return shadow,wave

def rapids(main):
    """Carry aerated water through the boulders and over the lip seam."""
    from pathlib import Path
    src=Path('work/foss/inlet.npz')
    if not src.exists(): return
    with np.load(src) as sheet:
        co=sheet['co'].copy()
        coordinate=sheet['channel']
        edge=sheet['edge']
    lip=main['lip'][0]
    active=(coordinate[:,0,0]>lip-68)&(coordinate[:,0,0]<lip-7)
    co=co[active]
    x,y,foam=coordinate[active].transpose((2,0,1))
    edge=edge[active]
    n,m=x.shape
    # Smooth, sloping arrival at the seam, dragged below the waterfall skin.
    gain=smooth((x-(lip-68))/9.)*smooth((lip-8-x)/6.)
    slope=.13+.17*gain
    co[:,:,2]+=slope
    psi,phi,head=upstream_wakes(co,src.with_name('blocks.npz'),main['direction'])
    # At the near-submerged crest a thicker sheet covers the rock top.
    wash=np.exp(-((co[:,:,0]+59.9)/2.77)**2-((co[:,:,1]-2.01)/1.68)**2)
    co[:,:,2]+=.49*wash
    phase=13.+(x+.75*phi)*1.85+.29*y+.29*np.sin(y*2.1+x*.19)
    phase+=.46*np.cos(.69*x+.46*y)+.19*np.sin(.91*x+1.67*y)
    attr=np.empty((n,m,4),'f')
    attr[:,:,0]=y+.69*psi+.23*np.sin(1.04*x+2.12*y)
    attr[:,:,1]=co[:,:,2]*.33+.18*np.sin(.8*x-.47*y)
    attr[:,:,2]=phase
    attr[:,:,3]=gain*(1-smooth((abs(edge)-1.44)/.37))
    # Raise the free surface where a narrow sill squeezes the stream
    # against the two larger boulders on the far bank.
    sx=co[:,:,0]+54.56
    sy=co[:,:,1]-16.37-.13*sx
    sill=np.exp(-(sx/3.65)**4-(sy/1.79)**4)
    co[:,:,2]+=(.69+.12*np.tanh(.93*sx))*sill
    near=co+Z*(.33*head*gain)[:,:,None]
    shadow,bow=rock_contact(near,src.with_name('blocks.npz'),main['direction'],attr[:,:,3])
    def swell(sec):
        t=phase-12.*sec
        rough=.78*np.sin(1.63*y+.34*x-1.6*sec)+.49*np.cos(2.46*y-.67*t)
        chop=.093*np.sin(t*1.43+rough)+.053*np.cos(t*2.64+1.32*y+rough)
        chop+=.097*np.cos(t*.51+np.sin(1.14*y+.17*x-.51*sec))
        chop*=1.-.52*wash
        ridge=.33*head+.14*head*np.sin(t*1.41+1.6*y)
        ridge+=bow*(.245+.171*np.sin(t*1.06+1.46*y+rough))
        return co+Z*((chop+ridge)*gain)[:,:,None]
    faces=grid(n,m).reshape(n-1,m,4)[:,:-1].reshape(-1,4)[:,::-1]
    me=anim('Bjoreio · sluice',co,faces,attr,'rapids',swell)
    # Dark green eddies linger at the bank and downstream of shallow rocks.
    shade=.26*smooth((abs(edge)-.84)/.62)
    bend=.96+.069*np.sin(.39*x)+.028*np.sin(x*.85+.42*y)
    eddy=np.exp(-((edge-bend)/.166)**2)
    eddy*=smooth((x-lip+52.)/10.)*smooth((lip-10.-x)/7.)
    shade+=eddy*.65
    # The two central boulders share a long lee eddy, separated by white water.
    def tail(cx,cy,dx,reach,radius):
        s=co[:,:,0]-cx
        v=co[:,:,1]-cy-dx*s+.17*np.sin(1.15*s)+.072*np.sin(.81*s+y)
        width=radius*np.maximum(.41,1.-s*.54/reach)
        return np.exp(-(v/width)**2)*smooth((s+.69)/2.)*smooth((reach-s)/(.68*reach))
    wake=.96*tail(-69.8,7.66,.27,13.6,1.46)+.84*tail(-69.9,3.47,.19,10.2,1.31)
    wake+=.69*tail(-79.,4.12,.25,9.4,1.36)+.72*tail(-84.,-3.,.31,9.8,1.24)
    wake+=.83*tail(-57.9,12.17,.31,12.6,1.58)+.7*tail(-57.04,7.21,.47,12.6,1.85)
    wake+=.61*tail(-60.,2.12,.22,9.8,1.23)+.61*tail(-59.8,5.67,.14,8.8,1.42)
    wake+=.82*tail(-56.,19.07,.05,8.7,2.02)
    shade=np.minimum(1.,shade+wake)
    # Beyond the long pale wake the far bank overhang shelters a strip of
    # darker backwater. A few tongues of white water enter from the chute.
    turn=np.interp(x,[-93.,-85.,-79.,-74.,-69.,-65.,-60.,-56.,-50.],
                     [1.03,.82,.47,.48,.72,1.06,1.51,1.43,1.55])
    turn+=.092*np.sin(x*.59)+.072*np.cos(x*.32+.51*y)+.041*psi
    pocket=smooth((edge-turn+.27)/.46)*smooth((x+90.)/8.)*smooth((-57.-x)/8.)
    pocket=np.maximum(pocket,.71*smooth((edge-1.12)/.35)*smooth((x+90.)/11.)*smooth((-51.-x)/9.))
    me.attributes.new('pocket','FLOAT','POINT').data.foreach_set('value',np.asarray(pocket,'f').ravel())
    me.attributes.new('wetEdge','FLOAT','POINT').data.foreach_set('value',np.asarray(shadow,'f').ravel())
    me.attributes.new('bow','FLOAT','POINT').data.foreach_set('value',np.asarray(bow,'f').ravel())
    me.attributes.new('shelter','FLOAT','POINT').data.foreach_set('value',np.asarray(shade,'f').ravel())

def impact(pool,r,seed):
    """Radially decelerating white water and ballistic splash jets."""
    p=np.array(pool,float)
    rng=np.random.default_rng(seed)
    n,m=60,164
    a=np.linspace(0,2*PI,m,endpoint=False)[None,:]
    d=np.linspace(.002,1,n)[:,None]
    radius=r*d*(1+.11*np.sin(7*a+3*d)+.085*np.cos(11*a+4.*d)+.08*np.sin(3*a+2))
    co=np.empty((n,m,3))
    co[:,:,0]=radius*np.cos(a)
    co[:,:,1]=radius*np.sin(a)
    co[:,:,2]=.16+.35*(1-d)
    col=np.empty((n,m,4))
    # At r=0, all spokes share a position, a height and a texture coordinate.
    # Fade angular perturbations there or a bright star appears over the pool.
    spreading=smooth(radius/3.55)
    col[:,:,0]=np.cos(a)*(2.*spreading+radius*.8)
    col[:,:,1]=np.sin(a)*(2.*spreading+radius*.8)
    col[:,:,2]=radius*(.46+d*.8)
    col[:,:,3]=(1.-smooth((d-.32)/.68))*(.39 if seed==91 else .55)
    if seed==73:
        # The return current under the left overhang carries far fewer bubbles.
        col[:,:,3]*=.075+.925*smooth((co[:,:,0]+9.+.47*np.sin(.67*co[:,:,1]))/7.5)
    def jump(sec,a=a):
        rise=np.sin(radius*2.1-sec*5+np.cos(a*13)*1.8*spreading)
        rise+=np.sin(radius*.87-sec*3.2+np.sin(a*31.)*1.2*spreading)
        inactive=1.-spreading
        ripple=np.sin(2.7*co[:,:,1]+.66*co[:,:,0]-sec*6.4)
        return p+co+Z*((.17*(1-d)+.07)*(rise*spreading+.52*ripple*inactive))[:,:,None]
    anim('Recirculation · foam',p+co,grid(n,m),col,'surface',jump)
    count=int(r*(214 if seed==91 else 450))
    a=rng.uniform(0,2*PI,count)
    life=np.sqrt(r/20)*rng.uniform(.48,2.56,count)
    start=rng.random(count)
    launch=p+np.stack([np.cos(a),np.sin(a),a*0.],1)*(rng.random(count)**.67*r*.4)[:,None]
    v=np.stack([np.cos(a),np.sin(a),a*0.],1)*(rng.uniform(.11,.56,count)*r/np.sqrt(r/20))[:,None]
    direction=np.stack([-np.sin(a),np.cos(a),a*0.],1)
    size=(.023+.102*rng.random(count)**3)*np.sqrt(r/20)
    q=np.zeros((count,4,4),'f')
    q[:,:,:2]=((1.,0.),(0.,1.),(-1.,0.),(0.,-1.))
    q[:,:,3]=rng.uniform(.32,.72,(count,1))
    def ballistic(sec):
        age=((start+sec/life)%1.)*life
        xyz=launch+v*age[:,None]+Z*(4.905*age*(life-age))[:,None]
        vel=v+Z*(4.905*(life-2*age))[:,None]
        trans=direction*(size*smooth(np.minimum(age,life-age)*9))[:,None]
        longitudinal=vel*(.012+.06*size)[:,None]
        return np.stack([xyz+trans,xyz+longitudinal,xyz-trans,xyz-longitudinal],1)
    anim('Crown · ejected spray',ballistic(0),np.arange(count*4).reshape(-1,4),q,'drops',ballistic)

def return_flow(pool):
    """A thin, slowing raft of bubbles at the edge of the impact cloud."""
    p=np.asarray(pool,float)
    n,m=56,156
    a=np.linspace(0.,2.*PI,m,endpoint=False)[None,:]
    u=np.linspace(0.,1.,n)[:,None]
    r=7.+u*(20.+3.1*np.sin(3.*a+2.1)+1.1*np.cos(8.*a)+5.*np.sin(a)+3.*np.cos(a))
    # A monotone radial mesh avoids fold-over. Only the advected texture swirls.
    co=np.zeros((n,m,3),'f')
    co[:,:,0]=r*np.cos(a)
    co[:,:,1]=r*np.sin(a)
    co[:,:,2]=.16+.027*np.cos(11.*a+5.*u)
    attr=np.empty((n,m,4),'f')
    bend=a+.044*np.sin(6.*a+2.*u)+u*u*.16
    attr[:,:,0]=15.*np.cos(bend)+.21*np.sin(19.*u)
    attr[:,:,1]=15.*np.sin(bend)+.24*np.cos(16.*u)
    attr[:,:,2]=r*(.66+.53*u)
    attr[:,:,3]=.26*smooth(u/.27)*smooth((1.-u)/.65)*(.78+.22*np.sin(a*7.))
    attr[:,:,3]*=.17+.83*smooth((co[:,:,0]+9.4)/8.)
    mesh('Plunge pool · backwash',p+co,grid(n,m),attr,'surface')

def eject(pool):
    """Correlated jets are thrown along the channel with a broad range of drag."""
    p=np.asarray(pool,float)
    rng=np.random.default_rng(229)
    groups=192
    count=groups*128
    def packet(x):return np.repeat(x,count//groups)
    a=rng.choice([1.19,.15,-.52,2.23],groups,p=[.51,.19,.15,.15])
    angle=packet(a+rng.normal(0,.28,groups))+rng.normal(0,.13,count)
    elevation=packet(rng.uniform(.37,1.12,groups))+rng.normal(0,.09,count)
    speed=packet(rng.uniform(8.9,21.,groups))*rng.uniform(.76,1.18,count)
    vz=np.sin(elevation)*speed
    horizontal=np.cos(elevation)*speed
    drag=rng.uniform(.37,.74,count)
    life=2.*vz/9.81
    start=packet(rng.uniform(0,1,groups))+rng.normal(0,.073,count)
    base_angle=packet(rng.uniform(0,2*PI,groups))
    distance=packet(rng.uniform(0,6.3,groups))
    origin=p+np.stack([np.sin(base_angle)*distance,np.cos(base_angle)*distance,np.zeros(count)],1)
    direction=np.stack([np.cos(angle),np.sin(angle),np.zeros(count)],1)
    lateral=np.cross(Z,direction)
    size=.048+rng.random(count)**2.3*.161
    q=np.zeros((count,4,4),'f')
    q[:,:,:2]=((1.,0.),(0.,1.),(-1.,0.),(0.,-1.))
    q[:,:,3]=rng.uniform(.18,.49,(count,1))
    def emit(sec):
        age=((start+sec/life)%1.)*life
        drag_factor=np.exp(-age*drag)
        d=(1.-drag_factor)*horizontal/drag
        pos=origin+direction*d[:,None]+Z*(age*(vz-4.905*age))[:,None]
        vel=direction*(horizontal*drag_factor)[:,None]+Z*(vz-9.81*age)[:,None]
        fade=smooth(np.minimum(age,life-age)*3.)[:,None]
        along=vel*fade*(.014+size*.04)[:,None]
        across=lateral*fade*size[:,None]
        return np.stack([pos-along,pos+across,pos+along,pos-across],1)
    anim('Impact · deflected jets',emit(0),np.arange(count*4).reshape(-1,4),q,'drops',emit)

def breakwater(pool):
    """Air entrained at the foot of the falls, moving out with the spray."""
    p=np.asarray(pool,float)
    rng=np.random.default_rng(2175)
    n,m=9,12
    a=np.linspace(-.499*PI,.499*PI,n)[:,None]
    b=np.linspace(0.,2.*PI,m,endpoint=False)[None,:]
    sphere=np.stack((np.cos(a)*np.cos(b),np.cos(a)*np.sin(b),np.sin(a)*np.ones_like(b)),2)
    # Short turbulent bursts in the centre feed a pair of longer plumes:
    # downstream along the gorge and to the right across the plunge pool.
    counts=[55,48,41]
    total=sum(counts)
    def vary(means,scale):
        return np.repeat(means,counts)+rng.normal(0.,scale,total)
    phase=rng.random(total)
    life=vary([1.43,3.28,4.52],.19)
    theta=vary([.36,-.26,1.12],.12)
    theta[:counts[0]]=rng.uniform(-PI,PI,counts[0])
    theta[:counts[0]//3]*=.26
    arc=np.stack((np.cos(theta),np.sin(theta),0.*theta),1)
    spread=np.stack((-np.sin(theta),np.cos(theta),0.*theta),1)
    jet=vary([10.9,19.7,17.1],1.38)
    peak=vary([4.01,4.3,9.3],1.16)
    radius=vary([1.63,2.14,3.28],.32)
    gain=np.repeat([.63,.078,.036],counts)*rng.uniform(.71,1.27,total)
    start=rng.normal(0.,[1.43,2.02,.42],(total,3))
    start[:counts[0],0]+=2.07
    start[:counts[0],1]-=1.43
    transverse=rng.uniform(-1.7,1.7,total)
    xyz=np.stack((arc*vary([1.57,2.43,1.71],.24)[:,None],spread,Z*np.ones_like(arc)),1)
    # Jets have corrugated, wind-torn boundaries. Use continuous 3D
    # harmonics so the polar seams of each parcel remain closed.
    local=sphere.reshape(1,-1,3)
    a1=local@np.array([2.1,-3.8,.68])
    a2=local@np.array([-2.82,1.71,3.6])
    shape=1.+.132*np.sin(a1+theta[:,None]*4.6)+.092*np.cos(a2+phase[:,None]*6.4)
    basis=(local*shape[:,:,None])@xyz
    faces=(grid(n,m)[None,:,:]+np.arange(total)[:,None,None]*n*m).reshape(-1,4)
    tex=np.empty((total,n*m,4),'f')
    tex[:,:,:3]=basis*radius[:,None,None]+rng.uniform(-29.,29.,(total,1,3))
    def emit(sec):
        u=(phase+sec/life)%1.
        d=jet*life*(1.-np.exp(-1.25*u))/1.25
        altitude=peak*(1.-np.exp(-4.*u))*(1.-.23*u)
        side=transverse*np.sin(4.31*u)
        center=p+start+arc*d[:,None]+Z*altitude[:,None]+spread*side[:,None]
        scale=radius*(.49+1.04*u)
        # A receding splash loses light and coherence under the left
        # overhang. Fade in world space, including the far edge of a puff.
        shade=smooth((center[:,0]-p[0]+9.6)/5.7)
        fade=(.016+.984*shade)*smooth(u/.17)*smooth((1.-u)/.45)
        tex[:,:,3]=(gain*fade)[:,None]
        return center[:,None,:]+basis*scale[:,None,None]
    me=mesh('Plunge pool · advected mist',emit(0),faces,tex,'impactfog')
    col=me.attributes['hydro']
    def move(sec):
        me.vertices.foreach_set('co',np.asarray(emit(sec),dtype='f').ravel())
        col.data.foreach_set('color',tex.ravel())
        me.update()
    _jobs.append(move)

def drift(main,side):
    """Two coherent streaks of ascending spray following the valley breeze."""
    def streak(source,route,profile,density,speed,id):
        n,m=111,24
        center,d,u=curve(np.asarray(source)+route,n)
        left,front=frames(center,np.array((1.,-.3,.03)))
        width=np.interp(u,np.arange(len(profile)),profile)
        a=np.arange(m)[None,:]*2.*PI/m
        e1=left[:,None,:]
        e2=front[:,None,:]
        cross=e1*np.cos(a)[:,:,None]+e2*np.sin(a)[:,:,None]
        tex=np.empty((n,m,4),'f')
        tex[:,:,0]=np.cos(a)*width[:,None]+id*47.
        tex[:,:,1]=np.sin(a)*width[:,None]
        tex[:,:,2]=d[:,None]*7.3/speed
        tex[:,:,3]=(density*smooth(d/14.)*smooth((d[-1]-d)/(.41*d[-1])))[:,None]
        def travel(sec):
            s=(d-speed*sec)[:,None]
            twist=.59*np.sin(.13*s+id)+.29*np.sin(.33*s+id*3.)
            roll=.51*np.sin(.16*s+.09*d[:,None]+id*1.31)
            core=center[:,None,:]+width[:,None,None]*(.31*twist[:,:,None]*e1+.27*roll[:,:,None]*e2)
            reach=1.+.22*roll+.09*np.sin(.31*s+3.*a+id)
            reach+=.13*np.sin(.069*s+2.91*id)*np.cos(2.*a+.31*id)
            return core+cross*(width[:,None]*reach)[:,:,None]
        anim('Spray · rising thread %d'%id,travel(0.),grid(n,m),tex,'trails',travel)
    streak(main['pool'],np.array([[-3.,-2.,4.],[2.,6.,8.],[6.,14.,12.],[11.,21.,16.],
            [17.,27.,20.],[23.,32.,22.],[31.,40.,23.],[39.,51.,25.]]),
           [3.,5.,4.2,4.4,5.9,8.3,11.,15.],.125,7.64,1)
    streak(side['pool'],np.array([[-4.,-1.,3.],[.5,4.,12.],[8.,11.,24.],[15.,20.,33.],
            [26.,31.,46.],[37.,42.,57.],[42.,53.,74.],[49.,66.,92.],[55.,75.,112.]]),
           [3.,4.6,4.1,4.9,5.6,8.6,12.5,16.,21.],.111,6.85,2)

def mist(main,side):
    p=np.array(main['pool'])
    s=np.array(side['pool'])
    n,m=21,36
    a=np.linspace(-PI*.499,PI*.499,n)[:,None]
    b=np.linspace(0,2*PI,m,endpoint=False)[None,:]
    sphere=np.stack([np.cos(a)*np.cos(b),np.cos(a)*np.sin(b),np.sin(a)*np.ones_like(b)],2)
    def puff(loc,r,opacity,material,seed,angle=0.):
        r=np.array(r)
        co=loc+sphere*r
        attr=np.empty((n,m,4))
        attr[:,:,:3]=(co+seed*19.)*[1.25,1.12,.77]
        attr[:,:,3]=opacity
        name='Aerosol · %d'%seed
        me=mesh(name,sphere,grid(n,m),attr,material)
        obj=_group.objects[-1]
        obj.location=loc
        obj.scale=r
        obj.rotation_euler[2]=angle
    for i,(loc,r,v) in enumerate([
        ((0,0,5),(17,20,17),.73),((2,2,5),(14,15,17),.64),
        ((9,1,5),(27,20,12),.52),((6,11,9),(12,25,11),.41),
        ((12,-8,8),(19,16,15),.39),((20,-3,13),(26,25,22),.38),
        ((27,-1,26),(21,25,31),.35),((32,1,45),(21,20,41),.35),
        ((43,6,68),(26,27,46),.25),((55,18,97),(31,31,56),.20),
        ((66,22,124),(42,36,62),.15),((60,22,155),(44,45,60),.092),
        ((16,4,23),(36,29,43),.21),((41,11,57),(45,34,55),.14)]):
        puff(p+loc+np.array((0.,6.,1.))*min(max(i-4,0),4),r,v*.24 if i<5 else v*.135,'lowfog' if i<5 else 'highfog',i+1)
    puff(s+[0,0,6],(14,11,14),.12,'lowfog',27)
    puff(p+[10,13,5],(13,33,9),.094,'lowfog',28)
    puff(p+[16,-9,7],(24,18,10),.117,'lowfog',29)
    puff(p+[24,-10,12],(24,18,14),.068,'lowfog',30)
    puff(p+[7,21,9],(9,28,8),.078,'lowfog',31)
    puff(p+[9,-11,3],(29,24,9),.11,'lowfog',32)
    puff(p+[-7.,-6.,9.],(13.,21.,18.),.51,'lowfog',40,.3)
    puff(s+[3.,6.,10.],(9.,18.,24.),.21,'highfog',41,.37)
    # Aeration gives way to a low lateral fan, then fine cloud above the rocks.
    puff(p+[-.2,1.,2.],(7.5,8.,5.),.36,'crown',33)
    puff(p+[4.7,.7,2.8],(9.,7.,6.),.15,'crown',34,-.41)
    puff(p+[14.,-7.,3.],(26.,5.,4.),.36,'crosswind',35,-.21)
    puff(p+[28.,-7.,3.],(26.,6.,4.),.26,'crosswind',36,.05)
    puff(p+[3.,-4.,5.],(8.,8.,6.),.19,'crown',42,.34)
    puff(p+[3.1,-1.8,5.7],(6.6,6.1,5.4),.31,'crown',45,-.68)
    puff(p+[3.6,-6.1,3.3],(9.,5.2,4.8),.22,'crown',46,.72)
    puff(p+[12.,-11.,3.],(23.,7.,5.),.13,'crosswind',43,-.45)
    puff(p+[20.,2.,5.],(29.,8.,5.),.12,'crosswind',44,.18)
    # Grey streaks of mist shade the bank and cross in front of the jets.
    puff(p+[-.8,-5.,11.],(12.,4.,4.),.43,'coolmist',47,-.61)
    puff(p+[-3.,-8.3,7.],(9.,8.,6.),.31,'coolmist',48,-.79)
    puff(p+[4.8,-9.1,5.9],(14.,4.,5.),.26,'coolmist',49,-.41)
    puff(p+[7.8,9.1,6.7],(15.,4.,6.),.28,'coolmist',50,.61)
    puff(p+[-4.,23.,12.],(10.,14.,9.),.117,'highfog',51,-.24)
    puff(p+[11.,22.,11.],(6.,24.,9.),.041,'along',37,-.41)
    puff(p+[16.,35.,13.],(7.,24.,8.),.029,'along',38,-.48)

def build(main,side,**kwargs):
    global _group
    _jobs.clear()
    _materials.clear()
    _group=bpy.data.collections.new('Cataracts · Bjoreio and Tysvikjo')
    bpy.context.scene.collection.children.link(_group)
    _materials.update(
        billows=Shader('Entrained air · eddies').billows(),
        trails=Shader('Mist · along the rock wall').trail(),
        impactfog=Shader('Impact · air and spray').billows(3.05),
        rapids=Shader('Rapids · churning foam').rapids(),
        water=Shader('Whitewater · entrainment').water(),
        spray=Shader('Spindrift').water(True),
        surface=Shader('Plunge pool · surf').surface(),
        drops=Shader('Aerosol · jets').drops(),
        lowfog=Shader('Mist · expansion').fog((-4.,-1.,-6.)),
        crown=Shader('Impact · diffuse core').fog((-3.,-1.5,-6.4),boost=2.24),
        coolmist=Shader('Impact · shaded streamers').fog((-5.2,1.1,-2.6),boost=.48),
        crosswind=Shader('Impact · lateral jet').fog((-7.,2.,-1.4),boost=.71),
        along=Shader('Impact · outflow').fog((-2.6,-5.1,-1.9),boost=1.04),
        highfog=Shader('Mist · entrained').fog((-1.2,-.7,-2.85)))
    streams(main,side)
    rapids(main)
    impact(main['pool'],20.,73)
    eject(main['pool'])
    return_flow(main['pool'])
    impact(side['pool'],3.9,91)
    breakwater(main['pool'])
    mist(main,side)
    drift(main,side)
    update(bpy.context.scene.frame_current)
    return _group

def update(frame):
    sec=float(frame)/24.
    for shader in _materials.values():
        shader.clock.default_value=sec
    for f in _jobs:f(sec)

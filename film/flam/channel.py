"""The river at Lunden and the swifter bend of Flåmselvi above the bridge."""
from .common import *
from .carpentry import pin
from .ground import read,height,W
from .stands import nrm,batch,sat,variation
from .surface_motion import phase_at,undulations
import bmesh
R=W/'channel2'
def water():
    n=Material('Flåmselvi • blue and suspended glacial flour')
    wet=n.get('depth')
    speed=n.get('flow','Vector')
    air=n.get('foam')
    # Blend two successive flow maps every half second so the flow never resets.
    a=n.N('Value');b=n.N('Value');mix=n.N('Value')
    p=n.pos
    def local(node):
        return n.vec('SUBTRACT',p,n.vec('SCALE',speed,node.outputs[0]))
    u=local(a);v=local(b)
    def advect(k,d=3,r=.56):
        lo=n.noise(u,k,d,r,.21)
        hi=n.noise(v,k,d,r,.21)
        return n.mix(mix.outputs[0],lo,hi)
    q=advect(3.86,3);fine=advect(18.,2);grain=advect(72,1)
    blobs=advect(8.1,3,.644)
    holes=n.range(n.mix(.282,blobs,grain),.396,.572,.82,0.)
    current=n.vec('DOT_PRODUCT',speed,speed)
    fast=n.range(current,.421,6.47,.331,1.)
    steep=n.range(n.xyz(n.N('NewGeometry').outputs['Normal'])[2],.805,.973,.192,0.)
    agitation=n.op('ADD',air,steep)
    crest=n.op('ADD',agitation,n.op('MULTIPLY',fast,n.op('MULTIPLY_ADD',q,.773,-.33)))
    crest=n.op('ADD',crest,n.op('MULTIPLY_ADD',fine,.57,-.26))
    crest=n.op('ADD',crest,n.op('MULTIPLY_ADD',grain,.32,-.17))
    # An aerated crest still has specular gaps and streaks of deeper water.
    # Expose the underlying layer through a travelling lace of bubbles.
    crest=n.op('SUBTRACT',crest,n.op('MULTIPLY',holes,n.range(agitation,.27,.874,0.,.493)))
    spot=n.op('MULTIPLY',n.range(crest,.297,.669),n.op('MULTIPLY_ADD',holes,-.53,1.))
    airlight=n.range(crest,.178,.693)
    # Perforations and a second population of bubbles within the same
    # velocity interpolation. Only the nearby hydraulic reach resolves them.
    if os.getenv("RIFFLE")=="2":
        density=n.range(n.mix(.328,advect(13.8,3),grain),.369,.597)
        lace=n.op('MULTIPLY',n.range(air,.324,.857),n.op('SUBTRACT',1.,density))
        spot=n.op('MULTIPLY',spot,n.op('MULTIPLY_ADD',lace,-.32,1.))
        airlight=n.op('MULTIPLY',airlight,n.op('MULTIPLY_ADD',lace,-.227,1.))
    deep=n.range(wet,.18,1.06)
    under=n.mix(deep,(.073,.126,.111),(.022,.048,.056))
    ink=n.mix(airlight,under,(.246,.41,.387))
    n.bs('Base Color',ink);n.bs('IOR',1.333)
    n.bs('Transmission Weight',n.op('MULTIPLY',n.range(wet,.07,.81,.91,.287),n.range(air,.15,.79,1.,.37)))
    n.bs('Emission Color',ink)
    n.bs('Emission Strength',n.range(wet,.16,.8,.033,.103))
    n.m.cycles.emission_sampling='NONE'
    n.bs('Roughness',n.range(agitation,.073,.59,.058,.136))
    t=n.bump(q,.427,.027)
    t=n.bump(blobs,n.range(agitation,.133,.689,.18,.75),.036,t)
    t=n.bump(fine,.41,.0087,t)
    t=n.bump(grain,.164,.0031,t)
    n.bs('Normal',t)
    d=n.N('BsdfDiffuse')
    n.set(d,'Color',n.mix(q,(.42,.576,.586),(.927,.96,.951)))
    n.set(d,'Normal',t)
    n.set(n.out,'Surface',n.shader(spot,n.b.outputs[0],d.outputs[0]))
    def tick(t0):
        t=t0/24.
        h=t%.728
        a.outputs[0].default_value=h-.364;b.outputs[0].default_value=(h+.364)%.728-.364
        mix.outputs[0].default_value=.5+.5*cos(h*2*pi/.728)
    return n.finish(),tick
def wetline(n,p):
    # Approximate the decrease in stage at the riffle and the wetting fringe.
    x,y,z=n.xyz(p)
    h=n.op('ADD',n.range(x,29.,129.,6.275,7.26),n.range(y,68.,120.,0.,-.47))
    surf=n.op('ADD',h,n.range(n.noise(p,4.1,3,.6),.21,.76,.037,.233))
    return n.range(n.op('SUBTRACT',z,surf),-.077,.14,1.,0.)
def cobbles():
    n=Material('Anabranch • iron-stained and wet gravel')
    p=n.pos
    a=n.ph('dry_river_pebbles',n.vec('SCALE',p,.491),'BOX')
    damp=wetline(n,p)
    s=n.noise(p,2.57,4,.64,.19)
    base=n.mix(1.,a,n.range(s,.22,.81,.349,1.039),'MULTIPLY')
    n.bs('Base Color',n.mix(damp,base,(.41,.395,.36),'MULTIPLY'))
    n.bs('Roughness',n.op('MULTIPLY_ADD',damp,-.41,.747))
    n.bs('Normal',n.bump(a,.72,.119,n.bump(s,.47,.084)))
    return n.finish()
def stonework(i):
    n=Material('Bank • feldspar and banding %02i'%i)
    p=n.pos
    uv=n.vec('SCALE',p,.614)
    a=n.ph('mossy_rock' if i%4==2 else 'rock_06',uv,'BOX')
    stratum=n.vec('MULTIPLY',p,(.281,.34,2.72))
    g=n.noise(stratum,2.68,6,.67,.29)
    shadow=n.range(g,.232,.691,.43,1.27)
    base=n.mix(.94,a,shadow,'MULTIPLY')
    base=n.mix(.451,base,(.16,.206,.248))
    base=n.mix(.682,base,[(.673,.551,.477),(.691,.631,.558),(.68,.722,.481),(.39,.548,.62),(.434,.431,.395),(.612,.614,.58)][i%6],'MULTIPLY')
    detail=n.noise(p,27,4,.68)
    slick=wetline(n,p)
    base=n.mix(slick,base,(.482,.396,.363),'MULTIPLY')
    n.bs('Roughness',n.mix(slick,n.range(g,.32,.62,.351,.78),.232))
    n.bs('Base Color',base)
    n.bs('Normal',n.bump(detail,.381,.051,n.bump(a,.46,.073)))
    return n.finish()
def stone(i,mats,reef=False):
    # Subdivided block, rounded only along exposed edges. Introduce bedding.
    rng=np.random.default_rng(i*7286+2791)
    bm=bmesh.new()
    bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1)
    v=np.array([tuple(t.co) for t in bm.verts])
    strength=rng.uniform(3.56,7.3)
    p=v/np.power(np.sum(np.abs(v)**strength,axis=1),1/strength)[:,None]
    a=rng.normal(size=(3,9))*rng.uniform(1,6,(1,9))
    b=rng.uniform(-pi,pi,9)
    r=(1.+np.sin(v@a+b).sum(axis=1)*.041)
    q=p*r[:,None]
    q[:,2]+=.073*q[:,0]-.115*q[:,1]
    if reef:
        # In-stream blocks expose sloping cleavage planes, not quay stones.
        u,v,z=q.T
        angle=rng.uniform(-pi,pi)
        edge=u*math.cos(angle)+v*math.sin(angle)
        ridge=u*math.sin(angle)-v*math.cos(angle)
        upper=rng.uniform(.707,.997)+rng.uniform(.3,.71)*edge
        cut=np.minimum(upper,1.124-.51*edge-.54*abs(ridge-.114))
        q[:,2]=np.minimum(z,cut)+.089*z+.039*rng.normal(size=len(z))
    else:q[:,2]=np.minimum(q[:,2],.81)+.036*q[:,2]
    q/=np.ptp(q,axis=0)
    q[:,2]-=q[:,2].max()
    for vx,pt in zip(bm.verts,q):vx.co=pt
    bm.normal_update()
    for f in bm.faces:f.smooth=rng.random()<.86
    me=bpy.data.meshes.new('Gneiss • chipped block');bm.to_mesh(me);bm.free()
    me.materials.append(mats[i%len(mats)])
    return me
def banks(k,cam):
    rng=np.random.default_rng(71831+k)
    r=rng.uniform
    mat=[stonework(j) for j in range(6)]
    lib=[stone(i,mat) for i in range(19)]
    if k==2:
        reef=np.load(R/'reefs.npy')
        _,x,y,z,w,asp,theta=reef.T
        batch('Sills • submerged rock',[stone(i,mat,True) for i in range(19)],
              reef[:,1:4],reef[:,0],np.c_[w,w*asp,w*.819+.169],theta)
        # The lidar measures the surface, and the solved stage can be lower.
        # Find a contour on the hydraulic bed instead of extending the revetment.
        rr=np.random.default_rng(571772)
        ix=np.fromfile(R/'active.i32','i')
        bed=np.memmap(R/'in.f32',mode='r',dtype='f',shape=(3360*3840,4))[ix,0]
        h=np.fromfile(R/'cache/1036.bin','e').reshape(-1,4)[:,0].astype('f')+6.5
        x=ix%3840/12-40.;y=ix//3840/12-128.
        ref=6.275+sat((x-29.)*.01)*.985-sat((y-68.)/52.)*.47
        ok=(y>-.61*x+31.)&(y<85.-.48*x)&(x>-13.)&(x<149.)&(bed>ref-.372)&(bed<ref+.463)
        # Do not seed shingle on top of the independent boulder obstacles.
        margin=height(x,y)-bed
        ok&=margin>-.023
        sample=rr.random(len(x))
        for j in [0,1]:
            keep=ok&(sample>.083*j)&(sample<[.083,.106][j])
            if j:keep&=(bed>=h-.15)&(margin<.124)&(read('water',x,y)>-1.04)
            n=keep.sum()
            w=rr.uniform(*[(.069,.289),(.261,.653)][j],n)
            sz=w*rr.uniform(.378,.752,n)
            xo=x[keep];yo=y[keep];zo=bed[keep]+sz*rr.uniform(.184,.591,n)
            batch('Washed shingle • '+str(j),lib,np.c_[xo,yo,zo],rr.integers(0,len(lib),n),
                  np.c_[w,w*rr.uniform(.537,1.,n),sz],rr.uniform(-pi,pi,n),rr.uniform(-.41,.41,(n,2)))
    # Steeper bank returns at the bridge and the foundations on the outer bend.
    r0=np.random.default_rng(2244)
    x,y=r0.uniform(*[(-87.,76.),(176.,297.)][k-1],79100),r0.uniform(*[(154.,456.),(-136.,-3.)][k-1],79100)
    z=height(x,y)
    grade=np.hypot(height(x+.46,y)-height(x-.46,y),height(x,y+.46)-height(x,y-.46))
    low=z-read('level',x,y)
    valid=(read('water',x,y)<10.2)&(low>-.19)&(low<5.39)&(read('road',x,y)>.157)
    valid&=(grade>.12)&(r0.random(len(x))<.593+variation(x,y)*.57)
    if k==2:valid|=(z<14.33)&(z>8.67)&(np.abs((x-225)*.589-(y+47.75)*.808)>3.)&(np.hypot(x-225,y+47.75)<27.)&(grade>.19)
    x,y,z=x[valid],y[valid],z[valid]
    w=r0.uniform(.54,1.72,len(x))
    batch('Stone banks • dressed slope',lib,np.c_[x,y,z+w*.31],r0.integers(0,len(lib),len(x)),
          np.c_[w,w*r0.uniform(.53,.98,len(x)),w*r0.uniform(.55,1.06,len(x))],r0.uniform(-pi,pi,len(x)),r0.uniform(-.526,.514,(len(x),2)))
    # Loose angular rubble protects the fields and traffic lanes. Match the
    # elevation contour instead of laying the same courses around every bend.
    for j in [0,1,2]:
        if k==1 and j==2:continue
        n=[440000,520000,620000][j]
        bounds=[(-69.,155.,356.,678.),(-61.,253.,-83.,159.)][k-1]
        x=r(*bounds[:2],n);y=r(*bounds[2:],n)
        level=read('level',x,y);z=height(x,y)
        d=np.hypot(x-cam[0],y-cam[1])
        tz=z-level
        keep=(tz>-.087)&(tz<2.35)&(read('water',x,y)<6.79)&(read('road',x,y)>.29)
        keep&=(y<cam[1]+8.)
        if j==2:keep&=d<65.
        x=x[keep];y=y[keep];z=z[keep];d=d[keep];tz=tz[keep]
        n=len(x)
        dx=height(x+.49,y)-height(x-.49,y)
        dy=height(x,y+.49)-height(x,y-.49)
        slope=np.hypot(dx,dy)
        mass=sat((slope-.043)*3.4)
        gain=variation(x*2,y*2)
        if j==0:
            ok=(r(0,1,n)<((mass*.116+.003)*(.94+.763*gain)))&(tz<2.16+.657*gain)
        elif j==1:ok=(r(0,1,n)<(.29*mass+.094+.237*gain))&(tz<1.659+.376*gain)
        else:ok=(r(0,1,n)<(.81+.18*gain))&(tz<1.917+.377*gain)
        x=x[ok];y=y[ok];z=z[ok];tz=tz[ok];mass=mass[ok];n=len(x)
        w=r(*[(.497,1.19),(.231,.636),(.078,.305)][j],n)
        sz=w*r(.41,.956,n)
        h=z+sz*r(.197,.562,n)-.038
        theta=np.arctan2(dy[ok],dx[ok])+pi*.5+rng.normal(0,.51,n)
        angles=np.column_stack([r(-.45,.45,n)+mass*.194,r(-.4,.42,n)])
        batch('Riprap • '+str(j),lib,np.c_[x,y,h],rng.integers(0,len(lib),n),np.c_[w,w*r(.51,1.01,n),sz],theta,angles)
        print('Riprap',n,flush=True)
def compact(x,y,mask):
    # Regular grid with an irregular boundary. All faces are stable over time.
    f=grid(x.shape[1],x.shape[0])
    idx=np.where(mask.ravel())[0]
    dense=np.full(mask.size,-1,'i')
    dense[idx]=np.arange(len(idx))
    f=dense[f]
    return idx,f[f.min(axis=1)>=0]
def distant(mat):
    y,x=np.mgrid[234:693:.206,-94:152:.206].astype('f')
    mask=read('water',x,y)<6.5
    sel,f=compact(x,y,mask)
    x=x.ravel()[sel];y=y.ravel()[sel]
    z=read('level',x,y)+.026
    v=np.c_[x,y,z].astype('f')
    data=mesh('Channel • aerial view',v,f,mat)
    o=obj('Flåmselvi • railway bend',data);pin(o)
    vel=np.c_[-np.cos((y-569)*.015),np.full(len(x),1.32),np.zeros(len(x))]
    attr(data,'depth',np.clip((z-height(x,y))+.773,.02,1.12))
    attr(data,'flow',vel,'FLOAT_VECTOR')
    # An advected band-limited random sea. The finite sample pitch is 0.206m.
    # Keep the shortest waves off the mesh and evaluate them in the material.
    rng=np.random.default_rng(895384)
    data0=rng.standard_normal((768,768))
    k=np.fft.fftfreq(768)
    K=np.hypot(k[:,None],k[None,:])
    g=np.fft.ifft2(np.fft.fft2(data0)*np.exp(-41.*K*K)).real
    g=(g/np.std(g)).astype('f')
    def sample(u,v):
        i=np.floor(u).astype('i');j=np.floor(v).astype('i')
        s=u-i;t=v-j
        a=g[j%768,i%768]*(1-s)+g[j%768,(i+1)%768]*s
        b=g[(j+1)%768,i%768]*(1-s)+g[(j+1)%768,(i+1)%768]*s
        return (a*(1-t)+b*t).astype('f')
    a=sample(x*.246,y*.237)
    b=sample(x*.833+61,y*.661+53)
    X=x+.152*b;Y=y+.193*a
    def move(frame):
        t=(frame-853)/24.
        k=(X+t*.831);h=Y-t*1.51
        s=.032*sample(1.83*k+.38*h,2.41*h-.29*k)
        s+=.019*sample(3.74*X+.61*Y+3.46*t,4.016*Y-1.41*X-7.36*t)
        s+=.013*sample(5.93*X-.38*Y+.861*t,5.55*Y-2.05*X-7.398*t)
        s*=np.clip(.86-.147*a+.091*b,.35,1.38)
        v[:,2]=z+s
        attr(data,'foam',np.clip(s*.779+.02+.054*a+.035*b,0.,.62))
        data.vertices.foreach_set('co',v.ravel());data.update()
    return move
def spray():
    """Small foam lenses and lifted parcels generated in breakers.py."""
    n=Material('Breaking crests • backscatter',(.81,.88,.86),.259)
    n.bs('IOR',1.334);n.bs('Transmission Weight',.248)
    n.bs('Emission Color',(.32,.45,.52));n.bs('Emission Strength',.186)
    n.m.cycles.emission_sampling='NONE'
    fade=n.N('BsdfTransparent')
    n.set(fade,0,(.974,.981,.987))
    n.set(n.out,'Surface',n.shader(.229,n.b.outputs[0],fade.outputs[0]))
    material=n.finish()
    bm=bmesh.new()
    bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1)
    bm.verts.index_update()
    corona=np.array([tuple(v.co) for v in bm.verts],'f')
    faces=np.array([[v.index for v in a.verts] for a in bm.faces],'i')
    bm.free()
    o=None
    def tick(f):
        nonlocal o
        p=np.fromfile(R/f'suds/{f:04d}.f32','f').reshape(-1,9)
        free=p[:,8]>.5
        # Render loose froth as flat millimetric lenses. Large round white
        # balls among the darker currents read as stationary stones.
        widths=p[:,7]*sat(p[:,6]*15)*np.where(free,.671,.428)
        if os.getenv("RIFFLE")=="2":widths*=np.where(free,.907,.865)
        velocity=p[:,3:6]
        speed=np.linalg.norm(velocity,axis=1)
        unit=velocity/np.maximum(.074,speed[:,None])
        stretch=(unit@corona.T)*np.where(free,.0036,.0053)[:,None]
        vertices=corona[None,:,:]*widths[:,None,None]+velocity[:,None,:]*stretch[:,:,None]
        vertices[~free,:,2]*=.315
        vertices[~free,:,2]-=.0022
        vertices+=p[:,None,:3]
        tri=faces[None,:,:]+np.arange(len(p),dtype='i')[:,None,None]*len(corona)
        me=mesh('Skimming spray',vertices.reshape(-1,3),tri.reshape(-1,3),material)
        if o:
            old=o.data;o.data=me;bpy.data.meshes.remove(old)
        else:
            o=obj('Tiny air pockets • Flåmselvi',me);o.visible_shadow=False
    return tick
def reach(mat):
    ny,nx=3360,3840
    idx=np.fromfile(R/'active.i32','i')
    keep=np.zeros(ny*nx,'?')
    keep[idx]=True
    m=keep.reshape(ny,nx)
    ix,faces=compact(m,m,m)
    assert np.array_equal(idx,ix)
    arr=np.memmap(R/'in.f32',mode='r',dtype='f',shape=(ny*nx,4))
    bed,level,_,_=arr[idx].T
    x=(idx%nx).astype('f')/12-40.;y=(idx//nx).astype('f')/12-128.
    v=np.c_[x,y,level]
    data=mesh('Glide • Flåmselvi',v,faces,mat)
    o=obj('Flåmselvi • bend towards Lunden',data);pin(o)
    # Exact shallow riverbed, shared with the flow solver at 1/12 m pitch.
    # A coarse DEM alone leaves a sawtooth between the last dry and wet cells.
    top=np.minimum(bed-.009,height(x,y)+.007)
    shore=(level-bed<.76)&(level-bed>-.7)
    use=faces[shore[faces].all(axis=1)]
    ids=np.unique(use);reorder=np.empty(len(x),'i');reorder[ids]=np.arange(len(ids))
    me=mesh('Flåmselvi • gravel at the normal water mark',np.c_[x[ids],y[ids],top[ids]],reorder[use],cobbles())
    pin(obj('Submerged bars and beaches',me))
    phase=phase_at(x,y)
    spindrift=spray()
    patch=np.fromfile(R/'suds/patch.i32','i')
    vel=np.zeros((len(x),3),'f')
    def move(f):
        path=R/f'cache/{f:04d}.bin'
        z,u,w,a=np.fromfile(path,'e').reshape(-1,4).astype('f').T
        z+=6.5
        d=z-bed
        vel[:,0]=u;vel[:,1]=w
        r=undulations(f,x,y,d,u,w,a,phase)
        # Beyond dry shoreline, bury the proxy under the embankment.
        z+=r
        dry=d<.0001
        z[dry]=np.minimum(bed[dry]-.029,top[dry]-.026)
        v[:,2]=z
        attr(data,'depth',d)
        attr(data,'flow',vel,'FLOAT_VECTOR')
        foam=1.677*a+np.maximum(0.,r-.058)*1.931
        foam[patch]+=np.fromfile(R/f'suds/{f:04d}.i8','i1')/171.
        attr(data,'foam',sat(foam))
        spindrift(f)
        data.vertices.foreach_set('co',v.ravel());data.update()
    return move
def build(k,pos):
    banks(k,pos)
    mat,tick=water()
    move=reach(mat) if k==2 else distant(mat)
    def animate(f):move(f);tick(f)
    return animate

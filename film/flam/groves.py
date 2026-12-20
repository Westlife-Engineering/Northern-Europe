"""Orchard, young silver birch, oak, riparian alder and privet.

Grow a trunk and clusters for each tree, then build folded leaves. The deformed
geometry, rather than a camera-facing silhouette, supplies the indirect light.
"""
from .common import *
from .stands import *
from .ground import read,height
from .carpentry import pin,Assembly

@lru_cache
def foliage():
    n=Material('Foliage • chlorophyll and transmittance')
    hue=n.get('pigment','Color')
    p=n.pos
    detail=n.noise(p,71,1,.52)
    random=n.N('ObjectInfo').outputs['Random']
    patch=n.noise(p,.53,3,.61)
    warm=n.mix(n.range(random,.06,.98,.02,.23),hue,(.18,.246,.042))
    v=n.op('MULTIPLY',n.range(detail,.19,.79,.81,1.18),n.range(patch,.32,.77,.68,1.21))
    tint=n.mix(1.,warm,v,'MULTIPLY')
    n.bs('Base Color',tint)
    n.bs('Specular IOR Level',n.range(detail,.23,.63,.065,.315))
    n.bs('Roughness',n.range(detail,.25,.75,.34,.65))
    n.bs('Subsurface Weight',0.)
    tr=n.N('BsdfTranslucent')
    n.set(tr,'Color',n.mix(1.,tint,(1.45,1.36,1.13),'MULTIPLY'))
    leaf=n.shader(.29,n.b.outputs[0],tr.outputs[0])
    lum=n.N('Emission');n.set(lum,'Color',tint);n.set(lum,'Strength',.139)
    out=n.N('AddShader');n.set(out,0,leaf);n.set(out,1,lum.outputs[0])
    n.set(n.out,'Surface',out.outputs[0]);n.m.cycles.emission_sampling='NONE'
    return n.finish()
@lru_cache
def bark(tint):
    n=Material('Growth • '+tint)
    p=n.N('TexCoord').outputs['Object']
    uv=n.vec('MULTIPLY',p,(2.8,2.8,1.18))
    a=n.ph('bark_willow',uv,'BOX')
    v=n.noise(n.vec('MULTIPLY',p,(1.,1.,6.)),4.7,4,.67)
    col=n.mix(.86,tint,n.range(a,.009,.34,.39,1.53),'MULTIPLY')
    if tint=='ccbaa4':col=n.mix(n.range(v,.541,.717),col,'383635')
    n.bs('Base Color',col)
    n.bs('Normal',n.bump(a,.58,.011))
    n.bs('Roughness',.72)
    return n.finish()
class Breeze:
    def __init__(self):self.animated=[]
    def add(self,m,h,sensitivity=1.):
        p=coords(m)
        xy=p[:,0]*.91+p[:,1]*.53
        w=sat((p[:,2]+.031)/h)
        anchoring=w*w*(3-2*w)
        phase=xy*1.236+p[:,2]*.31+len(self.animated)*.827
        subtle=np.sin(p[:,0]*5.1-p[:,1]*.72)
        amp=sensitivity*anchoring
        self.animated.append((m,p,phase,amp,subtle))
    def __call__(self,f):
        t=f/24.
        for i,(m,p,phase,amp,w) in enumerate(self.animated):
            slow=.45*np.sin(t*1.65-i*.4)+.21*np.sin(t*.73+i*.99)
            a=(.46*np.sin(phase-t*2.97)+slow+.17*np.sin(phase*2.16-t*6.5+w))*amp
            v=p.copy()
            v[:,0]+=a*.79
            v[:,1]+=a*.51+amp*.06*np.sin(t*5.22+phase*1.38)
            v[:,2]+=.082*a*w
            m.vertices.foreach_set('co',v.ravel());m.update()

def leaves(centres,unit,longs,width,colors,rot,high=True):
    """Midrib, two planes on the fold, pointed tip. Centred on each twig."""
    cnt=len(centres)
    a,b=triad(unit)
    side=(np.cos(rot)[:,None]*a+np.sin(rot)[:,None]*b)*width[:,None]*.5
    base=centres
    axis=unit*longs[:,None]
    v=nrm(np.cross(axis,side))*longs[:,None]
    if high:
        p=np.stack([base,base+axis*.371+side-v*.073,base+axis*.53+v*.021,
                 base+axis*.342-side-v*.068,base+axis*.772+side*.703-v*.074,
                 base+axis*.789-side*.687-v*.076,base+axis-v*.176],axis=1)
        f=np.array([[0,2,1],[3,2,0],[2,4,1],[3,5,2],[6,4,2],[2,5,6]],'i')
    else:
        p=np.stack([base,base+axis*.36+side,base+axis-v*.12,base+axis*.45-side-v*.129],axis=1)
        f=np.array([[0,2,1],[3,2,0]],'i')
    F=(f[None,:,:]+(np.arange(cnt,dtype='i')*p.shape[1])[:,None,None]).reshape(-1,3)
    c=np.column_stack([colors,np.ones(len(colors),'f')])
    return p.reshape(-1,3),F,np.repeat(c,p.shape[1],axis=0)
def canopy(name,p,f,c):
    m=mesh(name,p,f,foliage(),True)
    attr(m,'pigment',c,'FLOAT_COLOR')
    return m

def privet(i):
    rng=np.random.default_rng(23135+351*i)
    # Build one running metre, clipped on three sides, with less perfect ends.
    n=2720
    u=rng.uniform(-.55,.55,n);h=rng.uniform(.028,1.,n)
    s=rng.choice([-1.,1.],n)
    x=.44*s
    z=h*1.27
    up=h>.756
    x[up]=rng.uniform(-.46,.46,up.sum())
    z[~up]/=.756
    z[up]=1.275
    center=np.column_stack([x,u,z])
    center+=rng.normal(size=center.shape)*[.049,.018,.034]
    tips=(rng.random(n)<.056)&up
    center[tips,2]+=rng.uniform(.039,.136,tips.sum())
    normals=np.column_stack((s*(~up),u*0,up.astype('f')))
    c=rng.uniform(-.21,.18,n)
    leafbase=np.repeat(center,6,0)
    leafbase+=rng.normal(size=leafbase.shape)*[.032,.054,.037]
    direction=nrm(rng.normal(size=leafbase.shape)*(.62,.71,.48)+np.repeat(normals,6,0)*.76+[0,0,.484])
    size=rng.uniform(.027,.068,len(leafbase))
    tone=sat(.17+np.repeat((z/1.29)**2*.42+c,6)+rng.uniform(-.29,.257,len(leafbase)))
    cols=np.array([.009,.027,.008])+tone[:,None]*[.081,.122,.018]
    p,f,co=leaves(leafbase,direction,size,size*rng.uniform(.415,.834,len(leafbase)),cols,rng.uniform(-1.04,1.04,len(leafbase)),True)
    return canopy('Privet • clippings',p,f,co)

# Walk-by privet. All distances in metres. The orchard and the long shots
# keep their existing meshes and random-number sequences.
@lru_cache
def _privet_finish():
    m=Material('Lunden • clipped hedge, glossy mature leaves')
    hue=m.get('pigment','Color')
    patch=m.noise(m.pos,1.7,3,.62)
    grain=m.noise(m.pos,119,1,.55)
    value=m.op('MULTIPLY',m.range(patch,.27,.69,.69,1.19),m.range(grain,.25,.76,.86,1.12))
    pigment=m.mix(1.,hue,value,'MULTIPLY')
    m.bs('Base Color',pigment)
    m.bs('Roughness',m.range(patch,.35,.74,.58,.39))
    m.bs('Specular IOR Level',m.range(grain,.27,.75,.067,.227))
    tr=m.N('BsdfTranslucent')
    m.set(tr,'Color',m.mix(1.,pigment,(1.41,1.34,1.08),'MULTIPLY'))
    m.set(m.out,'Surface',m.shader(.248,m.b.outputs[0],tr.outputs[0]))
    return m.finish()

def _pigmented(name,p,f,tint):
    m=mesh(name,p,f,_privet_finish())
    attr(m,'pigment',tint,'FLOAT_COLOR')
    return m

def _spray(i):
    """Grow opposite pairs along a small fork. Nodes, petioles and leaf tips
    all move with the same fork. A few uncut leaders rise above the shears.
    """
    rng=np.random.default_rng(91908+37*i)
    young=i>=24
    n=2 if young else 4
    az=2*pi*np.arange(n)/n+rng.uniform(-.26,.26,n)
    xy=polar(az)
    rot=np.column_stack((-xy[:,1],xy[:,0],np.zeros(n)))
    s=rng.uniform(.023,.048,n)
    h=rng.uniform(.063,.095,n)
    if young:
        h=np.array([rng.uniform(.154,.202),rng.uniform(.091,.137)])
        s[0]=.008
    seg=7 if young else 5
    u=np.linspace(0.,1.,seg+1)[None,:,None]
    axis=(s[:,None]*xy+h[:,None]*np.array([0.,0.,1.]))
    # A slightly arched leader and short lateral forks.
    stem=axis[:,None,:]*u+(rot*rng.uniform(-.026,.026,(n,1)))[:,None,:]*u*(1-u)
    stem+=rng.normal(size=stem.shape)*[.0019,.0016,.00087]*u
    for k in range(1,n):
        stem[k,1:]+=stem[0,1]*.316
    A=stem[:,:-1].reshape(-1,3)
    B=stem[:,1:].reshape(-1,3)
    d=nrm(B-A)
    # Opposite pairs, the next node offset by approximately a quarter turn.
    node=np.tile(np.arange(seg),n)
    c=(node+.5)/seg
    theta=node*pi*.5+np.repeat(rng.uniform(0,2*pi,n),seg)+rng.normal(0.,.24,n*seg)
    a,b=triad(d)
    radial=a*np.cos(theta)[:,None]+b*np.sin(theta)[:,None]
    phi=rng.uniform(-.038,.69,len(d))+.42*c**2
    unit=nrm(np.repeat((np.sin(phi)[:,None]*d),2,0)
             +np.tile([[1.],[-1.]],(len(d),1))*np.repeat(np.cos(phi)[:,None]*radial,2,0)
             +rng.normal(0.,.135,(len(d)*2,3)))
    leafbase=np.repeat(.07*A+.93*B,2,0)
    length=np.repeat(rng.uniform(.025,.044,len(d))*(1.-.24*c**3),2)*rng.uniform(.866,1.12,len(unit))
    if young:length*=.912
    width=length*rng.uniform(.35,.554,len(unit))
    palette=np.array([[.013,.039,.009],[.026,.065,.012],[.051,.093,.017],[.072,.122,.019]])
    hue=palette[i//8].copy()
    hue*=rng.uniform(.79,1.19)*np.array([rng.uniform(.835,1.161),1.,rng.uniform(.78,1.27)])
    col=hue[None,:]*rng.uniform(.704,1.245,(len(unit),1))
    col+=np.repeat(c**3,2)[:,None]*np.array([.032,.028,.003])
    if i%6==2:col[[1,4]]*=np.array([2.37,1.117,.75])
    p,f,tint=leaves(leafbase,unit,length,width,col,rng.normal(0.,.35,len(unit)),True)
    # Slightly lighter folds and a dark leaf base. Slender tapered twigs.
    tint.reshape(-1,7,4)[:,:,:3]*=np.array([.61,.92,1.17,.98,1.01,1.,.83])[None,:,None]
    r0=(.00134-.00083*c)[:,None,None]
    r1=(.00123-.00087*c)[:,None,None]
    th=np.arange(3)*2*pi/3
    rim=a[:,None,:]*np.sin(th)[None,:,None]+b[:,None,:]*np.cos(th)[None,:,None]
    rods=np.concatenate((A[:,None,:]+r0*rim,B[:,None,:]+r1*rim),axis=1)
    index=np.array([[0,1,3],[3,1,4],[1,2,4],[4,2,5],[2,0,5],[5,0,3]],'i')
    j=index[None,:,:]+(len(p)+6*np.arange(len(A)))[:,None,None]
    tc=np.repeat(np.array([[.055,.037,.012,1.]])+c[:,None]*[.026,.051,.004,0.],6,0)
    return _pigmented('Lunden • new shoots' if young else 'Lunden • paired leaves',
                      np.vstack((p,rods.reshape(-1,3))),np.vstack((f,j.reshape(-1,3))),np.vstack((tint,tc)))

class _Row:
    def __init__(self,start,bend,end,radius):
        a,b,c=(np.asarray(v,'d') for v in (start,bend,end))
        h=b-a
        k=c-b
        self.p0=a
        self.p1=b
        self.p2=c
        self.u=h/np.linalg.norm(h)
        self.v=k/np.linalg.norm(k)
        self.corner=np.linalg.norm(h)
        self.length=self.corner+np.linalg.norm(k)
        self.r=radius
        self.near=bend[1]<216.
        s=np.linspace(0.,self.length,round(self.length*42))
        self.station=s
        x,y,t=self.place(s,.465)
        self.dist=np.r_[0.,np.cumsum(np.hypot(np.diff(x),np.diff(y)))]
    def place(self,s,w):
        j=s-self.corner
        # Quadratic fillet, tangent to the two property lines.
        a=np.where(j<-self.r,j,np.where(j>self.r,0.,-np.square(self.r-j)/(4*self.r)))
        b=np.where(j<-self.r,0.,np.where(j>self.r,j,np.square(self.r+j)/(4*self.r)))
        t=sat(.5+j/(2*self.r))
        u=(1.-t)*self.u[0]+t*self.v[0]
        v=(1.-t)*self.u[1]+t*self.v[1]
        theta=np.arctan2(-u,v)
        return (self.p1[0]+a*self.u[0]+b*self.v[0]+w*np.cos(theta),
                self.p1[1]+a*self.u[1]+b*self.v[1]+w*np.sin(theta),theta)
    def sample(self,rng,rho):
        return np.interp(rng.uniform(0.,self.dist[-1],round(rho*self.dist[-1])),self.dist,self.station)
    def contour(self,s):
        # Smooth between the lower hedge of the driveway and the east face.
        z=.801 if self.near else .921+sat(.5+(s-self.corner)*.72)*.075
        return (z+.023*np.cos(1.192*s+.64)+.021*np.sin(.617*s-.83)
                +.013*np.sin(3.96*s)+.006*np.sin(11.7*s))
    def width(self,s):
        return .451+.017*np.sin(3.74*s)+.019*np.cos(1.185*s)+.009*np.sin(8.63*s)
    def density(self,s):
        # Fixed for the entire camera path and every render chunk.
        if self.near:return .44+.56*sat((s-self.length+6.)*.355)
        return .46+.54*sat((16.-abs(s-self.corner))*.129)

def _wood(row,rng):
    """A sparse skirt of low stems beneath a porous, uneven dark interior."""
    st=np.linspace(0.,row.length,round(row.length*15))
    k=np.array([-.61,-.82,-.91,-.96,-.98,-.93,-.72,-.29,.29,.72,.93,.98,.96,.91,.82,.61])
    high=np.array([.253,.308,.387,.474,.587,.693,.794,.835])
    high=np.r_[high,high[::-1]]
    sh=(len(st),len(high))
    s=np.repeat(st[:,None],len(high),1)+rng.uniform(-.026,.026,sh)
    w=k*(row.width(s)-.164+rng.normal(0.,.021,sh))
    x,y,_=row.place(s,w)
    z=height(x,y)+row.contour(s)*high+rng.normal(0.,.021,sh)+.016*np.sin(st[:,None]*6.12)
    xyz=np.stack((x,y,z),2)
    pp=np.concatenate((xyz,xyz[:,:1]),1).reshape(-1,3)
    inside=solid('Lunden • privet shade','0b1d09',.895)
    obj('Lunden • privet interior',mesh('Lunden • privet interior',pp,grid(len(k)+1,len(st)),inside))
    st=np.arange(.071,row.length,.344)
    st+=rng.uniform(-.124,.124,len(st))
    m=5
    s=np.repeat(st,m)
    x,y,_=row.place(s,rng.normal(.01,.086,len(s)))
    base=np.column_stack((x,y,height(x,y)-.073))
    x,y,_=row.place(s+rng.uniform(-.143,.143,len(s)),rng.uniform(-.192,.232,len(s)))
    split=np.column_stack((x,y,height(x,y)+rng.uniform(.156,.286,len(s))))
    x,y,_=row.place(s+rng.uniform(-.234,.234,len(s)),rng.uniform(-.27,.29,len(s)))
    top=np.column_stack((x,y,height(x,y)+rng.uniform(.423,.752,len(s))))
    x,y,_=row.place(s+rng.uniform(-.206,.206,len(s)),rng.uniform(.263,.39,len(s)))
    side=np.column_stack((x,y,height(x,y)+rng.uniform(.195,.414,len(s))))
    d=rng.uniform(.009,.031,len(s))
    rods=poles('Lunden • stool and basal branches',np.vstack((base,split,split)),np.vstack((split,top,side)),
               np.r_[d,d*.68,d*.338],np.r_[d*.685,d*.178,d*.116],bark('4b3625'),5)
    obj('Lunden • stool and basal branches',rods)
    # Short exposed forks visible where the hedge was pruned near the base.
    k=rng.uniform(-1.,1.,len(s))
    x,y,_=row.place(s+k*.201,rng.uniform(.33,.412,len(s)))
    twigs=np.column_stack((x,y,height(x,y)+rng.uniform(.186,.372,len(s))))
    fork=.69*twigs+.31*split
    x,y,_=row.place(s+k*.064,rng.uniform(.327,.408,len(s)))
    tip=np.column_stack((x,y,twigs[:,2]+rng.uniform(.035,.096,len(s))))
    rods=poles('Lunden • low forks',np.vstack((split,fork)),np.vstack((twigs,tip)),
               np.r_[d*.294,d*.119],np.r_[d*.11,d*.053],bark('6b533d'),4)
    obj('Lunden • low forks',rods)

def _crowns(row,rng):
    def clumps(zone,count):
        s=row.sample(rng,count)
        n=len(s)
        U=rng.uniform
        N=rng.normal
        density=row.density(s)
        q=U(.038,1.,n)
        energy=.84+.18*np.cos(7.71*s+q*1.34)+.11*np.sin(s*13.745-8.16*q)
        young=zone=='leader'
        if zone in ('face','rear'):
            # Broken outlines at the first forks. Low arching twigs shelter
            # soil in some places and leave open root windows in others.
            arch=(.12+.04*np.sin(6.154*s)+.073*np.sin(2.576*s+.77)
                  +.036*np.sin(13.4*s)+.119*sat((np.cos(3.748*s-.88)-.536)*1.906))
            chance=density*sat((q-arch+.013)*7.43)
            # Drooping outer twigs on the sheltered side of each root window.
            chance=np.maximum(chance,.22*density*sat((q-.076)*9.36))
            if zone=='rear':chance*=sat((row.width(s)-.37)*14)
            w=(row.width(s)-.061-.076*sat((.29-q)*4.3)-.056*sat((q-.753)*4.8)**2
               +.011*np.cos(s*9.151+8.16*q)+N(0.,.026,n))
            if zone=='rear':w*=-1.
            h=q*(row.contour(s)-.089)
            tilt=np.clip(N(1.077+.523*(1.-q),.311,n),.04,2.37)
        else:
            w=U(-.379,.379,n)
            rim=abs(w)/.38
            h=row.contour(s)-.052-.064*rim**3+N(0.,.016,n)
            tilt=np.abs(N(.261,.281,n))
            q=np.ones(n)
            chance=density*(.75+.44*energy if young else 1.)
        x,y,theta=row.place(s,w)
        z=h+height(x,y)
        az=theta+N(0.,.613,n)+(pi if zone=='rear' else 0.)
        if zone not in ('face','rear'):az=U(-pi,pi,n)
        pos=np.column_stack((x,y,z))
        sc=U(.854,1.213,n)*(1.31-.31*density)
        if young:
            # A few uncut tips grow in small, uneven groups after trimming.
            patch=.5+.32*np.cos(s*3.77)+.21*np.cos(s*11.84+.26)+.12*np.sin(s*19.6)
            sc*=U(.681,1.079,n)*(.87+.479*patch)
            chance*=.47+.86*patch
        # Fresh growth gathers around some stools, with shade at their feet.
        rank=.37*q+.41*sat((q-.728)*3.68)+U(-.25,.29,n)+.172*np.sin(3.09*s+q)
        tone=np.select([rank>.724,rank>.306],[2,1],default=0)
        if young:tone[:]=3
        var=8*tone+rng.integers(0,8,n)
        keep=U(0.,1.,n)<=chance
        return np.column_stack((pos,az,tilt,sc,var,q))[keep]
    parts=[clumps('face',386),clumps('rear',95),clumps('top',223),clumps('leader',8.67)]
    if row.near:
        # The camera grazes the free, round end of the opposite hedge.
        count=624
        station=np.full(count,row.length)
        xx,yy,theta=row.place(station,0.)
        theta+=rng.uniform(0.,pi,count)
        top=rng.random(count)<.194
        radius=np.where(top,.382*np.sqrt(rng.random(count)),rng.normal(.369,.028,count))
        x=xx+radius*np.cos(theta)
        y=yy+radius*np.sin(theta)
        q=np.where(top,1.,rng.uniform(.144,.993,count))
        z=height(x,y)+q*(row.contour(station)-.078)+rng.normal(0.,.017,count)
        az=theta+rng.normal(0.,.463,count)
        tilt=rng.normal(1.31-q*.23,.345,count)*np.where(top,.29,1.)
        size=rng.uniform(.87,1.22,count)
        variant=rng.integers(0,8,count)+8*np.clip((q*2.697+rng.uniform(-.41,.28,count)).astype('i'),0,2)
        parts.append(np.column_stack((x,y,z,az,tilt,size,variant,q)))
    return np.vstack(parts)

class _HedgeWind:
    """Rooted forks and short tufts driven by the meadow pressure field.

    Use an equivalent cantilever under a lumped leaf load at 0.74 L. Fit
    the secant rotation of a straight, inextensible fork, with its foot
    planted in the older wood. No per-frame random numbers or integration.
    """
    def __init__(self):
        self.layers=[]
        self.gain=max(0.,min(2.,float(os.getenv('PRIVET_WIND','1.'))))
    def grow(self,lib,cloud,rng,sedge=False):
        from .breeze import _Response,_Mode,_shelter
        from types import SimpleNamespace
        p=np.asarray(cloud[:,:3],'f')
        az,tilt,scale,idx,exposure=np.asarray(cloud[:,3:],'f').T
        name='Pavement • rooted weeds' if sedge else 'Lunden • hedge tips'
        ob=batch(name,lib,p,idx,scale,az,np.column_stack((0.*az,tilt)))
        if self.gain==0:return
        n=len(p)
        if sedge:
            mode=_Mode(p,.076*scale,np.full(n,.211,'f'),exposure=.66)
            mode.mean_angle*=.58
        else:
            new=idx>=24
            length=scale*np.where(new,.173,.085)
            area=scale**2*np.where(new,.0022,.0037)
            # Assumed stiffness and mass of the exposed spray, including the
            # extra resistance and contact damping inside the clipped layer.
            ei=np.where(new,.00126,.000649)*scale**2.82*rng.uniform(.71,1.29,n)
            mass=np.where(new,.00247,.00377)*scale**2.51
            wind=(1.88*_shelter(p[:,0],p[:,1])*(.457+.543*exposure)*np.where(new,1.16,.981))
            lever=.74*length
            load=.5*1.216*wind*wind*area
            theta=load*lever*lever/(3*ei)
            freq=np.sqrt((3*ei/lever**3)/mass)/(2*pi)
            mode=SimpleNamespace(top=1.,hz=freq,zeta=np.where(new,.217,.366),mean_angle=theta)
        response=_Response(p,mode)
        rest=np.column_stack((np.zeros(n,'f'),tilt,az))
        self.layers.append((ob.data,response,rest,np.cos(az),np.sin(az),np.cos(tilt)))
    def __call__(self,f):
        for me,response,rest,c,s,ct in self.layers:
            x,y=response.angle(f/24.)
            rot=rest.copy()
            rot[:,0]+=self.gain*(s*x-c*y)*ct
            rot[:,1]+=self.gain*(c*x+s*y)
            attr(me,'rotation',rot,'FLOAT_VECTOR')
            me.update()

def _verge_height():
    """Top envelope of the actual lane, shoulder, and pasture triangles."""
    from mathutils.bvhtree import BVHTree
    V=[];F=[];nv=0
    for name in ('Lanes • lane','Lanes • tarmac','Pastures and gravel beds'):
        ob=bpy.data.objects.get(name)
        if ob is None:continue
        m=ob.data
        xyz=coords(m)
        keep=(xyz[:,0]>82.)&(xyz[:,0]<110.)&(xyz[:,1]>200.)&(xyz[:,1]<249.)
        m.calc_loop_triangles()
        faces=np.empty((len(m.loop_triangles),3),'i')
        m.loop_triangles.foreach_get('vertices',faces.ravel())
        faces=faces[np.any(keep[faces],1)]
        sub,idx=np.unique(faces.ravel(),return_inverse=True)
        V.append(xyz[sub]);F.append(idx.reshape(-1,3)+nv);nv+=len(sub)
    if not nv:return lambda x,y:height(x,y)+.012
    bvh=BVHTree.FromPolygons(np.vstack(V).tolist(),np.vstack(F).tolist(),all_triangles=True)
    def z(x,y):
        shape=x.shape
        v=height(x,y)+.012
        out=v.ravel()
        for i,(xx,yy) in enumerate(zip(x.ravel(),y.ravel())):
            pt=bvh.ray_cast((xx,yy,16.),(0.,0.,-1.),7.)[0]
            if pt is not None:out[i]=max(out[i],pt.z)
        return out.reshape(shape)
    return z

@lru_cache
def _soil():
    m=Material('Lunden • gaps and chipped asphalt')
    p=m.pos
    v=m.noise(p,94.,3,.713)
    big=m.noise(p,26.3,2,.64)
    fac=m.get('shoulder')
    base=m.ramp(big,[(.276,'221d17'),(.557,'473929'),(.73,'797359')])
    tone=m.mix(fac,'12120c',base)
    tint=m.mix(1.,tone,m.range(v,.34,.76,.522,1.606),'MULTIPLY')
    m.bs('Base Color',tint)
    m.bs('Roughness',.88)
    m.bs('Specular IOR Level',.079)
    m.bs('Normal',m.bump(v,.63,.006))
    return m.finish()

def _root_edge(row,z,rng):
    """Black loam in the gap, giving way to a broken gravel lip."""
    t=np.linspace(.002,row.dist[-1]-.002,round(row.dist[-1]*59))
    s=np.interp(t,row.dist,row.station)
    n=len(s)
    v=np.array([-.32,-.08,-.014,.012,.047,.083,.101])
    w=row.width(s)[:,None]+v[None,:]
    w+=.016*np.sin(13.44*s[:,None])+.014*np.cos(4.56*s[:,None])
    w+=rng.uniform(-.013,.013,w.shape)
    w[:,-1]=np.minimum(.586,w[:,-1]+.009)
    x,y,_=row.place(s[:,None],w)
    h=z(x,y)
    h+=np.array([.003,.006,.009,.005,.0045,.001,.0004])
    h+=rng.uniform(-.0024,.0043,h.shape)
    h[:,-1]-=.012
    p=np.column_stack((x.ravel(),y.ravel(),h.ravel()))
    me=mesh('Lunden • broken edge',p,grid(len(v),n),_soil())
    mix=np.array([.44,.28,.04,.28,.747,.93,1.])
    attr(me,'shoulder',np.tile(mix,n))
    obj('Lunden • broken edge',me)
    # A few of last year's leaves, fine stem fragments and angular chips.
    s=row.sample(rng,71)
    x,y,a=row.place(s,np.clip(row.width(s)+rng.uniform(-.018,.115,len(s)),.389,.602))
    size=rng.uniform(.003,.017,len(s))
    h=z(x,y)+rng.uniform(-.001,.005,len(s))
    dead=rng.random(len(s))<.075
    gravel=np.array([[.058,.046,.033],[.108,.093,.071],[.037,.033,.031],[.045,.043,.036],
                     [.125,.112,.109],[.073,.069,.069],[.116,.073,.038],[.221,.135,.049]])
    col=gravel[rng.integers(0,6,len(s))]
    col[dead]=gravel[rng.integers(6,8,dead.sum())]
    size[dead]*=2.6
    w=size*rng.uniform(.268,1.,len(s))
    a=a+rng.uniform(-pi,pi,len(s))
    v=polar(a)
    u=polar(a+pi*.5)
    shape=np.array([[-.55,.15,.042],[-.232,-.385,.053],[.29,-.34,.11],[.517,.054,.035],
                    [.187,.538,.104],[-.265,.374,.061],[.035,.023,.432]])
    p=np.column_stack((x,y,h))
    P=p[:,None,:]+size[:,None,None]*v[:,None,:]*shape[None,:,0:1]+w[:,None,None]*u[:,None,:]*shape[None,:,1:2]
    P[:,:,2]+=size[:,None]*shape[None,:,2]*np.where(dead,.236,1.)[:,None]
    faces=np.array([[0,1,6],[1,2,6],[2,3,6],[3,4,6],[4,5,6],[5,0,6]],'i')
    f=faces[None,:,:]+np.arange(len(s))[:,None,None]*7
    co=np.repeat(np.column_stack((col,np.ones(len(col)))),7,0)
    obj('Lunden • stray fragments',_pigmented('Lunden • stray fragments',P.reshape(-1,3),f.reshape(-1,3),co))

def _weed(i):
    rng=np.random.default_rng(91045+i)
    broad=i>=7
    n=int(rng.integers(7,13)) if broad else int(rng.integers(14,27))
    a=rng.uniform(0,pi*2,n)
    spread=polar(a)
    foot=spread*rng.uniform(.001,.009 if broad else .016,(n,1))
    blade=polar(a+.5*pi+rng.uniform(-.56,.56,n))
    radius=rng.uniform(.014,.063,n)
    high=rng.uniform(.018,.112,n)
    width=rng.uniform(.007,.018,n) if broad else rng.uniform(.0013,.0036,n)
    if broad:high*=.71
    k=np.linspace(0.,1.,5)[None,:,None]
    base=foot[:,None,:]+spread[:,None,:]*radius[:,None,None]*(.31*k+.69*k*k)
    base[:,:,2]+=(high[:,None,None]*k*(1.64-.823*k))[:,:,0]
    side=blade[:,None,:]*width[:,None,None]*.5
    side=side*np.array([.14,.61,.97,.74,.03] if broad else [1.,.97,.79,.49,.021])[None,:,None]
    P=np.stack((base-side,base+side),2)
    # Ground-level leaves follow the curb and turn over near their tips.
    P[:,:,0,2]+=width[:,None]*np.sin(4.*k[:,:,0])*.162
    tint=np.array([.078,.136,.020])*rng.uniform(.67,1.48,(n,1))
    tint*=np.array([1.18,.918,.87]) if i in (0,2,6,7) else np.array([.817,1.07,1.27])
    v=tint[:,None,:]*np.array([.37,.74,1.,1.13,1.27])[None,:,None]
    colors=np.column_stack((v.reshape(-1,3),np.ones(n*5)))
    F=grid(2,5)[None,:,:]+np.arange(n)[:,None,None]*10
    return _pigmented('Lunden • narrow grass and plantain',P.reshape(-1,3),F.reshape(-1,4),np.repeat(colors,2,0))

def _verge(row,z,rng):
    s=row.sample(rng,89)
    patch=sat(.403+.32*np.sin(4.65*s+.17)+.23*np.sin(2.138*s-.084)+.21*np.sin(9.37*s)+.131*np.sin(21.39*s))
    keep=rng.random(len(s))<patch*.82+.115
    s=s[keep]
    patch=patch[keep]
    n=len(s)
    broad=rng.random(n)<.136*patch+.044
    w=np.clip(row.width(s)+np.clip(rng.normal(.054,.033,n),-.029,.098),.397,.566)
    x,y,_=row.place(s,w)
    h=z(x,y)+.002
    size=np.minimum(1.14,rng.uniform(.38,.981,n)*(.7+.576*patch))
    direction=rng.uniform(-pi,pi,n)
    kind=rng.integers(0,7,n)
    kind[broad]=rng.integers(7,11,broad.sum())
    return np.column_stack((x,y,h,direction,np.zeros(n),size,kind,patch))

def _walk_privet():
    t=time.time()
    rng=np.random.default_rng(830146)
    wind=_HedgeWind()
    rows=(_Row((87.61,217.29),(100.917,221.416),(95.293,243.56),.442),
          _Row((104.48,206.11),(103.47,212.015),(102.46,217.92),.34))
    z=_verge_height()
    crowns=[];verge=[]
    for row in rows:
        _wood(row,rng)
        crowns.append(_crowns(row,rng))
        if not row.near:
            _root_edge(row,z,rng)
            verge.append(_verge(row,z,rng))
    wind.grow([_spray(i) for i in range(32)],np.vstack(crowns),rng)
    wind.grow([_weed(i) for i in range(11)],np.vstack(verge),rng,True)
    print('Lunden • clipped hedges',sum(map(len,crowns)),'sprays',sum(map(len,verge)),
          'verge plants in %.2fs'%(time.time()-t),flush=True)
    return wind


def hedge(walk=False):
    """Clipped hedgerows crossing the lower third of the east view."""
    rng=np.random.default_rng(76191)
    p=[];az=[];s=[];keep=[]
    a=Assembly('Privet • planted rows')
    dense=solid('Privet interior','1d300f',.96)
    trunk=bark('503c2c')
    for x1,y1,x2,y2,h in [
        (100.917,221.416,95.293,243.56,1.29),
        (95.293,243.56,84.82,239.9,1.21),
        (100.917,221.416,87.61,217.29,1.23),
        (104.48,206.11,102.46,217.92,1.05),
        (104.48,206.11,105.47,205.12,.86),
        (88.56,208.25,86.6,214.43,1.06),
        (61.,211.2,57.6,222.8,1.28),
        (82.13,226.2,72.57,224.21,1.31),
        (90.82,252.2,87.77,266.41,1.024),
        (90.82,252.2,74.79,247.45,1.04),
        (50.5,201.48,53.49,197.52,1.01)]:
        # Carry the clipped faces through at corners so there is no visible core.
        old=not walk or (x1!=100.917 and y2!=217.92)
        dx,dy=x2-x1,y2-y1
        d=math.hypot(dx,dy)
        x1-=.387*dx/d;y1-=.387*dy/d
        x2+=.346*dx/d;y2+=.346*dy/d
        length=math.hypot(x2-x1,y2-y1)
        count=math.ceil(length/.965);theta=math.atan2(y2-y1,x2-x1)-pi/2
        for t in (np.arange(count)+.5)/count:
            x=(1-t)*x1+t*x2;y=(1-t)*y1+t*y2;z=height(x,y)
            sc=(h+rng.uniform(-.036,.051)+.021*sin(x+2.15*y))/1.636
            p.append((x,y,z-.008));az.append(theta+pi*rng.integers(0,2));s.append((rng.uniform(.96,1.03),1.10*length/count,sc))
            keep.append(old)
            a.set((x,y,z),(0,0,theta))
            if old:a.box((0,0,.707*sc),(.536,length/count-.071,.953*sc),dense)
            for j in range(5):
                base=(rng.normal()*.079,rng.normal()*.29,-.067)
                tip=(rng.normal()*.176,rng.normal()*.296,.685)
                radius=rng.uniform(.014,.044)
                if old:a.rod(base,tip,radius,trunk,5,.013)
    pin(a.finish())
    variants=[privet(i) for i in range(7)]
    variants_id=rng.integers(len(variants),size=len(p))
    if walk:
        p,variants_id,s,az=(np.asarray(v)[keep] for v in (p,variants_id,s,az))
    batch('Hedges • Lunden',variants,p,variants_id,s,az)
    if walk:return _walk_privet()

def poles(name,a,b,r0,r1,wood,count=6):
    a,b,r0,r1=map(np.asarray,(a,b,r0,r1))
    d=nrm(b-a)
    u,w=triad(d)
    theta=np.arange(count)*2*pi/count
    ring=np.cos(theta)[None,:,None]*u[:,None,:]+np.sin(theta)[None,:,None]*w[:,None,:]
    p=np.concatenate([a[:,None,:]+r0[:,None,None]*ring,b[:,None,:]+r1[:,None,None]*ring],axis=1)
    ind=np.arange(count,dtype='i')
    f=np.stack((ind,(ind+1)%count,(ind+1)%count+count,ind+count),1)
    f=f[None,:,:]+(np.arange(len(a),dtype='i')*2*count)[:,None,None]
    return mesh(name,p.reshape(-1,3),f.reshape(-1,4),wood)

def produce(kind,seed,far=False,breeze=None):
    # Branched stems are first grown in metres, then normalized to one metre.
    rng=np.random.default_rng(seed)
    willow=kind=='willow'
    birch=kind in ('birch','willow');shrub=kind=='bush';elm=kind=='elm'
    H=9.2 if birch else 2.26 if shrub else 10.45 if elm else 6.28
    length=H*(.183 if birch else .32 if shrub else .252 if elm else .273)
    divisions=2 if birch else 7 if shrub else 3
    al,bl,r1,r2=[],[],[],[]
    def add(a,b,r,t):
        al.append(a);bl.append(b);r1.append(r);r2.append(t)
    first=[];aim=[]
    base=rng.uniform(0.,2*pi)
    for k in range(divisions):
        theta=k*2*pi/divisions+base+rng.normal(0,.29)
        x,y=cos(theta),sin(theta)
        t=np.linspace(0,1,11)
        frac=1. if not k else rng.uniform(.72,.98)
        h=H*(.786 if not shrub else .734)*frac
        rad=H*(rng.uniform(.14,.32) if shrub else rng.uniform(.055,.147))*(.53 if k==0 else 1.)
        shade=(.32+.68*t)*t
        tx,ty=np.cumsum(rng.normal(0.,H*.0042,(2,len(t))),axis=1)
        trunk=np.column_stack([x*rad*shade+tx,y*rad*shade+ty,h*t-.089])
        if willow:
            # Curving leaders seeking light on the open side of the river.
            trunk[:,0]-=(.16+.225*k)*H*(1.-np.exp(-1.84*t))
            trunk[:,1]-=(.13+.023*k)*H*t
        R=H*(.0123 if birch else .011 if shrub else .0186)*np.maximum(.046,(1.-t)**.8)
        R[0]*=1.43
        add(trunk[:-1],trunk[1:],R[:-1],R[1:])
        # Side leaders spiral around the stems.
        n=13 if birch else 5 if shrub else 9 if elm else 7
        pr=np.linspace(.54 if willow else .22 if shrub else .25 if birch else .37,.99,n)
        pr+=rng.uniform(-.046,.036,n)
        org=np.column_stack([np.interp(pr,t,z) for z in trunk.T])
        first.append(org)
        alpha=theta+np.arange(n)*2.40+rng.uniform(-.75,.75,n)
        spread=length*rng.uniform(.62,1.15,n)*np.minimum(1.14,1.45-pr*.8)
        z=rng.uniform(.51,1.08,n) if elm else rng.uniform(.25,.85,n)
        aim.append(np.column_stack([np.cos(alpha)*spread,np.sin(alpha)*spread,z*length]))
    first=np.concatenate(first);grow=np.concatenate(aim)
    count=len(first)
    R=np.full(count,H*(.005 if not shrub else .009))
    leaves_xy=[];leaves_vec=[]
    p=first
    for level in range(3):
        # A kink at the branchlet attachments softens the outline.
        q=p+grow*.47+rng.normal(0.,.063,grow.shape)*np.linalg.norm(grow,axis=1)[:,None]
        b=p+grow
        add(p,q,R,R*.66);add(q,b,R*.66,R*.28)
        sub=[6 if not shrub else 5,5 if not far else 4,6][level]
        if level==2:
            leaves_xy.append(b);leaves_vec.append(grow)
            break
        s=rng.uniform(.33,1.02,(len(p)*sub,1))
        p=np.repeat(p,sub,axis=0)+np.repeat(grow,sub,axis=0)*s
        step=np.repeat(grow,sub,axis=0)
        span=length*(.55 if level==0 else .282)
        dir0=nrm(step)*.68+rng.normal(size=p.shape)*[.611,.611,.527]
        dir0[:,2]+=.43 if not level else (-.26 if birch else .18)
        grow=nrm(dir0)*span*rng.uniform(.61,1.32,(len(p),1))
        R=R.repeat(sub)*.367
    wood=bark('544435' if willow else 'ccbaa4' if birch else '58412d' if not shrub else '594c36')
    m=poles(kind+' • rind',np.concatenate(al)/H,np.concatenate(bl)/H,np.concatenate(r1)/H,np.concatenate(r2)/H,wood,4 if far else 7)
    if breeze is not None:breeze.add(m,1.,.0121 if not shrub else .016)
    q=np.concatenate(leaves_xy);d=np.concatenate(leaves_vec)
    nt=(4 if far else 7) if willow else 5 if far else 12
    n=len(q)*nt
    vector=nrm(rng.normal(size=(n,3))*[.63,.63,.61]+np.repeat(nrm(d),nt,axis=0)*.41)
    spread=rng.uniform(.013,.069,(n,1))*H
    center=np.repeat(q,nt,axis=0)+vector*spread
    extra=5 if far else 9
    base=np.repeat(center,extra,axis=0)
    dirs=np.repeat(vector,extra,axis=0)
    lengths=rng.uniform(.74,1.23,len(base))*((.027*H) if far else (.0112*H if not shrub else .0211*H))
    base+=rng.normal(size=base.shape)*lengths[:,None]*.511
    dirs=nrm(rng.normal(size=dirs.shape)*[.57,.51,.39]+dirs*.732+[.0,.0,.109])
    if birch:
        dirs[:,2]-=.31
        dirs=nrm(dirs)
    width=lengths*rng.uniform(.49,.845,len(base))
    if willow:width*=.59
    plane=rng.uniform(-.87,.87,len(base))+dirs[:,2]*.5
    warm=sat((.49 if birch else .31 if elm else .378)+rng.normal(0,.15,len(center)).repeat(extra)+rng.normal(0,.175,len(base))+rng.uniform(-.14,.094))
    low=np.array([.022,.062,.012]) if not elm else np.array([.015,.042,.018])
    high=np.array([.181,.279,.042]) if not elm else np.array([.114,.194,.068])
    color=(low+(high-low)*warm[:,None])*np.clip(.49+base[:,2:3]/H,.47,1.28)
    V,F,C=leaves(base/H,dirs,lengths/H,width/H,color,plane,not far)
    leaf=canopy(kind+' • crown',V,F,C)
    if breeze is not None:breeze.add(leaf,1.,.0114 if not shrub else .014)
    return m,leaf

class Nursery:
    def __init__(self,view,shot):
        self.view=view
        self.shot=shot
        self.collect={}
        self.rng=np.random.default_rng(794)
        self.breeze=Breeze()
    def add(self,x,y,h,kind='alder',width=1.,force=False):
        d=math.hypot(x-self.view[0],y-self.view[1])
        if self.shot in (1,2) and not force:
            if read('road',x,y)<.69 or read('track',x,y)<1.27 or read('river',x,y)>12:return
        if d>(1590 if self.shot==1 else 930):return
        far=d>128 or (kind=='bush' and d>72)
        k=(kind,far)
        if k not in self.collect:self.collect[k]=[]
        r=self.rng
        sx=width*h*r.uniform(.87,1.16)
        angle=r.uniform(-.3,.225) if kind=='willow' else r.uniform(0,2*pi)
        self.collect[k].append((x,y,height(x,y)-.085,sx,sx*r.uniform(.853,1.12),h,angle))
    def group(self,x,y,h,count=5,spread=3.,kind='bush'):
        r=self.rng
        for i in range(count):
            a,b=r.normal(size=2)*spread*.59
            self.add(x+a,y+b,r.uniform(.65,1.23)*h,kind,r.uniform(.68,1.18))
    def make(self):
        rg=np.random.default_rng(6833)
        for (kind,far),data in self.collect.items():
            num=min(3 if far else 2,len(data))
            a=np.asarray(data)
            ch=rg.integers(0,num,len(a))
            species={'alder':77,'birch':133,'elm':351,'bush':996,'willow':610}[kind]
            library=[produce(kind,3697+species*57+i,far,None if far else self.breeze) for i in range(num)]
            for stems in range(2):
                batch('Valley • '+kind+[ ' trunks',' leaves'][stems], [o[stems] for o in library],a[:,:3],ch,a[:,3:6],a[:,6])
        return self.breeze

def woodland(n):
    """Open hayfields with scattered groups following the river, roads and farms."""
    rng=np.random.default_rng(82521)
    x0,y0,dx,dy,hfov=n.view
    # Roadside intercepts and riverbank trees. Keep open the flood-control works.
    x=rng.uniform(-395.,600.,44000)
    y=rng.uniform(-910.,850.,44000)
    z=height(x,y)
    d=np.hypot(x-x0,y-y0)
    proj=((x-x0)*dx+(y-y0)*dy)/math.hypot(dx,dy)
    w=read('water',x,y);road=read('road',x,y)
    house=read('house',x,y)
    forest=read('cover',x,y)==2
    veg=variation(x,y)
    orchard=(veg>.09)&(house<16.)&(house>6.)
    grove=((z>18.)|(forest&(z>14)))&(veg>-.25)
    bank=(w>.5)&(w<12.5)&(y>170)&(veg>-.28)
    valid=((proj>d*math.cos(math.radians(.5*hfov+8))-27)|(d<36))&(d<910)&(z<38)&(w>1.1)
    if n.shot==1:valid&=~((y>760)&(x>15)&(x<176))
    valid&=(z>read("level",x,y)+1.54)
    valid&=(house>4.7)&(road>2.52)&(read('track',x,y)>3.7)&((orchard&(d>78))|grove|bank)
    valid&=~((x>-8)&(x<158)&(y>165)&(y<319))
    valid&=~((x>-77)&(x<226)&(y>388)&(y<732)&(w>8.))
    for a,b,k,e in zip(x[valid],y[valid],bank[valid],orchard[valid]):
        typ=str(rng.choice(['birch','bush','elm','alder'],p=[.24,.23,.28,.25]))
        h=rng.uniform(2.7,5.4) if typ=='bush' else rng.uniform(5.,9.8 if e or k else 15.)
        n.add(a,b,h,typ)
    # Garden near the kindergarten and two sets of fruit trees seen in the gaps.
    if n.shot==0:
        for x,y,h,t in [
            (80.7,244.9,5.47,'birch'),(89.75,250.53,3.21,'alder'),(87.,249.,2.13,'bush'),
            (85.45,254.8,3.84,'alder'),(73.2,244.45,5.2,'bush'),(71.9,236.3,3.47,'alder'),
            (73.2,222.3,2.42,'bush'),(67.,216.7,2.79,'bush'),(75.1,212.38,4.6,'alder'),
            (56.61,217.77,4.25,'alder'),(53.6,206.7,6.8,'elm'),(64.36,237.1,4.7,'alder'),
            (102.85,260.45,5.55,'alder'),(33.22,188.84,8.42,'birch'),(29.27,217.,8.74,'elm')]:
            n.add(x,y,h,t)
        for x,y in [(91.35,206.88),(92.89,214.88),(92.2,222.68),(72.7,221.3),(78.45,221.6),(78.,237.82),(57.,220.34),(44.91,220.),(52.78,227.48),(86.55,249.67),(89.83,251.7),(92.51,245.9)]:
            n.group(x,y,1.45,4,1.63)
        if os.getenv("WALK"):
            for u,v,h,w in [(90,266,4.7,.68),(91,273,6.1,.71),(99,279,4,.83),(102,284,4.63,1.06),
                            (83,281,6.59,.99),(74,304,7.13,.985),(74.3,317.,7.5,1.01),(98.3,298,5.28,1.11)]:
                n.add(u,v,h,'birch',w)
            for u,v in [(90,269),(101,282),(92,314),(102,299),(85,279),(82,305),(74,320),(93,372),(61,374)]:
                n.group(u,v,2.47,6,4.23,'bush')
    if n.shot==1:
        for x,y,h,t in [(164,625,7.,'alder'),(151,559,7.65,'birch'),(141,502,4.8,'bush'),(126,480,4.95,'elm'),
                        (117,538,3.55,'alder'),(97,528,6.8,'alder'),(25.,660.,5.4,'alder')]:
            n.add(x,y,h,t)
        for x,y in [(35.,584.),(40.,551.),(50.,531.),(14.,599.),(56.,490.),(24.,642.),(87.,479.)]:
            n.group(x,y,8.75,18,13.,'elm');n.group(x,y,4.7,12,18.,'bush')
    if n.shot==2:
        for x,y,h,t in [(2.,118.,2.2,'alder'),(25.,95.6,2.35,'alder'),(60.,87.,4.56,'alder'),(68.,86.,3.5,'bush'),
                        (12.,-35.,7.18,'alder'),(46.,-42.,5.59,'alder'),(49.,-68.,4.96,'bush'),
                        (77.,-50.,6.89,'elm'),(90.,-45.,6.96,'birch'),(122.,-76.,11.63,'birch'),(143.,-27.,7.12,'alder'),
                        (130.,-42.,6.56,'elm'),(169.,-21.,7.64,'birch'),(195.,-24.,6.9,'alder')]:
            n.add(x,y,h,t)
        for x,y in [(116.,-83.),(101.,-56.),(169.,-32.),(-50.,-75.),(-20.,-124.),(109.,64.),(155.,36.),(212.,-119.)]:
            n.group(x,y,9.65,17,15.,'elm');n.group(x,y,4.8,16,21.,'bush')
        # Willows beside the foot of the bridge. Keep both abutments clear.
        for x,y in [(251.,-10.),(234.,-5.),(243.,-25.),(190.,-61.),(254.,-58.),(248.,-45.),
                    (187.,-48.),(216.,-73.),(244.,-12.),(208.,-1.),(175.,-46.),(161.,-34.)]:
            n.group(x,y,5.73,6,7.7,'alder');n.group(x,y,2.14,11,6.84,'bush')
        for x,y in [(94.,-21.),(98.,-26.),(72.,-30.),(79.,-31.),(102.,-25.),(131.,-19.),(142.,-19.)]:
            n.group(x,y,1.46,6,2.13,'bush')
def build(view,shot):
    n=Nursery(view,shot)
    shrubs=hedge(bool(os.getenv('WALK'))) if shot==0 else None
    woodland(n)
    if shot in (1,2):
        from .orchard import scrub
        scrub(n)
    print('Lunden • garden trees and bushes',sum(len(r) for r in n.collect.values()),flush=True)
    trees=n.make()
    if shrubs is None:return trees
    def move(f):
        trees(f)
        shrubs(f)
    return move

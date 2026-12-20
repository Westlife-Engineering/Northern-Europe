"""Rooted meadow plants, SI units, arbitrary shutter times at 24 fps.

One generalized cantilever coordinate per horizontal axis. The forcing is
resolved into travelling pressure components, allowing a closed-form damped
steady response at arbitrary time. There is no per-shot initial condition.
"""
from functools import lru_cache
from math import pi
import numpy as np

_F=np.float32
_RHO=1.216                         # kg/m^3, assumed cool near-surface air
_NORM=np.hypot(.87,.49)
_E,_N=.87/_NORM,.49/_NORM          # east and north, towards the ENE
_A=.15                              # q(s) = q_tip * (A + (1-A)*s)
_B=1.-_A
_D=_A/6+_B/8                       # unit distributed load to free-end slope
_FRAME_RATE=24.

# Assumed plant parameters for the first bending mode. At a reference height
# L0 (m), EI is in N m², wet stem and head masses in kg. B is effective
# projected drag width / L, H effective flower area / L². Both include Cd.
# The permeability of the open umbel is included in its effective area.
#                     L0    EI        stem      head        B      H      zeta
_SPECIES={
    'Cocksfoot':     (.38, .00064,   .00083,   .00012,    .014,  .0014,   .14),
    'Cow parsley':   (.52, .00420,   .00292,   .00092,    .018,  .0064,   .19),
    'Oxeye daisy':   (.38, .00124,   .00165,   .00046,    .019,  .0040,   .14),
    'Meadow buttercup':(.35,.00094,  .00120,   .00031,    .019,  .0033,   .15),
    'Dandelion':     (.34, .00109,   .00141,   .00053,    .014,  .0061,   .17),
    'Wood cranesbill':(.38,.00142,   .00192,   .00047,    .021,  .0048,   .17),
}

def _slope(s,top):
    """Slope divided by terminal slope, s = distance / total arc length."""
    q=(_A*s*(.5+s*(-.5+s/6)) + _B*s*(1./3+s*(-.25+s*s/24)))/_D
    return (1-top)*q+top*s*(2-s)

def _shape(s,top):
    """Bending displacement divided by tip displacement."""
    x=(_A*s*s*(.25+s*(-1/6+s/24))+_B*s*s*(1/6+s*(-1/12+s*s/120)))/_D
    return ((1-top)*x+top*s*s*(1-s/3))/_lever(top)

def _lever(top):
    return (1-top)*(_A/8+_B*11/120)/_D+top*2/3

@lru_cache(None)
def _modal(top):
    # Rayleigh integrals for this load shape. The effective stiffness follows
    # from the bending strain energy integral EI * integral(phi''^2) / L^3.
    x,w=np.polynomial.legendre.leggauss(10)
    s=(x+1)*.5;w=w*.5
    phi=_shape(s,top)
    curvature=(_A*(1-s)**2/2+_B*(1./3-s*.5+s**3/6))/_D
    bend=((1-top)*curvature+2*top*(1-s))/_lever(top)
    return (float(w@(phi*phi)),float(w@(bend*bend)),
            float(w@(np.sqrt(_A+_B*s)*phi*phi)))

def _azimuth(x,y):
    return x*_F(_E)+y*_F(_N),y*_F(_E)-x*_F(_N)

def _shelter(x,y):
    # Gaps between stands and narrow wake regions. No seeds or view boundaries.
    a,b=_azimuth(x,y)
    return (1.+.084*np.sin(a*.378+b*.286)+.061*np.cos(b*.997-a*.218)
            +.039*np.sin(a*1.138-b*2.38+.98*np.cos(.566*b)))

class _Mode:
    """Modal mass, bending rigidity, projected drag and linearised damping."""
    def __init__(self,foot,length,flex,species='Grass',width=None,exposure=1.,beads=0.):
        L=np.maximum(np.asarray(length,'f'),.019)
        x,y=np.asarray(foot[:,:2],'f').T
        flex=np.asarray(flex,'f')
        if species in _SPECIES:
            base,ei0,stem0,head0,b,h,zeta=_SPECIES[species]
            r=L/base
            stem=stem0*r**2.66;head=head0*r**2.42
            ei=ei0*r**3.62*(.200/np.clip(flex,.108,.39))
            area=h*L*L
            drag_width=b*L
            self.top=(h/2)/(b*_D+h/2)
        else:
            # Near blades use their measured projected width. For a tuft,
            # solve one representative tiller and retain the full instance.
            r=L/.30
            width=np.asarray(width if width is not None else .0038*r**.51,'f')
            w=np.clip(width/.0038,.36,2.8)
            stem=.000238*w*r**1.18
            head=area=0.
            ei=.000133*w**1.14*r**2.52*(.222/np.clip(flex,.105,.39))
            drag_width=.00342*w
            self.top=0.
            zeta=.136
        im,ik,ia=_modal(self.top)
        # The profile represents mean sheltering below the canopy. Exposure
        # accounts for blades already arched down and for yaw to the flow.
        u=1.89*(np.clip(L/.30,.16,2.4)**.177)*_shelter(x,y)*exposure
        mass=stem*im+head+beads
        k=ei*ik/(L*L*L)
        wn=np.sqrt(k/mass)
        # Linearising drag in relative leaf velocity contributes damping,
        # in addition to tissue and leaf-contact dissipation (zeta).
        ca=_RHO*u*(drag_width*L*ia+area)
        self.damping=np.asarray(2*zeta*mass*wn+ca,'f')
        self.zeta=self.damping/(2*mass*wn)
        self.hz=wn/_F(2*pi)
        self.mean_u=u
        self.mass=mass
        self.k=k
        self.ei=ei
        self.L=L
        self.area=area
        self.width=drag_width
        pressure=.5*_RHO*u*u
        self.mean_angle=(pressure*L*L/ei)*(drag_width*L*_D+.5*area)
        self.moment=pressure*L*(drag_width*L*(_A/2+_B/3)+area)

    def equilibrium_angle(self,s):
        return self.mean_angle*_slope(s,self.top)

    def static_moment(self,s):
        # Integral of q(x)*(x-s) from station s to the free end, plus head load.
        tail=_A*(1-s)**2/2+_B*(1./3-s/2+s**3/6)
        return .5*_RHO*self.mean_u**2*self.L*(self.width*self.L*tail+self.area*(1-s))

# Carrier frequency (Hz), phase speed (m/s), cross-wave number (radian/m),
# horizontal velocity fluctuation / mean speed and independent phase.
_MAIN=((.273,2.95,.24,.188,.92),(.471,3.14,-.45,.138,3.10),
       (.819,2.81,.83,.084,1.91))
_CROSS=((.198,3.26,-.63,.126,-.55),(.674,2.72,1.39,.086,2.55))

def _waves(x,y):
    a,b=_azimuth(x,y)
    # Smooth advection around clumps and occasional short, oblique ripples.
    drift=.51*np.sin(b*.49+a*.13)+.237*np.cos(b*1.21-a*.19)
    along=a+drift
    def component(row):
        f,c,k,amp,offset=row
        phase=offset-(2*pi*f/c)*along-k*b
        return f,amp*(np.cos(phase)+1j*np.sin(phase))
    return [component(v) for v in _MAIN],[component(v) for v in _CROSS]

def _turbulence(x,y):
    # Fractions of the local dynamic pressure. Unresolved wakes decorrelate
    # rapidly across grass patches, but are continuous over one root cluster.
    a,b=_azimuth(x,y)
    curve=.43*np.sin(2.62*b+.42*a)+.18*np.cos(4.91*b-.90*a)
    for f,c,k,ax,ay,phi in ((1.237,2.72,-2.71,.073,.049,1.95),
                            (1.928,2.46,3.54,.039,-.032,2.86),
                            (2.897,2.15,-5.06,.017,.018,4.12)):
        t=phi-(2*pi*f/c)*(a+.41*curve)-k*b
        v=np.cos(t)+1j*np.sin(t)
        yield f,ax*v,ay*1j*v

def _loads(x,y,far=False):
    """Spectral pressure on each axis, relative to 0.5*rho*Ubar**2.

    For longitudinal u>0 and crosswind v, |V|V = (u²+v²/2, u*v)
    through second order in v/u. Resolve the quadratic sums and beats,
    including the increase in mean load due to fluctuating speed.
    """
    al,ac=_waves(x,y)
    dc=1+.5*sum(row[3]**2 for row in _MAIN)+.25*sum(row[3]**2 for row in _CROSS)
    yield 0.,dc,None
    for f,z in al:yield f,2*z,None
    for f,z in ac:yield f,None,z
    for group,factor in ((al,1.),(ac,.5)):
        for i,(f,z) in enumerate(group):
            yield 2*f,.5*factor*z*z,None
            for g,w in group[:i]:
                yield f+g,factor*z*w,None
                yield f-g,factor*z*w.conj(),None
    for f,z in al:
        for g,w in ac:
            yield f+g,None,.5*z*w
            yield f-g,None,.5*z*w.conj()
    for f,dx,dy in _turbulence(x,y):
        if not far or f<1.8:yield f,dx,dy

class _Response:
    """Convolve the pressure spectrum with a damped oscillator analytically.

    Forcing is steady since before the first shot. Coefficients use absolute
    world coordinates, so restarting Blender on a different frame is harmless.
    """
    def __init__(self,foot,mode,far=False):
        self.top=mode.top
        n=len(foot)
        self.dc=np.empty(n,'f')
        self.freq=[[],[]]
        self.weights=[]
        for f,dx,dy in _loads(np.zeros(1,'f'),np.zeros(1,'f'),far):
            if f:
                for axis,p in enumerate((dx,dy)):
                    if p is not None:self.freq[axis].append(f)
        for fs in self.freq:
            self.weights.append(np.empty((2*len(fs),n),'f'))
        self.omega=[np.array(fs)*(2*pi) for fs in self.freq]
        for start in range(0,n,32768):
            j=slice(start,start+32768)
            x,y=np.asarray(foot[j,:2],'f').T
            off=[0,0]
            natural=mode.hz[j];damping=mode.zeta[j]
            scale=mode.mean_angle[j]
            for f,dx,dy in _loads(x,y,far):
                if f==0.:
                    self.dc[j]=scale*dx
                    continue
                ratio=f/natural
                # H = 1 / (1 - r² + 2 i zeta r), with exp(+i omega t).
                H=scale/((1-ratio*ratio)+2j*damping*ratio)
                for axis,p in enumerate((dx,dy)):
                    if p is None:continue
                    z=H*p;row=off[axis];off[axis]+=2
                    self.weights[axis][row,j]=z.real
                    self.weights[axis][row+1,j]=-z.imag

    def angle(self,t,project=True):
        u,v=(np.einsum('i,ij->j',np.stack((np.cos(w*t),np.sin(w*t)),axis=1).ravel().astype('f'),
                       M,optimize=False) for w,M in zip(self.omega,self.weights))
        u+=self.dc
        if project:
            # Loss of projected area at large excursions. A smooth reduction
            # keeps extreme stems below 43 degrees and leaves small motion free.
            d=1/np.sqrt(1+(u*u+v*v)/.75**2)
            u*=d;v*=d
        return _F(_E)*u-_F(_N)*v,_F(_N)*u+_F(_E)*v

def _tilt(ax,ay,fraction=1.):
    # Rodrigues rotation that carries +Z along the deflected tangent.
    # sinc series on [0,.75], then enforce a unit vector for exact lengths.
    sq=(ax*ax+ay*ay)*fraction*fraction
    gain=fraction*(1+sq*(-1/6+sq*(1/120-sq/5040)))
    a=ax*gain;b=ay*gain
    return a,b,np.sqrt(1-a*a-b*b)

def _rotate(x,y,z,a,b,c):
    dot=a*x+b*y
    along=z-dot/(1+c)
    return x+a*along,y+b*along,c*z-dot

def _turn(v,c,s,a,b,d):
    # Exact XYZ Euler decomposition of minimal world tilt times initial yaw.
    forward=a*c+b*s
    r=forward/(1+d)
    v[:,0]=np.arctan2(a*s-b*c,d)
    v[:,1]=np.arcsin(forward)
    v[:,2]=np.arctan2(s-b*r,c-a*r)

def _write(me,p):
    me.vertices.foreach_set('co',np.ascontiguousarray(p,'f').ravel())
    me.update()

class _Blades:
    """Transport every section of a folded ribbon, including its wet edge."""
    def __init__(self,me,p,foot,full,group,scale,phase):
        self.me=me
        self.foot=np.asarray(foot,'f').copy()
        self.phase=phase
        self.full=np.asarray(full,'f')
        self.flex=np.asarray(scale,'f')/np.maximum(self.full,.001)
        n=len(foot);levels=group//2
        self.rest=np.asarray(p,'f').reshape(n,levels,2,3)
        local=self.rest-self.foot[:,None,None,:]
        mid=(local[:,:,0]+local[:,:,1])*.5
        edge=(local[:,:,1]-local[:,:,0])*.5
        self.delta=np.ascontiguousarray(np.diff(mid,axis=1).transpose(1,2,0))
        self.half=np.ascontiguousarray(edge.transpose(1,2,0))
        ds=np.sqrt((self.delta*self.delta).sum(axis=1))
        arc=np.cumsum(ds,axis=0)
        self.length=np.maximum(arc[-1],.001)
        stations=arc/self.length
        self.angles=_slope(stations,0.)
        self.stations=stations
        self.segments=_slope(stations-.5*ds/self.length,0.)
        self.width=2*np.sqrt((self.half[0]*self.half[0]).sum(axis=0))/.77
        self.exposure=np.clip(mid[:,:,2].max(axis=1)/self.length,.32,1.)**.42
        self.exposure*=.896+.104*np.abs(np.cos(np.asarray(phase,'f')))
        self.bead_mass=np.zeros(n,'f')
        self.beads=[]
        self.response=None

    def add_beads(self,me,p,foot,phase):
        # The caller selects a subset of exactly the same phase/foot records.
        # Identify the edge vertex from the resting bead centre, including its
        # small upward offset. A bead at a folded tip need not be high in Z.
        order=np.argsort(self.phase)
        idx=order[np.searchsorted(self.phase[order],phase)]
        if not np.array_equal(self.foot[idx],np.asarray(foot,'f')):
            raise ValueError('Dew and blade roots disagree')
        pts=np.asarray(p,'f').reshape(len(idx),-1,3)
        center=pts.mean(axis=1,dtype=np.float64)
        radius=np.ptp(pts[:,:,2],axis=1)/(2*1.13*np.sin(1.556))
        center[:,2]-=radius*.32
        rest=self.rest[idx].reshape(len(idx),-1,3)
        j=np.sum((rest-center[:,None,:])**2,axis=2).argmin(axis=1)
        k=j//2;edge=j%2
        rows=np.arange(len(idx))
        delta=pts-rest[rows,j,None,:]
        mass=1000*(4*pi/3)*1.13*radius**3
        tip=_shape(self.stations[k-1,idx],0.)
        self.bead_mass[idx]+=mass*tip*tip
        self.beads.append((me,idx,k,edge,delta))
        self.response=None

    def mode(self):
        return _Mode(self.foot,self.length,self.flex,width=self.width,
                     exposure=self.exposure,beads=self.bead_mass)

    def __call__(self,t):
        if self.response is None:self.response=_Response(self.foot,self.mode())
        ax,ay=self.response.angle(t)
        out=np.empty_like(self.rest)
        out[:,0]=self.rest[:,0]
        pos=np.zeros((3,len(ax)),'f')
        for j,segment in enumerate(self.delta):
            rot=_tilt(ax,ay,self.segments[j])
            for d,q in enumerate(_rotate(*segment,*rot)):pos[d]+=q
            rot=_tilt(ax,ay,self.angles[j])
            for d,w in enumerate(_rotate(*self.half[j+1],*rot)):
                out[:,j+1,0,d]=self.foot[:,d]+(pos[d]-w)
                out[:,j+1,1,d]=self.foot[:,d]+(pos[d]+w)
        _write(self.me,out)
        for me,idx,k,edge,delta in self.beads:
            rot=_tilt(ax[idx],ay[idx],self.angles[k-1,idx])
            xyz=_rotate(*delta.transpose(2,0,1),*(a[:,None] for a in rot))
            moved=out[idx,k,edge,None,:]+np.stack(xyz,axis=2)
            _write(me,moved)

def _attribute(me,name,kind,n,vector=False):
    a=np.empty((n,3) if vector else n,'f' if vector else 'i')
    me.attributes[name].data.foreach_get(kind,a.ravel())
    return a

class _Tufts:
    """One representative cantilever and a buried root pivot per distant tuft."""
    def __init__(self,ob,p,heading,advection,dimensions):
        self.me=ob.data
        self.h=dimensions[:,2]
        self.yaw=np.asarray(heading,'f')
        self.c=np.cos(self.yaw);self.s=np.sin(self.yaw)
        self.rest=np.asarray(p,'f')
        self.turn=np.empty_like(self.rest)
        rows=ob.name.startswith('Hay rows')
        self.buried=self.h*(.059 if rows else .084)
        m=_Mode(p,self.h,np.asarray(advection,'f')*.84)
        self.response=_Response(p,m,far=rows)

    def __call__(self,t):
        ax,ay=self.response.angle(t)
        a,b,c=_tilt(ax,ay,_lever(0.))
        _turn(self.turn,self.c,self.s,a,b,c)
        # The clump rotates around the centroid of its covered crown bases.
        pts=self.rest.copy()
        pts[:,0]+=a*self.buried
        pts[:,1]+=b*self.buried
        pts[:,2]+=(c-1)*self.buried
        self.me.attributes['rotation'].data.foreach_set('vector',self.turn.ravel())
        _write(self.me,pts)

def _plant_library(ob):
    # stands.batch owns one private library per species. Only the upper
    # assembly stays instanced. Each of the six basal leaves is carried by
    # the same section as its insertion point.
    from .common import attr,mesh
    tree=next(m.node_group for m in ob.modifiers if m.type=='NODES')
    node=next(n for n in tree.nodes if n.bl_idname=='GeometryNodeCollectionInfo')
    variants=sorted(node.inputs['Collection'].default_value.objects,key=lambda o:o.name)
    vertices=[];colors=[];material=None;tris=None
    for o in variants:
        m=o.data
        v=np.empty((len(m.vertices),3),'f')
        m.vertices.foreach_get('co',v.ravel())
        faces=np.empty((len(m.polygons),3),'i')
        m.loops.foreach_get('vertex_index',faces.ravel())
        cc=np.empty((len(v),4),'f')
        m.attributes['pigment'].data.foreach_get('color',cc.ravel())
        material=m.materials[0]
        # Plant.stem lays five 6-sided stalk segments and six leaves first.
        if (faces[:84].max()!=95 or faces[84:].min()!=96 or
            (tris is not None and not np.array_equal(tris,faces[:84]))):
            raise ValueError('Unexpected topology in '+o.name)
        tris=faces[:84]
        vertices.append(v[:96]);colors.append(cc[:96])
        pivot=v[30:36].mean(axis=0)
        head=mesh(m.name+' • crown',v[96:]-pivot,faces[84:]-96,material)
        attr(head,'pigment',cc[96:],'FLOAT_COLOR')
        o.data=head
    return np.stack(vertices),np.stack(colors),tris,material

def _world(v,dims,cs,sn):
    x,y,z=(v*dims[:,None,:]).transpose(2,0,1)
    return np.stack([x*cs[:,None]-y*sn[:,None],
                     y*cs[:,None]+x*sn[:,None],z],axis=2)

class _Flowers:
    """Piecewise rigid stalks, leaves and racemes with a shared upper section.

    The first three intervals cover 0–60% of the stalk. Botany's lowest
    secondary flowering branch starts at 62.3%, hence the crown and all
    flowering branches follow the same nearly straight top interval.
    """
    def __init__(self,ob,p,heading,advection,dimensions,species):
        from .common import attr,mesh,obj
        from .carpentry import pin
        self.me=ob.data
        self.foot=np.asarray(p,'f')
        n=len(p)
        variant=_attribute(self.me,'variant','value',n)
        self.c=np.cos(np.asarray(heading,'f'))
        self.s=np.sin(np.asarray(heading,'f'))
        self.turn=np.empty((n,3),'f')
        stems,colors,faces,material=_plant_library(ob)
        tract=_world(stems[variant],dimensions,self.c,self.s)
        rows=np.arange(n,dtype='i')[:,None,None]*96
        self.stem=mesh('Wind • '+species,(tract+self.foot[:,None,:]).reshape(-1,3),
                       (rows+faces[None,:,:]).reshape(-1,3),material)
        attr(self.stem,'pigment',colors[variant].reshape(-1,4),'FLOAT_COLOR')
        pin(obj('Stalks • '+species,self.stem))
        roots=np.stack([np.zeros((n,3),'f')]+[tract[:,i:i+6].mean(axis=1)
                                               for i in (6,18,30)],axis=0)
        self.spans=np.diff(roots,axis=0).transpose(0,2,1)
        self.parts=[]
        for k,(stalks,leaves) in enumerate((((0,12),(60,66)),((12,24),(66,78)),
                                               ((24,36),(78,90)),((36,60),(90,96)))):
            ids=np.r_[slice(*stalks),slice(*leaves)]
            self.parts.append((ids,(tract[:,ids]-roots[k,:,None,:]).transpose(2,0,1)))
        mode=_Mode(self.foot,dimensions[:,2],advection,species,
                   exposure=np.clip(dimensions[:,0]/dimensions[:,2],.76,1.3)**.22)
        self.slopes=_slope(np.array([.10,.30,.50,.80],'f'),mode.top)
        self.response=_Response(self.foot,mode)

    def __call__(self,t):
        ax,ay=self.response.angle(t)
        out=np.empty((len(ax),96,3),'f')
        origin=np.zeros_like(self.foot)
        for j,(ids,local) in enumerate(self.parts):
            rot=_tilt(ax,ay,self.slopes[j])
            xyz=_rotate(*local,*(a[:,None] for a in rot))
            out[:,ids]=self.foot[:,None,:]+(origin[:,None,:]+np.stack(xyz,axis=2))
            if j<3:
                for d,q in enumerate(_rotate(*self.spans[j],*rot)):origin[:,d]+=q
        _turn(self.turn,self.c,self.s,*rot)
        self.me.attributes['rotation'].data.foreach_set('vector',self.turn.ravel())
        _write(self.me,self.foot+origin)
        _write(self.stem,out)

class Wind:
    """Compatible with meadows.build, botany.plants and orchard.verge."""
    def __init__(self):
        self.jobs=[]
        self._leaf=None

    def bend(self,me,p,foot,full,group,scale,phase):
        if not len(foot):return
        if group==56 and np.ndim(p)==3:
            if self._leaf is None:raise ValueError('Register blades before dew')
            self._leaf.add_beads(me,p,foot,phase)
            return
        self._leaf=_Blades(me,p,foot,full,group,scale,phase)
        self.jobs.append(self._leaf)

    def tufts(self,ob,p,heading,advection):
        if not len(p):return
        dimensions=_attribute(ob.data,'dimensions','vector',len(p),True)
        species=next((name for name in _SPECIES if name in ob.name),None)
        if species:self.jobs.append(_Flowers(ob,p,heading,advection,dimensions,species))
        else:self.jobs.append(_Tufts(ob,p,heading,advection,dimensions))

    def __call__(self,f):
        t=float(f)/_FRAME_RATE
        for job in self.jobs:job(t)

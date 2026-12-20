"""The four east-facing windows at Lunden and scalloped fibre slates.

The field of view passes the south gable. Reveals, reflections and interior
drapery are built in the same local wall coordinates as the bevelled sashes.
"""
from .common import *
from .carpentry import painted
from math import copysign
@lru_cache
def glass(south=False):
    # Project the reverse view at the reflected direction of the current ray.
    # A prefiltered, three-dimensional scene capture for the most glitter-prone term.
    n=Material('Glazing • reflected upper valley')
    t=n.N('BsdfTransparent')
    n.set(t,'Color',(.864,.911,.928))
    wide=bool(os.getenv("WALK"))
    if wide:
        side='gable' if south else 'north'
        path=ROOT/('work/flam/sash-'+side+'.exr')
        if not path.is_file():raise FileNotFoundError(path)
    else:path=ROOT/'work/flam/reflection.exr'
    if not path.is_file():
        n.set(n.out,'Surface',t.outputs[0]);return n.finish()
    a=math.radians((-116. if south else 62.) if wide else 41.)
    ln=16. if wide else 28.
    v=n.N('NewGeometry')
    d=n.vec('REFLECT',n.vec('SCALE',v.outputs['Incoming'],-1.),v.outputs['Normal'])
    d=n.vec('ADD',d,n.vec('SCALE',n.vec('SUBTRACT',n.noise(n.pos,1.18,3,.51,.23,True),(.5,.5,.5)),.00766))
    x=n.vec('DOT_PRODUCT',d,(sin(a),-cos(a),0))
    y=n.xyz(d)[2]
    dist=n.vec('DOT_PRODUCT',d,(cos(a),sin(a),0))
    u=n.N('CombineXYZ')
    n.set(u,'X',n.op('MULTIPLY_ADD',n.op('DIVIDE',x,dist),ln/36.,.5))
    n.set(u,'Y',n.op('MULTIPLY_ADD',n.op('DIVIDE',y,dist),ln/20.25,.5))
    col=n.tex(path,u.outputs[0])
    lamp=n.N('Emission')
    n.set(lamp,'Color',col)
    if wide:
        f=n.N('Fresnel');n.set(f,'IOR',1.73)
        n.set(lamp,'Strength',n.range(f.outputs[0],.071,.31,.151,.48))
    else:n.set(lamp,'Strength',.812)
    n.m.cycles.emission_sampling='NONE'
    both=n.N('AddShader');n.set(both,0,t.outputs[0]);n.set(both,1,lamp.outputs[0])
    n.set(n.out,'Surface',both.outputs[0])
    return n.finish()

@lru_cache
def fabric(tint):
    n=Material('Curtain • '+tint,tint,.92)
    uv=n.vec('MULTIPLY',n.pos,(.71,.95,7.54))
    weave=n.noise(uv,19,3,.52)
    drape=n.noise(n.vec('MULTIPLY',n.pos,(9.,14.,.22)),.864,2,.47,.026)
    light=n.mix(1.,tint,n.op('MULTIPLY',n.range(weave,.25,.71,.67,1.15),
                n.range(drape,.21,.789,.493,1.394)),'MULTIPLY')
    n.bs('Base Color',light);n.bs('Sheen Weight',.35)
    n.bs('Emission Color',light);n.bs('Emission Strength',.147)
    n.m.cycles.emission_sampling='NONE'
    return n.finish()
@lru_cache
def _walk_glass(idx,centre,tangent,wd,hs):
    """Double glazing, two project-local Cycles radiance captures.

    Incoming and the optical normal are in world space. East wall windows
    return the upper valley and the playground. Gable windows return a
    different ridge and the outbuilding. The virtual eye follows the viewer.
    """
    gable=idx>=4
    side='gable' if gable else 'north'
    folder='work/flam' if os.getenv('BOOTSTRAP_GLASS') else 'work/veranda/probes'
    probe=ROOT/folder/('sash-'+side+'.exr')
    if not probe.is_file():raise FileNotFoundError(probe)
    az=math.radians(-116. if gable else 62.)
    n=Material('Sealed glazing • '+str(idx))
    p=n.N('NewGeometry').outputs
    eye=p['Incoming']
    normal=p['Normal']
    def mul(a,b):return n.op('MULTIPLY',a,b)
    def tint(c,d):return n.vec('MULTIPLY',c,d)
    # Slow residual bowing of the large panes, with a very small secondary
    # return from the inner sheet. Keep both specular paths in the same lens.
    # A fraction of a millimetre of weather load across the sealed unit.
    # Take both partial derivatives of A(1-u²)(1-v²) for the optical normal.
    relative=n.vec('SUBTRACT',p['Position'],centre)
    u=mul(n.vec('DOT_PRODUCT',relative,tangent),1./wd)
    z=mul(n.xyz(relative)[2],1./hs)
    bow=[.00052,.00071,.000813,.000573,.00034,.00031,.00029][idx]
    du=mul(mul(2.*bow/wd,u),n.op('SUBTRACT',1.,mul(z,z)))
    dv=mul(mul(2.*bow/hs,z),n.op('SUBTRACT',1.,mul(u,u)))
    offset=n.vec('ADD',n.vec('SCALE',tangent,du),n.vec('SCALE',(0.,0.,1.),dv))
    normalize=n.N('VectorMath');normalize.operation='NORMALIZE'
    n.set(normalize,0,n.vec('ADD',normal,offset))
    normal=normalize.outputs[0]
    roll=n.vec('SUBTRACT',n.noise(p['Position'],.94,2,.51,.086,True),(.5,.5,.5))
    d=n.vec('REFLECT',n.vec('SCALE',eye,-1.),normal)
    d=n.vec('ADD',d,n.vec('SCALE',roll,.0036))
    front=n.vec('DOT_PRODUCT',d,(cos(az),sin(az),0))
    if idx in (0,1,4):
        # At sill level the school crossing and the opposite cottages are
        # near enough that the two metres between the probe and each pane
        # matter. Intersect the reflected ray with their local depth plane,
        # then project from the eye that rendered the radiance capture.
        origin=(86.59,228.35,14.86) if gable else (89.74,235.05,14.93)
        depth=22. if gable else 18.5
        rel=n.vec('SUBTRACT',p['Position'],origin)
        dz=n.vec('DOT_PRODUCT',rel,(cos(az),sin(az),0))
        t=n.op('DIVIDE',n.op('SUBTRACT',depth,dz),front)
        d=n.vec('ADD',rel,n.vec('SCALE',d,t))
        front=depth
    right=n.vec('DOT_PRODUCT',d,(sin(az),-cos(az),0))
    up=n.xyz(d)[2]
    uv=n.N('CombineXYZ')
    # Same 16 mm perspective lens, 36 x 20.25 mm gate, as returns.py.
    n.set(uv,0,n.op('MULTIPLY_ADD',n.op('DIVIDE',right,front),16/36.,.5))
    n.set(uv,1,n.op('MULTIPLY_ADD',n.op('DIVIDE',up,front),16/20.25,.5))
    def sample(v):
        t=n.tex(probe,v)
        t.node.extension='EXTEND'
        return t
    a=sample(uv.outputs[0])
    b=sample(n.vec('ADD',uv.outputs[0],(.00071,-.00032,0)))
    col=n.mix(.194,a,b)
    # Shortwave return from the coated upper windows is stronger at the
    # bright sky. Retain the warmer red masonry reflected near street level.
    sky=n.range(col,.36,1.27)
    coating=n.mix(sky,(.57,.73,.94),(.32,.565,.958)) if idx in (2,3) else (.74,.86,1.)
    reflected=tint(col,coating)
    if idx==2:
        reflected=n.vec('SCALE',reflected,n.range(col,.116,.603,2.12,1.))
    if idx==0:
        reflected=tint(reflected,(.815,.925,1.12))
    # Both air/glass crossings see a sealed pane with air on either side.
    # Schlick's fit with n = 1.52 remains reciprocal for rays from the room.
    mu=n.op('ABSOLUTE',n.vec('DOT_PRODUCT',normal,eye))
    R=n.op('MULTIPLY_ADD',n.op('POWER',n.op('SUBTRACT',1.,mu,clip=True),5.),.957,.043)
    # Camera and daylight each cross the film once. The compressed backing
    # otherwise catches unobstructed sunlight like a painted external wall.
    through=[(.378,.441,.457),(.30,.35,.36),(.376,.442,.557),(.226,.287,.307),
             (.874,.894,.971),(.602,.655,.692),(.692,.734,.80)][idx]
    trans=n.N('BsdfTransparent')
    n.set(trans,0,n.vec('SCALE',through,n.op('SUBTRACT',1.,R)))
    # Use the render probe for primary reflections only. Secondary bounces
    # are lit by the scene, with ordinary access to the windows.
    direct=n.N('LightPath').outputs['Is Camera Ray']
    reflected_light=n.N('Emission')
    n.set(reflected_light,'Color',reflected)
    n.set(reflected_light,'Strength',mul(direct,mul(R,[2.04,1.53,1.54,.907,1.19,1.29,1.42][idx])))
    both=n.N('AddShader')
    n.set(both,0,trans.outputs[0]);n.set(both,1,reflected_light.outputs[0])
    n.m.cycles.emission_sampling='NONE'
    n.set(n.out,'Surface',both.outputs[0])
    return n.finish()

@lru_cache
def _linen(tint,top,axis,base,upper):
    n=Material('Dimity • '+tint,tint,.91)
    p=n.pos
    # The shallow casing sits just outside the weatherboards. Falloff from
    # the head approximates the cast shadow of the interior reveal.
    drop=n.op('SUBTRACT',top,n.xyz(p)[2])
    recess=n.op('SUBTRACT',n.vec('DOT_PRODUCT',p,axis),base)
    fold=n.range(recess,.088,.106,.49,1.046)
    # The timber header cuts the direct sun in the south gable, making the
    # fold return visible along its upper shadow boundary.
    penumbra=n.op('MULTIPLY_ADD',fold,.071,drop)
    head=n.range(penumbra,.318,.661,.016,1.) if upper else n.range(drop,.065,.47,.054,1.)
    head=n.op('MULTIPLY',head,fold)
    twill=n.noise(n.vec('MULTIPLY',p,(.82,.78,3.3)),39.,2,.52,.076)
    slub=n.noise(n.vec('MULTIPLY',p,(9.7,14.,.45)),1.03,2,.46,.071)
    value=n.op('MULTIPLY',n.range(twill,.24,.73,.77,1.17),
                          n.range(slub,.21,.8,.67,1.116))
    n.bs('Base Color',n.mix(1.,tint,n.op('MULTIPLY',head,value),'MULTIPLY'))
    n.bs('Specular IOR Level',.063)
    n.bs('Sheen Weight',.022)
    return n.finish()

def _inside(a,u,v,width,h,idx):
    """Curtain, side hem and cord sit entirely between the pane and backing."""
    wd=width*.5;hs=h*.5
    # Draw widths at the top as a fraction of the clear opening. The left
    # and right lengths need not be equal (independent hooks and returns).
    left,right,draw0,draw1,hold0,hold1=[
        ('8d938e','b9ae98',.086,.242,.01,.031),
        ('947554','68503a',.177,.185,.041,.061),
        ('7b92a3','536e86',.295,.237,.051,.065),
        ('788279','98a198',.15,.235,.021,.072),
        ('827574','685952',.199,.111,.016,.035),
        ('b5b0a5','a5a798',.587,.197,.071,.062),
        ('7d7b78','3c7192',.422,.515,.048,.041),
    ][idx]
    rng=np.random.default_rng(8914+idx)
    top=float(a.t[2]+v+hs)
    axis=tuple(-a.M[:,1])
    base=float(a.t@axis)
    for j,(tint,draw,hold) in enumerate([(left,draw0,hold0),(right,draw1,hold1)]):
        sign=1-2*j
        phase=rng.uniform(-pi,pi)
        wavelength=rng.uniform(.125,.175)
        count=max(2,round(width*draw/wavelength))
        lean=rng.uniform(-.019,.019)
        def point(t,y):
            take=draw-hold*sin((1.-y)*2.108)
            gain=phase+t*count*2*pi
            fold=gain+.32*sin(.52*gain+1.97*y)+.19*cos(1.45*gain-.8*y)+.351*(1.-y)
            x=sign*(-wd+.014+width*t*take+lean*t*(1-y))
            dep=.126+(.0131+.0051*y)*sin(fold)+.0034*cos(.53*fold+2*y)+.0026*sin(2.6*fold)
            # Little hollows between hooks support the weight of the fabric.
            edge=.0121*cos(fold+.44)*(1.-y)+.0047*sin(gain*1.121)+.0038*cos(2.1*x)
            return (u+x,-dep,v-hs+.027+y*(h-.04)+edge)
        nx=count*15;ny=10
        vv=[point(i/nx,k/ny) for k in range(ny+1) for i in range(nx+1)]
        ff=grid(nx+1,ny+1)
        a.add(vv,ff if not j else ff[:,::-1],_linen(tint,top,axis,base,idx in (5,6)))
        # A folded-over selvage catches a thin line of light on the leading edge.
        for k in range(ny):
            a.rod(point(1,k/ny),point(1,(k+1)/ny),.0038,_linen(tint,top,axis,base,idx in (5,6)),5)
    # Paper privacy shades stop at different heights in the two rooms.
    # Their folded sheets are tucked between a stiffened header and sill.
    if idx in (0,4):
        blue=idx==0
        color='a3b9b4' if blue else 'f5f2e9'
        shade=solid('Cellular shade',color,.89)
        edge=solid('Aluminium bead','9ab2b1' if blue else 'e0ded0',.47,.11)
        z0=v-hs+.045
        height=.436 if blue else .689
        z1=z0+height
        folds=round(height/.022)
        ribs=2*folds+1
        vv=[(u+i*(wd-.051),-.172-.0045*(k%2),z0+height*k/(ribs-1))
             for k in range(ribs) for i in (-1,1)]
        a.add(vv,grid(2,ribs),shade)
        a.box((u,-.174,z1),(width-.106,.039,.019),edge)
        a.box((u+(.068 if blue else -.044),-.193,z1-.011),(.106,.027,.032),edge)
        for dx in (-1,1):
            x=u+dx*(wd-.103)
            a.rod((x,-.183,z1),(x,-.183,v+hs-.051),.0028,edge,5)
    # Slim fittings on a track against the light. Both upper gable cords
    # hang freely but have different lengths and lateral positions.
    if idx in (0,5,6):
        dx,drop,lean=[(.125,.736,.006),(-.271,.493,-.009),(.217,.851,.013)][(0,5,6).index(idx)]
        line=solid('Woven cord','87817b' if idx==0 else '514d49',.81)
        tip=solid('Pull','92816b' if idx==0 else '42382c',.55,.12)
        x=u+dx
        z=v+hs-.054
        a.rod((x,-.197,z),(x+lean,-.197,z-drop),.0038,line,6)
        a.rod((x+lean,-.197,z-drop),(x+lean,-.197,z-drop-.042),.007,tip,7,.014)
    if idx==4:
        # A small warm glint just above the shade.
        c=solid('Amber slip','a28642',.48)
        a.rod((u+.098,-.122,z1-.111),(u+.098,-.122,z1+.052),.026,c,10,.035)
        a.rod((u+.098,-.122,z1+.052),(u+.098,-.122,z1+.077),.035,c,10,.018)
    if idx in (1,3):
        # Set the low interior ledge back, out of grazing lines of sight.
        a.box((u,-.112,v-hs+.107),(width-.131,.039,.023),
              solid('Sill • pine','69533a',.57))
        x=u+(.357 if idx==1 else -.296);z=v-hs+.118
        clay=solid('Low stoneware','866641' if idx==1 else '616a69',.46)
        a.rod((x,-.12,z),(x,-.12,z+.108),.024,clay,9,.03)
        a.rod((x,-.12,z+.102),(x,-.12,z+.121),.032,clay,9,.033)

def sash(a,xc,zc,width,h,idx):
    offset=len(a.v)
    _sash(a,xc,zc,width,h,idx)
    # The outside glazing runs just proud of the lapped 70 mm weatherboards.
    # Keep each layer's order and make the zinc trim overhang by about 9 cm.
    pts=np.asarray(a.v[offset:])
    axis=a.M[:,1]
    a.v[offset:]=pts-(((pts-a.t)@axis+.077)*.572)[:,None]*axis

def _sash(a,xc,zc,width,h,idx):
    trim=painted('f2eee3',.47,.24)
    zinc=solid('Sash sill • flashed edge','bec8ca',.31,.39)
    gap=solid('Window gasket','2a2e30',.81)
    wd=width/2;hs=h/2;u=xc;v=zc
    walking=bool((os.getenv('WALK') or os.getenv('FLOWERS'))) and idx is not None
    # Dark recess. Interior faces sit in front of the horizontal wall cladding.
    a.box((u,-.080,v),(width+.052,.014,h+.036),solid('Inside the house','090b0b' if walking else '221d19',.83))
    for j in (-1,1):
        a.box((u+j*(wd+.057),-.118,v),(.136,.143,h+.196),trim)
        a.box((u+j*(wd-.029),-.182,v),(.066,.125,h+.021),trim)
        a.box((u+j*(wd-.059),-.168,v),(.013,.097,h-.081),gap)
        a.box((u,-.119,v+j*(hs+.041)),(width,.143,.103),trim)
        a.box((u,-.181,v+j*(hs-.028)),(width-.056,.143,.071),trim)
        a.box((u,-.168,v+j*(hs-.061)),(width-.099,.097,.014),gap)
        # Chamfer on the outside stile and small hinge barrels.
        a.box((u+j*(wd-.008),-.248,v),(.033,.013,h),trim)
        for pos in (-.58,.59):
            a.rod((u+j*(wd-.019),-.253,v+hs*pos-.041),(u+j*(wd-.019),-.253,v+hs*pos+.041),.011,zinc,6)
    a.box((u,-.14,v+hs+.127),(width+.291,.247,.04),trim)
    a.box((u,-.183,v-hs-.117),(width+.299,.212,.059),zinc,(.12,0,0))
    a.box((u,-.292,v-hs-.146),(width+.32,.023,.041),zinc)
    if walking:
        # A continuous dark weather seal, just covering each edge of the glass.
        rubber=solid('Weatherstrip','22272a',.68)
        for j in (-1,1):
            a.box((u+j*(wd-.069),-.224,v),(.014,.014,h-.114),rubber)
            a.box((u,-.224,v+j*(hs-.069)),(width-.123,.013,.014),rubber)
        centre=tuple(a.t+a.M@(u,-.13735,v))
        glazing=_walk_glass(idx,centre,tuple(a.M[:,0]),wd-.069,hs-.069)
    else:
        glazing=glass(width<1.4)
    # Glass faces only. Separate front surface from the window contents.
    a.face([(u-wd+.045,-.218,v-hs+.045),(u+wd-.045,-.218,v-hs+.045),
            (u+wd-.045,-.218,v+hs-.045),(u-wd+.045,-.218,v+hs-.045)],glazing)
    if idx is None:return
    if walking:return _inside(a,u,v,width,h,idx)
    left,right=[('a98e55','dcc6a3'),('bf873d','955e27'),('15444c','1b5159'),('979890','a2a5a1'),('b3b9ae','818475'),('84837c','434332'),('264359','547389')][idx]
    split=[.29,.51,.49,.43,.442,.31,.53][idx]
    rng=np.random.default_rng(557+idx)
    for j,tint in enumerate([left,right]):
        pleat=fabric(tint)
        contact=[.22,.52,.98,.99,.843,.257,.386][idx]
        gap0=wd*(1.-contact)
        top=hs-.021
        bottom=-hs+.043
        def point(s,y):
            k=split-.5
            w=(s if j==0 else (1-s))
            beg=(-wd if j==0 else wd)
            end=width*k+(1 if j else -1)*gap0*(.54+.51*(1-y))
            xx=beg+(end-beg)*w
            depth=.126+.024*sin(32.52*xx+k*4+y*.52)+.007*sin(73.48*xx+sin(y))+.005*cos(18.43*xx-1.6*y)
            return (u+xx,-depth,v+bottom+y*(top-bottom)+.011*cos(xx*39+5)*(1-y))
        for k in range(78):
            x=k/78.;r=(k+1)/78.
            a.face([point(x,0.),point(r,0.),point(r,1.),point(x,1.)],pleat)
    if idx in (0,4):
        blinds=solid('Pleated paper blind','c9dcdb',.61)
        for i in range(20):
            a.box((u,-.168,v-hs+.078+.026*i),(width-.113,.045,.0252),blinds,(.37,0.,0.))
    if idx in (0,1):
        cord=solid('Twine','d5c7a7')
        a.rod((u-.053,-.171,v+hs),(u-.053,-.17,v+.227),.005,cord,5)
        tint=solid('Carved wood ornament','f0e6cc')
        # Traditional small hanging heart.
        heart=[(u-.053+.104*sin(t)**3,-.178,v+.145+.0072*(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t))) for t in np.linspace(2*pi,0,29)[:-1]]
        a.face(heart,tint)
    if idx in (1,2):
        for j in range(3):
            x=u-wd+.233+j*.146;z=v-hs+.066
            m=solid('Enamel • kitchen',('8fc3c7','fbf8e9','b32d27')[j])
            a.rod((x,-.164,z),(x,-.164,z+.121+.014*j),.04,m,9,.062)
            a.rod((x,-.164,z+.119+.014*j),(x,-.164,z+.132+.014*j),.065,zinc,9)
    if idx>=2:
        metal=solid('Latch','363831',.4,.3)
        a.rod((u,-.165,v+hs-.03),(u-.037,-.165,v-.28),.006,metal,5)
        a.rod((u-.037,-.165,v-.28),(u-.037,-.165,v-.35),.019,metal,5)

def slates(a,l,w,slope,eave,ridge):
    # 32 cm self-overlapping scalloped courses on the camera-facing pitch.
    mat=Material('Scalloped asphalt • flecked aggregate')
    p=mat.pos
    grain=mat.noise(p,104,2,.6)
    tone=mat.N('NewGeometry').outputs['Random Per Island']
    wash=mat.noise(p,.644,4,.53)
    c=mat.mix(mat.range(wash,.29,.724,.04,.76),'50575e','7d8084')
    c=mat.mix(1.,c,mat.range(tone,0.,1.,.71,1.2),'MULTIPLY')
    c=mat.mix(.83,c,mat.range(grain,.30,.7,.61,1.44),'MULTIPLY')
    mat.bs('Base Color',c)
    mat.bs('Roughness',mat.range(wash,.28,.72,.43,.72))
    mat.bs('Normal',mat.bump(grain,.5,.0032))
    slate=mat.finish()
    span=2*l+.648
    reach=(w+.435)/cos(slope)
    count=round(span/.314)
    rows=round(reach/.146)
    dw=span/count;dp=reach/rows
    norm=[0.,-sin(slope),cos(slope)]
    for row in range(rows):
        for k in range(count+row%2):
            x0=(k-.5*(row%2))*dw-span/2.
            # tile positions in local pitch coordinates, down from ridge
            def pt(u,t,d):
                x=np.clip(x0+u*dw,-span/2,span/2)
                y=(row+1-t)*dp
                radius=.089+(1.-t)*.010+d
                return (x,-y*cos(slope)-radius*sin(slope),ridge+.059-y*sin(slope)+radius*cos(slope))
            q=[(0.,.422),(.25,.045),(.75,.045),(1.,.422),(1.,1.21),(0.,1.21)]
            face=[pt(*p,0.) for p in q]
            a.face(face,slate)
            for j in range(3):
                a.face([pt(*q[j+1],-.009),pt(*q[j],-.009),face[j],face[j+1]],slate)

@lru_cache
def tile_row(az,roof):
    """Interlocking clay pantiles run from ridge to eave at the kindergarten."""
    n=Material('Barnehage • ridge rolls',roof)
    p=n.pos
    roof_u=n.vec('DOT_PRODUCT',p,(cos(az),sin(az),0.))
    roof_v=n.vec('DOT_PRODUCT',p,(-sin(az),cos(az),0.))
    roll=n.op('SINE',n.op('MULTIPLY',roof_u,26.63))
    pitch=n.op('FRACT',n.op('MULTIPLY',roof_v,3.977))
    lift=n.op('ADD',n.op('MULTIPLY',roll,.488),n.op('MULTIPLY',pitch,.42))
    wash=n.noise(p,1.11,5,.56)
    chips=n.noise(p,22.,5,.64)
    shade=n.mix(roll,'544037','8d6a53')
    colour=n.mix(.35,roof,shade)
    colour=n.mix(1.,colour,n.range(wash,.23,.74,.59,1.25),'MULTIPLY')
    colour=n.mix(1.,colour,n.range(chips,.23,.76,.58,1.27),'MULTIPLY')
    colour=n.mix(1.,colour,n.range(pitch,.01,.21,.431,1.),'MULTIPLY')
    n.bs('Base Color',colour)
    n.bs('Roughness',n.range(wash,.25,.76,.37,.634))
    n.bs('Normal',n.bump(lift,.67,.079,n.bump(chips,.45,.029)))
    return n.finish()

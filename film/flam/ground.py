"""Flåmselvi floodplain, gardens, roads and physical bridge decks.

Positions are kept in the valley survey frame. The ground shares its two-metre
grid and diagonal with the inner Kartverket terrain. No aerial imagery is used.
"""
import json,math
from functools import lru_cache
from .common import *
from .carpentry import Assembly,pin
from film.valley import height
W=ROOT/'work/flam'
@lru_cache
def layout():
    return json.load(open(W/'district.json'))
@lru_cache
def surface(k):
    return np.load(W/'surface.npz')[k]
def read(k,x,y,linear=False):
    ar=surface(k)
    lev=k=='level'
    scale=.5 if lev else 2.
    i=np.clip((x+490)*scale,0.,ar.shape[1]-1.001)
    j=np.clip((y+1450)*scale,0.,ar.shape[0]-1.001)
    if linear or lev:
        a=i.astype('i');b=j.astype('i')
        u=i-a;v=j-b
        r=(ar[b,a]*(1-u)+ar[b,a+1]*u)*(1-v)+(ar[b+1,a]*(1-u)+ar[b+1,a+1]*u)*v
    else:r=ar[np.rint(j).astype('i'),np.rint(i).astype('i')]
    return r if k in ('cover','river','level') else r*.25
def floodplain(x,y,z):
    return (x>-422)&(x<650)&(y>-782)&(y<792)&(z<30.)
def meadow():
    n=Material('Brekke • meadow and alluvial soil')
    p=n.pos
    blend=n.noise(p,.34,5,.61)
    broad=n.noise(p,.036,4,.61)
    # Pasture varies with drainage and mowing. Desaturate exposed cut tops.
    lawn=n.mix(n.range(broad,.31,.71),'233e11','6a8722')
    lawn=n.mix(n.range(blend,.27,.80,.035,.209),lawn,'99a251')
    uv=n.vec('SCALE',p,.232)
    thatch=n.ph('grass_ground',uv)
    rye=n.ph('leafy_grass',n.vec('SCALE',p,.335))
    v=n.mix(blend,thatch,rye)
    lawn=n.mix(.89,lawn,n.range(v,.003,.26,.26,1.18),'MULTIPLY')
    flecks=n.noise(p,6.747,3,.676)
    torn=n.noise(n.vec('ADD',p,n.vec('SCALE',blend,.362)),1.62,4,.645)
    tone=n.op('MULTIPLY',n.range(flecks,.355,.605,.405,1.43),n.range(torn,.32,.66,.556,1.34))
    lawn=n.mix(.773,lawn,tone,'MULTIPLY')
    lawn=n.mix(n.get('garden'),lawn,'2f6126','MULTIPLY')
    # Crop rows and irregular tracks in the hay. Break up the broad field.
    x,y,z=n.xyz(p)
    cross=n.op('ADD',x,n.op('MULTIPLY',y,.417))
    beat=n.op('ADD',n.op('MULTIPLY',cross,1.77),n.op('MULTIPLY',broad,4.1))
    rows=n.op('MULTIPLY_ADD',n.op('SINE',beat),.109,.91)
    weather=n.noise(p,.109,4,.566)
    lawn=n.mix(.92,lawn,n.op('MULTIPLY',n.range(weather,.27,.72,.58,1.31),rows),'MULTIPLY')
    patch=n.range(n.op('ADD',broad,n.op('MULTIPLY',weather,.24)),.638,.94)
    lawn=n.mix(n.op('MULTIPLY',patch,.3),lawn,'9a973e')
    lawn=n.mix(n.get('thicket'),lawn,'344219')
    meadow=n.mix(n.get('dust'),lawn,n.ph('gravel_road',n.vec('SCALE',p,.32)))
    gravel=n.ph('dry_river_pebbles',n.vec('SCALE',p,.48),'BOX')
    gravel=n.mix(1.,gravel,n.range(blend,.25,.72,.42,1.21),'MULTIPLY')
    exposed=n.range(n.op('ADD',n.get('beach'),n.op('MULTIPLY',blend,.34)),.37,.92)
    colour=n.mix(exposed,meadow,gravel)
    gneiss=n.ph('mossy_rock',n.vec('SCALE',p,.107),'BOX')
    gneiss=n.mix(1.,gneiss,(.256,.354,.201),'MULTIPLY')
    slope=n.range(n.xyz(n.N('NewGeometry').outputs['Normal'])[2],.54,.934,1.,0.)
    steep=n.op('MULTIPLY',slope,n.range(n.xyz(p)[2],14.,21.))
    colour=n.mix(steep,colour,gneiss)
    n.bs('Base Color',colour)
    n.bs('Roughness',n.range(blend,.26,.82,.56,.91))
    n.bs('Normal',n.bump(torn,.461,.206,n.bump(n.mix(exposed,v,gravel),.72,.148)))
    n.bs('Specular IOR Level',.075)
    return n.finish()
def floor():
    y,x=np.mgrid[-790:799:2,-430:659:2].astype('f')
    z=height(x,y)
    # Rejoin the valley near the 30 m contour. No intersecting coplanar faces.
    f=grid(x.shape[1],x.shape[0])
    f=f[z.ravel()[f].min(axis=1)<35.]
    x=x.ravel();y=y.ravel();z=z.ravel()
    a=np.unique(f);r=np.empty(len(x),'i');r[a]=np.arange(len(a))
    f=r[f];x=x[a];y=y[a];z=z[a]
    z=z+.012
    # Water returns mark the surface in DTM1. Lower the wetted centre only.
    depth=read('level',x,y)-z
    dig=np.clip((depth+.061)*3.16,0.,1.)*np.clip((3.5-read('water',x,y))/3.,0.,1.)
    z-=.965*dig
    v=np.column_stack([x,y,z])
    me=mesh('Lunden • floodplain',v,f[:,(0,1,2,0,2,3)].reshape(-1,3),meadow())
    dz=z-read('level',x,y)
    bank=np.clip((5.-read('water',x,y))/2,0,1)*np.clip((2.43-dz)/1.56,0,1)
    attr(me,'beach',bank)
    attr(me,'thicket',np.clip((z-17.)/18.,0.,.66))
    yard=read('house',x,y)
    verge=read('road',x,y)
    attr(me,'garden',np.clip((14-yard)*.07,0,.49))
    attr(me,'dust',np.maximum(np.clip((1.7-verge)*.48,0,.9),np.clip((1.6-yard)*.28,0,.55)))
    o=obj('Pastures and gravel beds',me)
    pin(o)
    return o
@lru_cache
def tarmac(k):
    n=Material('Flåmsdalsvegen • '+k)
    p=n.pos
    uv=n.vec('SCALE',p,.35 if k=='tarmac' else .43)
    tex='asphalt_04' if k=='tarmac' else 'gravel_road'
    a=n.ph(tex,uv)
    b=n.ph(tex,uv,'FLAT','Rough')
    e=n.get('edge')
    patches=n.noise(p,.46,5,.61)
    wear=n.range(n.op('ADD',e,n.op('MULTIPLY',.13,patches)),.937,1.108)
    # Faint longitudinal traces left by a pair of tyres, darker in damp patches.
    aggregate=n.noise(p,33.,2,.53)
    thin=n.noise(p,.116,4,.68)
    track=n.range(n.op('ABSOLUTE',n.op('SUBTRACT',e,.389)),.08,.261)
    grade=(.61 if k=='tarmac' else .735)
    tone=n.range(patches,.24,.68,.462*grade,1.29*grade)
    tone=n.op('MULTIPLY',tone,n.range(aggregate,.245,.778,.638,1.317))
    tone=n.op('MULTIPLY',tone,n.range(thin,.28,.7,.631,1.151))
    col=n.mix(.94,a,tone,'MULTIPLY')
    col=n.mix(.73,col,n.range(track,0,1,.799,1.),'MULTIPLY')
    col=n.mix(wear,col,n.ph('gravel_stones',n.vec('SCALE',p,.61)))
    n.bs('Roughness',n.op('ADD',n.range(patches,.33,.61,.348,.617),n.op('MULTIPLY',b,.26)))
    n.bs('Specular IOR Level',n.range(thin,.27,.65,.38,.177))
    if os.getenv('WALK') and k=='tarmac':
        # Moist chipseal. Fine quartz and black aggregate vary independently
        # of the binder. A tar-filled cut follows the local arc of the lane.
        rough=n.noise(p,93.,2,.65)
        chip=n.noise(p,64.,2,.69,.32)
        x,y,z=n.xyz(p)
        # The brighter part of the road was resurfaced. The repair cuts
        # straight across the road, immediately in front of the house.
        offset=n.get('station')
        apron=n.get('apron')
        width=n.op('ABSOLUTE',offset)
        edge=n.noise(p,8.2,4,.59)
        ds=n.op('ADD',n.op('MULTIPLY_ADD',x,.236,y),n.op('MULTIPLY',edge,.084))
        new=n.range(ds,251.76,251.84,.0,1.)
        baseline=n.mix(new,'a09d9c','7c7776')
        # Fine glued chippings, weak aggregate, residual bits of older binder.
        salt=n.range(n.op('MULTIPLY_ADD',rough,.63,chip),.63,1.007,.026,1.69)
        quartz=n.mix(.952,baseline,salt,'MULTIPLY')
        quartz=n.mix(.53,quartz,n.range(a,.013,.328,.603,1.25),'MULTIPLY')
        quartz=n.mix(.73,quartz,n.range(patches,.17,.71,.77,1.106),'MULTIPLY')
        quartz=n.mix(.51,quartz,n.range(thin,.236,.69,.763,1.04),'MULTIPLY')
        # Moist, feathered tyre marks only inside the chipsealed areas.
        follow=n.vec('DOT_PRODUCT',p,(.976,.225,0))
        fine=n.N('CombineXYZ')
        n.set(fine,'X',n.op('MULTIPLY',follow,4.68))
        n.set(fine,'Y',n.op('MULTIPLY',y,.296))
        rib=n.noise(fine.outputs[0],1.,4,.58)
        band=n.op('MULTIPLY_ADD',rib,.17,n.op('SUBTRACT',width,.884))
        polish=n.range(n.op('ABSOLUTE',band),.061,.245,1.,0.)
        dark=n.op('MULTIPLY',polish,n.range(thin,.296,.674,.162,.437))
        quartz=n.mix(dark,quartz,'574f4b','MULTIPLY')
        # A single continuous filled joint is visible south of the crossing.
        meander=n.noise(p,.259,2,.59)
        cut=n.op('MULTIPLY_ADD',meander,.143,n.op('ADD',offset,.581))
        cut=n.op('MULTIPLY_ADD',edge,.009,cut)
        tar=n.range(n.op('ABSOLUTE',cut),.011,.022,1.,.0)
        fringe=n.range(n.op('ABSOLUTE',cut),.013,.049,.37,0.)
        quartz=n.mix(fringe,quartz,'57524e','MULTIPLY')
        quartz=n.mix(tar,quartz,n.mix(1.,'242328',n.range(rough,.3,.723,.69,1.96),'MULTIPLY'))
        stripe=n.op('MULTIPLY',tar,apron)
        ws=n.op('MULTIPLY_ADD',n.noise(p,3.27,4,.61),.063,n.op('SUBTRACT',e,.031))
        curb=n.range(ws,.822,1.057,1.,0.)
        col=n.mix(n.op('MULTIPLY',apron,curb),col,quartz)
        n.bs('Roughness',n.mix(stripe,n.range(rough,.22,.75,.443,.76),.32))
        n.bs('Specular IOR Level',n.range(patches,.33,.63,.146,.259))
        aggregate=n.op('MULTIPLY_ADD',stripe,.33,chip)
    n.bs('Base Color',col)
    n.bs('Normal',n.bump(aggregate,.41,.0054,n.bump(a,.62,.021)))
    return n.finish()
def lane(pts,w,k,bridge=False,j=0):
    p=np.asarray(pts)
    x,y=p.T
    ds=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    t=np.linspace(0.,ds[-1],max(2,round(ds[-1]/(.256 if os.getenv("WALK") and j in (49,60) else .76))+1))
    x=np.interp(t,ds,x);y=np.interp(t,ds,y)
    dx=np.gradient(x);dy=np.gradient(y)
    dd=np.hypot(dx,dy);dd=np.maximum(.0001,dd)
    ax,ay=dy/dd,-dx/dd
    cuts=np.r_[-1.06,np.linspace(-1,1,9),1.06]
    if os.getenv("WALK") and j==49:cuts=np.r_[-1.06,-1.028,np.linspace(-1,1,17),1.028,1.06]
    wiggle=.023*np.sin(.543*t+.467*x)+.017*np.sin(4.21*t+.147*y)
    if os.getenv('WALK') and j in (49,60):
        wiggle+=.026*np.sin(t*5.17+1.99*np.cos(3.71*t))+.022*np.cos(t*8.4-9.1)
    w=w*.5
    X=x[:,None]+ax[:,None]*cuts*(w+wiggle[:,None])
    Y=y[:,None]+ay[:,None]*cuts*(w+wiggle[:,None])
    a=Assembly('Flåmselvi • bridge')
    if bridge:
        corners=height(x[[0,-1]],y[[0,-1]])
        z=np.linspace(*corners,len(x))+.12+.195*np.sin(t*pi/ds[-1])
        if j==111:
            # Haugen bru: surveyed deck at 13.5 m, 29 m clear between faces.
            center=int(np.argmin((x-225.)**2+(y+47.75)**2))
            span=t[center]+np.array([-15.55,15.55])
            z=np.interp(t,[0,span[0],span[1],ds[-1]],[corners[0]+.071,13.425,13.512,corners[1]+.071])
            transition=np.clip(np.minimum(t,ds[-1]-t)/5.6,0.,1.)
            w=1.925+.619*transition
            X=x[:,None]+ax[:,None]*cuts*w[:,None]
            Y=y[:,None]+ay[:,None]*cuts*w[:,None]
        Z=z[:,None]
        steel=solid('Parapet','77817c',.44,.42)
        pebble=solid('Abutments','767774',.79)
        if j==111:
            steel=solid('Haugen • forest enamel','204134',.39,.31)
            pebble=solid('Haugen • poured concrete','bbb2a3',.74)
        for side in [-1,1]:
            pos=np.column_stack([x+side*ax*w,y+side*ay*w,z])
            for i,(p,q) in enumerate(zip(pos[:-1],pos[1:])):
                a.beam(p-[0,0,.281],q-[0,0,.281],.27,.72,pebble)
                a.rod(p,p+[0,0,1.02],.034,steel,5)
                for h in [.25,.55,1.02]:a.rod(p+[0,0,h],q+[0,0,h],.026,steel,6)
                if j==111:
                    a.beam(p-[0,0,.534],q-[0,0,.534],.285,.854,pebble)
                    a.beam(p+[0,0,.311],q+[0,0,.311],.114,.246,steel)
                    for j0 in (.16,.35,.56,.78):
                        foot=(1.-j0)*p+j0*q
                        a.rod(foot+[0,0,.32],foot+[0,0,1.035],.014,steel,5)
        if j==111:
            for edge in span:
                i=int(np.argmin(abs(t-edge)))
                a.set((x[i],y[i],z[i]),(0,0,math.atan2(dy[i],dx[i])))
                a.box((0,0,-3.54),(1.92,5.644,7.02),pebble)
                a.box((0,0,-.743),(2.33,5.816,.59),pebble)
                for sign in [-1,1]:
                    a.box(((-1 if edge<span.mean() else 1)*1.429,sign*2.517,-1.97),(3.428,.486,3.598),pebble)
            a.set()
        pin(a.finish())
    else:Z=height(X,Y)+.067
    Z=Z+.038*(1-cuts**2)+.0027*(j%6)-np.maximum(abs(cuts)-1,0)*3.01
    if not bridge:
        Z-=.096*(1-np.clip(np.minimum(t,ds[-1]-t)[:,None]*1.73,0,1))
    v=np.column_stack([X.ravel(),Y.ravel(),Z.ravel()])
    e=np.broadcast_to(abs(cuts),X.shape).ravel().copy()
    if os.getenv("WALK") and j==49:
        e=e+np.clip((e-.844)*5.8,0,1)*(.024*np.sin(24.132*Y.ravel())+.021*np.cos(6.5*Y.ravel()+X.ravel()))
    f=grid(X.shape[1],X.shape[0])
    return v,f,e
def roads(cam):
    data={'tarmac':[],'lane':[]}
    roads=layout()['roads']
    main_lane=None
    for i,(k,w,pts) in enumerate(roads):
        if i==49:pts=pts+roads[109][2][1:]
        if i==109:continue
        if i==60 and os.getenv('WALK'):
            pts=pts[:-2]+[(102.29,219.919)]
        # LiDAR under the deck is water, including part of both approaches.
        if i==106:pts=pts[:-9]
        if i==107:pts=pts[7:]
        if i==111:pts=roads[106][2][-11:-1]+pts+roads[107][2][1:9]
        x,y=np.array(pts).T
        if np.min(np.hypot(x-cam[0],y-cam[1]))>775:continue
        if len(pts)<2:continue
        if i==49:main_lane=len(data['tarmac'])
        data['lane' if k=='lane' else 'tarmac'].append(lane(pts,w,k,k=='bridge',i))
    # A service entrance beside the school and driveways below the red house.
    for coords,w in [([(80.,216.2),(91.,216.2),(96,217.75)],4.2),
                     ([(77.,237.),(77.,240.4)],2.9),
                     ([(93.16,250.81),(97.82,252.7)],2.76),
                     ([(93.13,248.61),(98.8,250.7)],3.49),
                     ([(104.0,249.8),(118.,254.7)],5.2)]:
        data['tarmac'].append(lane(coords,w,'tarmac',False,3))
    if os.getenv('WALK'):
        data['tarmac'].append(lane([(99.22,251.28),(115.64,254.9)],8.72,'tarmac',False,5))
    # Gravel connections from the river walk to the small farmsteads.
    for path,w in [
        ([(124.,2.7),(123.7,-7.5),(116.,-17.),(113.,-30.),(114.2,-44.)],3.25),
        ([(116.,-18.),(121.,-23.6),(125.,-24.4)],3.9),
        ([(114.2,-27.9),(102.,-28.),(95.,-25.),(84.,-27.),(80.,-33.)],2.31),
        ([(80.,-44.),(82.,-38.7),(81.5,-33.),(77.,-30.)],2.29),
        ([(62.,-55.),(55.,-50.3),(52.,-50.)],3.05),
        ([(175.,-36.),(161.,-29.),(148.,-24.)],2.97)]:
        data['lane'].append(lane(path,w,'lane',False,2))
    for k,entries in data.items():
        f=[];p=[];e=[];ct=0
        for v,face,ed in entries:
            p.append(v);e.append(ed);f.append(face+ct);ct+=len(v)
        me=mesh('Brekke • '+k,np.concatenate(p),np.concatenate(f),tarmac(k))
        attr(me,'edge',np.concatenate(e))
        if os.getenv('WALK') and k=='tarmac':
            v=np.concatenate(p)
            # Signed distance in road coordinates across the circular crown.
            offset=np.zeros(len(v),'f');apron=offset.copy()
            if main_lane is not None:
                index=sum(len(e[0]) for e in entries[:main_lane])
                N=len(entries[main_lane][0])
                t=np.r_[-1.06,-1.028,np.linspace(-1,1,17),1.028,1.06]
                it=slice(index,index+N)
                # Points are stored north to south, so the right normal is west.
                offset[it]=np.tile(-2.175*t,N//len(t))
                yy=v[it,1];apron[it]=np.clip((yy-189.)*.2,0.,1.)*np.clip((342.-yy)*.3,0.,1.)
            attr(me,'station',offset);attr(me,'apron',apron)
        pin(obj('Lanes • '+k,me))
def make(cam):
    floor()
    roads(cam)

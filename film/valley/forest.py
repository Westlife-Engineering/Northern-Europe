"""Deterministic hillside forest, using irregular crowns and short spur foliage."""
import bpy,os
import numpy as np
from math import pi
from . import terrain as t
from .blend import mesh,Shader
from .stone import fb
def points(quality):
    rng=np.random.default_rng(7625)
    arrays=[]
    # Keep a full-density visible canopy even near grazing angles.
    rings=[(875,3.6),(1590,5.05),(2430,8.1)] if quality=='final' else [(875,4.37),(1420,6.15),(1850,10.1)]
    inner=0
    for rad,s in rings:
        grid=np.arange(-rad,rad,s,dtype='f')
        x,y=np.meshgrid(grid,grid)
        x=x.ravel()+rng.uniform(-.5,.5,x.size)*s
        y=y.ravel()+rng.uniform(-.5,.5,y.size)*s
        f=(np.maximum(abs(x),abs(y))>inner)
        x,y=x[f],y[f]
        z=t.surface(x,y)
        dx=(t.surface(x+2,y)-t.surface(x-2,y))/4
        dy=(t.surface(x,y+2)-t.surface(x,y-2))/4
        n=1/np.sqrt(1+dx*dx+dy*dy)
        cover,soil,water=t.ecology(x,y,z,n)
        keep=(rng.random(len(x))<cover)&(z>27)&(water<.32)
        x,y,z,n=x[keep],y[keep],z[keep],n[keep]
        k=len(x)
        grove=np.sin(.013*x+.021*y)+.91*np.cos(.042*y-.017*x)+.55*np.sin(.071*x+.09*y)
        wet_birch=t.smooth((-x+120)/390)*t.smooth((y+188)/214)
        spruce=grove+.81*rng.standard_normal(k)>1.61+wet_birch*1.43
        # Meadow and open rock shelf immediately below the pitch at Brekke.
        # The fenced meadow and dry rock rise are visible left of the lower spray.
        heather=np.exp(-((x+453)/40)**2-((y-168)/42)**2)
        boulder=np.exp(-((x+422)/29)**2-((y-324)/39)**2)
        scrub=1-.67*heather-.14*boulder
        wetland=t.smooth((203-z)/74)*t.smooth((x+510)/63)*t.smooth((-x-172)/180)
        reduction=1-.32*wetland
        school=t.smooth((-x+90)/259)*t.smooth((y+60)/163)
        bank,meadow,dell,scarp=t.fieldmarks(x,y,z)
        reduction*=1-np.maximum.reduce([bank*.57,meadow*.68,dell*.69,scarp*.61])
        variation=fb(x/39,y/37,True)+.54*fb((x+z*.43)/19,y/16)
        reduction*=np.clip(1+.197*variation*school,.59,1.31)
        r=rng.integers(0,9,k)
        # Related trees share canopy hues and branching habits within a stand.
        lineage=np.floor(.5+4+1.74*fb(x/35,(y+z*.28)/31,True)+.87*fb(y/9,x/12))
        cluster=rng.random(k)<.73
        r[cluster]=np.clip(lineage[cluster],0,8)
        r[spruce]=rng.integers(9,13,spruce.sum())
        # The final half metre of the trunk extends into the hill; steep slopes need more.
        size=np.clip((.96+.085*grove+.19*rng.standard_normal(k))*(.67+.33*t.smooth((n-.46)/.28))*(1-.46*t.smooth((z-450)/480)),.33,1.62)
        size*=np.where(spruce,1.05,1)*(.87-.106*wet_birch)*scrub*reduction
        width=size*(s/4.05)**.55*(1.08+.165*rng.standard_normal(k))
        arrays.append(np.column_stack([x,y,z,r,rng.uniform(-pi,pi,k),width,size]))
        inner=rad
    # Low birch, juniper and brush fill openings along unsheltered cliff edges.
    k=99000 if quality=='final' else 53000
    x=rng.uniform(-778,305,k)
    y=rng.uniform(-753,768,k)
    z=t.surface(x,y)
    dx=(t.surface(x+2,y)-t.surface(x-2,y))/4
    dy=(t.surface(x,y+2)-t.surface(x,y-2))/4
    n=1/np.sqrt(1+dx*dx+dy*dy)
    cover,soil,water=t.ecology(x,y,z,n)
    shelf=(x+431)**2/31**2+(y-175)**2/24**2<1
    f=((cover<.67)|(z<68)|shelf)&(z>26)&(n>.34)&(z<662)&(water<.36)
    f&=rng.random(len(x))<(.78+.22*np.sin(.13*x-.075*y)-shelf*.29)
    x,y,z=x[f],y[f],z[f]
    k=len(x)
    size=rng.uniform(.135,.37,k)
    arrays.append(np.column_stack([x,y,z,rng.integers(0,9,k),rng.uniform(-pi,pi,k),size*1.46,size]))
    # Scrub crowns sit between taller clumps on the steep, wet bank. Their
    # oblate habit and irregular height break the shortest direct sightlines.
    k=26600 if quality=='final' else 14300
    x=rng.uniform(-520,-167,k)
    y=rng.uniform(55,484,k)
    z=t.surface(x,y)
    dx=(t.surface(x+1,y)-t.surface(x-1,y))/2
    dy=(t.surface(x,y+1)-t.surface(x,y-1))/2
    n=1/np.sqrt(1+dx*dx+dy*dy)
    wet=fb(x/31,y/22,True)+.42*fb((x+z*.21)/9,y/9)
    ok=(n>.28+wet*.043)&(z>27)&(z<219)
    ok&=rng.random(len(x))<.78+.16*wet
    x,y,z=x[ok],y[ok],z[ok]
    k=len(x);size=rng.uniform(.075,.267,k)
    arrays.append(np.column_stack([x,y,z,rng.integers(0,9,k),rng.uniform(-pi,pi,k),size*rng.uniform(1.19,2.17,k),size]))
    # Additional alder and shrubby birch on both lips of the ravine below the pool.
    k=9300 if quality=='final' else 5200
    x=rng.uniform(-531,-312,k)
    y=-t.flow(x,x*0)+rng.normal(0,24,k)
    z=t.surface(x,y)
    keep=(z>35)&(z<161)&((x>-492)|(abs(t.flow(x,y))>24))
    x,y,z=x[keep],y[keep],z[keep]
    k=len(x)
    size=rng.uniform(.27,.71,k)
    arrays.append(np.column_stack([x,y,z,rng.integers(0,9,k),rng.uniform(-pi,pi,k),size*1.34,size]))
    # Birch and juniper on the rocky banks. The camera sees across the short
    # crest of Brekkeelvi above the upper ledge and through leaves at the lip.
    k=4970 if quality=='final' else 2890
    x=rng.uniform(-609,-515,k)
    y=rng.uniform(157,301,k)
    z=t.surface(x,y)
    dx=(t.surface(x+2,y)-t.surface(x-2,y))/4
    dy=(t.surface(x,y+2)-t.surface(x,y-2))/4
    n=1/np.sqrt(1+dx*dx+dy*dy)
    f=(n+.118*np.sin(.32*x-.27*y)>.43)&((x<-579)|(abs(t.flow(x,y)+2)>21))
    x,y,z=x[f],y[f],z[f];k=len(x)
    size=rng.uniform(.09,.32,k)
    arrays.append(np.column_stack([x,y,z,rng.integers(0,9,k),rng.uniform(-pi,pi,k),size*1.68,size]))
    # The headwater slopes around Flåm kyrkje to the snowline need silhouettes
    # several kilometres back. Thin to individual 2-5 px crowns in the distance.
    for far,s in [(4400,7.8),(7600,12.6)]:
        xx,yy=np.meshgrid(np.arange(-2440,6201,s),np.arange(-far,-inner,s))
        x=xx.ravel()+rng.uniform(-.5,.5,xx.size)*s
        y=yy.ravel()+rng.uniform(-.5,.5,yy.size)*s
        z=t.surface(x,y)
        dx=(t.surface(x+9,y)-t.surface(x-9,y))/18
        dy=(t.surface(x,y+9)-t.surface(x,y-9))/18
        cover,soil,water=t.ecology(x,y,z,1/np.sqrt(1+dx*dx+dy*dy))
        # Avoid a straight treeline along a constant azimuth in the terminal shot.
        drift=69*np.sin(.018*x+.041*y)+102*np.sin(.013*x-.008*y)
        fringe=t.smooth((6170-x+drift)/840)*t.smooth((x+2390-drift)/570)*t.smooth((y+7510+drift)/500)
        keep=(rng.random(len(x))<cover*.84*fringe)&(z>48)
        x,y,z=x[keep],y[keep],z[keep]
        k=len(x)
        r=rng.integers(0,12,k)
        size=rng.uniform(.6,1.13,k)*(1-.49*t.smooth((z-381)/562))
        arrays.append(np.column_stack([x,y,z,r,rng.uniform(-pi,pi,k),size*(s/4.05)**.47,size]))
        inner=far
    # The reverse view includes a wooded bank above the fjord to the north.
    xx,yy=np.meshgrid(np.arange(-2720,3920,12),np.arange(rings[-1][0],5280,12))
    x=xx.ravel()+rng.uniform(-6,6,xx.size)
    y=yy.ravel()+rng.uniform(-6,6,yy.size)
    z=t.surface(x,y)
    dx=(t.surface(x+9,y)-t.surface(x-9,y))/18
    dy=(t.surface(x,y+9)-t.surface(x,y-9))/18
    cover,_,_=t.ecology(x,y,z,1/np.sqrt(1+dx*dx+dy*dy))
    a=t.smooth((x+2610)/490)*t.smooth((3910-x)/536)*t.smooth((5260-y)/600)
    f=(z>14)&(rng.random(len(x))<a*cover*.77)
    x,y,z=x[f],y[f],z[f]
    k=len(x);size=rng.uniform(.61,1.16,k)
    arrays.append(np.column_stack([x,y,z,rng.integers(0,12,k),rng.uniform(-pi,pi,k),size*1.97,size]))
    data=np.concatenate(arrays).astype('f')
    near=(np.maximum(abs(data[:,0]),abs(data[:,1]))<1536)&(data[:,2]>66)
    if near.any():
        anchors=data[near,:3].copy()
        t.precalc(anchors)
        data[near,:3]=anchors
    x,y,z=data[:,:3].T
    # The open slot between the separated columns is bare, wet stone.
    gap=np.interp(x,[-607,-597,-579,-575,-568,-532,-515,-493,-487],[0,3,4,7,20,23,26,24,0])
    channel=(abs(t.flow(x,y)+1.4)<gap)
    bank,meadow,dell,scarp=t.fieldmarks(x,y,z)
    # The yellow-green strip of pasture below the ledge recurs in both views.
    pasture=rng.random(len(x))<np.maximum.reduce([meadow*.69,bank*.89,dell*.59,scarp*.42])
    # Keep a few short, irregular chips of new growth along the open edge.
    pasture&=(data[:,6]>.21)|(rng.random(len(x))<.55+.39*bank)
    springs=t.smooth((x+483)/64)*t.smooth((-x-303)/45)*t.smooth((y-185)/36)*t.smooth((307-y)/57)
    data[:,5:7]*=(1-.44*springs[:,None])
    data=data[~(t.clearings(x,y)|channel|pasture)]
    x,y,z=data[:,:3].T
    shoulder=t.smooth((-y-174)/137)*t.smooth((y+780)/190)*t.smooth((z-35)/36)
    shoulder*=t.smooth((x+332)/116)*t.smooth((415-x)/130)*t.smooth((436-z)/104)
    uphill=t.smooth((-y-986)/994)*t.smooth((z-199)/442)
    data[:,5]*=(1-.152*shoulder)*(1-.13*uphill)
    data[:,6]*=1-.263*shoulder
    from . import margin,west
    data=west.thickets(data,quality)
    ledges=margin.ledge_points(quality)
    church=margin.headwaters(quality)
    print('Flåmsdalen • understorey',len(ledges),len(church),flush=True)
    return np.concatenate([data,ledges,church]).astype('f')
def crown(index,col,mat,dense):
    random=np.random.default_rng(201+index)
    V,F,C=[],[],[]
    conifer=8<index<13
    shrub=index>=13
    def blob(p,r,color,branches=8,stacks=4,rough=.22,skirt=False):
        o=len(V)
        a=np.tile(np.arange(branches),stacks+1)*(2*pi/branches)
        t=np.repeat(np.linspace(-1,1,stacks+1),branches)
        a+=np.repeat(random.uniform(-.33,.33,stacks+1),branches)
        w=np.maximum(0,1-t*t)**.485
        if skirt:w=(1-t)*.53*np.clip((t+1)*4+.18,.16,1)
        d=w*random.uniform(1-rough,1+rough,len(w))
        v=np.stack([np.cos(a)*d,np.sin(a)*d,t+.23*w*random.normal(0,rough,len(t))],axis=1)
        V.extend(v*r+p)
        l=(.82+.27*t+.15*random.normal(size=len(t))).clip(.24,1.4)
        C.extend(color*l[:,None])
        for j in range(stacks):
            for i in range(branches):
                u=o+j*branches+i; v=o+j*branches+(i+1)%branches
                if j>0 or skirt:F.append((u,v,v+branches))
                if j<stacks-1:F.append((u,v+branches,u+branches))
    def twig(p,q,r,color):
        o=len(V)
        d=np.asarray(q)-p
        e=np.cross(d,[1,0,0] if abs(d[0])<.75*np.linalg.norm(d) else [0,1,0])
        e/=np.linalg.norm(e);f=np.cross(e,d);f/=np.linalg.norm(f)
        for j in range(5):
            a=j*2*pi/5
            u=e*np.cos(a)+f*np.sin(a)
            V.extend([p+u*r,q+u*r*.22]);C.extend([color,color])
            m,n=o+j*2,o+((j+1)%5)*2
            F.extend([(m,m+1,n),(n,m+1,n+1)])
    def spray(center,r,tint,count):
        # Terminal sprays follow individual crown lobes. Each pointed leaf cluster
        # has a bent midrib and two oblique faces to catch skylight at grazing angles.
        dirs=random.standard_normal((count,3))
        dirs[:,2]=np.maximum(-.74,dirs[:,2])
        dirs/=np.linalg.norm(dirs,axis=1,keepdims=True)
        size=random.uniform(.136,.356,count)
        dist=random.uniform(.64,1.33,count)[:,None]
        p=center+dirs*dist*r
        heading=dirs+random.normal(size=dirs.shape)*.51
        if not conifer:
            heading[:,2]-=.84*dist[:,0]**2
        heading/=np.linalg.norm(heading,axis=1,keepdims=True)
        right=np.cross(heading,random.normal(size=dirs.shape))
        right/=np.linalg.norm(right,axis=1,keepdims=True)
        up=np.cross(right,heading)
        x=heading*size[:,None]
        y=right*size[:,None]*random.uniform(.37,.79,count)[:,None]
        z=up*size[:,None]*random.uniform(.15,.42,count)[:,None]
        verts=np.stack([p-x,p+y,p+x,p-y,p+z],axis=1)
        idx=len(V)+np.arange(count)*5
        f=np.array([[0,1,4],[1,2,4],[2,3,4],[3,0,4]],np.int32)
        V.extend(verts.reshape(-1,3))
        F.extend((f[None,:,:]+idx[:,None,None]).reshape(-1,3))
        leaf=tint*random.uniform(.78,1.61,(count,1))
        C.extend((leaf[:,None,:]*np.array([.83,1,1.16,.95,1.24])[None,:,None]).reshape(-1,3))
    bark=np.array([.077,.072,.059])
    if index<16:
        twig(np.array([0.,0.,-2.4]),np.array([.05,.1,1.89 if shrub else 9]),.087 if shrub else .147,bark)
    if index>=16:
        # Flåm • slender trunks breaking through an irregular, diffuse crown.
        # The stems fan out, each bearing two or three strongly asymmetric limbs.
        slot=index-16
        tint=np.array([[.059,.138,.052],[.098,.162,.043],[.061,.157,.047],
                       [.072,.157,.063],[.127,.184,.046]])[slot]
        bark=np.array([.18,.179,.132])*(.74+.16*slot)
        shafts=[6,5,7,6,5][slot]
        spread=[1.08,1.25,.89,1.21,.84][slot]
        base=np.array([0.,0.,-1.5])
        wind=random.uniform(-1.31,1.31,2)
        whole=random.uniform(8.6,10.5)
        for j in range(shafts):
            az=j*2.399+random.uniform(-.36,.36)
            direction=np.array([np.cos(az),np.sin(az)])
            size=random.uniform(.49,.98) if j else 1.
            pitch=(1.-size)*3.4+.44
            joint=np.r_[direction*.31*spread,whole*size*.25]
            end=np.r_[direction*pitch*spread+wind*size,whole*size]
            mid=joint*.42+end*.58+np.r_[direction*random.uniform(-.27,.18),-.24]
            twig(base,joint,.121,bark)
            twig(joint,mid,.109,bark*.88)
            twig(mid,end,.067,bark*.71)
            for arm in range(5 if dense else 4):
                angle=az+arm*1.89+random.uniform(-.82,.62)
                reach=random.uniform(.98,1.86)*spread
                v=np.r_[reach*np.cos(angle),reach*np.sin(angle),random.uniform(.44,1.81)]
                fork=mid+(end-mid)*arm/5
                tip=fork+v
                twig(fork,tip,.039,bark*.74)
                leaf=tint*(1.24-.074*arm)*random.uniform(.77,1.22)
                r=random.uniform(.73,1.25)*np.array([1.22*spread,.99*spread,1.02])
                blob(tip,r*.69,leaf*.84,7,4,.49)
                spray(tip,r,leaf,95 if dense else 30)
                for i in range(3 if dense else 2):
                    d=random.normal(0,.52,3)
                    p=tip+(d+.23*v)*r
                    blob(p,r*random.uniform(.33,.59),leaf*random.uniform(.79,1.19),6,3,.47)
                    if dense:spray(p,r*.53,leaf,23)
    elif shrub:
        tint=np.array([[.11,.194,.041],[.055,.139,.056],[.107,.168,.065]][index-13])
        count=13 if dense else 9
        lean=random.uniform(-.55,.55,2)
        for i in range(count):
            a=i*2.398+random.normal()*.15
            h=i/count
            d=random.uniform(.94,1.88)*(1-.67*h**2)
            center=np.array([d*np.cos(a),d*np.sin(a),.59+2.46*h+random.normal()*.29])
            center[:2]+=lean*h
            r=np.array([1.04,1.1,.79])*random.uniform(.81,1.38)
            joint=np.array([.63*center[0],.63*center[1],center[2]*.91])
            twig(np.array([0.,0.,.24]),joint,.038,bark)
            twig(joint,center,.024,bark)
            c=tint*random.uniform(.77,1.19)*(.67+h*.52)
            blob(center,r*.8,c,6,4,.37)
            spray(center,r,c,97 if dense else 24)
            if dense:
                q=center+r*np.array([.72*np.cos(a),.72*np.sin(a),-.54])
                blob(q,r*.49,c*.81,5,3,.48)
                spray(q,r*.59,c,31)
    elif not conifer:
        tint=np.array([[.083,.132,.027],[.11,.158,.033],[.065,.103,.024],[.109,.153,.039],[.091,.137,.029],[.069,.145,.048],[.097,.163,.045],[.064,.116,.038],[.11,.161,.046]][index])
        tint=.68*tint+.32*np.array([.062,.154,.076])
        tint*=np.array([[1.08,1.27,1.17],[1.23,1.28,1.12],[.89,.94,1.06],[1.03,1.14,1.02],[1.03,1.06,1.06],[.84,1.01,.96],[.94,1.14,1.06],[.78,.92,.85],[1.02,1.15,1.03]][index])
        count=17 if dense else 12
        narrow=[.78,.92,.68,.87,1.04,1.08,.88,.62,1.06][index]
        droop=[.12,.62,.94,.48,.21,.35,.65,.94,.17][index]
        lean=random.uniform(-.58,.58,2)
        for i in range(count):
            a=i*2.4+random.normal()*.17
            h=i/count
            d=random.uniform(1.15,2.25)*(1-.8*h**3)*narrow
            center=np.array([d*np.cos(a),d*np.sin(a),4.38+6.4*h+random.normal()*.59])
            center[:2]+=lean*h
            center[2]-=.7*droop*d
            size=random.uniform(.74,1.31)
            r=np.array([1.55*narrow,1.52*narrow,1.62+.47*droop])*size
            joint=np.array([.53*center[0],.53*center[1],center[2]-.21])
            twig(np.array([0.,0.,center[2]*.54]),joint,.051,bark)
            twig(joint,center,.029,bark)
            c=tint*random.uniform(.74,1.17)*(.64+.49*h)
            blob(center,r*.76,c,8 if dense else 6,4 if dense else 3,.42)
            spray(center,r,c,148 if dense else 28)
            for j in range(4 if dense else 2):
                u=random.uniform(-1,1,3);u/=np.linalg.norm(u)
                q=center+u*r*.93
                q[2]-=droop*.51
                r1=r*random.uniform(.24,.48)
                c1=c*random.uniform(.86,1.24)
                blob(q,r1,c1,6,3,.43)
                if dense:spray(q,r1*1.16,c1,16)
    else:
        tint=np.array([[.025,.073,.032],[.033,.065,.029],[.041,.077,.03],[.046,.08,.037]][index-9])
        for i in range(16):
            h=i/13; a=i*2.4
            rad=(2.68-.48*random.random())*(1-.73*h**1.7)
            center=np.array([.19*np.cos(a),.17*np.sin(a),3.05+9.7*h])
            r=np.array([rad,rad,1.55+.33*random.random()])
            color=tint*(.65+.61*h)*random.uniform(.8,1.17)
            blob(center,r,color,13 if dense else 9,5 if dense else 4,.38,True)
            spray(center,r*.78,color,38 if dense else 9)
            if dense:
                for j in range(4):
                    u=a+j*1.57
                    blob(center+np.array([.66*rad*np.cos(u),.66*rad*np.sin(u),-.28]),r*.45,color,7,3,.34,True)
    # Instance on Points indexes children alphabetically. Use a numeric prefix
    # so additional broadleaf or shrub variants cannot reshuffle the conifers.
    species='Bramble' if shrub else 'Spruce' if conifer else 'Birch'
    return mesh(f'Flåmsdalen • {index:02d} {species}',np.array(V),np.array(F),mat,np.array(C),col)
def instances(data,collection):
    ob=mesh('Flåmsdalen • Hillside crowns',data[:,:3])
    n=len(data)
    def attribute(name,dtype,values):
        ob.data.attributes.new(name,dtype,'POINT')
        ob.data.attributes[name].data.foreach_set('vector' if dtype=='FLOAT_VECTOR' else 'value',values.ravel())
    from .aspect import aspect
    from . import west
    attribute('Aspect','FLOAT',west.wood(*data[:,:3].T,aspect(*data[:,:3].T)))
    attribute('kind','INT',data[:,3].astype(np.int32))
    attribute('turn','FLOAT_VECTOR',np.column_stack((np.zeros((n,2),'f'),data[:,4])))
    attribute('sizeXYZ','FLOAT_VECTOR',data[:,[5,5,6]])
    tree=bpy.data.node_groups.new('Flåmsdalen • Stand','GeometryNodeTree')
    for direction in ['INPUT','OUTPUT']:tree.interface.new_socket(name='Geometry',in_out=direction,socket_type='NodeSocketGeometry')
    def node(kind,x,y):
        a=tree.nodes.new(kind);a.location=(x,y);return a
    link=tree.links.new
    inn=node('NodeGroupInput',-420,400)
    ot=node('NodeGroupOutput',320,300)
    src=node('GeometryNodeCollectionInfo',-420,210)
    src.inputs['Collection'].default_value=collection
    src.inputs['Separate Children'].default_value=True
    src.inputs['Reset Children'].default_value=True
    emit=node('GeometryNodeInstanceOnPoints',60,300)
    emit.inputs['Pick Instance'].default_value=True
    link(src.outputs[0],emit.inputs['Instance'])
    link(inn.outputs[0],emit.inputs['Points'])
    for i,(k,inp) in enumerate([('kind','Instance Index'),('turn','Rotation'),('sizeXYZ','Scale')]):
        a=node('GeometryNodeInputNamedAttribute',-410,-90-i*185)
        a.data_type='INT' if i==0 else 'FLOAT_VECTOR'
        a.inputs['Name'].default_value=k
        if i==1 and os.getenv('VALLEY_SWAY','2') in ('1','2'):
            from . import gust
            gust.stem(node,link,attribute,a.outputs[0],emit.inputs[inp],data)
        else:
            link(a.outputs[0],emit.inputs[inp])
    link(emit.outputs[0],ot.inputs[0])
    ob.modifiers.new('Slope trees','NODES').node_group=tree
    return ob
def build(quality,mask,view=None):
    data=points(quality)
    if view is not None:
        x,y,dx,dy,hfov=view
        norm=np.hypot(dx,dy)
        if not norm or not 0<hfov<=360:
            raise ValueError('Use a non-zero horizontal direction and FOV in (0, 360]')
        u=data[:,0]-x
        v=data[:,1]-y
        along=(dx*u+dy*v)/norm
        d=np.hypot(u,v)
        # An 18-degree margin plus lateral clearance accommodates the solar
        # shadow footprint behind the frame. Local canopy is retained all around.
        ca=np.cos(np.radians(min(hfov*.5+18,180)))
        data=data[(d<235)|(along>ca*d-92)]
    if mask is not None:data=data[~np.broadcast_to(np.asarray(mask(*data[:,:3].T),bool),(len(data),))]
    if not len(data):return []
    s=Shader('Hillside foliage')
    c=s.attr('Stone',-850,260)
    p=s.node('NewGeometry',-1100,-180).outputs['Position']
    noise=s.noise(p,2.13,2,.63,-820,-180)
    gain=s.math('MULTIPLY',noise,1.66,-570,0)
    patch=s.noise(p,.044,3,.56,-1120,-602)
    wide=s.math('MULTIPLY',patch,1.6,-791,-602)
    value=s.math('ADD',wide,.216,-569,-602)
    climate=s.node('Attribute',-1120,-974)
    climate.attribute_type='INSTANCER'
    climate.attribute_name='Aspect'
    bias=s.math('ADD',climate.outputs['Fac'],1.,-817,-940)
    value=s.math('MULTIPLY',value,bias,-572,-865)
    lit=s.math('MULTIPLY',gain,value,-345,-554)
    tint=s.vec('MULTIPLY',c,lit,-320,130)
    bump=s.node('Bump',-50,-150)
    s.to(.86,bump.inputs['Strength']);s.to(.32,bump.inputs['Distance'])
    s.to(noise,bump.inputs['Height'])
    mat=s.diffuse(tint,bump.outputs['Normal'])
    # Approximate multiply scattered skylight within unresolved, thin foliage.
    # Transparent stochastic lobes were too noisy in distant crowns.
    fill=s.node('Emission',425,-347)
    green=s.vec('MULTIPLY',c,value,-61,-579)
    s.to(green,fill.inputs['Color']);s.to(.228,fill.inputs['Strength'])
    add=s.node('AddShader',895,-62)
    s.to(s.tree.nodes.get('Diffuse BSDF').outputs[0],add.inputs[0])
    s.to(fill.outputs[0],add.inputs[1])
    s.out.location=1110,0
    s.to(add.outputs[0],s.out.inputs[0])
    mat.cycles.emission_sampling='NONE'
    col=bpy.data.collections.new('Flåmsdalen • Slope tree library')
    for i in range(21 if (data[:,3]>=16).any() else 16):
        ob=crown(i,col,mat,quality=='final')
        if (i<13 or i>=16) and os.getenv('VALLEY_SWAY','2') in ('2','3'):
            from . import gust
            gust.flex(ob,i)
    print('Flåmsdalen crowns',len(data),flush=True)
    return [instances(data,col)]

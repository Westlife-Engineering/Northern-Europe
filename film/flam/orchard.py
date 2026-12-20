"""Plants on the alluvial fans. Summer hay, trees on the allotment boundaries,
and willow scrub at the feet of the cliffs. All crowns rooted in the survey."""
from .common import *
from .ground import read,height
from .stands import variation,sat,batch
from .carpentry import Assembly,pin
from . import groves

def scrub(n):
    rng=np.random.default_rng(66421)
    def tree(x,y,h,kind='bush',wd=1.):
        if y>200 and (read('water',x,y)<.046 or height(x,y)<read('level',x,y)+.44):return
        n.add(x,y,h,kind,wd)
    def belt(x0,y0,x1,y1,h,r,wd=1.,gap=0.):
        ct=math.ceil(math.hypot(x1-x0,y1-y0)/(max(.73,h*.452)))
        for u in np.linspace(0,1,ct):
            if rng.random()<gap:continue
            x=(1-u)*x0+u*x1+rng.normal(0,r)
            y=(1-u)*y0+u*y1+rng.normal(0,r)
            if read('road',x,y)<.623 or read('track',x,y)<.89 or read('river',x,y)>0:continue
            sz=rng.uniform(.54,1.28)*h
            tree(x,y,sz,'bush' if sz<4.24 else 'alder',wd*rng.uniform(.78,1.16))
    # Vegetation scrapes by the base of the eroded rock and the tunnel approach.
    if n.shot==1:
        x=rng.uniform(-377,470,35700)
        y=rng.uniform(-692,684,len(x));z=height(x,y)
        d=np.hypot(x-n.view[0],y-n.view[1])
        house=read('house',x,y)
        hill=(z>19)&(z<40.)&(y<108)&(x>38.)
        slope=np.hypot(height(x+1,y)-height(x-1,y),height(x,y+1)-height(x,y-1))*.5
        exposure=sat((slope-.136)*2.7)
        patch=variation(x*.831,y*.711)+.29*np.sin(.38*x-.266*y)
        bush=(house<10.)&(house>2.)&(y<437)&(patch>-.44)
        farm=(house<18)&(house>9.5)&(y<442)&(patch>.16)
        valid=(hill&(patch*1.2+exposure*1.72>-.11))|bush|farm
        valid&=(read('track',x,y)>2.79)&(read('road',x,y)>1.16)&(read('water',x,y)>.8)
        valid&=z>read('level',x,y)+1.
        for i in np.where(valid)[0]:
            if hill[i]:
                sz=rng.uniform(2.93,12.53)
            elif farm[i]:
                sz=rng.uniform(4.83,9.21)
            else:sz=rng.uniform(1.63,5.32)
            tree(x[i],y[i],sz,'bush' if sz<4.4 else rng.choice(['birch','elm','alder']))
        # Beyond the ninety degree bend, the hillside is patchier than the
        # riparian belt. A gap above the ochre house preserves the field view.
        for i in range(550):
            x=rng.uniform(130.,291.);y=rng.uniform(-560.,-223.)
            if 16.<height(x,y)<34. and read('road',x,y)>3.:tree(x,y,rng.uniform(4.,11.),'elm')
        for x,y,u,v,H,w in [
            (156,550,140,545,3.3,1.1),(136,546,125,539,2.4,.77),(132,524,139,525,5.7,1.06),
            (135,543,130,511,3.7,1.27),(126,524,125,505,2.18,.62),(117,525,121,497,2.46,.51),
            (115,536,135,546,1.9,.36),(154,536,178,539,2.56,.84),
            (173,575,145,554,2.44,.476),(178,543,181,458,4.,.61),
            (192,452,136,440,2.75,.88),(133,440,125,448,2.58,1.1),
            (114,424,112,358,3.6,1.4),(107,391,99,351,7.5,1.25),
            (147,312,224,339,2.9,.82),(170,266,237,297,4.1,1.41),
            (205,389,290,403,5.6,.76),(259,413,251,250,7.3,.84),
            (98,506,90,461,5.63,1.16),(97,496,99,482,8.21,.91),
            (82,504,44,567,6.9,.86),(54,486,10,552,12.6,1.54),
            (41,433,64,504,9.3,2.24),(-125,206,-56,255,8.67,4.36),
            (72,566,53,590,2.8,.57),(-25,631,7,601,8.3,.71),
            (55,602,63,592,.87,.26),(89,561,93,552,.79,.39),
            (138,556,147,559,1.38,.43)]:
            belt(x,y,u,v,H,w,1.02,rng.uniform(.03,.26))
        for x,y,h,k in [
            (152.7,540.3,7.41,'birch'),(156.,547.,6.62,'elm'),(161.,550.,5.43,'bush'),
            (135.7,536.,5.65,'bush'),(131.5,531.,5.48,'alder'),(123.3,531.8,4.76,'alder'),
            (139.6,493.8,8.53,'birch'),(138.,481.,8.06,'alder'),(127.,479.,9.13,'birch'),
            (133.,433.,7.03,'birch'),(91.,518.,15.11,'birch'),
            (85.,520.,13.6,'elm'),(93.,461.,12.1,'alder'),(72.,440.,15.26,'elm'),
            (61.,461.,11.4,'elm'),(59.,421.,16.21,'birch'),(69.,567.,11.93,'birch'),
            (80.,553.,9.39,'birch'),(49.,581.,9.38,'birch'),(17.,604.,12.74,'elm'),
            (229.,319.,14.3,'birch'),(236.,293.,13.3,'birch'),(107.,279.,12.7,'birch'),
            (155.,259.,10.25,'birch'),(126.,182.,11.85,'elm'),(128.,148.,12.64,'elm')]:
            tree(x,y,h,k)
        for x,y,h,b in [(59.87,587.1,11.03,.93),(73.81,569.13,12.41,.85),
                        (75.28,566.44,9.6,.76),(79.72,557.41,10.57,.88),
                        (87.03,542.37,12.26,.97),(88.68,539.73,7.58,.62)]:
            tree(x,y,h,'willow',b)
        for x,y,h,t in [(136.9,524.17,7.09,'elm'),(136,519.,5.05,'alder'),
                        (131.,522.,3.02,'alder'),(154.8,554.94,8.88,'elm'),
                        (160.,547.12,7.45,'elm'),(147.65,552.75,6.24,'birch'),
                        (145.,546.,4.2,'bush'),(138.4,495.8,11.44,'birch'),
                        (128.6,492.4,8.33,'alder'),(35.,358,9.17,'elm'),
                        (49.,338.,13.76,'birch'),(65.,374.,9.97,'elm'),
                        (72.,381.,12.94,'birch'),(41.,366.,14.6,'birch')]:
            tree(x,y,h,t)
        belt(147.,552.,143.,546.,2.31,.74)
        belt(144.,539.,126.,514.,3.5,1.15)
        belt(131.,523.,128.,508.,1.96,.58)
        belt(54.,331.,13.,302.,6.4,1.2,.82,.21)
        belt(16.,-94.,-34.,-125.,4.94,2.9,.91,.47)
        belt(-10.,-99.,-42.,-97.,9.72,2.2,.97,.32)
        belt(-33.,239.,-59.,318.,11.6,6.7,.92,.42)
        belt(-11.,269.,-47.,333.,6.9,1.8,.91,.42)
        # Broken tree line close to the far bank on the way to the station.
        x=rng.uniform(-36.,90.,6200);y=rng.uniform(225.,414.,6200)
        wet=read('water',x,y);z=height(x,y)
        valid=(wet>.63)&(wet<5.2)&(read('road',x,y)>1.37)&(read('house',x,y)>2.26)
        valid&=(z-read('level',x,y)>.71)&(variation(x,y)>-.135)
        for i in np.where(valid)[0]:
            h=rng.uniform(1.33,4.3) if rng.random()<.79 else rng.uniform(6.52,13.1)
            if rng.random()>.354:tree(x[i],y[i],h,'bush' if h<5. else rng.choice(['elm','alder','birch']))
    if n.shot==2:
        # West bank boundaries from the reverse aerial view. Keep the lawn
        # between the track and cabins open, with a low broken margin.
        for x,y,u,v,H,w in [
            (76,-42,81,-28,1.63,.29),(82,-26,104,-28,1.35,.24),(92,-45,67,-48,1.17,.49),
            (107,-25.9,121,-27.,2.36,.29),(132,-31,136,-23,1.31,.365),
            (113,-68,136,-76,1.81,.56),(68,-32,55,-47,3.68,.64),
            (32,-43,42,-54,3.54,.77),(32,-55,43,-57,1.51,.288),
            (159,-51,172,-57,2.11,.431),(-32,-17,-55,-4,2.73,.76),
            (106,61,124,48,2.549,1.98),(145,54,159,26,4.99,2.97),
            (181,-20,198,-25,6.82,2.18)]:
            belt(x,y,u,v,H,w,.916,rng.uniform(.0,.33))
        for x,y,h,k in [
            (56.,-36.,6.63,'alder'),(62.,-44.,7.41,'alder'),(77.,-29.,4.,'bush'),
            (78.,-32.,5.33,'alder'),(82.,-28.,3.,'bush'),(106.,-29.,6.31,'birch'),
            (110.,-28.,4.03,'bush'),(117.,-32.,5.83,'alder'),(127.,-39.,4.71,'birch'),
            (134.,-34.,3.54,'bush'),(155.,-41.,6.4,'alder'),(149.,-48.,7.72,'birch'),
            (160.,-56.,4.29,'bush'),(98.,69.,4.97,'alder'),(39.,-67.,14.6,'elm'),
            (5.,-68.,11.3,'elm'),(29.,-51.,12.,'birch')]:
            tree(x,y,h,k)
        # Survey at the deck facing downstream. The lowest dense shrubs
        # occupy the outside of the abutments, not the stone lining itself.
        for x,y,h,t in [(196.,-30.,8.5,'willow'),(191.,-28.,10.2,'birch'),
                        (196.,-34.,6.3,'willow'),(179.,-14.,9.6,'willow'),
                        (243.,-49.,5.9,'alder'),(245.,-53.,7.26,'birch'),
                        (212.,-49.,4.23,'bush'),(198.,-36.,3.96,'bush')]:
            tree(x,y,h,t)
        x=rng.uniform(135.,321.,52000);y=rng.uniform(-148.,0.,52000)
        wet=read('water',x,y);z=height(x,y)
        track=read('track',x,y)
        road=read('road',x,y)
        thin=variation(x,y)
        skirt=(wet<13.7)&(road>.743)&(wet>.04)&(thin>-.6)&(z>read('level',x,y)+1.29)
        hill=(y<-57)&(x>223.)&(z>12.9)&(z<31.4)&(thin>-.36)&(road>2.42)
        good=(track>1.39)&(read('house',x,y)>2.04)&(skirt|hill)
        for i in np.where(good)[0]:
            if hill[i] and rng.random()>.187:continue
            if abs((x[i]-225)*.589-(y[i]+47.75)*.808)<3.61 and abs(x[i]-225)<25:continue
            h=rng.uniform(2.92,9.88) if hill[i] else rng.uniform(.42,2.157)
            tree(x[i],y[i],h,'bush' if h<3.42 else rng.choice(['alder','birch','elm']))

def slopes():
    """Branches above the camera's ledge. Major limbs sway independently,
    parented twigs add a quicker, smaller motion at the tip."""
    twig=[o for o in library('tree_small_02','LOD0') if '_leaves_' in o.name]
    rng=np.random.default_rng(4945)
    tree=library('tree_small_02','02_LOD1')[0]
    swing=[]
    def joint(p,axis,amp,name='Sprig'):
        o=link(bpy.data.objects.new(name,None));o.location=p
        o.rotation_euler=axis
        swing.append((o,o.rotation_euler.copy(),amp,rng.uniform(0,6.28)))
        return o
    # Out of focus green at the left edge, kept away from the houses.
    for x,y,h,az in [(88.203,834.46,1.326,-1.94),(89.063,831.39,1.403,-.7)]:
        p=joint((x,y,height(x,y)-.12),(.02,.0,az),.009,'On the scree')
        o=obj('Broadleaf',tree.data);o.scale=(h,)*3;o.parent=p
    def limb(world,sign,length,sag,bloom):
        branch=joint(world,(.0,.0,.0),.052)
        wood=groves.bark('5e482c')
        main=Assembly('Twig • bark')
        def curve(u):
            return np.array([sign*length*u,.213*u+.072*sin(3.2*u),-.21*u-sag*u*u])
        for u in np.linspace(0.,1.,13)[1:]:
            a=curve(u-1/12)
            b=curve(u)+[0,0,.005*cos(17*u)]
            rad=.003+.013*(1-u)
            main.rod(a,b,rad,wood,5,rad-.00091)
            for q in [-1,1]:
                if rng.random()<.38:continue
                end=b+np.array([sign*rng.uniform(.07,.29),rng.uniform(.18,.52)*q,rng.uniform(-.189,.166)])
                main.rod(b,end,.0047,wood,5,.0012)
                for k in range(2):
                    off=(end-b)*(.41+.58*k)
                    az=math.atan2(-off[0],off[1])+rng.normal(0,.57)
                    anchor=joint(b+off,(rng.uniform(-.88,.35),rng.normal(0,.42),az),.163)
                    anchor.parent=branch
                    o=obj('Green • winged seeds',twig[int(rng.integers(len(twig)))].data)
                    o.parent=anchor
                    o.scale=(bloom*rng.uniform(.73,1.063),)*3
        wood=main.finish()
        wood.parent=branch
    limb((80.34,836.63,41.845),1,1.763,.644,1.107)
    limb((80.81,837.03,40.854),1,1.047,.669,1.249)
    limb((80.216,837.81,40.324),1,1.203,.524,1.287)
    limb((86.614,835.51,42.241),-1,2.082,.674,1.45)
    limb((85.968,837.44,41.038),-1,1.46,.637,1.61)
    limb((86.96,834.11,40.646),-1,1.462,.487,1.12)
    def animate(frame):
        t=(frame-821)/24.
        for o,r,amp,a in swing:
            broad=sin(3.03*t+.427*a)*.511+.403*cos(t*1.75+.572*a)
            v=.26*sin(t*5.31+a)+.19*cos(8.63*t+2.7*a)
            o.rotation_euler=(r.x+amp*(broad+v),r.y+amp*1.2*(broad-.46*v),r.z+amp*(broad+.66*v))
    return animate

def verge(k,view):
    """Unmown verges and patches of tall field grass visible across the river."""
    from .meadows import Wind,curve,fabric,hues
    rng=np.random.default_rng(3357+k)
    wind=Wind()
    turb=[]
    for i in range(17):
        n=37
        num=d=1.
        az=rng.uniform(0,2*pi,n)
        root=rng.normal(0.,1.,(n,3))*[.388,.314,.086]-[0.,0.,.059]
        size=rng.uniform(.59,1.23,n)
        width=rng.uniform(.0141,.0431,n)
        fall=rng.uniform(.19,.841,n)
        tint=hues(rng,n,rng.uniform(.036,.257))*(.87+.157*(i%3))
        if k==1:tint*=[1.247,1.141,.761]
        blade=curve(root,az,size,fall,width,rng.normal(.33,.691,n),tint,3)
        turb.append(fabric('Mown edge',*blade))
    bounds=[(12.,252.,274.,670.),(-39.,133.,-75.,76.)][k-1]
    N=1019000 if k==1 else 426000
    x=rng.uniform(*bounds[:2],N);y=rng.uniform(*bounds[2:],N)
    if k==1:
        x=np.r_[x,rng.uniform(33,193,522000)]
        y=np.r_[y,rng.uniform(461,678,522000)]
        x=np.r_[x,rng.uniform(-79,74,176000),rng.uniform(-74,85,124000),rng.uniform(-59,48,94000)]
        y=np.r_[y,rng.uniform(296,492,176000),rng.uniform(-226,124,124000),rng.uniform(215,511,94000)]
    else:
        x=np.r_[x,rng.uniform(116,292,179000),rng.uniform(-53,62,165000)]
        y=np.r_[y,rng.uniform(-110,10,179000),rng.uniform(-28,77,165000)]
    d=read('road',x,y,True)
    rail=read('track',x,y,True)
    river=read('water',x,y,True)
    house=read('house',x,y)
    z=height(x,y)
    noise=variation(x*2,y*2)
    close=sat((2.26-d)*.528)
    margin=sat((2.817-rail)*.58)
    bank=sat((5.39-river)*.42)
    edge=np.maximum(np.maximum(close,margin),np.maximum(bank,sat((3.-house)*.38)))
    flat=sat(.446+.234*np.cos(.147*x+.21*y)*np.sin(.241*y-.148*x)+noise*.385+.193*np.cos(.113*x-.167*y))
    valid=(d>.29)&(rail>.716)&(house>.526)&(z<25.3)&(z>read('level',x,y)+.762)
    cover=sat((y-459)*.071)*sat((214-x)*.041) if k==1 else sat((-y+15.)*.047)
    valid&=(rng.random(len(x))<(.219+.236*flat+.394*edge+.132*noise+.279*cover))
    h=(.111+.139*flat+.272*edge)*rng.uniform(.631,1.23,len(x))
    h*=1.+.216*noise
    if k==1:
        h+=.134*sat(1.-np.abs(x-79.5+.54*(y-611))*.35)+cover*(.066+.176*margin)
        h+=.187*sat((96-x)/51)
        h*=1.-.73*sat((d*-1+.943)*1.39)
        # Continue the irregular traces above the field without a contour edge.
        valid|=(z>24)&(z<35-3.*noise)&(x<80)&(y<-20)&(d>1.716)&(rail>2.)
    if k==2:
        h+=.13*sat((x-132.)/17.)
        h+=.061*sat((37.-x)/29.)
    sel=np.where(valid)[0]
    pts=np.c_[x[sel],y[sel],z[sel]+.017]
    n=len(pts)
    w=h[sel]*rng.uniform(1.02,1.912,n)
    az=rng.uniform(-pi,pi,n)
    ob=batch('Hay rows and hedgerows',turb,pts,rng.integers(0,len(turb),n),np.c_[w,w,h[sel]],az)
    wind.tufts(ob,pts,az,rng.uniform(.213,.474,n))
    print('Across the fields',n,flush=True)
    return wind

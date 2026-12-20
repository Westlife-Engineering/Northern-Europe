"""Flåmsdalsvegen. Shoulder rails, reflectors, and the daily traffic."""
from .common import *
from .carpentry import Assembly,pin,window
from .ground import layout,height
from .street import streetlight
from math import atan2,hypot
@lru_cache
def estate(tint):
    a=Assembly('Family estate • '+tint)
    n=Material('Metallic paint • '+tint,tint,.25,.365)
    n.bs('Coat Weight',.91);n.bs('Coat Roughness',.109)
    paint=n.finish()
    black=solid('Sidewalls','151614',.61,.0)
    iron=solid('Brake drums','484b4a',.36,.44)
    steel=solid('Rim faces','aaaeb1',.258,.76)
    grille=solid('Grille','17181a',.47,.29)
    blue=solid('County stripe','254982',.52)
    plate=solid('Reflective panel','eae8df',.29)
    head=window('d1d6c7');light=window('c2170a')
    if (os.getenv('WALK') or os.getenv('FLOWERS')):
        n=Material('Glazing • tint','112023',.151,.352)
        n.bs('Coat Weight',.247);n.bs('Coat Roughness',.228);n.bs('Specular IOR Level',.17)
        glass=n.finish()
        light=solid('Rear lamps • ruby','80111a',.228,.18)
    else:glass=window('233338')
    # Body cross-sections, centreline runs forwards along local X.
    def shell(s,mat):
        layers=[]
        for z,f,b,d,g in s:
            row=[(f,0,z),(f-.041,d*.663,z),(f-.249*g,d*.971,z),(f-.436*g,d,z),
                (b+.338*g,d,z),(b+.128*g,d*.94,z),(b+.017,d*.684,z),(b,0,z)]
            row=row+[(x,-y,z) for x,y,z in row[1:-1][::-1]]
            if layers:
                k=len(row)
                a.add(layers[-1]+row,[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)],mat)
            layers.append(row)
        a.face(row,mat);a.face(layers[0][::-1],mat)
    shell([(.226,2.12,-2.14,.791,1),(.35,2.337,-2.224,.884,1),(.612,2.323,-2.256,.924,1),
           (.781,2.271,-2.247,.921,1),(.956,1.361,-2.193,.889,.97)],paint)
    shell([(.919,1.268,-2.19,.897,1.),(1.431,.456,-1.983,.744,.89)],glass)
    shell([(1.418,.502,-2.019,.761,1),(1.501,.376,-1.811,.687,.736),(1.521,.13,-1.499,.536,.523)],paint)
    for k in [-1,1]:
        a.beam((1.051,k*.883,.923),(.271,k*.729,1.438),.078,.061,paint)
        a.beam((-.149,k*.887,.934),(-.256,k*.742,1.413),.121,.051,black)
        a.beam((-1.297,k*.88,.948),(-1.243,k*.742,1.423),.086,.08,paint)
        a.beam((-1.968,k*.839,.938),(-1.816,k*.722,1.449),.174,.137,paint)
        a.rod((-1.717,k*.594,1.55),(.011,k*.607,1.547),.023,steel,6)
        for x in [-1.56,-.113]:a.box((x,k*.596,1.522),(.201,.061,.092),black)
        a.box((-.126,k*.914,.445),(1.836,.043,.038),iron)
        for x in [-1.15,-.007]:
            a.box((x,k*.919,.834),(.181,.038,.038),steel)
        a.box((.81,k*.985,1.06),(.178,.22,.103),paint)
        a.box((.711,k*.994,1.06),(.036,.196,.084),glass)
        a.rod((.874,k*.793,.98),(.812,k*.977,1.068),.034,black)
        a.box((2.21,k*.654,.708),(.14,.391,.137),head,(.02,-.084,-k*.404))
        a.box((2.281,k*.621,.391),(.072,.226,.071),grille,(0,0,-k*.36))
        a.box((-2.193,k*.699,.797),(.137,.306,.192),light,(0,.129,k*.318))
        a.box((-2.212,k*.688,.751),(.114,.282,.038),head,(0,0,k*.318))
        for x in [-1.376,1.382]:
            a.rod((x,k*.71,.354),(x,k*.925,.354),.35,black,24)
            a.rod((x,k*.915,.354),(x,k*.932,.354),.227,iron,18)
            a.rod((x,k*.932,.354),(x,k*.941,.354),.076,steel,10)
            for j in range(5):
                angle=j*2*pi/5
                a.box((x+.137*cos(angle),k*.937,.354+.137*sin(angle)),(.192,.022,.042),steel,(0,-angle,0))
    a.box((2.324,0,.643),(.037,.938,.329),grille)
    for i in range(6):a.box((2.351,0,.549+i*.044),(.025,.943,.012),steel)
    a.box((2.338,0,.37),(.075,1.01,.173),grille)
    for end,d,z in [(1,2.372,.521),(-1,-2.249,.752)]:
        a.box((d,0,z),(.041,.528,.123),plate)
        a.box((d+.027*end,.229,z),(.02,.051,.117),blue)
        for j in range(7):a.box((d+.027*end,-.179+j*.054,z),(.017,.021,.068),iron)
    if (os.getenv('WALK') or os.getenv('FLOWERS')):
        # Rear glass slopes in two directions. Housing rims and rubber seal.
        a.rod((-2.269,0,.877),(-2.293,0,.877),.065,iron,22)
        a.rod((-2.169,-.475,1.014),(-2.177,.201,1.045),.016,grille)
        a.rod((-2.195,-.515,.982),(-2.18,-.187,1.019),.022,black)
        a.rod((-2.047,-.284,1.415),(-2.047,.284,1.415),.021,light)
        a.box((-2.249,0,.582),(.027,1.29,.019),iron)
        a.box((-2.26,0,.389),(.073,1.46,.085),black)
        for k in [-1,1]:
            a.box((-2.231,k*.623,.808),(.115,.427,.176),light,(0,.098,k*.276))
            a.box((-2.273,k*.586,.836),(.079,.355,.026),plate,(0,.071,k*.255))
            a.box((-2.269,k*.579,.46),(.027,.233,.041),light,(0,.0,k*.217))
            for x in (-1.376,1.382):
                a.rod((x,k*.805,.345),(x,k*.936,.345),.36,black,24)
                a.rod((x,k*.932,.345),(x,k*.953,.345),.23,steel,24)
                a.rod((x,k*.953,.345),(x,k*.961,.345),.203,iron,24)
                for j in range(10):
                    q=j*.6283
                    a.rod((x,k*.961,.345),(x+cos(q)*.223,k*.969,.345+sin(q)*.223),.02,steel,5,.009)
        o=a.finish(bevel=.016)
        # Bake narrow edge rounding once into the mesh used for parked cars.
        mod=o.modifiers[0];mod.use_clamp_overlap=True
        bpy.context.view_layer.objects.active=o
        bpy.ops.object.modifier_apply(modifier=mod.name)
        return o.data
    return a.finish().data

def road():
    pts=np.vstack([np.array(layout()['roads'][49][2])[:-1],np.array(layout()['roads'][109][2])])
    x,y=pts.T
    s=np.r_[0.,np.cumsum(np.hypot(np.diff(x),np.diff(y)))]
    s-=s[np.argmin((x-68.6)**2+(y-583.1)**2)]
    def loc(t,k=0.):
        dx=np.interp(t+.6,s,x)-np.interp(t-.6,s,x)
        dy=np.interp(t+.6,s,y)-np.interp(t-.6,s,y)
        az=atan2(dy,dx)
        u=np.interp(t,s,x)+sin(az)*k;v=np.interp(t,s,y)-cos(az)*k
        return u,v,az
    return loc
def guardrail(axis):
    m=solid('W section • zinc','a4a49c',.397,.48)
    post=solid('Road posts','707770',.731,.111)
    reflect=solid('White reflector','ddd6b5',.25,.31)
    black=solid('Black marker','212327',.51)
    a=Assembly('Måbø • protection by the water')
    for i,q in enumerate(np.arange(-138,169,2.4)):
        x,y,t=axis(q,2.53);z=height(x,y)
        a.set((x,y,z),(0,0,t))
        a.rod((0,0,-.082),(0,0,.786),.073,post,6,.057)
        if i%8==0:
            a.box((0,0,.739),(.081,.14,.281),black)
            a.box((.047,0,.782),(.036,.131,.093),reflect)
            a.box((-.047,0,.782),(.036,.131,.093),reflect)
        a.set()
        here=np.array([x-.08*sin(t),y+.08*cos(t),z+.624])
        if i:
            for h in [-.1,.104]:a.beam(last+[0,0,h],here+[0,0,h],.094,.105,m)
            a.beam(last,here,.044,.131,m)
        last=here
    for q in np.arange(-92.,175.,36.):
        x,y,t=axis(q,2.84)
        streetlight(a,x,y,t+pi/2,6.66)
    pin(a.finish())
def build(k):
    a=[]
    if k==0:
        if (os.getenv('WALK') or os.getenv('FLOWERS')):
            a.extend([(102.836,252.909,1.951,'bac1c8',.084),(105.379,253.74,-1.229,'515c6c',.081)])
        from .pickup import red_vehicle
        hero=red_vehicle()
        hero.location=(91.95,216.694,height(91.95,216.694)+.103)
        hero.rotation_euler.z=.199
    if k==1:
        a.extend([(92.27,216.76,.257,'881b28',.112),(87.77,255.49,.081,'435161',.13),
                  (120.24,515.8,1.722,'565456',.039),(148.58,526.78,1.02,'434442',.044)])
        axis=road()
        guardrail(axis)
        car=obj('Up the valley',estate('b9b5ae'))
    if k==2:
        a.extend([(86.3,-28.16,1.005,'b8c2c5',.053),(120.1,-25.06,.085,'3b5256',.038)])
    for x,y,theta,tint,h in a:
        o=obj('Parked car',estate(tint))
        o.location=(x,y,height(x,y)+h)
        o.rotation_euler.z=theta
        if k==2 or (os.getenv('WALK') or os.getenv('FLOWERS')):
            # Fit both axles to the sloped farm drive.
            dx=1.43*cos(theta);dy=1.43*sin(theta)
            o.rotation_euler.y=-atan2(height(x+dx,y+dy)-height(x-dx,y-dy),2.86)
            o.rotation_euler.x=atan2(height(x-dy,y+dx)-height(x+dy,y-dx),3.04)
    # Source objects are unlinked after collecting the car library.
    for o in list(S.objects):
        if o.name.startswith('Family estate •'):bpy.data.objects.remove(o,do_unlink=True)
    def move(f):
        if k!=1:return
        t=8+(f-853)*8.5/24
        x,y,az=axis(t,.742)
        hi=height(x+1.45*cos(az),y+1.45*sin(az))
        lo=height(x-1.45*cos(az),y-1.45*sin(az))
        car.location=(x,y,.5*(hi+lo)+.113)
        car.rotation_euler=(0.,-atan2(hi-lo,2.9),az)
    return move

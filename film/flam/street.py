"""Roadside details at Lunden, registered to the orthogonal survey and railway view."""
import math
import numpy as np
from .common import *
from .carpentry import Assembly,pin,solid,painted,window
from .groves import poles
from .ground import height

@lru_cache
def galvanised():
    n=Material('Hot-dip galvanised steel','b4b5b0',.375,.462)
    uv=n.vec('SCALE',n.pos,42)
    bloom=n.noise(uv,1.,3,.628)
    n.bs('Base Color',n.mix(n.range(bloom,.23,.67),'5c6566','c7cac2'))
    n.bs('Roughness',n.range(bloom,.28,.68,.28,.61))
    return n.finish()

def fence(a,x1,y1,x2,y2,chain=True,brace=True,pitch=2.235,h=1.06):
    """Tension wire, staggered galvanized mesh and top sleeves."""
    length=math.hypot(x2-x1,y2-y1); theta=math.atan2(y2-y1,x2-x1)
    count=round(length/pitch)
    rng=np.random.default_rng(round(900*x1+351*y1)+546805)
    x=np.linspace(x1,x2,count+1);y=np.linspace(y1,y2,count+1)
    x+=rng.uniform(-.021,.021,len(x));y+=rng.uniform(-.027,.027,len(y))
    z=height(x,y)
    metal=galvanised(); top=solid('Zinc caps','a5aaa7',.35,.647)
    dark=solid('Iron','604b45',.46,.23)
    p=np.column_stack([x,y,z]);t=p+rng.normal(0,[.015,.015,.006],p.shape)+[0.,0.,h]
    for i,(b,u) in enumerate(zip(p,t)):
        if chain:
            a.rod(b-[0,0,.061],u,.031 if i in (0,count) else .026,metal)
            a.rod(u-[0,0,.013],u+[0,0,.015],.034,top)
            if brace and i in (0,count):a.rod(u-[0,0,.116],p[1 if i==0 else count-1]*.611+b*.389,.015,metal,5)
        else:
            a.rod(b-[0,0,.15],u,.024,dark,5)
        if i:
            for d in ([.054,.936] if chain else [.09,.401,.828]):
                a.rod(t[i-1]-[0,0,d],u-[0,0,d],.0041 if chain else .0026,metal,4)
    if chain:
        low=.104;high=h-.044;drop=high-low
        s=np.arange(-1.,length+.085,.085)
        u=np.maximum(s,0);v=np.minimum(s+drop,length)
        x=np.array([x1,y1]);dx=np.array([cos(theta),sin(theta)])
        starts=np.c_[x[0]+u*dx[0],x[1]+u*dx[1],np.interp(u,np.linspace(0,length,len(z)),z)]
        ends=np.c_[x[0]+v*dx[0],x[1]+v*dx[1],np.interp(v,np.linspace(0,length,len(z)),z)]
        good=v>u+.005
        for direct in [-1,1]:
            A=starts.copy();B=ends.copy()
            k=low if direct==1 else high
            A[:,2]+=k+direct*(u-s);B[:,2]+=k+direct*(v-s)
            r=np.full(good.sum(),.00143,'f')
            o=obj('Galvanised wire mesh',poles('Diamond weave',A[good],B[good],r,r,metal,4));pin(o)

def streetlight(a,x,y,theta,h=7.95):
    a.set((x,y,height(x,y)),(0,0,theta))
    zinc=galvanised()
    footing=solid('Post foot','767b74',.63,.16)
    a.rod((0,0,-.21),(0,0,.27),.15,footing,9,.128)
    a.rod((0,0,.126),(0,0,h),.078,zinc,12,.037)
    a.rod((0,0,.247),(0,0,.312),.087,zinc,10)
    a.box((.077,0,.876),(.008,.081,.328),footing)
    a.rod((0,0,h),(.255,0,h+.041),.028,zinc)
    a.box((.39,0,h+.031),(.571,.251,.068),zinc,(0,-.052,0))
    a.box((.43,0,h-.006),(.414,.192,.038),solid('Lamp lens','d2d7d2',.21,.064))
    a.set()

def hydrate(a,x,y):
    a.set((x,y,height(x,y)),(0,0,-.44))
    red=painted('ac1b27')
    a.rod((0,0,-.15),(0,0,.74),.067,red,12,.069)
    a.rod((0,0,.67),(0,0,.93),.143,red,12)
    a.rod((0,0,.93),(0,0,.991),.139,red,12,.087)
    a.rod((0,0,.989),(0,0,1.03),.058,red,6)
    a.rod((0,-.15,.805),(0,.151,.805),.081,red,9)
    for s in [-1,1]:a.rod((0,.158*s,.805),(0,.173*s,.805),.077,galvanised(),9)
    a.set()

def play_area(a):
    metal=galvanised()
    raw=painted('d4b280');blue=painted('197ab3');red=painted('a02027');yellow=painted('d99319')
    black=solid('Rubber','191e1d',.74)
    # Set the train back from its gate. Kerb and the swing's bark patch
    # follow the slope so the schoolyard reads separately from the driveway.
    edge=painted('baa582')
    bark=Material('Soft fall • pine bark')
    chips=bark.noise(bark.pos,22,2,.66)
    bark.bs('Base Color',bark.mix(chips,'674732','c49d69'))
    bark.bs('Normal',bark.bump(chips,.56,.045))
    bark=bark.finish()
    x,y=np.mgrid[83.32:88.24:10j,244.56:250.25:13j]
    x=x-.34*(y-247.1)
    p=np.stack([x,y,height(x,y)+.048],axis=-1)
    for row,col in np.ndindex((9,12)):
        a.face([p[row,col],p[row+1,col],p[row+1,col+1],p[row,col+1]],bark)
    for v in [p[0],p[-1],p[:,0],p[:,-1]]:
        for b,t in zip(v,v[1:]):a.beam(b,t,.109,.113,edge)
    cream=painted('d2d9c7')
    tin=painted('49625d')
    x,y=np.linspace((92.5,245.65),(91.34,253.42),7).T
    v=np.c_[x,y,height(x,y)]
    fence(a,x[0],y[0],x[2],y[2],True,False,1.42,1.29)
    fence(a,x[3],y[3],x[-1],y[-1],True,False,1.42,1.29)
    for i,t in enumerate(v):
        a.rod(t-[0,0,.116],t+[0,0,1.259],.061,cream,7)
        a.rod(t+[0,0,1.246],t+[0,0,1.323],.065,tin,7,.025)
        if i!=3 and i:a.beam(v[i-1]+[0,0,.067],t+[0,0,.067],.172,.289,edge)
    u,t=v[2:4]
    for dz in (.232,1.16):a.beam(u+[0,0,dz],t+[0,0,dz],.06,.07,tin)
    for point in np.linspace(u,t,12)[1:-1]:
        a.beam(point+[0,0,.227],point+[0,0,1.18],.031,.042,tin)
    a.box(v[4]+[.057,0,.862],(.075,1.01,.436),cream,(0,0,.151))
    for i,j in enumerate([.46,.31]):a.box(v[4]+[.106,0,.923-.102*i],(.011,j,.028),tin,(0,0,.151))
    # Tube swing set with four feet. No people or animated swings.
    a.set((86.75,246.2,height(86.75,246.2)),(0,0,1.99))
    for side in (-1,1):
        for end in (-1,1):
            a.rod((end*1.76,side*.952,-.082),(end*1.693,0,2.52),.064,metal)
        for i in (-1,1):
            a.rod((side*.784+i*.263,0,2.513),(side*.784+i*.221,.039,.404),.013,black,5)
        a.box((side*.784,.036,.405),(.5,.247,.059),black)
    a.rod((-1.942,0,2.53),(1.939,0,2.53),.076,metal,9)
    # Turquoise roof, climbing ladder and slide.
    a.set((84.94,248.24,height(84.94,248.24)),(0,0,.476))
    for i in (-1,1):
        for j in (-1,1):a.rod((i*.574,j*.521,-.081),(i*.574,j*.521,2.834),.048,raw)
        a.box((0,i*.337,2.86),(1.36,.817,.071),blue,(-i*.55,0.,0.))
        a.box((i*.542,0,1.686),(.053,.936,.59),yellow)
        a.beam((i*.424,-.559,1.32),(i*.424,-3.343,.19),.092,.178,blue)
    a.box((0,0,1.283),(1.16,1.06,.126),raw)
    a.beam((0,-.51,1.248),(0,-3.41,.16),.84,.056,metal)
    for k in range(5):a.rod((-.338,.663,.24+k*.221),(.333,.663,.24+k*.221),.032,raw,7)
    # The small play train.
    a.set((89.81,249.7,height(89.81,249.7)),(0,0,1.75))
    for i in range(3):
        x=(i-1)*1.25
        a.box((x,0,.421),(1.075,.83,.219),raw)
        for j in (-1,1):
            for k in (-1,1):
                a.rod((x+.306*k,.398*j,.224),(x+.306*k,.513*j,.224),.192,black,10)
                a.rod((x+.306*k,.5*j,.224),(x+.306*k,.545*j,.224),.068,yellow,10)
            a.box((x,j*.39,.7),(.957,.049,.38),[yellow,red,yellow][i])
        if i==0:
            for side in (-1,1):
                for end in (-1,1):a.rod((x+.462*side,.421*end,.514),(x+.462*side,.421*end,1.59),.038,raw,7)
            for j in range(-4,5):
                a.box((x,j*.133,1.77-.0135*j*j),(1.248,.169,.075),blue,(-.187*j,0,0))
    a.set()

def house_gardens():
    a=Assembly('Lunden • street and school')
    fence(a,110.92,215.64,104.11,245.07)
    fence(a,104.11,245.07,130.28,252.55)
    fence(a,87.32,243.37,93.08,245.61,True,False,1.87,1.09)
    fence(a,93.96,253.21,90.17,272.,True,False,2.26,1.13)
    streetlight(a,94.405,243.424,-.046,8.065)
    streetlight(a,103.56,206.42,.29,8.12)
    streetlight(a,84.84,238.58,1.964,5.66)
    streetlight(a,59.24,224.96,1.98,5.68)
    if (os.getenv('WALK') or os.getenv('FLOWERS')):hydrate(a,104.477,245.393)
    else:hydrate(a,103.03,246.1)
    # Short wall along the edge of the school grounds.
    concrete=solid('Weathered concrete','77796c',.71)
    pts=np.linspace([92.87,245.07],[83.05,241.39],7)
    v=np.column_stack((pts,height(*pts.T)+.16))
    for p,q in zip(v,v[1:]):a.beam(p,q,.212,.486,concrete)
    play_area(a)
    zebra(a)
    pin(a.finish())
def trainfield():
    a=Assembly('Brekke • farm boundaries')
    fence(a,52.5,664.7,85.12,609.76,False,False,2.8,.927)
    fence(a,85.12,609.76,103.45,572.6,False,False,2.92,.927)
    fence(a,103.45,572.6,113.89,543.6,False,False,2.895,.914)
    fence(a,113.89,543.6,147.67,557.8,False,False,2.3,1.04)
    fence(a,86.6,580.5,169.,618.7,False,False,3.,1.07)
    streetlight(a,85.4,567.6,3.086,7.76)
    streetlight(a,106.04,534.3,3.086,7.76)
    for x,y in [(72.23,582.4),(67.81,579.05)]:board(a,(x,y,height(x,y)),.689,2.01,-2.61,"speed")
    fence(a,76.82,579.16,100.93,532.39,True,True,2.29,1.13)
    fence(a,103.11,527.1,111.32,507.5,True,True,2.35,1.14)
    fence(a,111.32,507.5,112.77,487.8,True,False,2.33,1.16)
    fence(a,112.77,487.8,112.61,463.3,True,False,2.33,1.16)
    pin(a.finish())
def embankment():
    a=Assembly('Brekke • boundary stakes')
    fence(a,18.3,-124.25,3.4,-44.65,False,False,3.4,.957)
    fence(a,142.,-27.53,95.08,-17.36,False,False,3.6,.887)
    fence(a,143.2,-73.2,129.29,-92.59,False,False,3.25,.885)
    fence(a,15.78,114.7,21.52,103.24,False,False,3.31,.86)
    fence(a,21.52,103.24,75.73,89.43,False,False,3.3,.89)
    pin(a.finish())
def build(k):
    [house_gardens,trainfield,embankment][k]()

def board(a,pt,w,h,az,kind):
    """Thin rolled edges and the two different roadside signs in the film."""
    a.set(pt,(0,0,az))
    metal=galvanised()
    a.rod((0,0,-.575),(0,0,h+.208),.031,metal)
    for d in [-.173,.173]:a.box((0,0,h+d),(.474,.103,.034),metal)
    white=solid('Retroreflective • chalk','f4f4e3',.44)
    black=solid('Cut vinyl • carbon','1c231d',.698)
    if kind=='school':
        blue=solid('Cut vinyl • crossing','18377a',.51)
        for j in (-1,1):a.box((0,j*.063,h),(w,.024,w),white)
        for j in (-1,1):
            s=j*.077
            a.box((0,s,h),(w-.046,.011,w-.046),blue)
            a.face([(-w*.426,s+.012*j,h-w*.32),(w*.426,s+.012*j,h-w*.32),(0,s+.012*j,h+w*.393)],white)
            ink=s+.016*j
            def P(x,z):return (x*w,ink,h+z*w)
            a.rod(P(.048,.104),P(.048,.104)+np.array((0,j*.006,0)),.043*w,black,8)
            for p,q,r in [((.031,.049),(-.026,-.086),.039),((-.026,-.086),(-.122,-.243),.027),
                          ((-.026,-.086),(.082,-.231),.025),((.015,.01),(-.091,-.075),.019),
                          ((.015,.025),(.105,-.092),.021)]:
                a.rod(P(*p),P(*q),w*r,black,6)
            for i in range(-2,3):a.box(P(i*.123,-.277),(.067,.012,.029),black)
    else:
        red=solid('Speed zone • red','b52623',.54)
        a.rod((0,-.05,h),(0,-.10,h),w/2,metal,26)
        a.rod((0,-.095,h),(0,-.11,h),w/2,red,26)
        a.rod((0,-.109,h),(0,-.12,h),w*.382,white,26)
        for p,q in [((-.073,.114),(-.167,-.027)),((-.167,-.027),(-.016,-.027)),((-.063,.11),(-.063,-.117))]:
            a.rod((p[0],-.127,h+p[1]),(q[0],-.127,h+q[1]),.019,black,6)
        ang=np.linspace(0,2*pi,15)
        pts=np.column_stack([.096+.071*np.cos(ang),np.full_like(ang,-.127),h+.112*np.sin(ang)])
        for p,q in zip(pts,pts[1:]):a.rod(p,q,.017,black,6)
    a.set()

def zebra(a):
    # Stone table laid across the road in front of the kindergarten.
    if (os.getenv('WALK') or os.getenv('FLOWERS')):
        from .school import crossing
        crossing(a,board)
    else:
        base=95.82;yc=252.137
        u=np.array([.958,.286]);v=np.array([-.286,.958])
        rng=np.random.default_rng(337)
        slabs=[solid('Block pavers '+s,s,.88) for s in ['938981','ac9784','a59691','907e72','827265']]
        for j in range(5):
            for i in range(11):
                x,y=np.array([base,yc])+(i-5)*.415*u+(j-2)*.356*v
                a.set((x,y,height(x,y)+.132),(0,0,.289))
                a.box((0,0,0),(.405,.349,.058),slabs[rng.integers(5)])
                if i%2==0 and j in (0,4):
                    a.box((0,0,.03),(.26,.23,.01),solid('Worn markings','dedfc9',.78))
        a.set()
        board(a,(92.743,251.081,height(92.743,251.081)),.799,2.538,-2.866,'school')
    green=painted('166760')
    a.set((92.31,251.739,height(92.31,251.739)),(0,0,1.875))
    a.box((0,0,.322),(1.28,.638,.613),green)
    a.box((0,0,.656),(1.325,.684,.137),green)
    a.set()
    # Separate handrail and small path behind the trimmed privet.
    for x,y in [(93.74,243.03),(92.12,242.64)]:
        z=height(x,y)
        a.rod((x,y,z-.11),(x,y,z+1.01),.037,galvanised())
    for dz in [.47,1.02]:
        a.rod((93.74,243.03,height(93.74,243.03)+dz),(92.12,242.64,height(92.12,242.64)+dz),.026,galvanised())

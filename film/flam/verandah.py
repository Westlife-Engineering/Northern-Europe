"""Small-scale details under the eaves at Lunden, seen on the turn west.
Local origin on the red house. +X runs along the ridge, -Y to the lane.
"""
from .common import *
from .carpentry import Assembly,pin,solid,painted

def furniture():
    a=Assembly('Lunden • late summer on the terrace')
    zinc=solid('Scratched aluminium','b8b9b6',.457,.465)
    black=solid('Baked enamel','202123',.432,.306)
    air=solid('Vent mesh','4b3b31',.526,.21)
    trim=painted('ddd6c9')
    umber=painted('692420')
    ash=painted('855f42')
    beam=painted('5f3127')
    # Slender lining to the balcony soffit. Staggered joist ends and bolts.
    for j in range(9):
        t=-3.964+.87*j
        a.box((-6.813,t,.367),(3.748,.09,.186),beam)
        a.box((-8.79,t,1.47),(.016,.112,.15),umber)
        for z in [.967,1.249,1.388,1.484]:a.rod((-8.802,t,z),(-8.813,t,z),.0065,zinc)
    for x in [-8.70,-7.231,-6.036,-4.957]:
        for z in np.arange(.586,1.51,.137):
            a.rod((x,-4.152,z),(x,-4.158,z),.006,zinc)
    # There are two deep charcoal seats. A second chair near the door has
    # a rounded blue back, not the same frame colour as the darker chairs.
    for x,y,theta,type_ in [(-5.557,-.987,-.06,0),(-5.792,-2.738,.478,1),(-5.712,2.516,-.347,2)]:
        light=type_==2
        frame=zinc if light else black
        colour=['202227','2c343d','3484a7'][type_]
        n=Material('Outdoor weave • '+colour,colour,.789)
        n.bs('Sheen Weight',.247)
        fibre=n.noise(n.pos,142.,2,.53)
        n.bs('Normal',n.bump(fibre,.47,.0024))
        n.bs('Base Color',n.mix(.74,colour,n.range(fibre,.21,.639,.167,1.13),'MULTIPLY'))
        cloth=n.finish()
        h=(1.626,1.811,1.683)[type_]
        a.set((x,y,0.),(0,0,theta))
        for k in [-1,1]:
            q=k*.282
            a.rod((-.273,q,.533),(.191,q,1.182),.019,frame)
            a.rod((.249,q,.533),(-.202,q,1.17),.019,frame)
            a.rod((.239,q,.903),(.374,q*.92,h-.153),.018,frame)
            a.rod((.374,q*.92,h-.153),(.381,q*.739,h-.077),.018,frame)
            a.rod((.243,q,1.178),(-.236,q,1.177),.024,frame)
            a.box((0,q,1.19),(.477,.071,.034),trim if light else ash)
            a.rod((-.027,q,.84),(-.027,q*1.11,.84),.019,zinc,9)
        a.rod((.184,-.28,.944),(.184,.28,.944),.021,frame)
        a.rod((-.214,-.28,.959),(-.214,.28,.959),.021,frame)
        a.box((-.03,0,.97),(.469,.524,.098),cloth)
        def knot(i,j):
            u=i/12;v=j/8
            y=(u-.5)*.553
            x=.19+.15*v+.059*sin(pi*u)*sin(pi*v)
            z=.954+(h-.956)*v-v**4*(.148*(u*2.-1.)**4+.009*sin(u*7.739))
            return np.array([x,y,z])
        for i,j in np.ndindex((12,8)):
            p,q,r,s=knot(i,j),knot(i+1,j),knot(i+1,j+1),knot(i,j+1)
            off=np.array([.067,0,-.021])
            a.face((s,r,q,p),cloth);a.face((p+off,q+off,r+off,s+off),cloth)
            if not i:a.face((p,s,s+off,p+off),cloth)
            if i==11:a.face((q,q+off,r+off,r),cloth)
            if j==7:
                a.face((s,r,r+off,s+off),cloth)
                a.rod(s,r,.007,frame,6)
        a.set()
    # Sun table, cup and curved handle. All legs meet the boarded surface.
    x,y=-6.863,-1.872
    a.rod((x,y,1.188),(x,y,1.241),.513,ash,35)
    for k in range(4):
        t=k*pi/2+.225
        a.rod((x+.366*cos(t),y+.366*sin(t),.521),(x+.286*cos(t),y+.286*sin(t),1.21),.026,black)
    cup=solid('Coffee cup','d4dfdf',.211)
    a.rod((x-.23,y,1.24),(x-.23,y,1.351),.042,cup,18,.049)
    a.rod((x-.23,y,1.35),(x-.23,y,1.353),.042,air,16)
    for j in range(8):
        def arc(theta):return (x-.229,y-.042-.026*sin(theta),1.30+.033*cos(theta))
        a.rod(arc(pi*j/8),arc(pi*(j+1)/8),.006,cup,5)
    # Structure of the black chimney cap, vent and flashings seated on
    # the roof tiles. Sealed conduit and grille on the sunny gable end.
    ridge=6.06+3.78*.59
    for j in [-1,1]:
        for k in [-1,1]:
            a.box((.375+j*.284,-.56+k*.308,ridge+.287),(.025,.032,.917),black)
            a.box((.375+j*.267,-.56+k*.317,ridge+.887),(.052,.05,.257),black)
    a.box((.375,-.56,ridge+.126),(.632,.764,.095),black)
    for z in [.35,.658,.846,.929]:
        a.box((.375,-.56,ridge+z),(.593,.69,.017),black)
    a.box((.375,-.56,ridge+.997),(.684,.754,.041),black)
    a.box((.375,-.56,ridge+1.019),(.702,.769,.021),air)
    for v in [-.462,.462]:
        a.box((.375+v,-.70,ridge-.169),(.023,1.253,.097),air,(.533,0,0))
    # Drain rib and roof-edge straps.
    for x in np.arange(-4.843,4.94,.647):
        a.rod((x,-4.305,5.767),(x,-4.197,5.859),.019,black,6)
        a.rod((x,-4.289,5.695),(x,-4.357,5.746),.011,black,6)
    for j in range(7):
        a.box((-4.797,3.259,5.034+j*.022),(.025,.126,.012),air,(0,-.31,0))
    for z in [1.344,2.84,3.92,4.88]:
        a.box((-4.737,-2.692,z),(.076,.075,.018),zinc)
    a.rod((-4.738,-2.692,4.948),(-4.738,-2.519,4.948),.024,trim,9)
    a.box((-4.717,-2.557,4.948),(.063,.115,.164),trim)
    a.box((-4.756,-2.549,1.51),(.061,.119,.163),trim)
    # Exterior compressor. Louver blades, lower copper line under flashings.
    shadow=solid('Matted condenser','303531',.791)
    for x in np.arange(-.929,-.28,.038):
        a.box((x,-4.27,.923),(.009,.009,.407),shadow)
    a.box((-.248,-4.251,.888),(.06,.032,.138),zinc)
    for i in range(9):a.box((-.166,-4.082,.793+i*.034),(.013,.139,.016),shadow)
    a.rod((-.323,-3.932,.665),(-.323,-3.932,.411),.012,beam)
    a.rod((-.323,-3.932,.411),(3.96,-3.932,.411),.012,beam)
    return pin(a.finish((85.,233.62,11.37),math.radians(106.7)))

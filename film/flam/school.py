"""Approaches to the foot crossing and setts, Flåmsdalsvegen near the nursery."""
from .common import *
from .carpentry import Assembly,pin,solid,painted
from film.valley import height

def crossing(a,board):
    # Projection on the local tangent of OSM way 109 at northing 252.137 m.
    az=.174621
    mid=np.array([97.5267,252.137]);east=np.array([cos(az),sin(az)])
    up=np.array([-sin(az),cos(az)])
    def road(u,v):return mid+u*east+v*up
    def surface(u,v):
        x,y=road(u,v)
        return height(x,y)+.070+.038*(1.-min(1.,(u/2.175)**2))
    def at(u,v,dz=0):
        x,y=road(u,v)
        a.set((x,y,surface(u,v)+dz),(0.,0.,az))
    def pave(u,v,W,H,z,mat):
        p=[]
        for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]:
            x,y=u+i*W*.5,v+j*H*.5
            p.append([*road(x,y),surface(x,y)+z])
        a.face(p,mat)
    # Raised paving block across full width. Ramps curl down to asphalt,
    # continuing over the crown. Both rows of faded square markings sit
    # outside the unit pavers, partly broken up by aggregate exposure.
    stone=[solid('Ochre paving • '+s,s,.82) for s in ['9f9890','927f72','a99e9b','917e72','948679']]
    rng=np.random.default_rng(78283)
    binder=solid('Cement seams','69605d',.87)
    a.set()
    for i in range(18):
        u=(i-8.5)*.301
        pave(u,0,.303,1.798,.035,binder)
        for j in range(6):
            v=(j-2.5)*.299
            pave(u,v,.293,.291,.038+rng.uniform(0,.003),stone[rng.integers(5)])
        for side in [-1.,1.]:
            p=[]
            for du,v,dz in [(-.151,.896,.038),(.151,.896,.038),(.151,1.37,.002),(-.151,1.37,.002)]:
                p.append([*road(u+du,v*side),surface(u+du,v*side)+dz])
            a.face(p[::int(side)],stone[3])
    m=Material("Glass beads • worn crossing")
    chip=m.noise(m.pos,16.,3,.61)
    spots=m.noise(m.pos,39.,2,.66)
    m.bs('Base Color',m.mix(m.range(chip,.341,.436),'817c76',m.mix(spots,'eee5c7','fff9e5')))
    m.bs('Roughness',.58);mark=m.finish()
    for s in [-1,1]:
        for j in range(2):
            for i in range(6):
                if i==3 and j==1:continue
                u=-1.91+i*.661+j*.321
                pave(u,s*(1.594+j*.35),.336,.331,.010,mark)
    # Access chamber in line with the longitudinal seal.
    iron=solid('Inspection • rim','3b302e',.717,.29)
    grill=solid('Inspection • bars','674f43',.61,.26)
    at(-.546,-4.85,.008)
    a.box((0.,0.,0.),(.688,1.063,.038),iron)
    for i in range(17):a.box((0.,.059*i-.472,.021),(.595,.034,.006),grill)
    # East kerbed island with rounded ends beside the parking stalls.
    concrete=solid('Concrete • kerbside','afa997',.897)
    at(2.976,-.34,-.013)
    a.box((0,0,-.106),(1.429,5.976,.332),stone[2])
    for d in [-1,1]:
        a.rod((0,d*2.982,-.26),(0,d*2.982,.06),.721,stone[2],26)
        for j in range(6):a.box((d*.709,j-2.5,.041),(.091,.99,.112),concrete)
        for j in range(11):
            m=pi*(j+.5)/11
            a.box((.71*cos(m),d*(2.98+.71*sin(m)),.041),(.101,.197,.112),concrete,(0,0,d*m))
        x,y=road(d*(2.616 if d<0 else 2.47),.437*d)
        board(a,(x,y,height(x,y)),.77,2.551,az,'school')
    a.set()

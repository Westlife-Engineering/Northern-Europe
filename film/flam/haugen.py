"""Timber farms west of Haugen bru. Long axes and additions from survey plan.

See work/falls/haugen/README.md for known vs inferred elevations and colours.
"""
from .common import *
from .carpentry import painted,window,solid,Assembly,pin
from film.valley import height
@lru_cache
def sheet(s):
    n=Material('Corrugated sheet • '+s,s,.49,.21)
    p=n.pos
    d=n.noise(p,.67,5,.643)
    wear=n.noise(p,23,3,.7)
    hue=n.mix(1.,s,n.range(d,.22,.81,.59,1.29),'MULTIPLY')
    hue=n.mix(1.,hue,n.range(wear,.19,.7,.7,1.13),'MULTIPLY')
    age=n.noise(n.vec('MULTIPLY',p,(1.71,.36,1.27)),.91,5,.647)
    film=n.range(age,.47,.779,0.,.78)
    n.bs('Roughness',n.range(age,.307,.679,.375,.678))
    n.bs('Base Color',n.mix(film,hue,(.603,.536,.462),'MULTIPLY'));n.bs('Normal',n.bump(wear,.54,.0071))
    return n.finish()
def limewash(base,elevation):
    n=Material('Limewash • masonry by the river',base,.734)
    p=n.pos
    grain=n.noise(p,12.,4,.621)
    cloud=n.noise(p,.72,6,.612)
    drip=n.noise(n.vec('MULTIPLY',p,(1.,1.,.113)),2.54,4,.64)
    a=n.mix(1.,base,n.range(cloud,.22,.72,.61,1.127),'MULTIPLY')
    a=n.mix(.74,a,n.range(drip,.19,.698,.67,1.17),'MULTIPLY')
    d=n.op('ADD',n.xyz(p)[2],n.op('MULTIPLY',cloud,.763))
    wet=n.range(d,elevation-.27,elevation+1.42,.996,0.)
    a=n.mix(wet,a,(.242,.223,.169),'MULTIPLY')
    n.bs('Base Color',a)
    n.bs('Normal',n.bump(grain,.531,.026,n.bump(cloud,.62,.058)))
    return n.finish()
def barn(a,pt,l,w,theta,h,low,tint,base,slate,door):
    a.set(pt,(0,0,theta))
    trim=painted('e3dcc1')
    metal=solid('Oxidised zinc','534946',.47,.39)
    cap=sheet(slate)
    board=painted(tint)
    plinth=limewash(base,pt[2])
    t=math.atan(.483);rise=w*.483
    a.box((0,0,(low-2.)/2),(2*l-.18,2*w-.18,low+2.),plinth)
    a.box((0,0,(low+h)*.5),(2*l,2*w,h-low),board)
    v=[[i*l,k*w,h] for i in [-1,1] for k in [-1,1]]+[[-l,0,h+rise],[l,0,h+rise]]
    a.add(v,[(0,4,1),(2,3,5),(0,2,5,4),(1,4,5,3)],board)
    for side in [-1,1]:
        rc=(w+.54)*.5*side;sh=h+rise-abs(rc)*.483+.108
        a.box((0,rc,sh),(l*2+1.,2.*abs(rc)/cos(t),.134),cap,(-t*side,0,0))
        a.box((0,side*(w+.52),h-.246),(l*2+1.02,.143,.243),board)
        a.rod((-l-.48,side*(w+.615),h-.336),(l+.48,side*(w+.615),h-.336),.094,metal)
        for j in [-1,1]:
            a.box((j*(l+.452),rc,sh-.018),(.154,2*abs(rc)/cos(t)+.185,.238),board,(-t*side,0,0))
            a.rod((j*(l-.37),side*(w+.612),h-.33),(j*(l-.37),side*(w+.092),h-.914),.086,metal)
            a.rod((j*(l-.37),side*(w+.092),h-.913),(j*(l-.37),side*(w+.092),.29),.084,metal)
        for px in np.arange(-l-.456,l+.485,.265):
            a.rod((px,0,h+rise+.201),(px,2*rc,h-.072),.016,cap,5)
        for px in np.arange(-l+.068,l,.174):
            a.box((px,side*(w+.016),(low+h)*.5),(.056,.046,h-low+.009),board)
        for py in np.arange(-w+.068,w,.174):
            hz=h-low+(w-abs(py))*.483
            a.box((side*(l+.012),py,low+hz/2),(.049,.056,hz+.008),board)
        for i in [-1,1]:
            a.box((i*l*.455,side*(w+.049),h-1.48),(1.006,.117,1.03),trim)
            a.box((i*l*.455,side*(w+.126),h-1.48),(.821,.056,.808),window('313e38'))
            a.box((i*l*.455,side*(w+.176),h-1.48),(.036,.062,.791),trim)
            a.box((side*(l+.064),i*w*.38,low+1.36),(.114,.994,1.02),trim)
            a.box((side*(l+.133),i*w*.38,low+1.36),(.061,.793,.832),window('27322e'))
        a.box((side*(l+.084),0,h+.584),(.16,.96,1.05),trim)
        a.box((side*(l+.17),0,h+.584),(.07,.776,.865),window('36403a'))
    a.rod((-l-.5,0,h+rise+.18),(l+.5,0,h+rise+.18),.115,cap)
    if door:
        # The other side is hidden from the station. These are inferred,
        # small high-set cellar lights under the upper floor joists.
        wood=painted('676252')
        reveal=solid('Splayed granite • cellar','89847a',.79)
        for u in [-5.32,-3.81,3.54]:
            a.box((u,w-.093,1.779),(1.194,.127,.786),reveal)
            a.box((u,w-.012,1.779),(1.063,.073,.643),wood)
            a.box((u,w+.037,1.765),(.927,.032,.492),window('171f1e'))
            a.box((u,w+.069,1.785),(.068,.047,.551),wood)
            a.box((u,w+.037,1.397),(1.306,.295,.094),reveal,(-.134,0,0))
        for y0 in [-3.92,2.47]:
            a.box((-l+.082,y0,1.967),(.088,.543,.356),reveal)
            a.box((-l+.025,y0,1.964),(.051,.441,.234),metal)
        a.box((0,w-.047,low-.081),(2*l-.028,.177,.137),wood)
        a.rod((-.178,w+.194,low-.142),(-.178,w+.194,.017),.034,metal,6)
        for z0 in [.24,1.218,2.36]:a.box((-.18,w+.051,z0),(.08,.313,.057),metal)
        a.box((l,1.36,1.064),(.134,3.976,2.899),painted('6e2f24'))
        for q in [-1,-.5,0,.5,1]:a.box((l+.092,1.36+q*1.946,1.031),(.098,.065,2.74),metal)
        a.box((l+.827,1.36,2.769),(1.933,4.468,.126),cap,(0,.203,0))
        for q in [-1,1]:a.box((l+1.54,1.36+1.88*q,1.126),(.194,.145,2.895),board)
    a.set()
def cottages(a):
    """Covered west entry, gable windows and sapling fence, independent meshes."""
    trim=painted('efefe7')
    grey=painted('576462')
    eave=solid('Fascia • slate','373739',.51)
    a.set((92.81,-34.63,12.69),(0,0,-.01))
    # Side room below the long eave. White mullions and a boarded terrace.
    a.box((4.503,5.72,.187),(5.066,1.37,.44),grey)
    a.box((4.51,6.33,1.74),(4.993,.143,2.768),trim)
    for dx in [-2,-1,0,1,2]:
        a.box((4.52+dx,6.43,1.896),(.864,.047,1.916),window('577280'))
        a.box((4.52+dx,6.47,2.375),(.893,.047,.06),trim)
    a.box((4.53,5.806,3.26),(5.451,2.034,.169),eave,(-.261,0,0))
    for sign in [-1,1]:
        a.box((4.496+sign*2.438,5.775,1.557),(.16,1.394,2.955),trim)
        a.box((4.596+sign*2.437,5.763,1.847),(.096,1.067,1.94),window('5a6463'))
    for i in range(4):a.box((-6.228,5.58+.207*i,.288-.122*i),(2.17,.552,.16),grey)
    a.set()
def build():
    a=Assembly('Haugen • outbuildings, stalls and lean-tos')
    barn(a,(134.53,-26.98,10.99),7.958,5.809,.013,5.906,2.697,'8d2d25','ddd8ca','8d9d73',True)
    barn(a,(139.86,-35.17,11.83),6.697,3.581,.014,4.632,1.536,'762a22','c5bdad','8b9e6e',False)
    barn(a,(148.53,-66.47,14.38),10.935,5.47,2.24,6.32,.916,'76241d','a7968b','939798',False)
    cottages(a)
    pin(a.finish())

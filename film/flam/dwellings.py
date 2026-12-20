"""Local architecture near Lunden. Roof pitch, siding, trims, gutters,
outbuildings and gardens are interpreted from the Flåmsbana and footpath views."""
import json, math, functools
import numpy as np
from math import sin,cos,pi
from .common import *
from . import windows
from .carpentry import Assembly,painted,slate,window,solid,pin
from film.valley import height

F=ROOT/'work/flam'
def house(a,x,y,z,length,width,az,tint,roof,fl,detail,rng,hero=False,help=False):
    eave=(.43+fl*2.69) if fl>0 else 2.52
    if hero:eave=6.06
    w=width/2; l=length/2
    pitch=(.59 if hero else rng.uniform(.44,.79)) if width<13 else .34
    if 130<x<147 and 500<y<545:pitch=1.075 if y>522 else .941
    ridge=eave+w*pitch
    slope=math.atan(pitch)
    life=hero and (os.getenv("WALK") or os.getenv("FLOWERS"))
    if life:tint="731b19"
    board=painted(tint,.57,.93 if hero else .65)
    tri=painted('e6e0cd') if detail else solid('Fascia','dedfd9')
    if not hero and rng.random()<.21 and not help:tri=solid('Bargeboard','514f49')
    zinc=solid('Zinc','494945',.43,.31)
    cap=slate(roof)
    if life:
        zinc=solid('Stamped tin • rainware','252628',.332,.428)
        sill=solid('Cap trim • enamel','141715',.396,.375)
    if help:cap=windows.tile_row(az,roof)
    masonry=solid('Foundation','a9a89f',.74)
    sill=solid('Dark sill','383334',.64)
    # Lower foundation extends into uneven terrain.
    a.set((x,y,z),(0,0,az))
    a.box((0,0,-.84),(length-.12,width-.12,2.62),masonry)
    a.box((0,0,(eave+.385)*.5),(length,width,eave-.385),board)
    a.box((0,0,.414),(length+.02,width+.02,.1),sill)
    v=[[i*l,k*w,eave] for i in [-1,1] for k in [-1,1]]+[[-l,0,ridge],[l,0,ridge]]
    a.add(v,[(0,4,1),(2,3,5),(0,2,5,4),(1,4,5,3)],board)
    # Drip edge and raised cap along ridge.
    for side in [-1,1]:
        reach=w+.43
        rc=side*reach*.5;rz=ridge-reach*.5*pitch+.06
        a.box((0,rc,rz),(length+.79,reach/cos(slope)+.08,.159),cap,(-side*slope,0,0))
        for end in [-1,1]:
            a.box((end*(l+.372),rc,rz-.052),(.114,reach/cos(slope)+.20,.257),tri,(-side*slope,0,0))
            if detail:
                a.box((end*(l+.38),rc,rz+.105),(.126,reach/cos(slope)+.18,.048),zinc,(-side*slope,0,0))
            a.box((end*(l-.043),side*(w+.03),(eave+.4)*.5),(.153,.088,eave-.33),tri)
            a.box((end*(l+.03),side*(w-.043),(eave+.4)*.5),(.075,.14,eave-.33),tri)
        a.box((0,side*reach,eave-.27),(length+.78,.126,.176),tri)
        if detail:
            a.rod((-l-.42,side*(reach+.077),eave-.29),(l+.42,side*(reach+.077),eave-.29),.068,zinc,10)
            for side_x in [-1,1]:
                xx=side_x*(l-.21)
                a.rod((xx,side*(reach+.055),eave-.29),(xx,side*(w+.11),eave-.70),.053,zinc)
                a.rod((xx,side*(w+.11),eave-.70),(xx,side*(w+.11),.16),.049,zinc)
                for zz in [.5,1.8,3.6,5.2]:
                    if zz<eave-.75:a.box((xx,side*(w+.085),zz),(.16,.14,.045),zinc)
        if hero:
            a.box((side*(l-.08),-w-.065,3.135),(.18,.064,5.39),board)
            a.box((side*(l+.37),rc,rz-.21),(.057,reach/cos(slope)+.05,.039),tri,(-side*slope,0,0))
            a.box((0,side*(w+.417),eave-.297),(length+.87,.11,.12),zinc)
        if detail and fl:
            # Weatherboards are lapped, so skylight picks up each projecting edge.
            for zz in np.arange(.485,eave-.01,.158 if hero else .141):
                a.box((0,side*(w+.038),zz),(length-.21,.044,.163 if hero else .146),board,(-side*.159,0,0))
                d=max(0,w-(zz-eave)/pitch)
                a.box((side*(l+.021),0,zz),(.053,min(width-.17,d*2),.163 if hero else .146),board,(0,-side*.129,0))
            for zz in np.arange(eave+.037,ridge-.045,.141):
                a.box((side*(l+.021),0,zz),(.041,(w-(zz-eave)/pitch)*2,.143),board,(0,-side*.135,0))
    a.box((0,0,ridge+.112),(length+.87,.23,.14),zinc)
    if detail and fl and not hero:
        rr=np.random.default_rng(86536+round(7*x+4*y))
        if help or (rr.random()<.25 and w>3.27 and y>283):
            for i in [-1,1]:
                for j in np.arange(-l-.345,l+.387,.258):
                    a.rod((j,i*.08,ridge+.135),(j,i*(w+.401),eave-(w+.401-w)*pitch+.146),.034,cap,6)
                if help:
                    for off in np.arange(.286,w+.448,.266):
                        a.rod((-l-.34,i*off,ridge-off*pitch+.171),(l+.34,i*off,ridge-off*pitch+.171),.019,cap,6)
        if (rr.random()<.44 and y>284) or help:
            # Small top-hung panes on slate, frame follows the roof normal.
            side=1 if cos(az)>0 else -1
            off=.212*l*rr.choice([-1,1])
            for dx in [.0,1.536][:int(rr.integers(1,3))]:
                y0=side*w*.527
                z0=ridge-abs(y0)*pitch
                a.box((off+dx,y0,z0+.146),(1.04,1.458,.143),zinc,(-side*slope,0,0))
                a.box((off+dx,y0,z0+.225),(.906,1.311,.068),window('434547'),(-side*slope,0,0))
        if 162<y<393 and w>3.98 and not help and rr.random()<.66:
            side=1 if cos(az)>.06 else -1
            px=-.316*l
            a.box((px,side*(w+.84),1.37),(3.722,1.941,3.364),board)
            a.box((px,side*(w+.94),3.286),(4.211,2.51,.164),cap,(-side*.26,0,0))
            for dx in [-1.067,0,1.067]:
                a.box((px+dx,side*(w+1.854),1.952),(1.07,.12,1.52),tri)
                a.box((px+dx,side*(w+1.926),1.952),(.92,.077,1.421),window('464a49'))
                a.box((px+dx,side*(w+1.978),2.219),(.978,.041,.059),tri)
    if help and length>20.:
        lettering(x,y,z,az,l,eave,ridge)
    if hero:windows.slates(a,l,w,slope,eave,ridge)
    if fl>0 or (rng.random()>.55 and width>3.12):
        px=.081*l if hero else l*rng.uniform(-.71,.74)
        py=-.56 if hero else w*rng.uniform(-.42,.45)
        a.box((px,py,ridge-.4),(.56,.67,2.36),zinc)
        a.box((px,py,ridge+.77),(.74,.83,.138),sill)
        if detail:
            a.box((px,py,ridge+.91),(.59,.64,.15),zinc)
            a.box((px,py,ridge+1.01),(.72,.75,.05),sill)
            a.box((px,py,ridge-abs(py)*pitch+.176),(.92,1.12,.062),zinc,((1 if py<0 else -1)*slope,0,0))
    if hero:
        if not life:a.box((.35,-.52,ridge+.915),(.54,.5,.244),zinc)
        if not life:a.box((.35,-.52,ridge+1.082),(.647,.527,.125),sill)
        a.rod((-.894,-w-.109,.09),(-.894,-w-.109,2.384),.039,tri)
        a.rod((-.894,-w-.109,2.38),(-.894,-w-.04,2.42),.042,tri)
        # Exposed heat pump and vertical conduit beside the downstairs window.
        grille=solid('Heat exchanger','5d625e')
        a.box((-.596,-w-.253,.917),(.837,.429,.526),tri)
        a.box((-.621,-w-.474,.918),(.668,.015,.428),grille)
        for j in range(13):
            a.box((-.624,-w-.492,.731+.032*j),(.688,.018,.012),tri,(-.4,0,0))
        for dx in [-.892,-.311]:
            a.box((dx,-w-.252,.626),(.072,.428,.069),zinc)
        for dx in [-1.983,1.994]:
            a.box((dx,-w-.016,.144),(.716,.034,.373),zinc)
            a.box((dx,-w-.052,.144),(.663,.035,.337),window('292a21'))
        for xx in [-l+.41,l-.68]:
            a.box((xx,-w-.087,eave-.556),(.144,.06,.181),solid('Old ventilation grille','dad7c4'))
    def wall_transform(i):
        turn=az+i*pi/2
        dep=(l if i%2 else w)
        a.set((x+sin(turn)*dep,y-cos(turn)*dep,z),(0,0,turn))
    def pane(xc,zc,b,h,room,split=1):
        exterior=painted('345244') if help else tri
        if hero:
            a.box((xc,-.059,zc),(b+.169,.071,h+.113),tri)
            a.box((xc,-.104,zc),(b-.022,.034,h-.038),room)
            for v in [-1,1]:
                a.box((xc+v*(b/2-.007),-.119,zc),(.047,.049,h),tri)
                a.box((xc,-.102,zc+v*(h/2+.059)),(b+.203,.132,.05),tri)
            return
        a.box((xc,-.071,zc),(b+.155,.083,h+.142),exterior)
        a.box((xc,-.116,zc),(b-.01,.022,h-.048),room)
        if detail:
            a.box((xc,-.093,zc+h*.5+.084),(b+.203,.154,.052),exterior)
            a.box((xc,-.116,zc-h*.5-.061),(b+.201,.152,.059),exterior)
            for offs in [-b*.5,b*.5]:a.box((xc+offs,-.124,zc),(.051,.053,h),tri)
            for k in range(1,split):a.box((xc+b*(k/split-.5),-.139,zc),(.043,.051,h-.04),tri)
            if split>=3 or help:a.box((xc,-.167,zc+.12*h),(b,.035,.046),tri)
            if hero and zc<2.5:
                # Interior hints. Flowers in a ceramic pot behind a partly drawn curtain.
                clay=solid('Stoneware','af8a6d')
                a.box((xc+.22,-.163,zc-h*.5+.11),(.19,.05,.17),clay)
                for k in range(6):
                    p=rng.uniform(-.13,.13);q=rng.uniform(.28,.55)
                    a.rod((xc+.22,-.181,zc-h*.5+.18),(xc+.22+p,-.18,zc-h*.5+q),.012,solid('Herbs','627238'),4)
    if fl:
        panes=['304042','38454c','505656','222f31','3f4f57','46545b','323238','615f55','2d3437']
        for side in range(4):
            wall_transform(side)
            run=(length if side%2==0 else width)
            count=(2 if hero else max(1,round(run/rng.uniform(3.15,4.82))))
            bay=run/count
            curtain=side%2==0 and rng.random()<.30
            for floor in range(fl):
                for i in range(count):
                    xx=(i+.5)*bay-run*.5
                    if count==1:xx=0.
                    if side==2 and floor==0 and i==0:
                        a.box((xx,-.109,1.44),(1.22,.114,2.28),tri)
                        a.box((xx,-.176,1.43),(1.06,.044,2.17),solid('Front door','343f40'))
                        a.box((xx,-.217,1.96),(.67,.03,.64),window('34414c'))
                        for k in range(3):a.box((xx,-.45-k*.25,.31-k*.116),(1.69,.71,.142),masonry)
                    else:
                        zz=.45+floor*2.69+1.47
                        if hero and side==3 and floor==0 and i==0:
                            a.box((xx,-.11,1.576),(1.096,.132,2.27),tri)
                            a.box((xx,-.189,1.577),(.87,.071,2.125),painted('eee8dd'))
                            a.box((xx,-.232,1.971),(.634,.031,1.159),window('354542'))
                            a.box((xx+.284,-.269,1.556),(.189,.075,.052),zinc)
                        elif hero:
                            b=1.74 if not side%2 else 1.07
                            h=1.235;zz=1.918+floor*2.837
                            color=['344342','5a5145','346565','787f78'][floor*2+i]
                            if side==3:windows.sash(a,xx,zz,1.081,1.329,[None,4,5,6][floor*2+i])
                            elif side==0:windows.sash(a,xx,zz,1.652,h,floor*2+i)
                            else:
                                if side==3:color=['383a33','3e4338','354b51','52635f'][floor*2+i]
                                pane(xx,zz,b,h,window(color),1)
                        else:
                            b=min(bay-.55,1.27 if side%2 else 1.63)
                            cut=window(panes[rng.integers(len(panes))])
                            split=int(rng.choice([1,1,2,3]))
                            pane(xx,zz,b if not help else min(2.53,bay*.79),1.31,cut,split if not help else 2)
            if hero and side==3:
                a.rod((2.692,-.103,.7),(2.692,-.103,4.955),.024,painted('e8dfd2'),8)
                a.box((-3.259,-.104,5.104),(.153,.108,.184),painted('ece6d7'))
                a.rod((2.06,-.114,.592),(2.06,-.114,1.32),.052,painted('eeebe0'),8)
            if side%2 and ridge-eave>2.2 and (hero or rng.random()<.55 or 500<y<545):
                pane(0,eave+.84,.52,.72,window('303539'),1)
    elif length>3.4:
        wall_transform(1)
        a.box((0,-.036,1.28),(min(width*.85,3.9),.116,2.32),tri)
        a.box((0,-.109,1.25),(min(width*.85,3.9)-.25,.052,2.21),solid('Barn door','6e5547'))
    a.set()

def detail_red():
    rng=np.random.default_rng(86)
    a=Assembly('Lunden • house across the field')
    house(a,85.,233.62,11.37,9.27,7.56,math.radians(106.7),'882126','535056',2,True,rng,True)
    house(a,79.45,232.05,11.21,4.6,3.3,math.radians(16.7),'872721','353535',0,True,rng)
    house(a,84.416,221.17,10.452,3.16,1.676,math.radians(106.7),'8c3029','4a4941',0,True,rng)
    a.set((84.416,221.17,10.452),(0,0,math.radians(106.7)))
    a.box((0,-.908,1.965),(.614,.095,.541),solid('Cream trim','e5dcc3'))
    a.box((0,-.963,1.965),(.468,.04,.443),window('4d5a60'))
    a.set()
    pin(a.finish())
    a=Assembly('Lunden • neighbours')
    house(a,47.42,212.58,11.01,9.49,7.12,math.radians(108.2),'ffb83c','675245',2,True,rng)
    house(a,66.18,226.3,10.83,9.45,6.41,.30,'9b3b32','393634',0,True,rng)
    house(a,85.19,206.76,11.39,10.55,8.12,1.89,'617e6e','3e3733',2,True,rng)
    house(a,78.32,259.3,11.28,23.76,8.43,.213,'e6dec5','423936',1,True,rng,help=True)
    house(a,83.94,262.8,11.31,13.96,7.8,1.72,'e3dec9','443937',1,True,rng,help=True)
    pin(a.finish())
    courtyards()

def district(cam,reach=850):
    d=json.load(open(F/'district.json'))
    detail_red()
    near=Assembly('Houses • Lunden and Brekke')
    far=Assembly('Farmsteads • along the river')
    palette=['ebebe0','cfcebd','a8362b','733829','9a3b32','f2ead4','a8aca4','774137','e3dda9','d1983c','60332a','f0eee4','c5c8cb','625347','d9e2dc','792b23','b1b6ad','556566']
    rfs=['524f4c','464547','59534c','434647','393d3a','413e3e','574f4e','8a473b','615956']
    for no,(n,x,y,z,l,w,az) in enumerate(d['houses']):
        # Every camera sees the same roof, window layout and siding.
        rng=np.random.default_rng(47852+no*1321)
        if n in ('135,-27','142,-35','149,-66','85,234','76,260','47,213','86,209','66,226'):continue
        dist=math.hypot(x-cam[0],y-cam[1])
        if dist>reach or z>110:continue
        detail=dist<173 or n in ('133,509','143,536','152,551','154,433','146,494','184,567','187,441')
        tint=palette[rng.integers(len(palette))]
        if n in ('143,536','133,509'):
            from . import crossing
            crossing.build(near,x,y,z,1.79 if n=='143,536' else 1.698,n=='143,536')
            continue
        if n=='152,551':tint='683729';w=4.71;l=5.76;az=2.061;z-=.351
        if n=='154,433':tint='d0b486';w=6.28;l=12.05;az=.19
        if n=='146,494':tint='dec68d';w=6.856;l=13.3;az=2.898
        if n=='187,441':tint='e0dfce';w=6.115;l=12.8;az=.286
        if n=='51,-58':tint='f1e5c9'
        if n=='93,-35':tint='efeee1'
        if n=='149,-66':tint='9e3b2c'
        if n=='142,-35':tint='d4c595'
        if n=='135,-27':tint='9a7a57'
        if n=='187,40':tint='bf7628'
        if n=='126,207':tint='dcc7a9'
        if n=='168,255':tint='8c392c'
        if n=='1,221':tint='a42f24'
        if n=='4,254':tint='eee8d3'
        if n=='33,647':tint='f3f0e9'
        if n=='-323,476' or n=='-224,692':tint='8e2c27'
        roof=rfs[rng.integers(len(rfs))]
        fl=0 if w*l<43 else 1 if rng.random()<.53 else 2
        if n=='33,647':fl=2;w=11.6
        if n in ('154,433','146,494','187,441'):fl=1
        if n in ('152,551','184,567'):fl=0
        if n=='93,-35':az=-.01;roof='5f6261';detail=True
        if n in ('1,221','93,-35','126,207','168,255'):fl=2
        if n in LOOK:
            tint,roof,fl=LOOK[n]
            detail=True
        house(near if detail else far,x,y,z,l,w,az,tint,roof,fl,detail,rng)
    pin(near.finish())
    pin(far.finish())
    if cam[1]<450:
        from . import haugen
        haugen.build()

def courtyards():
    """Side of the school, the carport and the south terrace visible through the hedge."""
    a=Assembly('Lunden • porch, log pile, carport and rooflights')
    occupied=os.getenv("WALK") or os.getenv("FLOWERS")
    red=painted('672220' if occupied else '88302c');grey=painted('555653')
    white=painted('e8deca');tar=solid('Tar paper','373839')
    oak=solid('Birch logs','b9976b');tin=solid('Zinc','4b4945',.4,.52)
    a.set((85.,233.62,11.37),(0,0,math.radians(106.7)))
    for j in range(51):
        a.box((-6.83,-4.101+.147*j,.492),(4.072,.142,.086),painted('945837'))
    for px in (-8.75,-7.21,-4.99):
        for py in (-4.12,-1.13,1.14,3.33):
            if occupied and px!=-8.75 and py!=-4.12:continue
            a.box((px,py,.804),(.126,.123,1.336 if occupied else 1.428),red)
    for i in range(7 if occupied else 8):
        a.box((-6.81,-4.12,.583+i*.137),(3.91,.065,.099),red)
        a.box((-8.75,-.415,.583+i*.137),(.066,7.427,.101),red)
    a.box((-6.83,-4.12,1.476 if occupied else 1.62),(3.96,.134,.063),red)
    a.box((-8.75,-.415,1.476 if occupied else 1.62),(.137,7.561,.063),red)
    # Diagonal steel braces and the weathered skirting above the grass.
    a.box((-6.84,-4.085,.398),(4.003,.121,.172),painted('754131'))
    a.box((-8.717,-.412,.398),(.124,7.536,.174),painted('754131'))
    for j in range(10):
        u=-8.697+j*.408
        a.box((u,-4.073,.03),(.135,.116,.733),red)
    for j in range(19):
        u=-3.912+j*.393
        a.box((-8.655,u,.072),(.163,.127,.693),red)
    for j in range(10):
        a.rod((-8.766,-4.19,.624+j*.104),(-8.774,-4.19,.624+j*.104),.005,tin,5)
    if occupied:
        from .verandah import furniture
        furniture()
    else:
        # Outdoor chairs on the sun terrace, slate-grey powder-coated aluminium.
        mesh=solid('Garden • chair fabric','44474a',.78)
        for u,v in [(-5.93,-.53),(-5.96,1.012),(-7.646,2.165)]:
            a.box((u,v,.949),(.453,.543,.056),mesh)
            a.box((u+.263,v,1.286),(.079,.569,.777),mesh,(0.,.157,0))
            for d in (-.266,.266):
                a.rod((u-.214,v+d,.522),(u-.185,v+d,1.13),.026,tin)
                a.rod((u+.226,v+d,.522),(u+.18,v+d,1.174),.028,tin)
                a.rod((u-.197,v+d,1.142),(u+.253,v+d,1.153),.026,tin)
        # Woodpile beneath the back eave. Vary lengths and grain.
        rng=np.random.default_rng(527)
        for i in range(14):
            for j in range(11):
                p=(-7.85+i*.13+.063*(j%2),.28,.37+j*.115)
                a.rod(p,(p[0],p[1]-rng.uniform(.51,.71),p[2]),rng.uniform(.044,.081),oak,6)
    # Carport projecting from the green house, open below two skylights.
    a.set((85.1,215.56,11.355),(0,0,1.885))
    casing=painted('5b7660')
    for i in range(2):
        xj=.207+i*.597
        a.box((xj,2.008,.54),(.184,1.15,.194),tin)
        for angle in [-1.,1.]:a.beam((xj,2.+angle*.56,.51),(xj,2.-angle*.376,1.133),.071,.083,grey)
    for side in (-1,1):
        for yp in (-3.4,-.06,3.34):
            a.box((1.72*side,yp,1.443),(.149,.146,2.92),casing)
            a.box((1.72*side,yp,.279),(.196,.209,.582),white)
            a.beam((side*1.72,yp,2.17),(side*1.081,yp,2.753),.094,.103,casing)
        a.box((side*1.72,0,2.781),(.2,7.237,.246),casing)
        cap=windows.tile_row(1.885,'32343a')
        a.box((0,side*1.77,3.57),(4.414,3.93,.18),cap,(-.409*side,0,0))
        a.box((0,side*3.59,2.84),(4.44,.143,.175),casing)
        for j in np.arange(-2.12,2.16,.22):
            a.rod((j,side*.06,4.424),(j,side*3.613,2.888),.042,cap,7)
        for j in np.arange(.246,3.63,.267):
            a.rod((-2.21,side*j,4.438-j*.433),(2.21,side*j,4.438-j*.433),.016,cap,5)
        a.rod((-2.21,side*3.627,2.753),(2.21,side*3.627,2.753),.054,tin)
    for xx in (-.676,.654):
        a.box((xx,-1.006,4.073),(.663,1.151,.07),tin,(.409,0,0))
        a.box((xx,-1.021,4.119),(.548,1.027,.035),window('515e65'),(.409,0,0))
        a.box((xx,-1.561,3.848),(.782,.237,.049),tin,(.409,0,0))
    # Barge details and blue flashing on the school roof.
    a.set((83.94,262.8,11.31),(0,0,1.72))
    navy=painted('244454')
    for i in (-1,1):
        a.box((-7.25,i*2.04,4.28),(.235,5.13,.16),navy,(-i*.585,0,0))
    mast=solid('Aerial','828581',.44,.4)
    a.rod((-6.18,.591,4.26),(-6.18,.591,7.15),.025,mast,5)
    for i in range(6):
        a.rod((-6.176,.591-i*.132,6.992),(-6.8,.591-i*.132,6.992),.008,mast,4)
    pin(a.finish())

# The small, tightly grouped roofs in the sightline from the hillside.
# Some tints are deductions from a partially hidden facade or the next house.
LOOK={
    '103,413':('942f26','4f4a46',1),'109,394':('dfdfcb','5e534b',2),
    '110,340':('97352a','554d48',2),'110,286':('f3e8cd','824833',1),
    '93,355':('ddceb1','573e33',1),'147,287':('f9f5e0','565859',1),
    '168,255':('d1d5d2','444447',1),'177,237':('d3c4a9','4d5256',1),
    '48,309':('eec471','964934',2),'34,320':('e4dbc5','686358',0),
    '66,349':('8c3b2f','453c34',1),'65,326':('d5d3c2','6e473a',1),
    '74,287':('d8d5c9','504336',2),'53,276':('8b382b','513d3a',2),
    '9,299':('783426','3e4441',0),'29,265':('eeeadb','605958',2),
    '16,293':('719386','5e564d',2),'18,240':('a63325','553830',0),
    '25,232':('f5debf','803728',1),'16,171':('a23e32','414947',1),
    '51,-58':('ead9bb','884738',2),'78,-34':('4e5d56','424340',1),
    '11,183':('eee5ca','555051',1),'1,221':('96332b','5f5346',1),
    '69,-39':('cba660','4f4d47',1)}

def lettering(x,y,z,az,l,h,ridge):
    """The little blue letters are mounted directly on the gable boards."""
    blue=painted('264754')
    for text,scale,dz in [('FLÅM',.292,.578),('BARNEHAGE',.253,.172)]:
        data=bpy.data.curves.new('Gable lettering','FONT')
        data.body=text;data.size=scale;data.align_x='CENTER';data.align_y='CENTER'
        data.extrude=.015;data.bevel_depth=.006;data.space_character=1.169
        data.resolution_u=4;data.materials.append(blue)
        sign=obj('Kindergarten • '+text,data)
        sign.location=(x+(l+.073)*cos(az),y+(l+.073)*sin(az),z+h+dz)
        sign.rotation_euler=(pi/2,0,pi/2+az)

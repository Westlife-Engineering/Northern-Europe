"""The run into Flåm. Survey chainage increases uphill.

Bodies span the two bogie pivots. The origin for rolling stock is top of rail.
Local x runs towards Myrdal, the driving cab of the downhill engine is at -x.
"""
from .common import *
from .carpentry import Assembly,pin,window
from .ground import W,read
from film.valley import height
from math import atan2,hypot

@lru_cache
def line():
    s,x,y,z=np.load(W/'alignment.npy').T
    dx=np.gradient(x);dy=np.gradient(y);norm=np.hypot(dx,dy)
    return s,x,y,z,dx/norm,dy/norm
def point(s,off=0.,up=0.):
    d,X,Y,Z,A,B=line()
    def get(x):return np.interp(s,d,x)
    return np.stack([get(X)-get(B)*off,get(Y)+get(A)*off,get(Z)+up],axis=-1)
def heading(s):
    dx,dy,dz=point(s+.6)-point(s-.6)
    return (0.,-atan2(dz,hypot(dx,dy)),atan2(dy,dx))
@lru_cache
def tones():
    return {key:solid('NSB • '+key,c,r,met) for key,c,r,met in [
        ('pine','144635',.28,.25),('trim','234b39',.32,.31),('line','e2cf96',.38,.51),
        ('roof','b3b1a8',.47,.44),('silver','a2abb0',.321,.63),('slate','4d5558',.46,.46),
        ('motor','383738',.56,.5),('buffers','171817',.53,.1),('rubber','0e1417',.42,.26),
        ('warning','ffc94b',.36,.05),('reflector','cf241b',.21,.37),
        ('brass','b5a064',.31,.53),('wire','41382f',.36,.65),
        ('steel','9d9b97',.24,.92),('rail','684739',.69,.36),
        ('tie','867b68',.89,.0),('post','787c79',.39,.6),('edge','d8d4c2',.75,.09),
        ('plough','66655d',.47,.47),('sand','897765',.86,.1)]}
def ballast():
    n=Material('Cut granite • trackbed','7c7166',.82)
    a=n.ph('gravel_stones',n.vec('SCALE',n.pos,.641))
    p=n.noise(n.pos,.53,3,.57)
    b=n.range(p,.259,.711,.43,1.53)
    c=n.mix(.77,'805b43',a)
    n.bs('Base Color',n.mix(.94,c,b,'MULTIPLY'));n.bs('Normal',n.bump(a,.76,.14))
    return n.finish()
def way():
    m=tones();a=Assembly('Flåmsbana • permanent way')
    s=np.arange(158.,1322.,.42)
    def strip(off,profile,label,mat):
        p=np.stack([point(s,off+d,h) for d,h in profile],axis=1)
        pin(obj(label,mesh(label,p.reshape(-1,3),grid(p.shape[1],len(s)),mat,False)))
    strip(0,[(-2.69,-.86),(-1.81,.023),(-1.36,.057),(1.36,.057),(1.81,.023),(2.69,-.86)],'Granite • embankment',ballast())
    for side in [-1,1]:
        strip(side*.751,[(-.077,.117),(-.015,.156),(-.014,.27),(.015,.27),(.016,.156),(.077,.117)],'Rail web',m['rail'])
        strip(side*.751,[(-.038,.239),(-.034,.291),(.034,.291),(.038,.239)],'Wheel polish',m['steel'])
    for q in np.arange(165.,1060.,.627):
        a.set(point(q),heading(q))
        a.box((0,0,.069),(.267,2.64,.143),m['tie'])
        if abs(q-472.2)<3.18 or abs(q-749.92)<3.12:
            for d,w in [(0,1.33),(-1.59,1.55),(1.59,1.55)]:
                a.box((0,d,.158),(.614,w,.225),m['plough'])
                a.box((0,d,-.354),(.63,w,.803),m['tie'])
    p=None
    for i,q in enumerate(np.arange(161.,1221.,43.7)):
        offset=(1-2*(i%2))*.21
        a.set(point(q),heading(q))
        # Lattice poles, brackets, porcelain insulators and cantilever arms.
        y=-3.44
        a.box((0,y,.078),(.74,.74,.96),m['plough'])
        for b in [-1,1]:
            a.box((0,y+.147*b,4.52),(.213,.046,8.97),m['post'])
        a.box((0,y,4.23),(.043,.31,9.03),m['post'])
        a.box((0,y,1.),(.23,.323,.32),m['warning'])
        a.box((0,y,3.31),(.24,.33,.41),m['buffers'])
        a.box((0,y,3.33),(.25,.34,.26),m['edge'])
        for z0,t,z1 in [(7.65,.9,7.26),(5.73,.54,7.26),(6.31,.41,6.24)]:
            a.rod((0,y,z0),(0,t,z1),.04,m['post'],6)
            for j in range(4):
                yr=y+.39+j*.082;zr=z0+(yr-y)*(z1-z0)/(t-y)
                a.rod((0,yr,zr),(0,yr+.046,zr),.097,m['buffers'],6)
        a.rod((0,offset,7.32),(0,offset,5.89),.019,m['wire'],5)
        a.rod((0,offset,5.89),(0,-1.15,6.269),.034,m['silver'],5)
        a.set()
        # Nearly straight contact wire. The messenger hangs in a catenary.
        if p is not None:
            u=point(p,-offset,5.89);v=point(q,offset,5.89)
            a.rod(u,v,.014,m['wire'],5)
            for j in range(11):
                t=j*.1;pt=u*(1-t)+v*t
                k=pt+[0,0,1.37-3.84*t*(1.-t)]
                if j:a.rod(last,k,.013,m['wire'],5)
                if j%2==1:a.rod(pt,k,.011,m['wire'],4)
                last=k
        p=q
    pin(a.finish())
    grit=ballast()
    asphalt=solid('Wear • crossing ramps','696968',.807)
    for q in [472.2,749.92]:
        for side in [-1,1]:
            # Bearing slab under the outside rubber panels. Fit the inclined
            # aprons down to the crown of the road over the following 5m.
            a=Assembly('Crossing • road profile')
            a.set(point(q),heading(q))
            a.box((0,1.611*side,-.132),(6.11,1.53,.586),m['tie'])
            # Short ballast wedging under the transverse end of each panel.
            for dx in [-1,1]:
                a.box((3.272*dx,side*1.221,-.149),(.816,2.63,.614),grit,(0,dx*.234,0))
            a.set()
            p=np.array([-3.81,-3.14,-2.78,-1.67,-.82,0,.82,1.67,2.78,3.14,3.81])
            last=None
            for u in np.linspace(0,1,16):
                offset=side*(1.79+6.435*u)
                span=(1.-.398*u)*p
                row=point(q+span+.239*u,offset,.258)
                z=height(*row[:,:2].T)
                t=min(1,max(0,(u-.104)*1.129))
                t=t*t*(3-2*t)
                row[:,2]=(1-t)*row[:,2]+t*(z+.104-.021*(span/1.75)**2-.123*t**4)
                row[:,2]-=.951*np.clip((abs(p)-3.007)*1.27,0.,1.)
                if last is not None:
                    for i in range(len(row)-1):
                        patch=[last[i],last[i+1],row[i+1],row[i]]
                        a.face(patch[::side],asphalt if 1<i<8 else grit)
                last=row
            pin(a.finish())
            a=Assembly('Crossing • approach lights')
            a.set(point(q+side*3.94,side*3.68),heading(q))
            a.box((0,0,1.28),(.14,.14,3.67),m['post'])
            a.box((0,0,2.07),(.67,.29,.68),m['buffers'])
            for i in [-1,1]:
                a.box((0,0,2.73),(1.12,.061,.158),m['edge'],(0,i*.505,0))
                for j in [-1,1]:a.box((j*.431,side*.039,2.73-i*j*.236),(.141,.026,.155),m['reflector'],(0,i*.505,0))
            a.rod((0,side*.13,2.07),(0,side*.21,2.07),.168,m['motor'])
            a.rod((0,side*.21,2.07),(0,side*.24,2.07),.127,m['reflector'])
            pin(a.finish())
def running_gear(a,L,b,engine):
    m=tones()
    a.box((0,0,1.002),(L,2.65,.32),m['motor'])
    a.box((0,0,.61),(L*.48,2.09,.58),m['slate'])
    for k in [-1,1]:
        a.set((k*b,0,0))
        a.box((0,0,.63),(3.65,2.28,.31),m['motor'])
        for x in [-1.25,1.25]:
            a.rod((x,-.87,.47),(x,.87,.47),.116,m['buffers'])
            for j in [-1,1]:
                a.rod((x,j*.656,.47),(x,j*.822,.47),.47,m['buffers'],14)
                a.rod((x,j*.807,.47),(x,j*.948,.47),.32,m['slate'],12)
                a.box((x,j*1.03,.53),(.41,.32,.39),m['motor'])
        a.set()
        for j in [-1,1]:
            a.rod((k*L*.5,.873*j,1.04),(k*(L*.5+.515),.873*j,1.04),.152,m['buffers'])
            a.box((k*(L*.5+.54),.873*j,1.04),(.09,.624,.38),m['motor'])
        a.box((k*(L*.5+.293),0,.78),(.62,.28,.21),m['rail'])
@lru_cache
def roof_tin():
    n=Material('Carriage roof • runoff and brake dust','909083',.38,.31)
    uv=n.N('TexCoord').outputs['Object']
    patina=n.noise(n.vec('MULTIPLY',uv,(1.51,.683,1.)),.64,5,.65,.17)
    streak=n.noise(n.vec('MULTIPLY',uv,(6.1,.127,.3)),1.423,4,.59)
    dust=n.mix(n.range(patina,.25,.72),'666457','a4a69a')
    n.bs('Base Color',n.mix(1.,dust,n.range(streak,.26,.78,.846,1.107),'MULTIPLY'))
    n.bs('Roughness',n.range(patina,.32,.63,.36,.64))
    n.bs('Normal',n.bump(streak,.235,.005))
    return n.finish()
def coach():
    a=Assembly('B3 • six vestibule coaches')
    m=tones();running_gear(a,22.2,8.,False)
    a.box((0,0,2.164),(22.15,3.067,2.431),m['pine'])
    a.box((0,0,1.067),(20.13,3.12,.236),m['trim'])
    for k in [-1,1]:
        for i in range(5):
            a.box((0,k*1.547,1.37+i*.115),(19.7,.049,.068),m['trim'])
        for z in [1.875,3.034]:
            a.box((0,k*1.543,z),(19.9,.042,.041),m['line'])
        for j,x in enumerate(np.linspace(-8.18,8.18,10)):
            w=1.356
            a.box((x,k*1.547,2.466),(w,.045,.926),m['silver'])
            a.box((x,k*1.572,2.466),(w-.059,.027,.847),m['rubber'])
            a.box((x,k*1.588,2.466),(w-.133,.011,.779),window(['233238','152329','2b3638','1a262f'][j%4]))
            a.box((x,k*1.596,2.653),(w-.075,.012,.033),m['silver'])
        for h in [-1,1]:
            x=h*10.38
            a.box((x,k*1.545,2.15),(.846,.061,2.18),m['rubber'])
            a.box((x,k*1.579,2.15),(.786,.033,2.10),m['trim'])
            a.box((x,k*1.597,2.48),(.53,.025,.947),window('243334'))
            a.box((x-.433*h,k*1.61,1.96),(.046,.04,1.14),m['brass'])
            for j in range(2):a.box((x,k*1.36,.708+.17*j),(.873,.44,.058),m['plough'])
            a.box((x*.919,k*1.557,2.24),(.24,.04,.28),m['line'])
        a.box((k*11.38,0,2.21),(.64,1.317,2.01),m['rubber'])
    theta=np.linspace(-pi*.5,pi*.5,18)
    cap=np.c_[np.zeros_like(theta),1.568*np.sin(theta),3.33+.735*np.cos(theta)]
    verts=np.vstack((cap+[-11.105,0,0],cap+[11.105,0,0]))
    a.add(verts,[tuple(range(17,-1,-1)),tuple(range(18,36))]+[(j,j+18,j+19,j+1) for j in range(17)],roof_tin())
    for q in np.arange(-10.55,10.92,1.686):
        curve=cap[1:-1]*[1,1.006,1.003]+[q,0,0]
        a.add(np.vstack([curve,curve+[.056,0,0]]),[(i,i+16,i+17,i+1) for i in range(15)],m['slate'])
    for x in [-9.93,-6.4,0.,6.4,9.63]:
        a.box((x,0,4.089),(.69,.54,.082),m['roof'])
        for j in [-.196,0,.196]:a.box((x+j,.0,4.143),(.057,.39,.034),m['slate'])
    return a.finish()
def cablight():
    n=Material('Driver glazing • tinted glass')
    coord=n.N('TexCoord').outputs['Object']
    x,y,z=n.xyz(coord)
    side=n.range(n.op('ABSOLUTE',y),.11,1.)
    grad=n.range(z,2.322,3.412)
    sky=n.mix(grad,'172433','789aaf')
    sky=n.mix(n.op('MULTIPLY',side,.38),sky,'2d4151')
    n.bs('Base Color',sky)
    n.bs('Roughness',.052);n.bs('Coat Weight',.51)
    n.bs('Emission Color',sky);n.bs('Emission Strength',.21)
    n.m.cycles.emission_sampling='NONE'
    return n.finish()
def lamp():
    n=Material('Headlight • tungsten','f7f1bc',.17)
    n.bs('Emission Color','ffe3ab');n.bs('Emission Strength',24.)
    n.m.cycles.emission_sampling='NONE'
    return n.finish()
def el18():
    a=Assembly('El 18 • electric locomotive')
    m=tones();running_gear(a,17.21,5.52,True);bulb=lamp();glass=cablight()
    # Constant mid-section and tapered aerodynamic cab, two driving ends.
    a.box((0,0,2.274),(13.92,3.047,2.37),m['silver'])
    a.box((0,0,1.323),(15.35,3.09,.48),m['slate'])
    for side in [-1,1]:
        a.set((0,0,0),(0.,0.,pi if side>0 else 0.))
        def section(z,dx,r):
            w=1.55*r
            return [(-6.91,-w,z),(-dx+.36,-w,z),(-dx,-w+.306,z),
                    (-dx,w-.306,z),(-dx+.36,w,z),(-6.91,w,z)]
        corners=[section(*v) for v in [(1.16,8.502,.93),(1.57,8.837,.982),(1.964,8.84,.993),
                (3.496,8.161,.985),(3.996,7.871,.824),(4.241,7.53,.621)]]
        for i,(j,k) in enumerate(zip(corners,corners[1:])):
            a.add(j+k,[(c,c+6,c+7,c+1) for c in range(5)],m['silver'] if i>0 else m['slate'])
        a.face(corners[-1][::-1],m['slate'])
        a.box((-8.386,0,.54),(.64,2.84,.736),m['plough'],(0,-.27,0))
        a.box((-8.53,0,2.872),(.053,2.385,1.12),m['rubber'],(0,.417,0))
        a.box((-8.562,0,2.87),(.042,2.27,1.013),glass,(0,.417,0))
        # Draw hook and its hoses, two-stage buffers, rubber skirt.
        a.box((-8.906,0,1.197),(.453,.471,.308),m['motor'])
        a.rod((-9.08,0,1.197),(-9.41,0,1.093),.107,m['steel'])
        a.box((-9.318,0,.969),(.25,.191,.116),m['wire'])
        a.box((-8.644,0,.301),(.297,2.96,.126),m['buffers'])
        for k in [-1,1]:
            a.rod((-8.968,.905*k,1.028),(-9.177,.905*k,1.028),.188,m['motor'])
            a.box((-9.182,.905*k,1.028),(.083,.607,.367),m['slate'])
            a.rod((-8.944,.427*k,1.243),(-9.321,.432*k,.645),.044,m['rubber'])
            a.rod((-9.321,.432*k,.645),(-9.131,.215*k,.936),.047,m['wire'])
            a.box((-9.136,.214*k,.927),(.146,.118,.201),m['reflector'])
            a.box((-8.849,.952*k,2.073),(.112,.152,.153),m['slate'],(0,.42,0))
            a.rod((-8.901,.947*k,2.072),(-8.919,.947*k,2.072),.051,m['roof'])
            a.box((-8.855,.96*k,1.67),(.095,.631,.257),m['rubber'])
            a.box((-8.913,1.079*k,1.67),(.038,.221,.143),bulb if side<0 else m['reflector'])
            a.box((-8.909,.835*k,1.67),(.045,.163,.142),m['silver'])
            a.box((-7.42,k*1.541,2.8),(.54,.04,.921),window('2a3c46'))
            a.box((-6.61,k*1.542,2.365),(.841,.054,2.15),m['slate'])
            a.box((-6.61,k*1.576,2.365),(.756,.029,2.062),m['silver'])
            a.box((-6.61,k*1.597,2.87),(.43,.026,.754),window('182c33'))
            a.rod((-8.949,k*.516,2.21),(-8.487,k*1.021,3.076),.023,m['buffers'])
            a.rod((-8.894,k*1.072,2.369),(-8.481,k*.963,3.216),.027,m['rubber'])
            a.box((-8.982,k*.516,2.21),(.055,.106,.089),m['motor'])
        a.box((-8.1,0,3.681),(.115,.391,.18),bulb if side<0 else m['roof'],(0,.48,0))
        a.set()
        a.box((0,1.536*side,2.41),(11.72,.047,1.943),m['slate'])
        for j in range(19):
            a.box((0,1.562*side,1.52+.1*j),(11.72,.055,.057),m['trim' if j<7 else 'post' if j<14 else 'silver'])
        a.box((0,1.307*side,3.777),(13.99,.127,.941),m['slate'],(side*.586,0,0))
        for j in range(57):a.box((j*.244-6.852,1.372*side,3.788),(.071,.071,.863),m['silver'],(side*.586,0,0))
    a.box((0,0,3.827),(14.1,2.12,.813),m['slate'])
    a.box((0,0,4.233),(14.9,1.942,.116),m['silver'])
    for x in [-5.7,-4.,-1.,1.4,3.,4.8,6.25]:
        for k in [-1,1]:
            a.rod((x,.54*k,4.25),(x,.54*k,4.57),.102,m['wire'])
            for z in [4.36,4.47,4.55]:a.rod((x,.54*k,z),(x,.54*k,z+.034),.16,m['wire'])
    for k in [-1,1]:
        a.rod((-5.65,k*.54,4.547),(5.8,k*.54,4.547),.045,m['wire'])
        a.rod((4.86,k*.42,4.41),(3.12,k*.33,5.094),.052,m['buffers'])
        a.rod((3.12,k*.33,5.094),(4.97,k*.28,5.506),.042,m['slate'])
    a.rod((4.97,-.974,5.56),(4.97,.974,5.56),.059,m['motor'])
    return a.finish()
def build(blur=False):
    way()
    cab=el18();car=coach();train=[cab,car]
    for i in range(6):
        o=(car if i<5 else cab).copy();link(o);train.append(o)
    # 6 B3, locomotives at both ends. 178 metres over buffers.
    gap=[0.]+[21.+i*23.5 for i in range(6)]+[159.5]
    def tick(f,key=False):
        for i,(o,shift) in enumerate(zip(train,gap)):
            s=499.4+shift-10.71*(f-853)/24.
            b=8. if 1<=i<=6 else 5.52
            u=point(s-b,0.,.292);v=point(s+b,0.,.292)
            o.location=(u+v)*.5
            dx,dy,dz=(u-v if i==7 else v-u)
            o.rotation_euler=(0,-atan2(dz,hypot(dx,dy)),atan2(dy,dx))
            if key:
                o.keyframe_insert(data_path='location',frame=f);o.keyframe_insert(data_path='rotation_euler',frame=f)
    if blur:
        S.render.use_motion_blur=True;S.render.motion_blur_shutter=.44
        for f in range(850,1002,2):tick(f,True)
    return tick

"""Perched double cascade. Motion is keyed in flow time, carried by a stepped 3D mesh."""
import bpy
import numpy as np
from . import terrain as t
from .blend import Shader,mesh
def shader():
    s=Shader('Brekkeelvi • aerated water')
    att=s.node('Attribute',-1930,90)
    att.attribute_name='Advection'
    offset=s.node('CombineXYZ',-1860,-160)
    # Two widely separated linear keys keep the scene portable with script execution disabled.
    v=offset.inputs[1]
    for frame in (0,1440):
        v.default_value=-frame/24
        v.keyframe_insert('default_value',frame=frame)
    action=s.tree.animation_data.action
    for layer in action.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                for curve in cb.fcurves:
                    for key in curve.keyframe_points:key.interpolation='LINEAR'
    coord=s.vec('ADD',att.outputs['Vector'],offset.outputs[0],-1560,-10)
    k=s.vec('MULTIPLY',coord,(.65,1.86,.53),-1340,-30)
    n=s.noise(k,1.85,3,.65,-1140,20)
    streak=s.vec('MULTIPLY',coord,(2.5,2.8,.4),-1290,-410)
    finer=s.noise(streak,1.42,2,.66,-1030,-388)
    modulation=s.math('ADD',n,finer,-780,-70)
    noise=s.math('SUBTRACT',modulation,.51,-536,-110)
    values=s.math('MULTIPLY',noise,1.91,-336,-130)
    packet=s.vec('MULTIPLY',coord,(.31,1.22,.28),-1290,437)
    macro=s.noise(packet,2.0,1,.56,-1070,421)
    contrast=s.math('MULTIPLY',macro,2.73,-831,434)
    crest=s.math('SUBTRACT',contrast,.32,-617,381)
    foam=s.math('MULTIPLY',values,crest,-372,314)
    tint=s.vec('MULTIPLY',s.attr('Stone',-371,530),foam,-10,94)
    n=s.node('BsdfPrincipled',330,60)
    density=s.node('Attribute',-725,-600)
    density.attribute_name='Coverage'
    q=s.math('SUBTRACT',modulation,.632,-507,-460)
    d=s.math('MULTIPLY',q,2.42,-286,-448)
    alpha=s.math('MULTIPLY',d,density.outputs['Fac'],-70,-390,True)
    s.to(alpha,n.inputs['Alpha'])
    s.to(tint,n.inputs['Base Color']);s.to(.77,n.inputs['Roughness'])
    s.to(tint,n.inputs['Emission Color']);s.to(.525,n.inputs['Emission Strength'])
    s.to(n.outputs[0],s.out.inputs['Surface'])
    s.mat.cycles.emission_sampling='NONE'
    return s.mat
def spray_shader():
    s=Shader('Brekkeelvi • spray')
    a=s.node('Attribute',-1150,150);a.attribute_name='Advection'
    c=s.node('CombineXYZ',-1210,-36)
    for frame in (0,1440):
        for idx,speed in enumerate((-.86,-.74,1.42)):
            c.inputs[idx].default_value=frame*speed/24
            c.inputs[idx].keyframe_insert('default_value',frame=frame)
    for layer in s.tree.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for key in fc.keyframe_points:key.interpolation='LINEAR'
    p=s.node('NewGeometry',-1200,-290).outputs['Position']
    uv=s.vec('ADD',p,c.outputs[0],-922,-83)
    n=s.noise(uv,.19,3,.62,-705,-60)
    fleck=s.noise(uv,.88,2,.57,-703,-414)
    eddy=s.math('MULTIPLY',n,1.79,-491,-211)
    fine=s.math('MULTIPLY',fleck,.48,-491,-469)
    churn=s.math('ADD',eddy,fine,-281,-271)
    density=s.math('SUBTRACT',churn,.63,-86,-250,True)
    val=s.math('MULTIPLY',density,a.outputs['Fac'],110,20)
    opacity=s.math('MULTIPLY',val,.77,287,0,True)
    clear=s.node('BsdfTransparent',492,0)
    steam=s.node('Emission',492,-150)
    s.to((.78,.86,.9,1),steam.inputs[0]);s.to(.9,steam.inputs[1])
    s.out.location=(1045,61)
    mix=s.node('MixShader',848,-2)
    s.to(opacity,mix.inputs[0]);s.to(clear.outputs[0],mix.inputs[1]);s.to(steam.outputs[0],mix.inputs[2]);s.to(mix.outputs[0],s.out.inputs[0])
    s.mat.cycles.emission_sampling='NONE'
    return s.mat
def fields(quality):
    rng=np.random.default_rng(7930)
    nx=270 if quality=='final' else 147
    ny=7 if quality=='final' else 4
    vtx=[];colors=[];times=[];alpha=[]
    stream_count=36 if quality=='final' else 28
    for i in range(stream_count):
        v,u=np.meshgrid(np.linspace(0,1,nx),np.linspace(-1,1,ny),indexing='ij')
        side=i%6==1
        primary=i in [0,1]
        start=-601 if primary else rng.uniform(-591,-568)
        end=rng.uniform(-523,-516)
        x=start+v*(end-start)
        q=t.smooth((x+570)/48)
        theta=rng.uniform(-2.2,2.2)
        ky=rng.uniform(.21,.55)
        delta=rng.normal(0,.33) if side else rng.normal(0,1.52)
        extent=delta+(.5 if side else .91)*rng.standard_normal()
        # true left thread occupies a separate plunge slot
        center=np.interp(x,[-593,-579,-575,-570,-565,-555,-544,-535,-523,-515],[241,244,246,243,242,240,235,232,229,224])
        split=t.smooth((-x-565)/10)
        radius=np.interp(x,[-582,-563,-557,-548,-541,-533,-524,-516],[1.5,1.2,1.08,1.82,1.55,2.25,2.95,1.3])
        if side:
            center-=21-10*q
            radius*=.39+.13*q
        elif (i%6==2):
            center-=(11.62*split+.27*q)
            delta=.30*delta
            extent=.4*extent
            radius*=1.63
        elif (i%13==6):
            center+=np.interp(x,[-567,-555,-548,-539,-523],[0,6,11,13,22])
            radius*=.34
        else:
            radius*=1.52+.2*q+.52*split
        if not side:
            delta*=1.42
            extent*=1.22
        if side:extent*=.76
        if primary:
            width=radius*(1.31+.21*np.sin(.8*x))
        else:
            center+=delta*(1-q)+(extent*(.96+.86*q))*q+np.sin(x*ky+theta)*(.17+.54*q)
            width=radius*rng.uniform(.061,.41)*(.9+.2*np.sin(1.3*x+theta)+.12*np.sin(.56*x+.4))
        # Turbulence broadens the nappe after each shelf.
        spread=np.interp(x,[-583,-564,-556,-552,-549,-543,-538,-535,-528,-525,-516],[.05,.06,.55,1.55,.32,.76,1.2,.48,1.13,1.79,.73])
        w1=theta*6.1
        qleak=np.sin(1.83*x+w1)*.14+np.sin(.713*x+w1*1.3)*.42+np.sin(2.61*x-.4*w1)*.083
        center+=qleak*(.19+spread)*(.28 if primary else 1.19)
        width*=1+.24*spread+np.sin(.91*x+w1)*.14+.14*np.cos(.67*x+1.2*w1)
        center-=1.36*np.exp(-((x+551)/4.0)**2)
        # Short secondary veils fan towards the viewer-right bank after the first ledge.
        if not side and i%11 in (3,9):
            center+=np.interp(x,[-567,-555,-548,-539,-523],[0,3,5,7,12])
            width*=.34
        if not side and i%9==8:
            center-=np.interp(x,[-567,-555,-548,-539,-523],[0,2,1,7,12])
        y=center+u*width
        z=t.surface(x,y)
        # Spray leaves each lip on a ballistic arc, then strikes the next shelf.
        strength=rng.uniform(.4,1.6) if not primary else .22
        for lip,lip_z,vel,reach in [(-564.,219.1,4.45,12),(-551.5,193.5,4.59,11.8),(-536.7,171.2,4.65,15)]:
            timer=(x-lip)/(vel+strength*.28)
            flight=lip_z-1.2*timer-4.905*timer**2
            z+=np.maximum(flight-z,0)*t.smooth((x-lip)/1.62)*t.smooth((lip+reach-x)/1.88)
        z+=.28+strength*(.66+np.cos(x*.85+theta)*.23+.14*np.sin(y*1.42-x*.43))-.18*u*u
        x+=.19+strength*(.24+.13*np.sin(.36*y+.22*z))
        y+=spread*(.17*np.sin(.95*z+w1)+.116*np.cos(1.84*z+w1))+.053*np.sin(4.22*z+u)
        x+=spread*(.225*np.cos(.624*z-w1)+.093*np.sin(1.76*z+w1+u))
        path=np.stack([x,y,z],axis=-1)
        distance=np.linalg.norm(np.diff(path,axis=0),axis=-1).mean(axis=1)
        velocity=np.interp(x[:-1,0],[-582,-569,-563,-558,-555,-551,-544,-541,-536,-531,-525,-521,-515],[4.7,7,5.5,14,19,7.6,17,20,9,20,29,13,4.7])
        clock=np.cumsum(np.r_[0,distance/velocity])[:,None]
        # Match the clocks on adjoining filaments at each drop, then apply
        # a smaller offset for their independent impact and entrainment histories.
        clock0=np.interp(z,[124,135,150,164,172,181,193,209,218,237,250],[9.8,9.1,8.5,7.34,6.42,5.6,4.37,3.53,2.07,.71,0])
        clock=.86*clock0+.14*clock
        coord=np.stack([u*.43+theta*.17,clock+u*.021+theta*.034,theta*.28+.066*np.sin(x*.38+theta)],axis=-1)
        c=np.array([.699,.926,1.19])[None,None,:]*(1-.3*u*u)[:,:,None]
        c*=rng.uniform(.74,1.18) if not primary else .77
        if side:c*=1.07
        c*=1.22
        if primary:
            c*=.8+.12*np.sin(x*.83+theta)[:,:,None]
        else:
            c*=((.82+.26*np.cos(x*2.3+theta)+.18*np.sin(x*4.12+5*theta))[:,:,None])
        a=t.smooth((x-start)/(14 if primary else 10))*t.smooth((end-x)/4.5)
        a*=1-u*u*.91
        a*=(1.6 if primary else rng.uniform(.45,1.07))
        a*=.88+.18*np.sin(x*1.53+w1)+.15*np.sin(x*.65-w1)
        if side:
            a*=1.13*t.smooth((x+570)/5)*t.smooth((-521-x)/20)
        else:
            a*=.91+.29*np.cos(x*.61+theta*2+u*.78)+.22*np.sin(x*2.26+theta*3.55)
        a*=.6+.39*t.smooth((x+574)/13)
        if not side and i%13==6:
            a*=.37*(.76+.5*np.sin(x*1.3+theta))
        if not side and i%6==2:
            a*=1.57
        if not side and i%11 in (3,9):
            a*=.58*t.smooth((-523-x)/14)
        if not primary:
            a*=1-.47*t.smooth((x+539)/13)
        alpha.append(a)
        vtx.append(path);colors.append(c);times.append(coord)
    p=np.arange(stream_count*nx*ny,dtype=np.int32).reshape(-1,nx,ny)[:,:-1,:-1].ravel()
    f=np.stack([p,p+ny,p+ny+1,p+1],axis=1)
    return (*[np.array(a,dtype='f').reshape(-1,3) for a in [vtx,colors,times]],f,np.array(alpha,dtype='f').ravel())
def filaments(quality):
    # Sparse off-axis throws cut against the dark wet walls. Time in the
    # material follows flight time, independent of the distance from camera.
    rng=np.random.default_rng(35481)
    p=[];col=[];time=[];coverage=[]
    steps=88 if quality=='final' else 51
    # start at lip, width of active channel, lateral wind, reach in seconds
    sources=[(-564,241,219.4,4.4,-.48,2.22,28),
             (-564,221,219.9,1.0,.31,2.25,5),
             (-551.5,238,193.8,5.2,-.41,2.04,27),
             (-551.5,221,194.2,1.1,.14,2.01,5),
             (-536.7,232,171.8,7.1,-.39,2.72,42)]
    for sx,sy,sz,radius,vy,reach,count in sources:
        for i in range(count if quality=='final' else count//2):
            f,u=np.meshgrid(np.linspace(0,1,steps),[-1.,0.,1.],indexing='ij')
            a=rng.uniform(0,2*np.pi)
            edge=rng.choice([-1,1])
            duration=reach*rng.uniform(.79,1.09)
            lateral=rng.uniform(.48,1.4)
            timer=duration*f
            x=sx+rng.uniform(4.78,6.41)*timer+.08*np.sin(a+f*29)
            z=sz-rng.uniform(.86,2.09)*timer-4.905*timer**2
            y=sy+radius*rng.uniform(.31,.97)*edge+timer*(edge*lateral+vy)
            spread=.08+.31*f
            y+=spread*(.53*np.sin(f*18+a)+.17*np.cos(f*47+3*a))
            y+=u*rng.uniform(.074,.28)*(.61+.91*f)
            x+=.047*u+.19*np.sin(f*27-a)*f
            rock=t.surface(x,y)
            paths=np.stack((x,y,z),axis=-1)
            phase=rng.uniform(-2,4)
            adv=np.stack([phase+u*.27,timer+phase*.58+u*.021,np.full_like(u,1.79*phase)],axis=-1)
            density=t.smooth(f*4.4)*t.smooth((1-f)*5.9)*t.smooth((z-rock)/.72)
            density*=.64+.42*np.sin(a+f*41)+.32*np.sin(3*a+f*69)
            density*=rng.uniform(.25,.68)*(1-u*u)
            rgb=np.broadcast_to(np.array([.76,.86,1.02]),paths.shape)
            p.append(paths);col.append(rgb);time.append(adv);coverage.append(density)
    index=np.arange(len(p)*steps*3,dtype=np.int32).reshape(-1,steps,3)[:,:-1,:-1].ravel()
    faces=np.stack([index,index+3,index+4,index+1],axis=1)
    return (*[np.array(a,dtype='f').reshape(-1,3) for a in [p,col,time]],faces,np.array(coverage,dtype='f').ravel())

def turbulence(ob,xyz,time):
    # Two travelling modes per streamline. Each pair of shape keys stores
    # orthogonal components of one wave, evaluated in physical travel time.
    # This keeps topology stable across edit cuts, motion blur and .blend reloads.
    ob.shape_key_add(name='Mean path',from_mix=False)
    x,y,z=xyz.T
    impact=np.interp(z,[120,140,175,185,191,204,217,225,242],[.9,1.33,.83,1.02,.43,.95,.27,.21,.19])
    broad=t.smooth((x+577)/25)
    for mode,(period,gain) in enumerate([(1.47,.39),(.83,.25)]):
        phi=2*np.pi*time[:,1]/period+time[:,2]*(.49+.61*mode)
        amp=gain*impact*(.48+.71*broad)
        path=np.column_stack([.54*amp,amp*(1+.17*np.sin(time[:,0])),.13*amp])
        for trig,weights,label in ((np.sin,np.cos,'I'),(np.cos,lambda phase:-np.sin(phase),'Q')):
            key=ob.shape_key_add(name=f'Turbulence {mode+1} {label}',from_mix=False)
            key.slider_min=-1
            key.data.foreach_set('co',(xyz+path*trig(phi)[:,None]).astype('f').ravel())
            for frame in range(0,1213,3):
                key.value=weights(2*np.pi*frame/(24*period))
                key.keyframe_insert('value',frame=frame)
    action=ob.data.shape_keys.animation_data.action
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for key in fc.keyframe_points:key.interpolation='LINEAR'
def build(quality):
    core=fields(quality)
    fringe=filaments(quality)
    fringe[3][:]+=len(core[0])
    xyz,c,time,f,coverage=[np.concatenate((a,b)) for a,b in zip(core,fringe)]
    ob=mesh('Brekkefossen • double cascade',xyz,f,shader(),c)
    a=ob.data.attributes.new('Advection','FLOAT_VECTOR','POINT')
    a.data.foreach_set('vector',time.ravel())
    ob.data.attributes.new('Coverage','FLOAT','POINT').data.foreach_set('value',coverage)
    ob.visible_shadow=False
    turbulence(ob,xyz,time)
    vtx=[];opacity=[];faces=[]
    n=17
    for i,(x,y,z,w,h) in enumerate([(-562,241,218,7,7),(-550,237,194,10,8),(-538,233,173,13,10),(-529,231,165,13,12),(-523,228,147,15,19),(-518,227,141,17,14),(-513,224,138,18,14),(-544,224,195,8,9),(-531,218,172,11,10),(-523,217,166,13,11),(-519,219,156,11,13),(-514,215,152,11,14),(-521,241,156,12,15),(-514,244,145,16,16)]):
        u,v=np.meshgrid(np.linspace(-1,1,n),np.linspace(-1,1,n))
        px=x+1.89*u+.82*v*v
        py=y+w*u
        pz=z+h*v+u*2
        vtx.append(np.stack([px,py,pz],axis=-1))
        opacity.append(t.smooth(1-np.sqrt(u*u+v*v))*(.79 if i<3 else .88 if i<7 else .21 if i<12 else .38))
        p=np.arange(n*n,dtype=np.int32).reshape(n,n)[:-1,:-1].ravel()+i*n*n
        faces.append(np.stack([p,p+1,p+n+1,p+n],axis=1))
    mist=mesh('Brekkefossen • spray on ledges',np.array(vtx).reshape(-1,3),np.concatenate(faces),spray_shader())
    mist.visible_shadow=False
    a=mist.data.attributes.new('Advection','FLOAT','POINT')
    a.data.foreach_set('value',np.array(opacity,dtype='f').ravel())
    return [ob,mist]

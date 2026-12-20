from .layout import *
def place_plant(src,xyz,sc,az,tilt=.0):
    o=obj('Riverside  •  '+src.name,src.data)
    o.location=xyz;o.rotation_euler=(tilt,.08*cos(az),az);o.scale=(sc,sc,sc)
    return o
def build():
    rng=np.random.default_rng(1239)
    rnd=rng.uniform
    rlib=rocks()
    # Looser cobble field beyond the numerical flow patch.
    for _ in range(420):
        x=rnd(-16,15)
        y=rnd(12.25,15.6)+.52*cos(x*1.4)
        length=rnd(.33,1.9);cap=rnd(.28,.83)*length+max(0.,y-13)*.35
        k=rlib[rng.integers(13)]
        o=obj('Moraine',k.data);o.matrix_world=place(k,x,y,cap,length,rnd(-.63,.65),rnd(0,2*pi))
    for _ in range(34):
        x,y=rnd(-9,8),rnd(5.72,11.2)
        if abs(x)<2.3 and y<8:continue
        length=rnd(.42,1.83);cap=rnd(.06,.34)*length
        k=rlib[rng.integers(13)]
        o=obj('Outcrop',k.data);o.matrix_world=place(k,x,y,cap,length,rnd(-.63,.65),rnd(0,2*pi))
    n=Material('Foreshore thicket')
    moss=n.ph('grass_ground',n.vec('SCALE',n.pos,.24),'BOX')
    n.bs('Base Color',n.mix(.66,moss,(.17,.28,.085),'MULTIPLY'))
    def bank_z(x,y):
        return (y-12.5)*.68+.15*np.sin(x*1.3)+.15*np.cos(x*3.26+y)
    y,x=np.mgrid[11.5:29:110j,-23:23:296j]
    V=np.stack((x,y,bank_z(x,y)),axis=2).reshape(-1,3)
    obj('Opposite shore',mesh('Shore',V,grid(x.shape[1],x.shape[0]),n.finish()))
    bushes=library('tree_small_02','02_LOD1')
    for i in range(39):
        x,y=rnd(-16,14),rnd(14.4,23.)
        place_plant(bushes[0],(x,y,bank_z(x,y)-.21),rnd(.67,1.65),rnd(0,2*pi),rnd(-.32,.31))
    fern=library('fern_02');gr=library('grass_medium_01','LOD0')
    for i in range(750):
        x,y=rnd(-17,17),rnd(13.55,15.7);p=fern if rng.random()<.65 else gr[:6]
        place_plant(p[rng.integers(len(p))],(x,y,bank_z(x,y)-.02),rnd(1.9,4.1),rnd(0,2*pi))
    fill=np.random.default_rng(65)
    for j in range(110):
        x,y=fill.uniform(-13,13),fill.uniform(12.7,13.72)
        if np.sin(2.2*x+y)<-.37:continue
        k=fern[fill.integers(len(fern))]
        place_plant(k,(x,y,fill.uniform(.11,.43)+max(0,y-13)*.27),fill.uniform(.6,1.82),fill.uniform(-pi,pi))
    # foreground, near the lens
    leaves=library('tree_small_02','LOD0');leaves=[a for a in leaves if 'leaves_' in a.name]
    animated=[]
    for side,pt in [(1,(-.81,-2.65,.39)),(1,(-1.17,-2.61,.34)),(1,(-1.40,-2.48,.34))]:
        for i in range(32):
            p=gr[3:8] if rng.random()<.74 else fern
            xyz=Vector(pt)+Vector((rnd(-.18,.22),rnd(-.2,.25),rnd(-.21,.01)))
            o=place_plant(p[rng.integers(len(p))],xyz,rnd(1.04,1.69),rnd(0,2*pi),rnd(-.33,.42))
            animated.append((o,o.rotation_euler.copy(),xyz))
    for j in range(9):
        pt=(rnd(-.60,-.33),rnd(-2.68,-2.39),rnd(.47,.65))
        o=place_plant(leaves[rng.integers(len(leaves))],pt,rnd(.8,1.8),rnd(0,2*pi),rnd(-.6,.32))
        animated.append((o,o.rotation_euler.copy(),Vector(pt)))
    def tick(f):
        for o,r,xyz in animated:
            sway=.04*sin(.085*f+5*xyz.x)+.022*cos(.135*f+8*xyz.y)
            o.rotation_euler=(r.x+sway,r.y+sway*.83,r.z)
            o.location.x=xyz.x+sway*.47
    return tick
def make_extension(mat):
    y,x=np.mgrid[4.70:14.8:367j,-17:17:1034j]
    xy=np.stack((x,y,np.zeros_like(y)),axis=2).astype('f').reshape(-1,3)
    m=mesh('Deep channel',xy,grid(x.shape[1],x.shape[0]),mat)
    o=obj('Deep channel',m);o.visible_shadow=False
    attr(m,'current',np.tile(np.array([1.45,.06,0.],dtype='f'),(x.size,1)),'FLOAT_VECTOR')
    attr(m,'metres',np.full(x.size,.57,'f'))
    x=x.astype('f');y=y.astype('f')
    # Multiple narrow bands of ripples with distinct headings, phase speeds
    # and irregular bathymetric refraction on the far side of the seam.
    rng=np.random.default_rng(805)
    def tick(f):
        t=f/24.
        base=-.009*x-.005
        u=x-t*1.57
        U=u+.21*np.sin(1.9*y+.6*x-t*1.3)+.13*np.cos(x*1.33-y*2.4-1.51*t)
        Y=y+.082*np.cos(3.16*u+1.2*y+t)+.10*np.sin(2.8*y-3.51*x+t*1.67)
        w=base+.020*np.sin(3.32*U+2.91*Y)+.017*np.sin(6.52*U-2.6*Y+1.39*t)+.015*np.cos(4.39*Y+1.7*u+1.86*t)
        w+=.0084*np.sin(12.2*U-9.7*Y+5*t)+.009*np.cos(U*8.19+Y*15.22-2.07*t)+.004*np.sin(24*U-15*Y-7*t)*np.cos(6*x+13*Y+4.29*t)
        w+=.0049*np.sin(11.4*U+17*Y-6.12*t)*np.sin(21*U-12.6*Y+3.27*t)
        xy[:,2]=(w-.17*np.clip((5.43-y)*1.68,0,1)).ravel()
        m.vertices.foreach_set('co',xy.ravel());m.update()
        attr(m,'air',(.045+.14*np.sin(u*2+y)*np.sin(4*y+.9*x)+.12*np.cos(8*u-5*y)).ravel())
    return tick

def droplets():
    n=Material('Backlit droplets',(.73,.80,.78),.187)
    n.bs('IOR',1.34);n.bs('Transmission Weight',.55)
    n.bs('Emission Color',(.12,.16,.20));n.bs('Emission Strength',.23)
    edge=n.N('LayerWeight').outputs['Facing']
    fade=n.range(edge,.08,.95,.22,.5)
    trans=n.N('BsdfTransparent');n.set(trans,0,(.963,.984,.994))
    n.set(n.out,'Surface',n.shader(fade,n.b.outputs[0],trans.outputs[0]))
    mat=n.finish()
    mat.cycles.emission_sampling='NONE'
    # Sub-pixel droplets and patches of aerated water use round silhouettes at
    # 4K. Larger patches have a second level of subdivision. Stretch along the
    # particle velocity with an area compensation so foam never turns into snow.
    import bmesh
    def sphere(divisions):
        b=bmesh.new()
        bmesh.ops.create_icosphere(b,subdivisions=divisions,radius=1)
        b.verts.ensure_lookup_table();b.verts.index_update()
        pts=np.array([tuple(q.co) for q in b.verts],'f')
        faces=np.array([[r.index for r in q.verts] for q in b.faces],'i')
        b.free()
        return pts,faces
    levels=[sphere(i) for i in [1,2]]
    o=None
    def tick(f):
        nonlocal o
        p=np.fromfile(W/f'spray/{f:04d}.raw','f').reshape(-1,9)
        rolling=np.fromfile(W/f'rollers/{f:04d}.raw','f').reshape(-1,9)
        p=np.concatenate([p,rolling])
        u=(f-529)/131
        cx=.03+1.31*u
        # Frustum plus a margin for the aperture, shutter and cut-frame handles.
        cy=-3.66+.15*u
        mid=cx+(.05-.35*u)*(p[:,1]-cy)
        vis=(np.abs(p[:,0]-mid)<.714*(p[:,1]-cy)+.31)
        p=p[(p[:,0]>-5)&(p[:,0]<4.8)&(p[:,1]>-2.81)&vis&(p[:,7]>.00082)]
        foam=p[:,8]<.5
        radii=p[:,7]*np.clip(p[:,6]*12,0,1)
        drift=p[:,0]-1.49*(f-529)/24
        wake=.68+.16*np.sin(drift*5.55+p[:,1]*4.3)+.16*np.cos(10.6*drift-p[:,1]*3.2+f*.09)
        radii*=1.-(1.-wake)*np.clip(p[:,1]-.47,0.,1.)
        radii*=np.where(foam,.381,np.where(p[:,8]>1.5,.849,.678))
        dirs=p[:,3:6]
        speed=np.maximum(1e-4,np.linalg.norm(dirs,axis=1))
        unit=dirs/speed[:,None]
        verts=[];faces=[];velo=[];offset=0
        # Diameter in screen pixels; true transfer of fluid velocity during exposure.
        high=radii>np.maximum(.00168,.000761*(p[:,1]-cy))
        p[foam,2]-=.00121
        for idx,(edges,tris) in enumerate(levels):
            k=high==(idx==1)
            r=radii[k]
            pos=edges[None,:,:]*r[:,None,None]
            lengths=unit[k]@edges.T
            # Trail off gently at the ends of each particle.
            pos+=lengths[:,:,None]*dirs[k,None,:]*np.where(foam[k],.00041,.00035)[:,None,None]
            velo.append((dirs[k]*np.where(foam[k],.57,.774)[:,None]/24.).astype('f').repeat(len(edges),axis=0))
            pos[foam[k],:,2]*=.76
            verts.append((p[k,:3,None].transpose(0,2,1)+pos).reshape(-1,3))
            faces.append((tris[None,:,:]+np.arange(len(pos),dtype='i')[:,None,None]*len(edges)+offset).reshape(-1,3))
            offset+=len(verts[-1])
        v=np.concatenate(verts)
        m=mesh('Mist above water',v,np.concatenate(faces),mat)
        if o:
            prev=o.data;o.data=m;bpy.data.meshes.remove(prev)
        else:
            o=obj('Splash',m);o.visible_shadow=False
        if bpy.context.scene.render.use_motion_blur:
            o.cycles.use_deform_motion=True
            origin=o.shape_key_add(name='Air')
            end=o.shape_key_add(name='Velocity')
            end.slider_min=-1
            end.data.foreach_set('co',(v+np.concatenate(velo)).ravel())
            end.value=-1;end.keyframe_insert('value',frame=f-1)
            end.value=1;end.keyframe_insert('value',frame=f+1)
            bpy.context.scene.frame_set(f)
    return tick

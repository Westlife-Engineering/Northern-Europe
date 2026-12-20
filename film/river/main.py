"""Film insert: Flåmselvi — the seam of the current."""
import argparse,sys,os,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from film.river.layout import *
from film.flam import common as c
from film.river import banks

def env(s):
    n=Nodes(s.world);g=n.g;bg=g.nodes['Background']
    # A procedural alpine skyline and broken cloud cover for the reflected light field.
    xyz=n.N('TexCoord').outputs['Normal']
    v=n.vec('SCALE',xyz,-1)
    x,y,z=n.xyz(v)
    at=n.noise(v,2.5,6,.55,.23)
    grade=n.op('ADD',z,n.op('MULTIPLY',at,-.31))
    line=n.range(grade,.145,.16)
    up=n.noise(v,2.8,4,.64)
    sky=n.ramp(up,[(.19,(.38,.71,1.03)),(.47,(1.,1.22,1.44)),(.56,(1.93,2.1,2.31)),(.79,(3.8,3.3,3.05))])
    bush=n.noise(v,24,3,.62,.83)
    forest=n.ramp(bush,[(.24,(.007,.015,.014)),(.48,(.027,.051,.030)),(.56,(.054,.072,.038)),(.79,(.19,.21,.15))])
    n.set(bg,0,n.mix(line,forest,sky));n.set(bg,1,.84)
    n.layout()
    sun((-.48,.77,.74),4.15,.094,(1.,.935,.792))

def material_water():
    n=Material('Meltwater  •  aeration and surface tension')
    foam=n.get('air');speed=n.get('current','Vector');depth=n.get('metres')
    phase=n.N('Value')
    phase.label='Transport phase A'
    p=n.N('Value')
    p.label='Transport phase B'
    fade=n.N('Value');fade.label='Swell'
    pos=n.pos
    def uv(t):
        return n.vec('SUBTRACT',pos,n.vec('SCALE',speed,t.outputs[0]))
    u=uv(phase);v=uv(p)
    def field(freq,d=2,r=.55):
        a=n.noise(u,freq,d,r,.17);b=n.noise(v,freq,d,r,.17)
        return n.mix(fade.outputs[0],a,b)
    # The aerated layer folds across the wave front. The film thins into
    # open transparent windows, stretched by velocity shear over the rock.
    clump=field(21.,3,.612); bead=field(155.,2,.61)
    film=field(54.,3,.68)
    folds=field(9.7,3,.585)
    live=n.range(foam,.27,.617)
    erosion=n.mix(.288,n.mix(.346,clump,folds),film)
    torn=n.range(erosion,.386,.525,.893,.0)
    cut=n.op('MULTIPLY',torn,live)
    wash=n.op('ADD',foam,n.op('MULTIPLY_ADD',clump,.653,-.314))
    wash=n.op('ADD',wash,n.op('MULTIPLY_ADD',film,.579,-.284))
    wash=n.op('ADD',wash,n.op('MULTIPLY_ADD',bead,.411,-.204))
    wash=n.op('SUBTRACT',wash,n.op('MULTIPLY',cut,.421))
    pores=n.op('ADD',n.range(bead,.396,.561,.167,0.),n.op('MULTIPLY',cut,.53))
    white=n.op('MULTIPLY',n.range(wash,.418,.695),n.op('SUBTRACT',1.,pores))
    diffuse=n.range(wash,.04,.678)
    clean=n.mix(n.range(depth,.04,.67),(.37,.689,.653),(.071,.316,.332))
    n.bs('Base Color',n.mix(diffuse,clean,(.654,.848,.799)))
    n.bs('Roughness',n.range(foam,.06,.48,.032,.103))
    n.bs('Transmission Weight',n.range(wash,.17,.73,1.,.511));n.bs('IOR',1.334)
    bump=n.bump(clump,n.range(foam,.183,.684,.29,.729),.012)
    bump=n.bump(film,n.range(foam,.148,.572,.14,.74),.0065,bump)
    bump=n.bump(bead,n.range(wash,.13,.48,.12,.58),.00194,bump)
    n.bs('Normal',bump)
    h=n.N('BsdfDiffuse');n.set(h,'Color',n.mix(n.range(film,.326,.63),(.369,.551,.573),(.94,.99,.97)));n.set(h,'Normal',bump)
    n.set(n.out,'Surface',n.shader(white,n.b.outputs[0],h.outputs[0]))
    return n.finish(),(phase,p,fade)
def wet(src):
    m=src.material_slots[0].material
    if m.get('moisture'):return
    m['moisture']=True
    n=Nodes(m)
    p=next(i for i in n.g.nodes if i.type=='BSDF_PRINCIPLED')
    base=p.inputs['Base Color'].links[0].from_socket
    pos=n.N('NewGeometry').outputs['Position'];z=n.xyz(pos)[2]
    noise=n.noise(pos,8,5,.66,.32)
    slope=n.op('MULTIPLY_ADD',n.xyz(pos)[0],.012,z)
    zone=n.op('MULTIPLY_ADD',noise,-.22,slope)
    wet=n.range(zone,.049,.146,1.,.0)
    rough=n.noise(pos,50,5,.73,.18)
    grain=n.noise(pos,160,2,.62)
    patch=n.op('ADD',n.op('MULTIPLY',noise,.77),n.op('MULTIPLY',rough,.23))
    color=n.mix(n.range(patch,.606,.71),base,(.115,.142,.035))
    fine=n.range(grain,.23,.78,.71,1.29)
    n.set(p,'Base Color',n.mix(1.,n.mix(wet,color,(.28,.31,.31),'MULTIPLY'),fine,'MULTIPLY'))
    norm=p.inputs['Normal'].links[0].from_socket
    n.set(p,'Normal',n.bump(grain,.34,.0019,norm))
    n.set(p,'Roughness',n.mix(wet,n.mix(.5,noise,.87),n.range(noise,.2,.8,.165,.34)))
    n.set(p,'Coat Weight',n.op('MULTIPLY',wet,.29))
    n.set(p,'Coat Roughness',.165)
    n.layout()
def bank():
    rocks_lib=rocks()
    for r in rocks_lib:wet(r)
    for i,*spec in arrangement():
        src=rocks_lib[i];o=obj('Wet basalt  •  Flåmselvi',src.data);o.matrix_world=place(src,*spec)
    n=Material('Fluvial gravel')
    uv=n.vec('SCALE',n.pos,.47)
    n.bs('Base Color',n.mix(1,n.ph('river_small_rocks',uv),(.65,.79,.76),'MULTIPLY'))
    n.bs('Normal',n.bump(n.ph('river_small_rocks',uv),.65,.047))
    y,x=np.mgrid[:NY:3,:NX:3]
    x=(x-NX/2)*DX;y=(y-NY/2)*DX
    V=np.stack((x,y,bed(x,y)),axis=-1)
    obj('Glacial gravel',mesh('River bed',V.reshape(-1,3),grid(x.shape[1],x.shape[0]),n.finish()))
    rng=np.random.default_rng(571)
    for j in range(580):
        a,b=rng.uniform([-5,-2.7],[4,4])
        w=rng.uniform(.055,.32)
        src=rocks_lib[int(rng.integers(0,13))]
        tx=place(src,a,b,bed(a,b)+w*rng.uniform(.22,.48),w,rng.uniform(-.48,.48),rng.uniform(-pi,pi))
        o=obj('Pebble',src.data);o.matrix_world=tx

def build_water(preview):
    step=2 if preview else 1
    y,x=np.mgrid[0:NY:step,0:NX:step]
    V=np.column_stack(((x.ravel()-NX/2)*DX,(y.ravel()-NY/2)*DX,np.zeros(x.size))).astype('f')
    mat,values=material_water()
    m=mesh('Flowing sheet',V,grid(x.shape[1],x.shape[0]),mat)
    o=obj('River  •  24 fps',m);o.visible_shadow=False
    blur=os.getenv("FLOW_SHUTTER","1")=="1"
    if blur:
        c.S.render.use_motion_blur=True
        c.S.render.motion_blur_shutter=.312
        o.cycles.use_deform_motion=True
        base_key=o.shape_key_add(name='Current')
        after=o.shape_key_add(name='Advection')
        after.slider_min=-1
    downstream=banks.make_extension(mat)
    def animate(f):
        downstream(f)
        raw=np.fromfile(W/f'skin/{f:04d}.raw','e').reshape(NY,NX,6)[::step,::step,:].astype('f').reshape(-1,6)
        # Resolve a few millimetres of rippling above the mean water sheet.
        # The underlying field has travelled with the fluid since preroll.
        cap=np.clip((raw[:,1]-.234)*2.72,0.,1.)*np.clip(raw[:,4]*54.,0.,1.)
        V[:,2]=raw[:,0]+cap*np.clip(raw[:,5],-1.65,1.65)*.0059
        m.vertices.foreach_set('co',V.ravel())
        if blur:
            base_key.data.foreach_set('co',V.ravel())
            # Local material acceleration approximated by the tangent to the
            # streamline. Reduce displacement at crests where turbulence dominates.
            dz,dx=np.gradient(raw[:,0].reshape(y.shape),step*DX)
            a=np.minimum(1,np.maximum(0,raw[:,4]*8))
            vel=raw[:,2:4]
            out=V.copy()
            out[:,:2]+=vel*(.72/24*a)[:,None]
            vert=dx.ravel()*vel[:,0]+dz.ravel()*vel[:,1]
            out[:,2]+=np.clip(vert,-.64,.76)*(.66/24)*a
            after.data.foreach_set('co',out.ravel())
            m.shape_keys.animation_data_clear()
            after.value=-1;after.keyframe_insert('value',frame=f-1)
            after.value=1;after.keyframe_insert('value',frame=f+1)
            c.S.frame_set(f)
        drift=V[:,0]-(f-529)*1.49/24
        aft=np.clip(V[:,1]-.47,0,1)
        shifts=(.08+.12*np.sin(drift*5.55+V[:,1]*4.3)+.12*np.cos(10.6*drift-V[:,1]*3.2+f*.09)) * aft
        entrained=raw[:,1]-shifts+np.clip(raw[:,5],-1,1)*.032
        # Preserve headroom and texture at the crests.
        entrained-=np.maximum(entrained-.64,0.)*.43
        attr(m,'air',entrained);attr(m,'metres',raw[:,4])
        attr(m,'current',np.column_stack([raw[:,2:4],np.zeros(len(raw),'f')]),'FLOAT_VECTOR')
        m.update()
        period=.38;t=((f-529)/24/period)%1
        for node,v in zip(values,[(t-.5)*period,((t+.5)%1-.5)*period,.5+.5*cos(2*pi*t)]):
            node.outputs[0].default_value=v
    return animate

def shoot(cam,f):
    u=(f-529)/131
    smooth=u*u*(3-2*u)
    pos=(.03+u*1.31,-3.66+u*.15,1.13-u*.11)
    target=(.16-u*.11,-.38+u*.74,.018+smooth*.117)
    aim(cam,pos,target,34,(-.33,-.42+smooth*.38,.16),3.7)
def args():
    p=argparse.ArgumentParser()
    for name,default in zip(['start','end','step','width','samples'],[529,660,1,960,5]):
        p.add_argument('--'+name,type=int,default=default)
    p.add_argument('--out',default='work/river/test');p.add_argument('--save',action='store_true')
    return p.parse_args(sys.argv[sys.argv.index('--')+1:])
def main():
    a=args()
    for o in list(bpy.context.scene.objects):bpy.data.objects.remove(o,do_unlink=True)
    base(a.samples,a.width,.14);s=c.S;s.cycles.max_bounces=4
    s.cycles.use_light_tree=False
    s.cycles.denoising_use_gpu=True
    cam=camera();env(s);bank()
    tick=build_water(a.width<800)
    land=banks.build();spray=banks.droplets()
    for f in range(a.start,a.end+1,a.step):
        s.frame_set(f);shoot(cam,f);tick(f);land(f);spray(f)
        if a.save and f==a.start:
            bpy.ops.wm.save_as_mainfile(filepath=str(W/'Flamselvi.blend'),compress=True,relative_remap=True)
        save_frame(a.out,f)
if __name__=='__main__':main()

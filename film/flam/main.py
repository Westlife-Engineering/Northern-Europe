"""Lunden — Cycles shots. The references use an east,north,up coordinate system."""
import os,sys,time,argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from film.flam.common import *
from film.flam import common as c, dwellings,ground,light,groves,street,meadows
from film import valley
from film.flam import walk
foot=os.getenv("WALK")

# Survey-only camera positions. The source panoramas snap to the nearest
# photographed point and therefore are bearing references, not lens plates.
sites={
    'approach':(1,66.59,586.1,144.1,81.),'barn':(1,92.8,536.5,73.,100.),
    'siding':(1,108.16,488.9,51.,100.),'playground':(0,96.68,256.72,218.,110.),
    'westside':(1,88.,546.74,115.,51.),'croft':(1,106.5,466.5,42.,51.),
    'eave':(0,103.82,217.,337.,85.),'westover':(2,231.5,-42.92,250.,81.),
    'farm':(2,210.,26.,242.,28.),'bridge':(2,245.51,-31.64,237.,73.5),
}
survey=sites.get(os.getenv('FLAM_SITE'))
def shot(f):
    if survey:return survey[0]
    return 0 if f<=int(os.getenv("WALK_LAST","872" if foot else "852")) else 1 if f<=996 else 2
def ss(t,a=0.,b=1.):
    t=min(1.,max(0.,(t-a)/(b-a)))
    return t*t*(3.-2.*t)
def lens(f):
    if survey:
        k,x,y,az,fov=survey
        z=valley.height(x,y)+1.98
        if os.getenv('FLAM_SITE')=='westover':z=13.5+2.28
        a=math.radians(az+1.65)
        return (x,y,z),(x+100*sin(a),y+100*cos(a),z-5.24),18./math.tan(math.radians(fov*.5))
    if foot and 661<=f<=int(os.getenv("WALK_LAST","872" if foot else "852")):return walk.take(f)
    if os.getenv("FLOWERS") and 661<=f<=852:return walk.intro(f)
    if f<661:return ((141.05,233.46,14.86),(-568,233.,100.8),41.)
    if f<=int(os.getenv("WALK_LAST","872" if foot else "852")):
        u=(f-661)/191;t=ss(u)
        lift=ss(u,.021,.891)
        pace=u*.245+t*.755-.023*ss(f,661,696)*(1.-ss(f,702,811))
        x=130.7-pace*3.76; y=224.68+pace*6.52
        z=valley.height(x,y)+.485+1.16*ss(u,.026,.62)
        pos=(x,y,z)
        target=(84.5,233.28-3.39*t,7.46+16.35*lift-.965*(1.-ss(f,677,722)))
        return pos,target,32.
    if f<=996:
        u=(f-853)/143
        x=82.594+u*.457;y=842.+u*.17;h=40.47+u*.042
        return (x,y,h),(x+350*(.1111-.017*ss(u)),y-350,h+350*(.0198-.0092*ss(u))),62.
    u=(f-997)/203;t=1.-(1.-u)**2
    x=11.55-t*4.7;y=115.22-t*1.54
    return (x,y,valley.height(x,y)+1.62),(168.-40.*t,-370.,66.+39.*ss(u,0,.81)),22.
def coverage(f):
    # Never cull / change LOD with the advancing frame or render node.
    k=shot(f)
    if foot and k==0:return walk.coverage()
    pos,at,ln=lens([757,924,1095][k])
    return pos,(pos[0],pos[1],at[0]-pos[0],at[1]-pos[1],2*math.degrees(math.atan(18/ln))+17)
def parse():
    p=argparse.ArgumentParser()
    for n,x in zip(['start','end','step','width','samples'],[661,852,1,960,5]):
        p.add_argument('--'+n,default=x,type=int)
    p.add_argument('--quality',choices=['preview','final'],default=None)
    p.add_argument('--out',default='work/flam/test')
    p.add_argument('--save',action='store_true')
    p.add_argument('--frames',default=None)
    return p.parse_args(sys.argv[sys.argv.index('--')+1:])
def main():
    a=parse()
    for o in list(c.S.objects):bpy.data.objects.remove(o,do_unlink=True)
    base(a.samples,a.width,.225)
    s=c.S;s.cycles.use_light_tree=False
    s.cycles.denoising_use_gpu=os.getenv("FLAM_OIDN","1")=="1"
    q=a.quality or ('final' if a.width>=1920 else 'preview')
    frames=list(map(int,a.frames.split(','))) if a.frames else list(range(a.start,a.end+1,a.step))
    cam=camera()
    cam.data.clip_start=.23
    light_at=light.create(s,frames[0])
    t=time.time()
    pos,view=coverage(frames[0])
    k=shot(frames[0])
    if k==0 and not survey:
        s.cycles.min_transparent_bounces=8
        # Fields near the lens travel several screen pixels per frame. Sample
        # the rigid camera path at actual shutter times, including rack focus.
        s.render.use_motion_blur=foot!="study"
        s.render.motion_blur_shutter=.412 if foot else .329
        for f in range(661,873):
            aim(cam,*lens(f))
            for name in ('location','rotation_euler'):cam.keyframe_insert(data_path=name,frame=f)
        if min(frames)<661:
            aim(cam,*lens(650))
            for name in ('location','rotation_euler'):cam.keyframe_insert(data_path=name,frame=650)
    def tree_mask(x,y,z):
        return ((z<62)&(y>782)&(np.hypot(x-83,y-842)<51)) if k==1 else False
    valley.build(q,mask=ground.floodplain,tree_mask=tree_mask,view=view)
    ground.make(pos)
    print('Valley ready',time.time()-t,flush=True)
    dwellings.district(pos)
    street.build(k)
    from film.flam import motoring
    car=motoring.build(k)
    wind_at=groves.build(view,shot(frames[0]))
    if k==1:
        from film.flam import railway,orchard
        canopy=orchard.slopes()
        if survey:
            railway.way()
            animate=lambda f:None
        else:animate=railway.build(blur=q=='final')
    else:animate=meadows.build(k,view,q)
    if k>0:
        from film.flam import channel,orchard
        rows=orchard.verge(k,view)
        flow=channel.build(k,pos)
    else:flow=lambda f:None
    print('Houses ready',time.time()-t,flush=True)
    for i,f in enumerate(frames):
        s.frame_set(f);light_at(f);wind_at(f);animate(f);flow(f);car(f)
        if k==1:canopy(f)
        if k>0:rows(f)
        if survey:aim(cam,*lens(f),focus=14.,fstop=12.)
        elif os.getenv("FLOWERS") and k==0:aim(cam,*lens(f),focus=1./((1.-ss(f,685,730))/1.833+ss(f,685,730)/6.4),fstop=3.83)
        elif foot and k==0:aim(cam,*lens(f),focus=14.+11*ss(f,714,820),fstop=6.25)
        elif 661<=f<=int(os.getenv("WALK_LAST","872" if foot else "852")):
            rack=ss(f,674,738)
            focus=1./((1-rack)/1.832+rack/58.)
            aim(cam,*lens(f),focus=focus,fstop=3.9+2.75*rack)
        elif k==1:aim(cam,*lens(f),focus=295.,fstop=3.17)
        else:aim(cam,*lens(f),focus=32.,fstop=6.8)
        if a.save and i==0:
            bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'work/flam'/('Lunden%d.blend'%shot(f))),compress=True,relative_remap=True)
        save_frame(a.out,f)
if __name__=='__main__':main()

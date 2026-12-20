"""Rebuild and package a single frame for interactive inspection in Blender.
Usage from the checkout: blender -b --factory-startup --disable-autoexec
    --python-exit-code 5 -t 3 -P film/finish/setpiece.py -- 415 work/gallery
A fixed instant, with all image resources embedded. No auto-run script.
"""
import bpy
from pathlib import Path
import os,sys,argparse,importlib.util,json
from types import SimpleNamespace
root=Path.cwd()
p=argparse.ArgumentParser()
p.add_argument('frame',type=int)
p.add_argument('folder',type=Path)
p.add_argument('--walk',default='walk23')
p.add_argument('--check',action='store_true')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
f=args.frame
assert 1<=f<=1200
folder=args.folder.resolve()
assert root in folder.parents
folder.mkdir(exist_ok=True,parents=True)
label,src,samples=next((label,src,n) for last,label,src,n in [
    (528,'Fossli','master06',28),(660,'Flamselvi','rill7',30),(720,'Meadow','walk21',36),
    (872,'Lunden',args.walk,34),(996,'Flamsbana','rail10',36),(1200,'Haugen','brook16',34)] if f<=last)
out=folder/f'{f:04d}-{label}.blend'
def survey():
    s=bpy.context.scene
    assert s.camera and s.frame_current==f
    assert s.render.engine=='CYCLES' and s.render.resolution_x==3840 and s.render.resolution_y==2160
    lost=[str(im.filepath) for im in bpy.data.images if im.users and im.source=='FILE' and not im.packed_file]
    if lost:raise ValueError(lost)
    assert not [db.name for db in bpy.data.libraries if db.users],[(db.name,db.users) for db in bpy.data.libraries]
    return dict(frame=f,source=src,objects=len(s.objects),vertices=sum(len(m.vertices) for m in bpy.data.meshes if m.users),
              images=sum(bool(i.packed_file) for i in bpy.data.images),materials=sum(1 for m in bpy.data.materials if m.users),
              lens=s.camera.data.lens,samples=s.cycles.samples)
def package():
    s=bpy.context.scene
    s.name='%04d   %s'%(f,label)
    s['About']='Impressions of Norway. Fixed set at F%04d. Build motion from project sources (%s).'%(f,src)
    s.frame_end=max(s.frame_end,f)
    s.frame_start=f;s.frame_end=f
    s.render.filepath='//proof/%04d.png'%f
    s.cycles.device='CPU'
    s.cycles.denoising_use_gpu=False
    s.render.use_persistent_data=False
    s.render.threads_mode='FIXED';s.render.threads=3
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                a=area.spaces.active
                a.clip_end=25000.
                a.overlay.show_overlays=False
                a.shading.type='SOLID'
                a.shading.light='STUDIO'
                a.region_3d.view_perspective='CAMERA'
                a.region_3d.view_camera_zoom=4.
    bpy.context.preferences.filepaths.save_version=0
    bpy.data.orphans_purge(do_local_ids=True,do_linked_ids=True,do_recursive=True)
    linked=[el for el in bpy.data.user_map() if el.library]
    if linked: raise ValueError("Linked IDs",linked[:8])
    for lib in list(bpy.data.libraries):bpy.data.libraries.remove(lib)
    bpy.ops.file.pack_all()
    info=survey()
    print('BEFORE',info,flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)
    out.with_suffix('.json').write_text(json.dumps(info,indent=2)+'\n')
    print('PACKED',out.name,out.stat().st_size,flush=True)
if args.check:
    bpy.ops.wm.open_mainfile(filepath=str(out),load_ui=False,use_scripts=False)
    data=survey()
    expected=json.loads(out.with_suffix('.json').read_text())
    print('REOPEN',data,flush=True)
    for key in ('frame','source','objects','vertices','lens','samples'):assert data[key]==expected[key],key
    print('VERIFIED',out.name,flush=True)
elif f<=528:
    os.chdir(root/'work/foss/archive'/src)
    sys.path[:0]=[str(Path.cwd()/'film/foss'),str(Path.cwd()/'film')]
    import scene
    import importlib.util as util
    def patch(folder,name):
        where=root/'work'/folder
        sys.path.insert(0,str(where))
        os.environ[folder.upper()+'_HOME']=str(where)
        spec=util.spec_from_file_location('overlay_'+folder,where/(name+'.py'))
        mod=util.module_from_spec(spec)
        sys.modules[spec.name]=mod
        spec.loader.exec_module(mod)
        return mod
    if 128<=f<=174 or 349<=f<=520:
        import falls.flow as flow
        patch('chute',os.getenv('CHUTE','v4')).attach(flow)
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
    if f<=174 and os.getenv('FELL'):
        ridge=patch('fell',os.environ['FELL'])
        ridge.configure(scene)
    scene.build(s,SimpleNamespace(start=f,end=f,frames=[f],width=3840,lod=1,samples=samples,lite=False,survey=False,shutter=.245))
    if f<=263 or 349<=f<=508:
        patch('seam','v6').attach(scene)
    if f<=174 and os.getenv('FELL'):
        ridge.attach(scene)
    scene.update(s,f)
    package()
else:
    for k in ['WALK','FLOWERS','RIFFLE','FLAM_SKY','FLAM_SITE','WALK_LAST']:os.environ.pop(k,None)
    if 661<=f<=720:os.environ['FLOWERS']='1'
    if 721<=f<=872:os.environ.update(WALK='A',FLAM_SKY='5')
    if f>=997:os.environ['RIFFLE']='2'
    path=root/'work/takes'/src/'film'/('river' if f<=660 else 'flam')/'main.py'
    spec=importlib.util.spec_from_file_location('norway_scene',path)
    job=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(job)
    sys.argv=['blender','--','--start',str(f),'--end',str(f),'--width','3840','--samples',str(samples)]
    job.save_frame=lambda *p:package()
    job.main()

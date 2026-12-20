"""Offline local exhibition. Only stills from the finished print enter dist."""
from pathlib import Path
import shutil,os,sys,json,argparse
import cv2
cv2.setNumThreads(1)
p=argparse.ArgumentParser()
p.add_argument('out',type=Path)
p.add_argument('--test',action='store_true')
p.add_argument('--screen',action='store_true')
a=p.parse_args()
root=Path.cwd()
dest=a.out.resolve()
assert root in dest.parents
src=root/'work/review/print-stills'
movie=root/'work/finish/release'
frames=[29,106,132,175,342,388,415,528,577,706,721,742,775,795,869,917,997,1129]
scenes=[29,175,342,415,577,706,821,917,1129]
def link(file,name):
    assert file.is_file(),file
    here=dest/name
    here.parent.mkdir(parents=True,exist_ok=True)
    if not here.exists():os.link(file,here)
    else:assert os.path.samefile(file,here),here
def poster(file,w,name):
    here=dest/'previews'/name
    here.parent.mkdir(exist_ok=True)
    img=cv2.imread(str(file),-1)
    assert img.shape[1]>=w
    pic=cv2.resize(img,(w,w*9//16),interpolation=cv2.INTER_AREA)
    if pic.dtype.itemsize==2:pic=cv2.convertScaleAbs(pic,alpha=1./257.)
    assert cv2.imwrite(str(here),pic,[cv2.IMWRITE_JPEG_QUALITY,95])
dest.mkdir(parents=True,exist_ok=True)
for f in ['NotoSC-300.ttf','EB-regular.ttf','NotoSansCJKsc-Regular.otf','garamond.txt','noto.txt','sans-license.txt']:
    link(root/'refs/type'/f,'type/'+f)
for path in (root/'work/finish/sound7').iterdir():
    if path.is_file():link(path,'audio/'+path.name)
for f in frames:
    name=f'{f:04d}'
    path=src/(name+'.png')
    if a.test and not path.exists():
        path=root/('work/finish/cut3/'+name+'.png')
        if not path.exists():path=src/'0997.png'
    link(path,'frames/'+name+'.png')
    poster(path,608,name+'.jpg')
poster(src/'0917.png',1920,'cover.jpg')
shutil.copyfile('notes/来源与许可.md',dest/'来源与许可.md')
shutil.copyfile('film/finish/theater.html',dest/'index.html')
if a.test:
    link(root/'work/cuts/projection.mp4','Impressions-of-Norway_1080p.mp4')
else:
    for item in ('Norway-Sources.tar.gz','inputs.sha256'):
        link(root/'work/finish/rebuild'/item,'project/'+item)
    shutil.copyfile('film/finish/project.md',dest/'project/说明.md')
    for f in scenes:
        folder={29:'gallery24',175:'gallery24',415:'gallery24',821:'gallery23'}.get(f,'gallery')
        d=root/'work'/folder
        scene,=list(d.glob(f'{f:04d}-*.blend'))
        assert (d/'test'/f'{f:04d}.png').is_file()
        link(scene,'scenes/'+scene.name)
        link(scene.with_suffix('.json'),'scenes/'+scene.stem+'.json')
    for m in ['4K-ProRes.mov','1080p.mp4','4K-HEVC.mp4']:
        v=movie/('Impressions-of-Norway_'+m)
        link(v,v.name)

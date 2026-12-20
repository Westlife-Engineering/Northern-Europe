"""Local verification, no image or video in this sheet is projected onto 3D geometry."""
from PIL import Image, ImageDraw
from . import ROOT,W
from pathlib import Path
import sys
refs={'train':'flam/meadow2/p5.jpg','p5':'flam/houses/p5.jpg','hay':'valley/mnt14.jpg','line':'img/valley-00.jpg','walk':'img/br-04.jpg','overlook':'img/br-01.jpg','reverse':'flam/footpath/0020-1258-Flam-Village_0669.jpg','ledge':'flam/footpath/00-000017-1234-Brekkfossen_4961.jpg'}
D=W/'matches'
def read(f):
    return Image.open(f).convert('RGB')
def paired(a,b,out,w=812,crop=None):
    imgs=[a,b]
    if crop:imgs=[im.crop(crop) for im in imgs]
    if w:
        imgs=[im.resize((w,round(im.height*w/im.width)),Image.Resampling.LANCZOS) for im in imgs]
    sheet=Image.new('RGB',(sum(i.width for i in imgs)+4,max(i.height for i in imgs)+24),(16,22,29))
    draw=ImageDraw.Draw(sheet)
    for i,im in enumerate(imgs):
        x=0 if i==0 else imgs[0].width+4
        draw.text((x+8,5),('Location reference','Blender   /   '+out.stem)[i],fill='#ebedf0')
        sheet.paste(im,(x,24))
    sheet.save(out,quality=95,subsampling=0)
if __name__=='__main__':
    source,name=sys.argv[1:]
    a,b=read(ROOT/'refs'/refs[source]),read(D/(name+'.png'))
    paired(a,b,D/(name+'-pair.jpg'))
    if source=='p5' and a.size==b.size:
        for i,rect in enumerate([(1510,302,2220,1152),(2730,0,3498,675),(885,753,1653,1415)]):
            paired(a,b,D/(name+f'-detail{i}.jpg'),0,rect)
    if source=='train' and a.size==b.size:
        checks=[(500,42,1326,518),(1240,330,1848,960),(2090,330,2700,1050),(1600,1100,2418,1650)]
        for i,rect in enumerate(checks):
            paired(a,b,D/(name+f'-detail{i}.jpg'),0,rect)

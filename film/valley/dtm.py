"""Extract and resample Kartverket terrain from local Mapterhorn XYZ Terrarium tiles.
py312 film/valley/dtm.py list | xargs -n 2 -P 3 ref-web auto
py312 film/valley/dtm.py
"""
import sys
import numpy as np
import cv2
from pathlib import Path
import pyproj
from scipy.ndimage import map_coordinates
ROOT=Path(__file__).resolve().parents[2]
R=ROOT/'refs'/'valley'
W=ROOT/'work'/'valley'
cv2.setNumThreads(1)
ORIGIN=(397300,6747600) # UTM32N
project=pyproj.Transformer.from_crs(25832,3857,always_xy=True)
def xy2tile(x,y,z):
    east,north=project.transform(x+ORIGIN[0],y+ORIGIN[1])
    return (1+east/20037508.342789244)*2**(z-1),(1-north/20037508.342789244)*2**(z-1)
def build(z=15,radius=1536,step=2,name='near',listonly=False):
    c=np.asarray([-radius,-radius,radius,radius])
    a,b=xy2tile(c,np.roll(c,1),z)
    x0,x1=int(a.min()-.005),int(a.max()+.005)
    y0,y1=int(b.min()-.005),int(b.max()+.005)
    chunks=[]
    for y in range(y0,y1+1):
        row=[]
        for x in range(x0,x1+1):
            src=R/f'{z}_{x}_{y}.webp'
            if listonly:
                if not src.exists(): print(f'https://tiles.mapterhorn.com/{z}/{x}/{y}.webp {src}')
                continue
            im=cv2.imread(str(src)).astype(np.float32)
            row.append(im[:,:,2]*256+im[:,:,1]+im[:,:,0]/256-32768)
        if not listonly: chunks.append(np.concatenate(row,axis=1))
    if listonly: return
    h=np.concatenate(chunks,axis=0)
    grid=np.arange(-radius,radius+step,step)
    xx,yy=np.meshgrid(grid,grid)
    u,v=xy2tile(xx,yy,z)
    output=map_coordinates(h,[(v-y0)*512-.5,(u-x0)*512-.5],order=1)
    print(name,output.min(),output.max(),output.shape)
    np.save(W/(name+'-tmp.npy'),output)
    (W/(name+'-tmp.npy')).replace(W/(name+'.npy'))
if __name__=='__main__':
    W.mkdir(exist_ok=True,parents=True)
    for params in [(15,1536,2,'near'),(12,12288,16,'far')]:
        build(*params,listonly='list' in sys.argv)

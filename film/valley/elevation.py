"""Preflight only. Reproject Copernicus GLO-30 to metre-based UTM32N scene files."""
import numpy as np
from pathlib import Path
import rasterio
from scipy.ndimage import map_coordinates
import pyproj
ROOT=Path(__file__).resolve().parents[2]
W=ROOT/'work'/'valley'
NEAR=1536
FAR=12288
STEP=2
FARSTEP=16
def project():
    with rasterio.open(ROOT/'refs'/'dem6') as a,rasterio.open(ROOT/'refs'/'dem60') as b:
        im=np.concatenate([a.read(1),b.read(1)],axis=-1)
    trans=pyproj.Transformer.from_crs(25832,4326,always_xy=True)
    for s,w,name in ((STEP,NEAR,'near'),(FARSTEP,FAR,'far')):
        Y,X=np.mgrid[-w:w+s:s,-w:w+s:s]
        x,y=trans.transform(X+397300,Y+6747600)
        h=map_coordinates(im,[(61-y)*3600,(x-6)*1800], order=3)
        np.save(W/('cop-'+name+'.npy'),h)
        if name=='near':
            from PIL import Image,ImageDraw
            dy,dx=np.gradient(h,s)
            light=(1+.5*dx+.5*dy)/np.sqrt(1+dx**2+dy**2)
            col=np.clip(np.stack([h/950,1-h/1200,.4+h/3000],axis=-1),.2,1)
            rgb=col*(128+65*light[:,:,None])
            o=Image.fromarray(rgb.astype(np.uint8)[::-1])
            draw=ImageDraw.Draw(o)
            for i in range(68,1536,100):
                for j in range(68,1536,100):
                    draw.text((i,j),f'{h[-j-1,i]:.0f}',anchor='mm',fill='yellow')
                draw.text((i,14),str((i-768)*2),anchor='mm',fill='white')
                draw.text((26,i),str((768-i)*2),anchor='mm',fill='white')
            o.save(W/'cop-near.jpg',quality=94)
if __name__=='__main__': project()

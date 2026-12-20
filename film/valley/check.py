import numpy as np,sys
from PIL import Image,ImageDraw
from pathlib import Path
W=Path(__file__).resolve().parents[2]/'work'/'valley'
h=np.load(W/'near.npy')
def show(name,x,y,radius,s):
    d=h[768+y//2-radius//2:769+y//2+radius//2,768+x//2-radius//2:769+x//2+radius//2]
    dy,dx=np.gradient(d,2)
    light=(1+dx+dy)/np.sqrt(1+dx**2+dy**2)
    p=np.clip((d-d.min())/max(1,np.percentile(d,80)-d.min()),0,1)
    col=np.stack([.3+p*.65,.65-p*.12,.26+p*.44],axis=-1)
    rgb=col*(102+69*light[:,:,None])
    rgb[d<18][:,2]=220
    o=Image.fromarray(rgb.astype(np.uint8)[::-1]).resize((radius*s,radius*s))
    draw=ImageDraw.Draw(o)
    dist=round(120/s)
    for u in range(-radius+dist,radius,dist):
        i=(radius+u)*s/2
        for v in range(-radius+dist,radius,dist):
            j=(radius-v)*s/2
            draw.text((i,j),f'{d[(radius+v)//2,(radius+u)//2]:.1f}',anchor='mm',fill='yellow')
        draw.text((i,14),str(x+u),anchor='mm',fill='white')
        draw.text((22,i),str(y-u),anchor='mm',fill='white')
    o.save(W/(name+'.jpg'),quality=93)
show('near',0,0,1500,1)
show('water',-570,240,150,8)
show('river',0,0,500,3)

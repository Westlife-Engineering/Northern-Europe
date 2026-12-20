"""Bilingual closing titles. Vector glyphs laid out on the UHD image plane."""
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import cv2,numpy as np,math
def word(font,text,size,step,x,y,get,opacity=1.,stroke=1):
    face=ImageFont.truetype('refs/type/'+font,size=size*3)
    widths=np.array([face.getlength(c) for c in text])
    w=widths.sum()+(len(text)-1)*step*3
    p=x*3-w*.5
    bound=face.getbbox(text)
    b=y*3-.5*(bound[1]+bound[3])
    for c,l in zip(text,widths):
        get.text((p,b),c,font=face,fill=round(255*opacity),stroke_width=stroke)
        p+=l+step*3
@lru_cache
def masks(width,version):
    # Local title region, bounded in UHD coordinates.
    mask=Image.new('L',(1700*3,490*3))
    get=ImageDraw.Draw(mask)
    cn='NotoSC-300.ttf';latin='EB-regular.ttf'
    x,y,scale=((.293,.21,1.031),(.5,.538,1.1),(.743,.348,.92),(.294,.209,1.067),(.283,.204,.944))[version]
    if version in (3,4):
        word(cn,'挪威印象',157 if version==3 else 151,81,850,168,get,stroke=2)
        word(latin,'Impressions of Norway',70,8 if version==3 else 6,850,356,get,.946)
    else:
        word(cn,'挪威印象',154,78,850,171,get,stroke=2)
        word(latin,'IMPRESSIONS OF NORWAY',55,12,850,349,get,.927)
    h=width*9//16
    w0=round(1700*scale*width/3840);h0=round(490*scale*width/3840)
    a=cv2.resize(np.array(mask).astype('f')/255.,(w0,h0),interpolation=cv2.INTER_AREA)
    s0=cv2.GaussianBlur(a,(0,0),8.9*scale*width/3840)
    sl=np.s_[round(h*y-h0*.5):round(h*y-h0*.5)+h0,round(width*x-w0*.5):round(width*x-w0*.5)+w0]
    return sl,a[:,:,None],np.minimum(s0[:,:,None]*1.47,.45)
def ramp(t):
    return .5-.5*math.cos(math.pi*min(1.,max(t,0.)))
def finish(v,f,version=0,fade=True):
    # Floating point BGR, display-referred 0..1. Optical end fade after lettering.
    alpha=ramp((f-1045)/38.)*ramp((1193-f)/23.)
    if alpha>0:
        region,mask,shade=masks(v.shape[1],version)
        im=v[region]
        light=version in (1,2)
        ink=np.array([.911,.963,.996] if light else [.220,.173,.098],dtype='f')
        ground=im*(1.-alpha*.51*shade) if light else im
        # Gamma-correct the antialiasing in a local working space.
        a=alpha*mask
        v[region]=np.power(np.maximum(0.,np.power(ground,1.68)*(1.-a)+np.power(ink,1.68)*a),1./1.68)
    if fade:
        if f<16:v*=.11+.89*ramp((f-1)/15.)
        if f>=1169:v*=ramp((1199-f)/30.)
    return v
if __name__=='__main__':
    from pathlib import Path
    cv2.setNumThreads(2)
    s=cv2.imread('work/flam/orchard/1200.png',-1)[:,:,:3].astype('f')/65535.
    for k in range(5):
        out=finish(s.copy(),1125,k)
        out=cv2.resize(out,(1360,765),interpolation=cv2.INTER_AREA)
        cv2.imwrite('work/finish/title%d.jpg'%k,(255*out+.5).astype('uint8'),[1,96])

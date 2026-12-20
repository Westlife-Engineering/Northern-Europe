"""Concentric DEM meshes with shared ring positions and exposure-derived forest mask."""
import numpy as np
from . import _data,_tri,height,W
def saturate(x):
    return np.clip(x,0,1)
def smooth(x):
    a=saturate(x)
    return a*a*(3-2*a)
def flow(x,y):
    # Brekkeelvi follows a crease in the DTM just before the main drop.
    cx=np.interp(x,[-755,-703,-676,-645,-612,-586,-569,-550,-532,-520,-500,-480,-448,-418], [236,229,222,224,236,239,236,231,228,227,219,214,254,292])
    return y-cx
def lip(x,y,z):
    # LiDAR interpolation over wet rock erased the ledges. Rebuild using the profile
    # visible in the reverse and trail views. Blend banks back into measured relief.
    q=flow(x,y)
    k=smooth((x+608)/27)*smooth((-x-505)/14)*smooth((38-abs(q))/14)
    px=x+.036*q+(.63*np.sin(.61*y)+.54*np.sin(.26*y+.535*x))*smooth((abs(q)-2)/8)
    px+=.19*np.sin(.44*y+.67*x)+.35*np.cos(.34*x+.27*y)
    prom=np.interp(px,[-610,-586,-576,-571,-568,-565,-562,-557,-555,-551,-546,-542,-540,-536,-534,-531,-529,-527,-524,-520,-510,-495],
                   [253,239,232,225,221,219,218,199,195,193,187,177,174,171,167,157,148,139,135,130,128,124])
    chips=(.28*np.sin(2.07*x+1.79*y)+.42*np.sin(.72*y+.25*x)+.53*np.sin(.66*x+.46*y))
    sprag=smooth((abs(q)-6)/16)*(.8*np.sin(.29*y+.16*x)+.5*np.sin(.39*x-.15*y))
    return z*(1-k)+(prom+np.maximum(abs(q)-7,0)*.13+chips+sprag)*k
def surface(x,y):
    r=np.maximum(abs(x),abs(y))
    lo,hi=r.min(),r.max()
    if hi<=1440: z=_tri(x,y,_data('near'),2)
    elif lo>=1536: z=_tri(x,y,_data('far'),16)
    else:
        w=smooth((r-1440)/96)
        z=_tri(x,y,_data('near'),2)*(1-w)+_tri(x,y,_data('far'),16)*w
    if hi>5216 and lo<8832:
        f=(x>-64)&(x<3552)&(y>-8832)&(y<-5216)
        if f.any():
            h=_tri(x[f]-1744,y[f]+7024,_data('summit'),4)
            margin=np.maximum(abs(x[f]-1744),abs(y[f]+7024))
            z[f]+=smooth((1808-margin)/190)*(h-z[f])
    if lo<671 and hi>486:
        f=(x>-610)&(x<-500)&(y>166)&(y<284)
        z[f]=lip(x[f],y[f],z[f])
    return z
def clearings(x,y):
    # A hand-traced field polygon can cut a very sharp corner into the canopy.
    # Vary the actual forest margin by a few metres, except at the rocky lookout.
    try:
        openings=_data('openings')
    except FileNotFoundError:
        return np.zeros_like(x,dtype=bool)
    drift=smooth(((x+456)**2+(y-165)**2-1400)/1800)
    u=x+drift*(4.73*np.sin(y*.131+x*.083)+2.13*np.sin(y*.342-x*.211))
    v=y+drift*(5.92*np.cos(x*.107-y*.049)+2.79*np.cos(x*.209+y*.39))
    i=np.clip(np.rint(u*.5+768),0,1536).astype('i')
    j=np.clip(np.rint(v*.5+768),0,1536).astype('i')
    return (openings[j,i]>0)&(abs(x)<1536)&(abs(y)<1536)
def fieldmarks(x,y,z):
    # Projected centres on the schoolhouse-side sightline, checked from the
    # Raokjen shelf and from below. These are patches following world relief.
    from .stone import fb
    texture=fb(x/9,y/8,True)+.55*fb((x+z)/6,y/4)
    cap=smooth(1.2-((x+412-.27*(y-165))/16)**2-((y-166)/25)**2+.31*texture)
    tail=smooth(1.1-((x+390-.24*(y-176))/14)**2-((y-179)/15)**2+.28*texture)
    bank=np.maximum(cap,tail*.77)
    glade=smooth(1.01-((x+350+(y-275)*.26)/28)**2-((y-286)/48)**2+.18*texture)
    dell=smooth(1.15-((x+262+.15*(y-176))/18)**2-((y-176)/17)**2+.48*texture)
    scarp=smooth(1.13-((x+536)/83)**2-((y-425)/79)**2+.22*texture)
    return bank,glade,dell,scarp
def ecology(x,y,z,n):
    # n is the local terrain normal's vertical component
    q=flow(x,y)
    pole=np.sin(.021*x+.009*y)+.6*np.sin(.039*y-.012*x)+.34*np.cos(.088*y+.053*x)
    grove=np.sin(.0048*x+.0039*y)+.75*np.sin(.013*y-.0057*x)
    from .stone import canopy
    patch=canopy(x,y,z)
    high=z+48*grove+44*pole+84*patch
    cover=smooth((n+.033*pole+patch*.098-.305)/.34)*smooth((940-high)/262)
    # The tree line is higher on the east-facing slopes downstream from the headwall.
    upland=smooth((-y-3210)/810)*smooth((y+7450)/860)*smooth((x-219)/563)*smooth((3400-x)/770)
    cover=np.maximum(cover,smooth((n+.05*pole+patch*.071-.277)/.28)*smooth((1090-high)/198)*upland)
    # Clinging birch on sparse, almost vertical patches at the eastern bend.
    ravine=smooth((-y-4900)/438)*smooth((y+6600)/600)*smooth((x-326)/421)*smooth((1934-x)/681)
    cover=np.maximum(cover,ravine*smooth((n+.06*patch-.043)/.25)*smooth((954-high)/176))
    slots=np.interp(x,[-610,-575,-563,-550,-531,-518,-503],[4,7,24,24,18,14,7])
    flank=np.where(q>0,17+.5*patch,slots+2*pole)
    river=smooth((flank-abs(q))/6)*smooth((x+662)/62)*smooth((-490-x)/22)
    forest=cover*(1-river)*smooth((z-20+3*pole+6*patch)/18)
    # West-bank bedrock exposure and the grassy shelf above Brekkeelvi, read
    # from p5.jpg and 2018_Brekkefossen_overlooks_Fl%C3%A5m.
    shelf=np.exp(-((x+431)/21)**2-((y-175)/21)**2)
    glade=np.exp(-((x+338+(y-292)*.69)/13)**2-((y-292)/24)**2)
    forest*=1-smooth((shelf-.083+.046*patch)/.16)
    forest*=1-smooth((glade-.1)/.24)
    bank,grass,dell,scarp=fieldmarks(x,y,z)
    forest*=1-.85*np.maximum.reduce([bank,grass,dell,scarp*.79])
    # Densely wooded lower edge beneath the high southwest headwall.
    vines=smooth((-y-163)/260)*smooth((z-110)/120)*smooth((450-z)/163)*smooth((.56-n)/.21)
    forest=np.maximum(forest,vines*smooth((n-.146+patch*.086)/.16))
    meadow=clearings(x,y)
    forest*=~meadow
    # Trees on steep banks lean across the narrow channel below the pool.
    # This is a wooded ravine at the schoolhouse sightline, visible in p5.
    gorge=smooth((x+513)/22)*smooth((-x-247)/45)*smooth((72-abs(flow(x,y)))/41)*smooth((z-27)/33)
    forest=np.maximum(forest,gorge*(.82+.14*patch))
    near_lip=smooth((x+666)/42)*smooth((-x-556)/10)*smooth((48-abs(q))/24)*smooth((abs(q)-6)/10)
    forest=np.maximum(forest,near_lip*.92*(1-river))
    ridge=smooth((x+635)/23)*smooth((-x-531)/27)*smooth((72-abs(q))/29)
    forest=np.maximum(forest,.92*ridge*(1-river)*smooth((n-.18+patch*.035)/.21))
    soil=np.minimum(1.,cover*(1-river)+.24*vines+gorge*.86+meadow)
    return np.minimum(forest,1.),soil,river
def rings(quality):
    # final and preview preserve the two-metre grid at valley-floor joins
    if quality=='final': return [(800,2),(1536,4),(3072,8),(5120,16),(8192,32),(12288,64)]
    if quality=='draft': return [(1536,8),(3072,16),(6144,32),(12288,64)]
    return [(800,2),(1536,4),(2304,8),(3072,16),(6144,32),(12288,64)]
def ring(radius,step,inner,mask,last):
    g=np.arange(-radius,radius+step,step,dtype=np.float32)
    X,Y=np.meshgrid(g,g)
    N=len(g)
    inside=(np.maximum(abs(X[:-1,:-1]+step/2),abs(Y[:-1,:-1]+step/2))>=inner)
    if mask is not None:
        # centre sampling means both triangles of each cell share the same mask
        x=X[:-1,:-1]+step/2
        y=Y[:-1,:-1]+step/2
        inside=inside & ~np.asarray(mask(x,y,surface(x,y)),dtype=bool)
    row,col=np.nonzero(inside)
    a=(row*N+col).astype(np.int32)
    faces=np.stack([a,a+1,a+1+N,a,a+1+N,a+N],axis=1).reshape(-1,3)
    if not last:
        border=np.arange(1,N-1,2)
        redirect=np.arange(N*N,dtype=np.int32)
        for f in [border,border+N*(N-1)]: redirect[f]-=1
        for f in [border*N,border*N+N-1]: redirect[f]-=N
        faces=redirect[faces]
        faces=faces[(faces[:,0]!=faces[:,1])&(faces[:,1]!=faces[:,2])&(faces[:,2]!=faces[:,0])]
    keep=np.zeros(N*N,dtype=bool)
    keep[faces]=True
    indices=np.cumsum(keep,dtype=np.int32)-1
    X,Y=X.ravel()[keep],Y.ravel()[keep]
    Z=surface(X,Y) if len(X) else X

    return np.stack([X,Y,Z],axis=1).astype('f'),indices[faces]
def precalc(xyz):
    x,y,z=xyz.T
    delta=np.maximum(2,np.maximum(abs(x),abs(y))*.0026)
    detail=(x>0)&(x<3450)&(y>-8760)&(y<-5360)
    delta=np.where(detail,6.5,delta)
    dx=(surface(x+delta,y)-surface(x-delta,y))/(2*delta)
    dy=(surface(x,y+delta)-surface(x,y-delta))/(2*delta)
    n=1/np.sqrt(1+dx**2+dy**2)
    density,cover,water=ecology(x,y,z,n)
    from .stone import recut
    return recut(xyz,n,dx,dy,density,cover,water)
def refine(xyz,faces,step,inner,radius):
    # Steep slopes in the horizontal DTM grid can have >50m-long edges. Bisect
    # in 3D; explicitly match both adjacent faces of every selected edge.
    headwall=step>=16 and radius>5216 and inner<8832
    if (step>8 and not headwall) or not len(faces):return xyz,faces
    for i in range(5):
        threshold=max(4.4,step*1.64)
        long=(np.ptp(xyz[faces,2],axis=1)>threshold)
        if headwall:
            x,y,z=xyz.T
            shoulder=(x>252)&(x<3310)&(y>-8560)&(y<-5600)&(z>658)
            throat=(x>562)&(x<1393)&(y>-6200)&(y<-5224)&(z>381)&(z<1020)
            shoulder|=throat
            long=shoulder[faces].any(axis=1)
        if step==2:
            x,y,z=xyz.T
            shoulder=(x>-786)&(x<-304)&(y>103)&(y<581)&(z>78)&(z<422)
            shoulder|=(x>-284)&(x<301)&(y>-658)&(y<-341)&(z>91)&(z<414)
            long|=shoulder[faces].any(axis=1)
        if not long.any():break
        f=faces[long]
        e=f[:,[0,1,2,1,2,0]].reshape(-1,2,3).transpose(0,2,1)
        split=np.abs(xyz[e[:,:,0],2]-xyz[e[:,:,1],2])>threshold
        if headwall:
            local=shoulder[e[:,:,0]]&shoulder[e[:,:,1]]
            a,b=xyz[e[:,:,0]],xyz[e[:,:,1]]
            delta=(a-b)[:,:,:2]
            target=12 if step<=32 else 19
            gully=throat[e[:,:,0]]&throat[e[:,:,1]]
            split=local&((delta*delta).sum(axis=2)>np.where(gully,5.9**2,target**2))
        if step==2:
            local=shoulder[e[:,:,0]]&shoulder[e[:,:,1]]
            # Reuse the same test on both sides of each undirected edge.
            a,b=xyz[e[:,:,0]],xyz[e[:,:,1]]
            delta=a-b
            split|=local&((delta*delta).sum(axis=2)>np.where(a[:,:,1]<0,2.51**2,1.74**2))
        r=np.max(abs(xyz[:,:2]),axis=1)
        for b in [inner,radius]:
            split&=~((r[e[:,:,0]]==b)&(r[e[:,:,1]]==b))
        if not split.any():break
        marked=np.sort(e[split],axis=1)
        pairs,idx=np.unique(marked,axis=0,return_inverse=True)
        xtra=xyz[pairs].mean(axis=1)
        if headwall:xtra[:,2]=surface(xtra[:,0],xtra[:,1])
        mid=np.full(split.shape,-1,dtype=np.int32)
        mid[split]=idx+len(xyz)
        out=[faces[~long],f[~split.any(axis=1)]]
        for count in (1,2):
            sel=split.sum(axis=1)==count
            if not sel.any():continue
            k=np.argmax(split[sel] if count==1 else ~split[sel],axis=1)
            # If two edges are split, orient common vertex at B.
            if count==2:k=(k+1)%3
            order=(k[:,None]+np.arange(3)[None,:])%3
            a,b,c=np.take_along_axis(f[sel],order,1).T
            d,e,_=np.take_along_axis(mid[sel],order,1).T
            if count==1:
                out.extend((np.stack([a,d,c],1),np.stack([d,b,c],1)))
            else:
                out.extend((np.stack([a,d,c],1),np.stack([d,b,e],1),np.stack([d,e,c],1)))
        sel=split.all(axis=1)
        if sel.any():
            a,b,c=f[sel].T
            d,e,h=mid[sel].T
            out.extend((np.stack([a,d,h],1),np.stack([d,b,e],1),np.stack([h,e,c],1),np.stack([d,e,h],1)))
        xyz=np.concatenate([xyz,xtra])
        faces=np.concatenate(out)
    return xyz,faces

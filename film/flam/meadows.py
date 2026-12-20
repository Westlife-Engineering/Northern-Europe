"""Hay meadows. Procedural ribbons, branching panicles, oxeye daisies and yarrow.

All positions are keyed in metres to the surveyed surface under the path.
Long waves in the meadow pass through several groups before the stalks recover.
"""
from .common import *
from .stands import batch,nrm,polar,sat,variation,triad
from .ground import read,height
from .carpentry import pin
@lru_cache
def blade():
    n=Material('Meadow • smooth brome and fescue')
    tone=n.get('pigment','Color')
    micro=n.noise(n.vec('MULTIPLY',n.pos,(1.,1.,.32)),177,2,.58)
    weather=n.noise(n.pos,.36,3,.69)
    col=n.mix(n.range(weather,.26,.64,.01,.27),tone,n.mix(1,tone,(.57,.78,.49),'MULTIPLY'))
    col=n.mix(1,col,n.range(micro,.25,.74,.76,1.19),'MULTIPLY')
    # Running colour breaks in damp hollows and along the rake marks.
    broad=n.noise(n.vec('MULTIPLY',n.pos,(.66,1.24,.09)),.231,4,.556,.142)
    x,y,_=n.xyz(n.pos)
    trace=n.op('MULTIPLY_ADD',n.op('ADD',y,n.op('MULTIPLY',x,.246)),2.69,
               n.op('MULTIPLY',broad,3.58))
    rake=n.op('MULTIPLY',n.op('SINE',trace),.071)
    pale=n.range(n.op('ADD',broad,rake),.49,.765)
    col=n.mix(pale,col,n.mix(1.,col,(1.364,1.037,.876),'MULTIPLY'))
    col=n.mix(1.,col,n.range(broad,.271,.682,.79,1.183),'MULTIPLY')
    n.bs('Base Color',col)
    n.bs('Specular IOR Level',.218)
    n.bs('Roughness',n.range(micro,.2,.77,.323,.686))
    n.bs('Sheen Weight',.086)
    n.bs('Sheen Tint',(.69,.74,.22))
    translucent=n.N('BsdfTranslucent')
    n.set(translucent,'Color',n.mix(1,col,(1.62,1.51,1.07),'MULTIPLY'))
    leaf=n.shader(.326,n.b.outputs[0],translucent.outputs[0])
    scatter=n.N('Emission');n.set(scatter,'Color',col);n.set(scatter,'Strength',.088)
    n.m.cycles.emission_sampling='NONE'
    add=n.N('AddShader')
    n.set(add,0,scatter.outputs[0]);n.set(add,1,leaf);n.set(n.out,'Surface',add.outputs[0])
    return n.finish()
def fabric(name,p,f,c,m=None):
    me=mesh(name,np.asarray(p,'f').reshape(-1,3),np.asarray(f,'i').reshape(-1,3),m or blade())
    c=np.asarray(c,'f').reshape(-1,3)
    cc=np.ones((len(c),4),'f');cc[:,:3]=c
    attr(me,'pigment',cc,'FLOAT_COLOR')
    return me
def strip(n,steps):
    k=(np.arange(n,dtype='i')*(2*(steps+1)))[:,None]+np.arange(0,steps*2,2,dtype='i')
    return (k[...,None]+np.array([0,1,3,0,3,2],'i')).reshape(-1,3)
def curve(root,hdg,extension,fall,radius,tilt,col,steps,fade=None):
    """A blade curves down as it lengthens. It also twists around its axis."""
    n=len(root)
    tt=np.linspace(0,1,steps+1,dtype='f')[None,:]
    az=hdg[:,None]
    arch=fall[:,None]
    length=extension[:,None]
    rot=az+tilt[:,None]*tt
    down=length*(arch*tt**1.86)*.718
    up=length*tt*(1.-tt**2.09*(arch*.61))
    mid=np.empty((n,steps+1,3),'f')
    mid[:,:,0]=np.cos(az)*down
    mid[:,:,1]=np.sin(az)*down
    mid[:,:,2]=up
    mid+=root[:,None,:]
    # Natural taper and a slim folded rim, including a few amber dry tips.
    scale=.914+.214*np.sin(3.4*az+5.86*tt)
    r=radius[:,None]*(1.-tt**2.37*.982)*(.77+tt*.71)*scale
    width=np.stack([-np.sin(rot)*r,np.cos(rot)*r,r*np.sin((rot-az)*2.25)*.37],axis=2)
    v=np.stack([mid-width,mid+width],axis=2).astype('f').reshape(-1,3)
    if fade is None:fade=(.281+tt*.937)
    tint=(col[:,None,:]*fade[:,:,None]).astype('f')
    yellow=sat((np.sin(az*5.52)-.58)*2.6)*sat((tt-.726)*3.91)
    tint=tint*(1.-yellow[:,:,None]*.80)+np.array([.385,.293,.107])*yellow[:,:,None]*.80
    c=np.repeat(tint.reshape(-1,3),2,axis=0)
    c[1::2]*=1.08
    return v,strip(n,steps),c

def hues(rng,count,pale=0.,tone=None):
    if tone is None:tone=rng.uniform(0,1,count)
    yellow=sat((tone-.69)*2.38)
    k=sat(.25+tone*.59+rng.normal(0,.175,count))
    mix=np.array([.021,.067,.007])+k[:,None]*[.121,.241,.032]
    dried=sat(yellow*.66+pale)
    col=mix*(1-dried[:,None])+np.array([.31,.231,.093])*dried[:,None]
    return col*rng.uniform(.51,1.18,(count,1))

class Wind:
    def __init__(self):self.jobs=[]
    def bend(self,me,p,foot,full,group,scale,phase):
        # Main wave and quicker flutter, evaluated once per blade.
        h=sat((p.reshape(len(foot),group,3)[:,:,2]-foot[:,2:3])/full[:,None])
        arm=h**1.63*scale[:,None]
        along=foot[:,0]*.873+foot[:,1]*.49
        across=-foot[:,0]*.49+foot[:,1]*.873
        offset=1.28*np.sin(.46*across+.31*along)+.6*np.cos(.76*across-.42*along)
        spatial=along+offset
        loc0=p.copy().reshape(-1,group,3)
        def animate(t):
            gust=(.61+.23*np.sin(spatial*1.16-t*3.27)+.154*np.sin(spatial*1.89-t*5.41+.49*across)+.135*np.sin(phase+4.87*along-t*7.43)
                  +.151*np.sin(phase+.76*across-t*2.475))
            sway=.162*np.sin(spatial*2.89-t*8.17+phase)+.179*np.sin(spatial*.54-t*2.068)
            v=loc0.copy()
            v[:,:,0]+=arm*(.873*gust-.49*sway)[:,None]
            v[:,:,1]+=arm*(.49*gust+.873*sway)[:,None]
            v[:,:,2]-=arm*(.131*gust*gust)[:,None]
            me.vertices.foreach_set('co',v.ravel());me.update()
        self.jobs.append(animate)
    def tufts(self,ob,p,heading,advection):
        pts=ob.data
        rot=pts.attributes['rotation']
        v=np.zeros_like(p,dtype='f')
        v[:,2]=heading
        c=np.cos(heading);s=np.sin(heading)
        x,y=p[:,:2].T
        along=.873*x+.49*y;across=-.49*x+.873*y
        phi=along+1.28*np.sin(.46*across+.31*along)+.6*np.cos(.76*across-.42*along)
        phase=np.sin(9.68*x+6.07*y)*.76
        def animate(t):
            gust=(.63+.259*np.sin(phi*1.16-t*3.27)+.146*np.sin(phi*1.89-t*5.41+.49*across)+.083*np.sin(phase+4.87*along-t*7.43))
            yaw=.145*np.sin(phi*.54-t*2.068)+.121*np.cos(t*8.4-1.76*along+phase)
            vx=advection*(gust*.873-yaw*.49)
            vy=advection*(gust*.49+yaw*.873)
            v[:,0]=-(vy*c-vx*s)
            v[:,1]=vx*c+vy*s
            rot.data.foreach_set('vector',v.ravel());pts.update()
        self.jobs.append(animate)
    def __call__(self,f):
        for fn in self.jobs:fn(f/24.)

def tuft(i,short=False,far=False):
    rng=np.random.default_rng(6346+151*i+373*short+85*far)
    num=28 if far else 43
    heading=rng.uniform(0,2*pi,num)
    v=polar(heading)
    root=rng.normal(size=(num,3))*[.188,.193,.026]+[0,0,-.084]
    root+=rng.uniform(.04,.23,(num,1))*v
    size=rng.uniform(.51,1.093,num)
    fall=np.clip(rng.normal(.57 if short else .431,.296,num),.046,1.41)
    radius=rng.uniform(.0075,.0164,num) if not far else rng.uniform(.014,.042,num)
    twist=rng.normal(.12,.831,num)
    tone=rng.uniform(0.,1.)*.31+rng.random(num)*.73
    tint=hues(rng,num,.021 if i!=4 else .22,tone)
    return fabric('Tufts • fescue',*curve(root,heading,size,fall,radius,twist,tint,2 if far else 3))

def sow(rng,shot,x,y):
    # Traces of mowing and wheel traffic. Uncut on field margins.
    shoulder=read('road',x,y,True)
    track=read('track',x,y,True)
    bank=read('water',x,y,True)
    house=read('house',x,y)
    z=height(x,y)
    valid=(shoulder>.54)&(track>.74)&(house>.4)&(bank>1.13)&(z<31.)
    shade=variation(x*1.32,y*1.32)+.14*np.cos(x*2.45+y*2.17)+.11*np.sin(x*7.21-y*3.17)
    if shot==0:
        rough=sat((x-(124.1-.151*(y-229.))+shade*1.29)/3.55)
        edge=sat((3.9-np.abs(x-106.08+.209*(y-236)))/3.63)
        rough=np.maximum(edge*.92,rough)
        mowed=(.112+.012*np.cos(6.68*y+1.413*x))
        span=(mowed+.181*rough)*(1.+.386*shade)
        valid&=(x>104+.05*(y-227))
        if os.getenv('WALK'):
            wetedge=sat((1.36-shoulder)*1.16)
            fence=sat(1.-np.abs(x-101.22+.256*(y-221.42))/1.16)
            grazed=sat((.46-.67*shade+.072*np.sin(y*4.16-x*.19)))
            rough=np.maximum(fence,wetedge*grazed)*.737
            span=(.086+.104*rough)*(1.+.539*shade)
            span*=.641+.368*sat(shoulder-.11)
            valid=(shoulder>(.081+.018*np.sin(7.47*y)+.06*shade))&(track>.57)&(house>.13)&(bank>1.23)&(z<27)
            valid&=~((x>99.7)&(x<116.)&(abs(y-251.26-.31*(x-100.))<3.79))
            valid&=~((y>213.)&(y<217.43+.23*(x-92.))&(x<95))
        span*=1.-.36*sat((.45-np.abs(y-232.42+.282*(x-123.)))*2.4)
    elif shot==1:
        rough=sat((6.-shoulder)/5+shade*.36)
        span=(.252+.142*rough)*(1.+.395*shade)
        span*=1.-.31*sat(.21+np.sin(.16*x+.07*y+shade*.48)*1.114)
        span*=1.-.46*sat((.733-np.abs(x-122.39+.0169*(y-626.)))*1.94)
    else:
        rough=sat((4.-bank+.735*shade)*.397)
        span=(.239+.136*rough)*(1.+.487*shade)
        valid&=z>read('level',x,y)+.79
        valid&=x<155.
    return valid,z,span,rough

def roll(r,view,count,xlim,ylim):
    x=r.uniform(*xlim,count);y=r.uniform(*ylim,count)
    cx,cy,dx,dy,theta=view
    d=np.hypot(x-cx,y-cy)
    k=((x-cx)*dx+(y-cy)*dy)/math.hypot(dx,dy)
    m=k>d*math.cos(math.radians(theta/2+6))-6.7
    return x[m],y[m],d[m]
def shortgrass(j,view,wind,quality):
    r=np.random.default_rng(7895+j*134)
    xlim,ylim=[((99.,134.),(205.,263.)),((22.,182.),(504.,690.)),((-24.,82.),(64.,127.))][j]
    for far in [False,True]:
        if j==0 and os.getenv("WALK"):xlim,ylim=(77.,116.),(201.,281.)
        zones=[(193000,83000),(370000,285000),(213000,158000)]
        count=zones[j][far]
        if j==0 and os.getenv("WALK"):count=319000
        if quality=='preview':count=int(count*.69)
        x,y,d=roll(r,view,count,xlim,ylim)
        # Given the larger field near the train, add a second denser sample
        # near the camera. LOD boundaries are fixed in world space.
        if j==1 and not far:
            a,b,c=roll(r,view,110000,(138,181),(645,694))
            x=np.r_[x,a];y=np.r_[y,b];d=np.r_[d,c]
        valid,z,span,rough=sow(r,j,x,y)
        valid&=(d>14.) if far else (d<=14.)
        if far and j!=0:valid&=(d<105.)
        if not far:
            dense=[2.4,3.1,2.85][j]
            valid&=r.random(len(d))<(.295+.702*sat((d-dense)/1.8))
        x=x[valid];y=y[valid];z=z[valid];h=span[valid]
        if not len(x):continue
        p=np.column_stack((x,y,z+.007))
        h*=r.uniform(.51,1.21,len(x))
        h=np.clip(h,.054,.61)
        w=h*r.uniform(1.16,1.64,len(x))
        if far and j!=0:w*=1.746
        elif far:w*=1.42
        h*=1. if quality!='preview' else 1.076
        a=r.uniform(-pi,pi,len(x));idx=r.integers(0,12,len(x))
        sizes=np.column_stack([w,w,h])
        templates=[tuft(k,j==0,far) for k in range(12)]
        ob=batch('Meadow • long shadows',templates,p,idx,sizes,a)
        wind.tufts(ob,p,a,.265)
        print('Tufts',far,len(x),flush=True)
def blades(j,view,wind,quality):
    rng=np.random.default_rng(9755)
    bounds=[((122.,132.),(220.,235.)),((160.,175.),(669.,687.)),((-2.,19.),(99.,121.))][j]
    if j==0 and os.getenv("WALK"):bounds=((97.,104.),(213.,234.))
    x,y,d=roll(rng,view,45000 if quality=='final' else 21300,*bounds)
    keep,z,h,rough=sow(rng,j,x,y)
    keep&=d<[7.1,7.48,8.91][j]
    x=x[keep];y=y[keep];h=h[keep];z=z[keep]
    center=np.column_stack((x,y,z))
    count=12
    n=count*len(center)
    origin=center.repeat(count,axis=0)
    angle=rng.uniform(0.,2*pi,n)
    radius=rng.uniform(.00114,.00323,n)
    fall=np.clip(rng.normal(.63,.399,n),.059,1.5)
    length=h.repeat(count)*np.clip(rng.normal(.858,.267,n),.24,1.58)
    twist=rng.normal(.1,1.2,n)
    root=(origin+rng.normal(size=(n,3))*[.018,.018,.0046]-[0,0,.012]).astype('f')
    root+=polar(angle)*rng.uniform(.008,.035,(n,1))
    hue=np.clip(rng.random(n)*.638+rng.normal(.411,.143,len(center)).repeat(count),0.,1.)
    tint=hues(rng,n,.071,hue)
    steps=5 if quality=='final' else 4
    v,f,c=curve(root,angle,length,fall,radius,twist,tint,steps)
    me=fabric('Meadow • blades',v,f,c)
    ob=obj('Sweet vernal grass',me);pin(ob)
    amp=length*rng.uniform(.131,.315,n)
    phase=rng.uniform(-pi,pi,n)
    wind.bend(me,v,root,length,2*(steps+1),amp,phase)
    if j==0:
        drops(v,root,length,steps,amp,phase,wind)
    print('Individual blades',n,flush=True)
def drops(v,root,length,steps,amp,phase,wind):
    # Leftover rain. Interpolate in the blade's deformation field for contact.
    rng=np.random.default_rng(916)
    sel=np.where((length>.205)&(rng.random(len(length))<.087))[0]
    if not len(sel):return
    m=Material('Meadow • drops clinging to tips','e2eadc',.064)
    m.bs('Transmission Weight',.928);m.bs('IOR',1.333)
    m.bs('Coat Weight',.12)
    a=np.arange(8,dtype='f')*pi/4
    b=np.linspace(-1.556,1.556,7,dtype='f')
    t,h=np.meshgrid(a,b)
    vert=np.c_[np.ravel(np.cos(t)*np.cos(h)),np.ravel(np.sin(t)*np.cos(h)),np.sin(h).ravel()]
    faces=[]
    for j in range(6):
        for i in range(8):
            k=8*j+i;l=8*j+(i+1)%8;faces.append((k,l,l+8,k+8))
    s=rng.uniform(.00042,.00186,len(sel))
    pts=v.reshape(-1,steps+1,2,3)
    k=rng.choice([steps-2,steps-1,steps],len(sel),p=[.16,.52,.32])
    edge=rng.integers(0,2,len(sel))
    mid=pts[sel,k,edge].copy()
    mid[:,2]+=s*.32
    pos=mid[:,None,:]+s[:,None,None]*vert[None,:,:]*[1.,1.,1.13]
    idx=np.arange(len(sel),dtype='i')*len(vert)
    f=np.array(faces,'i')[None,:,:]+idx[:,None,None]
    data=mesh('Beads • water',pos.reshape(-1,3),f.reshape(-1,4),m.finish())
    ob=obj('Beads • water',data);pin(ob)
    wind.bend(data,pos.astype('f'),root[sel],length[sel],len(vert),amp[sel],phase[sel])
if os.getenv("BREEZE","1")=="1":from .breeze import Wind
def road_edge(wind):
    # Close-cropped verge in front of the wire fence, opposite the privet.
    # Quantised distance tiles miss the small strip adjacent to the camber.
    from .ground import layout
    axis=np.asarray(layout()['roads'][109][2])
    x,y=axis[(axis[:,1]>217.)&(axis[:,1]<248.)][::-1].T
    rng=np.random.default_rng(1873)
    n=18062
    a=rng.uniform(220.2,245.01,n)
    b=rng.uniform(0.,2.06,n)
    xx=np.interp(a,y,x)+2.259+b
    bore=sat(.5+.247*np.sin(xx*6.52+a*1.113)+.17*np.sin(xx*2.56-a*.239))
    valid=(xx<110.946-.2299*(a-215.64)+.122)&(rng.random(n)<(.54+bore*.65)*sat(2.9*b+.081))
    xx=xx[valid];a=a[valid];b=b[valid];bore=bore[valid]
    origin=np.column_stack([xx,a,height(xx,a)]).repeat(7,axis=0)
    n=len(origin)
    r=origin+rng.normal(size=(n,3))*[.021,.021,.003]-[0.,0.,.007]
    angle=rng.uniform(-pi,pi,n)
    L=(.058+.037*bore+.038*sat((b-1.)*1.77)+.024*sat(.83-b*4)).repeat(7)*rng.uniform(.53,1.28,n)
    tint=hues(rng,n,.038,rng.random(n)*.537+bore.repeat(7)*.413)
    v,f,c=curve(r,angle,L,rng.uniform(.221,1.19,n),rng.uniform(.00106,.00307,n),rng.uniform(-1.6,1.6,n),tint,3)
    me=fabric('Grass on the shoulder',v,f,c)
    pin(obj('Cut hay • past the fence',me))
    wind.bend(me,v,r.astype('f'),L,8,L*.13,rng.uniform(-pi,pi,n))
def build(j,view,quality):
    wind=Wind()
    shortgrass(j,view,wind,quality)
    blades(j,view,wind,quality)
    if j==0 and os.getenv("WALK"):road_edge(wind)
    from .botany import plants
    if j!=1:plants(j,view,wind)
    return wind

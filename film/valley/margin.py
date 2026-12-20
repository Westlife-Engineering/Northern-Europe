"""Additional lower-storey vegetation at the south wall and the edge of the pasture."""
import numpy as np
from . import terrain as t
from .stone import fb

def ledge_points(quality):
    from . import cache
    rng=np.random.default_rng(77033)
    # Sample actual displaced triangles in proportion to their exposed area.
    # The horizontal DTM alone undersamples narrow vegetated ledges by a factor
    # of five or more. Keep roots on mildly upward-facing faces.
    xyz,faces,_,_=cache.load(800,2,0,False,None)
    x,y,z=xyz.T
    south=(x>-338)&(x<454)&(y>-770)&(y<-62)&(z>35.25)&(z<420)
    east=(x>328)&(x<647)&(y<319)&(y>-100)&(z>38)&(z<200)
    active=south|east
    f=faces[active[faces[:,0]]]
    a,b,c=xyz[f].transpose(1,0,2)
    normal=np.cross(b-a,c-a)
    area=np.maximum(.0001,np.linalg.norm(normal,axis=1))
    n=normal[:,2]/area
    x,y,z=((a+b+c)/3).T
    p=fb((x+.23*y)/18,(z+.69*x)/22,True)+.65*fb(y/9,x/11)
    wet=t.smooth((-y-148)/211)*t.smooth((x+180)/214)*t.smooth((398-x)/87)
    cliff=t.smooth((.79-n)/.49)*t.smooth((n-.072+.045*p)/.28)
    apron=t.smooth((76-z)/29)*wet
    colony=t.smooth((n-.24+.18*p)/.31)*t.smooth((z-44)/46)
    low=t.smooth((45-z)/10)*t.smooth((n-.46)/.25)
    base=(.059*colony+.116*cliff*(.5+.61*wet)+.089*low)
    base*=t.smooth((408-z)/145)
    rough=np.clip(.77+.23*p,.12,1.)
    rate=.5*area*(base*rough+.29*apron*t.smooth((n+.15)/.28))
    rate*=1. if quality=='final' else .56
    n0=np.floor(rate+rng.random(len(rate))).astype('i')
    i=np.repeat(np.arange(len(rate)),n0)
    k=len(i)
    u=rng.random(k);v=rng.random(k)
    swap=(u+v)>1
    u[swap]=1-u[swap];v[swap]=1-v[swap]
    q=a[i]+(b[i]-a[i])*u[:,None]+(c[i]-a[i])*v[:,None]
    x,y,z=q.T
    mask=(z>35.13)&(n[i]>-.081)
    boundary=t.clearings(x,y)
    edge=t.clearings(x+6,y+1)&t.clearings(x-5,y-3)&t.clearings(x+2,y+5)&t.clearings(x-2,y-6)
    mask&=~boundary|(~edge&(rng.random(k)<.19))
    x,y,z,i=x[mask],y[mask],z[mask],i[mask]
    k=len(x)
    tall=rng.random(k)<(.19+.29*apron[i])
    size=rng.uniform(.27,.97,k)*np.clip(.78+.14*p[i],.39,1.36)
    size+=apron[i]*rng.uniform(.23,.68,k)
    size[tall]*=.54
    w=size*rng.uniform(.92,1.47,k)
    kind=np.where(tall,rng.integers(0,9,k),rng.integers(13,16,k))
    return np.column_stack((x,y,z,kind,rng.uniform(-np.pi,np.pi,k),w,size))

def headwaters(quality):
    # Low wooded slopes below the church, a mix of silver birch and spruce
    # with a few open hayfields. The road itself is outside our current view.
    rng=np.random.default_rng(3748)
    k=82700 if quality=='final' else 39200
    x=rng.uniform(271,1316,k)
    y=rng.uniform(-2910,-986,k)
    z=t.surface(x,y)
    dr=4.
    dx=(t.surface(x+dr,y)-t.surface(x-dr,y))/(dr*2)
    dy=(t.surface(x,y+dr)-t.surface(x,y-dr))/(dr*2)
    c=1/np.sqrt(1+dx*dx+dy*dy)
    p=fb(x/37,y/49,True)+.49*fb(y/17,(x+z)/15)
    chance=t.smooth((c-.31+p*.11)/.39)*t.smooth((267-z)/123)
    chance*=t.smooth((-y-990)/441)*t.smooth((x-275)/171)*t.smooth((1299-x)/173)
    f=(z>35)&(rng.random(k)<chance)&~t.clearings(x,y)
    x,y,z,p=x[f],y[f],z[f],p[f]
    k=len(x)
    r=rng.integers(0,9,k)
    spruce=p+.47*rng.standard_normal(k)>.71
    r[spruce]=rng.integers(9,13,spruce.sum())
    size=np.clip(rng.uniform(.6,1.16,k)*(.94+.16*p),.39,1.41)
    return np.column_stack([x,y,z,r,rng.uniform(-np.pi,np.pi,k),size*1.25,size])

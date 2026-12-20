"""A roadside verge around the hay field near Lunden, early summer."""
from .common import *
from .stands import nrm,polar,triad,sat,batch,variation
from .ground import height,read
from .meadows import fabric,sow

class Plant:
    def __init__(self,seed):
        self.p=[];self.f=[];self.c=[]
        self.rng=np.random.default_rng(seed)
    def patch(self,v,f,c):
        k=len(self.p);self.p.extend(v)
        self.f.extend(tuple(i+k for i in q) for q in f)
        self.c.extend([c]*len(v))
    def stalk(self,p,q,width,tint,r2=None,n=4):
        p=np.asarray(p);q=np.asarray(q)
        axis=nrm(q-p)
        u=nrm(np.cross(axis,[1.,.05,.03]));v=np.cross(axis,u)
        t=np.arange(n)*2*pi/n
        R=np.cos(t[:,None])*u+np.sin(t[:,None])*v
        f=[]
        for i in range(n):
            j=(i+1)%n;f+=[(i,j,n+j),(n+j,n+i,i)]
        self.patch(np.vstack((p+R*width,q+R*(width*.72 if r2 is None else r2))),f,tint)
    def pod(self,start,end,w,tint,full=True):
        # A closed seed or floral disk
        p,q=np.asarray(start),np.asarray(end);d=q-p
        axis=nrm(d)
        u=nrm(np.cross(axis,[1.,.13,.031]))*w;v=np.cross(axis,u)
        mid=p+d*.428
        self.patch([p,mid+u,mid+v,mid-u,mid-v,q],
             [(1,0,2),(2,0,3),(3,0,4),(4,0,1),(1,2,5),(2,3,5),(3,4,5),(4,1,5)],tint)
    def leaf(self,p,axis,width,tint,fall=.7):
        a=np.array(axis)
        r=nrm(np.cross(axis,[0.,0.,1.]))*width
        f=np.array([0.,0.,np.linalg.norm(a)])*fall
        self.patch([p,p+a*.24+r*.62,p+a*.244-r*.74,p+a*.58+r-f*.14,p+a*.565-r-f*.147,p+a-f],
                    [(0,1,2),(2,1,3),(2,3,4),(4,3,5)],tint)
    def stalk_leaf(self,t,theta):
        rng=self.rng
        a=rng.uniform(.127,.215)
        axis=np.array([cos(theta),sin(theta),rng.uniform(.26,.84)])*a
        green=np.array([.083,.181,.021])*rng.uniform(.77,1.33)
        self.leaf(self.root(t),axis,rng.uniform(.006,.018),green,rng.uniform(.18,.83))
    def stem(self,w=.004):
        r=self.rng
        self.tint=color=np.array([.153,.217,.028])*r.uniform(.721,1.18)
        amp=r.uniform(.016,.15)
        az=r.uniform(-pi,pi)
        d=np.array([cos(az),sin(az),0])*amp
        k=np.array([cos(az+1.1),sin(az+1.1),0])*r.uniform(.016,.074)
        self.root=lambda t:t*t*d+t*(1-t)*k+[0.,0.,t]
        for t in np.arange(0.,1.,.2):self.stalk(self.root(t-.012),self.root(t+.2),w*(1.14-t*.62),color,w*(1.-t*.62),6)
        for i in range(6):self.stalk_leaf(.105*i+.096,az+i*2.44)
    def panicle(self,k):
        self.stem(.00229)
        r=self.rng
        mean=[(.354,.269,.084),(.384,.378,.139),(.24,.193,.078),(.383,.291,.171)][k%4]
        for i in range(12):
            t=.737+i*.021
            d=r.uniform(-pi,pi)
            a=self.root(t)
            s=(1-t)*.21+.005
            axis=np.array([s*cos(d),s*sin(d),r.uniform(.026,.061)])
            b=a+axis
            self.stalk(a,b,.00118,self.tint,.0007,3)
            for j in range(4):
                org=a+(b-a)*(.61+.37*r.random())
                direction=nrm(axis+[r.uniform(-.024,.024),r.uniform(-.024,.024),.029])
                end=org+direction*r.uniform(.0091,.027)
                self.pod(org,end,r.uniform(.0013,.0033),np.array(mean)*r.uniform(.741,1.31))
    def yarrow(self):
        self.stem(.0036)
        r=self.rng
        drift=r.normal(0,.135,2)
        for i in range(r.integers(10,15)):
            a=i*2.40+r.normal(0,.141)
            length=(i/14)**.47*r.uniform(.089,.123)
            b=self.root(.883+r.uniform(-.03,.034))
            xy=np.array([length*cos(a),length*sin(a)])
            c=self.root(1)+[*xy,np.dot(drift,xy)-.224*length+r.uniform(-.009,.012)]
            self.stalk(b,c,.00129,self.tint,.00071)
            for k in range(r.integers(7,13)):
                t=2.4*k+r.normal(0,.24)
                w=r.uniform(.017,.024)*(k/9)**.5
                bud=c+[w*cos(t),w*sin(t),r.uniform(.014,.024)-w*.208]
                self.stalk(c,bud,.00057,self.tint,.00032,3)
                n=nrm([.32*cos(t)+r.normal(0,.264),.32*sin(t)+r.normal(0,.264),1.])
                u=nrm(np.cross(n,[1.,0,0]))
                v=np.cross(n,u)
                scale=r.uniform(.0041,.0073)
                self.stalk(bud,bud+.00135*n,scale*.319,[.614,.514,.241],scale*.287,7)
                # Five irregularly notched petals; outer ray florets are longer.
                for j in range(5):
                    d=t+j*2*pi/5+r.normal(0,.094)
                    tip=((cos(d)*u+sin(d)*v)*r.uniform(.764,1.016)*(1.+.234*cos(d-t))+n*r.uniform(.038,.537))*scale
                    s=(sin(d)*u-cos(d)*v)*scale*r.uniform(.281,.512)
                    mid=bud+tip*.617
                    q=bud+tip
                    self.patch([bud,mid-s,q-.58*s,bud+tip*.84-n*.00027,q+.61*s,mid+s],
                        [(0,1,3),(1,2,3),(3,4,5),(5,0,3)],np.array([.893,.851,.754])*r.uniform(.74,1.061))
    def petals(self,size,center,kind):
        r=self.rng
        ax=.487*r.normal();tilt=r.uniform(.37,1.291)
        d=nrm(np.array([cos(ax)*sin(tilt),sin(ax)*sin(tilt),cos(tilt)]))
        u=nrm(np.cross([0.,0.,1.],d));v=np.cross(d,u)
        for tier in range(1 if kind!=2 else 3):
            count=[22,6,35,5][kind]
            for i in range(count):
                t=(i+r.uniform(-.31,.31))*2*pi/count
                ray=cos(t)*u+sin(t)*v
                side=(sin(t)*u-cos(t)*v)*[.124,.41,.061,.56][kind]
                q=ray*r.uniform(.754,1.15)*(1.-.262*tier)
                rise=d*(r.uniform(-.19,.21)+[.01,.491,.19,.346][kind]+.268*tier)
                tint=np.array([[.863,.838,.785],[.946,.625,.014],[.93,.535,.008],[.532,.102,.367]][kind])*r.uniform(.77,1.18)
                pts=[ray*.143-d*.051,q*.526+side*.686+rise*.261,q*.519-side*.696+rise*.258,
                 q*.88+side+rise*.823,q*.86-side+rise*.856,q+side*.632+rise,q-side*.7+rise]
                self.patch(center+size*np.array(pts),[(0,1,2),(1,3,2),(2,3,4),(4,3,5),(4,5,6)],tint)
        # A dense convex disc with florets arranged on a golden-angle spiral.
        # Layer of ochre below the fresh, brighter anthers at the rim.
        w=size*[.296,.326,.275,.218][kind]
        t=np.linspace(0,2*pi,20,endpoint=False)
        V=[center+d*.011]
        F=[]
        for j,s in enumerate([.34,.749,1.,.89,.46]):
            for az in t:
                V.append(center+d*(.011-.011*(s**2 if j<3 else 1.+(j-2)*.423))+w*(u*cos(az)+v*sin(az))*s)
            for i in range(20):
                a=1+20*j+i;b=1+20*j+(i+1)%20
                if j:F.extend([(a,b,b-20),(b-20,a-20,a)])
                else:F.append((0,a,b))
        self.patch(V,F,[.72,.244,.005])
        cnt=99 if kind==0 else 42
        for k in range(cnt):
            pos=k*2.399963
            z=(k/cnt)**.5
            off=cos(pos)*u+sin(pos)*v
            base=center+off*z*w+d*(.009-.010*z*z)
            head=base+(off*z*.57+d)*r.uniform(.0034,.0054)
            self.stalk(base,head,(.133 if kind==0 else .184)*w,[.904,(.394+.24*z)*r.uniform(.76,1.22),.011],w*.089,5)
            self.pod(head,head+d*.00126,w*.106,[1.,.505+.242*r.random(),.046])
    def flower(self,k):
        self.stem(.0046)
        self.petals([.052,.041,.062,.05][k],self.root(1.),k)
        r=self.rng
        if k==3 or k==1:
            for j in range(2):
                alpha=r.uniform(-pi,pi)
                a=self.root(.623)
                b=a+[.17*cos(alpha),.17*sin(alpha),.181+r.uniform(.0,.16)]
                self.stalk(a,b,.0034,self.tint,.0021)
                if j:self.pod(b,b+[0,0,.0291],.01145,self.tint)
                else:self.petals(.037,b,k)
    def finish(self,name):
        return fabric(name,self.p,self.f,self.c)

def plants(j,view,wind):
    kinds=['Cocksfoot','Cow parsley','Oxeye daisy','Meadow buttercup','Dandelion','Wood cranesbill']
    rng=np.random.default_rng(821414+j)
    if j==0:
        x=rng.uniform(104,132,32000);y=rng.uniform(214,259,32000)
    elif j==1:
        x=rng.uniform(96,179,32500);y=rng.uniform(502,698,32500)
    else:
        x=rng.uniform(-9,52,38000);y=rng.uniform(88,121,38000)
    if j==0 and os.getenv("WALK"):
        x=rng.uniform(90.,108.,23000);y=rng.uniform(212.,253.,23000)
    valid,z,h,u=sow(rng,j,x,y)
    d=np.hypot(x-view[0],y-view[1])
    valid&=d<([24,29,34][j])
    v=variation(x*2.71,y*2.71)
    if j==2:
        u=np.maximum(u,np.clip((v-.081)*1.06,0.,1.))
    for k,name in enumerate(kinds):
        if k==0:
            keep=valid&(rng.random(len(x))<(.04+.72*u+.162*v))
            scale=rng.normal(1.19,.24,len(x))*h+.072
            scale=np.clip(scale,.126,.57)
        else:
            stain=variation(x*5.82+k,y*4.9+k*31.)
            # Flowers come in colonies. Seed a few more along the arable edge.
            dense=(stain+.42*v+.38*u)
            keep=valid&(dense>.56+.063*k)&(rng.random(len(x))<[0,.13,.134,.115,.153,.49][k])&(u>.43)
            scale=h*rng.uniform(1.,1.292,len(x))+.064
            if k==1:scale*=1.32
        points=list(np.column_stack([x[keep],y[keep],scale[keep]]))
        if j==2 and k:
            focal=[[],[(15.37,107.75,.608),(14.7,105.3,.502),(4.86,108.77,.675)],
                [(10.6,109.1,.424),(8.4,106.74,.389),(14.61,105.21,.476)],
                [(6.26,107.92,.501),(3.89,107.35,.411),(3.65,109.08,.439)],
                [(12.2,109.32,.391),(18.99,104.,.381)],
                [(7.14,107.73,.437),(13.82,108.16,.537)]][k]
            for x1,y1,h1 in focal:
                for i in range(4 if k!=1 else 2):
                    points.append([x1+rng.normal(0,.21),y1+rng.normal(0,.22),h1*rng.uniform(.806,1.149)])
        if j==0 and k:
            focal=[[],[(127.9,225.75,.47),(125.7,227.47,.495),(126.46,229.44,.557)],
                [(128.91,224.8,.342),(128.62,225.34,.419),(126.11,227.41,.403)],
                [(128.4,224.21,.392),(128.95,225.77,.366),(125.23,228.46,.321)],
                [(129.2,225.12,.297),(127.22,226.86,.362)],
                [(128.34,224.4,.345),(126.4,227.01,.471)]][k]
            for x1,y1,h1 in focal:
                for i in range(4 if k!=1 else 2):
                    points.append([x1+rng.normal(0,.128),y1+rng.normal(0,.12),h1*rng.uniform(.85,1.036)])
        if not points:continue
        a,b,h0=np.array(points).T
        if j==0 and os.getenv('WALK'):
            # Keep the small outspread flower stems clear of the sealed lane.
            from .ground import layout
            track=np.array(layout()['roads'][109][2])
            poly=track[(track[:,1]>203)&(track[:,1]<263)][::-1]
            delta=a-np.interp(b,poly[:,1],poly[:,0])
            a+=np.sign(delta)*np.maximum(2.38-np.abs(delta),0.)
        pos=np.column_stack([a,b,height(a,b)+.012])
        num=6 if not k else 4
        templates=[]
        for i in range(num):
            plant=Plant(842+k*319+i*131)
            if k==0:plant.panicle(i)
            elif k==1:plant.yarrow()
            else:plant.flower(k-2)
            templates.append(plant.finish(name))
        az=rng.uniform(-pi,pi,len(a))
        sc=rng.uniform(.816,1.231,len(a))
        size=np.column_stack((h0*sc,h0*sc,h0))
        ob=batch('Field flowers • '+name,templates,pos,rng.integers(0,num,len(a)),size,az)
        wind.tufts(ob,pos,az,rng.uniform(.161,.24,len(a)))
        print(name,len(a),flush=True)

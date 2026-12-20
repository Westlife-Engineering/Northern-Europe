"""Mat-forming birch and juniper clumps at the outlook and on the north wall."""
from . import terrain as t
from .stone import fb
import numpy as np

def zones(x,y,z):
    cap,_,dell,scarp=t.fieldmarks(x,y,z)
    bench=t.smooth((x+471)/28)*t.smooth((-x-317)/38)*t.smooth((y-114)/26)*t.smooth((211-y)/20)
    bench*=t.smooth((z-66)/35)*t.smooth((185-z)/31)
    slide=t.smooth((x+776)/44)*t.smooth((-x-360)/77)*t.smooth((y-286)/54)*t.smooth((649-y)/64)
    slide*=t.smooth((z-52)/56)*t.smooth((495-z)/67)
    return bench,slide,cap,scarp

def thickets(data,quality):
    from . import cache
    rng=np.random.default_rng(581391)
    x,y,z=data[:,:3].T
    valid=(x>-784)&(x<-280)&(y>80)&(y<680)&(z>49)&(z<525)
    x,y,z=x[valid],y[valid],z[valid]
    bank,side,cap,scar=zones(x,y,z)
    dx=(t.surface(x+2,y)-t.surface(x-2,y))/4
    dy=(t.surface(x,y+2)-t.surface(x,y-2))/4
    n=1/np.sqrt(1+dx*dx+dy*dy)
    # Remove isolated low crowns and young spruce within the bare patches.
    height=data[valid,6]
    young=t.smooth((.49-height)/.14)
    stone=t.smooth((.69-n)/.23)
    amount=np.maximum(bank*t.smooth((cap+.69*young-.06)/.42),side*np.maximum.reduce([scar,stone,young]))
    cut=valid.copy()
    cut[valid]=rng.random(len(x))<amount
    data=data[~cut]
    # Only seed on the upward fragments of the carved wall. Local lithology
    # selects where cracks run and where roots have space on ledges.
    xyz,faces,_,_=cache.load(800,2,0,False,None)
    x,y,z=xyz.T
    base=(x>-778)&(x<-305)&(y>102)&(y<661)&(z>47)&(z<521)
    f=faces[base[faces[:,0]]]
    a,b,c=xyz[f].transpose(1,0,2)
    normal=np.cross(b-a,c-a)
    area=np.maximum(np.linalg.norm(normal,axis=1),.00001)
    n=normal[:,2]/area
    x,y,z=((a+b+c)/3).T
    bank,side,cap,scar=zones(x,y,z)
    warp=fb(y/5.7,x/6.4,True)+.52*fb((x+.7*y)/2.2,z/2.8)
    # Horizontal bedding over the ochre shelf gives three inclined root runs.
    primary=t.smooth((3.04-abs(z-126+.231*(y-168)+1.12*warp))/2.14)
    secondary=t.smooth((2.71-abs(z-133-.14*(y-174)+1.45*warp))/2.36)
    toe=t.smooth((3.89-abs(z-112+.31*(y-166)+.93*warp))/3.23)
    local=t.smooth((y-129)/16)*t.smooth((192-y)/17)
    grow=(.71*primary+.53*secondary+.59*toe)*local
    grow+=.43*t.smooth((.64-cap)/.51)*t.smooth((z-84)/19)
    # Changed overhang direction on the high upper wall. Retreat into the
    # bedding and use short curved, non-repeating patches of scrub.
    bed=fb((y+.24*x)/18,(z+.21*y-.073*x+warp*1.34)/4.77)
    half=fb(y/21,(x+.18*z)/14,True)+.44*fb(x/6.1,y/5.2)
    line=t.smooth((.42-abs(bed+.26*warp-.09))/.32)
    grove=t.smooth((.47+half+.41*warp)/.91)
    above=t.smooth((n-.146+.032*warp)/.28)
    cleft=t.smooth((288-z)/94)*t.smooth((n+.12*half-.11)/.35)
    slope=t.smooth((z-192)/72)
    seam=fb((y-.11*x)/12.8,(z-.085*x+.08*y)/5.36,True)+.42*half
    patch=t.smooth((seam-.24)/.47)*t.smooth((n-.25+.071*half)/.38)
    high=side*((.38*line+.51*scar+.18*t.smooth((n-.13)/.54))*grove*(.12+.88*cleft)*(1-slope)+(.58+.31*line)*patch*slope)
    low=bank*grow*t.smooth((.84+.41*warp+.46*half)/.8)
    low*=.79+.21*t.smooth((z-116)/16)
    rate=(1.07*low+.57*high)*above*area*.5
    repeats=np.floor(rate*(1 if quality=='final' else .65)+rng.random(len(rate))).astype('i')
    i=np.repeat(np.arange(len(rate)),repeats)
    k=len(i)
    s=rng.random(k);u=rng.random(k)
    swap=s+u>1
    s[swap]=1-s[swap];u[swap]=1-u[swap]
    p=a[i]+(b[i]-a[i])*s[:,None]+(c[i]-a[i])*u[:,None]
    bank,side,cap,scar=zones(*p.T)
    ht=np.clip((.22+.57*low[i]+.75*high[i])*rng.uniform(.36,1.24,k),.08,.89)
    width=ht*rng.uniform(.81,1.33,k)
    idx=rng.integers(13,16,k)
    # Matted runners at exposed crowns, larger bushy ends in the basal cleft.
    size=ht*(1.52-.27*bank-.21*side)*np.clip(1+.27*half[i],.63,1.52)*rng.uniform(.81,1.25,k)
    new=np.column_stack([p,idx,rng.uniform(-np.pi,np.pi,k),width,size])
    print('Flåmsdalen • west scrub, replaced and planted',cut.sum(),len(new),flush=True)
    return regrowth(data,new,quality,xyz,faces)

def surface_colour(xyz,color,bare):
    x,y,z=xyz.T
    f=(x>-789)&(x<-321)&(y>91)&(y<647)&(z>57)&(z<475)
    x,y,z=x[f],y[f],z[f]
    bank,side,cap,scar=zones(x,y,z)
    # A succession of oxide-stained partings and straw-yellow lichens on
    # the weathered shelf above the path. Finer seams use the shared material.
    roll=fb((.32*x+y)/6,(z-.17*y)/4,True)
    h=z+.125*y+roll*.88
    edge=fb((y+.63*x)/4.9,h/1.74)+.44*fb(x/2.2,h/1.2)
    bed=fb((y-.24*x)/10.6,h/3.18)+.54*edge
    vein=t.smooth((.37-abs(edge-.59*roll-.2))/.38)
    cap=bank*t.smooth((cap+.17)/.67)
    dye=cap*(.17+.83*t.smooth((z-109)/24))
    ox=t.smooth((.66*bed+.49*roll+.26*edge+.49)/.84)
    color[f]*=1-dye[:,None]*(np.array([.26,.34,.26])+ox[:,None]*np.array([.33,.32,.309]))
    color[f]*=1+(cap*(.49*vein+.36*edge-.27*bed))[:,None]
    bare[f]=np.maximum(bare[f],cap*.84)
    dry=cap*t.smooth((bed+.32*roll-.44)/.59)*t.smooth((.56-edge)/.69)
    color[f]+=dry[:,None]*np.array([.142,.154,.042])
    straw=cap*t.smooth((.47+edge+.24*roll-.15*bed)/.59)*t.smooth((128-z)/12)
    color[f]+=straw[:,None]*np.array([.097,.085,.018])
    fracture=fb((y+.34*x)/5.7,(h+.37*edge)/1.04)
    color[f]*=1+(cap*(.34*fracture-.23*t.smooth((.31-abs(fracture+.27*bed))/.29)))[:,None]
    cool=side*t.smooth((z-138)/91)
    color[f]*=1+cool[:,None]*np.array([-.185,-.132,.107])
    color[f]*=1-.25*(cool*ox)[:,None]
    lichen=side*(.64+.36*scar)*t.smooth((z-96)/48)*t.smooth((239-z)/54)*t.smooth((.64*bed+.42*roll-.15)/.66)
    color[f]+=lichen[:,None]*np.array([.085,.052,.015])
    heather=side*t.smooth((z-117)/55)*t.smooth((281-z)/84)*t.smooth((.71*bed+.63*roll+.22)/.72)
    color[f]*=1+heather[:,None]*np.array([.23,-.14,-.26])
    color[f]=np.maximum(.003,color[f])
    rainwash(xyz,color,bare)

def foothill(x,y,z):
    # The narrow opening follows the actual break of slope immediately
    # below Raokjen. Crown cover grows in from both sides of the clearing.
    mass=fb((y-.18*z)/8.1,x/8.9,True)
    fine=fb(x/3.1,(y+.25*z)/3.8)+.4*fb(x/1.5,y/1.4)
    cord=fb(x/12,(z-.1*x)/3.6)
    envelope=t.smooth((x+430)/49)*t.smooth((-x-240)/49)
    envelope*=t.smooth((y-201)/45)*t.smooth((340-y)/27)*t.smooth((z-31)/14)
    # Keep an open strip high on the shoulder, speckled with pioneer plants.
    distance=z-68+.32*(y-257)-2.16*mass-1.19*fine
    slope=t.smooth((10.9-abs(distance))/6.3)
    ledge=t.smooth((x+408)/43)*t.smooth((-x-281)/41)
    meadow=envelope*ledge*slope
    roots=t.smooth((.78*mass+.74*cord+.48*fine+.18)/.81)
    return envelope,meadow,roots,mass,fine

def west_face(x,y,z):
    return (t.smooth((x+880)/110)*t.smooth((-x-170)/120)*
            t.smooth((y+114)/126)*t.smooth((704-y)/145)*
            t.smooth((z-33)/36)*t.smooth((591-z)/168))

def wood(x,y,z,values):
    index=(x>-880)&(x<-170)&(y>-114)&(y<704)&(z>33)&(z<591)
    x,y,z=x[index],y[index],z[index]
    shoulder=west_face(x,y,z)
    copse=fb((y+.25*z)/35,(x+.17*y)/28,True)
    stand=fb(y/13,(z+.58*x)/15,True)
    bough=fb((x+.4*z)/4.3,(y-.2*x)/5.7)
    # Shade increases towards the upper slopes and beneath the north face.
    dark=t.smooth((y-249)/128)*t.smooth((391-z)/134)
    sunny=t.smooth((204-z)/111)*t.smooth((335-y)/79)
    variation=.194*copse+.24*stand+.121*bough
    values[index]=shoulder*np.clip(-.139-.162*dark+.52*sunny+variation,-.646,.99)
    # Shaded line of trees follows the wet bank below the falls and trails
    # off under the right-hand woodland. Height is relative to the local lip.
    wet=t.smooth((x+530)/47)*t.smooth((-x-347)/73)
    wet*=t.smooth((y-193)/28)*t.smooth((339-y)/55)
    wet*=t.smooth((z-69)/37)*t.smooth((180-z+.11*(y-233))/36)
    values[index]=np.maximum(-.66,values[index]-.39*wet)
    return values

def regrowth(data,new,quality,xyz,faces):
    # Short birches and lower coppice grow in groups. The southern shore,
    # train and end-title panorama do not intersect this patch.
    rng=np.random.default_rng(6023491)
    mask=(data[:,0]>-880)&(data[:,0]<-170)&(data[:,1]>-114)&(data[:,1]<704)&(data[:,2]<591)&(data[:,2]>33)
    ids=np.flatnonzero(mask)
    x,y,z,typ,angle,w,h=data[mask].T
    region=west_face(x,y,z)
    n=len(x)
    cluster=fb((y+.32*x)/12,(z+.24*y)/9,True)
    fine=fb((x-.26*z)/4.,y/5.8)
    growth=t.smooth((cluster+.57*fine+.55)/1.51)
    # Many trees on the talus fork low, with flatter, interlocking crowns.
    data[ids,5]*=1+region*np.clip(-.181+.26*growth+.139*rng.normal(size=n),-.41,.42)
    data[ids,6]*=1+region*np.clip(-.27+.276*growth+.116*rng.normal(size=n),-.52,.23)
    pocket=t.smooth((x+487)/45)*t.smooth((-x-310)/40)*t.smooth((48-abs(y-228))/26)*t.smooth((149-z)/29)
    # Open small windows between the trunks below the hanging fall.
    prune=(rng.random(n)<pocket*(.36+.39*growth))&(typ<13)
    data[ids[prune],3]=rng.integers(13,16,prune.sum())
    data[ids[prune],5]*=1.33
    data[ids[prune],6]*=1.19
    # Alternating stools of multi-stemmed coppice are broken into fewer
    # individual tree forms as birch gives way to timberline.
    copse=fb(x/23.,(y-.14*z)/21.,True)
    cluster=(.51+.21*growth+.23*copse)*t.smooth((441-z)/157)
    bent=(rng.random(len(x))<region*cluster)&(typ<9)&~prune
    ids_b=ids[bent]
    data[ids_b,3]=rng.integers(16,21,len(ids_b))
    data[ids_b,5]*=rng.uniform(.87,1.18,len(ids_b))
    data[ids_b,6]*=rng.uniform(.94,1.24,len(ids_b))
    # Shallow fore-slope pockets where the eye sees between the crowns.
    bare_ledge=t.smooth(1.72-((x+405)/24.)**2-((y-167)/25.)**2+.27*fine)
    bare_ledge+=.74*t.smooth(1.5-((x+264)/31.)**2-((y-177)/17.)**2+.36*fine)
    open_slope=t.smooth((x+414)/68)*t.smooth((-x-224)/51)*t.smooth((y+25)/68)*t.smooth((232-y)/51)
    window=open_slope*t.smooth((.51*copse-.87*cluster+.27*fine-.11)/.54)
    window+=pocket*t.smooth((.61*fine+.62*copse+.61)/.91)
    opening=np.minimum(1.,bare_ledge*.83+.63*window)
    data[ids,5:7]*=(1-.81*opening[:,None])
    data[ids,5:7]*=1-.13*open_slope[:,None]
    # Extra growth is anchored to the true displaced triangles. Transforming
    # here avoids perturbing any seeded samples in the other camera directions.
    x,y,z=xyz.T
    select=(x>-790)&(x<-201)&(y>71)&(y<627)&(z>33)&(z<451)
    f=faces[select[faces[:,0]]]
    a,b,c=xyz[f].transpose(1,0,2)
    normal=np.cross(b-a,c-a)
    area=np.maximum(np.linalg.norm(normal,axis=1),.00001)
    n=normal[:,2]/area
    x,y,z=((a+b+c)/3).T
    bank,side,cap,scar=zones(x,y,z)
    env,meadow,roots,mass,fine=foothill(x,y,z)
    height=t.smooth((n-.117+.041*fine)/.27)
    bed=fb(y/12.,(z+.154*y+1.63*mass)/3.3,True)
    rim=t.smooth((1.03-cap+.29*fine+.33*mass)/.74)
    vein=t.smooth((.25+bed+.61*fine+.28*mass)/.85)
    line=t.smooth((2.83-abs(z-131+.23*(y-164)+1.3*mass+.64*fine))/1.83)
    tail=t.smooth((159-z)/19)
    foot=bank*(.57*rim+.27+.45*line)*tail*(.3+.7*vein)
    low=env*(.118+.63*roots)*(1-.934*meadow)
    north=side*t.smooth((331-z)/114)*(.31+.69*scar)
    north*=t.smooth((.67*bed-.24*mass+.64*fine+.19)/.72)
    hollow=t.smooth((37-abs(y-175))/20)*t.smooth((40-abs(x+274))/21)*t.smooth((z-45)/20)
    height*=1-t.smooth((y-208)/12)*t.smooth((256-y)/11)*t.smooth((-x-467)/28)
    rate=(.59*foot+.296*low+.336*north+.251*hollow*vein)*height*area*.5
    count=np.floor(rate*(1. if quality=='final' else .79)+rng.random(len(rate))).astype('i')
    i=np.repeat(np.arange(len(count)),count)
    k=len(i)
    s=rng.random(k);u=rng.random(k)
    swap=s+u>1
    s[swap]=1-s[swap];u[swap]=1-u[swap]
    p=a[i]+(b[i]-a[i])*s[:,None]+(c[i]-a[i])*u[:,None]
    ht=np.clip((.19+.29*foot[i]+.47*low[i]+.51*north[i]+.36*hollow[i])*rng.uniform(.36,1.53,k),.08,1.04)
    width=ht*rng.uniform(.71,1.54,k)
    idx=rng.integers(13,16,k)
    ht*=np.clip(1+.24*mass[i]+.17*bed[i],.61,1.81)*rng.uniform(.74,1.42,k)
    size=1-.57*bank[i]-.34*hollow[i]-.24*meadow[i]
    width*=size;ht*=size
    u,v,q=new[:,:3].T
    bk,_,_,_=zones(u,v,q)
    new[:,5:7]*=(1-.28*bk[:,None])
    grove=np.column_stack([p,idx,rng.uniform(-np.pi,np.pi,k),width,ht])
    print('Brekkefossen • margin birches',len(ids),k,flush=True)
    # Measured footholds on three upward-facing displaced triangles below
    # the spray. Their crowns overlap the last white water at unequal heights.
    screen=np.array([[-470.67,219.67,128.58,16,1.86,1.36,1.19],
                     [-467.83,223.47,125.64,18,.36,1.27,1.28],
                     [-484.33,228.33,129.32,5,-1.74,1.08,.95]],dtype='f')
    return np.vstack([data,new,grove,screen]).astype('f')

def rainwash(xyz,color,bare):
    x,y,z=xyz.T
    sel=(x>-790)&(x<-200)&(y>51)&(y<646)&(z>33)&(z<462)
    x,y,z=xyz[sel].T
    bank,side,cap,scar=zones(x,y,z)
    env,meadow,roots,mass,fine=foothill(x,y,z)
    col=color[sel]
    # Rough pastoral turf, interwoven with irregular, darker paths underneath.
    grass=np.array([.214,.285,.044])*(1+.38*meadow+.125*mass+.13*fine)[:,None]
    shade=t.smooth((.6+.52*mass+.49*fine)/.93)
    turf=grass*(.63+.37*shade[:,None])*(1-.32*roots[:,None])
    weight=.87*env
    col=col*(1-weight[:,None])+turf*weight[:,None]
    # A cool grey main rock plane darkens gradually towards purple-brown
    # wet ledges. Inclined horizontal discontinuities catch debris and soil.
    cracks=fb((y+.32*x)/8,(z-.168*y+1.4*mass)/1.85)
    plates=fb((y+.5*x)/24,(z-.205*y+.59*mass)/7.5,True)
    lower=fb((x-.18*z)/11,(y-.29*x)/15,True)
    fault=t.smooth((.79-abs(plates+.31*cracks-.37*fine))/.59)
    water=t.smooth((-.67*mass+.32*plates-.48*lower+.41)/.91)
    lobe=side*t.smooth((z-109)/91)
    surface=lobe*(.59+.41*t.smooth((z-188)/65))
    stain=np.clip(.79+.127*plates-.098*fine+.11*mass-.162*water,.34,1.08)
    oxide=t.smooth((.68*plates+.41*fine+.48*cracks-.26)/.67)
    col*=1+surface[:,None]*(stain[:,None]*np.array([1.,1.07,1.16])-1)
    col+=surface[:,None]*oxide[:,None]*np.array([.064,.014,.015])
    col*=1-(side*.27*fault)[:,None]
    # Keep the pale bevels near the northern rock cut, with mossy breaks.
    col*=1-(scar*.39)[:,None]*np.array([1.,.68,.71])
    notch=bank*(.25+.75*cap)
    col*=1+(notch*(.24*cracks+.11*mass-.07*fine-.13*water))[:,None]
    col+=np.array([.032,.044,.023])*(notch*oxide)[:,None]
    col*=1+(bank*(.22+.28*mass+.24*cracks))[:,None]
    # A lichen fringe over thin iron-stained stone. Coal-grey ledges break
    # into the canopy in the opening near the distant utility pole.
    col+=np.array([.046,.047,.011])*(cap*bank*oxide)[:,None]
    seep=side*t.smooth((z-141)/46)*t.smooth((279-z)/59)
    col+=np.array([.08,.042,.002])*(seep*oxide*water)[:,None]
    # A band of isolated yellow-green soil visible through the broken trees.
    talus=t.smooth((x+461)/86)*t.smooth((-x-211)/65)*t.smooth((z-51)/28)*t.smooth((177-z)/59)
    talus*=t.smooth((271-y)/74)*t.smooth((y-65)/35)
    rise=t.smooth((.56*lower-.73*plates+.47*cracks+.48)/.77)
    col+=np.array([.116,.12,.007])*(talus*rise*(1-bank))[:,None]
    col*=1+(notch*.19)[:,None]
    color[sel]=np.clip(col,.003,.65)

def joints(mat,xyz,faces,color):
    """Thin projecting layers and iron-stained end faces in the fractured cut."""
    from .blend import mesh
    rng=np.random.default_rng(28123)
    x,y,z=xyz.T
    valid=(x>-761)&(x<-222)&(y>94)&(y<615)&(z>48)&(z<409)
    f=faces[valid[faces[:,0]]]
    a,b,c=xyz[f].transpose(1,0,2)
    normal=np.cross(b-a,c-a)
    area=np.maximum(np.linalg.norm(normal,axis=1),.00001)
    unit=normal/area[:,None]
    x,y,z=((a+b+c)/3).T
    bank,side,cap,scar=zones(x,y,z)
    shelf=bank*t.smooth((z-87)/22)*t.smooth((156-z)/12)
    north=side*t.smooth((z-116)/87)*t.smooth((.87-unit[:,2])/.64)
    west=t.smooth((x+334)/28)*t.smooth((-x-238)/24)*t.smooth((31-abs(y-175))/15)
    seams=fb((x+.43*y)/9,(z-.214*y)/1.93,True)
    scale=fb(y/13,(z+.12*x)/9)
    strata=t.smooth((.43+.57*seams+.49*scale)/.74)
    expected=(shelf*.39+north*.044+west*.18)*(.05+.95*strata)
    expected*=t.smooth((unit[:,2]+.19)/.44)*t.smooth((1-unit[:,2])/.18)*.5*area
    chosen=rng.random(len(x))<np.minimum(.85,expected)
    k=chosen.sum()
    if not k:return None
    plane=north[chosen]
    lip=shelf[chosen]
    l=rng.uniform(.18,.99,k);r=rng.uniform(.09,.92,k)
    root=(a[chosen]*(1-l[:,None])+b[chosen]*l[:,None])*(1-r[:,None])+c[chosen]*r[:,None]
    x,y,z=root.T
    pitch=fb(y/38,z/24)
    yaw=np.arctan2(unit[chosen,1],unit[chosen,0])+rng.normal(0,.14,k)
    tilt=(.086*lip+.17*plane+.121*pitch+rng.normal(-.031,.061,k))
    outward=np.column_stack([np.cos(yaw),np.sin(yaw),np.zeros(k)])
    along=np.column_stack([-np.sin(yaw),np.cos(yaw),tilt])
    up=np.column_stack([-.147*np.cos(yaw),-.147*np.sin(yaw),np.ones(k)])
    size=rng.lognormal(-.045,.61,k).clip(.33,3.4)
    span=size*(.71+1.19*plane)
    height=size*(.14+1.53*plane)*rng.uniform(.36,1.08,k)
    relief=rng.uniform(.14,.39,k)*size*(.54+.43*plane)
    # A chamfered outline avoids a regular rectangular silhouette. The back
    # of every slab extends behind the original face to hide the attachment.
    profile=np.array([[-1,-.62],[-.69,-1],[.84,-1],[1,.57],[.41,1],[-.9,1]])
    n=len(profile)
    local=profile[None,:,:]+rng.normal(0,.11,(k,n,2))
    loops=[]
    for offset,shrink in ((-1.82,1.12),(.55,.91),(1.,.69)):
        d=relief[:,None]*(offset+rng.normal(0,.146,(k,n)))
        u=span[:,None]*local[:,:,0]*shrink
        v=height[:,None]*local[:,:,1]*shrink
        loops.append(root[:,None,:]+d[:,:,None]*outward[:,None,:]+u[:,:,None]*along[:,None,:]+v[:,:,None]*up[:,None,:])
    coords=np.stack(loops,axis=1).reshape(-1,3)
    a=np.arange(k,dtype='i')[:,None]*n*3+np.arange(n)
    b=a+(np.arange(n)+1)%n-np.arange(n)
    quad=np.stack([a,b,b+n,a,b+n,a+n],axis=2).reshape(-1,3)
    front=np.stack([a[:,:1]+np.zeros_like(a[:,1:-1]),a[:,1:-1],a[:,2:]],axis=2).reshape(-1,3)
    tris=np.vstack([front[:,::-1],quad,quad+n,front+2*n])
    origin=color[f[chosen,0]]
    hue=origin*.53+np.array([.109,.117,.126])[None,:]*(.66+.45*plane[:,None])
    hue*=rng.uniform(.48,1.32,(k,1))
    hue+=lip[:,None]*np.array([.064,.033,.001])
    iron=t.smooth((pitch-.03)/.78)
    hue+=iron[:,None]*np.array([.048,.009,-.004])
    tint=hue[:,None,None,:]*rng.uniform(.63,1.32,(k,3,n,1))
    tint[:,0]*=.42
    tint[:,:,0:3]*=.51
    tint[:,:,4:]*=1.18
    ob=mesh('Brekkefossen • projecting bedding',coords,tris,mat,tint.reshape(-1,3),smooth=False)
    ob.data.attributes.new('Bare','FLOAT','POINT').data.foreach_set('value',np.ones(len(coords),'f'))
    print('Brekkefossen • receding fractured ledges',k,flush=True)
    return ob

"""Cross-cutting fracture sets, broad weathering and snow retention."""
import numpy as np
from .terrain import saturate,smooth
rng=np.random.default_rng(582)
lattice=rng.standard_normal((512,512)).astype('f')
def fb(u,v,quintic=False):
    i=np.floor(u).astype(np.int32)
    j=np.floor(v).astype(np.int32)
    s=u-i;t=v-j
    if quintic:
        s=s*s*(3-2*s)
        t=t*t*(3-2*t)
    i&=511;j&=511
    i1=(i+1)&511;j1=(j+1)&511
    return (1-t)*((1-s)*lattice[j,i]+s*lattice[j,i1])+t*((1-s)*lattice[j1,i]+s*lattice[j1,i1])
def canopy(x,y,z):
    # Mixed shade/soil depth. Forest is contiguous low down, sparse on ledges.
    a=fb((x+z*.12)/43,y/41,True)
    b=fb(x/19,(y+.32*z)/19)
    c=fb(x/7,y/8,True)
    return a*.6+b*.49+c*.35
def recut(xyz,n,dx,dy,forest,cover,water):
    x,y,z=xyz.T
    r=np.maximum(abs(x),abs(y))
    g=fb(x/113,y/87,True)+.49*fb(x/36,y/42)
    # Main geological strike with counter-joints, locally warped and pitched.
    curl=.95*fb(x/32,z/38+y/35)+.36*fb(x/16,y/12)
    h=z-.108*x-.192*y+g*7+curl*3
    u=.69*x+.77*y-.155*z+g*2.5+curl*1.3
    v=-.61*x+.33*y+.07*z+curl*2.4
    long=fb(u/32,h/74)+.46*fb(v/22,h/57)
    ledge=fb(v/34,h/13)+.56*fb(u/12,h/7)
    streak=fb(u/11,h/37)+.35*fb(v/7,h/19)
    block=fb(v/16,u/14)+.69*fb(u/6,h/11)
    shear=fb(u/6,h/31)+.53*fb(v/5,h/14)
    silt=fb(v/14,h/5)+.66*fb(u/8,h/3.3)
    exposed=smooth((.745-n)/.40)
    slide=smooth((.16-abs(streak*.74+long*.23+shear*.18))/.17)
    bands=smooth((.13-abs(ledge+.34*silt))/.135)
    lode=smooth((.35-abs(g*.47+long*.54+ledge*.21))/ .33)
    fault1=fb((u+.44*h)/12,(h-.44*u)/24)+.49*fb(v/7,h/11)
    fault2=fb((u-.64*h)/9,(h+.64*u)/36)+.52*fb(v/4,h/7)
    diagonal=smooth((.29-abs(fault1))/.31)*.68+smooth((.21-abs(fault2))/.26)*.56
    chisel=(long*.43+ledge*.28+block*.27+.23*shear-.62*slide-.43*bands-.53*diagonal)
    # Erosion must not penetrate the joint with the village or water geometry.
    safe=smooth((z-66)/54)*smooth((r-190)/100)*smooth((np.hypot((x+556)*.86,y-224)-24)/29)
    bevel=safe*(.08+exposed*.92)*(1-forest*.87)
    displacement=bevel*(chisel*3.2+np.sign(block+ledge)*.54+g*1.52)
    altitude=smooth((r-1400)/3800)
    # Additional bedding at the distances resolved from the schoolhouse.
    # Horizontal ledges are offset in depth and chipped along oblique joints.
    region=smooth((-x-305)/61)*smooth((x+785)/67)*smooth((y-104)/41)*smooth((580-y)/57)
    bed=fb((y+.23*x)/19,(z+.18*y-.073*x+curl*2)/4.58)+.42*fb(v/8,h/2.81)
    split=smooth((bed-.024)/.33)-.5
    lip=smooth((.17-abs(bed+.38*shear))/.19)
    displacement+=region*bevel*(.38*split-.24*lip)
    dxyz=np.stack([-dx*n,-dy*n,n],axis=1)*displacement[:,None]
    # Vestiges of mineral veins exposed by cross-cutting fractures.
    scar=smooth((fault2+.36*long+.21*curl-.28)/.49)
    # Darker weathered sections and pale fresh scars. Bright lichen follows bedding.
    base=.118+g*.018+long*.029+streak*.018+ledge*.012+shear*.009+block*.013
    base=np.clip(base,.059,.27)
    base*=1-slide*.58-bands*.20+.38*lode
    scars=smooth((fault2+fault1*.15+g*.27-.38)/.36)
    veins=smooth((.19-abs(.3*long+.58*fault1-.64))/.22)
    base*=1+.65*scars+.47*veins-.41*diagonal
    base*=1-.69*water
    tint=np.column_stack([.934+.063*ledge+.071*long,1.01+.027*ledge,1.128-.07*ledge-.097*long])
    blue=smooth((y-201)/130)*smooth((-x-420)/146)*smooth((465-z)/115)
    oxide=smooth((.69-fault2+.33*ledge-.09*long)/1.48)
    tint=tint+blue[:,None]*np.stack([-.09*scar,.037*scar,.106*scar],1)
    tint+=oxide[:,None]*np.array([.096,.008,-.116])
    base*=1+.99*blue+.26*region*split-.4*region*lip
    rock=tint*base[:,None]
    shelf=np.exp(-((x+431)/25)**2-((y-175)/24)**2)
    glade=np.exp(-((x+338+(y-292)*.69)/15)**2-((y-292)/29)**2)
    rock+=(shelf*.091)[:,None]*np.array([1.2,.73,.34])
    weather=smooth((x+625)/27)*smooth((-x-511)/25)*smooth((69-abs(y-231))/27)
    rock*=1-weather[:,None]*(.14+.13*ledge[:,None])
    rock*=1+(water*weather)[:,None]*np.array([-.23,.04,.19])
    from .terrain import fieldmarks
    bank,meadow,dell,scarp=fieldmarks(x,y,z)
    ochre=np.maximum.reduce([bank*.61,dell*.51,scarp*.39])
    rock=rock*(1-ochre[:,None]*.62)+ochre[:,None]*np.array([.242,.166,.104])*(.66+.18*shear[:,None])
    # Lighter rough stone where the river-side shelf catches the cloud break.
    rock*=1+.56*np.maximum(bank,dell)[:,None]
    rock+=((1-.78*water)*exposed*.038)[:,None]*np.array([1.,1.08,1.16])
    # Runoff moss, flattened grass and low birch in creases.
    heather=fb(x/42,y/41)+.6*fb(x/16,(y+.2*z)/18)
    moor=np.array([.102,.139,.047])*(1+heather*.18)[:,None]
    moor[:,0]+=saturate(.46+g*.24+heather*.15)*.021
    spruce=np.array([.033,.062,.022])*(1+heather*.16+g*.08)[:,None]
    grove=moor*(1-forest[:,None])+spruce*forest[:,None]
    forest_ledge=smooth((n-.24+heather*.088+streak*.04)/.3)*smooth((940-z+.05*r)/128)
    moss=np.maximum(cover*(.93+heather*.09),forest_ledge*.61*(1-water))
    moss=moss*(1-.68*smooth((z-840+g*49)/380))
    moss=saturate(moss*(1-smooth((shelf-.05)/.27)*.9))[:,None]
    moss*=1-.94*ochre[:,None]
    moss*=1-.66*weather[:,None]*smooth((.57-n)/.23)[:,None]
    color=grove*moss+rock*(1-moss)
    color=color*(1-meadow[:,None]) + meadow[:,None]*np.array([.259,.306,.065])*(1+.145*streak[:,None])
    drygrass=smooth((.82-n)/.41)*smooth((n-.32)/.21)*smooth((z-74)/65)*smooth((660-z)/250)*smooth((.23+heather*.47+g*.22))
    color=color*(1-.56*drygrass[:,None])+np.array([.165,.104,.041])*(.56*drygrass[:,None])
    color+=np.array([.11,.113,.02])*glade[:,None]
    color+=np.array([.085,.099,.021])*(bank*.63+dell*.59+scarp*.45)[:,None]*smooth((n-.33)/.32)[:,None]
    snow_catch=smooth((r-2040)/1680)*smooth((y*-1-1580)/1360)
    frost=z+g*75+long*46+ledge*36+23*curl+36*dy*n-134*(1-n)+52*altitude
    frost+=snow_catch*(288-309*smooth((z-1140)/296))
    frost-=smooth((r-4750)/1870)*(114+72*shear+68*fault1)
    frost+=52*snow_catch*block
    snow=smooth((frost-1260)/58)*smooth((n+.16*heather-.33)/.3)*smooth((z-865)/121)
    # Heated open shoulders below the cirque are nearly bare at this date.
    ablation=smooth((-y-3410)/740)*smooth((y+6550)/780)*smooth((x-850)/481)*smooth((x*-1+3690)/711)
    snow*=1-ablation*(1-.18*smooth((z-1110)/90))
    # In summer the upper mountains retain snow mostly in shaded gullies.
    distant=(r>5100)&(z>761)
    if distant.any():
        from .terrain import surface
        a,b,c=x[distant],y[distant],z[distant]
        hollow=.25*(surface(a+37,b)+surface(a-37,b)+surface(a,b+37)+surface(a,b-37))-c
        slope=n[distant]
        channel=fb((a+b*.17)/13,b/47)+.52*fb(a/9,(b-c*.51)/23)
        catch=(c-1430)/242+.53*channel+.217*hollow-.39*shear[distant]+.24*ledge[distant]
        patch=fb((a-.51*c)/61,(c-.19*a)/33,True)
        catch+=.53*patch+.26*fb(a/31,b/42)
        hold=smooth((catch-1.08)/.32)*smooth((slope-.31)/.33)*smooth((c-883)/249)
        depth=smooth((r[distant]-5100)/960)
        snow[distant]+=depth*(hold-snow[distant])
        color[distant]*=1-depth[:,None]*.29
    from .aspect import aspect
    climatic=aspect(x,y,z)
    color*=1+climatic[:,None]*.97
    throat=smooth((-y-4930)/476)*smooth((y+6670)/602)*smooth((x-251)/490)*smooth((2014-x)/698)
    color*=1-.43*(throat*smooth((987-z)/173)*smooth((.75-n)/.38))[:,None]
    # Fresh, cool-coloured joint faces along the shaded southern wall.
    south=smooth((-y-294)/155)*smooth((y+718)/119)*smooth((x+309)/107)*smooth((234-x)/158)
    south*=smooth((z-103)/117)*smooth((.62-n)/.38)*smooth((537-z)/88)
    sheet=smooth((fb((x+.17*y)/46,(z-.23*x)/26)+.37*ledge-.018)/.86)
    mica=smooth((.53*long+.32*diagonal+.42*shear+.67*ledge-.19)/.6)
    color*=1+(south*(.24+.76*sheet+.46*mica))[:,None]*np.array([1.04,1.01,.97])
    # The summit faces carry small shadows between folds even under overcast skies.
    snow+=smooth((-y-6030)/1240)*smooth((8900+y)/461)*smooth((z-1190)/281)*saturate(.47-.41*long+.34*ledge)*.057
    snow=saturate(snow)
    color=color*(1-snow[:,None])+np.array([.925,.956,.99])*snow[:,None]
    # shift coords only once all mask evaluations are complete
    xyz+=dxyz.astype('f')
    return np.clip(color,.003,.91).astype('f'),((1-moss[:,0])*(1-snow)).astype('f')

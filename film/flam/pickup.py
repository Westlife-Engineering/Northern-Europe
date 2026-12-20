"""Parked at Lunden. Curved surfaces and glazing catch the clearing sky."""
from .carpentry import Assembly
from .common import *

def red_vehicle():
    a=Assembly('Lunden • parked four-wheel drive')
    dark=solid('Tyre','151819',.52)
    grille=solid('Grille','161f24',.38,.28)
    satin=solid('Bead-blasted alloy','6f7173',.31,.56)
    chrome=solid('Nickel lip','c1c9d1',.187,.874)
    plate=solid('Green plate','278984',.34,.057)
    spot=solid('Headlight','c5d4d1',.23,.465)
    n=Material('Garnet pearlescent','781727',.26,.425)
    n.bs('Coat Weight',.873);n.bs('Coat Roughness',.142)
    fleck=n.noise(n.pos,134.,3,.72)
    n.bs('Base Color',n.mix(n.range(fleck,.16,.86),'5f1120','95132c'))
    paint=n.finish()
    n=Material('Tinted windscreen','16232a',.124,.04)
    n.bs('Coat Weight',.418);n.bs('Coat Roughness',.077)
    n.bs('IOR',1.63)
    col=n.ramp(n.xyz(n.N('TexCoord').outputs['Generated'])[2],
               [(.574,'0e191e'),(.656,'3a4e51'),(.873,'668087'),(1.,'22303c')])
    n.bs('Base Color',col);n.bs('Emission Color',col)
    n.bs('Emission Strength',.194);n.m.cycles.emission_sampling='NONE'
    glass=n.finish()
    # Rounded corners on the bonnet and gently bowed windshield. Each
    # horizontal section runs counterclockwise in plan.
    parts=[]
    def skin(sections,material,soft=True):
        rows=[]
        for z,u,v,bow,edge,corner,sag in sections:
            front=[(u-bow*s*s,edge*s,z-sag*s*s) for s in np.linspace(0,1,13)]
            mid=[(u-bow-corner+corner*cos(t),edge+corner*sin(t),z-sag) for t in np.linspace(0,pi/2,8)[1:]]
            back=[(v+corner-corner*sin(t),edge+corner*cos(t),z-sag) for t in np.linspace(0,pi/2,8)]
            half=front+mid+back+[(v,edge*.6,z-sag*.47)]
            row=half+[(v,0,z)]+[(x,-y,h) for x,y,h in half[:0:-1]]
            rows.append(row)
        n=len(rows[0])
        quads=[(s*n+j,s*n+(j+1)%n,(s+1)*n+(j+1)%n,(s+1)*n+j) for s in range(len(rows)-1) for j in range(n)]
        if soft:parts.append((len(a.f),len(a.f)+len(quads)))
        a.add(np.vstack(rows),quads,material)
        a.face(rows[-1],material)
        a.face(rows[0][::-1],material)
    skin([(.253,2.341,-2.445,.062,.603,.234,.018),
          (.306,2.487,-2.485,.13,.613,.268,.028),
          (.445,2.566,-2.528,.118,.636,.296,.021),
          (.648,2.496,-2.573,.085,.657,.295,.006),
          (.738,2.463,-2.571,.088,.633,.295,-.016),
          (.87,2.531,-2.557,.159,.592,.294,-.046),
          (.933,2.489,-2.552,.169,.591,.302,-.039),
          (1.005,2.366,-2.545,.18,.621,.274,-.012),
          (1.118,1.279,-2.519,.141,.684,.192,.04)],paint)
    skin([(1.087,1.349,-1.44,.154,.689,.19,.033),
          (1.166,1.246,-1.437,.121,.678,.178,.033),
          (1.422,.934,-1.409,.106,.638,.155,.012),
          (1.668,.567,-1.36,.079,.596,.146,.014)],glass)
    skin([(1.63,.605,-1.386,.062,.591,.163,.021),
          (1.692,.513,-1.343,.062,.584,.145,.026),
          (1.744,.354,-1.267,.047,.551,.118,.033),
          (1.77,.071,-1.071,.075,.491,.094,.031)],paint)
    a.box((-1.918,0,1.145),(1.228,1.726,.177),dark)
    a.box((-.025,0,.312),(4.634,1.672,.174),dark)
    # Satin bars and a pair of faceted lamps, no branding.
    for i in range(14):
        z=.348+i*.0413
        width=.377+.173*np.sin((i/14.)*2.086)
        a.box((2.578,0,z),(.137,2*width,.047),grille)
        a.box((2.645,0,z),(.021,2*width,.0085),satin)
    for side in [-1,1]:
        def path(p,r,m,s=side):
            p=[(x,y*s,z) for x,y,z in p]
            for f,g in zip(p,p[1:]):a.rod(f,g,r,m,9)
        path([(.467,.68,1.655),(.713,.735,1.501),(.966,.781,1.307),(1.174,.816,1.093)],.047,paint)
        path([(-1.351,.663,1.678),(-1.46,.804,1.061)],.092,paint)
        path([(-.238,.725,1.646),(-.249,.857,1.087)],.059,dark)
        path([(1.27,.724,1.125),(1.066,.665,1.135),(.978,.572,1.128)],.021,dark)
        path([(1.316,.063,1.125),(1.235,.436,1.131),(1.2,.621,1.106)],.018,dark)
        path([(1.373,.592,1.101),(1.828,.599,1.062),(2.238,.53,1.034),(2.48,.419,.953)],.017,paint)
        path([(1.197,.851,1.149),(-1.406,.849,1.113)],.017,chrome)
        path([(-1.473,.838,1.203),(-2.499,.838,1.203)],.047,chrome)
        path([(-1.098,.526,1.746),(.196,.526,1.752)],.017,chrome)
        path([(2.645,.01,.325),(2.641,.381,.325),(2.657,.45,.46),(2.654,.56,.837)],.018,chrome)
        path([(2.674,0,.82),(2.661,.451,.822),(2.63,.551,.87)],.037,chrome)
        path([(2.661,0,.693),(2.649,.438,.692),(2.643,.545,.744)],.026,chrome)
        path([(2.645,.371,.672),(2.635,.452,.705),(2.634,.49,.801)],.012,chrome)
        path([(2.487,.618,.429),(2.495,.679,.432),(2.417,.756,.453)],.025,chrome)
        path([(2.536,.598,.835),(2.453,.764,.872),(2.313,.869,.927)],.021,chrome)
        path([(2.557,.566,.726),(2.418,.808,.754),(2.313,.899,.863)],.026,spot)
        a.box((2.451,.707*side,.805),(.101,.361,.147),glass,(0,.144,-side*.493))
        for j in range(3):
            d=.591+.084*j
            a.rod((2.491-.062*j,d*side,.781+.017*j),(2.562-.062*j,d*side,.795+.017*j),.049,spot,12)
        a.box((2.417,side*.755,.543),(.181,.147,.086),grille,(0,-.18,-side*.67))
        a.rod((1.04,.809*side,1.14),(.875,1.028*side,1.237),.036,dark)
        a.box((.874,1.005*side,1.238),(.145,.24,.108),dark,(0,-.14,-side*.223))
        a.box((.886,1.014*side,1.285),(.155,.223,.064),satin,(0,-.247,-side*.217))
        a.box((-.18,side*.953,.331),(2.057,.124,.093),satin)
        for x in [-.893,-.051]:
            a.box((x,.927*side,.973),(.161,.038,.046),chrome)
        for x in [-1.592,1.559]:
            a.rod((x,.685*side,.397),(x,.989*side,.397),.387,dark,36)
            a.rod((x,.98*side,.397),(x,1.004*side,.397),.254,satin,32)
            a.rod((x,1.002*side,.397),(x,1.013*side,.397),.172,dark,20)
            for t in np.arange(6)*pi/3:
                a.box((x+.11*cos(t),1.018*side,.397+.11*sin(t)),(.21,.034,.04),chrome,(0,-t,0))
            path([(x+.421*cos(t),.937,.398+.421*sin(t)) for t in np.linspace(0,pi,17)],.043,paint)
    a.box((2.686,0,.426),(.043,.574,.139),plate)
    for j in range(6):a.box((2.713,-.203+j*.076,.426),(.006,.034,.072),dark)
    obj0=a.finish(bevel=.007)
    for j,k in parts:
        for i in range(j,k):obj0.data.polygons[i].use_smooth=True
    return obj0

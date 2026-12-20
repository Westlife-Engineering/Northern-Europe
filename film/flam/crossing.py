"""The two high gables at the crossing.

The roadside facade was checked from the eastbound crossing and the sloping
field above the line. Independent local frames for the gables and dormers.
"""
from .common import *
from .carpentry import painted,slate,window,solid
def build(a,x,y,z,az,brown):
    l,w=(5.09,4.04) if brown else (5.85,3.86)
    h=4.9 if brown else 4.46
    pitch=1.061 if brown else .94
    t=math.atan(pitch)
    ridge=h+pitch*w
    oil=painted('814637' if brown else 'c99137',.595,.8)
    face=painted('692f25' if brown else '734026')
    bar=painted('cabb98' if brown else 'eee8d4')
    iron=solid('Gutter and side rail','444440',.42,.33)
    plaster=solid('Render • cellar','b5b6a6',.73)
    roof=slate('584c44' if brown else '4a4543')
    a.set((x,y,z),(0,0,az))
    a.box((0,0,-.21),(2*l-.12,2*w-.12,2.18),plaster)
    a.box((0,0,(h+.86)*.5),(l*2,w*2,h-.86),oil)
    for side in (-1,1):
        a.face([(side*l,-side*w,h),(side*l,side*w,h),(side*l,0,ridge)],oil)
        for q in np.arange(.92,ridge-.04,.132):
            u=w-max(0,q-h)/pitch
            a.box((side*(l+.018),0,q),(.046,u*2,.137),oil,(0,side*.12,0))
            if q<h:a.box((0,side*(w+.016),q),(l*2,.042,.137),oil,(-side*.14,0,0))
        reach=w+.415
        a.box((0,side*reach*.5,ridge-reach*pitch*.5+.027),
              (2*l+.89,reach/cos(t),.139),roof,(-side*t,0,0))
        for end in (-1,1):
            a.box((end*(l+.382),side*reach*.5,ridge-reach*pitch*.5-.054),
                   (.149,reach/cos(t)+.12,.239),face,(-side*t,0,0))
            a.box((end*(l+.414),side*reach*.5,ridge-reach*pitch*.5+.098),
                   (.093,reach/cos(t)+.16,.054),iron,(-side*t,0,0))
            a.box((end*l,side*w,h*.5+.418),(.138,.161,h-.84),face)
            a.rod((end*(l-.24),side*(w+.096),.173),(end*(l-.24),side*(w+.096),h-.72),.055,iron,7)
            a.rod((end*(l-.24),side*(w+.096),h-.72),(end*(l-.24),side*(w+.437),h-.396),.061,iron,7)
        a.rod((-l-.43,side*(w+.43),h-.396),(l+.43,side*(w+.43),h-.396),.074,iron)
    a.rod((-l-.49,0,ridge+.096),(l+.49,0,ridge+.096),.098,roof)
    a.box((.68,-.23,ridge+.117),(.663,.733,1.824),iron if brown else plaster)
    a.box((.68,-.23,ridge+.993),(.747,.808,.128),iron)
    def pane(u,v,b,s,split=False):
        trim=face if brown else bar
        a.box((u,0,v),(.315+b,.15,s+.298),face)
        a.box((u,-.079,v),(.112+b,.078,s+.114),trim)
        a.box((u,-.132,v),(b,.032,s),window('394142' if v>4 else '49453a'))
        a.box((u,-.123,v-s/2-.097),(b+.34,.254,.072),bar,(.12,0,0))
        a.box((u,-.081,v+s/2+.111),(b+.37,.171,.085),face)
        if split:
            a.box((u,-.162,v),(.057,.038,s),bar)
            a.box((u,-.161,v+s*.109),(b,.037,.052),bar)
        else:
            for side in [-1,1]:
                a.box((u+side*.381*b,-.157,v),(.18*b,.032,s-.047),painted('b0976c'))
    # West dormer. Main pitch passes beneath a shallow projecting roof.
    if brown:
        a.box((-.26,w-.731,h-.181),(4.55,1.98,3.616),oil)
        a.box((-.26,2.56,h+2.391),(4.964,4.461,.158),roof,(-.413,0,0))
        a.box((-.26,4.567,h+1.432),(4.977,.142,.202),face)
        for e in [-1,1]:
            a.box((-.26+2.412*e,2.56,h+2.357),(.162,4.485,.235),face,(-.413,0,0))
            i=-.26+2.267*e
            a.face([(i,.64,h+3.1),(i,.64,h-.1),(i,4.29,h-.1),(i,4.29,h+1.58)],oil)
        a.box((.122,-w-.749,3.004),(7.84,1.61,4.318),oil)
        a.box((.122,-w+.036,6.675),(8.218,6.101,.162),roof,(.532,0,0))
        a.rod((-3.966,-6.649,5.164),(4.21,-6.649,5.164),.073,iron)
        for s in [-1,1]:
            a.box((.122+4.063*s,-w+.036,6.58),(.153,6.147,.216),face,(.532,0,0))
            i=.122+3.898*s
            a.face([(i,-1.69,8.),(i,-1.69,4.51),(i,-5.57,4.51),(i,-5.57,5.749)],oil)
    for side in range(4):
        angle=az+side*pi*.5
        rad=(w,l,w,l)[side]+.055
        a.set((x+rad*sin(angle),y-rad*cos(angle),z),(0,0,angle))
        if side%2:
            for s in [-1,1]:
                if not (side==1 and brown and s<0):
                    pane(s*1.73,2.435,1.039,1.357,not brown)
                pane(s*1.352,5.272,1.017,1.243,not brown)
            if brown:pane(0,7.577,.486,.649)
        elif side==2:
            for j in [-1,1]:
                pane(2.36*j,2.434,1.09,1.286,not brown)
                a.box((j*3.6,.008,.41),(.592,.11,.322),window('292d2c'))
            if brown:
                rad+=.246
                a.set((x+rad*sin(angle),y-rad*cos(angle),z),(0,0,angle))
                for j in [-1,1]:pane(.246+j*1.053,5.254,1.121,1.296)
        else:
            if brown:
                rad+=1.547
                a.set((x+rad*sin(angle),y-rad*cos(angle),z),(0,0,angle))
            for j in [-1,0,1]:pane(j*2.576,2.424,1.263,1.357,True)
        if side==1 and brown:
            a.box((-1.446,-.034,2.074),(1.921,.14,2.402),face)
            a.box((-1.041,-.122,2.043),(1.058,.093,2.364),painted('73402b'))
            a.box((-1.049,-.183,2.45),(.757,.058,1.181),window('48403a'))
            a.box((-2.081,-.145,2.56),(.529,.043,.913),window('57573d'))
            a.box((-3.132,-.075,1.837),(.873,.108,.341),painted('ac2e20'))
            a.box((-1.143,-.736,.845),(2.126,1.52,.283),plaster)
            a.box((.954,.052,.417),(.994,.162,.878),iron)
            for j in range(6):
                a.box((-2.259-.269*j,-.93,.771-j*.156),(.341,1.172,.19),plaster)
            for v in [-.392,-1.483]:
                for u,k in [(-3.709,.027),(-2.156,.934),(-.113,.918)]:
                    a.rod((u,v,k),(u,v,k+.966),.027,iron)
                a.rod((-3.709,v,1.016),(-2.156,v,1.921),.04,iron)
                a.rod((-2.156,v,1.921),(-.113,v,1.921),.04,iron)
    a.set()

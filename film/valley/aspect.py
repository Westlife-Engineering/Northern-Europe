"""Stand colour and rock exposure on sun-facing shoulders and in sheltered gullies."""
import numpy as np
from .terrain import surface,smooth

def aspect(x,y,z):
    from .stone import fb
    active=(y<-1010)&(x>-820)&(x<4790)&(y>-8890)&(z>116)
    result=np.zeros_like(x,dtype='f')
    if not active.any():return result
    u,v,w=x[active],y[active],z[active]
    r=45+69*smooth((-v-1550)/4600)
    a,b=surface(u+r,v),surface(u-r,v)
    c,d=surface(u,v+r),surface(u,v-r)
    # The east-southeast sun sees predominantly the upper shoulders. A dark
    # conifer stand occupies the most sheltered, north-facing gullies below.
    de=(a-b)/(2*r);dn=(c-d)/(2*r)
    g=(.84-.74*de+.52*dn)/np.sqrt(1+de*de+dn*dn)
    ridge=(w-(a+b+c+d)*.25)/r
    q=fb((u+w*.29)/91,(v-.18*w)/115,True)
    sun=smooth((g-.13+q*.058)/.57)
    shade=smooth((ridge+.135+.038*q)/.245)
    drift=fb((u+w*.12)/46,v/40)
    amp=np.clip(-.63+.61*sun+.72*shade+.173*drift,-.61,.86)
    weight=smooth((-v-1030)/748)*smooth((w-110)/220)
    weight*=smooth((u+818)/632)*smooth((4760-u)/790)*smooth((8890+v)/745)
    # Stronger contrast in the wooded stretch near Flåm kyrkje. Diffuse
    # sunlight is broken up by the same gullies as the hanging birches.
    exposure=smooth((-v-1660)/1452)*smooth((w-240)/318)*smooth((1440-w)/349)
    b=fb((v-.27*w)/57,(u-.12*w)/54,True)
    sunlit=np.clip((.84*sun+1.12*shade+.31*b+.17*drift-.79)*1.27,-.84,1.84)
    result[active]=weight*(amp+exposure*(sunlit-amp))
    return result

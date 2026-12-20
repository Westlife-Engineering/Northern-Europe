"""Final wet-slate timing, between the optical grade and the fades."""
import cv2,numpy as np
def clamp(x):return np.clip(x,0.,1.)
def merge(b,g,r):return cv2.merge((b,g,r))
def return_light(rgb,f,amount=.71):
    b,g,r=cv2.split(rgb)
    y=cv2.cvtColor(rgb,cv2.COLOR_BGR2GRAY)
    def smooth(a,b,t):
        v=clamp((t-a)/(b-a))
        return v*v*(3.-2.*v)
    # Emulate diffuse skylight in gorge. Black cutouts in railings do not glow.
    grey=1.-smooth(.028,.153,np.maximum(np.maximum(b,g),r)-np.minimum(np.minimum(b,g),r))
    clear=smooth(.021,.25,y)*smooth(.905,.398,y)
    green=smooth(.019,.108,g-b)*smooth(-.012,.074,g-r)
    lithic=smooth(.015,.088,b-r)
    near=1. if 175<=f<=348 else (smooth(56,140,f) if f<175 else 1.-smooth(442,526,f))
    a=amount*(.265+.735*near)
    v=clear*(.032+.019*grey+.017*green+.016*lithic)*a
    # Retain reflected cool skies in water. Restore the fawn colour of the rock.
    recovery=a*grey*smooth(.12,.292,y)*smooth(.814,.56,y)
    r+=v*1.12+recovery*.013
    g+=v*1.005+recovery*.001
    b+=v*.743-recovery*.008
    return clamp(merge(b,g,r))

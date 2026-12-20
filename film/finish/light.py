"""Print timing after AgX. All coefficients are fixed for a given shot.
Work in the same display-referred floating-point BGR as the online conform.
"""
import cv2
import numpy as np

def print_light(rgb,f):
    west=f<=528
    water=529<=f<=660
    house=661<=f<=872
    high=873<=f<=996
    h,w=rgb.shape[:2]
    def clip(x):return np.clip(x,0.,1.)
    b,g,r=cv2.split(rgb)
    y=cv2.cvtColor(rgb,cv2.COLOR_BGR2GRAY)
    leaves=clip((g-b)*6.)*clip((g-r+.048)*7.43)
    soft=clip((y-.51)*2.381)
    dark=clip((.54-y)*2.068)
    mids=y*(1.-y)*4.
    distant=clip((y-.335)*2.7)*clip((b-r+.031)*7.1)
    # Let wet slate and shadow rock retain detail under cloud cover. The
    # intensity of the correction tails off gently in the darker crevices.
    if west:
        blend=.712*clip(y*3.6+.052)
        delta=-.195
        sat=1.032
    elif water:
        blend=.367
        delta=-.029
        sat=.97
    elif house:
        blend=.589
        delta=-.059
        sat=.986
    elif high:
        blend=.577
        delta=-.064
        sat=.942
    else:
        blend=.514
        delta=-.021
        sat=.969
    # Very mild separation between distant ridges / cool reflected shadows
    # and the small sunlit leaf edges and roof highlights in the last shots.
    d=y*(1.-y)*(delta+(y-.41)*(.378 if west else .228))-.015*leaves*mids
    l=y+d
    sat=sat-.095*leaves
    R=l+(r-y)*sat+.0194*leaves*mids+(soft*.011-dark*.025)*mids
    G=l+(g-y)*sat-.0034*soft+.002*dark
    B=l+(b-y)*sat+(.0243*dark-.019*soft+.014*distant-.012*leaves)*mids
    # Modest scattering strongest at the rim of a bright opening. Do not
    # diffuse the grain of the shale, the spray or the letterforms.
    rv=clip((y-.693)*3.25)**1.74
    lo=cv2.resize(rv,(w//8,h//8),interpolation=cv2.INTER_AREA)
    s=cv2.resize(cv2.GaussianBlur(lo,(0,0),w*.0028),(w,h))
    d=np.maximum(s-rv,0.)*.076*(1.-y)
    return clip(cv2.merge((b+blend*(B+d*.76-b),g+blend*(G+d-g),r+blend*(R+d*1.28-r))))

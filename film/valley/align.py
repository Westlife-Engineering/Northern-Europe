"""Fit a focal length and central ray from 28 sky/stone boundary landmarks.
Manual observations were made on a 1160-pixel study of the upper part of
refs/flam/meadow2/p5.jpg, full-size x=350..2080. The DEM supplies the 3D
ridge line. No reference image is used to generate geometry or colour.
"""
from .ridge import crest,project
from scipy.optimize import least_squares
import numpy as np
contour=np.array([(97,103),(149,98),(201,100),(237,113),(322,123),(344,132),(365,131),(408,144),(455,138),(470,127),(498,127),(548,139),(580,146),(620,162),(653,174),(679,185),(716,204),(746,212),(788,217),(836,226),(866,239),(887,221),(916,214),(940,212),(976,224),(1033,238),(1060,250),(1105,249)])
xs=350+contour[:,0]*1730/1160
ys=contour[:,1]*1730/1160
eye=np.array([82.81,842.,40.47])
def view(k):
    a,b,l=k
    return eye,eye+[a,-1000,b],l
initial=[110.5,26.2,64]
k=initial
for it in range(4):
    us=np.arange(400,2121,7)
    p,_=crest(*view(k),us,width=3840)
    def residual(v):
        x,y=project(p,*view(v),3840,3840/2376)
        return np.interp(xs,x,y)-ys
    print(np.median(abs(residual(k))), k)
    k=least_squares(residual,k,loss='soft_l1',f_scale=6).x
print(np.median(abs(residual(k))), k,view(k),residual(k).round(2))

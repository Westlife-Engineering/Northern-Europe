"""Gravitational and capillary disturbance on the 1/12 m solver grid.
Shared by the offline spray simulation and the Cycles mesh update.
"""
import numpy as np
def sat(a):return np.clip(a,0.,1.)
def phase_at(x,y):
    return .31*np.sin(1.683*x-.713*y)+.243*np.cos(1.528*y+1.426*x)
def undulations(f,x,y,d,u,w,a,phase):
    t=(f-965)/24.
    U=x+1.41*t+.176*np.sin(2.146*x+.471*y+2.02*t)+phase
    V=y-.813*t+.162*np.sin(1.17*x-1.61*y+2.194*t)+phase*.49
    r=.036*np.sin(6.41*U-2.93*V+.283*t)+.033*np.cos(1.16*U-5.88*V+1.871*t)
    r+=.016*np.sin(11.87*U+9.641*V-4.13*t)+.014*np.cos(5.4*U-14.7*V+2.31*t)
    r+=.011*np.sin(17.84*U-7.81*V-1.21*t)*np.cos(V*8.51-6.27*U+1.73*t)
    return r*sat(d*5.3)*(.135+.627*sat(.84*np.hypot(u,w))+1.28*a)

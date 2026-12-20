"""Photographic positions on Flåmsdalsvegen. Azimuth clockwise from grid north."""
from math import sin,cos,radians,tan
from film.valley import height
import os
options=[
    (104.62,212.,-37,-3.,23.),(103.21,217.,-53.,3.,23.),(101.88,222.,-79.,12.,23.),
    (107.7,213.,-42.,-2.,24.),(106.21,219.,-63.,5.,24.),(104.43,225.,-79.,11.,24.),
    (97.32,247.,-147.,-4.,22.),(98.24,242.,-119.,4.,22.), (99.53,237.,-93.,11.,22.),
    (99.9,235.1,-141.,-1.,23.),(101.12,230.,-119.,3.,23.),(102.25,225.,-95.,11.,23.),
    (99.18,233.6,-142.,-4.,24.),(100.15,229.,-111.,5.,24.),(101.31,224.,-90.,12.,24.),
    (102.22,234.,-135.,-.5,24.),(103.41,229.,-114.,5.,24.),(104.54,224.,-88.,11.,24.),
    (106.9,204.,-41.,-5.,22.), (105.29,209.5,-72.,4.,22.),(104.13,214.,-87.,12.,22.)]
def point(x,y,az,tilt,length,z=None):
    if z==None:z=height(x,y)+1.585
    a=radians(az)
    return (x,y,z),(x+100*sin(a),y+100*cos(a),z+100*tan(radians(tilt))),length
def coverage():
    x,y=103.,222.
    return (x,y,height(x,y)+1.59),(x,y,-100.,26.,259.) if os.getenv("WALK")=="study" else (x,y,-88.,48.,152.)
def ease(t,a=0.,b=1.):
    k=max(0,min(1,(t-a)/(b-a)))
    return k**3*(10+k*(-15+6*k))
def stride(f):
    t=(f-721)/24.
    return 1.709*t+.033*sin(t*2.1)+.028*cos(t*1.13)+.074
def take(f):
    if os.getenv('WALK')=='study':return point(*options[min(len(options)-1,max(0,round(f)-661))])
    alt=os.getenv('WALK')=='B'
    t=(f-721)/151.
    phase=stride(f)*3.14159265
    # Person slowing to look up. A gimbal damps most of the step motion.
    run=t*8.419-.836*ease(t,.549,1.25)
    x=105.372-.224*run+.037*sin(phase)+.112*sin(4*t)-(.78 if alt else 0.)
    y=216.745+run+.013*cos(2*phase-.317)-(.992 if alt else 0.)
    z=11.822-.00811*run+1.653-.0145*cos(2*phase)+.004*cos(phase+.51)
    # A central plateau in pan speed avoids a spike in angular velocity
    # across the door and the falls. Ease to a glance at the end.
    a=(t-.02)*6.2831853
    pan=t-.323*(sin(a)+sin(.02*6.2831853))/6.2831853
    az=-35.27-46.645*pan+.049*cos(phase+.356)
    tilt=-1.05+1.017*t+14.39*ease(t,.053,1.02)-.038*cos(phase*2-.63)
    return point(x,y,az,tilt,24.32,z)
def intro(f):
    t=(f-661)/59.
    v=min(t,1.)
    x=130.7-.413*v;y=224.68+.658*v
    z=height(x,y)+.485+.161*ease(v,-.22,1.24)
    return (x,y,z),(84.5,233.28-.071*v,6.898+.283*ease(v,.00,1.213)),32.13

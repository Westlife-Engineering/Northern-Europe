"""Derive the village layout in local metres, from open vector data and DTM.
Run this offline pre-flight step with py312 before building in Blender.
"""
from pathlib import Path
import json,sys,math
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import numpy as np, cv2
import shapely as sh
from shapely.geometry import shape,Point,LineString,box
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from film.valley import height
W=Path('work/flam'); cv2.setNumThreads(2)
data=json.load(open(W/'map.json'))
def geos(key,cl=None):
    for n,d,g in data:
        if n!=key or (cl and d.get('class')!=cl):continue
        for o in sh.get_parts(shape(g)):
            yield d,o

def house_list():
    records=[]
    for d,o in geos('building'):
        if o.geom_type!='Polygon' or o.area<10:continue
        r=o.minimum_rotated_rectangle
        pts=np.array(r.exterior.coords)
        dif=np.diff(pts,axis=0)
        width,length=sorted(np.linalg.norm(dif,axis=1))[:3:2]
        x,y=r.centroid.coords[0]
        if not(-510<x<785 and -1490<y<965) or width<1.5:continue
        dx,dy=dif[np.argmax(np.linalg.norm(dif,axis=1))]
        z=height(x,y)
        angle=math.atan2(dy,dx)%math.pi
        rid=f'{round(o.centroid.x)},{round(o.centroid.y)}'
        records.append([rid,x,y,z,length,width,angle])
    records.sort(key=lambda v:v[0])
    return records

def sample_path(coords,inc=1.):
    x,y=np.asarray(coords).T
    s=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))]
    m=np.r_[True,np.diff(s)>.001]; x,y,s=x[m],y[m],s[m]
    if len(x)<2:return None
    h=np.linspace(0,s[-1],max(2,round(s[-1]/inc)+1))
    return np.column_stack([np.interp(h,s,x),np.interp(h,s,y)])
def roads():
    records=[]
    widths=dict(service=2.8,minor=3.5,tertiary=4.35,track=2.12,path=1.29,trunk=6.66)
    for d,g in geos('transportation'):
        cls=d.get('class')
        if cls not in widths or g.geom_type!='LineString' or g.length<2 or not g.intersects(box(-490,-1450,690,950)):continue
        if d.get('brunnel')=='tunnel':continue
        pts=sample_path(g.coords,1.35)
        if pts is None:continue
        if cls!='path':
            for a in [0,1]:
                s=gaussian_filter1d(pts[:,a],1.18,mode='nearest')
                pts[1:-1,a]=s[1:-1]
        width=widths[cls]
        width=width if cls!='minor' or d.get('surface')!='paved' else 3.85
        if cls=='minor' and 20<pts[0,0]<175 and 200<pts[0,1]<380:width=3.85
        typ='lane' if d.get('surface')=='unpaved' or cls in ('track','path') else 'tarmac'
        if d.get('brunnel')=='bridge':typ='bridge'
        records.append([typ,width,pts.tolist()])
    return records

def railway():
    # Progress in the direction of Myrdal, north to south.
    paths=[g for d,g in geos('transportation','rail') if g.length>75]
    points=np.concatenate([np.array(g.coords) for g in paths])
    points=points[(points[:,1]<975)&(points[:,1]>-1400)&(points[:,0]>-90)]
    points=points[points[:,1].argsort()[::-1]]
    m=np.r_[True,np.hypot(*np.diff(points,axis=0).T)>1.]
    points=points[m]
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(points,axis=0).T))]
    t=np.arange(0,s[-1],.4)
    x,y=CubicSpline(s,points,bc_type='natural')(t).T
    x=gaussian_filter1d(x,10); y=gaussian_filter1d(y,10)
    z=gaussian_filter1d(height(x,y),29)
    # The LiDAR surface includes the ballast. Smooth the roadbed vertically.
    rail=np.column_stack([x,y,z+.12])
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(rail,axis=0),axis=1))]
    return np.column_stack((arc,rail))

def river():
    pts=[]
    for d,g in geos('waterway','river'):
        if d.get('name')!='Flåmselvi':continue
        xy=sample_path(g.coords,2.)
        if xy is None:continue
        z=height(*xy.T)
        pts.append(np.column_stack((xy,gaussian_filter1d(z,6))))
    pts=np.concatenate(pts)
    return pts

def raster(houses,roads,rail,channel):
    # Half-metre spacing, east-positive and north-positive. Cut-outs, ground
    # materials and foliage are sourced from one set of masks.
    X0,Y0=-490,-1450
    w,h=2521,4951
    def xy(v):return np.round(2*(np.asarray(v)[:,:2]-[X0,Y0])).astype(np.int32)
    def blank():return np.zeros((h,w),np.uint8)
    def distance(a):return np.rint(np.clip(cv2.distanceTransform(255-a,cv2.DIST_L2,5)*2,0,255)).astype('u1')
    house=blank();road=blank();line=blank();river=blank();cover=blank()
    for _,x,y,z,a,b,t in houses:
        p=(np.array([(a,b),(a,-b),(-a,-b),(-a,b)])*.5)@np.array([[math.cos(t),math.sin(t)],[-math.sin(t),math.cos(t)]])
        cv2.fillPoly(house,[xy(p+[x,y])],255)
    for k,d,p in roads:cv2.polylines(road,[xy(p)],False,255,max(1,round(d*2)-1))
    cv2.polylines(line,[xy(rail[:,1:3])],False,255,6)
    for d,g in geos('water'):
        if g.geom_type=='Polygon':
            cv2.fillPoly(river,[xy(g.exterior.coords)],255)
            for q in g.interiors:cv2.fillPoly(river,[xy(q.coords)],0)
    for d,g in geos('landcover'):
        if g.geom_type=='Polygon':
            value={'grass':1,'wood':2,'farmland':3,'wetland':4}.get(d.get('class'),0)
            if value:cv2.fillPoly(cover,[xy(g.exterior.coords)],value)
    # Interpolate water surface stations along both banks. The floodplain is
    # steeper upstream. Averaging nearby gauges avoids terracing at bends.
    y,x=np.mgrid[0:h:4,0:w:4]
    X=x*.5+X0;Y=y*.5+Y0
    tree=cKDTree(channel[:,:2])
    ds,idx=tree.query(np.column_stack([X.ravel(),Y.ravel()]),k=10,workers=3)
    inv=np.power(5+ds,-1.5)
    level=(np.sum(channel[idx,2]*inv,axis=1)/inv.sum(axis=1)).reshape(x.shape)
    level=gaussian_filter1d(gaussian_filter1d(level,1.95,axis=1),1.95,axis=0)
    level=(level+.29).astype('f')
    cl=np.zeros_like(river);cv2.polylines(cl,[xy(channel[np.argsort(channel[:,1])])],False,255,2)
    flood=distance(river)
    np.savez(W/'surface.npz',house=distance(house),road=distance(road),track=distance(line),water=flood,river=river,cover=cover,level=level)
    im=np.zeros((h,w,3),np.uint8)
    im[:,:,:]=[136,159,127];im[cover==2]=[73,115,73];im[cover==3]=[119,195,190]
    im[river>0]=[162,118,55];im[road>0]=[214,227,235];im[house>0]=[50,50,161];im[line>0]=[20,20,20]
    cv2.imwrite(str(W/'plan.png'),im[::-1])

if __name__=='__main__':
    h=house_list();r=roads();rail=railway();water=river()
    print('Houses, roads, track metres, water stations',len(h),len(r),rail[-1,0],water.shape,flush=True)
    json.dump(dict(houses=h,roads=r),open(W/'district.json','w'),ensure_ascii=False)
    np.save(W/'alignment.npy',rail)
    raster(h,r,rail,water)

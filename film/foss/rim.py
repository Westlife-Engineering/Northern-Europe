"""Broken upper face of the buttress directly below the observation point."""
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates
from prepare import root,ramp,n,dump
from shoulder import line,field
rng=np.random.default_rng(42043)
def joint(u,v,scale):
 # Neighbouring columns weather at different rates and separate along
 # their common boundary. The narrow gaps are deeper than the softer faces.
 x=u/scale
 y=v/(2.37*scale)
 a,b=np.meshgrid(np.arange(x.min()-2.,x.max()+3.),np.arange(y.min()-2.,y.max()+3.))
 pts=np.c_[a.ravel(),b.ravel()]
 pts+=rng.uniform(-.47,.47,pts.shape)
 d,i=cKDTree(pts).query(np.c_[x.ravel(),y.ravel()],2)
 delta=(d[:,1]-d[:,0]).reshape(x.shape)
 split=ramp(.158,.009,delta)
 term=ramp(.30,.069,delta)
 age=rng.uniform(0.,1.,len(pts))[i[:,0]].reshape(x.shape)
 rise=(.44+.56*age)*(.49+.51*ramp(.0,.228,delta))-.12*split-.11*term
 return split,rise

def skin():
 g=np.load(root/'cut.npz')
 x,t=np.meshgrid(np.linspace(-7.,17.02,602),np.linspace(2.23,10.9,318))
 y=line(x)+t
 ij=[np.interp(u,g[k],np.arange(len(g[k]))) for u,k in [(y,'ys'),(x,'xs')]]
 raw=np.stack([map_coordinates(z,ij,order=1) for z in g['co'].transpose(2,0,1)],2)
 x,y,z=raw.copy().transpose(2,0,1)
 # Gently inclined foliation, locally fractured and oxidized.
 p=x+.163*(z-240)+.29*y
 q=z-.094*x+.213*y
 coarse=n(p*.68,q*.31,z*.21)
 breccia=n(x*4.31,y*4.09,z*3.27)
 tiny=n(x*16.28,y*17.8,z*14.27)
 a=p+.114*coarse+.038*breccia+.01*tiny
 b=q+.21*n(p*.84,q*.4,y*.52)+.067*breccia
 low,beds=joint(a,b,1.62)
 high,seams=joint(a-.187*q,b+.23*p,.438)
 scan=field('rock_surface',p,-q,1.9)
 scale=ramp(-7.,-5.71,x)*ramp(17.,15.91,x)*ramp(10.78,9.1,t)
 d=t-(3.96+.6*np.sin(.43*x)+.34*n(x*.29,y*.33,x*0+.5))
 scale*=ramp(-.56,.23,d)
 weight=ramp(.21,.88,scale)
 gap=np.maximum(low,.57*high)
 offset=(.119+.422*beds+.145*seams+.073*coarse+.033*breccia+.017*scan+.0047*tiny)
 offset=offset*scale-.31*(1.-weight)
 co=raw.copy()
 co[:,:,1]+=offset
 co[:,:,0]+=weight*(.19*offset+.034*coarse+.018*breccia)
 co[:,:,2]+=offset*.53+.01*weight*scan
 m,k=x.shape
 i=np.arange(m*k).reshape(m,k)[:-1,:-1]
 faces=np.stack([i,i+1,i+k+1,i,i+k+1,i+k],2)
 dump('rim',dict(co=co.astype('f').reshape(-1,3),faces=faces.astype('i').reshape(-1,3),joint=gap.ravel().astype('f')))
 # Only outward-facing ledges can host a carpet of heath and mountain sorrel.
 normal=np.cross(np.gradient(co,axis=1),np.gradient(co,axis=0))
 normal=normal/np.maximum(np.linalg.norm(normal,axis=2,keepdims=True),1e-8)
 keep=(weight>.99)&(normal[:,:,2]>.411)&(normal[:,:,1]>.12)&(z>226.3)
 keep&=(rng.random(x.shape)<(.062+.073*coarse)*ramp(226.3,239.7,z))
 plant=co[keep]
 radius=rng.uniform(.83,2.33,len(plant))
 plant[:,2]-=.014*radius
 scale=radius[:,None]*rng.uniform(.77,1.21,plant.shape)
 spin=rng.uniform(-1.,1.,plant.shape)*[.31,.31,3.14]
 types=rng.integers(37,45,len(plant))
 return plant,scale,spin,types

if __name__=='__main__':print('plants',len(skin()[0]))

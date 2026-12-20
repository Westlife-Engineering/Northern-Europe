"""Higher-resolution crop around the snow gullies visible from Flåm station."""
from .dtm import np,xy2tile,cv2,map_coordinates,R,W
import sys
# 4 m samples surround a 3.5 x 3.5 km subregion of the distant headwall.
X0,X1,Y0,Y1=-64,3552,-8832,-5216
STEP=4
def build(listonly=False):
    x=np.array([X0,X1,X1,X0])
    y=np.array([Y0,Y0,Y1,Y1])
    a,b=xy2tile(x,y,14)
    x0,x1=int(a.min()-.003),int(a.max()+.003)
    y0,y1=int(b.min()-.003),int(b.max()+.003)
    blocks=[]
    for iy in range(y0,y1+1):
        row=[]
        for ix in range(x0,x1+1):
            src=R/f'14_{ix}_{iy}.webp'
            if listonly:
                if not src.exists():print(f'https://tiles.mapterhorn.com/14/{ix}/{iy}.webp {src}')
                continue
            im=cv2.imread(str(src)).astype('f')
            row.append(im[:,:,2]*256+im[:,:,1]+im[:,:,0]/256-32768)
        if not listonly:blocks.append(np.concatenate(row,axis=1))
    if listonly:return
    h=np.concatenate(blocks,axis=0)
    xx,yy=np.meshgrid(np.arange(X0,X1+STEP,STEP),np.arange(Y0,Y1+STEP,STEP))
    u,v=xy2tile(xx,yy,14)
    out=map_coordinates(h,[(v-y0)*512-.5,(u-x0)*512-.5],order=1)
    print('summit',out.min(),out.max(),out.shape)
    np.save(W/'summit.tmp.npy',out)
    (W/'summit.tmp.npy').replace(W/'summit.npy')
if __name__=='__main__':build('list' in sys.argv)

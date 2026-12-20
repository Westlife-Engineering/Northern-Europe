"""Predict centreline motion on the 4K review crops at fixed camera pose."""
from math import cos, sin, radians
import json
from pathlib import Path
import sys
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'film'),str(ROOT/'film/foss')]
from falls import flow, proof
from placement import MAIN, SIDE
from scene import shot


def projected(camera,region,path):
    loc,az,el,lens=camera
    az,el=radians(az),radians(el)
    front=np.array([sin(az)*cos(el),cos(az)*cos(el),sin(el)])
    right=np.array([cos(az),-sin(az),0])
    up=np.array([-sin(az)*sin(el),-cos(az)*sin(el),cos(el)])
    xyz,t,_,_=path
    # The camera remains fixed for one 1/24 s interval. This is comparable to
    # apparent displacement after fitting a homography to stationary rocks.
    def project(times):
        points=np.column_stack([np.interp(times,t,q) for q in xyz.T])-loc
        xy=points@np.column_stack([right,-up])
        return np.array([1920.,1080.])+(lens*3840/36)*xy/(points@front)[:,None]
    h=np.arange(t[0],t[-1]-1/24,.01)
    p,q=project(h),project(h+1/24)
    a,b,c,d=proof.REGIONS[region]
    use=(p[:,0]>=a+30)&(p[:,1]>=b+30)&(p[:,0]<c-30)&(p[:,1]<d-30)
    return np.column_stack([p[use]-[a,b],q[use]-p[use]])


def main():
    folder=Path(sys.argv[sys.argv.index('--')+1])
    paths=[flow.main_path(MAIN,384),flow.side_path(SIDE,650)]
    lines={}
    for region in ('lip','chute','pool','shelf','feeder'):
        for file in (folder/region).glob('[0-9][0-9][0-9][0-9].png'):
            metadata=file.with_suffix('.view.json')
            if metadata.exists():
                view=json.loads(metadata.read_text())
                if view['width']!=3840:continue
                camera=view['shot']
            else:
                camera=shot(int(file.stem))
            line=projected(camera,region,paths[region in ('shelf','feeder')])
            lines[f'{region}_{file.stem}']=line
    (folder/'qa').mkdir(exist_ok=True)
    np.savez_compressed(folder/'qa'/'centerline.npz',**lines)
    print('Computed fixed-camera motion for',len(lines),'crops.')


if __name__=='__main__':
    main()

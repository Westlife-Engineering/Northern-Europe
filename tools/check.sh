#!/bin/bash
set -euo pipefail
source tools/env.sh
df -h .
nvidia-smi --query-gpu=index,name,memory.free,utilization.gpu --format=csv
blender --version | sed -n 1p
ffmpeg -version | sed -n 1p
py312 - <<'PY'
from pathlib import Path
import cv2,numpy,scipy,rasterio,pymupdf,shapely,pyproj
v=cv2.VideoCapture('private/voringsfossen.mp4')
assert v.isOpened() and v.read()[0]
print('Reference:',v.get(3),v.get(4),v.get(7))
for p in Path('refs').glob('*.pdf'):
 with pymupdf.open(p) as pdf: print(p,len(pdf))
for p in ['refs/dem60','refs/dem6']:
 with rasterio.open(p) as ds:
  print(p,ds.bounds,ds.crs,ds.read(1,out_shape=(16,16)).shape)
PY
echo "No production jobs launched."

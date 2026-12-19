#!/bin/bash
set -euo pipefail
source tools/env.sh
df -h .
nvidia-smi --query-gpu=index,name,memory.free,utilization.gpu --format=csv
blender --version | sed -n 1p
ffmpeg -version | sed -n 1p
py312 - <<'PY'
import cv2,numpy,scipy,rasterio,pymupdf,shapely,pyproj
v=cv2.VideoCapture('private/voringsfossen.mp4')
assert v.isOpened() and v.read()[0]
print('Reference:',v.get(3),v.get(4),v.get(7))
PY
if nvidia-smi --query-gpu=memory.free,utilization.gpu --format=csv,noheader,nounits | awk -F, '$1+0>10500 && $2+0<5 {ok=1} END{exit !ok}'; then
 render -t 1 --python-expr 'import bpy;print(bpy.context.scene.cycles.device)'
fi
echo "No production jobs launched."

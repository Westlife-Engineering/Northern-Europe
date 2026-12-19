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
 render -t 2 --python-expr 'import bpy; s=bpy.context.scene; assert s.cycles.device=="GPU"; s.cycles.samples=2; s.render.resolution_percentage=100; s.render.resolution_x=96; s.render.resolution_y=64; s.render.filepath="//work/probe.png" if bpy.data.filepath else __import__("os").path.abspath("work/probe.png"); bpy.ops.render.render(write_still=True)' | tail -8
 py312 -c 'import cv2; a=cv2.imread("work/probe.png"); assert a.shape[:2]==(64,96) and a.std()>2; print("CUDA frame OK")'
fi
echo "No production jobs launched."

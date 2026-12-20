#!/bin/bash
# Verify the editable Blender snapshots by rendering independently on CPU.
set -euo pipefail
source tools/env.sh
export CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=1 OIDN_NUM_THREADS=3
dir="${GALLERY:-work/gallery}"
mkdir -p "$dir/test"
for f in "$dir"/????-*.blend;do
  frame=$(basename "$f"|cut -c1-4)
  if [[ -s "$dir/test/$frame.png" ]];then continue;fi
  export DEST="$PWD/$dir/test/$frame.png"
  echo "$(date -u +%T) CPU proof $frame"
  nice -n 15 blender -b --factory-startup --disable-autoexec "$f" --python-exit-code 5 -t 3 --python-expr '
import os,bpy
s=bpy.context.scene
s.render.resolution_x,s.render.resolution_y=768,432
s.cycles.device="CPU"
s.cycles.samples=6
s.cycles.use_adaptive_sampling=False
s.cycles.denoising_use_gpu=False
s.render.image_settings.color_depth="8"
s.render.filepath=os.environ["DEST"]
assert not [i.name for i in bpy.data.images if i.users and i.source=="FILE" and not i.packed_file]
bpy.ops.render.render(write_still=True)
' >"$dir/logs/$frame-render.log" 2>&1
  test -s "$DEST"
done

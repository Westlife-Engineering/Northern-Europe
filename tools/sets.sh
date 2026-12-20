#!/bin/bash
# Single-frame inspection copies. Reopening in an independent process also
# checks that the required textures and displacement data have been packed.
set -eu
source tools/env.sh
export CUDA_VISIBLE_DEVICES="" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3
source film/finish/branch.sh
export CHUTE FELL
dir="${GALLERY:-work/gallery}"
mkdir -p "$dir/logs"
for f in "$@";do
    test "$(df -Pk . | awk 'NR==2{print $4}')" -gt 52428800
    flags=(-b --factory-startup --disable-autoexec --python-exit-code 5 -t 3 -P film/finish/setpiece.py -- "$f" "$dir" --walk "${WALK_SRC:-walk23}")
    echo "$(date -u +%T) Scene $f"
    nice -n 13 blender "${flags[@]}" >"$dir/logs/$f-save.log" 2>&1
    nice -n 13 blender "${flags[@]}" --check >"$dir/logs/$f-open.log" 2>&1
    grep VERIFIED "$dir/logs/$f-open.log"
done

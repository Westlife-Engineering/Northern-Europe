#!/bin/bash
set -eu
source tools/env.sh
export HOME=$PWD/.local/home
: "${CUDA_VISIBLE_DEVICES:?Please choose an idle GPU explicitly}"
export OIDN_NUM_THREADS=4 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4
B=$PWD/.local/runtime/blender-5.2.6-linux-x64
D=$PWD/.local/root
LD="$D/lib/x86_64-linux-gnu/ld-linux-x86-64.so.2"
LP="$B/lib:$D/lib/x86_64-linux-gnu:$D/usr/lib/x86_64-linux-gnu:/lib/x86_64-linux-gnu:/usr/lib/x86_64-linux-gnu"
export BLENDER_SYSTEM_RESOURCES="$B/5.2"
export BLENDER_SYSTEM_SCRIPTS="$B/5.2/scripts"
export BLENDER_SYSTEM_PYTHON="$B/5.2/python"
export BLENDER_SYSTEM_DATAFILES="$B/5.2/datafiles"
export OCIO="$B/5.2/datafiles/colormanagement/config.ocio"
exec "$LD" --library-path "$LP" "$B/blender" -b --factory-startup --disable-autoexec --python-exit-code 5 -P .local/runtime/cuda.py "$@"

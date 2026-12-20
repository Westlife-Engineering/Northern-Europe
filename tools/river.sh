#!/bin/bash
# Reconstruct the local 16 by 10.667 m section for the low river close-up.
set -eu
source tools/env.sh
export CUDA_VISIBLE_DEVICES="$1" OPENBLAS_NUM_THREADS=1
nvidia-smi -i "$1" --query-gpu=memory.free,utilization.gpu --format=csv,noheader,nounits |awk -F, '$1+0>=10400 && $2+0<=5 {ok=1} END{exit !ok}' || { echo 'Card occupied';exit 3; }
mkdir -p work/river/cache
tools/render.sh -t 4 -P film/river/layout.py > work/river/export.log 2>&1
/usr/local/cuda/bin/nvcc -O3 --use_fast_math -arch=sm_75 -std=c++14 film/river/shoal.cu -o work/river/shoal
(cd work/river && ./shoal >solve.log)
py312 film/river/eddy.py > work/river/eddy.log
py312 film/river/spray.py > work/river/drops.log
py312 -m film.river.rollers > work/river/rollers.log

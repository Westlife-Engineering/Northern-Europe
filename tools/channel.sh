#!/bin/bash
set -eu
source tools/env.sh
export CUDA_VISIBLE_DEVICES="$1" OPENBLAS_NUM_THREADS=1
nvidia-smi -i "$1" --query-gpu=memory.free,utilization.gpu --format=csv,noheader,nounits |awk -F, '$1+0>=10400 && $2+0<=5 {ok=1} END{exit !ok}' || { echo 'Card occupied';exit 3; }
if [[ ! -f work/flam/channel2/in.f32 || film/flam/hydro.py -nt work/flam/channel2/in.f32 ]];then py312 film/flam/hydro.py;fi
/usr/local/cuda/bin/nvcc -O3 --use_fast_math -arch=sm_75 -std=c++14 film/flam/current.cu -o work/flam/channel2/current
cd work/flam/channel2
./current >solve.log
tail solve.log
cd "$FILM_ROOT"
py312 -m film.flam.breakers > work/flam/breakers.log
tail work/flam/breakers.log

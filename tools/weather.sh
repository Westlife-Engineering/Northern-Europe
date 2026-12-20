#!/bin/bash
set -eu
source tools/env.sh
export CUDA_VISIBLE_DEVICES="$1"
nvidia-smi -i "$1" --query-gpu=memory.free,utilization.gpu --format=csv,noheader,nounits |awk -F, '$1+0>=10400 && $2+0<=5 {ok=1} END{exit !ok}' || { echo 'Card occupied';exit 3; }
mkdir -p work/flam/weather
/usr/local/cuda/bin/nvcc -O3 --use_fast_math -arch=sm_75 -std=c++14 film/flam/weather.cu -o work/flam/weather/cloud
cd work/flam/weather
./cloud "${2:-8192}" "${3:-144}" "${4:-5860}" "${5:--1870}"
py312 ../../../film/flam/sky.py --test

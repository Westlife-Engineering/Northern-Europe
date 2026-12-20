#!/bin/bash
set -eu
source tools/env.sh
export CUDA_VISIBLE_DEVICES="$1"
nvidia-smi -i "$1" --query-gpu=memory.free,utilization.gpu --format=csv,noheader,nounits |awk -F, '$1+0>=10400 && $2+0<=5 {ok=1} END{exit !ok}' || { echo 'Card occupied';exit 3; }
mkdir -p work/flam/parting
sed 's/\.64f,-\.55f,\.864f/.495f,-.621f,.827f/' film/flam/weather.cu >work/flam/parting/weather.cu
cd work/flam/parting
/usr/local/cuda/bin/nvcc -O3 --use_fast_math -arch=sm_75 -std=c++14 weather.cu -o weather
./weather "${2:-8192}" "${3:-161}" "${4:-6250}" "${5:--2300}"
sed -e 's/2270\*\.64\/\.864/2270*.495\/.827/' -e 's/2270\*\.55\/\.864/2270*.621\/.827/' ../../../film/flam/sky.py >pack.py
py312 pack.py --test

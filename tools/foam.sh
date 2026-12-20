#!/bin/bash
# Compare the two shot-specific troublesome crests, 61 frames apart.
set -eu
source tools/env.sh
export CUDA_VISIBLE_DEVICES="$1" OPENBLAS_NUM_THREADS=1
name="$2"; width="${3:-3840}";spp="${4:-26}"
out=work/river/"$name"
mkdir -p "$out"
nvidia-smi -i "$1" --query-gpu=memory.free,utilization.gpu --format=csv,noheader,nounits |awk -F, '$1+0>=10400 && $2+0<=5 {ok=1} END{exit !ok}' || { echo 'Card occupied';exit 3; }
tools/render.sh -t 4 -P film/river/main.py -- --start 572 --end 633 --step 61 --width "$width" --samples "$spp" --out "$out" >"$out/log-$1" 2>&1
tail -9 "$out/log-$1"

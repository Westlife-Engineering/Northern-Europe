#!/bin/bash
set -e
source tools/env.sh
export CUDA_VISIBLE_DEVICES="$1" OPENBLAS_NUM_THREADS=1
s="$2";out="work/flam/$s";frames="$3";width="${4:-960}";samples="${5:-5}"
mkdir -p "$out"
nvidia-smi -i "$1" --query-gpu=memory.free,utilization.gpu --format=csv,noheader,nounits |awk -F, '$1+0>=10000 && $2+0<=5 {ok=1} END{exit !ok}' || { echo 'Card occupied';exit 3; }
tools/render.sh -t 4 -P film/flam/main.py -- --frames "$frames" --width "$width" --samples "$samples" --out "$out" >"$out/log-$1" 2>&1 || tail -25 "$out/log-$1"
grep -E 'Valley ready|ready|Completed|Error' "$out/log-$1"|tail -15

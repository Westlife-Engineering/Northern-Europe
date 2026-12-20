#!/bin/bash
# Same picture and title pipeline as the 4K print, no transcoding.
set -euo pipefail
source tools/env.sh
export CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
out=work/review/print-stills
plan="${1:-print}"
opts=()
if [[ "${2:-}" != finish ]];then opts=(--present --skip);fi
nice -n 12 py312 -m film.finish.online "$plan" --width 3840 --style 7 --heading 0 \
  --list 29,106,132,175,342,388,415,528,577,706,721,742,775,795,869,917,997,1129 \
  --save "$out" --workers "${PROOF_WORKERS:-2}" "${opts[@]}"

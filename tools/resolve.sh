#!/bin/bash
# Feed the chosen negatives into the grader as each pair of full-frame
# and regional exposures is ready. Run in three independent jobs.
set -euo pipefail
source tools/env.sh
source film/finish/branch.sh
export CUDA_VISIBLE_DEVICES='' OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
args=()
if [[ -n "${FELL:-}" && "$1" == 1 ]];then args=(--fell "$FELL");fi
nice -n 7 py312 film/finish/shore.py v6 "$1" "$2" --chute "$CHUTE" "${args[@]}" --watch

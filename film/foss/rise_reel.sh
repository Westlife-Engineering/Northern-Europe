#!/usr/bin/env bash
# Two cuts and a full handoff from the impact pool to the distant view.
set -euo pipefail
source tools/env.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
dir=work/foss/rise36
out=work/foss/compare
mkdir -p "$out"
for pair in '158 28 turn' '340 20 cut' '386 60 rise';do
 read -r first count name <<< "$pair"
 last=$(printf '%04d' "$((first+count-1))")
 if test -f "$dir/$last.png";then
  ffmpeg -loglevel error -threads 2 -framerate 24 -start_number "$first" -i "$dir/%04d.png" -frames:v "$count" -vf format=yuv420p -filter_threads 2 -threads 3 -crf 14 -y "$out/$name-36.mp4"
 fi
done
py312 film/foss/proof.py rise36 --interval 3
py312 film/foss/verify_motion.py walk27 rise36
py312 film/foss/gorge_proof.py v36

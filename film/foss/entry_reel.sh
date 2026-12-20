#!/usr/bin/env bash
set -euo pipefail
source tools/env.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2
for pair in "1 29 approach" "38 12 turn" "99 24 lean";do
 read -r first count name <<< "$pair"
 last=$(printf '%04d' "$((first+count-1))")
 if test -f "work/foss/walk27/$last.png";then
 ffmpeg -loglevel error -threads 2 -framerate 24 -start_number "$first" -i work/foss/walk27/%04d.png -frames:v "$count" -vf format=yuv420p -filter_threads 2 -threads 3 -crf 14 -y work/foss/compare/"$name"-27.mp4
 fi
done
py312 film/foss/proof.py walk27 --interval 3
py312 film/foss/entry_proof.py v27uhd

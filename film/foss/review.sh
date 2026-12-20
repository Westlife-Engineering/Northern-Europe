#!/usr/bin/env bash
# Local diagnostics only. Do not publish private reference frames or comparison sheets.
set -euo pipefail
source tools/env.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3
py312 film/foss/proof.py v21entry --interval 3
py312 film/foss/proof.py v22cuts --interval 3
for pair in 'v21entry 1 36 entry-v21' 'v22cuts 102 23 rail-v22' 'v22cuts 162 25 shot2-v22' 'v22cuts 338 20 shot3-v22'; do
 read -r version start count label <<< "$pair"
 ffmpeg -hide_banner -loglevel error -threads 2 -framerate 24 -start_number "$start" \
   -i work/foss/"$version"/%04d.png -frames:v "$count" -vf format=yuv420p \
   -filter_threads 2 -threads 3 -crf 15 -y work/foss/compare/"$label".mp4
done
py312 film/foss/inspection.py
py312 film/foss/compare.py rev23 --from v20 v22cuts v20uhd28 v22uhd28 v23uhd28

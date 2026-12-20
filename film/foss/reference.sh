#!/usr/bin/env bash
# Private HLG contact frames for local comparison. Never used as scene input.
set -euo pipefail
source tools/env.sh
mkdir -p work/foss/compare/hlg
ffmpeg -loglevel error -threads 3 -i private/voringsfossen.mp4 \
  -vf 'fps=1,zscale=transfer=linear:npl=1000,format=gbrpf32le,zscale=primaries=bt709,tonemap=tonemap=mobius:param=0.30:desat=1.7:peak=1.6,zscale=transfer=bt709:matrix=bt709:range=limited,format=yuv420p' \
  -filter_threads 3 -start_number 0 -threads 2 -q:v 2 -y work/foss/compare/hlg/p%02d.jpg

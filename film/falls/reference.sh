#!/bin/bash
# Run from the project root. Local inspection only.
set -euo pipefail
source tools/env.sh
mkdir -p work/falls/compare/hlg
ffmpeg -loglevel error -threads 3 -ss 20 -i private/voringsfossen.mp4 \
  -vf 'fps=1,zscale=transfer=linear:npl=1000,format=gbrpf32le,zscale=primaries=bt709,tonemap=tonemap=mobius:param=0.30:desat=1.7:peak=1.6,zscale=transfer=bt709:matrix=bt709:range=limited,format=yuv420p' \
  -filter_threads 3 -start_number 20 -threads 2 -q:v 2 -y work/falls/compare/hlg/p%02d.jpg

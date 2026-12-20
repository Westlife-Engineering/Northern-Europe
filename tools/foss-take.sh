#!/bin/bash
set -eu
source tools/env.sh
version=$1 target=$2 first=$3 last=$4 block=$5
shift 5
export DRIVER="$PWD/work/foss/archive/$version/film/foss/main.py" SHUTTER=.245 FOSS_GPU_DENOISE=1
test -f "$DRIVER"
tools/frames.sh foss "$target" "$first" "$last" 3840 28 "$block" "$@"

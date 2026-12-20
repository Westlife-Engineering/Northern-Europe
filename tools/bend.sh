#!/bin/bash
# Screen extents computed from moving geometry. Each take has a fixed block size.
set -euo pipefail
source tools/env.sh
zone=$1 card=$2
export DRIVER=film/finish/shore.py FOSS_GPU_DENOISE=1 SHUTTER=.245
unset SEAM_LOCAL SEAM_CPU DIAG FOSS_BANKS CHUTE_CPU CHUTE_RAYS FELL_CPU
export SEAM=v6
if [[ "$zone" == "chute" ]]; then
    export SPLASH=chute
    source film/finish/branch.sh
    export CHUTE
    for s in "${BREAKS[@]}";do
        IFS='-' read -r start stop <<<"$s"
        tools/frames.sh foss "${GRAFT:-work/master}"/spray "$start" "$stop" 3840 28 9 "$card"
    done
elif [[ "$zone" == "fell" ]];then
    export SPLASH=fell
    source film/finish/branch.sh
    export FELL
    for s in "${RIDGES[@]}";do
        IFS='-' read -r start stop <<<"$s"
        tools/frames.sh foss "${GRAFT:-work/master}"/mount "$start" "$stop" 3840 28 9 "$card"
    done
else
    export SPLASH=seam
    case "$zone" in
        lip) a=175;b=263;n=10;;
        field) a=1;b=86;n=11;;
        rail) a=87;b=174;n=11;;
        tilt) a=349;b=508;n=10;;
        *) exit 2;;
    esac
    tools/frames.sh foss "${GRAFT:-work/master}"/insert "$a" "$b" 3840 28 "$n" "$card"
fi

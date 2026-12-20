#!/bin/bash
# Successive queues claim unfinished blocks, sharing all final tasks.
set -euo pipefail
source tools/env.sh
card=$1
unset FLOWERS WALK FLAM_SKY SHUTTER RIFFLE
case "$card" in
    0|3) jobs='lip rail chute tilt walk field fell';;
    6|7) jobs='fell lip rail chute tilt walk field';;
    9|5) jobs='chute tilt rail lip walk field fell';;
    *) jobs='walk lip chute tilt rail field fell';;
esac
for zone in $jobs;do
    case "$zone" in
        walk) WALK=A FLAM_SKY=5 DRIVER=work/takes/walk23/film/flam/main.py tools/frames.sh flam work/master/turn23 751 872 3840 34 6 "$card";;
        *) tools/bend.sh "$zone" "$card";;
    esac
done

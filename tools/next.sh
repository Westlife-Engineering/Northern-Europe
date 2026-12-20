#!/bin/bash
# Short local queue. Wait for the given owner of a frame range to exit,
# not only the gap in VRAM allocation between two consecutive render blocks.
set -eu
source tools/env.sh
job="$1"
shift
while [[ -d "/proc/$job" ]]; do
    cmd=$(ps -p "$job" -o stat=,args= || true)
    [[ $cmd == *"tools/frames.sh "* && $cmd != Z* ]] || break
    sleep 4
done
exec tools/ready.sh "$@"

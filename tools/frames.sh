#!/bin/bash
# Start locally, after checking that the chosen GPU indices are available.
# tools/frames.sh river work/river/reel 529 660 768 5 12 4 5 6
set -eu
source tools/env.sh
segment=$1 out=$2 lo=$3 hi=$4 width=$5 samples=$6 block=$7
shift 7
test "$#" -gt 0
driver=${DRIVER:-"film/$segment/main.py"}
extra=()
if [[ -n "${SHUTTER:-}" ]];then extra+=(--shutter "$SHUTTER");fi
if [[ -n "${LOD:-}" ]];then extra+=(--lod "$LOD");fi
mkdir -p "$out/logs"
free_card() {
    local row
    row="$(nvidia-smi -i "$1" --query-gpu=memory.free,utilization.gpu --format=csv,noheader,nounits)"
    echo "$row" | awk -F, '$1+0>=10400 && $2+0<=5 {ok=1} END{exit !ok}'
}
check_disk() {
    df -Pk . | awk 'NR==2 && $4>50331648 {ok=1} END{exit !ok}'
}
render_blocks() {
    local card=$1 a b f frame missing name rc fail=0
    export CUDA_VISIBLE_DEVICES="$card" OPENBLAS_NUM_THREADS=1
    for ((a=lo; a<=hi; a+=block)); do
        b=$((a+block-1)); if ((b>hi));then b=$hi;fi
        missing=-1
        for ((f=a;f<=b;f++));do
            frame=$(printf '%s/%04d.png' "$out" "$f")
            if [[ ! -s $frame ]];then missing=$f;break;fi
        done
        if ((missing==-1));then continue; fi
        name="$out/logs/$a"
        if ! mkdir "$name.lock" 2>/dev/null;then continue;fi
        trap 'rmdir "$name.lock" 2>/dev/null || true' EXIT
        if ! check_disk;then echo "Disk space low at block $a";return 4;fi
        if ! free_card "$card";then
            sleep 3
            if ! free_card "$card";then echo "Card $card busy. Deferred frames at $a";return 3;fi
        fi
        echo "$(date -u +%T) GPU $card $segment $missing–$b"
        if tools/render.sh -t 4 -P "$driver" -- "${extra[@]}" --start "$missing" --end "$b" --step 1 --width "$width" --samples "$samples" --out "$out" >"$name-$card.log" 2>&1; then
            echo "$(date -u +%T) GPU $card done $b"
        else
            rc=$?
            echo "$(date -u +%T) GPU $card failed code $rc at $name"
            tail -18 "$name-$card.log"
            return "$rc"
        fi
        rmdir "$name.lock"
        trap - EXIT
    done
}
pids=()
for card in "$@"; do
    # The utilization counter includes the previous render after process
    # exit. Allow the device to settle and confirm free memory once more.
    if ! free_card "$card"; then sleep 4; fi
    if free_card "$card"; then
        render_blocks "$card" &
        pids+=($!)
    else echo "Skipped occupied GPU $card";fi
done
rc=0
for p in "${pids[@]}"; do wait "$p" || rc=1; done
printf 'Frames %s to %s, %s present in %s\n' "$lo" "$hi" "$(find "$out" -maxdepth 1 -name '????.png' |wc -l)" "$out"
exit "$rc"

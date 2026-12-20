#!/bin/bash
# Validate the delivered edition. Use --watch while the final reels are printing.
set -euo pipefail
source tools/env.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=''
dir=work/finish/release
out=work/review/readback
mkdir -p "$out"
options=("$dir" print work/finish/print work/score/mix7.wav "$out")
watch=${1:-direct}
ready() {
    local m="$dir/Impressions-of-Norway_$1"
    if [[ "$watch" == --watch ]]; then while [[ ! -s "$m" ]];do sleep 6;done;fi
    test -s "$m"
}
ready 4K-ProRes.mov
date -u
(
    if [[ "$watch" == --watch ]];then
        until [[ $(find work/review/print-stills -name '????.png'|wc -l) -eq 18 ]];do sleep 8;done
    fi
    nice -n 11 py312 tools/printcheck.py >"$out/samples.log" 2>&1
) &
samples=$!
if [[ "$watch" == --watch ]];then
    until [[ $(find work/finish/print -name '????.png'|wc -l) -eq 1200 ]];do sleep 8;done
fi
nice -n 10 py312 tools/readback.py "${options[@]}" --reels "$dir/reels" --only 4K-ProRes.mov
date -u
jobs=("$samples")
for name in 1080p.mp4 4K-HEVC.mp4;do
    (
        ready "$name"
        nice -n 10 py312 tools/readback.py "${options[@]}" --only "$name"
    ) &
    jobs+=($!)
done
result=0
for p in "${jobs[@]}"; do wait "$p" || result=1;done
if [[ "$result" == 0 ]];then echo 'Master, players, timing, audio and native stills checked.';fi
date -u
exit "$result"

#!/bin/bash
# Rebuild selected animation in a *new* output tree, using the project's existing
# geometry, texture and motion caches. Pick the free GPU(s) explicitly.
set -euo pipefail
source tools/env.sh
if (( $# < 2 ));then echo 'Usage: tools/retake.sh PRINT_NAME CARD [CARD ...]' >&2;exit 2;fi
id=$1;shift
[[ "$id" =~ ^[A-Za-z0-9_-]+$ ]] || exit 2
for card in "$@";do [[ "$card" =~ ^[0-9]+$ ]] || exit 2;done
test "$(printf '%s\n' "$@" |sort -u | wc -l)" -eq "$#"
plan="repeat-$id"
out="work/master/$plan"
dir="work/finish/$plan"
if [[ -e "$out" && ! -f "$out/.repeat" ]];then echo "Occupied path $out";exit 2;fi
mkdir -p "$out"
touch "$out/.repeat"
export GRAFT="$out" OPENBLAS_NUM_THREADS=1
unset FLAM_SKY RIFFLE FLOWERS WALK FLAM_SITE FLAM_LIGHT WALK_LAST EARLY_TRAIN FLAM_OIDN SHUTTER LOD DRIVER SEAM CHUTE FELL FOSS_REFRAME FOSS_BANKS PARK_GEOMETRY TEST_RECT BOOTSTRAP_GLASS FELL_LOCAL FELL_DIAG
source film/finish/branch.sh
py312 - "$plan" <<'PY'
from pathlib import Path
import sys
root=Path('film/finish')
name=sys.argv[1]
edl=root/(name+'.json')
content=(root/'print.json').read_text().replace('work/master/','work/master/'+name+'/')
if edl.exists() and edl.read_text()!=content:raise RuntimeError(edl)
if not edl.exists():edl.write_text(content)
PY
if [[ ${CONFORM_ONLY:-0} != 1 ]];then
    tools/foss-take.sh master06 "$out/west2" 1 174 12 "$@"
    tools/foss-take.sh master06 "$out/west2" 175 528 11 "$@"
    pids=()
    for card in "$@";do
      (
        for zone in lip rail chute tilt field;do tools/bend.sh "$zone" "$card";done
        if [[ -n ${FELL:-} ]];then tools/bend.sh fell "$card";fi
      ) &
      pids+=($!)
    done
    failed=0
    for p in "${pids[@]}";do wait "$p" || failed=1;done
    test "$failed" = 0
    options=()
    if [[ -n ${FELL:-} ]];then options+=(--fell "$FELL");fi
    py312 film/finish/shore.py v6 1 528 --source "$out/west2" --insert "$out/insert" --spray "$out/spray" --chute "$CHUTE" --dest "$out/west3" "${options[@]}" >"$out/shore.log"
    DRIVER=work/takes/rill7/film/river/main.py tools/frames.sh river "$out/river7" 529 660 3840 30 9 "$@"
    FLOWERS=1 DRIVER=work/takes/walk21/film/flam/main.py tools/frames.sh flam "$out/hill21" 661 720 3840 36 4 "$@"
    WALK=A FLAM_SKY=5 DRIVER=work/takes/walk23/film/flam/main.py tools/frames.sh flam "$out/turn23" 721 872 3840 34 6 "$@"
    PARKING=v2 PARK_RESUME=1 bash work/parking/cpu.sh --start 721 --end 763 --width 3840 --samples 34 --out "$plan"
    py312 -m film.finish.pavement --master "$out" --new "work/parking/$plan" >"$out/pavement.log"
    DRIVER=work/takes/rail10/film/flam/main.py tools/frames.sh flam "$out/lunden10" 873 996 3840 36 9 "$@"
    RIFFLE=2 DRIVER=work/takes/brook16/film/flam/main.py tools/frames.sh flam "$out/brook16" 997 1200 3840 34 12 "$@"
fi
STYLE=7 HEAD=0 tools/master.sh "$plan" "$dir" work/score/mix7.wav all

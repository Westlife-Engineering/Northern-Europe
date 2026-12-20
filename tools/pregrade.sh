#!/bin/bash
# Build the local screen test and master using complete reels only.
set -euo pipefail
source tools/env.sh
plan=$1 dest=$2 audio=$3
export STYLE=${STYLE:-6} WORKERS=${WORKERS:-4}
rows=$(py312 - "$plan" <<'PY'
import sys,json
for lo,hi,folder in json.load(open('film/finish/'+sys.argv[1]+'.json')):
    print(lo,hi,folder)
PY
)
count=$(wc -l <<<"$rows")
declare -A done=()
while (("${#done[@]}" < count));do
  while read -r lo hi folder;do
    if [[ -n "${done[$lo]:-}" ]];then continue;fi
    for ((f=lo;f<=hi;f++));do
      printf -v p "%s/%04d.png" "$folder" "$f"
      if [[ ! -s "$p" ]];then continue 2;fi
    done
    nice -n 10 tools/master.sh "$plan" "$dest" "$audio" picture "$lo" < /dev/null
    done[$lo]=1
  done <<<"$rows"
  if (("${#done[@]}" < count));then sleep 19;fi
done
nice -n 8 tools/master.sh "$plan" "$dest" "$audio" all

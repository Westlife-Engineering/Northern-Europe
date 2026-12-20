#!/bin/bash
# Finish the selected three-dimensional takes. Run in the project directory.
# tools/master.sh final work/finish/release work/score/mix7.wav [all|picture|join|avc|hevc|players] [first frame of one shot]
set -euo pipefail
source tools/env.sh
source tools/codec.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
unset EARLY_TRAIN
plan=$1 dir=$2 track=$3 task=${4:-all} only=${5:-0}
title="挪威印象 · Impressions of Norway"
base="Impressions-of-Norway"
pro="$dir/${base}_4K-ProRes.mov"
mkdir -p "$dir"/{reels,logs}
edl="film/finish/$plan.json"
style=${STYLE:-6}
heading=${HEAD:-0}
test -s "$edl"
rows=$(py312 - "$edl" <<'PY'
import sys,json
from pathlib import Path
t=0
for a,b,p in json.load(open(sys.argv[1])):
    assert a==t+1 and a<=b
    assert p.startswith('work/master/') and not any(c.isspace() for c in p)
    t=b
    print(a,b,p)
assert t==1200
PY
)
reel() {
    # A changed setting or a replaced negative always generates a new reel.
    local a=$1 b=$2 source=$3 tag key count
    printf -v tag '%04d-%04d' "$a" "$b"
    key=$(
        {
            printf '%s\n' "$source" "$style" "$heading" "$tag"
            sha256sum film/finish/{online,heading,light,density,skylight}.py tools/codec.sh
            seq -f "$source/%04g.png" "$a" "$b" | xargs -r stat --format '%n %i %y %s'
        }| sha256sum|cut -c1-14
    ) || { echo "Missing source(s) for $tag" >&2;return 2; }
    shot="$tag-$key.mov"
}
picture() {
    local a b source f id out log
    while read -r a b source;do
        if ((only!=0 && only!=a));then continue;fi
        reel "$a" "$b" "$source"
        out="$dir/reels/$shot";log="$dir/logs/$shot"
        if [[ -s "$out" ]];then echo "Ready $shot";continue;fi
        echo "$(date -u +%T) $source -> $shot"
        py312 -m film.finish.online "$plan" --first "$a" --last "$b" --width 3840 --style "$style" --heading "$heading" --workers "${WORKERS:-5}" 2>"$log-grade.log" | \
            ffmpeg "${media_flags[@]}" -f rawvideo -pix_fmt bgr48le -s:v 3840x2160 -r 24 -i pipe:0 -an "${master_v[@]}" -video_track_timescale 24000 -movie_timescale 24000 -f mov "$out.part" >"$log-encode.log" 2>&1
        grep -aqE "frame= *$((b-a+1)) +fps=" "$log-encode.log" || { tail -c 1200 "$log-encode.log";exit 12; }
        mv "$out.part" "$out"
        echo "$(date -u +%T) OK $shot"
    done <<< "$rows"
}
join() {
    local a b source shot
    : >"$dir/reels/cut.txt"
    while read -r a b source; do
        reel "$a" "$b" "$source"
        test -s "$dir/reels/$shot"
        echo "file '$shot'" >>"$dir/reels/cut.txt"
    done <<< "$rows"
    # ProRes is all intra. Preserve the grade and its time base exactly.
    ffmpeg "${media_flags[@]}" -f concat -safe 1 -i "$dir/reels/cut.txt" -i "$track" -map 0:v:0 -map 1:a:0 -map_metadata -1 -metadata title="$title" -metadata:s:a:0 title="回弯 · On the Verge" -c:v copy -c:a pcm_s24le -ar 48000 -ac 2 -video_track_timescale 24000 -movie_timescale 24000 -movflags +write_colr -f mov "$pro.part" >"$dir/logs/master.log" 2>&1
    # Stream copy can omit the frame counter from the progress log.
    local count
    count=$(ffmpeg -nostdin -v error -xerror -i "$pro.part" -map 0:v:0 -c:v copy -f framecrc - | awk '/^0,/ {++n} END {print n+0}')
    test "$count" -eq 1200
    mv "$pro.part" "$pro"
    sha256sum "$edl" "$track" tools/{codec,hevc,master}.sh film/finish/{online,heading,light,density,skylight}.py >"$dir/logs/finish.sha256"
    echo "$(date -u +%T) $pro"
}
player() {
    local name="$1" dest="$dir/${base}_$1.mp4"
    shift
    test -s "$pro"
    ffmpeg "${media_flags[@]}" -threads 3 -i "$pro" -map 0:v:0 -map 0:a:0 -map_metadata -1 -metadata title="$title" "$@" -c:a aac -b:a 320k -ar 48000 -movflags +faststart+write_colr -video_track_timescale 24000 -movie_timescale 24000 -f mp4 "$dest.part" >"$dir/logs/$name.log" 2>&1
    grep -aqE 'frame= *1200 +fps=' "$dir/logs/$name.log"
    mv "$dest.part" "$dest"
    echo "$(date -u +%T) $dest"
}
if [[ $task == picture || $task == all ]];then picture;fi
if [[ $task == join || $task == all ]];then join;fi
if [[ $task == avc ]];then player 1080p "${avc_v[@]}";fi
if [[ $task == hevc ]];then player 4K-HEVC "${hevc_v[@]}";fi
if [[ $task == players || $task == all ]];then
    player 1080p "${avc_v[@]}" & low=$!
    (
        # Wait for the earlier reel writer, if it is operating on this print.
        while pgrep -f "^/bin/bash tools/hevc.sh $dir early$" >/dev/null; do sleep 4;done
        tools/hevc.sh "$dir" join "$track" || player 4K-HEVC "${hevc_v[@]}"
    ) & high=$!
    err=0
    wait "$low" || err=1
    wait "$high" || err=1
    exit "$err"
fi

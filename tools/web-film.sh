#!/bin/bash
# Two-pass 1080p AVC screening copy. Use the 4K source for both passes.
set -euo pipefail
source tools/env.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=''
web=work/github
mkdir -p "$web" "$web/work/score"
src=dist/Impressions-of-Norway_4K-ProRes.mov
source tools/codec.sh
name=Impressions-of-Norway.mp4; bitrate=2600k; speed=slower; audio=192k; limit=18500000
if [[ ${HD:-0} == 1 ]]; then name=Impressions-of-Norway-HD.mp4; bitrate=14600k; speed=slow; audio=256k; limit=99000000; fi
video=(-map 0:v:0 -map_metadata -1 -filter_threads 3 -vf "$avc_filter" "${colour[@]}" -c:v libx264 -preset "$speed" -threads 10 -b:v "$bitrate" -g 96 -force_key_frames '7.25,14.5,22,27.5,30,36.333333,41.5' -passlogfile "$web/avc")
if [[ ${1:-all} != second ]]; then
    ffmpeg "${media_flags[@]}" -threads 4 -i "$src" "${video[@]}" -pass 1 -an -f null -
fi
if [[ ${1:-all} == first ]]; then exit 0;fi
py312 -m film.score.public
ffmpeg "${media_flags[@]}" -threads 4 -i "$src" -i "$web/work/score/mix7.wav" "${video[@]}" -pass 2 -map 1:a:0 -c:a aac -b:a "$audio" -ar 48000 -metadata title="挪威印象 · Impressions of Norway" -movflags +faststart+write_colr -video_track_timescale 24000 -movie_timescale 24000 -f mp4 "$web/$name"
test "$(stat -c %s "$web/$name")" -lt "$limit"

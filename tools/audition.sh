#!/bin/bash
# Verify sound at the camera edit. Inputs start at timeline frame 1.
set -euo pipefail
source tools/env.sh
folder=$1 score=$2 start=$3 end=$4 out=$5
first=$(((start-1)*2000))
last=$((end*2000))
mkdir -p "$(dirname "$out")"
ffmpeg -xerror -v error -y -nostdin -threads 3 -framerate 24 -start_number "$start" -i "$folder/%04d.png" -i "$score" -filter_threads 2 -filter_complex_threads 2 \
    -filter_complex "[0:v]trim=end_frame=$((end-start+1)),settb=1/24000,setpts=N*1000,scale=iw:ih:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p[v];[1:a]atrim=start_sample=$first:end_sample=$last,asetpts=PTS-STARTPTS[a]" \
    -map '[v]' -map '[a]' -r 24 -fps_mode cfr -color_primaries bt709 -colorspace bt709 -color_trc bt709 -c:v libx264 -preset veryfast -crf 13 -bf 0 -threads 4 -c:a aac -b:a 320k -video_track_timescale 24000 -movie_timescale 24000 -movflags faststart -f mp4 "$out.part"
mv "$out.part" "$out"

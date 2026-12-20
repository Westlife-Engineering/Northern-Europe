#!/bin/bash
# Compare the same river cutaway and the schoolyard under two lens choices.
set -euo pipefail
source tools/env.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
root=work/review/route
mkdir -p "$root" work/cuts
for name in dolly steps;do
 A=work/score/v4/listen.wav
 unset EARLY_TRAIN
 if [[ $name == dolly ]];then
    export EARLY_TRAIN=1
 else A=work/score/walk1.wav;fi
 for step in {1..70};do
    py312 -m film.finish.online "$name" --width 960 --style 4 --workers 3 --first 613 --last 1032 --save "$root/$name" --skip --present
    ct=$(find "$root/$name" -name '????.png'|wc -l)
    echo "$(date -u +%T) $name $ct/420"
    if ((ct==420));then break;fi
    sleep 37
 done
 test "$ct" -eq 420
 ffmpeg -nostdin -loglevel error -y -xerror -threads 2 -start_number 613 -framerate 24 -i "$root/$name/%04d.png" -ss 25.5 -t 17.5 -i "$A" -map 0:v -map 1:a -filter_threads 2 -vf "scale=iw:ih:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p" -color_primaries bt709 -colorspace bt709 -color_trc bt709 -c:v libx264 -preset fast -crf 14 -bf 0 -threads 4 -c:a aac -b:a 288k -movflags faststart "work/cuts/$name.mp4"
 py312 tools/screening.py "work/cuts/$name.mp4" "$root/test-$name" 7 4 4 376 613
done
ffmpeg -nostdin -loglevel error -y -threads 2 -i work/cuts/dolly.mp4 -threads 2 -i work/cuts/steps.mp4 -filter_complex "[0:v:0][1:v:0]hstack=inputs=2[t]" -map "[t]" -map 1:a -map 0:a -c:v libx264 -crf 14 -preset fast -bf 0 -threads 4 -c:a copy work/cuts/two-ways.mp4

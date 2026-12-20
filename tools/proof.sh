#!/bin/bash
# Fill a local cut as its source sequences finish. Keep every frame decodable.
set -e
source tools/env.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
name="$1"; w=${2:-1152}; path=work/finish/"$name"
mkdir -p "$path" work/review/"$name"
for step in {1..145}; do
    py312 -m film.finish.online "$name" --present --skip --width "$w" --workers 4 --style "${STYLE:-6}" --heading "${HEAD:-0}" --save "$path"
    ct=$(find "$path" -name '????.png'|wc -l)
    date -u; echo "$ct/1200"
    if ((ct==1200));then break;fi
    sleep 76
done
test "$ct" -eq 1200
out=work/cuts/"$name".mp4
ffmpeg -nostdin -hide_banner -loglevel error -y -xerror -threads 3 -framerate 24 -start_number 1 -i "$path/%04d.png" -i "${AUDIO:-work/score/mix6.wav}" -map 0:v -map 1:a -filter_threads 2 -vf "scale=iw:ih:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p" -color_primaries bt709 -colorspace bt709 -color_trc bt709 -r 24 -fps_mode cfr -c:v libx264 -preset fast -crf 14 -bf 0 -threads 4 -c:a aac -b:a 288k -movflags faststart "$out"
py312 tools/screening.py "$out" work/review/"$name" 8 4 4 392 1

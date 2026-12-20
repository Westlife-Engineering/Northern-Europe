#!/bin/bash
# Test a tilt over the canyon, a passing eddy and a small train against the slope.
set -euo pipefail
source tools/env.sh
source tools/codec.sh
export OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
d=work/finish/codec
mkdir -p "$d"
t=$(seq -s, 349 396),$(seq -s, 575 622),$(seq -s, 853 900)
if [[ ! -s "$d/prores.mov" ]];then
 py312 -m film.finish.online bench --list "$t" --width 3840 --workers 4 2>"$d/grade.log" | \
 ffmpeg "${media_flags[@]}" -f rawvideo -pix_fmt bgr48le -s:v 3840x2160 -r 24 -i pipe:0 -an "${master_v[@]}" "$d/prores.part.mov" >"$d/prores.log" 2>&1
 mv "$d/prores.part.mov" "$d/prores.mov"
fi
enc() {
    local filename="$1"
    shift
    if [[ ! -s "$d/$filename.mp4" ]]; then
        date -u; echo "$filename"
        ffmpeg "${media_flags[@]}" -threads 3 -i "$d/prores.mov" -an "$@" "$d/$filename.part.mp4" >"$d/$filename.log" 2>&1
        mv "$d/$filename.part.mp4" "$d/$filename.mp4"
    fi
}
enc avc "${avc_v[@]}"
enc avc-B "${avc_v[@]}" -bf 3
enc hevc "${hevc_v[@]}"
enc hevc-B "${hevc_v[@]}" -bf 4
date -u

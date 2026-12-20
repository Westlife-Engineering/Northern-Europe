#!/bin/bash
set -euo pipefail
source tools/env.sh
source tools/codec.sh
export OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
d=work/finish/codec
yplane(){
    ffmpeg "${media_flags[@]}" -loglevel error -threads 3 -i "$d/$1" -an -filter_threads 3 -vf "$3,extractplanes=y" -c:v rawvideo -threads 1 -f rawvideo "$d/$2.y"
}
for c in avc hevc;do
    if [[ "$c" == avc ]];then filter="$avc_filter";else filter="$hevc_filter";fi
    test -s "$d/$c-B.mp4"
    yplane prores.mov reference "$filter"
    yplane "$c.mp4" "$c" null
    yplane "$c-B.mp4" "$c-B" null
    py312 tools/codec_check.py "$c"|tee "$d/$c-stats.txt"
    # Discard only these three temporary uncompressed luma planes.
    rm "$d/reference.y" "$d/$c.y" "$d/$c-B.y"
done

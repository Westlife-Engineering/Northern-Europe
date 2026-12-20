#!/bin/bash
set -e
source tools/env.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p work/score/field
ffmpeg -nostdin -loglevel error -y -i private/voringsfossen.mp4 -vn -map 0:a:0 -ar 48000 -c:a pcm_f32le work/score/voring.wav
for n in 433589 370870 548235 403050 380683 815761 316919 802067 588180;do
    ffmpeg -nostdin -loglevel error -y -i "refs/score/field/$n.mp3" -ar 48000 -c:a pcm_f32le "work/score/field/$n.wav"
done
py312 -m film.score.prepare
py312 -m film.score.on_the_verge
py312 -m film.score.banks
py312 -m film.score.footfall
py312 -m film.score.undertow
py312 -m film.score.distance

#!/bin/bash
set -e
source tools/env.sh
mkdir -p refs/score/field work/score/field
for uri in "$@";do
    id=$(basename "$uri")
    html=refs/score/field/"$id".html
    [[ -s "$html" ]] || ref-web auto "$uri" "$html"
    audio=$(grep -om1 'https://cdn.freesound.org/previews/[^"]*-hq.mp3' "$html" |head -1)
    echo "$uri" >refs/score/field/"$id".url
    echo "$audio" >>refs/score/field/"$id".url
    grep -oE 'https?://[a-z.]*creativecommons.org/[^"?]*' "$html" |head -1>>refs/score/field/"$id".url
    cat refs/score/field/"$id".url
    grep -q 'creativecommons.org/publicdomain/zero' "$html" || { echo 'CC0 only';continue; }
    test -n "$audio" || continue
    [[ -s refs/score/field/"$id".mp3 ]] || ref-web auto "$audio" refs/score/field/"$id".mp3
    ffmpeg -loglevel error -nostdin -y -i refs/score/field/"$id".mp3 -vn -ar 48000 -c:a pcm_f32le work/score/field/"$id".wav
done

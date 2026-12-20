#!/bin/bash
# One closed GOP at every camera edit. Keep each shot independent, and encode
# the 48 kHz score continuously, in a single pass across shot boundaries.
set -euo pipefail
source tools/env.sh
source tools/codec.sh
export CUDA_VISIBLE_DEVICES='' OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
dir=$1
mkdir -p "$dir/hevc"
base="Impressions-of-Norway"
clip(){
    shot=$1; name=${shot%.mov}
    part="$dir/hevc/$name.mp4"
    if [[ -s "$part" ]];then return;fi
    [[ "$shot" =~ ^([0-9]{4})-([0-9]{4})-[[:xdigit:]]{14}[.]mov$ ]]
    frames=$((10#${BASH_REMATCH[2]}-10#${BASH_REMATCH[1]}+1))
    test -s "$dir/reels/$shot"
    log="$dir/logs/$name-hevc.log"
    echo "$(date -u +%T) HEVC $shot"
    ffmpeg "${media_flags[@]}" -threads 3 -i "$dir/reels/$shot" -map 0:v:0 -map_metadata -1 -an "${hevc_v[@]}" -movflags +write_colr -video_track_timescale 24000 -movie_timescale 24000 -f mp4 "$part.tmp" >"$log" 2>&1
    grep -aqE "frame= *$frames +fps=" "$log" || { tail -c 512 "$log"; exit 2; }
    mv "$part.tmp" "$part"
    echo "$(date -u +%T) HEVC done $shot"
}
if [[ $2 == clip ]];then clip "$3";exit;fi
if [[ $2 == early ]];then
   # Do not pull a previously used take from the same grading directory.
   # Current picture hashes are checked afresh when assembling the master.
   for f in 0529 0873 0997 0661 0175 0721 0349;do
       while :; do
           list=("$dir/reels/$f"-*.mov)
           if [[ -s "${list[0]}" ]];then break;fi
           sleep 12
       done
       clip "$(basename "${list[0]}")"
   done
   exit
fi
test "$2" = join
track=$3
movie="$dir/${base}_4K-HEVC.mp4"
title='挪威印象 · Impressions of Norway'
test -s "$dir/${base}_4K-ProRes.mov"
listfile="$dir/hevc/cut.txt"
: > "$listfile"
while read -r line; do
    filename=${line#*\'}; filename=${filename%\'*}
    clip "$filename"
    echo "file '$name.mp4'" >> "$listfile"
done <"$dir/reels/cut.txt"
test "$(wc -l < "$listfile")" -eq 8
# Compare ISO-BMFF configuration records before copying packets across edits.
py312 - "$dir/hevc" <<'PY'
import sys,hashlib,struct
from pathlib import Path
d=Path(sys.argv[1]);cfg=[]
for row in (d/'cut.txt').read_text().splitlines():
    path=d/row.split("'")[1]
    with path.open('rb') as f:
        while True:
            n,box=struct.unpack('>I4s',f.read(8))
            assert n>=8,(box,n)
            if box==b'moov':data=f.read(n-8);break
            f.seek(n-8,1)
    idx=data.index(b'hvcC')
    n=int.from_bytes(data[idx-4:idx],'big')
    cfg.append(data[idx+4:idx-4+n])
    assert b'hvc1' in data
assert len(set(cfg))==1
print('HEVC configuration',len(cfg),len(cfg[0]),hashlib.sha256(cfg[0]).hexdigest())
PY
ffmpeg "${media_flags[@]}" -f concat -safe 1 -i "$listfile" -i "$track" -map 0:v:0 -map 1:a:0 -map_metadata -1 -metadata title="$title" -c:v copy -tag:v hvc1 -c:a aac -b:a 320k -ar 48000 -movflags +faststart+write_colr -video_track_timescale 24000 -movie_timescale 24000 -f mp4 "$movie.part" >"$dir/logs/4K-HEVC.log" 2>&1
count=$(ffmpeg -nostdin -v error -xerror -i "$movie.part" -map 0:v:0 -c:v copy -f framecrc - | awk '/^0,/ {++n} END {print n+0}')
test "$count" -eq 1200
mv "$movie.part" "$movie"
echo "$(date -u +%T) $movie"

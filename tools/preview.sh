#!/bin/bash
set -e
source tools/env.sh
src="$1" first=$2 last=$3 out="$4" width=${5:-1152}
mkdir -p "$(dirname "$out")"
view=$(mktemp -d "$TMPDIR"/projection.XXXXXX)
trap 'find "$view" -maxdepth 1 -type l -delete; rmdir "$view"' EXIT
for ((i=first;i<=last;i++));do
  name="$(printf '%s/%04d.png' "$src" "$i")"
  if [[ ! -s "$name" ]];then echo "Missing $name";exit 2;fi
  ln -s "$(realpath "$name")" "$view/"
done
src="$view"
ffmpeg -nostdin -loglevel error -y -xerror -framerate 24 -threads 3 -start_number "$first" -i "$src/%04d.png" -an -frames:v "$((last-first+1))" -filter_threads 3 -vf "scale=$width:-2:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p" -color_primaries bt709 -colorspace bt709 -color_trc bt709 -c:v libx264 -crf 15 -bf 0 -preset fast -threads 4 -movflags +faststart "$out"

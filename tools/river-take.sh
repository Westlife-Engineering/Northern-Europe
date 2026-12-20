#!/bin/bash
# Copy the source of the close-up. Flow and geometry caches remain in work/river.
set -eu
source tools/env.sh
case "$1" in ""|*[^-A-Za-z0-9_]* ) exit 2;; esac
dest=work/takes/"$1"
mkdir -p work/takes
mkdir "$dest"
mkdir -p "$dest/film/river" "$dest/film/flam"
cp -p film/river/*.py film/river/*.cu "$dest/film/river/"
cp -p film/flam/common.py "$dest/film/flam/"
sed -i 's/ROOT=Path(__file__).resolve().parents\[2\]/ROOT=Path.cwd()/' "$dest/film/flam/common.py"
date -u +%FT%TZ >"$dest/time"
printf '%s\n' "$dest/film/river/main.py"

#!/bin/bash
# Make a local read-only-in-practice snapshot of the live layout and caches.
# The shared leaf textures, installed runtime and procedural sky stay local.
set -eu
source tools/env.sh
case "$1" in ""|*[^-A-Za-z0-9_]* ) exit 2;; esac
dest=work/takes/"$1"
mkdir -p work/takes
mkdir "$dest"
mkdir -p "$dest/film/flam" "$dest/film/valley" "$dest/work/valley"
cp -p film/flam/*.py film/flam/*.cu "$dest/film/flam/"
cp -p film/valley/*.py "$dest/film/valley/"
cp -p work/valley/*.npy work/valley/mesh-*.npz "$dest/work/valley/"
ln -s ../../../refs "$dest/refs"
sed -i 's/ROOT=Path(__file__).resolve().parents\[2\]/ROOT=Path.cwd()/' "$dest/film/flam/common.py"
date -u +%FT%TZ >"$dest/time"
printf '%s\n' "$dest/film/flam/main.py"

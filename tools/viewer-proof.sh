#!/bin/bash
set -eu
source tools/env.sh
export HOME=$PWD/.local/home
app=$PWD/.local/runtime/chrome-headless-shell-linux64/chrome-headless-shell
tmp="$(mktemp -d "$TMPDIR"/cinema.XXXXXXXX)"
mkdir -p work/review/viewer
exec "$app" --headless --disable-gpu --mute-audio --disable-background-networking --disable-extensions --disable-sync --no-first-run --window-size=1600,960 --virtual-time-budget=8000 --user-data-dir="$tmp" --screenshot="$PWD/work/review/viewer/$2.png" "file://$PWD/notes/$1.html#view-$2"

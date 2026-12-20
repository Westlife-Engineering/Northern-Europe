#!/bin/bash
# New camera, without disturbing the original walk and terrain.
set -eu
source tools/env.sh
case "$1" in ''|*[^-A-Za-z0-9_]*) exit 2;;esac
dir=work/takes/"$1"
test ! -e "$dir"
cp -a work/takes/walk22 "$dir"
py312 - "$dir/film/flam/walk.py" <<'PY'
import sys
from pathlib import Path
f=Path(sys.argv[1])
old=f.read_text()
key='    return point(x,y,az,tilt,24.32,z)'
assert old.count(key)==1
f.write_text(old.replace(key,'''    # A final glance from the veranda to the notch in the mountain.
    az-=5.6*ease(f,765,882)
    tilt+=4.6*ease(f,765,878)
    return point(x,y,az,tilt,24.32,z)'''))
PY
date -u +%FT%TZ >"$dir/time"
find "$dir" -type f ! -name '*.pyc' -print0|sort -z|xargs -0 sha256sum >"$dir.sha256"
sha256sum -c --quiet "$dir.sha256"

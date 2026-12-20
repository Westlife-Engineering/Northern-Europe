#!/bin/bash
# Preserve the selected red-house courtyard and isolate the north-slope update.
set -euo pipefail
source tools/env.sh
version=$1
case "$version" in ''|*[^-A-Za-z0-9_]*) exit 2;;esac
dir=work/takes/"$version"
test ! -e "$dir"
cp -a work/takes/walk21 "$dir"
cp work/foothill/{ravine.py,scree.npy} "$dir/film/valley/"
py312 - "$dir/film/flam/main.py" <<'PY'
import sys
from pathlib import Path
p=Path(sys.argv[1]);s=p.read_text()
marker='    valley.build(q,mask=ground.floodplain'
assert s.count(marker)==1
s=s.replace(marker,'''    if foot and k==0 and min(frames)>=721 and max(frames)<=872:
        from film.valley import ravine
        ravine.install()
'''+marker)
p.write_text(s)
PY
date -u +%FT%TZ >"$dir/time"
find "$dir" -type f ! -name '*.pyc' -print0|sort -z|xargs -0 sha256sum >"$dir.sha256"
sha256sum -c --quiet "$dir.sha256"

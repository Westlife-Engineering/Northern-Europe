#!/bin/bash
set -eu
source tools/env.sh
for k in meta files files; do
  py312 tools/assets.py "$k" >work/flam/fetch
  if [[ -s work/flam/fetch ]];then
    xargs -n2 -P3 bash -c 'ref-web auto "$0" "$1"' <work/flam/fetch || true
  fi
done
py312 tools/assets.py files >work/flam/missing
test ! -s work/flam/missing

#!/usr/bin/env bash
# Freeze scripts, scene caches and all Cycles texture dependencies. Run at project root.
set -euo pipefail
source tools/env.sh
v=${1:?Provide a new review or release name}
[[ $v =~ ^[[:alnum:]_.-]+$ ]]
dir="work/foss/archive/$v"
[[ ! -e $dir ]]
mkdir -p "$dir"/{film/{foss,falls},refs/foss,work/foss}
cp film/foss/*.py film/foss/*.sh film/foss/README.md film/foss/NOTICE.txt "$dir/film/foss/"
cp film/falls/*.py film/falls/*.sh film/falls/README.md "$dir/film/falls/"
cp work/foss/*.npz "$dir/work/foss/"
cp refs/foss/*_diff_2k.jpg "$dir/refs/foss/"
(
 cd "$dir"
 sha256sum film/*/*.py film/*/*.sh film/*/README.md film/foss/NOTICE.txt work/foss/*.npz refs/foss/*.jpg > manifest.sha256
)
echo "$dir/film/foss/main.py"

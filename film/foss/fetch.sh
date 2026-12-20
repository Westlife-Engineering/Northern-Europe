#!/bin/bash
set -eu
source tools/env.sh
mkdir -p refs/foss
cd refs/foss
for tile in 15/17044/9437 15/17043/9437 14/8521/4718 14/8522/4718 14/8521/4719 14/8522/4719 14/8520/4718 14/8520/4719 14/8521/4717 14/8520/4717 14/8522/4717; do
 f=${tile//\//-}.webp
 if [ ! -s "$f" ]; then
 ref-web azure "https://tiles.mapterhorn.com/$tile.webp" "$f" || ref-web direct "https://tiles.mapterhorn.com/$tile.webp" "$f"
 fi
done

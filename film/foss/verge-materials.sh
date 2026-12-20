#!/bin/bash
set -eu
source tools/env.sh
mkdir -p refs/foss
for id in brown_mud_rocks_01 mud_forest sparse_grass grass_path_3 gravel_floor_03 marble_rock_02 rock_surface rock_08 bark_brown_02; do
 f=${id}_diff_2k.jpg
 if test ! -s "refs/foss/$f"; then
 url="https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/$id/$f"
 ref-web auto "$url" "refs/foss/$f"
 fi
done
for id in rock_08 rock_surface brown_mud_rocks_01; do
 f=${id}_disp_2k.png
 if test ! -s "refs/foss/$f"; then
 url="https://dl.polyhaven.org/file/ph-assets/Textures/png/2k/$id/$f"
 ref-web auto "$url" "refs/foss/$f"
 fi
done

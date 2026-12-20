#!/bin/bash
set -eu
source tools/env.sh
mkdir -p refs/foss
cd refs/foss
for id in aerial_rocks_02 aerial_rocks_04 aerial_grass_rock marble_cliff_06 dark_rock_02 lichen_rock mossy_rock grass_ground gray_rocks rock_face_04 anti_slip_concrete brushed_concrete_03 concrete_floor_worn_02 ; do
 f=${id}_diff_2k.jpg
 if [ ! -s "$f" ]; then
 url="https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/$id/$f"
 ref-web azure "$url" "$f" || ref-web direct "$url" "$f" || continue
 fi
done
for id in aerial_rocks_02 marble_cliff_06 gray_rocks ; do
 f=${id}_disp_2k.png
 if [ ! -s "$f" ]; then
 url="https://dl.polyhaven.org/file/ph-assets/Textures/png/2k/$id/$f"
 ref-web azure "$url" "$f" || ref-web direct "$url" "$f" || continue
 fi
done

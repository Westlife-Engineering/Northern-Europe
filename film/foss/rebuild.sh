#!/usr/bin/env bash
# Rebuild the metric scene at the root of this project. All sources stay local.
set -euo pipefail
source tools/env.sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 MKL_NUM_THREADS=1
test -s refs/dem60 || {
 echo 'Need Copernicus GLO-30 60N 007E. See film/foss/README.md.' >&2
 exit 2
}
mkdir -p work/foss
for asset in aerial_rocks_02 aerial_grass_rock marble_cliff_06 dark_rock_02 mossy_rock gray_rocks rock_face_04 brushed_concrete_03 concrete_floor_worn_02; do
 test -s "refs/foss/${asset}_diff_2k.jpg" || { echo "Missing $asset. Run bash film/foss/materials.sh" >&2; exit 3; }
done
for asset in anti_slip_concrete lichen_rock; do
 test -s "refs/foss/${asset}_diff_2k.jpg" || { echo "Missing $asset. Run bash film/foss/materials.sh" >&2; exit 3; }
done
for asset in brown_mud_rocks_01 mud_forest sparse_grass grass_path_3 gravel_floor_03 marble_rock_02 rock_surface rock_08 bark_brown_02; do
 test -s "refs/foss/${asset}_diff_2k.jpg" || { echo "Missing $asset. Run bash film/foss/verge-materials.sh" >&2; exit 3; }
done
for asset in brown_mud_rocks_01 rock_surface rock_08; do
 test -s "refs/foss/${asset}_disp_2k.png" || { echo "Missing $asset. Run bash film/foss/verge-materials.sh" >&2; exit 3; }
done
for stage in prepare routes crags forest garden verify_verge banks gneiss fans ledges crest windbreak highland exposure promontory basin geoproof verify_highland; do
 echo "Baking $stage"
 py312 film/foss/"$stage".py
done

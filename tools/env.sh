#!/bin/bash
# Source from bash. All production outputs and runtime caches stay in this checkout.
export FILM_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
export TMPDIR="$FILM_ROOT/.local/tmp" PROOT_TMP_DIR="$FILM_ROOT/.local/tmp"
export TEMP="$TMPDIR" TMP="$TMPDIR" PIP_CACHE_DIR="$FILM_ROOT/.local/pip"
export XDG_CACHE_HOME="$FILM_ROOT/.local/cache" PYTHONNOUSERSITE=1
export PYTHONDONTWRITEBYTECODE=1 CUDA_CACHE_PATH="$FILM_ROOT/.local/cuda"
export PATH="$FILM_ROOT/.local/bin:$PATH" BLENDER="$FILM_ROOT/.local/bin/render"
umask 077

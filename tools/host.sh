#!/bin/bash
# Called via local symlinks. Do not replace system python or touch host libraries.
set -eu
r="$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd -P)"
source "$r/tools/env.sh"
case "$PWD/" in "$r/"*) ;; *) exit 2;; esac
d="$r/.local"
export HOME="$d/home"
exe="$d/runtime/blender-5.2.6-linux-x64/blender"
case "${0##*/}" in
 py312) exe="$d/runtime/cpython-3.12.16-linux-x86_64-gnu/bin/python3";;
 render)
 if [[ -n ${FILM_SOCKET:-} ]]; then exec /usr/bin/python3 "$r/tools/gpu.py" render "$@"; fi
 if [[ -z "${CUDA_VISIBLE_DEVICES:-}" ]]; then
  gpu=$(nvidia-smi --query-gpu=uuid,memory.free,utilization.gpu --format=csv,noheader,nounits | awk -F, '$2+0>10500 && $3+0<5 {print $1;exit}')
  test -n "$gpu" || { echo 'No idle GPU' >&2; exit 1; }
  export CUDA_VISIBLE_DEVICES="$gpu"
 fi
 scene=()
 if [[ ${1:-} == *.blend ]]; then scene+=("$1"); shift; fi
 set -- -b --factory-startup --disable-autoexec "${scene[@]}" --python-exit-code 5 -P "$d/runtime/cuda.py" "$@";;
 blender) ;;
 *) echo 'Use py312, blender or render' >&2; exit 2;;
esac
exec "$d/runtime/pr2" -r "$d/root" -b /dev -b /proc -b /sys -b "$r:$r" -b "$TMPDIR:/tmp" -b /etc/resolv.conf -b /etc/ssl/certs -b /usr/lib/x86_64-linux-gnu:/hostusr -b /lib/x86_64-linux-gnu:/hostlib -w "$PWD" /usr/bin/env SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt LD_LIBRARY_PATH=/lib/x86_64-linux-gnu:/usr/lib/x86_64-linux-gnu:/hostusr:/hostlib PYTHONPATH="$d/runtime/deps2:$d/extra" "$exe" "$@"

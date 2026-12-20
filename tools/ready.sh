#!/bin/bash
# Run a prepared test after our previous renderer has relinquished the GPU.
set -eu
source tools/env.sh
id=$1;shift
for ((j=0;j<300;j++));do
    if nvidia-smi -i "$id" --query-gpu=memory.free,utilization.gpu --format=csv,noheader,nounits|awk -F, '$1+0>=10400 && $2+0<=5{ok=1}END{exit !ok}'; then
        echo "$(date -u +%T) test card $id"
        exec "$@"
    fi
    sleep 4
done
exit 3

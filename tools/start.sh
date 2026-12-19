#!/bin/bash
# Start the interactive CLI only. No submission, render or Git operation.
set -euo pipefail
cd "$(dirname "$0")/.."
r=$PWD
test "$(git rev-parse --show-toplevel)" = "$r"
test "$r" = "$HOME/Northern-Europe"
source tools/env.sh
test -x "$BLENDER" && test -x "$HOME/.local/bin/codex-native" || exit 2
profile="permissions.north={filesystem={\"/\"=\"read\",\"$r\"=\"write\",\"$r/.git\"=\"read\",\"$r/private\"=\"read\",\"$r/.local/runtime\"=\"read\",\"$r/.local/bin\"=\"read\"},network={enabled=true}}"
args=(-c "$profile" -c 'default_permissions="north"' -P north)
testcmd=(/usr/bin/python3 -c 'import os,sys
for p in [".","work",".local/tmp","refs"]:
 if not os.access(p,os.W_OK): sys.exit("missing writable path: "+p)
for p in ["..","/tmp",".git",os.path.expanduser("~"),"private",".local/bin",".local/runtime"]:
 if os.access(p,os.W_OK): sys.exit("unexpected write access: "+p)
print("Workspace permissions checked.")')
"$HOME/.local/bin/codex-native" sandbox "${args[@]}" -- "${testcmd[@]}"
if [[ ${1:-} == check ]]; then
 exec "$HOME/.local/bin/codex-native" sandbox "${args[@]}" -- bash tools/check.sh
fi
exec /usr/bin/python3 "$HOME/.local/bin/codex" "${args[@]}" -a never --search -m gpt-6.3-astra -c 'model_reasoning_effort="xhigh"' -c 'agents.max_threads=3' -c 'agents.max_depth=1'

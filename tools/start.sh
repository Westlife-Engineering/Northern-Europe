#!/bin/bash
# gpu39. Use Codex worktree permissions. GPU tasks get a separate read-only host view.
set -euo pipefail
cd "$(dirname "$0")/.."
r=$(pwd -P)
test "$r" = "$HOME/Northern-Europe"
test "$(git rev-parse --show-toplevel)" = "$r"
source tools/env.sh
test -x "$BLENDER" && test -x "$HOME/.local/bin/codex-native" || exit 2
profile="permissions.north={filesystem={\"/\"=\"read\",\"$r\"=\"write\",\"$r/.git\"=\"read\",\"$r/private\"=\"read\",\"$r/.local/runtime\"=\"read\",\"$r/.local/bin\"=\"read\",\"$r/tools\"=\"read\"},network={enabled=true}}"
args=(-c "$profile" -c 'default_permissions="north"')
cli="$HOME/.local/bin/codex-native"
"$cli" sandbox "${args[@]}" -- bash -ec 'test -w work && test -w refs && test ! -w .. && test ! -w .git && test ! -w "$HOME" && test ! -w private && test ! -w /tmp && test ! -w tools || exit 3'
box=("$r/.local/bin/bwrap-film" --unshare-user --unshare-pid --unshare-ipc --unshare-net --die-with-parent
 --ro-bind / / --proc /proc --dev /dev --tmpfs /home --bind "$r" "$r" --bind "$TMPDIR" /tmp --chdir "$r")
for sub in private .local/runtime .local/bin .git tools; do box+=(--ro-bind "$r/$sub" "$r/$sub"); done
for node in /dev/nvidia{ctl,-uvm,[0-9]}; do
 if [[ -c $node ]]; then box+=(--dev-bind "$node" "$node"); fi
done
export FILM_SOCKET="$TMPDIR/gpu-$$-$RANDOM.sock"
cleanup() { kill "$gpu_pid" 2>/dev/null || :; wait "$gpu_pid" 2>/dev/null || :; if [[ -S $FILM_SOCKET ]]; then unlink "$FILM_SOCKET"; fi; }
env -i HOME="$r/.local/home" PATH="/usr/bin:/bin" LANG=C.UTF-8 FILM_SOCKET="$FILM_SOCKET" "${box[@]}" /usr/bin/python3 tools/gpu.py serve &
gpu_pid=$!
trap cleanup EXIT
for ((i=0;i<80;i++));do [[ -S $FILM_SOCKET ]] && break; sleep .1; done
test -S "$FILM_SOCKET"
"$cli" sandbox "${args[@]}" -- bash -c 'source tools/env.sh; nvidia-smi -L | sed -n 1p | grep GPU'
if [[ ${1:-} == check ]]; then
 "$cli" sandbox "${args[@]}" -- bash tools/check.sh
 /usr/bin/python3 "$HOME/.local/bin/codex" "${args[@]}" -a never --search -m gpt-6.3-astra -c 'model_reasoning_effort="xhigh"' -c 'agents.max_threads=3' -c 'agents.max_depth=1' login status
 exit
fi
/usr/bin/python3 "$HOME/.local/bin/codex" "${args[@]}" -a never --search -m gpt-6.3-astra -c 'model_reasoning_effort="xhigh"' -c 'agents.max_threads=3' -c 'agents.max_depth=1' -c "shell_environment_policy.set={FILM_SOCKET=\"$FILM_SOCKET\",FILM_ROOT=\"$r\",TMPDIR=\"$TMPDIR\",PROOT_TMP_DIR=\"$TMPDIR\",PATH=\"$PATH\"}"

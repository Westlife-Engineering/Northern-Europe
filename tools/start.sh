#!/bin/bash
# Run from tmux on gpu39. Only start the interactive CLI, without a task.
set -eu
cd "$(dirname "$0")/.."
source tools/env.sh
if [[ ${1:-} == check ]]; then
  bash tools/check.sh
  exec /usr/bin/python3 "$HOME/.local/bin/codex" login status
fi
exec /usr/bin/python3 "$HOME/.local/bin/codex" --search -m gpt-6.3-astra \
  -c 'model_reasoning_effort="xhigh"' -c 'agents.max_threads=3' -a never

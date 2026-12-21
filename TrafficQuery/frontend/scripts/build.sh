#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

NODE_BIN="${NODE_BIN:-}"
if [ -z "$NODE_BIN" ]; then
  for candidate in \
    "$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node" \
    "$(command -v node || true)"; do
    if [ -n "$candidate" ] && [ -x "$candidate" ]; then
      NODE_BIN="$candidate"
      break
    fi
  done
fi

exec "$NODE_BIN" node_modules/vite/bin/vite.js build "$@"

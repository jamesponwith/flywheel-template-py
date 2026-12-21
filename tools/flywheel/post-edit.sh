#!/usr/bin/env bash
# PostToolUse hook: check the Python file an agent just edited, so the agent
# sees the failure on the edit that caused it, not several edits later at Stop
# or at commit. Exit 2 hands stderr back to the agent; every other path is
# silent. Hard enforcement beats a CLAUDE.md line the agent may forget
# (ai-laws, law 3).
set -uo pipefail

command -v uv >/dev/null || exit 0
# uv's python, not PATH's: the template's convention is uv-managed Python only.
f=$(uv run --quiet python -c 'import json,sys
try: print(json.load(sys.stdin).get("tool_input", {}).get("file_path", ""))
except ValueError: pass')
case $f in *.py) ;; *) exit 0 ;; esac
[ -f "$f" ] || exit 0

if ! out=$(uv run --quiet ruff format --check "$f" 2>&1); then
  echo "unformatted: $f (run uv run ruff format)" >&2
  echo "$out" >&2
  exit 2
fi
if ! out=$(uv run --quiet ruff check "$f" 2>&1); then
  echo "$out" >&2
  exit 2
fi

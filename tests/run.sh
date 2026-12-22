#!/bin/bash
# All tests, the six groups side by side: bash tests/run.sh
cd "$(dirname "$0")/.." || exit 1
out=$(mktemp -d); trap 'rm -rf "$out"' EXIT; bad=0
for group in Load Commit WhatIsInIt Stop Commands Usage; do
  python3 tests/test_hooks.py "$group" > "$out/$group" 2>&1 & pids+=("$!:$group")
done
for p in "${pids[@]}"; do
  wait "${p%%:*}" || { bad=1; cat "$out/${p#*:}"; }
  echo "${p#*:}: $(grep -E '^(Ran|OK|FAILED)' "$out/${p#*:}" | tr '\n' ' ')"
done
exit $bad

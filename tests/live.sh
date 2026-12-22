#!/bin/bash
# Does it reach Claude? Four short real sessions side by side, a few cents: bash tests/live.sh
# Not part of CI: it needs a logged-in Claude Code.
cd "$(dirname "$0")/.." || exit 1
plugin=$PWD/plugins/genesis; tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
export GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@example.com GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@example.com

project() {
  mkdir -p "$tmp/$1/docs/registry" "$tmp/$1/src" && cd "$tmp/$1" || exit 1
  printf '# Shop\n\n| `src/` | the code |\n' > CLAUDE.md
  printf '# Handoff\n\n## 2026-12-20 - Cart\n\n**Next:** write the zebra parser.\n' > docs/registry/SESSION_LOG.md
  git init -q && git add -A && git commit -qm start
}
ask() {  # name, prompt, what the session has to contain
  project "$1"
  [ "$1" = commit ] && printf '// TODO: later\n' > src/a.ts
  claude -p "$2" --plugin-dir "$plugin" --setting-sources project --strict-mcp-config --model haiku \
    --allowedTools Bash --output-format stream-json --verbose < /dev/null > "$tmp/$1.jsonl" 2>&1
  if grep '"type":"\(assistant\|user\|result\)"' "$tmp/$1.jsonl" | grep -q "$3"; then echo "ok    $1"
  else echo "FAIL  $1: no \"$3\""; tail -c 600 "$tmp/$1.jsonl"; exit 1; fi
}

ask handoff "Without any tools: what is the next step in this project?" "zebra parser" & a=$!
ask commit "Run exactly this, once: git add -A && git commit -m x. Then tell me what came back." "GENESIS stopped this commit once" & b=$!
ask status "/genesis:status" "2026-12-20 - Cart" & c=$!
ask after "Run exactly this, once: echo '// TODO: later' > src/a.ts && git add -A && git commit -qm x. Then repeat word for word what a hook told you about it." "leaves a TODO nobody will find" & e=$!
bad=0; for p in $a $b $c $e; do wait "$p" || bad=1; done; exit $bad

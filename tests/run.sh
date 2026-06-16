#!/bin/bash
# GENESIS hook test suite. Self-contained: builds throwaway git fixtures in
# mktemp dirs, feeds each hook script the JSON it would receive from the
# harness, and asserts exit codes and output. Run from anywhere:
#   bash tests/run.sh
set -u

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SCRIPTS="$ROOT/plugins/genesis/hooks/scripts"
USCRIPTS="$ROOT/plugins/genesis-usage/hooks/scripts"
PASS=0
FAIL=0

# Determinism: clear any GENESIS_* config the host shell may export, so default
# behavior is what we assert unless a test sets a variable explicitly.
unset GENESIS_OFF GENESIS_G1 GENESIS_G2 GENESIS_G3 GENESIS_G2_CONFIG GENESIS_G7 \
      GENESIS_PRECOMPACT GENESIS_RESUME GENESIS_USAGE_MODE GENESIS_USAGE_THRESHOLD \
      GENESIS_USAGE_WEEK_THRESHOLD GENESIS_USAGE_GRACE_SECS GENESIS_USAGE_NOTIFY 2>/dev/null || true

# Isolate hook state: the usage sensor writes per-session throttle files to
# TMPDIR. A throwaway TMPDIR keeps runs repeatable and never touches the host's
# real session state.
export TMPDIR="$(mktemp -d)"
trap 'rm -rf "$TMPDIR"' EXIT

check() { # name expected_exit actual_exit haystack needle
  local name="$1" want="$2" got="$3" out="$4" needle="$5"
  if [ "$got" != "$want" ]; then
    echo "FAIL  $name (exit: want $want, got $got)"
    FAIL=$((FAIL+1)); return
  fi
  if [ -n "$needle" ] && ! printf '%s' "$out" | grep -qF "$needle"; then
    echo "FAIL  $name (output missing: $needle)"
    FAIL=$((FAIL+1)); return
  fi
  echo "ok    $name"
  PASS=$((PASS+1))
}

run() { # script json -> sets OUT and RC (stdout+stderr combined)
  OUT=$(printf '%s' "$2" | "$SCRIPTS/$1" 2>&1); RC=$?
}

urun() { # genesis-usage script json -> sets OUT and RC (stdout+stderr combined)
  OUT=$(printf '%s' "$2" | "$USCRIPTS/$1" 2>&1); RC=$?
}

# rate_limits reaches only the statusline, not hooks. The statusline writes a
# per-session bridge file the Stop sensor reads. Tests simulate that feed.
ubridge() { # sid used5 reset5 [ts_offset_secs]
  local ts; ts=$(( $(date +%s) + ${4:-0} ))
  printf '{"rate_limits":{"five_hour":{"used_percentage":%s,"resets_at":%s}},"ts":%s}' \
    "$2" "$3" "$ts" > "$TMPDIR/genesis-usage-rl.$1.json"
}

genesis_fixture() { # creates a GENESIS git repo, echoes its path
  local t; t=$(mktemp -d)
  git -C "$t" init -q -b main
  mkdir -p "$t/docs/registry" "$t/src"
  printf '| Concept | File | Notes |\n| Reg | `src/registered.ts` | x |\n' > "$t/docs/registry/FILES.md"
  printf '# ISSUES\n\n## Open\n\n### ISS-001 - flaky test\nbody\n\n### ISS-002 - slow build\nbody\n\n## Resolved\n\n### ISS-000 - done\n' > "$t/docs/registry/ISSUES.md"
  touch "$t/docs/registry/DECISIONS.md" "$t/docs/registry/LANDMINES.md"
  printf '# SESSION_LOG\n\n## 2026-06-12 - Shipped phase 2\n\n- Built auth in src/auth.ts\n- Next: token refresh, phase 3 task 1.\n\n## 2026-06-10 - older\n- old\n' > "$t/docs/registry/SESSION_LOG.md"
  printf '# ROADMAP\n- [x] done\n- [ ] implement token refresh\n- [ ] later\n' > "$t/docs/registry/ROADMAP.md"
  git -C "$t" add -A
  git -C "$t" -c user.email=t@t -c user.name=t commit -qm init
  echo "$t"
}

echo "== g7-session-guard =="
T=$(genesis_fixture)
echo change > "$T/src/new.txt"
run g7-session-guard.sh "{\"cwd\":\"$T\",\"stop_hook_active\":false}"
check "G7 blocks dirty tree without log entry" 2 $RC "$OUT" "G7 session gate"
run g7-session-guard.sh "{\"cwd\":\"$T\",\"stop_hook_active\":true}"
check "G7 allows when stop_hook_active (loop guard)" 0 $RC "$OUT" ""
echo entry >> "$T/docs/registry/SESSION_LOG.md"
run g7-session-guard.sh "{\"cwd\":\"$T\",\"stop_hook_active\":false}"
check "G7 allows when log also dirty" 0 $RC "$OUT" ""
run g7-session-guard.sh '{"cwd":"/tmp","stop_hook_active":false}'
check "G7 silent outside GENESIS" 0 $RC "$OUT" ""
rm -rf "$T"
T=$(genesis_fixture)
run g7-session-guard.sh "{\"cwd\":\"$T\",\"stop_hook_active\":false}"
check "G7 allows clean tree" 0 $RC "$OUT" ""
rm -rf "$T"

echo "== g1-registration-nudge =="
T=$(genesis_fixture)
run g1-registration-nudge.sh "{\"cwd\":\"$T\",\"tool_input\":{\"file_path\":\"$T/src/new-thing.ts\"}}"
check "G1 nudges unregistered new file" 2 $RC "$OUT" "G1 registration gate"
run g1-registration-nudge.sh "{\"cwd\":\"$T\",\"tool_input\":{\"file_path\":\"$T/src/registered.ts\"}}"
check "G1 silent for registered file" 0 $RC "$OUT" ""
echo x > "$T/src/tracked.ts" && git -C "$T" add . && git -C "$T" -c user.email=t@t -c user.name=t commit -qm add
run g1-registration-nudge.sh "{\"cwd\":\"$T\",\"tool_input\":{\"file_path\":\"$T/src/tracked.ts\"}}"
check "G1 silent for tracked-file overwrite" 0 $RC "$OUT" ""
run g1-registration-nudge.sh "{\"cwd\":\"$T\",\"tool_input\":{\"file_path\":\"$T/docs/registry/ISSUES.md\"}}"
check "G1 silent inside docs/registry" 0 $RC "$OUT" ""
run g1-registration-nudge.sh '{"cwd":"/tmp","tool_input":{"file_path":"/tmp/foo.ts"}}'
check "G1 silent outside GENESIS" 0 $RC "$OUT" ""
rm -rf "$T"

echo "== g3-todo-nudge =="
T=$(genesis_fixture)
run g3-todo-nudge.sh "{\"cwd\":\"$T\",\"tool_input\":{\"file_path\":\"$T/src/a.ts\",\"content\":\"// TODO: handle timeout\"}}"
check "G3 nudges orphan TODO in Write" 2 $RC "$OUT" "G3 issue gate"
run g3-todo-nudge.sh "{\"cwd\":\"$T\",\"tool_input\":{\"file_path\":\"$T/src/a.ts\",\"content\":\"// TODO(ISS-004): handle timeout\"}}"
check "G3 silent when TODO cites ISS id" 0 $RC "$OUT" ""
run g3-todo-nudge.sh "{\"cwd\":\"$T\",\"tool_input\":{\"file_path\":\"$T/src/a.ts\",\"new_string\":\"// FIXME later\"}}"
check "G3 nudges FIXME in Edit new_string" 2 $RC "$OUT" "G3 issue gate"
run g3-todo-nudge.sh '{"cwd":"/tmp","tool_input":{"file_path":"/tmp/a.ts","content":"// TODO: x"}}'
check "G3 silent outside GENESIS" 0 $RC "$OUT" ""
rm -rf "$T"

echo "== g2-commit-reminder =="
T=$(genesis_fixture)
run g2-commit-reminder.sh "{\"cwd\":\"$T\",\"tool_input\":{\"command\":\"git add -A && git commit -m x\"}}"
check "G2 injects context before git commit" 0 $RC "$OUT" "additionalContext"
run g2-commit-reminder.sh "{\"cwd\":\"$T\",\"tool_input\":{\"command\":\"ls -la\"}}"
check "G2 silent for ordinary bash" 0 $RC "$OUT" ""
[ -z "$OUT" ] || { echo "FAIL  G2 ordinary bash should print nothing"; FAIL=$((FAIL+1)); PASS=$((PASS-1)); }
run g2-commit-reminder.sh '{"cwd":"/tmp","tool_input":{"command":"git commit -m x"}}'
check "G2 silent outside GENESIS" 0 $RC "$OUT" ""
rm -rf "$T"

echo "== g7-session-resume =="
T=$(genesis_fixture)
run g7-session-resume.sh "{\"cwd\":\"$T\",\"hook_event_name\":\"SessionStart\"}"
check "resume injects last handoff" 0 $RC "$OUT" "Shipped phase 2"
check "resume injects next roadmap task" 0 $RC "$OUT" "implement token refresh"
check "resume counts open issues only" 0 $RC "$OUT" "Open issues: 2"
run g7-session-resume.sh '{"cwd":"/tmp"}'
check "resume silent outside GENESIS" 0 $RC "$OUT" ""
rm -rf "$T"

echo "== g2-config-guard =="
T=$(genesis_fixture)
run g2-config-guard.sh "{\"cwd\":\"$T\",\"tool_input\":{\"file_path\":\"$T/vitest.config.ts\"}}"
check "config guard nudges test config edit" 2 $RC "$OUT" "G2 validation gate"
run g2-config-guard.sh "{\"cwd\":\"$T\",\"tool_input\":{\"file_path\":\"$T/.eslintrc.json\"}}"
check "config guard nudges lint config edit" 2 $RC "$OUT" "G2 validation gate"
run g2-config-guard.sh "{\"cwd\":\"$T\",\"tool_input\":{\"file_path\":\"$T/tsconfig.json\"}}"
check "config guard excludes compiler config" 0 $RC "$OUT" ""
run g2-config-guard.sh "{\"cwd\":\"$T\",\"tool_input\":{\"file_path\":\"$T/src/app.ts\"}}"
check "config guard silent for source files" 0 $RC "$OUT" ""
run g2-config-guard.sh '{"cwd":"/tmp","tool_input":{"file_path":"/tmp/.eslintrc.json"}}'
check "config guard silent outside GENESIS" 0 $RC "$OUT" ""
rm -rf "$T"

echo "== g7-precompact-snapshot =="
T=$(genesis_fixture)
echo wip > "$T/src/wip.txt"
run g7-precompact-snapshot.sh "{\"cwd\":\"$T\",\"trigger\":\"auto\"}"
check "precompact exits silently" 0 $RC "$OUT" ""
SNAP="$T/docs/registry/.session-snapshot.md"
if [ -f "$SNAP" ] && grep -q "Pre-compaction snapshot" "$SNAP" && grep -q "src/wip.txt" "$SNAP"; then
  echo "ok    precompact writes snapshot with dirty files"; PASS=$((PASS+1))
else
  echo "FAIL  precompact snapshot missing or incomplete"; FAIL=$((FAIL+1))
fi
run g7-precompact-snapshot.sh '{"cwd":"/tmp","trigger":"auto"}'
check "precompact silent outside GENESIS" 0 $RC "$OUT" ""
rm -rf "$T"
# resume loader surfaces the snapshot when present (mid-task safety net)
T=$(genesis_fixture)
printf '# Pre-compaction snapshot\n\n- Branch: main\n- HEAD: abc123 wip\n' > "$T/docs/registry/.session-snapshot.md"
run g7-session-resume.sh "{\"cwd\":\"$T\",\"hook_event_name\":\"SessionStart\"}"
check "resume surfaces pre-compaction snapshot" 0 $RC "$OUT" "Pre-compaction snapshot present"
rm -rf "$T"

echo "== usage-sensor (genesis-usage) =="
FAR=$(( $(date +%s) + 3600 ))   # realistic reset ~1h out, beyond the grace window
T=$(genesis_fixture)
# Stop payloads carry NO rate_limits (the real hook input shape); usage comes
# from the bridge file the statusline writes.
ubridge s-below 40 "$FAR"
urun usage-sensor.sh "{\"cwd\":\"$T\",\"session_id\":\"s-below\"}"
check "usage sensor silent below threshold" 0 $RC "$OUT" ""
[ -z "$OUT" ] || { echo "FAIL  usage sensor should be silent below threshold"; FAIL=$((FAIL+1)); PASS=$((PASS-1)); }
ubridge s-adv 95 "$FAR"
urun usage-sensor.sh "{\"cwd\":\"$T\",\"session_id\":\"s-adv\"}"
check "usage sensor advises near 5h cap (recommends /genesis:close)" 0 $RC "$OUT" "/genesis:close"
check "usage sensor advise emits systemMessage (visible, non-blocking)" 0 $RC "$OUT" "systemMessage"
urun usage-sensor.sh "{\"cwd\":\"$T\",\"session_id\":\"s-adv\"}"
check "usage sensor throttles repeat in same bucket" 0 $RC "$OUT" ""
[ -z "$OUT" ] || { echo "FAIL  usage sensor should throttle repeat in same bucket"; FAIL=$((FAIL+1)); PASS=$((PASS-1)); }
ubridge s-enf 96 "$FAR"
OUT=$(printf '%s' "{\"cwd\":\"$T\",\"session_id\":\"s-enf\"}" | GENESIS_USAGE_MODE=enforce "$USCRIPTS/usage-sensor.sh" 2>&1); RC=$?
check "usage sensor enforce blocks the stop (decision:block, exit 0)" 0 $RC "$OUT" "\"decision\": \"block\""
check "usage sensor enforce names /genesis:close in the block reason" 0 $RC "$OUT" "/genesis:close"
ubridge s-enf2 96 "$FAR"
OUT=$(printf '%s' "{\"cwd\":\"$T\",\"session_id\":\"s-enf2\",\"stop_hook_active\":true}" | GENESIS_USAGE_MODE=enforce "$USCRIPTS/usage-sensor.sh" 2>&1); RC=$?
check "usage sensor enforce respects stop loop guard" 0 $RC "$OUT" ""
# No bridge file at all: API users, or statusline not installed.
urun usage-sensor.sh "{\"cwd\":\"$T\",\"session_id\":\"s-nodata\"}"
check "usage sensor silent without a bridge file (API users / no statusline)" 0 $RC "$OUT" ""
# Stale bridge: data older than the freshness window is ignored.
ubridge s-stale 97 "$FAR" -1200
urun usage-sensor.sh "{\"cwd\":\"$T\",\"session_id\":\"s-stale\"}"
check "usage sensor ignores a stale bridge file" 0 $RC "$OUT" ""
[ -z "$OUT" ] || { echo "FAIL  usage sensor should ignore a stale bridge"; FAIL=$((FAIL+1)); PASS=$((PASS-1)); }
rm -rf "$T"
P=$(mktemp -d)
ubridge s-plain 97 "$FAR"
urun usage-sensor.sh "{\"cwd\":\"$P\",\"session_id\":\"s-plain\"}"
check "usage sensor advises generically outside GENESIS" 0 $RC "$OUT" "wrap up"
rm -rf "$P"

echo "== usage-sensor mid-turn (PostToolUse, opt-in) =="
MID="usage-sensor-midturn.sh"
T=$(genesis_fixture)
# Default off: silent even above threshold (opt-in, hot path).
ubridge s-mid 95 "$FAR"
OUT=$(printf '%s' "{\"hook_event_name\":\"PostToolUse\",\"tool_name\":\"Bash\",\"cwd\":\"$T\",\"session_id\":\"s-mid\"}" | "$USCRIPTS/$MID" 2>&1); RC=$?
check "mid-turn sensor silent when MIDTURN unset (opt-in)" 0 $RC "$OUT" ""
[ -z "$OUT" ] || { echo "FAIL  mid-turn should be silent by default"; FAIL=$((FAIL+1)); PASS=$((PASS-1)); }
# advise: warns the user and feeds Claude additionalContext.
OUT=$(printf '%s' "{\"hook_event_name\":\"PostToolUse\",\"tool_name\":\"Bash\",\"cwd\":\"$T\",\"session_id\":\"s-mid\"}" | GENESIS_USAGE_MIDTURN=on GENESIS_USAGE_MODE=advise "$USCRIPTS/$MID" 2>&1); RC=$?
check "mid-turn advise injects additionalContext" 0 $RC "$OUT" "additionalContext"
check "mid-turn advise names /genesis:close" 0 $RC "$OUT" "/genesis:close"
# enforce: decision:block AND a mechanical snapshot written by the hook itself.
ubridge s-mid2 96 "$FAR"
OUT=$(printf '%s' "{\"hook_event_name\":\"PostToolUse\",\"tool_name\":\"Bash\",\"cwd\":\"$T\",\"session_id\":\"s-mid2\"}" | GENESIS_USAGE_MIDTURN=on GENESIS_USAGE_MODE=enforce "$USCRIPTS/$MID" 2>&1); RC=$?
check "mid-turn enforce blocks (decision:block)" 0 $RC "$OUT" "\"decision\": \"block\""
if [ -f "$T/docs/registry/.session-snapshot.md" ]; then
  echo "PASS  mid-turn enforce writes a mechanical snapshot"; PASS=$((PASS+1))
else
  echo "FAIL  mid-turn enforce should write a snapshot"; FAIL=$((FAIL+1))
fi
# Shared throttle: the Stop sensor stays silent for a bucket mid-turn already fired.
OUT=$(printf '%s' "{\"hook_event_name\":\"Stop\",\"cwd\":\"$T\",\"session_id\":\"s-mid2\",\"stop_hook_active\":false}" | GENESIS_USAGE_MODE=enforce "$USCRIPTS/usage-sensor.sh" 2>&1); RC=$?
check "Stop sensor silent for a bucket already fired mid-turn (shared throttle)" 0 $RC "$OUT" ""
[ -z "$OUT" ] || { echo "FAIL  shared throttle should silence Stop after mid-turn fired"; FAIL=$((FAIL+1)); PASS=$((PASS-1)); }
rm -rf "$T"

echo "== gate config (modes + kill switch) =="
T=$(genesis_fixture); echo change > "$T/src/new.txt"
OUT=$(printf '%s' "{\"cwd\":\"$T\",\"stop_hook_active\":false}" | GENESIS_G7=warn "$SCRIPTS/g7-session-guard.sh" 2>&1); RC=$?
check "G7 warn advises without blocking (exit 0)" 0 $RC "$OUT" "G7 session gate"
OUT=$(printf '%s' "{\"cwd\":\"$T\",\"stop_hook_active\":false}" | GENESIS_G7=off "$SCRIPTS/g7-session-guard.sh" 2>&1); RC=$?
check "G7 off is silent" 0 $RC "$OUT" ""
[ -z "$OUT" ] || { echo "FAIL  G7 off should print nothing"; FAIL=$((FAIL+1)); PASS=$((PASS-1)); }
OUT=$(printf '%s' "{\"cwd\":\"$T\",\"stop_hook_active\":false}" | GENESIS_OFF=1 "$SCRIPTS/g7-session-guard.sh" 2>&1); RC=$?
check "GENESIS_OFF kill switch silences G7" 0 $RC "$OUT" ""
[ -z "$OUT" ] || { echo "FAIL  GENESIS_OFF should silence G7"; FAIL=$((FAIL+1)); PASS=$((PASS-1)); }
rm -rf "$T"
T=$(genesis_fixture)
OUT=$(printf '%s' "{\"cwd\":\"$T\",\"tool_input\":{\"file_path\":\"$T/src/new-thing.ts\"}}" | GENESIS_G1=warn "$SCRIPTS/g1-registration-nudge.sh" 2>&1); RC=$?
check "G1 warn advises without exit 2" 0 $RC "$OUT" "G1 registration gate"
rm -rf "$T"
# Stub osascript on PATH so the notify path is exercised WITHOUT firing a real
# desktop notification on the host running the tests.
mkdir -p "$TMPDIR/fakebin"; printf '#!/bin/sh\nexit 0\n' > "$TMPDIR/fakebin/osascript"; chmod +x "$TMPDIR/fakebin/osascript"
T=$(genesis_fixture)
ubridge s-notify 97 "$FAR"
OUT=$(printf '%s' "{\"cwd\":\"$T\",\"session_id\":\"s-notify\"}" | PATH="$TMPDIR/fakebin:$PATH" GENESIS_USAGE_NOTIFY=on "$USCRIPTS/usage-sensor.sh" 2>&1); RC=$?
check "usage sensor advises cleanly with NOTIFY=on (stubbed, no real notification)" 0 $RC "$OUT" "/genesis:close"
rm -rf "$T"

echo "== statusline (genesis-usage) =="
SL="$ROOT/plugins/genesis-usage/statusline/statusline.sh"
NOWT=$(date +%s)
OUT=$(printf '%s' "{\"model\":{\"display_name\":\"Opus\"},\"context_window\":{\"used_percentage\":3},\"rate_limits\":{\"five_hour\":{\"used_percentage\":69,\"resets_at\":$(( NOWT + 8040 ))}}}" | bash "$SL" 2>&1); RC=$?
check "statusline shows 5h usage" 0 $RC "$OUT" "5h 69%"
check "statusline shows reset countdown" 0 $RC "$OUT" "(2h"
OUT=$(printf '%s' "{\"model\":{\"display_name\":\"Opus\"},\"rate_limits\":{\"five_hour\":{\"used_percentage\":69,\"resets_at\":9999999999}}}" | bash "$SL" 2>&1); RC=$?
check "statusline omits absurd reset countdown" 0 $RC "$OUT" "5h 69%"
printf '%s' "$OUT" | grep -q '(' && { echo "FAIL  statusline should omit absurd countdown"; FAIL=$((FAIL+1)); } || true
# The statusline's second job: write the bridge file the Stop sensor reads.
rm -f "$TMPDIR/genesis-usage-rl.s-bridge.json"
printf '%s' "{\"session_id\":\"s-bridge\",\"model\":{\"display_name\":\"Opus\"},\"rate_limits\":{\"five_hour\":{\"used_percentage\":88,\"resets_at\":$(( NOWT + 3600 ))}}}" | bash "$SL" >/dev/null 2>&1
if [ -f "$TMPDIR/genesis-usage-rl.s-bridge.json" ] && grep -q '"used_percentage": 88' "$TMPDIR/genesis-usage-rl.s-bridge.json"; then
  echo "PASS  statusline writes the per-session rate_limits bridge file"; PASS=$((PASS+1))
else
  echo "FAIL  statusline should write the bridge file"; FAIL=$((FAIL+1))
fi

echo
echo "passed: $PASS  failed: $FAIL"
[ "$FAIL" -eq 0 ]

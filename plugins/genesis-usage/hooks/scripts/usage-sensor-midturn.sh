#!/bin/bash
# GENESIS usage sensor - mid-turn watch (PostToolUse hook, opt-in).
#
# The Stop sensor checks usage only at turn end. A single large multi-tool turn
# can cross a cap mid-flight, before Stop ever fires. This optional PostToolUse
# hook closes that gap: it runs after each tool call and reads the same
# statusline bridge file (kept fresh in real time by the statusline), so it can
# catch a crossing *between* tool calls.
#
# Opt-in via GENESIS_USAGE_MIDTURN=on (default off) - PostToolUse is a hot path,
# so it stays out of the way unless asked for. It shares the once-per-bucket
# throttle with the Stop sensor, so a given 5-point bucket fires once, whether
# mid-turn or at turn end.
#
#   advise  - systemMessage warning + additionalContext (you and Claude see it).
#   enforce - writes a mechanical snapshot itself (guaranteed capture) AND
#             decision:block so Claude runs /genesis:close before the next tool.
#             Only inside a GENESIS project.
#
# A hook cannot run /genesis:close itself; enforce writes the snapshot as a
# safety net and steers Claude to the proper close. Fails open like the Stop
# sensor: silent without python3, without a fresh bridge file, or on any error.
set -u

[ "${GENESIS_OFF:-}" = "1" ] && exit 0
# Opt-in and hot path: bail before doing any work unless explicitly enabled.
[ "${GENESIS_USAGE_MIDTURN:-off}" != "on" ] && exit 0
command -v python3 >/dev/null 2>&1 || exit 0

input=$(cat 2>/dev/null) || exit 0

printf '%s' "$input" | python3 -c '
import json, os, sys, time, tempfile, shutil, subprocess

def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None

try:
    d = json.load(sys.stdin)
except Exception:
    sys.exit(0)

mode = os.environ.get("GENESIS_USAGE_MODE", "advise").strip().lower()
if mode == "off":
    sys.exit(0)

def env_float(name, default):
    try:
        return float(os.environ.get(name, default))
    except (TypeError, ValueError):
        return default

th5   = env_float("GENESIS_USAGE_THRESHOLD", 90.0)
th7   = env_float("GENESIS_USAGE_WEEK_THRESHOLD", 85.0)
grace = env_float("GENESIS_USAGE_GRACE_SECS", 120.0)
fresh = env_float("GENESIS_USAGE_BRIDGE_MAX_AGE", 900.0)

cwd = d.get("cwd") or ""
sid = d.get("session_id") or ""
now = time.time()
safe = "".join(c for c in sid if c.isalnum() or c in "-_") or "anon"

# Same bridge the Stop sensor reads; the statusline keeps it fresh mid-turn.
p = os.path.join(tempfile.gettempdir(), "genesis-usage-rl." + safe + ".json")
try:
    with open(p) as f:
        b = json.load(f)
except Exception:
    sys.exit(0)
ts = num(b.get("ts"))
if ts is None or (now - ts) > fresh:
    sys.exit(0)
rl = b.get("rate_limits") or {}

def window(name, thresh):
    w = rl.get(name) or {}
    used = num(w.get("used_percentage"))
    if used is None or used < thresh:
        return None
    resets = num(w.get("resets_at"))
    if resets is not None and (resets - now) <= grace:
        return None
    delta = (resets - now) if resets is not None else None
    eta = int(delta) if (delta is not None and 0 < delta <= 8 * 24 * 3600) else None
    return {"used": used, "eta": eta}

w5 = window("five_hour", th5)
w7 = window("seven_day", th7)
if not w5 and not w7:
    sys.exit(0)

worst = max([w["used"] for w in (w5, w7) if w])
bucket = int(worst // 5 * 5)
# Shared throttle with the Stop sensor: one fire per rising 5-point bucket.
state = os.path.join(tempfile.gettempdir(), "genesis-usage." + safe + ".state")
last = -1
try:
    with open(state) as f:
        last = int((f.read().strip() or "-1"))
except Exception:
    last = -1
if bucket <= last:
    sys.exit(0)
try:
    with open(state, "w") as f:
        f.write(str(bucket))
except Exception:
    pass

def fmt_eta(eta):
    if eta is None:
        return "reset time unknown"
    return "resets in %dh%02dm" % (eta // 3600, (eta % 3600) // 60)

is_genesis = bool(cwd) and os.path.isdir(os.path.join(cwd, "docs", "registry"))

bits = []
if w5:
    bits.append("5h usage %d%% (%s)" % (round(w5["used"]), fmt_eta(w5["eta"])))
if w7:
    bits.append("7d usage %d%% (%s)" % (round(w7["used"]), fmt_eta(w7["eta"])))
head = "GENESIS usage sensor (mid-turn): " + "; ".join(bits) + "."

enforce = (mode == "enforce") and is_genesis

def git(*a):
    try:
        return subprocess.run(
            ["git", "-C", cwd, *a], capture_output=True, text=True, timeout=3
        ).stdout.strip()
    except Exception:
        return "?"

def write_snapshot():
    # Mechanical safety net mirroring g7-precompact-snapshot, written to the
    # same file so the resume loader surfaces it if the cap hits before
    # /genesis:close runs.
    reg = os.path.join(cwd, "docs", "registry")
    if not os.path.isdir(reg):
        return False
    if git("rev-parse", "--is-inside-work-tree") != "true":
        return False
    snap = os.path.join(reg, ".session-snapshot.md")
    tstamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    headln = git("log", "-1", "--pretty=%h %s")
    dirty = git("status", "--porcelain", "--untracked-files=all")
    lines = [
        "# Usage-cutoff snapshot (mechanical, auto-written by GENESIS usage sensor)",
        "",
        "Written %s mid-turn because usage crossed a cap (%s)." % (tstamp, "; ".join(bits)),
        "This is a breadcrumb, not a handoff. If you see it on resume, the last",
        "session may have hit a rate-limit cutoff before /genesis:close ran -",
        "reconcile it against SESSION_LOG.md, then continue.",
        "",
        "- Branch: %s" % branch,
        "- HEAD: %s" % headln,
    ]
    if dirty:
        lines.append("- Uncommitted changes:")
        lines += ["    " + ln for ln in dirty.splitlines()]
    else:
        lines.append("- Working tree clean.")
    try:
        with open(snap, "w") as f:
            f.write("\n".join(lines) + "\n")
        return True
    except Exception:
        return False

notify = os.environ.get("GENESIS_USAGE_NOTIFY", "off").strip().lower() in ("on", "1", "true")
if notify and shutil.which("osascript"):
    body = head.replace("\"", "\x27").replace("\\", "")
    try:
        subprocess.run(
            ["osascript", "-e",
             "display notification \"" + body + "\" with title \"GENESIS usage\""],
            capture_output=True, timeout=3)
    except Exception:
        pass

if enforce:
    saved = write_snapshot()
    note = " A mechanical snapshot was written to docs/registry/.session-snapshot.md." if saved else ""
    reason = (head + " Run /genesis:close now, before the next tool - capture "
              "mid-task state in SESSION_LOG before the cutoff." + note)
    print(json.dumps({"decision": "block", "reason": reason}))
else:
    if is_genesis:
        action = "Consider running /genesis:close to checkpoint before the cutoff."
    else:
        action = "Good moment to commit and wrap up before the limit resets."
    msg = head + " " + action
    print(json.dumps({
        "systemMessage": msg,
        "hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": msg}
    }))
sys.exit(0)
'
exit 0

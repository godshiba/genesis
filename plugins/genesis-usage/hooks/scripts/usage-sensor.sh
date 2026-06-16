#!/bin/bash
# GENESIS usage sensor (Stop hook).
#
# The missing trigger for the G7 emergency close. Claude Code exposes the
# subscriber `rate_limits` object (5-hour + 7-day windows, Pro/Max only,
# v1.0.80+) to the STATUSLINE input only - it is NOT present in hook input. So
# the companion statusline writes the latest rate_limits to a per-session bridge
# file on each render, and this Stop hook reads that file. At the end of each
# turn it checks usage and, when a window crosses a threshold while a reset is
# still far enough out to risk a cutoff, it acts:
#
#   advise  (default) - emits a systemMessage warning (visible, non-blocking).
#   enforce           - blocks the stop (decision:block) so Claude runs
#                       /genesis:close before ending. Only in a GENESIS project.
#
# Requires the genesis-usage statusline (the only source of rate_limits). A
# sensor, not a HUD: silent until near a cap, fires at most once per rising
# 5-point usage bucket per session. Fails open - silent without python3, without
# a fresh bridge file (API users, statusline not installed), or on any error.
set -u

# Global kill switch: GENESIS_OFF=1 silences every GENESIS hook.
[ "${GENESIS_OFF:-}" = "1" ] && exit 0

command -v python3 >/dev/null 2>&1 || exit 0

input=$(cat 2>/dev/null) || exit 0

# python prints the hook's JSON output (systemMessage / decision:block) straight
# to stdout; we pass it through and always exit 0 (blocking is via decision:block,
# not the exit code). Any error => empty stdout => Claude proceeds normally.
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
stop_active = bool(d.get("stop_hook_active", False))
now = time.time()

safe = "".join(c for c in sid if c.isalnum() or c in "-_") or "anon"

# rate_limits is not in the hook payload; read the statusline bridge file.
def read_bridge():
    p = os.path.join(tempfile.gettempdir(), "genesis-usage-rl." + safe + ".json")
    try:
        with open(p) as f:
            b = json.load(f)
    except Exception:
        return None
    ts = num(b.get("ts"))
    if ts is None or (now - ts) > fresh:
        return None
    return b.get("rate_limits") or {}

rl = read_bridge()
if not rl:
    sys.exit(0)

def window(name, thresh):
    w = rl.get(name) or {}
    used = num(w.get("used_percentage"))
    if used is None or used < thresh:
        return None
    resets = num(w.get("resets_at"))
    if resets is not None and (resets - now) <= grace:
        return None
    # Sane eta only: a 5h window resets within 5h, a 7d within 7d. Anything
    # beyond ~8 days is garbage or sentinel data - show "reset time unknown".
    delta = (resets - now) if resets is not None else None
    eta = int(delta) if (delta is not None and 0 < delta <= 8 * 24 * 3600) else None
    return {"used": used, "eta": eta}

w5 = window("five_hour", th5)
w7 = window("seven_day", th7)
if not w5 and not w7:
    sys.exit(0)

worst = max([w["used"] for w in (w5, w7) if w])
bucket = int(worst // 5 * 5)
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
head = "GENESIS usage sensor: " + "; ".join(bits) + "."

if is_genesis:
    action = "Run /genesis:close now - capture mid-task state in SESSION_LOG before the cutoff."
else:
    action = "Good moment to commit and wrap up before the limit resets."

enforce = (mode == "enforce") and is_genesis
if enforce and stop_active:
    sys.exit(0)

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

msg = head + " " + action
if enforce:
    # exit 0 + decision:block prevents the stop and feeds reason to Claude,
    # which then runs /genesis:close. stop_hook_active (above) guards the loop.
    print(json.dumps({"decision": "block", "reason": msg}))
else:
    # systemMessage is shown to the user without blocking the turn.
    print(json.dumps({"systemMessage": msg}))
sys.exit(0)
'
exit 0

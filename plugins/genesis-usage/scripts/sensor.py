#!/usr/bin/env python3
"""GENESIS usage sensor: one script for the end of a turn and, if switched on, between tool calls.

Claude Code hands the usage of the 5-hour and 7-day windows to the statusline only. The statusline of
this plugin writes them to a small file, and this hook reads it. When a window passes its limit and its
reset is not about to happen, it speaks up, once for every five points a window climbs:

  advise   (default) a warning on the screen; between tool calls Claude sees it too
  enforce  in a project with docs/registry/: Claude has to write the handoff first

Silent without a fresh file (API keys, no statusline) and on any error. At the end of a turn it also
sees to it that an update reaches the statusline, which setup had to copy out of the plugin.
"""
import filecmp
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time


def setting(name, default):
    return os.environ.get("GENESIS_USAGE_" + name, default).strip().lower()


def number(x, default=None):
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


def load(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def is_genesis(folder):
    d = os.path.realpath(folder) if folder else ""
    while d and d != os.path.dirname(d):
        if os.path.isdir(os.path.join(d, "docs", "registry")):
            return True
        d = os.path.dirname(d)
    return False


def renew_statusline():
    """Bring the copy up to date. True if the settings still name the folder of an old version instead."""
    mine = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "statusline", "statusline.sh")
    data = os.environ.get("CLAUDE_PLUGIN_DATA")
    copy = os.path.join(data or "", "statusline.sh")
    if data and os.path.isfile(copy) and not filecmp.cmp(mine, copy, shallow=False):
        shutil.copy(mine, copy + ".new")
        os.replace(copy + ".new", copy)  # in one step: it may be running
    home = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    line = str((load(os.path.join(home, "settings.json")).get("statusLine") or {}).get("command"))
    return "genesis-usage" in line and "/plugins/data/" not in line


def main():
    d = json.load(sys.stdin)
    between = d.get("hook_event_name") == "PostToolUse"
    old_statusline = not between and renew_statusline()
    mode = setting("MODE", "advise")
    if mode == "off" or between and setting("MIDTURN", "off") != "on":
        return
    here = is_genesis(d.get("cwd"))
    enforce = mode == "enforce" and here
    if enforce and d.get("stop_hook_active"):
        return  # Claude is already on it; do not use up the warning

    now = time.time()
    sid = "".join(c for c in d.get("session_id") or "" if c.isalnum() or c in "-_") or "anon"
    path = os.path.join(tempfile.gettempdir(), "genesis-usage.%s.json" % sid)
    told, news = load(path), []
    if old_statusline and not told.get("setup"):
        with open(path, "w") as f:
            json.dump(dict(told, setup=True), f)
        print(json.dumps({"systemMessage": "GENESIS usage: your settings still start the status line of an old "
                          "version, which no update reaches. Run /genesis-usage:setup once."}))
        return
    feed = load(os.path.join(tempfile.gettempdir(), "genesis-usage-rl.%s.json" % sid))
    if now - number(feed.get("ts"), 0) > number(setting("BRIDGE_MAX_AGE", "900"), 900):
        return

    for window, label, limit in (
            ("five_hour", "5h", number(setting("THRESHOLD", "90"), 90)),
            ("seven_day", "7d", number(setting("WEEK_THRESHOLD", "85"), 85))):
        w = (feed.get("rate_limits") or {}).get(window) or {}
        used, resets = number(w.get("used_percentage")), number(w.get("resets_at"))
        if used is None or used < limit:
            told.pop(window, None)  # a new window starts from zero, and so do the warnings
            continue
        left = resets - now if resets is not None else None
        if left is not None and left <= number(setting("GRACE_SECS", "120"), 120):
            continue
        step = int(used // 5 * 5)
        if step > told.get(window, -1):
            told[window] = step
            when = "resets in %dh%02dm" % (left // 3600, left % 3600 // 60) \
                if left is not None and left < 8 * 86400 else "reset time unknown"
            news.append("%s usage %d%% (%s)" % (label, round(used), when))
    with open(path, "w") as f:
        json.dump(told, f)
    if not news:
        return

    head = "GENESIS usage: " + "; ".join(news) + ". "
    if setting("NOTIFY", "off") in ("on", "1", "true") and shutil.which("osascript"):
        subprocess.run(["osascript", "-e", 'display notification "%s" with title "GENESIS usage"' % head.strip()],
                       capture_output=True, timeout=3)
    if enforce:
        print(json.dumps({"decision": "block", "reason": head + "Run /genesis:close now, so that the handoff "
                          "is written before the limit cuts this session off."}))
        return
    text = head + ("/genesis:close now writes the handoff before the cutoff." if here
                   else "A good moment to commit and wrap up.")
    out = {"systemMessage": text}
    if between:
        out["hookSpecificOutput"] = {"hookEventName": "PostToolUse", "additionalContext": text}
    print(json.dumps(out))


if __name__ == "__main__":
    if os.environ.get("GENESIS_OFF") != "1":
        try:
            main()
        except Exception:  # a hook must never get in the way of the work
            if os.environ.get("GENESIS_DEBUG"):
                raise

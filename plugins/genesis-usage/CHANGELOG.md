# Changelog — genesis-usage

## 1.3.0 — 2026-12-22

Found while auditing GENESIS for version 2.

Security:

- **The status line and the sensors ran Python files of the folder a session was
  opened in.** A `json.py` lying there was loaded instead of Python's own. Python is
  started isolated now. Your settings still start the old status line, so **run
  `/genesis-usage:setup` once after this update.**

Fixed:

- **An update could switch the sensor off for good.** Setup wrote the path of the
  installed version into `statusLine`, and that folder changes with every update.
  The script is now copied to the plugin's data folder, which stays, and the sensor
  keeps the copy up to date. If your settings still name an old folder, it says so
  once per session.
- **A nearly used week hid the 5-hour window.** Both shared one counter, so at 96%
  of the week a 5-hour warning at 91% never came. Each window has its own now.
- **No second warning after a reset.** In a session that lived through a reset the
  sensor stayed silent for the next window. It starts over now.
- **`enforce` could use up its warning without showing it**, when another Stop hook
  had already sent Claude back to work.
- **A GENESIS project was not recognised from a subfolder**, so `enforce` only
  warned there.

Added:

- **It works next to your own statusline.** Setup puts the feed in front of the
  one you have, instead of asking you to replace it.

Changed:

- One script instead of two that repeated each other. The settings keep their names
  and meanings.
- With `enforce`, the look between tool calls no longer writes
  `docs/registry/.session-snapshot.md`: GENESIS 2 reads the state of the tree itself.

## 1.2.0 — 2026-06-16

Added: **mid-turn watch** (opt-in).

The turn-end Stop sensor cannot catch a single large multi-tool turn that crosses
a cap mid-flight. This adds an optional **PostToolUse** hook that checks usage
after every tool call (reading the same statusline bridge, kept fresh in real
time), so a crossing is caught between tool calls.

- Enable with `GENESIS_USAGE_MIDTURN=on` (default off — PostToolUse is a hot
  path). Follows `GENESIS_USAGE_MODE`.
- **advise:** `systemMessage` warning + `additionalContext` for Claude, mid-turn.
- **enforce** (in a GENESIS project): writes a mechanical snapshot to
  `docs/registry/.session-snapshot.md` itself (guaranteed capture, surfaced by
  the resume loader) **and** `decision: block`s so Claude runs `/genesis:close`
  before the next tool. A hook cannot run the skill itself; the snapshot is the
  safety net behind the directive.
- Shares the once-per-bucket throttle with the Stop sensor (a bucket fires once,
  mid-turn or at turn end, never both). Toggling it needs a Claude Code restart.
- `/genesis-usage:setup` now offers it right after the cap questions; README ×3
  and the variable reference document it. Test suite +6 scenarios (55 green).

## 1.1.0 — 2026-06-16

Critical fix: the sensor never fired. It read `rate_limits` from the **Stop-hook
stdin**, but Claude Code delivers `rate_limits` to the **statusline input only** —
hook input has never contained it. Empirically confirmed against a live Stop
payload (keys: `cwd`, `session_id`, `stop_hook_active`, `effort`, … — no
`rate_limits`). So the sensor's data source was always empty and it stayed silent
regardless of usage.

Fixed:

- **Statusline → Stop-hook bridge.** The statusline (which *does* receive
  `rate_limits`) now writes the latest values to a per-session file in the temp
  dir on each render; the Stop hook reads that file. The statusline is now a
  **required data feed**, not an optional readout.
- **Visible advice.** `advise` mode previously wrote to stderr then `exit 0` —
  which Claude Code does not surface (exit 0 parses stdout JSON, ignores stderr).
  It now emits `{"systemMessage": …}`; `enforce` emits `{"decision":"block", …}`
  (exit 0) instead of relying on exit 2. Both are the documented Stop-hook output
  contract.
- New `GENESIS_USAGE_BRIDGE_MAX_AGE` (default 900s) ignores a stale bridge file.
- Docs (README ×3, setup skill) corrected: statusline is required; the
  hook-stdin claim removed. Test suite updated to feed data via the bridge and
  assert the JSON output contract (49 scenarios, all green).

## 1.0.0 — 2026-06-13

First stable release. The usage sensor is feature-complete and polished.

What 1.0 includes:

- **Sensor** (Stop hook) reads subscriber `rate_limits` and, near a cap with the
  reset still far off, warns (`advise`) or auto-runs `/genesis:close`
  (`enforce`). Throttled per rising 5-point bucket; fails open for API users.
- **Statusline** (opt-in) shows model, context %, and 5h/7d usage — each with a
  reset countdown, color-coded.
- **Desktop notifications** (`GENESIS_USAGE_NOTIFY`) for the away-from-terminal
  case, no menu-bar app required.
- **Fully tunable** — caps (5h/7d), mode, grace, notifications — via interactive
  `/genesis-usage:setup` or env vars, global or per-project. Honors `GENESIS_OFF`.
- READMEs in English, Chinese, and Russian. Covered by the repo test suite.

## 0.3.1 — 2026-06-13

Fixed:

- `/genesis-usage:setup` now treats the **weekly (7-day) cap as a first-class
  prompt** and writes both caps explicitly. Previously it framed the weekly cap
  as optional and left it at the default 85 without showing it, so it looked
  "silently set". A second argument sets it directly too:
  `/genesis-usage:setup 80 75`.

## 0.3.0 — 2026-06-13

Added:

- **Reset countdown in the statusline.** Each usage figure now shows when that
  window refreshes — `5h 69% (2h14m)  7d 10% (3d4h)` — dimmed, so you can see at
  a glance how long until the limit clears, not just how much is used. Omitted
  for implausible reset times (same >8d clamp as the sensor).

## 0.2.1 — 2026-06-13

Fixed:

- Reset countdown now shows "reset time unknown" for implausible `resets_at`
  values (beyond ~8 days) instead of an absurd multi-million-hour countdown.
- Test suite stubs `osascript` so the notification path is exercised without
  firing a real desktop notification on the machine running the tests.

## 0.2.0 — 2026-06-13

Tunability and reach.

Added:

- **Interactive `/genesis-usage:setup`.** Asks for the cap (5h/7d), mode, and
  notifications, then writes them into `settings.json` — no hand-editing JSON or
  memorizing env vars. `/genesis-usage:setup 80` sets the 5-hour cap directly.
- **Desktop notifications.** `GENESIS_USAGE_NOTIFY=on` posts a macOS notification
  when the sensor fires — an at-a-glance alert when you are working in another
  app, without a menu-bar app. Skipped silently where unsupported.
- Honors the global `GENESIS_OFF=1` kill switch.

Changed:

- README rewritten dual-audience (newcomer quickstart + full config reference +
  troubleshooting).

## 0.1.0 — 2026-06-13

Initial release. The trigger half of the GENESIS G7 emergency close.

Added:

- **Usage sensor (Stop hook).** Reads Claude Code's subscriber `rate_limits`
  (5-hour and 7-day windows) on stdin and acts when usage crosses a threshold
  with a reset still far enough out to risk a cutoff. `advise` mode (default)
  warns to stderr; `enforce` mode blocks the stop so Claude runs
  `/genesis:close`. Throttled to once per rising 5-point usage bucket per
  session. Fails open for API-key users (no `rate_limits` on stdin).
- **Optional statusline.** A lean one-line readout (model, context %, 5h/7d
  usage %, git branch) with color thresholds. Opt-in via `/genesis-usage:setup`
  — never overrides an existing statusline. Not a HUD by design.
- **`/genesis-usage:setup` skill.** Tunes the sensor (mode, thresholds, grace)
  and optionally wires the statusline.
- Covered by the repo hook test suite (7 sensor scenarios).

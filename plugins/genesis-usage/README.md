English | [中文](./README.zh-CN.md) | [Русский](./README.ru.md)

# GENESIS Usage Sensor

**Tells you to wrap up before a usage limit cuts the session off.**

Good displays of your usage exist already. This is a sensor: it stays quiet
until the 5-hour or the 7-day window of your plan is nearly used up, and then
says so while there is still time to write a handoff.

```text
GENESIS usage: 5h usage 91% (resets in 1h23m). /genesis:close now writes the
handoff before the cutoff.
```

---

## Install

Run the lines one at a time:

```text
/plugin marketplace add godshiba/genesis
```

```text
/plugin install genesis-usage@godshiba
```

```text
/genesis-usage:setup
```

Then restart Claude Code. `/genesis-usage:setup 80 75` sets both limits at once.

**It needs a Pro or Max plan and Python 3.** Claude Code has no usage numbers
for API keys, and it gets them only after the first reply of a session. Without
them the sensor stays silent.

---

## How it works

```text
Claude Code ── usage numbers ──> statusline ── small file ──> sensor
             (nobody else gets them)          (temp folder)   (end of every turn)
```

Claude Code hands the numbers to the statusline only, so the sensor cannot work
without it. Setup installs one:

```text
Opus 5.6  ctx 38%  5h 91% (23m)  7d 62% (3d4h)  main
```

If you have a statusline of your own, setup keeps it and puts the feed in front
of it. You see what you saw before.

The sensor speaks once for every five points a window climbs above its limit,
separately for the two windows, and starts over when a window is reset. It stays
silent when the reset is less than two minutes away.

---

## Settings

`/genesis-usage:setup` changes them for you. By hand, they go into the `env`
block of `~/.claude/settings.json`, or of `.claude/settings.json` in one project:

| Variable | Default | What it does |
|---|---|---|
| `GENESIS_USAGE_THRESHOLD` | `90` | The limit for the 5-hour window, in percent |
| `GENESIS_USAGE_WEEK_THRESHOLD` | `85` | The limit for the 7-day window |
| `GENESIS_USAGE_MODE` | `advise` | `advise` warns. `enforce` makes Claude write the handoff before it goes on, in a project with `docs/registry/`; elsewhere it warns. `off` switches it off |
| `GENESIS_USAGE_MIDTURN` | `off` | `on` also looks between tool calls, for turns that run long. Claude sees the warning too |
| `GENESIS_USAGE_NOTIFY` | `off` | `on` adds a macOS notification |
| `GENESIS_USAGE_GRACE_SECS` | `120` | Silent when the reset is this near |
| `GENESIS_USAGE_BRIDGE_MAX_AGE` | `900` | Numbers older than this many seconds do not count |
| `GENESIS_OFF` | unset | `1` silences this and the hooks of GENESIS |

They apply from the next session.

---

## If it never says anything

Most likely you are below the limit. Otherwise, in this order:

1. Is the statusline there? Without it the sensor has no numbers. Run
   `/genesis-usage:setup`.
2. Did you install it before version 1.3.0? Then your settings still start the
   statusline of the old version, and no update reaches it. The sensor says so once
   per session; run setup once more.
3. Are you on a Pro or Max plan, and has Claude replied at least once in this
   session?
4. Is `GENESIS_USAGE_MODE` set to `off`, or `GENESIS_OFF` to `1`?

---

## What it touches

Two small files for each session in the temp folder, a copy of the statusline in
its data folder, and the lines in `settings.json` that setup shows you. Later it
only reads `settings.json`, to see whether the statusline there is the current one.
No network calls and no telemetry. On any error it stays silent and lets the work go
on.

It works on its own. With [GENESIS](../../README.md) there is a handoff to write
when it speaks.

Something wrong?
[Report it](https://github.com/godshiba/genesis/issues/new?template=bug_report.yml)
and pick `genesis-usage`.

## License

MIT

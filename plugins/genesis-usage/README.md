English | [中文](./README.zh-CN.md) | [Русский](./README.ru.md)

# GENESIS Usage Sensor

A **sensor, not a HUD.** It stays quiet until you are about to hit a Claude Code
rate-limit cap, then tells you to checkpoint — or, if you ask it to, makes it
happen. It is the trigger half of the GENESIS G7 emergency close.

There are already good usage HUDs (claude-hud, cc-usage-monitor). This is not
another one. It answers a different question: not *"how much have I used?"* but
*"...so close the session cleanly, now, before the cutoff strands your work."*

---

## New here? The 30-second version

1. Install (three lines, run one at a time):

   ```text
   /plugin marketplace add godshiba/genesis
   /plugin install genesis-usage@godshiba
   /genesis-usage:setup
   ```

2. That's it. From now on, when you get near your 5-hour or weekly limit while
   actually working, Claude will warn you to run `/genesis:close` so you don't
   lose your place. The rest of this page is for when you want to tune it.

   Let `/genesis-usage:setup` install the **statusline** when it offers — it is
   the sensor's only source of usage data (see [What it actually
   does](#what-it-actually-does)). Without it the sensor stays silent.

**One caveat, told honestly:** the usage numbers only exist on **Claude.ai
Pro/Max** accounts (Claude Code v1.0.80+), and only **after Claude's first reply
in a session**. On API-key billing there is no rate-limit data, so the sensor
stays silent — that is expected, not a bug.

---

## What it actually does

Claude Code exposes the subscriber `rate_limits` object — `five_hour` and
`seven_day` windows, each with `used_percentage` and `resets_at` — to the
**statusline** input only; it is **not** present in hook input. So the sensor is
two cooperating parts:

1. The **statusline** (which does receive `rate_limits`) writes the latest
   numbers to a small per-session file in your temp dir on each render — the
   *bridge*.
2. A **Stop hook** (runs when each turn ends) reads that bridge file and decides
   whether to speak.

This is why the statusline is **required**, not cosmetic: it is the sensor's only
window onto your usage. `/genesis-usage:setup` installs both.

The Stop hook then acts:

- **advise** (default) — shows a one-line warning (`systemMessage`) and lets the
  turn end normally.
- **enforce** — blocks the turn (`decision: block`) so Claude runs
  `/genesis:close` before ending. Only inside a GENESIS project; elsewhere it
  falls back to advise.

It fires **at most once per rising 5-point usage bucket per session**, and only
when the window's reset is still far enough out to actually risk a cutoff — a
nudge at the right moment, not a nag every turn.

```
5h usage 91% (resets in 0h23m). Run /genesis:close now - capture mid-task
state in SESSION_LOG before the cutoff.
```

---

## Configuration

`/genesis-usage:setup` is the easy path — it asks what you want and writes it
for you. `/genesis-usage:setup 80` sets the 5-hour cap to 80 in one shot.

Prefer to do it by hand, or want the full list? Every option is an environment
variable. Set them **globally** in `~/.claude/settings.json` under `"env"`, or
**per-project** in that repo's `.claude/settings.json` (which overrides the
global value just for that repo — the right move when only some projects need a
tighter cap):

| Variable | Default | What it does |
|----------|---------|--------------|
| `GENESIS_USAGE_MODE` | `advise` | `advise` (warn), `enforce` (block so Claude closes), or `off`. |
| `GENESIS_USAGE_THRESHOLD` | `90` | 5-hour usage % that triggers. Set `80` to fire earlier. |
| `GENESIS_USAGE_WEEK_THRESHOLD` | `85` | 7-day usage % that triggers. |
| `GENESIS_USAGE_MIDTURN` | `off` | `on` adds the [mid-turn watch](#mid-turn-watch-catching-a-big-single-turn) — catches a crossing *between* tool calls, not just at turn end. |
| `GENESIS_USAGE_GRACE_SECS` | `120` | Stay silent if the window resets within this many seconds (it is about to refresh anyway). |
| `GENESIS_USAGE_BRIDGE_MAX_AGE` | `900` | Ignore the statusline bridge file if it is older than this many seconds (stale data). |
| `GENESIS_USAGE_NOTIFY` | `off` | `on` also posts a macOS desktop notification when the sensor fires. |
| `GENESIS_OFF` | unset | `1` silences this and every GENESIS hook entirely. |

Example — fire at 80%, watch mid-turn, and ping me even when I'm in another app:

```json
{
  "env": {
    "GENESIS_USAGE_THRESHOLD": "80",
    "GENESIS_USAGE_MIDTURN": "on",
    "GENESIS_USAGE_NOTIFY": "on"
  }
}
```

The turn-end sensor re-reads the environment every turn, so cap/mode/notify
changes take effect on the next turn — no restart needed. Two exceptions need a
restart: installing the statusline (below), and toggling `GENESIS_USAGE_MIDTURN`
(it registers a hook).

---

## Mid-turn watch (catching a big single turn)

The default sensor checks usage **at the end of each turn** (a Stop hook). That
is the right moment almost always — but a single large, multi-tool turn can cross
your cap *mid-flight*, before the turn ever ends. Mid-turn watch closes that gap.

Turn it on with `GENESIS_USAGE_MIDTURN=on` (default off). It adds a **PostToolUse
hook** that runs after every tool call and reads the same usage numbers (the
statusline keeps them fresh in real time), so a crossing is caught *between* tool
calls:

```
  tool A ─▶ mid-turn hook: 96%? ─▶ act now ─▶ (Claude redirects) ─▶ /genesis:close
                                                  instead of tool B
```

It follows your `GENESIS_USAGE_MODE`:

- **advise** — shows a `systemMessage` warning and feeds Claude an
  `additionalContext` note, so both you and Claude see it mid-turn.
- **enforce** (inside a GENESIS project) — does two things: it **writes a
  mechanical snapshot itself** to `docs/registry/.session-snapshot.md` (so your
  state is captured even if nothing else runs — the resume loader will surface it
  next session), **and** returns `decision: block` telling Claude to run
  `/genesis:close` before the next tool.

Two honest limits:

- A hook **cannot run `/genesis:close` itself** — it steers Claude to. The
  self-written snapshot is the guaranteed safety net behind that.
- It only fires after a **tool call**, so a turn that is one giant pure-text reply
  (no tools) is still only caught at turn end. In practice the turns that burn
  quota are tool-heavy, so this covers the real danger.

It reuses the same caps and the **once-per-bucket throttle** shared with the
turn-end sensor — so a given 5-point bucket fires once, whether mid-turn or at
turn end, never both. Default off because PostToolUse is a hot path; turn it on if
you run long agentic turns. **Toggling it needs a Claude Code restart** (it
registers a hook).

The zero-latency alternative is your own eyes: the statusline shows `5h 96%` in
red the moment you cross, and you can hit **Esc** and run `/genesis:close`
yourself. Mid-turn watch is the automated version of that.

---

## Desktop notifications

Set `GENESIS_USAGE_NOTIFY=on` and, when the sensor fires, you also get a native
macOS notification — so you find out you are near a cap even when Claude Code is
behind your browser or editor. It uses `osascript`; on systems without it, the
notification is skipped silently and the in-terminal warning still appears.

This is the lightweight answer to "what if I walk away" — no menu-bar app
required.

---

## The statusline (required data feed)

The statusline does double duty: it is both the readout you see and the **only
source of `rate_limits`** the sensor has (it writes the bridge file the Stop hook
reads). Install it via `/genesis-usage:setup`, or the sensor cannot fire.

The readout is a lean one line — `<model>  ctx 38%  5h 91% (23m)  7d 62% (3d4h)  <branch>` —
with usage colored green/yellow/red and a dimmed countdown after each figure
showing when that window refreshes. The first field is whatever model you are
running; the last is your current git branch.

Only one statusline can be active at a time, so setup never overrides an existing
one without asking. If you already run another statusline (e.g. a full HUD) and
do not want to replace it, the sensor cannot get its data — that is the one real
limitation of relying on the statusline feed. Deliberately minimal otherwise: no
tool/agent/todo parsing, no boxes.

---

## Troubleshooting

- **I never see anything.** Most likely working as intended. Check, in order:
  **is the genesis-usage statusline installed?** (it is the sensor's only data
  feed — run `/genesis-usage:setup` and accept the statusline). Are you on
  Pro/Max (not API keys)? Has Claude replied at least once this session? Are you
  actually above the threshold? Is `GENESIS_USAGE_MODE` set to `off`, or
  `GENESIS_OFF=1` set?
- **It warned once and went quiet.** By design — it fires once per rising
  5-point bucket per session, so it will speak again at the next bucket (e.g.
  90 → 95), not every turn.
- **It warned right before the limit reset.** Raise `GENESIS_USAGE_GRACE_SECS`
  so it stays quiet when a reset is imminent.
- **Enforce mode did not block.** Enforce only blocks inside a GENESIS project
  (one with `docs/registry/`); elsewhere it advises instead.

---

## Fail-open and privacy

Silent without `python3`, without the statusline bridge file (API-key users, or
no statusline installed), or on any parse error — it never blocks a turn in
`advise` mode, and never blocks outside a GENESIS project. It reads only what
Claude Code already hands it (hook stdin + the statusline input), makes no
network calls, and writes only two small files under your temp dir: a per-session
throttle file and the per-session rate-limits bridge file.

---

## Relationship to GENESIS

The [`genesis`](../genesis) plugin's `/genesis:close` has an emergency mode that
captures mid-task state before a cutoff. This sensor is what tells you (or
Claude) to run it at the right moment. Useful on its own; better together.

## Reporting a bug

Found a problem with the sensor? [Open a bug
report](https://github.com/godshiba/genesis/issues/new?template=bug_report.yml)
(pick `genesis-usage`), or see [CONTRIBUTING.md](../../CONTRIBUTING.md).

## License

MIT

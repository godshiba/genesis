English | [中文](./README.zh-CN.md) | [Русский](./README.ru.md)

[![CI](https://github.com/godshiba/genesis/actions/workflows/ci.yml/badge.svg)](https://github.com/godshiba/genesis/actions/workflows/ci.yml)

# GENESIS

A project operating system for Claude Code. One doctrine: **what isn't
registered doesn't exist.**

GENESIS gives a project a permanent memory that outlives any single session,
defines "done" as a set of mechanical gates instead of a feeling, and wires
those gates into Claude Code's hooks so the discipline runs itself — including
when *you* forget. It is a thin shell over Claude Code's existing architecture,
not a replacement for any of it: in a project that hasn't opted in, GENESIS is
completely silent.

Distilled from six real shipped projects (the evidence record is in
[ANALYSIS.md](./plugins/genesis/ANALYSIS.md)); the full doctrine is in
[MASTER.md](./plugins/genesis/MASTER.md); a worked end-to-end example is in
[EXAMPLES.md](./EXAMPLES.md).

---

## Contents

- [Why GENESIS exists](#why-genesis-exists) — the three problems it solves
- [The mental model](#the-mental-model--four-mechanisms-one-loop) — how the pieces fit
- [Install & setup](#install--setup)
- [How it works, end to end](#how-it-works-end-to-end) — the synergy, what calls what
- [The components in detail](#the-components-in-detail)
  - [The six registries](#the-six-registries) · [The seven gates](#the-seven-gates) ·
    [Slash commands](#slash-commands-skills) · [Agents](#agents) · [Hooks](#hooks) ·
    [The conduct layer](#the-conduct-layer)
- [Customize & control](#customize--control)
- [What it affects — and what it doesn't](#what-it-affects--and-what-it-doesnt)
- [Companion: genesis-usage](#companion-genesis-usage)
- [Companion: genesis-pace](#companion-genesis-pace)
- [Repo map](#repo-map) — navigate the source
- [Evolving GENESIS](#evolving-genesis) · [License](#license)

---

## Why GENESIS exists

Three taxes get paid on every multi-session project. GENESIS exists to stop
paying them.

**1. Amnesia.** Every Claude Code session starts blank. The model that knew why
you chose SQLite, which API lies in its own docs, and what the next step was —
gone the moment the session ends. The next session re-reads the tree, re-derives
the decisions, and steps on the same landmines. *GENESIS fix:* project knowledge
lives in repo files (the registries) that no session boundary can erase, and the
next session auto-loads the last handoff before you type a word.

**2. Drift.** A project begun without examined assumptions about scope,
architecture, and "done" slowly becomes something nobody decided to build.
*GENESIS fix:* the prep protocol forces the unasked questions — purpose, hard
constraints, and at least three explicit non-goals — before any code exists, and
the architecture is recorded as a contract, not a vibe.

**3. The two cutoffs.** A session ends two ways, both lossy: the context window
fills and Claude Code compacts the conversation into a summary, or the usage cap
is hit and it stops cold. *GENESIS fix:* a pre-compaction hook snapshots the
working tree before the summary, and `/genesis:close` (manually, or triggered by
the companion sensor) writes a real handoff before the cap — so either way the
next session resumes instead of restarting.

The throughline: **discipline that depends on memory fails; discipline wired into
files and hooks does not.**

---

## The mental model — four mechanisms, one loop

GENESIS is four kinds of thing working as one closed loop:

```
   ┌──────────────────────────────────────────────────────────────┐
   │  REGISTRIES   the memory.  Six markdown files in docs/registry/│
   │               that hold every decision, gotcha, issue, and     │
   │               handoff. The single source of truth.             │
   │                      ▲ read/write          ▲ read/write        │
   │  SKILLS  ────────────┘                     │   HOOKS  ─────────┘
   │  the verbs.  Slash commands you (or         the immune system.
   │  Claude) run to read and update the         Shell scripts that fire
   │  registries: init, close, decision…         automatically on Claude
   │        │ delegate read-heavy work           Code events — they nudge,
   │        ▼                                     block, snapshot, and
   │  AGENTS                                      resume without being asked.
   │  the researchers.  Read-only subagents
   │  a skill hands a big reading job to, so
   │  the main context window stays free.
   └──────────────────────────────────────────────────────────────┘
```

- **Registries** are the *state* — what the project knows. ([detail](#the-six-registries))
- **Skills** are the *operations* a person or Claude invokes. ([detail](#slash-commands-skills))
- **Agents** are *delegated analysts* — a skill sends read-heavy work (survey the
  tree, audit a big diff) to a subagent that burns its own context and returns
  only a conclusion. ([detail](#agents))
- **Hooks** are *mechanical enforcement* — they run on Claude Code's own events
  (session start, turn end, before commit, after a write), so the rules apply
  even when nobody remembers them. ([detail](#hooks))

Why four and not one: each gate gets *the strongest enforcement its nature
allows*. A rule a script can check becomes a hook. A rule that needs the
project's check command becomes a skill. A judgment call becomes an agent prompt.
Nothing is left as a slogan.

---

## Install & setup

### 1 — Install the plugin

Run these one at a time (each is a separate command — pasting both on one line
breaks the URL):

```text
/plugin marketplace add godshiba/genesis
```

```text
/plugin install genesis@godshiba
```

Optionally add the companion usage sensor (see
[genesis-usage](#companion-genesis-usage)):

```text
/plugin install genesis-usage@godshiba
```

And, just as optional, the rules for how much work a task deserves (see
[genesis-pace](#companion-genesis-pace)):

```text
/plugin install genesis-pace@godshiba
```

### 2 — Initialize a project

In any project, new or existing:

```text
/genesis:init
```

It interviews you about the **project** — purpose, hard constraints, success
criteria, at least three non-goals, and whether it gets tests or leans on
typecheck/lint. It does **not** ask you to choose gates: there is no setup
window, and all seven ship on. On an existing repo it reads your manifests, git
history, and existing design specs instead of asking. The output is a tailored
`CLAUDE.md` plus `docs/registry/`. That is the whole setup — the gates enforce
from here on, and the next session auto-resumes from the last handoff.

### 3 — Tune or silence gates (optional)

Every gate defaults to on. The easiest way to change that is
**`/genesis:config`** — an interactive walk that shows each gate's current value,
lets you set it to `on` / `warn` / `off`, and writes `settings.json` for you.
Prefer hand-editing? See [Customize & control](#customize--control).

---

## How it works, end to end

This is the synergy — the same registries, touched by skills, agents, and hooks,
across the life of a project. Follow one project through:

**① Prep — `/genesis:init`.** The skill runs five steps (interrogate,
investigate, architect, phase, generate). For non-trivial projects it *delegates*
the architecture step to the **`genesis-architect`** agent, which returns a
dependency-graph-as-contract and decision entries. The skill writes `CLAUDE.md`
and seeds `docs/registry/`: the architecture choices land in `DECISIONS.md`, the
risks in `ISSUES.md`, the phases in `ROADMAP.md`. The project now has a memory.

**② Build — hooks + capture skills, continuously.** As Claude writes code, hooks
fire automatically with no command:
- create a file not in `FILES.md` → **g1** nudges to register it (G1).
- write a `TODO`/`FIXME` with no issue id → **g3** nudges to file it (G3).
- edit an eslint/vitest config → **g2-config-guard** reminds that fixing code
  beats weakening a gate (G2/G6).
- run `git commit` → **g2-commit-reminder** injects "is the check command green?"
  (G2).

  And when something is worth keeping, a five-second capture skill writes it
  straight to a registry: `/genesis:landmine`, `/genesis:decision`,
  `/genesis:issue`. `/genesis:status` prints a one-screen dashboard any time.

**③ Verify — `/genesis:gate-check`.** Before a commit, this skill audits all
seven gates and reports pass/fail. For a large diff (10+ files) it *delegates* to
the **`gate-auditor`** agent, which reads the diff and registries and returns a
structured report — keeping the main window free. It never fixes silently; it
reports, then offers.

**④ End — `/genesis:close`.** The exit ritual: audit, settle the tree, and append
the `SESSION_LOG.md` handoff (what changed, repo state, the next concrete step).
Writing that entry is what satisfies the **g7-session-guard** Stop hook, which
would otherwise *block* a turn that changed code without a handoff. Close is the
proper way to clear the block.

**⑤ Survive the cutoffs — automatic.** If the context window fills mid-work, the
**g7-precompact-snapshot** hook writes a mechanical breadcrumb of the tree to
`.session-snapshot.md` before Claude Code compacts. If the usage cap looms, the
companion sensor tells you (or makes Claude) run `/genesis:close` first.

**⑥ Resume — automatic, zero cold start.** Next session, the
**g7-session-resume** hook (SessionStart) reads `docs/registry/` and injects the
last `SESSION_LOG` entry, the next unchecked `ROADMAP` task, the open-issue count,
and any snapshot — before you type. The loop is closed without anyone remembering
to read.

**⑦ Improve — `/genesis:learn`.** After shipping, this skill mines the registries
for lessons: a recurring landmine becomes a `CLAUDE.md` invariant; a rule this
project keeps bending becomes a recorded deviation; a pattern worth keeping
everywhere becomes a proposed change to the GENESIS templates upstream.

The heart of it is **G7, which is three coordinated pieces plus a safety net**:

```
  /genesis:close ──writes──▶ SESSION_LOG.md ──read by──▶ g7-session-resume (next session)
        ▲                         ▲
        │ satisfies               │ backstopped by
  g7-session-guard          g7-precompact-snapshot
  (Stop: blocks until           (PreCompact: breadcrumb
   the handoff exists)           if the window fills first)
```

Write side (a skill), enforce side (a Stop hook), read side (a SessionStart
hook), and a snapshot net for the compaction boundary. No single piece relies on
human memory.

---

## The components in detail

### The six registries

Live at `docs/registry/` in every GENESIS project — plain markdown, the project's
memory. Skeletons:
[`templates/registry/`](./plugins/genesis/templates/registry/).

| File | Question it answers | Discipline |
|------|--------------------|------------|
| [`FILES.md`](./plugins/genesis/templates/registry/FILES.md) | Where does everything live? | One row per concept/file; add the row when you add the file. |
| [`ISSUES.md`](./plugins/genesis/templates/registry/ISSUES.md) | What is broken, deferred, or limited? | Sequential `ISS-NNN`, severity-tagged, with an investigation path. Resolved entries move, never delete. |
| [`DECISIONS.md`](./plugins/genesis/templates/registry/DECISIONS.md) | Why is it built this way? | Append-only: decision, context, **alternatives rejected**, consequences. |
| [`LANDMINES.md`](./plugins/genesis/templates/registry/LANDMINES.md) | What will trip the next session up? | Inverted behavior, false assumptions, ordering traps. The most valuable file in the system. |
| [`SESSION_LOG.md`](./plugins/genesis/templates/registry/SESSION_LOG.md) | What happened, and what is next? | Newest on top. Concrete: file paths, what, why, the next step. Reference issues by id. |
| [`ROADMAP.md`](./plugins/genesis/templates/registry/ROADMAP.md) | What phase are we in, what is its gate? | Phases with acceptance criteria; the resume protocol reads the first unchecked task. |

### The seven gates

A task is "done" only when all seven pass. Each is enforced by the mechanism best
suited to it — that mapping is the whole design:

| # | Gate | Rule | Enforced by |
|---|------|------|-------------|
| G1 | Registration | Every new file gets a `FILES.md` row | **hook** `g1-registration-nudge` + `/genesis:gate-check` |
| G2 | Validation | Check command green; never proceed on red, never disable a test | **hook** `g2-commit-reminder` + `g2-config-guard`; run by `/genesis:gate-check`, `/genesis:close` |
| G3 | Issue | Every bug/deferral becomes `ISS-NNN`, not a TODO | **hook** `g3-todo-nudge` + `/genesis:issue` |
| G4 | Doc-sync | Change X → update doc Y, same commit (per the CLAUDE.md map) | **skill** `/genesis:gate-check`, `/genesis:docs` |
| G5 | Landmine | Gotchas recorded the moment they cost time | **agent** `gate-auditor` (probes) + `/genesis:landmine` |
| G6 | Decision | Non-obvious choices recorded with rejected alternatives | **agent** `gate-auditor` (probes) + `/genesis:decision` |
| G7 | Session | Work ends with a handoff: what changed, repo state, next step | **hook** `g7-session-guard` (blocks) + `/genesis:close` (writes) |

Three enforcement classes: **mechanical + generic** → hooks (G1, G3, G7 block/
nudge; G2's reminders); **mechanical + project-specific** → skills (running *your*
check command, auditing *your* doc-sync map); **judgment calls** → the agent,
which flags *probable* misses for G5/G6 rather than pretending grep can detect a
decision.

### Slash commands (skills)

Ten commands. Each is a markdown instruction file under
[`plugins/genesis/skills/`](./plugins/genesis/skills/); all interactive ones use
Claude Code's question UI, and all are safe to run any time (they read first,
write only what you confirm).

| Command | What it does | When | Touches |
|---------|--------------|------|---------|
| [`/genesis:init`](./plugins/genesis/skills/init/SKILL.md) | The prep protocol: interrogate → investigate → architect → phase → generate. Delegates architecture to `genesis-architect`. | Starting or retrofitting a project | writes `CLAUDE.md` + all registries |
| [`/genesis:docs`](./plugins/genesis/skills/docs/SKILL.md) | Curate scattered docs: inventory, classify, absorb registry-knowledge, **lift decisions out of specs**, reorganize behind an approval gate, one revertible commit. Delegates to `doc-curator`. | An existing repo with messy docs | moves docs; seeds registries |
| [`/genesis:config`](./plugins/genesis/skills/config/SKILL.md) | Interactively set each gate `on`/`warn`/`off` and write `settings.json`. | Tuning enforcement | `settings.json` `env` |
| [`/genesis:status`](./plugins/genesis/skills/status/SKILL.md) | Read-only one-screen dashboard: phase, open issues, registry sizes, last handoff age, tree state. | "Where are we?" | reads only |
| [`/genesis:gate-check`](./plugins/genesis/skills/gate-check/SKILL.md) | Audit all seven gates, report pass/fail, offer fixes. Delegates big diffs to `gate-auditor`. | Before a commit / end of task | runs check command; reads registries |
| [`/genesis:close`](./plugins/genesis/skills/close/SKILL.md) | The G7 exit ritual: audit, settle tree, write the `SESSION_LOG` handoff, sync roadmap, clear the snapshot. Has an emergency mode for an imminent usage cap. | Ending a session | `SESSION_LOG.md`, `ROADMAP.md` |
| [`/genesis:landmine`](./plugins/genesis/skills/landmine/SKILL.md) | Five-second capture of a gotcha. | Something just cost you ten confused minutes | `LANDMINES.md` |
| [`/genesis:decision`](./plugins/genesis/skills/decision/SKILL.md) | Record a choice with its rejected alternatives. | You chose between real options | `DECISIONS.md` |
| [`/genesis:issue`](./plugins/genesis/skills/issue/SKILL.md) | Register `ISS-NNN` with severity + investigation path; optional GitHub mirror. | A bug/deferral shouldn't live in a TODO | `ISSUES.md` |
| [`/genesis:learn`](./plugins/genesis/skills/learn/SKILL.md) | The feedback loop: mine registries for lessons; apply project-level ones, propose upstream template changes. | After shipping a phase/release | `CLAUDE.md` / proposes plugin PRs |

### Agents

Three read-only subagents in [`plugins/genesis/agents/`](./plugins/genesis/agents/).
A skill *delegates* to one when the work is read-heavy — the agent spends *its
own* context window on the reading and returns only the conclusion, so the main
window is preserved (the context-economy rule from the doctrine). Agents never
modify files; the main thread executes after you approve.

| Agent | Called by | Does | Returns |
|-------|-----------|------|---------|
| [`genesis-architect`](./plugins/genesis/agents/genesis-architect.md) | `/genesis:init` (step 3, non-trivial projects) | Designs the dependency-graph-as-contract: layers, permitted imports, one trust boundary, pure core vs impure shell | The graph + numbered invariants + `DECISIONS.md`-ready entries + the top architectural risk |
| [`gate-auditor`](./plugins/genesis/agents/gate-auditor.md) | `/genesis:gate-check`, `/genesis:close` (10+ file diffs) | Audits the working tree against all seven gates; runs the check command; probes G5/G6 as judgment calls | A structured `GATE AUDIT` report; G2-red is always an overall FAIL |
| [`doc-curator`](./plugins/genesis/agents/doc-curator.md) | `/genesis:docs` (>5 doc files) | Inventories and classifies every doc, detects gaps and staleness against the code, lifts decisions out of specs | A revertible migration plan + registry entries to seed + drafts for missing docs |

### Hooks

Seven shell scripts wired to Claude Code events in
[`plugins/genesis/hooks/hooks.json`](./plugins/genesis/hooks/hooks.json) (the
companion adds one more). They are how the gates run themselves. **Every hook
fails open**: outside a GENESIS project (no `docs/registry/`), or on a machine
without `git`/`python3`, it exits silently.

| Hook script | Event | Effect | Default toggle |
|-------------|-------|--------|----------------|
| [`g7-session-resume`](./plugins/genesis/hooks/scripts/g7-session-resume.sh) | SessionStart | Injects the last handoff, next roadmap task, open-issue count, and any snapshot as context | `GENESIS_RESUME` |
| [`g7-session-guard`](./plugins/genesis/hooks/scripts/g7-session-guard.sh) | Stop | **Blocks** (exit 2) ending a turn that changed code with no new `SESSION_LOG` entry | `GENESIS_G7` (`on`/`warn`/`off`) |
| [`g7-precompact-snapshot`](./plugins/genesis/hooks/scripts/g7-precompact-snapshot.sh) | PreCompact | Writes a tree-state breadcrumb to `.session-snapshot.md` before compaction | `GENESIS_PRECOMPACT` |
| [`g2-commit-reminder`](./plugins/genesis/hooks/scripts/g2-commit-reminder.sh) | PreToolUse · Bash | On `git commit`, injects "run the check command" — never blocks | `GENESIS_G2` |
| [`g1-registration-nudge`](./plugins/genesis/hooks/scripts/g1-registration-nudge.sh) | PostToolUse · Write | New, untracked file absent from `FILES.md` → nudge | `GENESIS_G1` (`on`/`warn`/`off`) |
| [`g3-todo-nudge`](./plugins/genesis/hooks/scripts/g3-todo-nudge.sh) | PostToolUse · Write\|Edit | New `TODO`/`FIXME`/`HACK`/`XXX` with no `ISS-` id → nudge (scans only the new content) | `GENESIS_G3` (`on`/`warn`/`off`) |
| [`g2-config-guard`](./plugins/genesis/hooks/scripts/g2-config-guard.sh) | PostToolUse · Write\|Edit | Editing an eslint/vitest/prettier-style quality config → reminder (compiler configs excluded) | `GENESIS_G2_CONFIG` (`on`/`warn`/`off`) |

`warn` keeps a hook's message but never blocks or interrupts (exit 0); `off`
silences just that hook. Only `g7-session-guard` ever blocks a turn; the rest
nudge (their message is shown to Claude, the action already happened).

### The conduct layer

Gates govern *artifacts*; the Conduct section in every generated `CLAUDE.md`
governs *behavior while producing them* — four rules adapted from Karpathy's
LLM-pitfall guidelines, wired to the gates: **surface assumptions** (an
assumption that shaped the approach is a G6 decision), **simplicity first**,
**surgical diffs** (which keeps G4 honest), **goal-driven steps** (state the
verify check up front — G2 as behavior). See
[`templates/CLAUDE.template.md`](./plugins/genesis/templates/CLAUDE.template.md).

How *much* work a task deserves — effort, agents, tests, reviews — is a separate
question with its own add-on: [genesis-pace](#companion-genesis-pace).

---

## Customize & control

Every gate has an intensity dial; you tune GENESIS instead of uninstalling it.

**The interactive way — [`/genesis:config`](./plugins/genesis/skills/config/SKILL.md).**
It reads the current state (global and per-project), walks each gate, and writes
the file for you. No JSON, no memorized variable names.

**The manual way — environment variables.** Set them **globally** in
`~/.claude/settings.json` under `"env"`, or **per-project** in a repo's
`.claude/settings.json` (which overrides the global value *there only*):

| Variable | Values | Default | Controls |
|----------|--------|---------|----------|
| `GENESIS_G7` | `on` / `warn` / `off` | `on` | Session gate. `on` blocks a turn that changed code without a `SESSION_LOG` entry; `warn` advises. |
| `GENESIS_G1` | `on` / `warn` / `off` | `on` | Unregistered-file nudge. |
| `GENESIS_G3` | `on` / `warn` / `off` | `on` | Orphan TODO/FIXME nudge. |
| `GENESIS_G2_CONFIG` | `on` / `warn` / `off` | `on` | Quality-config guard. |
| `GENESIS_G2` | `on` / `off` | `on` | Pre-commit validation reminder. |
| `GENESIS_PRECOMPACT` | `on` / `off` | `on` | Pre-compaction snapshot. |
| `GENESIS_RESUME` | `on` / `off` | `on` | Session-resume context loader. |
| `GENESIS_OFF` | `1` | unset | Master kill switch — silences every GENESIS hook. |
| `GENESIS_GITHUB` | `on` / `off` | `off` | Opt-in GitHub issue mirroring for `/genesis:issue`. Not a gate. Acts only if `gh` is installed + authed and the repo has a `github.com` remote — otherwise silently local. |

Claude Code reads these at startup, so start a new session after editing for a
change to take effect.

```json
// ~/.claude/settings.json — soften the one blocking gate everywhere
{ "env": { "GENESIS_G7": "warn" } }
```

```json
// <repo>/.claude/settings.json — silence two nudges in one noisy repo only
{ "env": { "GENESIS_G3": "off", "GENESIS_G2_CONFIG": "off" } }
```

```json
// turn every GENESIS hook silent without uninstalling
{ "env": { "GENESIS_OFF": "1" } }
```

Dialing a gate down is a deliberate choice — and recording *why* in
`DECISIONS.md` is the G6 gate doing its job. The companion
[genesis-usage](#companion-genesis-usage) has its own knobs.

---

## What it affects — and what it doesn't

**It affects** a project only after you run `/genesis:init` (or it finds a
`docs/registry/`). Then: it adds `docs/registry/` and a `CLAUDE.md`; the hooks
inject resume context at session start, nudge on writes, and the G7 guard can
block a turn end until you log a handoff; `/genesis:gate-check` and
`/genesis:close` run *your* check command.

**It does not affect** anything else. In a project without `docs/registry/`,
every hook is silent (fail-open). It makes **no network calls and has no
telemetry** — hooks read only what Claude Code hands them on stdin and write only
inside your repo (plus a tiny throttle file in the temp dir for the usage
sensor). It does **not** replace Claude Code's architecture — it composes with
your other plugins, agents, and skills (including learning systems like ECC:
GENESIS persists to repo files, they persist to their own state; no overlap). It
is **stack-agnostic**; hooks use `git`/`python3` when present and stay silent
when not. **git and GitHub are capabilities, not requirements:** with no repo
the registries, resume, and capture commands still work and nothing mentions
git — only the commit-aware gates go quiet; GitHub is touched only when you set
`GENESIS_GITHUB=on` and `gh` is installed and authed. It is plain markdown and
shell — [fork it](#evolving-genesis) and make it yours.

---

## Companion: genesis-usage

A separate, optional plugin in this marketplace — a usage **sensor, not a HUD**.
Claude Code exposes the subscriber `rate_limits` (5-hour and 7-day windows) to
the statusline, so the statusline feeds them to a Stop-hook sensor that, when you
near a cap with the reset still far off, recommends or auto-triggers
`/genesis:close` so a session ends with a clean handoff instead of a hard cutoff.
It is the *trigger* half of the G7 emergency close. The one-line statusline is the
required data feed; desktop notifications optional; same per-project/global env
model.

```text
/plugin install genesis-usage@godshiba
```

Full details in [plugins/genesis-usage/README.md](./plugins/genesis-usage/README.md).

---

## Companion: genesis-pace

A separate, optional plugin: one page of working rules that decide **how much
work a task deserves**. GENESIS says what must be recorded. Pace says how much of
a task to hand over at once, how to cut a big job between agents and which model
and effort each piece gets, what to test, who looks at the result, and when it is
finished. Its one line: *spend where a mistake is expensive, stop where nobody
would notice*.

The rules are built on Anthropic's playbook
[Getting the most out of Opus 5.6](https://claude.dev/blog/getting-the-most-out-of-opus-5-6/)
and on the record of 642 real agent runs; the source of every rule and what was
thrown away are in its [ANALYSIS.md](./plugins/genesis-pace/ANALYSIS.md). It is
not a discount: in short trials a request cost 1.6 to 4.1 times as much as with
Claude Code alone, because the result gets looked at and reviewed. There are no
hooks in it, and in a GENESIS project the gates win over its rules.

```text
/plugin install genesis-pace@godshiba
```

```text
/genesis-pace:setup
```

Full details in [plugins/genesis-pace/README.md](./plugins/genesis-pace/README.md).

---

## Repo map

```text
genesis/                            the marketplace repo
├── .claude-plugin/marketplace.json three plugins: genesis, genesis-usage, genesis-pace
├── README.md · README.zh-CN.md · README.ru.md
├── CHANGELOG.md · EXAMPLES.md · LICENSE
├── tests/run.sh                    hook test suite (45 scenarios, runs in CI)
└── plugins/
    ├── genesis/
    │   ├── .claude-plugin/plugin.json
    │   ├── MASTER.md               the doctrine — why each piece exists
    │   ├── ANALYSIS.md             the six-project autopsy it was distilled from
    │   ├── templates/              CLAUDE.template.md + the six registry skeletons
    │   ├── skills/                 init, docs, config, status, gate-check, close,
    │   │                           landmine, decision, issue, learn
    │   ├── agents/                 gate-auditor, genesis-architect, doc-curator
    │   └── hooks/                  hooks.json + 7 scripts (G7 guard/resume/snapshot,
    │                               G1/G3 nudges, G2 commit reminder + config guard)
    ├── genesis-usage/              the companion sensor (+ statusline, setup skill)
    └── genesis-pace/               the working rules (+ setup, brief, deep, shot,
                                    second-round, critic agent, ANALYSIS.md)
```

Start with [MASTER.md](./plugins/genesis/MASTER.md) for the *why*,
[EXAMPLES.md](./EXAMPLES.md) to see generated output, or any
[`skills/*/SKILL.md`](./plugins/genesis/skills/) to read exactly what a command does.

---

## Evolving GENESIS

The system is built to be modified — that is the point of its three layers
(doctrine → templates → automation, explained in
[MASTER.md](./plugins/genesis/MASTER.md)). A rule a project keeps violating is
wrong *for that project* (record the deviation); a pattern several projects
repeat belongs in the templates. [`/genesis:learn`](./plugins/genesis/skills/learn/SKILL.md)
is the mechanism: it turns project experience into either a local `CLAUDE.md`
edit or a PR-ready change against this repo. Plain markdown and shell — fork it
and make it yours.

## Reporting a bug

Found something broken, or have an idea? Open an issue — both forms are
pre-filled to ask for what a fix actually needs:

- [Report a bug](https://github.com/godshiba/genesis/issues/new?template=bug_report.yml)
- [Request a feature](https://github.com/godshiba/genesis/issues/new?template=feature_request.yml)

Include your Claude Code version (`claude --version`), the plugin version, and
the exact commands you ran. Redact any secrets before pasting logs.

## License

MIT

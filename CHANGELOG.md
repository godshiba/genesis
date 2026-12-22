# Changelog

## 2.0.0 — 2026-12-22

One way of working instead of a set of registries with alarms. Version 1 was
audited first; what was wrong with it, and what version 2 is worth, is in
[ANALYSIS.md](./plugins/genesis/ANALYSIS.md).

**To move a project:** `/plugin marketplace update godshiba`, a new session, then
`/genesis:init`. It shows what goes, asks once and makes one commit that one revert
undoes. Until then the new hooks work with the old files.

Security:

- **Version 1 ran Python files of the folder a session was opened in.** Its hooks
  started Python in a way that loads a `json.py` lying there instead of Python's own.
  Opening somebody else's repository was enough, whether or not it used GENESIS. The
  status line and the sensors of `genesis-usage` up to 1.2.0 did the same. Python is
  started isolated now. **Update even if you do not want to move a project yet**, and
  run `/genesis-usage:setup` once if you use that plugin.

Fixed:

- **The last handoff now reaches Claude.** The hook at the start of a session and
  the reminder before a commit printed their text in a form Claude Code ignores.
- **Ten everyday false alarms and silences**: a block right after setup, a block
  after a plain question, silence after a day of commits, silence in a subfolder,
  complaints about old TODOs and about the word "TODO" in a text, and more.
- `warn` told nobody; now it tells Claude.
- The handoff was cut after 900 characters, usually before its next step.
- Examples in a fresh registry were read as entries.

Added:

- **The page of rules**, `.claude/rules/genesis.md`: how much work a task deserves,
  how to check it, when to stop, when to use agents. It replaces the general half of
  the old `CLAUDE.md`, and updates replace it without touching your file.
- **From `genesis-pace`**, which is part of GENESIS now: `/genesis:brief` (cuts a big
  job for agents, with a model and an effort for each piece), `/genesis:deep`,
  `/genesis:shot`, `/genesis:second-round` and the `critic` agent. Whoever has
  `genesis-pace` installed is moved to `genesis` by the marketplace.
- **A date to show the project to people**, on top of the roadmap and in every
  session.
- `/genesis:close phase` prunes the memory, `/genesis:close now` writes the handoff
  before a limit.
- `/genesis:init global` installs the rules for every project, `remove` takes them
  out.
- `GENESIS_G4`: a document that names a file which is gone. And a reminder, which
  stops nothing, when a commit changes code but not the document that the table "When
  this changes" in `CLAUDE.md` ties to it.
- A word at the start of a session when a file of the memory has grown too long to be
  read.
- A rule for merges: both handoffs stay, the newer one on top.

Changed:

- **Four hooks instead of seven**, at three moments: the start of a session, a commit,
  the end of the work. A commit is stopped once with everything that is missing, and
  goes through the second time. What the same command changed just before the commit
  is looked at right after it. Nothing speaks after single edits any more.
- **Entries are short and get removed.** Every kind has a size and a reason to go;
  git keeps the rest. `FILES.md` became a map in `CLAUDE.md`, one row for each part
  of the project.
- **Agents no longer write into the registries.** They return their lines.
- `/genesis:status` and the first half of `/genesis:gate-check` are a script and
  answer at once.
- `GENESIS_G7=on` tells you once about a missing handoff. `block` is the old
  behaviour, made to work.

What replaced what:

| Version 1 | Version 2 |
|---|---|
| `/genesis:decision`, `/genesis:landmine`, `/genesis:issue` | `/genesis:note`; usually Claude writes the entry by itself |
| `/genesis:learn` | `/genesis:close phase` |
| `/genesis-pace:setup` | `/genesis:init global` |
| `/genesis-pace:brief`, `deep`, `shot`, `second-round` | the same names under `/genesis:` |
| agents `gate-auditor`, `genesis-architect`, `doc-curator` | the script behind `/genesis:gate-check`, a step of `/genesis:init`, a part of `/genesis:docs` |
| `docs/registry/FILES.md` | the map in `CLAUDE.md` |
| `docs/registry/.session-snapshot.md`, `GENESIS_PRECOMPACT` | gone: the start of a session reads the tree itself |
| `GENESIS_GITHUB` | gone: ask for "and open it on GitHub" |

`genesis-usage` has a
[changelog of its own](./plugins/genesis-usage/CHANGELOG.md): 1.3.0 comes with this
release and needs `/genesis-usage:setup` once more.

## 1.7.1 — 2026-06-15

Fixed:

- **`/genesis:config` now writes the whole walk, not just the diff.** It
  previously wrote only gates whose value *changed*, so a session where you kept
  most gates left almost nothing in `settings.json` — confusing, and easy to
  read as "it didn't save." Config now writes every value you confirm in the
  walk (even one kept at its default), actually writes the file rather than
  describing it, and echoes back the exact `"env"` block. "Visible, never
  silent," matching `/genesis-usage:setup`.

## 1.7.0 — 2026-06-15

The capability release. git and GitHub are now detected, never assumed — GENESIS
works cleanly with no repo, and never touches GitHub unless you opt in.

Added:

- **`GENESIS_GITHUB` toggle** (`on`/`off`, default `off`) — gates whether
  `/genesis:issue` mirrors issues to GitHub. Even when `on`, it acts only if the
  full capability chain holds (a `github.com` remote, `gh` installed, and
  `gh auth status` ok); otherwise it stays silently local. `gh` is a separate,
  side-effecting CLI that acts on GitHub's servers, so mirroring is strictly
  opt-in. Settable per-project or global via `/genesis:config`, which now
  detects and reports the capability honestly before offering it.

Changed:

- **git is detected, not assumed, everywhere.** With no git work tree,
  `/genesis:close`, `/genesis:status`, `/genesis:gate-check`, and the
  `gate-auditor` agent skip and never mention commits, branches, or repo state;
  `/genesis:init` omits the Workflow/commits section and the GitHub-mirror note
  from generated output. The registries, resume loader, and file-based gates
  work without git. (The hooks already failed open on git; this extends the same
  honesty to the skills and templates.)

## 1.6.0 — 2026-06-15

The usability release. The gate dials from 1.5.0 no longer require hand-editing
JSON, existing design specs are absorbed on retrofit, and the README is rebuilt
as a complete reference.

Added:

- **`/genesis:config`** — an interactive command that reads the current gate
  state (global and per-project), walks each gate showing its effective value,
  and writes your choice into the chosen `settings.json` under `"env"`:
  `on`/`warn`/`off` for the four warn-capable gates (`GENESIS_G7`,
  `GENESIS_G1`, `GENESIS_G3`, `GENESIS_G2_CONFIG`), `on`/`off` for the three
  that have no warn (`GENESIS_G2`, `GENESIS_PRECOMPACT`, `GENESIS_RESUME`).
  Offers a per-project or global write, returns a gate to default by removing
  its key, and — since dialing a gate down is a G6 decision — offers to record
  why with `/genesis:decision`. The hooks and their env-var contract are
  unchanged; this only makes them easy to set.

Changed:

- **Spec absorption on retrofit.** `/genesis:init` and the `doc-curator` agent
  now read existing design specs by shape, not by origin (`docs/specs/`, ADRs,
  RFCs, PRDs, a tool's own `*-design.md`) and lift each spec's chosen approach
  and rejected alternatives into `DECISIONS.md`, even below the doc count that
  triggers `/genesis:docs` — a spec's "why" now lands in the registry (G6)
  instead of staying buried in the spec.
- **README rebuilt** as a complete reference: the four mechanisms
  (registries/skills/agents/hooks) and how they compose, an end-to-end
  lifecycle walkthrough, per-component tables with source links, a customize /
  affects section, and a repo map — rebuilt in all three languages (en/ru/zh).

## 1.5.0 — 2026-06-13

The tunability release. Every gate now has an intensity dial; defaults are
unchanged, so existing installs behave identically until you choose otherwise.

Added:

- **Per-gate enforcement modes.** Each hook reads an env var: `GENESIS_G7`,
  `GENESIS_G1`, `GENESIS_G3`, `GENESIS_G2_CONFIG` take `on` (default — the
  current block/nudge), `warn` (advise to stderr, never block), or `off`.
  `GENESIS_G2` (commit reminder), `GENESIS_PRECOMPACT` (snapshot), and
  `GENESIS_RESUME` (resume loader) take `on`/`off`.
- **Master kill switch** `GENESIS_OFF=1` silences every GENESIS hook at once.
- Defaults preserve 1.4.0 behavior exactly. Dialing a gate down is a deliberate
  choice — and itself a G6 decision worth recording. Set it per-project in that
  repo's `.claude/settings.json` `env`, or globally in `~/.claude/settings.json`.

Changed:

- Test suite now isolates hook state in a throwaway TMPDIR and clears `GENESIS_*`
  env for determinism; expanded to 42 scenarios (mode dials + kill switch).
- README gains a Configuration section and a newcomer on-ramp.

## 1.4.0 — 2026-06-13

The cutoff-survival release. Completes the G7 loop for both ways a session
ends: the context window filling, and the usage cap being hit.

Added:

- **Pre-compaction snapshot hook (PreCompact).** Just before Claude Code
  compacts a long conversation into a lossy summary, a mechanical breadcrumb of
  repo state (branch, HEAD, uncommitted files) is written to
  `docs/registry/.session-snapshot.md`. If the session then ends mid-task
  before a proper close, the resume hook surfaces it next session so nothing
  about the working tree is lost across the compaction boundary. Fails open.
- **Emergency mode for `/genesis:close`.** The 5-hour and weekly rate-limit
  gauges are not exposed to hooks, so there is no automatic trigger — you are
  the sensor. When `/usage` shows the cap nearing, `/genesis:close` now has a
  fast path: capture exactly where mid-task work sits, append the SESSION_LOG
  handoff, and stop — without spending the remaining budget settling the tree.

Changed:

- **Resume loader** surfaces `.session-snapshot.md` when present (and
  `/genesis:close` deletes it once a real handoff supersedes it) — a symmetric
  write/read/supersede loop alongside the existing SESSION_LOG handoff.
- **Doctrine and template** now carry the two-cutoff model and a sharper
  delegation discipline: delegate read-heavy work to subagents to preserve the
  main context window, work in small batches, and checkpoint between them so a
  cutoff loses at most one batch. Propagated into every generated CLAUDE.md.
- Hook test suite expanded to 30 scenarios (snapshot write, fail-open, and
  resume surfacing).

## 1.3.0 — 2026-06-12

The trust release: mechanical beats instructional, applied to the plugin
itself.

Added:

- **Hook test suite** (`tests/run.sh`) — 26 scenarios covering all six hook
  scripts: blocking, nudging, loop prevention, and the fail-open guarantees
  (silent outside GENESIS projects).
- **CI** (GitHub Actions) — runs the hook tests, strict plugin/marketplace
  validation via the Claude Code CLI, and frontmatter/JSON structure checks
  on every push and pull request. Badge in the README.
- **`/genesis:status`** — read-only one-screen dashboard: current phase and
  next task, open issues by severity, last handoff age, registry sizes, tree
  state. Orientation in seconds; verification stays in gate-check.
- Tagged releases: v1.0.0 through v1.3.0 now exist as git tags with GitHub
  Releases.

## 1.2.0 — 2026-06-12

The doc curation release.

Added:

- **`/genesis:docs` skill + `doc-curator` agent.** Reorganizes existing
  documentation: inventories and classifies every doc, absorbs
  registry-shaped knowledge (decision records, gotcha notes, TODO lists)
  into the GENESIS registries, moves/merges files into a clean structure,
  flags claims that contradict the code, and writes missing docs from code
  evidence. Everything is presented as a migration plan behind an approval
  gate and executed as a single revertible commit via `git mv`. Knowledge is
  never lost: deletion only for junk or fully-absorbed sources.
- `/genesis:init` now offers the curation protocol when retrofitting a repo
  that carries more than a handful of doc files.

## 1.1.0 — 2026-06-12

The resume-loop and conduct release. Researched against
multica-ai/andrej-karpathy-skills and affaan-m/ECC; adopted what completed
existing GENESIS loops, rejected what duplicated other tools or added
dependencies.

Added:

- **Session-resume hook (SessionStart).** The read side of G7: the last
  SESSION_LOG handoff, next unchecked ROADMAP task, and open issue count are
  injected automatically when a session starts in a GENESIS project. Zero
  cold starts, mechanically.
- **G2 config guard (PostToolUse).** Editing a test/lint config (vitest,
  eslint, coverage, and similar) now reminds that fixing code beats weakening
  gates, and that intentional changes are G6 decisions. Compiler configs are
  deliberately excluded.
- **Conduct section** in generated CLAUDE.md files and the doctrine — four
  rules derived from Karpathy's LLM-pitfall guidelines (surface assumptions,
  simplicity first, surgical diffs, goal-driven steps), wired into gates
  G2/G4/G6 rather than pasted as slogans.
- **EXAMPLES.md** — a worked end-to-end example of generated output.
- **CHANGELOG.md** — this file.

Changed:

- README restructured: install-first, summary up top, example linked.
- README translations added: Chinese (README.zh-CN.md) and Russian
  (README.ru.md), with a language switcher on all three.

## 1.0.0 — 2026-06-11

Initial release: doctrine (MASTER.md), six-project analysis (ANALYSIS.md),
CLAUDE.md template with seven gates, six registry skeletons, seven skills
(init, gate-check, close, landmine, decision, issue, learn), two agents
(gate-auditor, genesis-architect), four enforcement hooks (G7 session guard,
G1 registration nudge, G3 issue nudge, G2 commit reminder).

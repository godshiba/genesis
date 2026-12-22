English | [中文](./README.zh-CN.md) | [Русский](./README.ru.md)

[![CI](https://github.com/godshiba/genesis/actions/workflows/ci.yml/badge.svg)](https://github.com/godshiba/genesis/actions/workflows/ci.yml)

# GENESIS

**A Claude Code plugin for projects that take weeks.** It gives Claude one way of
working: what to remember between sessions, how much work a task deserves, how to
split it between agents, and when to stop.

You answer one round of questions. From then on

- every session starts where the last one stopped,
- a big job is cut into pieces before any agent starts, each with a model and an
  effort that fit,
- what people will see gets looked at, read once by a fresh critic, and is then
  finished,
- a TODO without an issue, a skipped test, or a document that names a deleted file
  is pointed out once, when it is committed.

---

## Do you need it?

| Yes | No |
|---|---|
| The project will take weeks, and no session sees all of it | It will be done in a few days |
| You let several agents work at once | One session does everything |
| Decisions get lost, and somebody "repairs" what was meant that way | `CLAUDE.md` holds all there is to know |
| Work never ends: one more round, one more check | |

On a small project Claude Code alone is faster and cheaper. We measured it:
[the numbers](#what-it-costs).

---

## Start

Run the lines one at a time:

```text
/plugin marketplace add godshiba/genesis
```

```text
/plugin install genesis@godshiba
```

Then, in your project, new or old:

```text
/genesis:init
```

It reads what is there, asks at most four questions with a recommendation for
each, and writes a handful of short files. Claude Code will ask you to allow the one
that goes into `.claude/`. Then start a new session and work as you always do. There
is nothing to memorize.

If a command is not found yet, run `/reload-plugins`. The hooks need Python 3 and
stay silent without it.

---

## What changes

| You | What happens |
|---|---|
| open a session | Claude already has the last handoff, the commits made since, the next task and the days left until people see it |
| ask for a small edit | It is done and looked at. No plan, no notes, no agents |
| write one line about something big | Claude completes it from the project: for whom, when it is done, what stays as it is |
| give it a job for several agents | It shows you the cut first: the pieces, who does them, what you will be able to look at |
| ask for something "better" | One idea carried through, one critic, one pass of fixes, and a line about what is still weak |
| commit | A hook looks at the lines that go in. When something is missing, the commit is stopped once, and the second try goes through. When the same command changed the files first, the remark comes right after the commit |
| leave | `/genesis:close` writes the next step in eight lines. After three commits in a session without one you get a single reminder |

The same request twice, "make this page better, make it perfect":

![The front page of a small sample shop, made better by Claude Code alone and with GENESIS](./assets/same-request.png)

*100 seconds and $0.55 alone; 358 seconds and $1.65 with GENESIS. There you borrow a
lantern and carry it down the page.* More from the sample project, with the real
files: [EXAMPLES.md](./EXAMPLES.md)

---

## How it works

```text
CLAUDE.md                    what is special about this project     yours
.claude/rules/genesis.md     how to work, one page                  replaced by updates
docs/registry/               the memory                             short, gets pruned
```

### The memory

It holds what the code, the tests and git cannot tell: above all where the work
stands and what comes next. A trap or a choice that has a place in the code gets a
comment there instead. An entry is a few lines long, and every kind has a reason to
leave. Git keeps what left.

| File | Holds | An entry goes when |
|---|---|---|
| `SESSION_LOG.md` | The handoff: the next step first | Five newer ones exist |
| `ROADMAP.md` | The date, the phases, the "later" list | Its phase is closed |
| `DECISIONS.md` | What was chosen, what lost, and why | Another decision replaces it |
| `ISSUES.md` | What is broken or put off | The commit that fixes it |
| `LANDMINES.md` | What cost time and is not visible in the code | The trap is gone |

Agents read these files and do not write into them. They return their lines and
the session that leads adds them. In version 1 every agent wrote its own, and more
than half of all merge conflicts were in these files.

### A big job

Agents that run for hours are rarely stuck. They were given several jobs in one. So
the thought goes into the cut:

```text
                ┌─ 2a  other screens    Opus · medium ─┐
1  the base ────┼─ 2b  payment          Opus · high   ─┼──── 3  join, run every
   Opus · high  └─ 2c  export 40 icons  Sonnet · low  ─┘        check once, look
   goes alone      side by side, own files each                 at the whole
```

One agent gets one result you can open by itself. The base goes first and alone. A
brief holds what the agent cannot know. The model follows the kind of work, the
effort its difficulty and the price of a mistake:

| The piece | Model | Effort |
|---|---|---|
| Mechanical, a mistake shows at a glance | Sonnet | low |
| Has a clear brief: a feature, a text, an ordinary bug | Opus | medium |
| New or hard, or a mistake is costly: money, sign-in, data | Opus | high |
| The last check before something that cannot be undone | Opus | xhigh |

The sizes are for planning, not limits: a working agent is never cut off or
hurried.

### Seven gates

A small edit is done when somebody has looked at it. Anything bigger is done when:

1. **Map:** a new part of the project has a row on the map.
2. **Checked:** the tests that cover the change pass, and none was switched off.
3. **Issues:** what stays undone is an entry, not a TODO.
4. **Documents:** none of them says something untrue.
5. **Landmines:** what cost time is written down.
6. **Decisions:** a choice has its reason, and what lost.
7. **Handoff:** the next step is on top of the log.

A hook checks what a script can be sure about: 1, 3, part of 2 and part of 4. The
rest is judgement and stays with Claude and you. Why it is built this way:
[MASTER.md](./plugins/genesis/MASTER.md).

### The commands

Claude calls these itself when they fit:

| Command | What it does |
|---|---|
| `/genesis:init` | Sets a project up, moves one from version 1, or installs the rules for all projects (`global`) |
| `/genesis:brief` | Turns one line into a full request, or cuts a big job for agents |
| `/genesis:deep` | Raises Claude's effort to high until the end of the turn |
| `/genesis:shot` | Pictures of a page at desktop and phone width, frames of a hover, click or scroll, and what moved |
| `/genesis:second-round` | Checklists by kind of work: page, animation, post, README, payment |
| `/genesis:gate-check` | Checks what is about to be committed; `full` runs everything once |
| `/genesis:close` | Writes the handoff; `now` when a limit is near, `phase` also prunes the memory |

These are yours alone and cost nothing until you type them:

| Command | What it does |
|---|---|
| `/genesis:status` | One screen: the date, the next task, the handoff, open issues |
| `/genesis:note` | Writes a decision, a trap, an issue or a rule where it belongs |
| `/genesis:docs` | Puts scattered documents in order, in one commit you can revert |
| `/genesis:config` | Changes what is checked |

One agent comes with them: `critic`, fresh eyes on finished work. It reads only,
runs once and gives no marks.

---

## What it costs

The same small shop and the same eight sessions, from setup to "where do we
stand?", one run each:

| | Time | Cost |
|---|---|---|
| Claude Code alone | 263 s | $1.79 |
| GENESIS 1 | 415 s | $2.89 |
| **GENESIS 2** | **290 s** | **$2.30** |

The work was equally good. So on a small project you pay 28% more and get little for
it: Claude Code remembers a few decisions without help.

On a project half a year old, seven questions cost about the same with the memory and
without it. What only the memory knew was what comes next, and one trap in six; the
other five Claude found in comments and tests. So GENESIS does not make Claude faster.
It keeps what the code cannot say.

Work that people will see costs more on purpose, about 2 to 4 times as much, because
it is looked at on two screens and read by somebody who did not make it. In one
trial that reader found a refund that kept half of a customer's deposit while every
test was green.

In every session of your project GENESIS adds about 3,500 tokens to the context.
[All measurements, including what speaks against it](./plugins/genesis/ANALYSIS.md)

---

## Questions people ask

**How do code and documents stay together?** There are fewer documents to begin with:
the reason for a piece of code is a comment next to it. When a commit removes or
renames a file, Claude is shown the lines that still use the old name. What describes
your code stands in a table in `CLAUDE.md`, "when this changes, look at that". When a
commit changes the first and not the second, Claude is reminded. Whether the text is
still true remains a matter of judgement.

**What about branches?** The memory is plain files in git. Every branch has a handoff
of its own, and a session starts from the one it is on. Agents on parallel branches
only read. If two sessions have written on two branches, the second merge has a
conflict in the log, and a rule settles it: both handoffs stay, the newer one on top.
Before an unmerged branch is deleted, what it taught is carried over.

**And big features?** The roadmap holds the date, the smallest version worth showing
and phases with a "done when". `/genesis:brief` cuts the work: the base first, then
independent parts side by side, then one session joins them and checks the whole.
Every session leaves its next step in eight lines. In our trial that took twice the
time and money of Claude Code alone, and found a mistake with a customer's money.

**Does the memory stay short?** Every entry has a size and a reason to go. A session
gets only the top of it, so the start does not become more expensive with the years.
When a file has grown too long to be read, you are told at the next start, and
`/genesis:close phase` prunes it. One project went from 650,000 characters to 84,000
and lost no answer we asked for.

**Where does it end?**

- On a small project it costs more than it gives back. On a long one it is neither
  faster nor cheaper.
- The rules are instructions. Claude can miss one. Say so, and it usually recovers.
- The hooks see what Claude commits. Your own commits in a terminal go unchecked;
  `/genesis:gate-check full` looks at the whole branch.
- Every number here comes from a single run, and nobody has worked with version 2 for
  half a year yet.

---

## Settings

Everything is on. `/genesis:config` changes it, for one project or for all:

| Variable | Values | What it does |
|---|---|---|
| `GENESIS_RESUME` | `on`, `off` | What a session is given at its start |
| `GENESIS_G2` | `on`, `off` | The check of a commit, as a whole |
| `GENESIS_G1`, `GENESIS_G3`, `GENESIS_G4`, `GENESIS_G2_CONFIG` | `on`, `warn`, `off` | Its parts: map, TODO, documents, weakened tests |
| `GENESIS_G7` | `on`, `block`, `off` | Three commits in one session without a handoff: tells you once, or makes Claude write it |
| `GENESIS_OFF` | `1` | All hooks off |

The page of rules in your project is yours to edit. `CLAUDE.md` wins over it.

---

## Coming from GENESIS 1

```text
/plugin marketplace update godshiba
```

**Please update even if you keep your old files.** Version 1 could run a Python file
that lay in the folder you opened. An audit also found that its two main promises,
the handoff at the start and the reminder before a commit, had never reached Claude.
[What was wrong](./plugins/genesis/ANALYSIS.md#1-what-was-wrong-with-version-1)

Then, in a new session, run `/genesis:init` in the project. It shows what goes and
what stays, asks once, and makes one commit that one revert undoes. Until then the
new hooks work with your old files. A small project took 78 seconds and $0.65. One
with half a year of notes took six and a half minutes and $9.84, and 650,000
characters became 84,000.

If you installed `genesis-pace`, it is part of GENESIS now. The marketplace sends
you over by itself; `/genesis:init global` replaces its page of rules.
[What replaced which command](./CHANGELOG.md)

---

## Good to know

- **Outside your projects the hooks are silent.** They look for `docs/registry/`.
  Claude still sees the names of the commands there, about 860 tokens. No network
  calls, no telemetry.
- **Updates come when you ask:** `/plugin marketplace update godshiba` in a session,
  `claude plugin update genesis@godshiba` in a shell. To get them by themselves, open
  `/plugin`, Marketplaces, and turn on auto-update.
- **To remove it:** `/genesis:init remove`, then uninstall the plugin. Your
  `CLAUDE.md` and `docs/registry/` are plain files and stay.
- **`shot` needs Node 22 and Chrome** and has been tried on macOS only. Claude Code
  asks whether it may run; for work on pages, allow it for good.
- **Written for Opus 5.6** and tried in Claude Code 2.1.355. If your plan is short
  on Opus, move the `medium` row of the table to Sonnet first.

---

## Before a limit cuts you off

[genesis-usage](./plugins/genesis-usage/README.md) is a small plugin of its own. It
watches the 5-hour and weekly limits of a Pro or Max plan and tells you in time to
write the handoff:

```text
/plugin install genesis-usage@godshiba
```

---

## Taking part

[Report a bug or an idea](https://github.com/godshiba/genesis/issues/new/choose),
or read [CONTRIBUTING.md](./CONTRIBUTING.md). It is Markdown, one Python script and
one for pictures: small enough to read before you trust it.

## License

MIT

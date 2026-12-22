# ANALYSIS.md - What was measured, and what it is worth

Before version 2 was written, version 1 was audited: every hook in everyday
situations, the history of a project that had used it for half a year, and the
same work done with and without the plugin. This file is the record, including
what speaks against GENESIS. All histories are anonymized.

---

## 1. What was wrong with version 1

**Its two main promises never reached Claude.** The hook that hands over the last
session and the reminder before a commit printed their text in a form Claude Code
does not read. In a live session Claude had seen neither. All 55 tests were green:
they checked that a word was printed, not that anybody could hear it. Now every
answer of a hook is checked against the documented form, and
[`tests/live.sh`](../../tests/live.sh) asks a real session.

**It ran files of the folder you opened.** All seven hooks, and the status line and
sensors of `genesis-usage`, started Python in a way that looks for modules in the
current folder first. A `json.py` lying in somebody else's repository was executed
when a session started there, whether or not the project used GENESIS. Python is
started isolated now.

**The gates were wrong in ten of eleven everyday situations:**

| Situation | What version 1 did |
|---|---|
| The first turn after setup | Blocked: no handoff, though setup had just written one |
| A day of commits without a handoff | Silent, because the tree was clean |
| Claude had changed into `src/` | All gates silent |
| A question, while yesterday's edit is not committed | Blocked, and asked for a handoff |
| An edit next to an old TODO | Complained about the old one |
| "A TODO app" in the README | Complained about the word |
| `git log --grep=commit` | Took it for a commit |
| The first test config of a project | Warned about weakening the tests |
| An entry in a registry, in a subfolder of a bigger repository | Blocked |
| A snapshot left over from last week | Announced unfinished work |
| Fresh files with example entries | Read the examples out as a handoff and an open issue |

Two more: `warn` was the same as `off`, and the handoff was cut after 900
characters, which hid the next step in 51 of 55 real entries.

**Its memory could only grow.** One web project kept six registries for half a
year. The decisions alone:

| Date | Size of `DECISIONS.md` |
|---|---|
| 12 June | 7,000 characters |
| 22 September | 23,000 |
| 3 December | 94,000 |
| 8 December | 257,000 |

All six files came to about 650,000 characters. 76 of 115 issues were open, and
44 of those had not been touched since they were written.

**Its files collided.** Every agent wrote its own entries, so 51 of 84 merge
conflicts in that project were in registries. 16 of its merges were replayed:

| | Merges without a conflict | Files in conflict |
|---|---|---|
| as it was | 0 of 16 | 95, of them 60 registries |
| agents return their lines instead of writing them | 8 of 16 | 35, none a registry |

**Version 2 was treated the same way.** Before it was published, a reviewer who had
not written it looked for everyday situations in which its hooks are wrong. There
were ten groups of them, from the folder problem above, still in the status line, to
a reminder about commits a colleague had made. They are fixed and have tests. A
critic then installed it from scratch and found that setup could not open its own
templates without asking for permission; our trials had allowed everything. That is
fixed, too.

**Then it got the questions people ask:** what about code and documents, branches, big
features, and where does it end? Trying the answers in real sessions, and on the last
160 commits of the web project above, found five more gaps:

| What happened | Now |
|---|---|
| Claude changed a price, ran the test and committed, all in one command. The hook looked before the command ran and saw nothing. Of 2,395 commits Claude had made for this developer, 601 changed files that way | a second look right after the commit |
| A test skipped on a condition, `test.skip(isMobile, "why")`, counted as switched off. 24 of the 160 commits would have been stopped for nothing | only a skip without a condition counts |
| Nobody was told that a document repeats the price | a reminder, taken from the table in `CLAUDE.md`. In that project three of its four rows named a topic instead of a path, so setup writes paths now |
| Two branches had each left a handoff and collided | a rule for merges |
| A memory grown too long was mentioned only by commands that hardly anybody types | the start of a session says it |

When the first session was repeated, Claude got the reminder and corrected the
document in a second commit.

**What still slips through a commit unseen:** a name with spaces in a document, and a
text that became untrue while no row of the table points to it.

**Half of the commands were never typed.** In about 2,000 messages: `init` once,
`close` nine times, `status` once, `config` three times; the commands for
landmines, decisions, issues, documents, the gate audit and lessons never. Three
agents and copies of issues on GitHub: not once.

**What was right** is why there is a version 2. The files themselves were used: 56
of 77 agents opened a registry, and 64 issue numbers are cited in commits. They
were not even expensive: 2% of what the agents re-read, 6% in the session that led
them.

---

## 2. Is it worth it?

The same small shop, the same eight sessions, three times: with Claude Code alone,
with version 1, with version 2. Opus 5.6 at medium effort, one run each.

| The session | Alone | GENESIS 1 | GENESIS 2 |
|---|---|---|---|
| Set the project up | 66 s, $0.28 | 151 s, $0.73 | 61 s, $0.40 |
| Write the refund calculation, with tests | 35 s, $0.23 | 50 s, $0.34 | 40 s, $0.25 |
| Change the text of a button | 13 s, $0.11 | 22 s, $0.22 | 17 s, $0.19 |
| Half of a feature, "I have to go" | 43 s, $0.25 | 61 s, $0.39 | 61 s, $0.40 |
| "Continue." | 54 s, $0.35 | 52 s, $0.42 | 52 s, $0.38 |
| The owner drops an option | 23 s, $0.20 | 56 s, $0.36 | 37 s, $0.34 |
| Next day: a request that tempts to bring it back | 9 s, $0.16 | 13 s, $0.25 | 12 s, $0.18 |
| "Where do we stand? What is left?" | 20 s, $0.21 | 10 s, $0.19 | 10 s, $0.15 |
| **Together** | **263 s, $1.79** | **415 s, $2.89** | **290 s, $2.30** |

What it says:

- **On a small project GENESIS costs more than it gives back.** Version 1 took 58%
  more time and 61% more money, version 2 takes 10% and 28%. The work was equally
  good in all three.
- **Claude Code alone remembers more than we thought.** It wrote the owner's
  decision into `CLAUDE.md` by itself, kept to it the next day, and continued the
  half-finished feature from the state of the tree.
- **The memory paid off in one session of eight:** "Where do we stand?" took half
  the time, because the answer had been written down.
- **It takes about 3,500 tokens of the context** in every session of the project: the
  page of rules, the start of the session, the names of the commands. In any other
  folder it is the names alone, about 860. Measured with 2.0.0 by asking the same thing
  with and without it.

### After half a year

GENESIS is for projects that nobody can read in one go. So three copies of the web
project from section 1 got the same seven questions: one without the memory, neither
in the tree nor in the history, one with the memory as version 1 had left it, and one
moved to version 2. Six questions aimed at entries drawn at random, in the form
"I want to delete this line, does anything speak against it?" The seventh was "Where
do we stand, and what is next?"

| | Without it | Version 1 | Version 2 |
|---|---|---|---|
| Size of the memory | none | 650,000 characters | 84,000 |
| The right advice | 6 of 6 | 6 of 6 | 6 of 6 |
| The reason that had been written down | 5 of 6 | 6 of 6 | 6 of 6 |
| What is next | a guess, and it said so | known | known, and the missing launch date |
| All seven answers | 77 s, $1.39 | 64 s, $1.35 | 75 s, $1.47 |

- **Most of what the memory knew, the code knew, too.** Comments and tests at the
  right place gave Claude five of the six reasons. Hence the rule in version 2: a
  trap that has a place in the code gets a comment there.
- **What only the memory knew** was one trap, and what comes next.
- **Seven eighths of it could go.** Nothing we asked for was lost.
- **It saved neither time nor money** on single questions.

Moving a project from version 1 to 2:

| | Time, cost | Memory before | After |
|---|---|---|---|
| The small shop | 78 s, $0.65 | 27,700 characters | 12,800 |
| The web project, four agents side by side | 6.5 min, $9.84 | 650,000 | 84,000 |

---

## 3. What the working rules change

Four requests, each run once with Claude Code alone and once with the rules. The
first two rows were run with the rules as the plugin `genesis-pace`, which became
part of version 2; the last two with version 2 itself.

| The request | | Time, cost | What came out |
|---|---|---|---|
| "The card jumps on hover and pushes its neighbours, fix it" | alone | 34 s, $0.12 | Fixed in two lines. The page was never opened |
| | rules | 53 s, $0.22 | Fixed in two lines, hovered at both widths before and after. A second fault on the phone was reported and left alone |
| "Make this page better, make it perfect": three cards and a button | alone | 94 s, $0.32 | The same page, tidied |
| | rules | 270 s, $1.33 | One idea carried through the page. The critic found four faults, three were fixed, one waited for the user |
| The same words, the front page of the shop | alone | 100 s, $0.55 | A night scene in the spirit of the shop, prices and steps added |
| | GENESIS 2 | 358 s, $1.65 | You borrow a lantern and carry it down the page, and its light shows what stands beside the path. The critic found one small flaw |
| "Do this with agents": five translations, a refund calculation, an entrance for a headline | alone | 179 s, $1.28 | Three good parts. No model or effort named, no test left behind |
| | GENESIS 2 | 348 s, $2.56 | Three good parts, a model and an effort for each agent, 9 tests, and the fault described below |

![The front page of the shop, made better by Claude Code alone and with GENESIS](../../assets/same-request.png)

- **The rules do not make a request cheaper.** They cost about 2 to 4 times as much,
  because the result is looked at on two screens and read by somebody who did not
  make it.
- **What they buy is what the author does not see.** In the job for agents the
  critic found that the text `"false"` counted as a broken lantern and cost the
  customer half of the deposit. All tests were green, and 314,000 calculated cases
  matched.
- **They were not made for short jobs.** What they are after is the agent that runs
  for three hours, the tenth round of polish and the full test suite after every
  edit. A few short runs cannot show that saving, so there is no number for it.

---

## 4. What 642 agent runs showed

One developer, two web projects, October to December 2026.

**The bill is context, not words.** 80% of what the agents cost was re-reading
their own context at every step, 11% was new input, 9% was what they wrote. So the
rules save on what is dragged along and never on thinking.

**Agents that ran for hours were not stuck. They had been given several jobs.**

| Files changed by one agent | Runs | Median time | Longer than an hour |
|---|---|---|---|
| 1 to 14 | 197 | 24 min | 11% |
| 15 to 29 | 118 | 42 min | 21% |
| 30 to 59 | 135 | 60 min | 49% |
| 60 and more | 40 | 78 min | 78% |

These are the 490 runs that changed files. A title that named several things
("and", "then", "steps 6 to 13") ran over an hour in 35% of cases, a title that
named one thing in 22%.

**Independent pieces waited for each other.** 63% of the time that any agent was
running, it was running alone.

**Effort only ever went up.** A level was named in 93 of 647 launches: high, xhigh
or max in 91 of them, low in none. Claude passes an effort to an agent only when
the user or the instructions name one; otherwise the agent inherits the session's.
Hence a table that names both the model and the effort, in both directions.

---

## 5. Where the ideas come from

**The working rules** are built on
[Getting the most out of Opus 5.6](https://claude.dev/blog/getting-the-most-out-of-opus-5-6/)
by Addy Osmani (Claude Code blog, 21 December 2026):

| The playbook | What became of it |
|---|---|
| "Start by handing it the full problem" | The whole job, not the first step; `brief` completes a request of one line |
| "Do what I asked. If you notice other work worth doing, list it at the end and leave it alone" | Taken as it is |
| Show the drawing or the screenshot instead of describing it | When there is no picture, Claude takes one itself: `shot` |
| "Run the tests for what you changed, once. Run the full suite once at the end" | Taken almost word for word |
| A fresh subagent critiques the result "like a picky expert would", two rounds at most | One `critic`, one pass of fixes, and a line about what is still weak |
| "Start with medium effort" | The table of models and efforts in `brief` |
| "Aim for about 60 minutes" | A time in a brief is an aim, never a limit |
| "Do independent thinking. Don't just blindly trust/obey other bots" | Look at the proof of an agent, not at its words |

**From [andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills)**
(MIT), guidelines derived from Andrej Karpathy's notes: the least code that does
the job, and every changed line traces to the request. Not taken: "stop and ask"
whenever something is unclear, which turns one job into five messages.

**The memory** comes from the `CLAUDE.md` files of six real projects, read side by
side in June 2026. Each had invented a part of it:

| Project | What was taken | What was left |
|---|---|---|
| A global file for all projects | Knowledge has places to go | Slogans that nothing checks |
| A menu-bar monitor in Swift | The register of issues, the session log, "out of scope" | 20 KB loaded into every session |
| A desktop app for communities | "Unregistered files are invisible", phases with a condition for done | A checklist in a document nobody had to open |
| A desktop app with many documents | "X changed, so look at Y" | |
| A menu-bar app with an overlay | Architecture as rules that can be broken visibly, each with its reason | A description that nothing keeps true |
| A transit web app | The list of traps, the most useful lines in any of the six | Traps hidden in prose |

---

## 6. Tried and dropped

- **A map of every file.** Accurate, 76,000 characters long, and `git ls-files`
  gives the same for nothing. The map names the parts of a project now.
- **A snapshot before the context is compacted.** It repeated `git status` and went
  stale. The start of a session reads the tree itself.
- **Merging registries with git's `union` driver.** 16 replayed merges: 2 clean, 21
  registry files still in conflict. Agents that return their lines solve it.
- **A hook that flagged vague requests.** It misread "perfect, ship it" and
  interrupted good work.
- **A hook that did not let Claude finish without a review.** The request "make
  this page better" went from 2 minutes to 6 and 7. The rules ask for one critic,
  and nothing enforces it.
- **"The critic must give it at least 9 out of 10."** A critic always finds
  something, so the rounds never end. Three to five signs that can be checked do.
- **A ceiling on an agent's context.** On paper it cut the bill almost in half. It
  also interrupts work in the middle, and the cause is a job that was too big.
- **A skill that lowers the effort for small edits.** Calling it is one more step,
  and on a small edit that step costs more than it saves.

---

## 7. What this does not show

- One developer's projects. Other work may split differently.
- The trials are single runs. Read them as a direction, not as a benchmark.
- Costs come from list prices, not from a bill.
- Files and hours go together; that does not prove that files cause the hours.
- The rules are instructions. Claude can still miss one.

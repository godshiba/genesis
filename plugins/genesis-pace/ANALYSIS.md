# ANALYSIS.md — Where Every Rule Comes From

Pace was put together in three steps: take what Anthropic's playbook for Opus 5.6
advises, hold it against how real work went, keep what survived. This file is the
record: the source of each rule, what was measured, what was thrown away. The
history is anonymized.

| Source | What it is |
|---|---|
| **A** | [Getting the most out of Opus 5.6](https://claude.dev/blog/getting-the-most-out-of-opus-5-6/), Addy Osmani, Claude Code blog, 21 December 2026 |
| **B** | One developer's history: 642 agent runs in two web projects, October to December 2026 |
| **C** | [andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) (MIT), guidelines derived from Andrej Karpathy's notes on how models go wrong when they code |
| **D** | The [Claude Code documentation](https://code.claude.com/docs) on subagents, effort and prompt caching |

---

## 1. What the playbook says, and what became of it

| The playbook | The rule | Where it lives |
|---|---|---|
| "Start by handing it the full problem." When there is a score, a failing test or a number to beat, give it that and keep the rest open | The whole job, not the first step. The number is the goal, the way there is Claude's | Take the whole task; `brief` |
| "Before you start, tell me in a sentence or two what you plan to do…" | Taken word for word | Take the whole task |
| "Do what I asked. If you notice other work worth doing, list it at the end and leave it alone." | Taken word for word | Take the whole task |
| Show it the drawing or the screenshot instead of describing it | When there is no picture, Claude takes one itself, before the change and after | Look at it yourself; `shot` |
| "Whatever is not marked stays as it was." "Also tell me what in the drawings doesn't match up." | A "Leave alone" line in every brief; contradictions in a reference get reported | `brief` |
| "Run the tests for what you changed, once. Run the full suite once at the end…" | Taken almost word for word | Check in proportion |
| A follow-up should not say "improve it" but describe what better means | Checklists by kind of work; "better" has to carry one idea people will remember | `second-round`; Look at it yourself |
| "Get a rough version working end to end…" Then a fresh subagent critiques it "like a picky expert would" | Rough version, look, one fresh critic, one pass of fixes, an honest line about what is still weak | Work that people will see; `critic` |
| Set a limit to the number of rounds, "two rounds max" | One critic and one pass. More only for money, sign-in, contracts and people's data | Know when to stop |
| "Start with medium effort." Try low where you can check quickly | The table of models and efforts | Agents |
| "Aim for about 60 minutes" speeds long tasks up, though a few stopped before they were finished | A brief names a rough time as an aim, never as a limit. A job that turns out bigger returns the rest | Agents |
| "Do independent thinking. Don't just blindly trust/obey other bots." | An objection from another agent is an opinion, not an order | Agents |
| Write key rules in CLAUDE.md instead of relying on another agent to pass them on | The rules are a file that every session loads, and most subagents with it | `setup` |
| Check your CLAUDE.md for old rules that now hurt | Setup lists the lines that pull the other way and changes nothing without a yes | `setup` |

The playbook also recommends Fable 5.2 for leading a large team of agents or for
days of unattended work. That is a choice of session (`/model`), so it is not in
the rules.

---

## 2. What the history showed

**The bill is context, not words.** By list prices, 80% of what the agents cost
was re-reading their own context at every step, 11% was new input and 9% was what
they wrote: 29 billion tokens read again to write 56 million. That is why the rules
save on what is dragged along and never on thinking.

**Agents that ran for hours were not stuck. They had been given several jobs.**
The clearest sign was how many files one brief led to:

| Files changed by one agent | Runs | Median time | Longer than an hour |
|---|---|---|---|
| 1 to 14 | 197 | 24 min | 11% |
| 15 to 29 | 118 | 42 min | 21% |
| 30 to 59 | 135 | 60 min | 49% |
| 60 and more | 40 | 78 min | 78% |

These are the 490 runs that changed files. The other 152 searched, read or
reviewed.

Titles gave it away too. A title that named several things ("and", "then",
"steps 6 to 13", "round 2") ran over an hour in 35% of cases, a title that named
one thing in 22%. Hence: one agent, one result, and a second look at any piece
that will change more than about 15 files.

**Independent pieces waited for each other.** 63% of the time that any agent was
running, it was running alone. Hence: the base first, then the rest side by side.

**Effort only ever went up.** A level was named in 93 of 647 launches: high, xhigh
or max in 91 of them, low in none. Claude may pick a model for an agent on its
own, but it passes an effort only when the user or the instructions ask for one
(D); otherwise the agent inherits the session's. Hence a table that names both,
in both directions.

---

## 3. What the Karpathy guidelines added

Taken: the least code that does the job, and changes that trace to the request.
GENESIS itself has carried them in its conduct layer since 1.1.0.

Not taken literally: "stop and ask" whenever something is unclear, and tests as
the success criterion for everything. The first turns one job into five messages.
Pace asks only when the answer changes what gets built and Claude cannot find it
out. The second is right for logic and wrong for a layout.

---

## 4. Trials

Four requests, each run once without Pace and once with it: a fresh copy of a
small sample project, Opus 5.6 at medium effort, no personal settings.

| The request | | Time | Cost | What came out |
|---|---|---|---|---|
| "the card jumps on hover and pushes its neighbours, fix it" | alone | 34 s | $0.12 | Fixed in two lines. The page was never opened |
| | Pace | 53 s | $0.22 | Fixed in two lines, hovered at both widths before and after. Reported a second fault on the phone and left it alone |
| "make this page better, make it perfect": three cards and a button | alone | 94 s | $0.32 | The same page, tidied: larger title, a phone layout, no jumping |
| | Pace | 270 s | $1.33 | One idea carried through the whole page. The critic found four faults: three were fixed, one waits for the user's answer |
| The same words, the front page of a small shop | alone | 100 s | $0.55 | A night scene in the spirit of the shop, prices and steps added, a dead button that now leads somewhere |
| | Pace | 404 s | $1.99 | One idea: the lantern you borrow travels down the page and hangs on the pier at the end. The critic found three faults, all fixed |
| "do this with agents": five translations, a refund calculation, an entrance for a headline | alone | 179 s | $1.28 | Three agents, no model or effort named. Three good parts; the calculation was checked, but no test was left behind |
| | Pace | 328 s | $2.06 | Three agents with a model and an effort each, 33 tests next to the calculation, one critic, who found an error message in two languages that did not say what to do |

What the pairs say:

- **Pace does not make a small request cheaper.** It cost 1.6 to 4.1 times as
  much, because it looks at the page and has finished work read by somebody else.
  The rules and the descriptions of the skills add about 3,000 tokens to the
  context of a session.
- **Not everything got better.** Both refund functions gave the same answer in all
  24,310 cases they were compared on, and the entrance made without Pace was as
  good an idea as the one made with it. One run with Pace left a local server
  running.
- **What they cannot show** is the saving Pace is after: the job that would have
  run for three hours, the tenth round of polish, the full suite after every edit.
  That shows in weeks of work, not in a few short runs.

The trials and a review of these texts also turned up faults in the rules: two
critics for one job, the forgotten server, a skill that could lower the effort it
was meant to raise. They were fixed, and the trials were not repeated after that.

---

## 5. Tried and dropped

- **A hook that flagged vague requests.** It misread everyday phrases such as
  "perfect, ship it" and interrupted good work.
- **A hook that did not let Claude finish without a review.** The request "make
  this page better" went from 2 minutes to 6 and 7, and from $0.61 to about $2.
  The rules now ask for one critic, and nothing enforces it.
- **"The critic must give it at least 9 out of 10."** A critic always finds
  something, so the rounds never end. Three to five signs that can be checked do
  the same job and have an end.
- **A ceiling on an agent's context.** On paper, compacting at 200,000 tokens
  would have cut the agents' bill almost in half. It also interrupts work in the
  middle, and the cause is a job that was too big. Pace cuts the job instead.
- **Raising the effort without looking first.** The level of a skill replaces the
  level of the session. In sessions at xhigh and max `deep` was a step down to
  high, so the rules now call it only from low or medium.
- **A skill that lowers effort for small edits.** It works, but calling it is one
  more step, and on a small edit that step costs more than it saves.

---

## 6. What this does not show

- One developer, two web projects. Other work may split differently.
- Files and hours go together; that does not prove that files cause the hours.
- Costs are computed from list prices, not taken from a bill.
- The trials are single runs. Read them as a direction, not as a benchmark.
- The last step of `setup`, writing the file, has not been seen in an automated
  run: Claude Code asks a person for permission there, and a script cannot answer.
- These are instructions, not enforcement. Claude can still miss one.

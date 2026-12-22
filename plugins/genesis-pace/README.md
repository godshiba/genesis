English | [中文](./README.zh-CN.md) | [Русский](./README.ru.md)

# GENESIS Pace

**Spend where a mistake is expensive. Stop where nobody would notice.**

One page of working rules for Claude Code, plus the few tools they lean on. They
settle how much work a task deserves: how much of it to hand over at once, how
hard to think, how to split it between agents, what to test, who looks at the
result, and when it is finished.

The rules are built on Anthropic's playbook
[Getting the most out of Opus 5.6](https://claude.dev/blog/getting-the-most-out-of-opus-5-6/)
and on the record of 642 real agent runs. Where each rule comes from, what was
measured and what was thrown away is in [ANALYSIS.md](./ANALYSIS.md).

**What it costs:** about 3,000 tokens of context in every session, and more work
on whatever people will see. In four short trials that made a request 1.6 to 4.1
times as expensive as with Claude Code alone. [What you get for it](#what-changes).

---

## New here? The 30-second version

1. Install. Run the lines one at a time:

   ```text
   /plugin marketplace add godshiba/genesis
   ```

   ```text
   /plugin install genesis-pace@godshiba
   ```

   ```text
   /genesis-pace:setup
   ```

   If the last command is not found yet, run `/reload-plugins` or start a new
   session.

2. Setup asks one question, every project or only this one, and writes one file.
   Claude Code will ask you to allow that write.
3. Start a new session and work as you always do. There is nothing to memorize.

Changed your mind? Run `/genesis-pace:setup remove` before you uninstall the
plugin, or delete the file yourself.

---

## What changes

The same requests, run once with Claude Code alone and once with Pace:

| You ask | Claude Code alone | With Pace |
|---|---|---|
| "The card jumps on hover and pushes its neighbours, fix it" | Two lines, fixed. The page was never opened | Two lines, fixed, and hovered at desktop and phone width before and after. A second fault on the phone is reported and left alone |
| "Make this page better, make it perfect", said about a shop that lends lanterns | A night scene in the spirit of the shop; the dead button now leads somewhere | One idea carried through the whole page: the lantern you borrow travels down it with you. A fresh critic finds three faults, they get fixed, and it stops there |
| A job in three parts, with agents: translations, a refund calculation, a headline entrance | Three good parts. No model or effort named, no test for the refund | A model and an effort for each agent, 33 tests for the refund, one critic at the end, who catches an error message that did not say what to do |

![The front page of a small sample shop, made better twice: by Claude Code alone and with Pace](./assets/same-request.png)

*The second row of the table: one sentence, one run each. Claude Code alone took
100 seconds and $0.55, Pace 404 seconds and $1.99.*

**It is not a discount.** You pay for somebody looking. What Pace is meant to
save is at the other end: the agent that runs for three hours, the tenth round of
polish, the full test suite after every edit. Short trials cannot show that, so
this page does not put a number on it. All the trials, including what did not get
better, are in [ANALYSIS.md](./ANALYSIS.md#4-trials).

---

## How a big job is cut

Agents that run for hours are rarely stuck. In the runs behind these rules they
had been given several jobs in one. So the thought goes into the cut, before
anything is launched, and you see it first:

```text
                ┌─ 2a  other screens    Opus · medium ─┐
1  the base ────┼─ 2b  payment          Opus · high   ─┼──── 3  join, run every
   Opus · high  └─ 2c  export 40 icons  Sonnet · low  ─┘        check once, look
   goes alone      side by side, own files each                 at the whole
```

- **One agent, one result** that you can open, run or read by itself. A title
  that needs "and" or "steps 6 to 13" is several jobs, and so is a piece that
  will change more than about 15 files.
- **The base goes first and alone**: the data shape, the shared styles, one
  finished example. Everything else is built on it.
- **A brief says what the agent cannot know**: the goal, its files, what is
  already decided, how the result will be judged, what to return.
- **The sizes are for planning, not limits.** A working agent is never cut off.
  If the job turns out bigger, it finishes the part it is on and returns the rest.

### Which model, how much effort

| The piece | Model | Effort |
|---|---|---|
| mechanical, and a mistake shows at a glance: find, rename, export, one clear edit in many places | Sonnet | low |
| has a clear brief: a feature, a page in an existing look, a text, an ordinary bug | Opus | medium |
| new or hard, or a mistake is costly: architecture, motion from scratch, money, sign-in, data | Opus | high |
| the last check before something that cannot be undone | Opus | xhigh |

Claude may choose a model for an agent by itself, but it sets an effort level
only when you or your instructions name one. So the rules name it.

Its own level Claude cannot change by typing `/effort`. A skill can:
`/genesis-pace:deep` has `effort: high` in its header, which sets the level until
the end of the turn; on current models the prompt cache survives it. Claude calls
it before it cuts a big job or touches money, sign-in or data, and only from low
or medium: in a session at `xhigh` or `max` it would be a step down.

---

## What is inside

| Piece | What it does | When |
|---|---|---|
| [`rules/genesis-pace.md`](./rules/genesis-pace.md) | The page of rules. Read it, it takes five minutes | Every session, once installed |
| [`/genesis-pace:setup`](./skills/setup/SKILL.md) | Installs, updates or removes that page, and lists instructions of yours that say the opposite | Once, and after an update |
| [`/genesis-pace:brief`](./skills/brief/SKILL.md) | Turns one line into a full request, or cuts a big job into briefs for agents. [Nine examples](./skills/brief/examples.md), before and after | A big request in one line |
| [`/genesis-pace:deep`](./skills/deep/SKILL.md) | Raises Claude's effort to high until the end of the turn | Hard or costly work |
| [`/genesis-pace:shot`](./skills/shot/SKILL.md) | Takes a page's picture at desktop and phone width, records a hover, click or scroll, lists what moved | Before and after a visual change |
| [`critic`](./agents/critic.md) (agent) | Fresh eyes on finished work. Reads only, runs once, gives no marks | When a first complete version stands |
| [`/genesis-pace:second-round`](./skills/second-round/SKILL.md) | Checklists by kind of work: page, animation, post, README, anything that cannot be undone | The critic uses them; so can you |

Claude calls all of these itself when the rules say so. You can type the
commands yourself, too.

---

## With GENESIS, or without

They answer different questions. **GENESIS** keeps what a project knows and holds
the line on what must be recorded. **Pace** decides how much work a task
deserves. **[genesis-usage](../genesis-usage/README.md)** warns before a usage
limit cuts a session off. Each installs on its own and none needs the others.

In a GENESIS project its gates win over these rules: that is the first thing the
page says.

---

## Good to know

- **These are instructions, not enforcement.** There are no hooks, no network
  calls and no telemetry. Claude can still miss a rule; say so, and it will
  usually recover.
- **`shot` needs Node 22+ and Chrome**, and has been tried on macOS only. If
  Chrome is not found, set `CHROME_PATH`.
- **Written for Opus 5.6** and tried in Claude Code 2.1.355. If your plan is
  short on Opus, move the `medium` row of the table to Sonnet first.
- **The file is yours.** Shorten it, change the table, drop what does not fit.
  Setup will not overwrite your edits without asking. A project's own
  `CLAUDE.md` wins over it.

Something wrong or missing?
[Open an issue](https://github.com/godshiba/genesis/issues/new/choose).

## License

MIT

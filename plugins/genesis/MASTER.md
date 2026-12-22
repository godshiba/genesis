# MASTER.md - How GENESIS works, and why

What Claude follows in a project is one page:
[templates/rules/genesis.md](./templates/rules/genesis.md). This file explains
how that page, the project's memory, the hooks and the commands work together.
What was measured, and what was wrong with version 1, is in
[ANALYSIS.md](./ANALYSIS.md).

---

## 1. The doctrine

**What isn't written down doesn't exist.** A session ends and takes everything
it knew with it. What has to survive goes into a file in the repository.

**The best place is where nobody can miss it.** A trap or a choice that has a place
in the code gets a comment there. In a project half a year old, Claude found the
reasons for five of six traps and choices, drawn at random, in the code alone. What it
could not find there was what came next. So the handoff and the roadmap are the heart
of the memory, and the rest of it is for what has no place in the code.

**What nobody can read doesn't exist either.** Memory that only grows protects
nobody: after half a year the decisions of one project filled 257,000
characters. So an entry is a few lines long, and every kind of entry has a
reason to leave. Git keeps what left.

**Spend where a mistake is expensive, stop where nobody would notice.** The same
care for a button colour and for a payment wastes the first and starves the
second.

---

## 2. Where each thing lives

| Place | What it holds | Why there |
|---|---|---|
| `CLAUDE.md` | what is special about this project: commands, a map, its own rules | Every session and most agents load it, so it stays at about 60 lines. It is yours: GENESIS writes it once |
| `.claude/rules/genesis.md` | how to work, the same in every project | Loaded just as often. It belongs to the plugin, so an update replaces this file and never touches yours |
| `docs/registry/` | the memory | Read when it is needed. The start of a session gets only the top of it, and a word when a file has grown too long to be read |
| four hooks | what has to happen without anybody thinking of it | They run by themselves, so they must be right |
| the commands | work that has steps | Until one is called, a session carries at most its name and what it is for |
| one agent, the critic | eyes that did not watch the work being made | It starts without the author's opinion |

---

## 3. One loop

```text
/genesis:init          one round of questions: CLAUDE.md, the rules, a roadmap with a date
      |
session starts         hook: the last handoff, what happened since, the next task
      |
a request ----------+- a small edit      do it, look at it once, done
      |             +- a feature         "done when", build it, check what it touches
      |             +- a big job         /genesis:brief cuts it: the base alone, then
      |                                  agents side by side, then join them and look
      |
people will see it?    look at it, one critic, one pass of fixes, stop
      |
a commit               hook: stops it once if a script can see something missing,
      |                and looks again right after it
      |
/genesis:close         the next step on top of the handoff; what is done leaves the memory
      |
a phase ends           people see it. /genesis:close phase makes the memory readable
                       again, and what people said decides what comes next
```

The date at the top of the roadmap holds the loop together. It turns "one more
round" into a decision: does this help somebody by then, or does it go on the
"later" list?

---

## 4. The seven gates

They say when work is done. A small edit is done when somebody has looked at it.

| Gate | True when | Who checks |
|---|---|---|
| **G1 Map** | a new part of the project has a row on the map | the commit hook |
| **G2 Checked** | the tests that cover the change pass, a changed screen was looked at, nothing was switched off to get there | Claude; the hook sees a skipped test and a disabled rule |
| **G3 Issues** | what stays undone is an entry, not a TODO | the commit hook |
| **G4 Documents** | none of them says something untrue | the hook sees the name of a file that is gone, and reminds of the other side of "When this changes, look at that"; the rest is judgement |
| **G5 Landmines** | what cost time is written down, in a comment at that place if there is one | judgement |
| **G6 Decisions** | a choice is written down with what lost and why | judgement |
| **G7 Handoff** | the next step stands on top of the log | the end of the session |

Judgement stays judgement. A script that guesses whether something was "a
decision" would be wrong often enough to be switched off, and then it would no
longer catch what it can see.

---

## 5. When a hook may speak

Version 1 had seven hooks. Tried in eleven everyday situations, they were wrong
in ten: silent after a day of unlogged commits, loud after a simple question. An
alarm like that teaches everybody to ignore alarms. So a hook has to pass three
questions:

1. **Is it right?** It looks at the lines a commit adds, not at whole files or
   single edits, and it never stops anything on a guess.
2. **Does it reach the one who can act?** Claude can fix a commit. Only the user
   knows whether they are about to leave, so the reminder about the handoff goes
   to the user.
3. **Does it speak once?** A commit is stopped one time. If what it found is
   right as it is, the same commit goes through, and the next ones are not asked
   about it again. What only might be wrong, such as a document that belongs to the
   changed code, is a reminder and stops nothing.

Three moments were left: the start of a session, a commit, the end of the work. A
commit gets two looks. Before it is made it can still be stopped. After it everything
in it can be seen: of 2,395 commits Claude had made for one developer, 601 came from a
command that changed files first, and the first look is too early for those. All of
them are silent outside a project with `docs/registry/`, without Python, and on
any error of their own.

---

## 6. Agents and the memory

Two rules join the two halves of the system.

**The cut comes first.** Agents that run for hours are rarely stuck; they were
handed several jobs in one. One agent gets one result, the base goes first and
alone, and a brief holds what the agent cannot know. The craft is in
[/genesis:brief](./skills/brief/SKILL.md), which loads when it is needed. It is
not on the page of rules, because every agent would carry it through each of its
steps without ever using it.

**Agents read the memory and do not write into it.** They return the lines, and
the session that leads adds them. In a project where every agent wrote its own
entries, none of 16 merges was clean, and 63% of the files in conflict were
registries.

---

## 7. What is deliberately not here

- **A hook after every edit.** Half-finished work always looks wrong.
- **A map of every file.** `git ls-files` knows better. The map says what a
  folder's name does not.
- **A snapshot before the context is compacted.** It repeated `git status` and
  went stale. The start of a session looks at the tree as it is.
- **An agent that audits the gates.** A script does it in a tenth of a second.
- **Issues copied to GitHub.** Say "and open it on GitHub" when you want one.
- **Marks out of ten.** A critic always finds something, so a mark never ends
  the work.

---

## 8. Changing it

The page of rules in your project is yours to edit, and `CLAUDE.md` wins over it
anyway. An update shows the differences before it replaces an edited page.

A rule that only gets in the way is wrong for that project: take it out. If it is
wrong for everybody, [say so](https://github.com/godshiba/genesis/issues/new/choose).
Before you add a rule, find the mistake it would have prevented. Before you add a
hook, run it through the three questions above.

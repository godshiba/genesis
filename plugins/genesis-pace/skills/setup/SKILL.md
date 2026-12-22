---
name: setup
description: Install, update or remove the Pace rules - says what they change, asks whether they should apply to every project or only to this one, writes one rules file, and points out existing instructions that say the opposite. Use after installing or updating genesis-pace, or when the user asks to set up, update or remove the Pace rules.
argument-hint: "[global | project | remove]"
---

# /genesis-pace:setup - Install the rules

A plugin cannot add standing instructions by itself. This skill copies one file
to the place where Claude Code loads rules from. It never edits `CLAUDE.md`.

The file: `${CLAUDE_PLUGIN_ROOT}/rules/genesis-pace.md`

## 1. Say what it does

Read the file and describe it in three or four lines: whole tasks instead of
first steps, checks in proportion to the risk, one critic and then stop, agents
with one result each and a model and effort that fit.

## 2. Ask where, once

| Answer | Where the file goes |
|---|---|
| `global`: every project of this user | `~/.claude/rules/genesis-pace.md`, or `$CLAUDE_CONFIG_DIR/rules/` if that variable is set |
| `project`: only this one, shared with the team once committed | `.claude/rules/genesis-pace.md` in the project root |

If the user passed the answer as an argument, do not ask. `remove` skips to
step 5.

## 3. Write it

Copy the file as it is, creating the folder if it is missing.

If a file is already there and differs, it may hold the user's own edits. Show
the differences and ask: keep theirs, take the new one, or merge. Never
overwrite it silently.

## 4. Look for instructions that say the opposite

Two rules that contradict each other are worse than either. Read the user's and
the project's `CLAUDE.md` and the other files in both `rules` folders, and list
the lines that pull the other way, with file and line. Typical ones:

- tests first or full coverage for every change, whatever it is
- a review, a planner or a security check after every edit
- the full suite before every small commit
- "be concise at any cost", "sacrifice grammar"

Offer a change for each and edit nothing without a yes. If GENESIS runs in the
project, its gates stay as they are: they win over this file.

Finish by saying where the file is, that new sessions load it (`/memory` lists
it), and that deleting it switches everything off.

## 5. Remove

Delete `genesis-pace.md` from whichever of the two places has it, and nothing
else. If the user has edited it, say so first and ask.

---
name: note
description: Writes one entry into the project's memory - a decision, a landmine, an issue or a rule.
argument-hint: "[what to remember]"
disable-model-invocation: true
---

# Remember this: $ARGUMENTS

Without an argument, take what was just decided or what just cost time.

| It is | It goes to |
|---|---|
| a choice, yours or the user's | `docs/registry/DECISIONS.md` |
| a trap | a comment at the place where it bites; without such a place, `docs/registry/LANDMINES.md` |
| something broken or put off | `docs/registry/ISSUES.md`, under the next free number |
| a rule to follow from now on | `CLAUDE.md`, "Rules of this project" |

The form of an entry is in the rules (`.claude/rules/genesis.md`, "Memory"). If there is an entry on the same thing, change that one. Somebody who was not here has to be able to act on it: "the green line is weird" is useless, "the green line runs backwards; always go through `getNextStation()`, never count up the index" is an entry.

Answer with the entry as you wrote it.

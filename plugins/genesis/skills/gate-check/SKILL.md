---
name: gate-check
description: Checks what is about to be committed - only what the change touches; "full" runs the project's whole check once, before a push or at the end of a batch. Use before committing more than a small edit, or when the user asks to verify, audit or check the work.
argument-hint: "[full]"
allowed-tools: Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/genesis.py" *)
---

# Check before a commit $ARGUMENTS

What a script can see:

!`python3 "${CLAUDE_PLUGIN_ROOT}/scripts/genesis.py" check`

1. Only documents, texts or comments changed: read the diff once and go to step 5.
2. A check already passed and nothing has changed since: use that result.
3. Otherwise run, at the same time, only what covers the change: the type check of the part you touched, the linter on the touched files, the tests next to them or importing them.
4. `full`: the one command from `CLAUDE.md` that runs everything, once, in the background, and `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/genesis.py" check full`, which looks at the whole branch. It is for a push, for the last commit of a batch, and for a change to shared code, money, sign-in or data.
5. Then what a script cannot see. Is any document now untrue? Did you choose or learn something the next session would get wrong? Did a screen change that you have not looked at? Is there a secret or leftover debug output in the diff?

Answer in at most six lines: what ran, passed or failed with the first real error, what is missing, what you skipped and why. Red is red, whatever the other points say. If this change did not cause it, say so and leave it. Offer the fixes; make only those that belong to this change.

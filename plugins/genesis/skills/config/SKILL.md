---
name: config
description: Shows and changes what GENESIS checks by itself.
argument-hint: "[check] [on | warn | off]"
disable-model-invocation: true
---

# What GENESIS checks by itself

| Variable | Values | What it does |
|---|---|---|
| `GENESIS_RESUME` | `on`, `off` | at the start of a session: the last handoff, the next task, open issues |
| `GENESIS_G2` | `on`, `off` | the check before a commit, as a whole |
| `GENESIS_G1` | `on`, `warn`, `off` | part of it: a new folder that is not on the map |
| `GENESIS_G2_CONFIG` | `on`, `warn`, `off` | part of it: a test skipped or a rule switched off |
| `GENESIS_G3` | `on`, `warn`, `off` | part of it: a TODO without an issue |
| `GENESIS_G4` | `on`, `warn`, `off` | part of it: a document that names a file which is gone |
| `GENESIS_G7` | `on`, `block`, `off` | three commits in one session and no handoff: `on` tells the user once, `block` makes Claude write it |
| `GENESIS_OFF` | `1` | all of it off |

Everything is `on` unless set. `on` stops a commit once and says why; the same commit goes through the second time. `warn` only tells Claude.

1. Read the `env` block in `~/.claude/settings.json` and in the project's `.claude/settings.json`, which wins. Show the values that differ from `on` and where they are set.
2. The user named a change: make it. Otherwise ask one question: what should change, and for this project or everywhere.
3. Write only what differs from the default into `env`, as strings. To go back to the default, remove the key. Leave everything else in the file as it is.
4. Show the lines you wrote and the file. They apply from the next session.

If a check is switched off because it was wrong rather than unwanted, offer to report it: https://github.com/godshiba/genesis/issues

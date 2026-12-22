---
name: status
description: One screen - the date, the phase, the next task, the last handoff, open issues and what needs upkeep.
disable-model-invocation: true
allowed-tools: Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/genesis.py" *)
---

```!
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/genesis.py" status
```

Show this block to the user as it is, in a code block. Do not read or run anything else. Below it, at most two lines, and only if something needs them: a date that no longer fits what is left, a high issue, commits without a handoff.

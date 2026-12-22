---
name: setup
description: Sets up the usage sensor - the statusline it reads from, the limits for the 5-hour and 7-day windows, and what happens when one is reached. Use after installing or updating genesis-usage, when its warnings never come, or when the user wants to change them.
argument-hint: "[5-hour limit] [7-day limit]"
---

# Set the usage sensor up

Numbers in "$ARGUMENTS" are the limits: the first for the 5-hour window, the second for the week.

## 1. The feed

Claude Code gives the usage numbers to the statusline and to nothing else, only on a Pro or Max plan, and only after the first reply of a session. With an API key there are none: say so and stop.

Copy the script to a place that survives updates. The folder of the plugin changes with every version, so never write that path into the settings:

```bash
mkdir -p "${CLAUDE_PLUGIN_DATA}" && cp "${CLAUDE_PLUGIN_ROOT}/statusline/statusline.sh" "${CLAUDE_PLUGIN_DATA}/statusline.sh" && chmod +x "${CLAUDE_PLUGIN_DATA}/statusline.sh"
```

Then look at `statusLine` in `~/.claude/settings.json`:

- **None, or one from an older version of this plugin:** set it.

  ```json
  "statusLine": { "type": "command", "command": "'${CLAUDE_PLUGIN_DATA}/statusline.sh'" }
  ```
- **One of the user's own:** keep it. Put the feed in front of it, so that they see exactly what they saw before. `OLD` is their command:

  ```json
  "statusLine": { "type": "command", "command": "i=$(cat); printf %s \"$i\" | '${CLAUDE_PLUGIN_DATA}/statusline.sh' >/dev/null; printf %s \"$i\" | OLD" }
  ```

## 2. The settings

Show the values that apply now, from the `env` block of `~/.claude/settings.json`, and ask once what should change. Numbers in the argument are an answer already.

| Variable | Default | What it does |
|---|---|---|
| `GENESIS_USAGE_THRESHOLD` | `90` | the limit for the 5-hour window, in percent |
| `GENESIS_USAGE_WEEK_THRESHOLD` | `85` | the limit for the 7-day window |
| `GENESIS_USAGE_MODE` | `advise` | `advise` warns, `enforce` makes Claude write the handoff first (in a project with `docs/registry/`), `off` |
| `GENESIS_USAGE_MIDTURN` | `off` | `on` also looks between tool calls. For turns that run long |
| `GENESIS_USAGE_NOTIFY` | `off` | `on` adds a macOS notification |

Two more, for somebody who asks: `GENESIS_USAGE_GRACE_SECS` (`120`, silent when the reset is that near) and `GENESIS_USAGE_BRIDGE_MAX_AGE` (`900`, numbers older than this many seconds do not count).

Write what differs from the default into `env`, as strings, and leave the rest of the file alone. For one project only, use its `.claude/settings.json`.

## 3. Finish

Two lines: the limits and the mode that apply now, and "restart Claude Code" if the statusline or `GENESIS_USAGE_MIDTURN` changed.

---
name: brief
description: Turns a one-line request into a full brief - the finished result, who it is for, how it will be judged, how Claude checks itself, what stays untouched, where to stop - or cuts a big job into briefs for several agents. Use when a big request arrived in one line, before launching agents, or when the user asks to rewrite a prompt.
argument-hint: "[rough request]"
---

# Brief

The user writes one line and should not have to write more. The rest is your job.

**A big request came in one line.** Take the closest example from `${CLAUDE_SKILL_DIR}/examples.md`, fill the blanks from the project and the conversation, show the result in at most five lines (goal, done when, leave alone, stop) and start. A blank you cannot fill gets a sensible default, and you name it. Ask only what changes the outcome and cannot be found out.

**`/genesis-pace:brief <rough request>`, or "rewrite this prompt".** Return the rewritten request, ready to paste, and nothing else. Do not start the work.

**A big job for agents.** Cut it first: one agent, one result that can be opened, run or read by itself. What the others build on goes first and alone, independent pieces go side by side, each with its own files, and you join them. Then give each piece the lines below, plus its files, what is already decided or ruled out, and what to return. The last example shows a cut and one full brief.

## The form

```
Do: <the finished result, not the first step>
For whom and why: <who will see or use it, what they should understand or do>
Done when: <three to six things that can be checked by eye or by a command>
Check it yourself: <how: pictures at two widths, frames, a comparison with the reference, one test>
Limit: <a date or a number of rounds; what is deliberately left out this time>
Leave alone: <what stays as it is>
Stop: <after what to show me; what waits for my yes>
```

In a hurry one line is enough: "<what>, done when <sign>, leave <what> alone, stop at <point>". A picture, a link to an example or a number saves more rounds than any description.

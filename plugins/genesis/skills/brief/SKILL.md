---
name: brief
description: Turns a one-line request into a full brief, or cuts a big job into pieces for several agents, with a model, an effort and a brief for each. Use when a big request arrived in one line, before launching agents on a job with more than one piece, or when the user asks to rewrite a prompt.
argument-hint: "[rough request]"
---

# Brief

The user writes one line and should not have to write more. The rest is your job.

**A big request came in one line.** Take the closest example below, fill the blanks from the project and the conversation, show the result in at most five lines (goal, done when, leave alone, stop) and start. A blank you cannot fill gets a sensible default, and you name it. Ask only what changes the outcome and cannot be found out.

**`/genesis:brief <rough request>`, or "rewrite this prompt".** Return the rewritten request, ready to paste, and nothing else. Do not start the work.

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

## A job for several agents

How well agents work is decided before they start, so the thought goes into the cut. In a session at low or medium load `genesis:deep` first.

1. **Pieces.** One agent, one result that can be opened, run or read by itself: a screen, a component, an endpoint, an answer. A title that needs "and", "then" or "steps 6-13" is several jobs, and so is a piece that will change more than about 15 files by hand.
2. **Order.** First, alone: what the others build on, such as the data shape, the shared styles or one finished example. Then the independent pieces side by side, each with its own files. Then you join them, run the full checks once and look at the whole.
3. **Critics.** A job cut into pieces is still one finished thing: one critic for the joined result, none for the pieces. Only a piece where a mistake is costly may get a reviewer of its own.
4. **Show the cut** in a few lines (piece, who does it, what there will be to look at) and start.

The model follows the kind of work, the effort its difficulty and the price of a mistake. Set both whenever you launch an agent that has no settings of its own. One that has them keeps them, except for a piece from the last row: name the level there, it wins over the agent's own.

| The piece | Model | Effort |
|---|---|---|
| mechanical, and a mistake shows at a glance: find, list, count, rename, export, the same clear edit in many places | Sonnet | low, medium when there is a lot of it |
| has a clear brief: a feature, a page in an existing look, a text, an ordinary bug | Opus | medium |
| new or hard: a look or a motion from scratch, architecture, a bug that survived one try. Or a mistake is costly: money, sign-in, data, a migration | Opus | high |
| the last check before something that cannot be undone, a bug that survived two tries | Opus | xhigh |

`max` only when the user asks for it.

A brief holds everything the agent cannot know, because it has not read this conversation: the form above, plus its files and what it must not touch, what is already decided or ruled out, a rough time as an aim, and what to return. That includes the lines for `docs/registry/` if it learned or decided something: you write them down, not the agent. Point to files instead of retelling them. The last example shows a cut and one full brief.

The sizes are for planning, not limits. When an agent returns the rest of a job that turned out bigger, cut that again.

**When it comes back.** Something was missing from the brief: add it and send the same agent on. The reasoning failed: a fresh agent one level higher. Failed twice: do it yourself. Everything new goes to a fresh agent. An objection from another agent is an opinion, not an order: check it and decide.

## Requests, before and after

"Before" is how the request usually arrives, with the messages that follow it. "After" gathers all of them into one. Claude fills the brackets.

### 1. Make this page better
**Before:** "make this page better", then eight messages: the margins, the menu pushes the buttons, too much empty space, now the same for the other page.
**After:**
Do: bring [the pricing page] to a state worth showing, and apply the same rules to [the checkout].
For whom and why: somebody comparing plans on a phone, who should pick one without help.
Done when: equal elements have equal spacing; menus open over their neighbours without moving them; the main button is on the first screen at 1440 and 390 px; there is one idea people will remember.
Check it yourself: pictures at both widths, every menu opened, positions compared before and after; one critic, one pass of fixes.
Leave alone: prices, texts, the payment code.
Stop: show me the preview. I publish it.

### 2. Something jumps on the screen
**Before:** "it jerks when I open the menu", then "no, not when it closes", then "so what did you change?".
**After:**
Do: find out why [the menu jerks when it opens] and fix the cause everywhere the same code is used.
Done when: it grows once, evenly, to its final size; closing is the same in reverse; the neighbours stay in place.
Check it yourself: reproduce it first and keep the frames, then capture the same thing after the fix. Open it three times in a row and double-click fast.
Leave alone: sizes, colours, content.
Stop: show me the frames before and after. If it does not reproduce, say what you tried and ask me for a recording.

### 3. A new animation
**Before:** "make the card turn into the banner", then "too jerky", "smoother", "the picture gets huge", "look at the first frames".
**After:**
Do: [the card flows into the banner, and its buttons go with it].
Done when: one movement is visible; every part heads for its place from the first frame; nothing stretches; the first and last frames show no flash of the old state; it is clean on a fast repeat and in reverse; with motion switched off the final state is there at once.
Check it yourself: frames there and back, three runs in a row. The critic looks at the frames, not at the code.
Leave alone: how both screens look at rest.

### 4. Match this design
**Before:** a description of the design in words.
**After:**
Do: make [the screen] match [the attached picture]. Whatever is not in the picture stays as it is.
Done when: laid over the picture at the same width, positions differ by no more than 2 px and colours are the same.
Check it yourself: put both side by side. Tell me what in the picture contradicts itself or cannot be built as drawn.

### 5. It is slow
**Before:** "make it faster".
**After:**
Do: [converting long documents] is slow. Find out why: measure first, then fix the biggest cause.
Done when: a change stays only if it is clearly faster and every test still passes.
Check it yourself: the same measurement before and after, and show me both times.
Leave alone: what the function returns.

### 6. A post or an announcement
**Before:** "write a post about the release", then "too enthusiastic", "we don't have that feature", "shorter".
**After:**
Do: one post about [the release], ready to publish, plus a shorter variant.
For whom and why: people who have never heard of the project; after the first line they should know what it is.
Done when: one idea; every fact is true today; no promises; it sounds like my earlier posts [links].
Check it yourself: every number and feature against the project; the critic reads it once, as a stranger.
Stop: I publish it.

### 7. A feature
**Before:** "add search".
**After:**
Do: search in [the catalogue], from typing to opening a result.
For whom and why: somebody who knows the name roughly and wants to get there in ten seconds.
Done when: it finds a name with a typo; an empty result says what to do next; it works from the keyboard and on a phone; the old filters still work.
Check it yourself: walk the whole path once; a test for the matching, none for the look.
Limit: no history, no suggestions this time.
Stop: show me the working path.

### 8. "Get it to 9 out of 10"
**Before:** exactly that, then a third round of critics, and nothing is published.
**After:**
Do: bring [the page] to a state worth showing.
Done when: [three to five things a visitor would notice: within five seconds it is clear what this is; the main action works; nothing is cut off on a phone; the motion is smooth].
Limit: one critic, no marks. Fix what it proved and finish.
Stop: the preview, and one line about what is still weak.

### 9. A big job for agents
**Before:** "build the booking flow with agents". One agent gets all of it and comes back hours later.
**After:**
Do: [the booking flow], complete, with agents.
Done when: [what must be true of the whole].
Stop: show me the cut and start; the next stop is after [the first screen].

**The cut, shown before anything is launched:**

| Piece | Who | What there will be to look at |
|---|---|---|
| 1. Base: colours, type, the shape of a booking, one finished screen | Opus, high | the first screen, desktop and phone |
| 2a. The other screens, after the first one | Opus, medium | every state on one sheet |
| 2b. Holding a slot and paying | Opus, high | the path on test payments, the tests |
| 2c. Texts in four languages | Opus, medium | four files with the same keys |
| 2d. The old booking links replaced on every page | Sonnet, low | a search that finds none left |
| 3. Joining, and a look at the whole | Claude itself | the path from start to finish |

Piece 1 goes alone. 2a to 2d go side by side, because each has its own files.

**The brief for one agent, piece 2b:**
Do: a person picks a time, the slot is held for ten minutes, they pay, and they get a confirmation.
For whom and why: somebody on a phone with a bad connection; they must never pay twice or lose a paid slot.
Already decided: [the shape of a booking, link to the file]. Already ruled out: [what was tried and why not].
Your files: `src/booking/`. Leave alone: `src/screens/`, the shared styles.
Done when: two people cannot get the same slot; a repeated press does not charge twice; an expired hold says so and offers the next time.
Check it yourself: tests for the slot and the payment, one walk through the whole path on test payments.
Time: about 45 minutes, as an aim. If there turns out to be more, finish what you started, commit it and return the rest as a list.
Return: what is done, how it is proved (the command and its output, pictures), the paths, what is still weak.

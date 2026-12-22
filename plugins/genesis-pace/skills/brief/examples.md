# Requests, before and after

"Before" is how the request usually arrives, with the messages that follow it. "After" gathers all of them into one. Claude fills the brackets.

## 1. Make this page better
**Before:** "make this page better", then eight messages: the margins, the menu pushes the buttons, too much empty space, now the same for the other page.
**After:**
Do: bring [the pricing page] to a state worth showing, and apply the same rules to [the checkout].
For whom and why: somebody comparing plans on a phone, who should pick one without help.
Done when: equal elements have equal spacing; menus open over their neighbours without moving them; the main button is on the first screen at 1440 and 390 px; there is one idea people will remember.
Check it yourself: pictures at both widths, every menu opened, positions compared before and after; one critic, one pass of fixes.
Leave alone: prices, texts, the payment code.
Stop: show me the preview. I publish it.

## 2. Something jumps on the screen
**Before:** "it jerks when I open the menu", then "no, not when it closes", then "so what did you change?".
**After:**
Do: find out why [the menu jerks when it opens] and fix the cause everywhere the same code is used.
Done when: it grows once, evenly, to its final size; closing is the same in reverse; the neighbours stay in place.
Check it yourself: reproduce it first and keep the frames, then capture the same thing after the fix. Open it three times in a row and double-click fast.
Leave alone: sizes, colours, content.
Stop: show me the frames before and after. If it does not reproduce, say what you tried and ask me for a recording.

## 3. A new animation
**Before:** "make the card turn into the banner", then "too jerky", "smoother", "the picture gets huge", "look at the first frames".
**After:**
Do: [the card flows into the banner, and its buttons go with it].
Done when: one movement is visible; every part heads for its place from the first frame; nothing stretches; the first and last frames show no flash of the old state; it is clean on a fast repeat and in reverse; with motion switched off the final state is there at once.
Check it yourself: frames there and back, three runs in a row. The critic looks at the frames, not at the code.
Leave alone: how both screens look at rest.

## 4. Match this design
**Before:** a description of the design in words.
**After:**
Do: make [the screen] match [the attached picture]. Whatever is not in the picture stays as it is.
Done when: laid over the picture at the same width, positions differ by no more than 2 px and colours are the same.
Check it yourself: put both side by side. Tell me what in the picture contradicts itself or cannot be built as drawn.

## 5. It is slow
**Before:** "make it faster".
**After:**
Do: [converting long documents] is slow. Find out why: measure first, then fix the biggest cause.
Done when: a change stays only if it is clearly faster and every test still passes.
Check it yourself: the same measurement before and after, and show me both times.
Leave alone: what the function returns.

## 6. A post or an announcement
**Before:** "write a post about the release", then "too enthusiastic", "we don't have that feature", "shorter".
**After:**
Do: one post about [the release], ready to publish, plus a shorter variant.
For whom and why: people who have never heard of the project; after the first line they should know what it is.
Done when: one idea; every fact is true today; no promises; it sounds like my earlier posts [links].
Check it yourself: every number and feature against the project; the critic reads it once, as a stranger.
Stop: I publish it.

## 7. A feature
**Before:** "add search".
**After:**
Do: search in [the catalogue], from typing to opening a result.
For whom and why: somebody who knows the name roughly and wants to get there in ten seconds.
Done when: it finds a name with a typo; an empty result says what to do next; it works from the keyboard and on a phone; the old filters still work.
Check it yourself: walk the whole path once; a test for the matching, none for the look.
Limit: no history, no suggestions this time.
Stop: show me the working path.

## 8. "Get it to 9 out of 10"
**Before:** exactly that, then a third round of critics, and nothing is published.
**After:**
Do: bring [the page] to a state worth showing.
Done when: [three to five things a visitor would notice: within five seconds it is clear what this is; the main action works; nothing is cut off on a phone; the motion is smooth].
Limit: one critic, no marks. Fix what it proved and finish.
Stop: the preview, and one line about what is still weak.

## 9. A big job for agents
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

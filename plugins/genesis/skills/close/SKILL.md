---
name: close
description: Ends a working session so that the next one can start cold - the handoff, nothing half-committed, fixed issues removed. "now" when a usage limit is about to cut the session off, "phase" also prunes the project's memory. Use when the user stops for the day or asks to wrap up or close the session.
argument-hint: "[now | phase]"
---

# Close the session

1. **The tree.** Commit what is finished, if this project commits without asking. Leave what is not finished where it is and name it in the handoff. Do not repeat checks that have passed; a red one goes into the handoff as it is.
2. **The handoff**, on top of `docs/registry/SESSION_LOG.md`, eight lines at most:

   ```
   ## 2027-01-08 - The calculator counts, the texts are missing
   **Next:** put the three texts from texts/en.json under the form in index.html (ROADMAP, phase 2).
   Changed: page.js (new), index.html, style.css.
   State: branch calculator, last commit 3e7beb8, 32 tests green, style.css not committed.
   Look at first: the result line at 390 px, it was cut off once.
   ```

   One entry per session: if this one has an entry, rewrite it. Remove everything after the fifth.
3. **The memory.** Done tasks are ticked, fixed issues go, and what was decided or learned in this conversation and stands in no file yet gets its entry.
4. **Three lines to the user:** done, state, next.

**`now`:** a limit is close. Only step 2, from memory, without running or reading anything. Then stop.

**`phase`:** steps 1 to 4, then make the memory readable again, as one commit that one revert can undo:
- Keep what would change what somebody does tomorrow. Replaced decisions, traps that are gone, finished phases and whatever a comment or a test in the code already tells go; git keeps them. Shorten the rest to the form in the rules.
- Read the issues nobody has touched for a month to the user in one list, with your advice: do, drop or keep.
- A trap that caught you twice becomes a rule in `CLAUDE.md` or a test. A rule that only got in the way: say so, and propose what to do with it.
- Say what became of the sizes, and ask what people said about what they saw. The next phase depends on that, not on the old plan.

Without `docs/registry/`, sum up the work in the same three lines and mention `/genesis:init`.

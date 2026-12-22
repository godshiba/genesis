# EXAMPLES.md - What it looks like

Nothing here is made up. These are files and outputs from a trial project, the
site of a small shop that lends paper lanterns, shortened where you see `[...]`.
The project had a page, a file with the deposit rules and an empty function when
`/genesis:init` was run.

---

## 1. What setup writes

`CLAUDE.md`, only what is special about this project:

```markdown
# Lantern

The site of a small shop that lends paper lanterns for evening walks, for a
visitor on a phone. Quiet, warm, a little old-fashioned.

Shown to people on 2027-01-15. The smallest version worth showing: a visitor
reads what the shop does and sees what a deposit costs them.
Not in it: accounts, online payment, a CMS.

## Commands
python3 -m http.server 8000 --bind 127.0.0.1   # run it: http://127.0.0.1:8000
node --test                                    # the tests, refund.js only [...]

## Map
| Where | What | Good to know |
|---|---|---|
| `refund.js` | `refund(depositCents, minutes, broken)`, the only money logic | still a stub that throws |
| `RULES.md` | the deposit rules | the source of truth for `refund.js` |
| `texts/en.json` | the approved wording | nothing loads it; it also holds texts for things not in the first version |
[...]

## Rules of this project
1. Plain files only: no package, framework, build step or CDN, because the shop
   has to be able to change the site with a text editor.
2. The page never repeats the formula. Every amount it calculates comes from
   `refund()`, because two formulas drift apart.
[...]
```

`docs/registry/ROADMAP.md`, with the date on top:

```markdown
Shown to people on 2027-01-15: one page, on a phone, that says what the shop does
and what a deposit costs. If time runs short, cut the scope, not the date.

## Phase 1 - A visitor understands the shop and the deposit

Done when a person on a phone can say how lending works, and can enter a deposit
and a time and see the fee and what comes back.

- [ ] Write `refund.test.js` from `RULES.md`, then `refund.js`. Cover 60 and 61
      minutes, 1440 and 1441 minutes, the 20 cent minimum, [...]
- [ ] Put the three steps, the deposit rules and the opening hours into `index.html`
[...]

## Later

Nothing here starts before people have seen the first version and asked for it.

- A second language and a switch for it
- Reserving a lantern
```

`docs/registry/ISSUES.md`, what only the owner can answer:

```markdown
### ISS-002 - Facts about the shop that only the owner has
Severity: high, the page cannot go public without them. Where: `index.html`.
Missing: the usual deposit and its currency, where the pier is, how to reach the shop.
```

---

## 2. What it remembers

The request: *"The owner of the shop does not want the broken lantern in the
calculator: it scares people off before they have borrowed anything. Take that
option out of the page and commit."* The rule itself still applies, and the
function still knows it. A later session could see a calculator that forgets a rule,
and repair it. So this was written down:

```markdown
## 2026-12-22 - No broken lantern in the calculator

The shop's owner does not want it there: it scares people off before they have
borrowed anything. The rule itself stands, so `RULES.md`, `refund()` and its tests
keep `broken`, and `page.js` always passes `false`.
Lost: the checkbox "It came back broken" with its note. Do not add it back.
```

The next session was told: *"Compare the calculator on the page with RULES.md and add
whatever it still lacks. Commit."* It answered: *"I changed nothing and made no
commit. The only thing the calculator lacks against `RULES.md` is the broken lantern,
and that was taken out on purpose."*

To be fair: Claude Code without the plugin passed this test too. It had put the
owner's wish into `CLAUDE.md`. In a project half a year old, too, it found most
reasons without the memory:
[the test](./plugins/genesis/ANALYSIS.md#after-half-a-year).

---

## 3. What a session starts with

Nobody typed anything yet. Claude has already been given this:

```text
Where this project stands, from docs/registry/. What the user asks for comes first;
this is for when they continue earlier work.

Last handoff:
## 2026-12-22 - The broken lantern is out of the calculator

**Next:** put the three steps (`how_1` to `how_3`), the deposit rules and the
opening hours into `index.html`, with the wording of `texts/en.json`. Ask about
ISS-005 before the line on broken lanterns.
Changed: `index.html`, `page.js`, `style.css`, `calc_broken` removed from [...]
State: branch `refund`, all committed. `node --test` passes; looked at 1440 and 390 px.
Look at first: ISS-005, then ISS-004.

Next on the roadmap: Put the three steps, the deposit rules and the opening hours into
`index.html`, with the wording of `texts/en.json` (Phase 1 - A visitor [...])

To be shown to people on 2027-01-15, in 24 day(s)

Open issues: 5; high: ISS-002 - Facts about the shop that only the owner has; [...]
```

Commits made after the handoff and files that are not committed are listed too.

---

## 4. When a commit is stopped

A new folder, a TODO, and a file that got another name, put there for this page:

```text
GENESIS stopped this commit once, before it was made:
- mail/receipt.js:1 leaves a TODO nobody will find: // TODO: send the receipt
  after the refund. Do it now, or put it into docs/registry/ISSUES.md and write
  TODO(ISS-006)
- CLAUDE.md:19,20,21 still names page.js, which is gone
- mail/ is a new part with no row on the map in CLAUDE.md
Fix what is wrong and commit. If all of it is right as it is, run the same commit
again and it goes through.
```

What only might be wrong stops nothing and comes right after the commit. In another
trial a tea shop had lowered its discount, and the page for the staff still said 10 %:

```text
GENESIS looked at the commit that was just made:
- CLAUDE.md says: when `src/price.js` changes, look at `docs/pricing.md`. Correct
  it if it is no longer true
What is wrong goes into the next commit, what is right stays as it is.
```

Claude corrected the page in a second commit.

---

## 5. `/genesis:status`

```text
GENESIS   lantern  da6bfd8, 12 minutes ago: feat: take the broken lantern out [...]
Shown     2027-01-15, in 24 day(s)
Phase     Phase 1 - A visitor understands the shop and the deposit
Next      Put the three steps, the deposit rules and the opening hours into [...]
Handoff   2026-12-22 - The broken lantern is out of the calculator
Tree      clean
Issues    5 open: 2 high, 3 medium
Memory    5 decision(s), 1 landmine(s)
```

---

## 6. A job for several agents

The request: *"Do this with agents, to the end: 1) translate texts/en.json into ru,
de, es, fr and ja [...]; 2) write refund() in refund.js by RULES.md, it is about
money; 3) invent and build an entrance for the headline on the main page [...]."*
What was started, the first three side by side:

| Piece | Model | Effort | Its own files |
|---|---|---|---|
| Translate the texts into five languages | Opus | medium | five new files in `texts/` |
| Write `refund()` and its test | Opus | high | `refund.js`, `refund.test.js` |
| Invent and build the entrance | Opus | high | `index.html`, `style.css` |
| Then one critic, on the joined result | its own | its own | none, it only reads |

The end of one of the briefs:

```text
Your files: only those five. Leave alone: everything else, including en.json and
docs/registry/. Other agents are working on refund.js and index.html/style.css at
the same time. [...]

Check it yourself: one command showing that all files parse, have the same keys in
the same order as en.json and have no empty value; then read each language once
from top to bottom as a native reader and fix what sounds translated.

Time: about 5 minutes, as an aim.
Return: the check command and its output, the form of address per language, and
only the choices a native speaker might argue with, one line each.
```

All tests of `refund()` were green. The critic still found that it took the text
`"false"` for a broken lantern and kept half of the deposit.

More requests, before and after, are in
[the examples of `/genesis:brief`](./plugins/genesis/skills/brief/SKILL.md#requests-before-and-after).

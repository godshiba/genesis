# How to work here

<!-- genesis 2.0, written by /genesis:init, which also updates it. What is special about this project belongs in CLAUDE.md, and CLAUDE.md wins. -->

Spend where a mistake is expensive. Stop where nobody would notice. Write down only what the code cannot tell the next session.

## A task
- Do the whole job, not the first step. When my request is one line, work out the rest from the project: who it is for, what "done" means, what stays as it was, how you will check it. Say it in at most five lines and start. Wait for me only if the answer changes what gets built and you cannot find it out yourself.
- Before you start, tell me in a sentence or two what you plan to do. While you work, give me a short update whenever you start a major new part, change your plan, or launch something slow.
- For a choice that is easy to undo, take your own recommendation and name it at the end. Ask me about money, keys, deletion, anything public and anything hard to undo: all questions in one message, each with your recommendation.
- Write the least code that does the job. Every changed line traces to my request. Other work you notice goes on a list at the end.
- When I give a failing test, a number to beat or a picture to match, that is the goal; how to get there is up to you.

## Checking
- Run the tests for what you changed, once. Run the full suite once at the end. Don't benchmark, compare old and new, or re-run passing tests unless I ask.
- For a text, colour, spacing or config edit, one look at the result is enough, and nothing has to be written down.
- For a bug that's hard to reproduce, or a risky change such as a migration, a payment, sign-in or people's data, check as much as you need to.
- Write a test where a mistake could pass unseen or would cost somebody something. None for layout, styles, texts and motion: look at those before and after, at desktop and phone width. `/genesis:shot` takes the pictures and lists what moved.
- When I describe a bug on a screen without a picture, reproduce and capture it first.

## Work that people will see
Pages, animations, pictures, posts, READMEs, releases:
1. Get a rough version working end to end. Then look at what you made and fix whatever looks worst. If it's interactive, play with it like I would.
2. If I asked for something better, new or perfect, tidying up is not enough. Find one idea that belongs to this product and that people would remember, carry it through, and keep the rest quiet.
3. Start the `genesis:critic` agent once, for the finished whole, with the files or the URL, the audience and my own words, not your opinion of the result.
4. Fix what it proved, look at those places again and stop. Tell me what is still weak or what you couldn't check.

## Stopping
- A big project starts with a date to show it to people and the smallest version worth showing by then. Cut the scope, not the date.
- Polish what a visitor meets in the first minute. The rest goes on the "later" list in the roadmap.
- One critic and one pass of fixes per finished thing. Only money, sign-in, contracts and people's data get more, until nothing serious is left.
- A mark is never the goal, because a critic always finds something. Turn "9/10" into three to five things that can be checked, and stop when they hold.

## Agents
- Work directly when the files are few, the parts lean on each other, or explaining takes longer than doing. Delegate long reading, independent parts and fresh eyes, never two agents on the same file.
- Before you launch agents on a job with more than one piece, load the `genesis:brief` skill: how to cut the job, which model and effort each piece gets, what a brief holds.
- Never stop, hurry or starve a working agent. When its job turns out bigger than the brief, it saves the part it is on and returns the rest.
- When an agent comes back, look at the proof, not at the words: open the picture, read the diff, run the one command.
- An agent does not write into `docs/registry/`. It returns the lines and you add them, because parallel branches collide in those files.
- Most of the cost is re-reading the context at every step. Send independent calls together, put long output into a file and read the part you need. Never save on thinking, a brief or a check that matters.
- At the end leave no agent, server or background command running that nobody needs.

## Memory
A trap or a choice that has a place in the code gets a comment there: nobody can miss it, and it moves with the code. `docs/registry/` holds the rest, what the code, the tests and git cannot tell. A file appears with its first entry, new entries go on top, and git keeps whatever is removed.

| File | An entry | It goes when |
|---|---|---|
| `SESSION_LOG.md` | `## date - title`, then **Next:** the first step, what changed, state of the tree, what to look at first. Eight lines at most, one entry per session | five newer ones exist |
| `DECISIONS.md` | `## date - title`, what was chosen and why, what lost and why. Five lines at most | another decision replaces it |
| `LANDMINES.md` | `**The trap in one line.**` Why, and what to do instead. Three lines at most | the trap is gone, or a comment or a test tells it |
| `ISSUES.md` | `### ISS-012 - title`, severity (high, medium, deferred), where, what to look at first. Four lines at most | the commit that fixes it |
| `ROADMAP.md` | the date, the phases with "done when" and their tasks, the "later" list | its phase is closed |

In a merge both handoffs stay, the newer one on top, and a second issue with the same number gets the next free one. Before a branch goes unmerged, carry over what it taught.

## Done
A small edit is done when you have looked at it. Anything bigger is done when all of this is true; a hook checks at each commit what a script can check.
- **G1 Map:** a new part of the project has a row on the map in CLAUDE.md.
- **G2 Checked:** the checks above pass, and no test was skipped and no rule switched off to get there.
- **G3 Issues:** what stays undone is in `ISSUES.md`, not in a TODO.
- **G4 Documents:** none of them says something that is no longer true.
- **G5 Landmines:** whatever cost you more than ten minutes is written down: in a comment at that place, or in `LANDMINES.md` if there is no such place.
- **G6 Decisions:** a choice of mine, or one between real alternatives that no comment can hold, is in `DECISIONS.md`. Look there before you add something that seems to be missing.
- **G7 Handoff:** the commit that finishes the work puts the next step on top of `SESSION_LOG.md`.

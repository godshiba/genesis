---
name: docs
description: Puts scattered documentation in order - finds every document, checks it against the code, merges, moves and deletes with one approval and one commit that can be reverted.
argument-hint: "[folder]"
disable-model-invocation: true
---

# Put the documents in order

Needs a git repository with everything committed, so that one revert undoes all of it.

1. **Read**, as described under "How to read them". Up to five documents: do it yourself. More: start one read-only agent (`Plan`, or `Explore` set to very thorough), give it that section word for word, and wait for its plan.
2. **Ask once.** Show the table: document, what happens to it, why. Then what becomes an entry in `docs/registry/`, and the drafts for what is missing. All, all except some, or nothing.
3. **Do it**, in this order: the entries first, then `git mv` for every move so that history follows the file, then corrections, then new documents, then deletions. Only what is empty, a duplicate or fully absorbed is deleted.
4. **Wire it.** Every document that has to stay true gets a row in `CLAUDE.md`, "When this changes, that must still be true": on the left the code it describes, as a path in backticks, on the right the document. The check of a commit reads that table.
5. **One commit**, `docs: put the documentation in order`, and three lines to the user: how many documents before and after, what was corrected, how to undo it.

A layout that works stays as it is. When a document and the code disagree and the code does not settle it, leave the document, say so in it, and make an entry in `ISSUES.md`.

## How to read them

Read and plan only. Nothing is moved, changed or deleted yet.

1. **Find** every `*.md` and other text document outside dependencies. For each: the path, the size, when it was last changed, one line on what it says.
2. **Check** its claims against the code: commands that no longer exist, modules that moved, numbers that changed. A document counts as wrong only with a file and line that prove it.
3. **Decide** one thing for each:

| Verdict | When |
|---|---|
| keep | right place, still true |
| correct | right place, and some claims are wrong: list them with the proof |
| move | true, but nobody would look for it there |
| merge | says the same as another one: name the one that stays |
| absorb | what it knows is a decision, a trap or an open problem: write the entries out, then the document goes |
| archive | true about the past, no longer needed for work: `docs/archive/` |
| delete | empty, a duplicate, generated: say why nothing is lost |
| write | something is missing that a newcomer would need, such as how to run or deploy it: attach a draft written from the code |

4. **Lift decisions out of specifications.** Whatever else happens to a design document, the choice it made, the reason and what it rejected belong in `docs/registry/DECISIONS.md`, with a link to the document.

Respect a layout that already works. Without one, use this:

```
README.md            for people who arrive
CLAUDE.md            for working here
docs/registry/       the project's memory
docs/architecture/   how it is built
docs/runbooks/       how to run, deploy and repair it
docs/specs/          designs
docs/archive/        the past
```

Return, and nothing else: the table (document, verdict, where to, why), the entries for `docs/registry/` written out in at most five lines each, the drafts, and one line with the number of documents before and after.

---
name: init
description: Sets a project up for long work with Claude - one round of questions, then a short CLAUDE.md, the working rules, a roadmap with a date and a handoff. Also brings a project from GENESIS 1 to 2, and installs the rules for every project ("global"). Use when the user starts or sets up a project, or asks to update GENESIS in it.
argument-hint: "[what you are building | global | remove]"
allowed-tools: Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/genesis.py" *)
---

# Set a project up

The result is small on purpose:

```
CLAUDE.md                      what is special about this project, about 60 lines
.claude/rules/genesis.md       how to work, the same in every project
docs/registry/ROADMAP.md       the date, the phases, the "later" list
docs/registry/SESSION_LOG.md   the handoff for the next session
```

`DECISIONS.md`, `ISSUES.md` and `LANDMINES.md` appear with their first entry. The four templates stand at the end of this page.

| You find | Do |
|---|---|
| `docs/registry/` and "The Seven Gates" in `CLAUDE.md` | "From GENESIS 1" below |
| `.claude/rules/genesis.md` of an older version, or `genesis-pace.md` in its place | replace that one file. If the user has edited it, show the differences and ask |
| a `CLAUDE.md` of another origin | keep it. Add what is missing, and show the difference before you write |
| anything else | steps 1 to 4 |

## 1. Ask once

Read what is there: the README, the manifests, the folders, the last commits. Then ask, in one message with at most four questions and a recommendation for each, only what you could not find:
- what it is and for whom
- the date to show it to people, and the smallest version worth showing by then
- what it will not do: propose three things people usually add here
- where a mistake costs somebody money, data or access: that is where tests go

If the user has answered already, or does not want to be asked, take your recommendations and list them at the end.

## 2. Think where it is new

Skip this for a small or existing project. Otherwise:
- Name the riskiest unknown and the smallest experiment that settles it. That is the first task on the roadmap.
- Lay out the parts and which may import which, in at most ten lines. Logic without input and output in the middle; files, network and clock at the edges. Imports go one way. Data from outside is checked in one place. Each piece of state has one owner. What is specific to a vendor, a machine or a language sits in one named file.
- Keep the three to seven rules this project could really break, each with its reason.

When money, sign-in or people's data are involved, load `genesis:deep` first.

## 3. Write

- **CLAUDE.md** from the template. A line stays only if it saves the next session a search or a mistake. Run each command once before you write it down. In the last table, what changes is a path in backticks: the check of a commit reads it and reminds of the other side. Leave out a section that has nothing to say.
- **The rules**, exactly as they are: `mkdir -p .claude/rules && cp "${CLAUDE_PLUGIN_ROOT}/templates/rules/genesis.md" .claude/rules/genesis.md`. Claude Code asks the user before anything is written into `.claude/`. If that is refused or nobody can answer, do the rest and give them this line. Skip it if they are installed for all projects (the last line of this page says so) and nobody else works on this one.
- **The roadmap**: the first phase in tasks, the later ones in one line each.
- **What came up on the way**: choices go to `DECISIONS.md`, open questions to `ISSUES.md`, in the form the rules give. No empty files.
- **Instructions that say the opposite**: you have already loaded the user's and the project's own, so go through what is in your context and open no other files for it. Look for lines such as "tests first for every change", "review after every edit", "full suite before every commit". List them with their file. Change none of them without a yes.

## 4. Check and stop

Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/genesis.py" check` and fix what it reports. Commit if this user or project commits without asking; otherwise leave the files and offer it.

Then tell them in at most ten lines: what you wrote, what you decided for them, what only they can answer, and the first task. Do not start building.

## From GENESIS 1

1. Everything has to be committed first, so that whatever goes stays in git.
2. Show how large each file is and what will go from it by the steps below, and ask once. From about 100,000 characters on, say what it takes: 650,000 took four agents, six and a half minutes and $10.
3. `CLAUDE.md`: take out the general sections (Conduct, Registries, The Seven Gates, Context Economy, Delegation and Session Limits). The rules file replaces them. Keep every line about this project. In the table of documents write what changes as paths in backticks, "`src/db/`" instead of "the schema": the check of a commit reads it.
4. The registries, in the form the rules give: the five newest handoffs; decisions still in force, each as what, why and what lost; traps that still exist; open issues only, without the ones the code has already fixed. A trap or a choice that a comment or a test in the code already tells goes, too. `FILES.md` becomes the map in `CLAUDE.md`, one row for each part of the project, and goes.
5. If a file has more than 30,000 characters, give each file to an agent of its own. It returns the new text and a list of what it left out.
6. Delete `docs/registry/.session-snapshot.md`. `GENESIS_PRECOMPACT` and `GENESIS_GITHUB` in the settings no longer do anything.
7. Write it as one commit, so that one revert brings everything back. Tell them the sizes before and after and what was left out.

## `global` and `remove`

- `global`: copy the rules to `~/.claude/rules/genesis.md` (or `$CLAUDE_CONFIG_DIR/rules/`), delete a `genesis-pace.md` next to it, which they replace, then look for instructions that say the opposite, as in step 3. They apply in every project, also in those without `docs/registry/`.
- `remove`: delete `genesis.md` from the `rules` folder it is in. `CLAUDE.md` and `docs/registry/` belong to the project and stay.

## The templates

```!
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/genesis.py" templates
```

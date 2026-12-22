#!/usr/bin/env python3
"""GENESIS: the one script behind the hooks and the commands.

  load      SessionStart hook: the handoff, what happened since, the next task
  commit    PreToolUse hook on `git commit`: stops it once when a script can see something missing
  committed PostToolUse hook on the same: what nobody could see before, and the documents that belong to the change
  stop      Stop hook: tells the user that a session left no handoff
  check     the same checks for /genesis:gate-check
  status    one screen for /genesis:status
  templates what /genesis:init writes from: Claude may not read files outside the project without asking

The hooks are silent outside a project with docs/registry/ and on any error.
"""
import datetime
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import time
from fnmatch import fnmatch

REG = "docs/registry"
LOG = REG + "/SESSION_LOG.md"
PLUGIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RULES = ".claude/rules/genesis.md"
READABLE = 40000  # characters: more than this nobody reads in one go. Pruned after half a year: 28000

PROSE = (".md", ".mdx", ".txt", ".rst", ".json", ".lock", ".svg", ".csv")
TODO = re.compile(r"(?:#|//|/\*|\*|<!--|--|;|%)[\s@\[(]*(?:TODO|FIXME|HACK|XXX)\b")
SKIPPED = re.compile(  # without a condition: skip(isMobile, "why") is fine
    r"\b(?:it|test|describe|context|suite)\.(?:only\b|skip(?:\.|\(\s*(?:[\"'`)]|true\b)))"
    r"|\bx(?:it|describe|test)\("
    r"|@pytest\.mark\.skip\b|@unittest\.skip\b|^\s*t\.Skip\(|#\[ignore\]"
    r"|eslint-disable(?!.*--)|@ts-ignore|@ts-nocheck|#\s*noqa\b(?!:)|#\s*type:\s*ignore(?!\[)")
QUALITY = re.compile(
    r"^(\.?eslint|biome\.json|jest\.config|vitest\.config|playwright\.config|karma\.conf"
    r"|pytest\.ini|ruff\.toml|\.golangci|\.rubocop|\.swiftlint|codecov|\.?coveragerc)")
WEAKER = re.compile(r"[\"']off[\"']|\b(exclude|ignore\w*|skip\w*|threshold\w*)\b", re.I)
PLAIN = {"test", "tests", "__tests__", "spec", "e2e", "assets", "public", "static", "images", "fonts", "icons"}


# ---------------------------------------------------------------- the project

def git(root, *args):
    try:
        r = subprocess.run(["git", "--no-optional-locks", "-C", root, "-c", "core.quotePath=false",
                            "-c", "log.showSignature=false", *args],
                           capture_output=True, text=True, errors="replace", timeout=8)
        return r.stdout.rstrip("\n") if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def find_root(*starts):
    """The nearest folder upwards with docs/registry/: Claude may have changed into a subfolder."""
    for start in starts:
        d = os.path.realpath(start) if start else ""
        while d and d != os.path.dirname(d):
            if os.path.isdir(os.path.join(d, REG)):
                return d
            d = os.path.dirname(d)
    return None


def read(root, path):
    try:
        with open(os.path.join(root, path), encoding="utf-8", errors="replace") as f:
            return f.read()
    except OSError:
        return ""


def gate(name):
    return os.environ.get("GENESIS_" + name, "on").strip().lower()


def entries(text, mark):
    """Real entries only: the examples in a fresh file are not entries."""
    text = re.sub(r"<!--.*?-->|^```.*?^```", "", text, flags=re.S | re.M)
    found = [e.strip() for e in re.split(r"(?m)^(?=%s)" % mark, text)[1:]]
    return [e for e in found if not re.search(r"YYYY-|\{\{", e.split("\n")[0])]


def open_issues(root):
    return entries(re.split(r"(?m)^## Resolved", read(root, REG + "/ISSUES.md"))[0], r"### ISS-\d")


def next_task(root):
    phase = ""
    for line in read(root, REG + "/ROADMAP.md").split("\n"):
        if re.match(r"##+ .*\bphase\b", line, re.I):
            phase = line.lstrip("# ").strip()
        m = re.match(r"\s*- \[ \] (.+)", line)
        if m and not re.search(r"\] <[^>]+>$|\{\{", line):
            return m.group(1).strip(), phase
    return "", ""


def show_date(root):
    for path in (REG + "/ROADMAP.md", "CLAUDE.md"):
        m = re.search(r"(?i)\bshown?\b[^\n]{0,60}?(\d{4})-(\d\d)-(\d\d)", read(root, path))
        if m:
            try:
                day = datetime.date(*map(int, m.groups()))
                return day, (day - datetime.date.today()).days
            except ValueError:
                pass
    return None, None


def clip(text, size):
    """Keep both ends: the next step is often the last line of an entry."""
    if len(text) <= size:
        return text
    return text[:size * 2 // 3].rstrip() + "\n[...]\n" + text[-size // 3:].lstrip()


def since_handoff(root):
    """Commits after the last one that touched the handoff, and what is not committed."""
    dirty = [l[3:] for l in git(root, "status", "--porcelain", "-uall", "--", ".").split("\n") if l]
    last = git(root, "log", "-1", "--format=%H", "--", LOG)
    commits = git(root, "log", "--format=%h %s", last + "..HEAD", "--", ".").split("\n") if last else []
    return [c for c in commits if c], dirty


def paths_named(root):
    """Paths in backticks in the files that describe the project."""
    named = {}
    for doc in ("CLAUDE.md", REG + "/FILES.md"):
        for p in re.findall(r"`([\w@.()\[\]-]+(?:/[\w@.()\[\]-]*)+)`", read(root, doc)):
            named.setdefault(p, doc)
    return named


def dead_paths(root):
    """Named, in a folder that exists, and gone. A shortened path counts as alive."""
    tracked = git(root, "ls-files").split("\n")
    tops = {t.split("/")[0] for t in tracked if "/" in t}
    return [(p, doc) for p, doc in sorted(paths_named(root).items())
            if p.split("/")[0] in tops and not os.path.exists(os.path.join(root, p))
            and not any(("/" + t).endswith("/" + p) for t in tracked)]


def home_folder():
    return os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")


def outdated(root):
    rules = read(root, RULES) or read(home_folder(), "rules/genesis.md")
    if not rules and "The Seven Gates" in read(root, "CLAUDE.md"):
        return "this project was set up by GENESIS 1: /genesis:init brings it to 2, nothing is lost"
    have, mine = (re.search(r"<!-- genesis ([\d.]*\d)", x)
                  for x in (rules, read(PLUGIN, "templates/rules/genesis.md")))
    if have and mine and have.group(1) != mine.group(1):
        return "the working rules here are version %s, the plugin has %s: /genesis:init updates them" % (
            have.group(1), mine.group(1))
    return ""


def too_long(root):
    big = []
    for name in ("SESSION_LOG", "DECISIONS", "LANDMINES", "ISSUES", "ROADMAP", "FILES"):
        size = len(read(root, "%s/%s.md" % (REG, name)))
        if size > READABLE:
            big.append("%s.md %d,000" % (name, size // 1000))
    return "the memory is too long to be read (%s characters): /genesis:close phase prunes it" % (
        ", ".join(big)) if big else ""


def upkeep(root):
    """What makes the memory unreadable or untrue."""
    out = [outdated(root)] if outdated(root) else []
    if not out and not read(root, RULES) and not read(home_folder(), "rules/genesis.md"):
        out.append("the page of rules is missing: /genesis:init writes " + RULES)
    if too_long(root):
        out.append(too_long(root))
    dead = dead_paths(root)
    if dead:
        out.append("%d path(s) named in %s no longer exist: %s" % (
            len(dead), " and ".join(sorted({os.path.basename(d) for _, d in dead})),
            ", ".join(p for p, _ in dead[:4]) + (" ..." if len(dead) > 4 else "")))
    return out


# ------------------------------------------------------ what a commit is missing

def parse(diff):
    """Added lines with their numbers, new files, files that are gone, files whose text changed, lines that were cut."""
    added, new, gone, touched, cut = [], [], [], [], set()
    path = old = None
    n, hunk = 0, False
    for line in diff.split("\n"):
        if line.startswith("diff --git "):
            hunk, name = False, line[13:13 + (len(line) - 16) // 2]  # "a/name b/name"
        elif line.startswith("@@"):
            n, hunk = int(re.search(r"\+(\d+)", line).group(1)), True
        elif hunk and line.startswith("+"):
            added.append((path, n, line[1:]))
            n += 1
        elif hunk:
            cut.add(line[1:].strip())
        elif line.startswith("rename from "):
            gone.append(line[12:])
        elif line.startswith("rename to "):
            new.append(line[10:])
        elif line.startswith("deleted file"):
            gone.append(name)
        elif line.startswith("--- "):
            old = line.startswith("--- a/")
        elif line.startswith("+++ b/"):
            path = line[6:].rstrip("\t")
            touched.append(path)
            if not old:
                new.append(path)
    return added, new, gone, touched, cut


def changes(root, spec, untracked=None):
    added, new, gone, touched, cut = parse(git(root, "diff", "-U0", "-M", "--relative", "--no-ext-diff", "--no-color",
                                               "--src-prefix=a/", "--dst-prefix=b/", *spec))
    if untracked is not None:
        for f in git(root, "ls-files", "-o", "--exclude-standard", "--", *(untracked or ["."])).split("\n")[:500]:
            path = os.path.join(root, f)
            if not f or not os.path.isfile(path):
                continue
            new.append(f)
            text = read(root, f) if os.path.getsize(path) < 300000 else ""
            if "\0" not in text:
                added += [(f, i, l) for i, l in enumerate(text.split("\n"), 1)]
    return [a for a in added if a[2].strip() not in cut], new, gone, touched  # what only moved is not new


def names_in(text):
    """Everything in a line of a document that could be a path."""
    words = set()
    for word in re.findall(r"[\w@./()\[\]-]+", text):
        for part in word.split("]("):
            words |= {part, part.strip("()[]."), part.rstrip(").")}
    return {re.sub(r"^(\.{1,2}/)+", "", w) for w in words}


def look_also(root, change):
    """Rows of "Changed | Look at" in CLAUDE.md: the left side is in this change, the right side is not.
    Whether the text is still true is judgement, so this is a reminder and never stops a commit."""
    changed = set(sum(change[1:], [])) - {LOG}

    def hit(path):
        path = re.sub(r"^\./", "", path).rstrip("/")
        return any(f == path or f.startswith(path + "/") or fnmatch(f, path) for f in changed)

    out = []
    for table in re.findall(r"(?mi)^\| *changed *\|.*\n((?:\|.*\n?)+)", read(root, "CLAUDE.md")):
        for row in table.split("\n"):
            left, _, right = row.strip("| ").partition("|")
            named = [p for p in sum(re.findall(r"`([^`]+)`|\]\(([^)\s#]+)", right), ())
                     if p and os.path.exists(os.path.join(root, p))]
            if any(map(hit, re.findall(r"`([^`]+)`", left))) and not (named and all(map(hit, named))):
                out.append(("G4", "CLAUDE.md says: when %s changes, look at %s. Correct it if it is no longer true"
                            % (left.strip(), right.strip(" .")[:200])))
    return out if gate("G4") != "off" else []


def findings(root, change, base="HEAD", agent=False):
    """(gate, text) for everything a script can be sure about. `base` is what the change is compared with."""
    added, new, gone, _ = change
    out = []
    ids = [int(i) for i in re.findall(r"ISS-(\d+)", read(root, REG + "/ISSUES.md"))]
    for f, n, line in added:
        name = os.path.basename(f)
        if f.startswith(REG) or f.endswith(PROSE) and not QUALITY.match(name):
            continue
        if TODO.search(line) and "ISS-" not in line and not agent:
            out.append(("G3", "%s:%d leaves a TODO nobody will find: %s. Do it now, or put it into "
                        "%s/ISSUES.md and write TODO(ISS-%03d)" % (
                            f, n, line.strip()[:60], REG, max(ids or [0]) + 1)))
        if SKIPPED.search(line):
            out.append(("G2_CONFIG", "%s:%d switches off a test or a rule: %s" % (f, n, line.strip()[:80])))
        elif QUALITY.match(name) and f not in new and WEAKER.search(line):
            out.append(("G2_CONFIG", "%s:%d changes what the checks catch: %s" % (f, n, line.strip()[:80])))
    there = lambda *path: os.path.exists(os.path.join(root, *path))
    lost = {f for f in gone if not there(f)}
    for d in {os.path.dirname(f) for f in lost}:
        while d and not there(d):
            lost.add(d + "/")
            d = os.path.dirname(d)
    hits = git(root, "grep", "--no-color", "-nI", "--untracked", "[./]", "--", "*.md").split("\n") if lost else []
    where = {}
    for doc, n, text in (h.split(":", 2) for h in hits if h.count(":") > 1):
        if "[x]" not in text and not os.path.basename(doc).startswith(("CHANGELOG", "SESSION_LOG", "DECISIONS")):
            for f in names_in(text) & lost:
                if not there(os.path.dirname(doc), f):
                    where.setdefault((doc, f), []).append(n)
    out += [("G4", "%s:%s still names %s, which is gone" % (doc, ",".join(ns[:5]), f))
            for (doc, f), ns in sorted(where.items())]
    known = [p.rstrip("/") + "/" for p in paths_named(root)]
    for d in sorted({os.path.dirname(f) for f in new}) if known and not agent else ():
        parts = d.split("/")
        if not d or d[0] == "." or parts[0] == "docs" or PLAIN & set(parts):
            continue
        for part in ("/".join(parts[:i]) + "/" for i in range(1, len(parts) + 1)):
            if any(part.startswith(p) for p in known):
                break  # the folder or one above it has a row
            if any(p.startswith(part) for p in known):
                continue
            if not git(root, "ls-tree", "--name-only", base, "--", part):
                out.append(("G1", "%s is a new part with no row on the map in CLAUDE.md" % part))
            break  # new, or inside something that never had a row
    seen = set()
    return [x for x in out if gate(x[0]) != "off" and not (x in seen or seen.add(x))]


def bullets(found, limit=8):
    lines = ["- " + text for _, text in found[:limit]]
    if len(found) > limit:
        lines.append("- and %d more" % (len(found) - limit))
    return "\n".join(lines)


# ------------------------------------------------------------------- the hooks

def state(d, **new):
    """A few facts about this session, kept in the temp folder."""
    sid = re.sub(r"[^\w-]", "", d.get("session_id") or "none")
    path = os.path.join(tempfile.gettempdir(), "genesis-%s.json" % sid)
    try:
        with open(path) as f:
            now = json.load(f)
    except (OSError, ValueError):
        now = {}
    if new:
        now.update(new)
        with open("%s.%d" % (path, os.getpid()), "w") as f:
            json.dump(now, f)
        os.replace(f.name, path)  # agents of one session may write at the same moment
    return now


def say(event, **fields):
    print(json.dumps({"hookSpecificOutput": dict(hookEventName=event, **fields)}))


def load(d, root):
    if gate("RESUME") == "off":
        return
    parts = []
    log = entries(read(root, LOG), "## ")
    commits, dirty = since_handoff(root)
    if log:
        step = re.search(r"(?mi)^[\s>*\d.-]*next\b\W*([^\n]*(?:\n[ \t]+\S[^\n]*)*)", log[0])
        if step and len(log[0]) > 1500:  # it will be cut, and this must survive
            parts.append("Next step: " + re.sub(r"\s+", " ", step.group(1))[:400])
        parts.append("Last handoff:\n" + clip(log[0], 1500))
    if commits:
        parts.append("Newer than the handoff, %d commit(s): %s" % (len(commits), "; ".join(commits[:4])))
    if dirty:
        parts.append("Not committed, %d file(s): %s" % (len(dirty), ", ".join(dirty[:6])))
    task, phase = next_task(root)
    if task:
        parts.append("Next on the roadmap: " + task + (" (%s)" % phase if phase else ""))
    day, left = show_date(root)
    if day and left >= 0:
        parts.append("To be shown to people on %s, in %d day(s)" % (day, left))
    issues = open_issues(root)
    if issues:
        high = [i.split("\n")[0].lstrip("# ") for i in issues if re.search(r"(?i)severity:?\W*high", i)]
        parts.append("Open issues: %d%s" % (len(issues), "; high: " + "; ".join(high[:3]) if high else ""))
    word = outdated(root) or too_long(root)
    if word:
        parts.append("Tell the user once, in one line: " + word)
    if parts:
        say("SessionStart", additionalContext="Where this project stands, from " + REG + "/. What the user "
            "asks for comes first; this is for when they continue earlier work.\n\n" + "\n\n".join(parts))


def commit_in(d, root):
    """The first `git commit` of a shell command: its project, its folder, its words, the `git add`s before it."""
    command, here, adds = (d.get("tool_input") or {}).get("command", ""), os.path.realpath(d.get("cwd") or root), []
    if "commit" not in command:
        return None
    command = re.sub(r"<<-?\s*(['\"]?)(\w+)\1.*?\n\s*\2\b", "", command.replace("\\\n", " "), flags=re.S)
    command = re.sub(r"\"(?:[^\"\\]|\\.)*\"|'[^']*'", lambda m: re.sub(r"[;&|\n]", " ", m.group()), command, flags=re.S)
    for part in re.split(r"&&|\|\||[;\n]", command):  # none of these is inside a message any more
        part = part.lstrip(" (")
        try:
            words = shlex.split(part)
        except ValueError:
            words = re.split("[\"']", part)[0].split()  # a quote without its other half
        while words and re.match(r"\w+=", words[0]):
            words.pop(0)
        if words[:1] == ["cd"] and len(words) > 1:
            here = os.path.realpath(os.path.join(here, os.path.expanduser(words[1])))
        if words[:1] != ["git"]:
            continue
        place = here
        while words[1:2] in (["-C"], ["-c"]):
            if words[1] == "-C" and len(words) > 2:
                place = os.path.realpath(os.path.join(place, os.path.expanduser(words[2])))
            del words[1:3]
        if words[1:2] == ["add"]:
            adds.append((place, words[2:]))
        elif words[1:2] == ["commit"]:
            root = find_root(place)
            if root and git(root, "rev-parse", "--show-toplevel") == git(place, "rev-parse", "--show-toplevel"):
                return root, place, words[2:], adds
            return None  # another project, a submodule, or a worktree without a memory of its own
    return None


def about_to_commit(root, place, rest, adds):
    """What will be in it, as far as anybody can see before the command has run."""
    def inside(folder, paths):
        return [os.path.relpath(os.path.join(folder, p), root) for p in paths]

    if "--" in rest:  # only these files, staged or not
        return changes(root, ["HEAD", "--", *inside(place, rest[rest.index("--") + 1:])])
    if any(re.match(r"-[^\W_mFcCtSu]*a|--all$", w) for w in rest):
        return changes(root, ["HEAD"])
    found = [changes(root, ["--cached"])]
    for folder, words in adds:
        paths = inside(folder, [w for w in words if not w.startswith("-")])
        if paths:
            found.append(changes(root, ["HEAD", "--", *paths], paths))
        elif {"-u", "--update"} & set(words):
            found.append(changes(root, ["HEAD"]))
        else:
            found.append(changes(root, ["HEAD"], []))
    return tuple(sum(x, []) for x in zip(*found))


def untold(d, found):
    """What this session has not heard yet. From now on it has: whatever was right as it is stays right."""
    seen = set(state(d).get("seen", []))
    keys = {f: hashlib.sha1(re.sub(r":[\d,]+|ISS-\d+", "", "".join(f)).encode()).hexdigest()[:12] for f in found}
    state(d, seen=sorted(seen | set(keys.values())))
    return [f for f in found if keys[f] not in seen]


def moves(root):
    """How often HEAD has moved: the length of git's own log of it."""
    return int(git(root, "rev-list", "-g", "--count", "HEAD") or 0)


def commit(d, root):
    target = commit_in(d, root)
    root = target and target[0]
    head = root and git(root, "rev-parse", "HEAD")
    if not head or git(root, "rev-parse", "-q", "--verify", "MERGE_HEAD"):
        return  # the lines of a merge were written, and checked, elsewhere
    state(d, before={**state(d).get("before", {}), str(d.get("tool_use_id")): [root, head, moves(root)]})
    if gate("G2") == "off":
        return
    found = findings(root, about_to_commit(*target), agent=bool(d.get("agent_id")))
    found = untold(d, [f for f in found if gate(f[0]) != "warn"])
    if found:
        say("PreToolUse", permissionDecision="deny", permissionDecisionReason=(
            "GENESIS stopped this commit once, before it was made:\n" + bullets(found) +
            "\nFix what is wrong and commit. If all of it is right as it is, run the same commit "
            "again and it goes through."))


def committed(d, root):
    """One commit in four is made by a command that changes files first: commit() came too early to see that."""
    now = state(d)
    before = now.get("before", {})
    root, head, moved = before.pop(str(d.get("tool_use_id")), ("", "", 0))
    moved = root and moves(root) - moved
    since = git(root, "log", "-g", "-%d" % moved, "--format=%H %gs").split("\n") if moved else []  # the newest first
    made = [line.split()[0] for line in since if re.match(r"\w+ commit\b(?! \(merge)", line)]
    if not made:
        return
    state(d, before=before, commits={**now.get("commits", {}), **dict.fromkeys(made, time.time())})
    if gate("G2") == "off":
        return
    base = head if len(made) == len(since) else made[0] + "~1"  # it also merged or changed the branch
    change = changes(root, [base, made[0]])
    found = untold(d, findings(root, change, base, bool(d.get("agent_id"))) + look_also(root, change))
    if found:
        say("PostToolUse", additionalContext="GENESIS looked at the commit that was just made:\n" + bullets(found) +
            "\nWhat is wrong goes into the next commit, what is right stays as it is.")


def stop(d, root):
    mode, now = gate("G7"), state(d)
    if mode == "off" or d.get("stop_hook_active") or now.get("told"):
        return
    log = os.path.join(root, LOG)
    written = os.path.getmtime(log) if os.path.exists(log) else 0
    commits = [t for t in now.get("commits", {}).values() if t > written]  # of this session and its agents
    if len(commits) < 3:
        return
    state(d, told=True)
    text = "%d commits in this session since the last handoff in %s." % (len(commits), LOG)
    if mode == "block":
        print(json.dumps({"decision": "block", "reason": "GENESIS: " + text + " Write it now: the next step "
                          "first, then what changed. At most eight lines."}))
    else:
        print(json.dumps({"systemMessage": "GENESIS: " + text + " Before you leave: /genesis:close"}))


# ---------------------------------------------------------------- the commands

def check(root, full):
    base = "HEAD"
    if full or not git(root, "status", "--porcelain", "--", "."):
        for ref in ("@{upstream}", "origin/HEAD", "main", "master"):
            fork = git(root, "merge-base", ref, "HEAD")
            if fork and fork != git(root, "rev-parse", "HEAD"):
                base = fork
                break
    change = changes(root, [base], [])
    found = findings(root, change, base) + look_also(root, change)
    print("%d changed file(s) against %s" % (len(set(sum(change[1:], []))), base[:8]))
    print(bullets(found, 20) if found else "- nothing missing that a script can see")
    if re.search(r"\{\{[A-Z]", read(root, "CLAUDE.md")):
        print("- CLAUDE.md still has an unfilled {{SLOT}}")
    for line in upkeep(root):
        print("- upkeep: " + line)


def status(root):
    def row(name, text):
        if text:
            print("%-9s %s" % (name, text))
    print("GENESIS   %s  %s" % (os.path.basename(root), git(
        root, "log", "-1", "--format=%h, %cr: %s") or "no commits"))
    day, left = show_date(root)
    row("Shown", day and "%s, %s" % (day, "in %d day(s)" % left if left >= 0 else "%d day(s) ago" % -left))
    task, phase = next_task(root)
    row("Phase", phase)
    row("Next", task)
    log = entries(read(root, LOG), "## ")
    commits, dirty = since_handoff(root)
    row("Handoff", (log[0].split("\n")[0].lstrip("# ") if log else "none yet")
        + (", %d commit(s) since" % len(commits) if commits else ""))
    row("Tree", "%d file(s) not committed" % len(dirty) if dirty else "clean")
    issues = open_issues(root)
    levels = [re.search(r"(?i)severity:?\W*(\w+)", i) for i in issues]
    count = {}
    for m in levels:
        k = m.group(1).lower() if m else "no severity"
        count[k] = count.get(k, 0) + 1
    row("Issues", "%d open%s" % (len(issues), ": " + ", ".join(
        "%d %s" % (v, k) for k, v in sorted(count.items())) if issues else ""))
    row("Memory", "%d decision(s), %d landmine(s)" % (
        len(entries(read(root, REG + "/DECISIONS.md"), "## ")),
        len(re.findall(r"\n\n(?:- )?\*\*", read(root, REG + "/LANDMINES.md")))))
    for line in upkeep(root):
        row("Upkeep", line)
    row("Switches", ", ".join("%s=%s" % (k, v) for k, v in sorted(os.environ.items())
                              if k.startswith("GENESIS_") and "USAGE" not in k and v != "on"))


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what == "templates":
        for name in ("CLAUDE.template.md", "registry/ROADMAP.md", "registry/SESSION_LOG.md", "rules/genesis.md"):
            print("===== templates/%s\n\n%s" % (name, read(PLUGIN, "templates/" + name)))
        print("===== The rules %s installed for all projects of this user." % (
            "are" if read(home_folder(), "rules/genesis.md") else "are not"))
        return
    if what in ("check", "status"):
        root = find_root(os.getcwd())
        if not root:
            print("No docs/registry/ here: /genesis:init sets the project up.")
        elif what == "check":
            check(root, "full" in " ".join(sys.argv[2:]))
        else:
            status(root)
        return
    if os.environ.get("GENESIS_OFF") == "1":
        return
    try:
        d = json.load(sys.stdin)
        root = find_root(d.get("cwd"), os.environ.get("CLAUDE_PROJECT_DIR"))
        if root:
            {"load": load, "commit": commit, "committed": committed, "stop": stop}[what](d, root)
    except Exception:  # a hook must never get in the way of the work
        if os.environ.get("GENESIS_DEBUG"):
            raise


if __name__ == "__main__":
    main()

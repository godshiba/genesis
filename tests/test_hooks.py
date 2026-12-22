#!/usr/bin/env python3
"""What the hooks do in everyday situations. Run: python3 tests/test_hooks.py

GENESIS 1 had 55 green tests while its two main hooks never reached Claude: the tests checked that a
word was printed, not that Claude Code accepts the form it is printed in. So every answer goes through
`answer()`, which knows the documented form. tests/live.sh asks a real session.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GENESIS = os.path.join(HERE, "plugins/genesis/scripts/genesis.py")
SENSOR = os.path.join(HERE, "plugins/genesis-usage/scripts/sensor.py")
STATUSLINE = os.path.join(HERE, "plugins/genesis-usage/statusline/statusline.sh")
FIELDS = {  # hooks reference, "Decision control"
    "SessionStart": {"additionalContext"},
    "PreToolUse": {"additionalContext", "permissionDecision", "permissionDecisionReason"},
    "PostToolUse": {"additionalContext"},
    "Stop": set(),
}
WHO = {"GIT_%s_%s" % (who, what): "t@example.com" for who in ("AUTHOR", "COMMITTER") for what in ("NAME", "EMAIL")}


class Project(unittest.TestCase):
    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.root = os.path.join(self.tmp, "p")
        os.makedirs(self.root)
        self.git("init", "-q", "-b", "main")
        self.write("CLAUDE.md", "# Shop\n\n| Where | What |\n|---|---|\n| `src/cart/` | the cart |\n")
        self.write("docs/registry/SESSION_LOG.md", "# Handoff\n\n## 2026-12-20 - Cart\n\n"
                   "**Next:** the zebra parser in src/cart/zebra.ts\nChanged: a lot.\n\n## 2026-12-19 - Older\nold\n")
        self.write("docs/registry/ROADMAP.md", "# Roadmap\n\nShown to people on 2099-01-15: a cart.\n\n"
                   "## Phase 2 - Pay\n\n- [x] done\n- [ ] take the money\n")
        self.write("docs/registry/ISSUES.md", "# Issues\n\n### ISS-007 - Slow\nSeverity: high.\n")
        self.write("src/cart/a.ts", "export const a = 1;\n")
        self.commit("start")

    def git(self, *args, code=0):
        r = subprocess.run(["git", "-C", self.root, "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, code, r.stderr)
        return r.stdout

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-qm", message)

    def write(self, path, text):
        path = os.path.join(self.root, path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)

    def answer(self, script, event, args=(), cwd=None, env=None, session_id="s1", **data):
        """Run a hook the way Claude Code does and return what it would act on."""
        clean = {k: v for k, v in os.environ.items() if not k.startswith(("GENESIS", "CLAUDE"))}
        clean.update(TMPDIR=self.tmp, HOME=self.tmp, GENESIS_DEBUG="1", **(env or {}))
        payload = dict(session_id=session_id, cwd=cwd or self.root, hook_event_name=event, **data)
        r = subprocess.run([sys.executable, script, *args], input=json.dumps(payload), env=clean,
                           cwd=payload["cwd"], capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        if not r.stdout.strip():
            return {}
        out = json.loads(r.stdout)
        self.assertLessEqual(set(out), {"systemMessage", "decision", "reason", "hookSpecificOutput"})
        inner = out.pop("hookSpecificOutput", None)
        if inner is not None:
            self.assertEqual(inner.pop("hookEventName"), event)
            self.assertLessEqual(set(inner), FIELDS[event])
            out.update(inner)
        for text in out.values():
            self.assertLess(len(text), 10000)
        return out

    def made(self, command="git add -A && git commit -qm x", ends_in="", **kw):
        """Claude runs a command that commits: the hook before it, the command itself, the hook after it."""
        call = dict(tool_name="Bash", tool_input={"command": command}, tool_use_id="toolu_1", **kw)
        self.assertEqual(self.answer(GENESIS, "PreToolUse", ["commit"], **call), {})
        subprocess.run(["bash", "-c", command], cwd=self.root, env=dict(os.environ, **WHO), capture_output=True)
        return self.answer(GENESIS, "PostToolUse", ["committed"], cwd=os.path.join(self.root, ends_in),
                           **call).get("additionalContext", "")

    def run_commit(self, command="git add -A && git commit -m x", **kw):
        return self.answer(GENESIS, "PreToolUse", ["commit"], tool_name="Bash",
                           tool_input={"command": command}, **kw)

    def stopped(self, needle, **kw):
        out = self.run_commit(**kw)
        self.assertEqual(out.get("permissionDecision"), "deny", out)
        self.assertIn(needle, out["permissionDecisionReason"])


class Load(Project):
    def load(self, **kw):
        return self.answer(GENESIS, "SessionStart", ["load"], **kw).get("additionalContext", "")

    def test_gives_the_handoff_the_task_the_date_and_the_issues(self):
        text = self.load()
        for part in ("zebra parser", "take the money (Phase 2 - Pay)", "2099-01-15", "Open issues: 1; high: ISS-007"):
            self.assertIn(part, text)
        self.assertNotIn("Older", text)

    def test_the_next_step_of_a_long_entry_comes_first(self):
        self.write("docs/registry/SESSION_LOG.md", "# Log\n\n## 2026-12-20 - Long\n\n" + "- did things\n" * 400
                   + "4. **Next.** Write the zebra parser.\n5. Unrelated.\n")
        text = self.load()
        self.assertEqual(text.split("\n\n")[1], "Next step: Write the zebra parser.")
        self.assertLess(len(text), 3000)

    def test_shows_what_happened_after_the_handoff(self):
        self.write("src/cart/b.ts", "1\n")
        self.commit("feat: unlogged work")
        self.write("src/cart/c.ts", "1\n")
        text = self.load()
        self.assertIn("feat: unlogged work", text)
        self.assertIn("src/cart/c.ts", text)

    def test_works_from_a_subfolder(self):
        self.assertIn("zebra", self.load(cwd=os.path.join(self.root, "src/cart")))

    def test_the_examples_of_a_fresh_file_are_not_a_handoff(self):
        shutil.rmtree(os.path.join(self.root, "docs/registry"))
        shutil.copytree(os.path.join(HERE, "plugins/genesis/templates/registry"),
                        os.path.join(self.root, "docs/registry"))
        self.commit("fresh")
        self.assertEqual(self.load(), "")

    def test_a_tag_in_a_title_is_not_a_placeholder(self):
        self.write("docs/registry/SESSION_LOG.md", "# Log\n\n## 2026-12-21 - The <Modal> closes\nnew\n\n"
                   "## 2026-12-20 - Older\nold\n")
        self.write("docs/registry/ROADMAP.md", "- [ ] build the <Select> component\n")
        text = self.load()
        self.assertIn("The <Modal> closes", text)
        self.assertIn("build the <Select> component", text)

    def test_tells_a_version_1_project_how_to_move(self):
        self.write("CLAUDE.md", "## The Seven Gates\n")
        self.assertIn("/genesis:init", self.load())

    def test_tells_when_the_memory_has_grown_too_long(self):
        self.write("docs/registry/LANDMINES.md", "**A trap.** Why.\n\n" * 2300)
        self.assertIn("LANDMINES.md 41,000 characters): /genesis:close phase", self.load())

    def test_silent_elsewhere_and_when_switched_off(self):
        self.assertEqual(self.load(cwd=self.tmp), "")
        self.assertEqual(self.load(env={"GENESIS_OFF": "1"}), "")
        self.assertEqual(self.load(env={"GENESIS_RESUME": "off"}), "")


class Commit(Project):
    def test_a_new_todo_stops_the_commit_once(self):
        self.write("src/cart/b.ts", "let a;\n// TODO: handle zero\n")
        self.stopped("src/cart/b.ts:2 leaves a TODO")
        self.assertEqual(self.run_commit(), {})

    def test_names_the_next_free_issue_and_accepts_it(self):
        self.write("src/cart/b.ts", "// FIXME later\n")
        self.stopped("TODO(ISS-008)")
        self.write("src/cart/b.ts", "// TODO(ISS-008): later\n")
        self.assertEqual(self.run_commit(), {})

    def test_an_old_todo_next_to_an_edit_and_a_word_in_prose_are_fine(self):
        self.write("src/cart/a.ts", "// TODO: old\nlet a = 1;\n")
        self.commit("old")
        self.write("src/cart/a.ts", "// TODO: old\nlet a = 2;\n")
        self.write("README.md", "A TODO app in 200 lines.\n")
        self.assertEqual(self.run_commit(), {})

    def test_a_line_that_only_moved_is_not_new(self):
        self.write("src/cart/a.ts", "// TODO: old\nlet a = 1;\n")
        self.commit("old")
        self.write("src/cart/a.ts", "if (x) {\n  // TODO: old\n  let a = 1;\n}\n")
        self.assertEqual(self.run_commit(), {})
        os.rename(os.path.join(self.root, "src/cart/a.ts"), os.path.join(self.root, "src/cart/renamed.ts"))
        self.assertEqual(self.run_commit(), {})

    def test_what_was_right_as_it_is_stays_right(self):
        self.write("src/cart/b.ts", "// TODO: one\n// HACK: works around Safari\n")
        self.stopped("b.ts:2")
        self.write("src/cart/b.ts", "import x;\n// HACK: works around Safari\n")
        self.assertEqual(self.run_commit(), {})
        self.write("src/cart/b.ts", "import x;\n// HACK: works around Safari\n// TODO: another\n")
        self.stopped("b.ts:3")

    def test_a_skipped_test_or_a_rule_switched_off(self):
        self.write("tests/a.test.ts", "it.skip('pays', () => {});\n")
        self.stopped("tests/a.test.ts:1 switches off a test or a rule")
        self.write("eslint.config.js", "export default [];\n")
        self.commit("config")
        self.write("eslint.config.js", "export default [{rules: {'no-undef': 'off'}}];\n")
        self.stopped("eslint.config.js:1")

    def test_a_narrow_exception_with_its_reason_is_fine(self):
        self.write("src/cart/b.py", "import x  # noqa: F401\ny = z()  # type: ignore[no-untyped-call]\n")
        self.write("src/cart/b.ts", "// eslint-disable-next-line no-console -- the tool prints here\n")
        self.assertEqual(self.run_commit(), {})
        self.write("src/cart/c.py", "y = z()  # type: ignore\n")
        self.stopped("c.py:1")

    def test_a_test_skipped_on_one_system_and_a_kanban_column_are_fine(self):
        self.write("src/cart/test_a.py", "@pytest.mark.skipif(sys.platform == 'win32', reason='posix')\n")
        self.write("src/cart/a_test.go", "\tif testing.Short() { t.Skip(\"slow\") }\n")
        self.write("src/cart/board.ts", "// moves a card from TODO to DONE\n")
        self.write("tests/a.spec.ts", "test.skip(({ isMobile }) => isMobile, 'the desktop only');\ntest.skip(\n")
        self.assertEqual(self.run_commit(), {})
        self.write("tests/a.spec.ts", "test.skip();\ntest.skip(true, 'x');\nit.skip.each([1])('x', f);\nit.only('x', f);\n")
        for n in range(1, 5):
            self.stopped("a.spec.ts:%d switches off" % n, session_id="s%d" % n)

    def test_a_first_test_config_is_not_a_weaker_one(self):
        self.write("vitest.config.ts", "export default { test: { exclude: ['e2e'] } };\n")
        self.assertEqual(self.run_commit(), {})

    def test_a_document_that_names_a_file_which_is_gone(self):
        self.write("README.md", "Start in `src/cart/a.ts`.\n\nThen read src/cart/a.ts again.\n")
        self.write("docs/registry/ROADMAP.md", "- [x] write `src/cart/a.ts`\n")
        self.commit("readme")
        self.git("mv", "src/cart/a.ts", "src/cart/total.ts")
        self.stopped("README.md:1,3 still names src/cart/a.ts", command="git commit -m x")
        self.assertEqual(self.run_commit(command="git commit -m x"), {})

    def test_links_pictures_and_folders_that_are_gone(self):
        self.write("README.md", "![hero](./assets/hero.png)\n")
        self.write("docs/guide.md", "[start](../src/cart/a.ts)\n")
        self.write("assets/hero.png", "\0PNG")
        self.commit("docs")
        self.git("rm", "-rq", "assets", "src")
        reason = self.run_commit()["permissionDecisionReason"]
        for part in ("README.md:1 still names assets/hero.png", "docs/guide.md:1 still names src/cart/a.ts",
                     "CLAUDE.md:5 still names src/cart/,"):
            self.assertIn(part, reason)

    def test_a_file_that_is_still_there_or_a_namesake(self):
        self.write("README.md", "Your keys: `config/local.json`.\n")
        self.write("api/README.md", "Run `main.py`.\n")
        for path in ("config/local.json", "api/main.py", "main.py"):
            self.write(path, "1\n")
        self.commit("files")
        self.git("rm", "-q", "--cached", "config/local.json")
        self.git("rm", "-q", "main.py")
        self.assertEqual(self.run_commit(command="git commit -m x"), {})

    def test_a_document_that_names_the_new_file_is_right(self):
        self.write("README.md", "Start in `src/cart/a.tsx`, not in `old/src/cart/a.ts`.\n")
        self.git("mv", "src/cart/a.ts", "src/cart/a.tsx")
        self.assertEqual(self.run_commit(), {})

    def test_reminds_once_of_the_document_that_belongs_to_a_change(self):
        self.write("CLAUDE.md", "| Changed | Look at |\n|---|---|\n| `src/cart/` | `docs/cart.md` |\n"
                   "| `a.md`, `src/*.css` | the colours on the poster |\n| `docs/cart.md` | [the site](a.md) |\n")
        self.write("docs/cart.md", "Two lines.\n")
        self.write("src/cart/a.ts", "one\ntwo\n")
        self.write("src/x.css", "a\n")
        self.write("a.md", "a\n")
        self.commit("table")
        self.write("src/cart/a.ts", "one\n")  # only takes a line away
        text = self.made()  # which also says that nothing stopped it
        self.assertIn("when `src/cart/` changes, look at `docs/cart.md`. Correct it", text)
        self.assertNotIn("poster", text)
        self.write("src/cart/a.ts", "1\n")
        self.assertEqual(self.made(), "")
        self.write("src/cart/a.ts", "2\n")
        self.assertEqual(self.made(session_id="s2", env={"GENESIS_G4": "off"}), "")
        for path in ("src/cart/a.ts", "docs/cart.md", "a.md"):
            self.write(path, "3\n")
        text = self.made(session_id="s3")
        self.assertIn("when `a.md`, `src/*.css` changes, look at the colours on the poster.", text)
        self.assertNotIn("cart", text)

    def test_a_change_made_by_the_command_that_commits_it(self):
        command = ("mkdir src/pay && echo '// TODO: x' > src/pay/a.ts && git mv src/cart/a.ts src/cart/z.ts && "
                   "echo 'see src/cart/a.ts' > README.md && git add -A && git commit -qm x")
        text = self.made(command)
        for part in ("src/pay/a.ts:1 leaves a TODO", "src/pay/ is a new part", "README.md:1 still names src/cart/a.ts"):
            self.assertIn(part, text)

    def test_a_command_that_makes_several_commits_in_a_subfolder(self):
        self.write("CLAUDE.md", "| Changed | Look at |\n|---|---|\n| `src/cart/` | `README.md` |\n")
        self.write("README.md", "a\n")
        self.commit("table")
        text = self.made("cd src && echo '// TODO: x' > cart/a.ts && git commit -qam code && "
                         "echo b > ../README.md && git commit -qam docs", ends_in="src")
        self.assertIn("src/cart/a.ts:1 leaves a TODO", text)
        self.assertNotIn("README", text)  # both sides of the table have changed
        text = self.made("git switch -qc topic && echo '// TODO: y' > src/cart/b.ts && git add -A && "
                         "git commit -qm y && git switch -q main && git merge -q --no-ff -m m topic")
        self.assertIn("src/cart/b.ts:1", text)

    def test_what_stopped_a_commit_is_not_told_again_after_it(self):
        self.write("src/cart/b.ts", "// TODO: x\n")
        self.stopped("b.ts:1", command="git add -A && git commit -qm x")
        self.assertEqual(self.made(), "")

    def test_a_new_part_is_not_on_the_map_but_a_new_file_in_a_known_one_is(self):
        self.write("src/cart/deep/x.ts", "1\n")
        self.assertEqual(self.run_commit(), {})
        self.write("src/payments/api/pay.ts", "1\n")
        self.stopped("src/payments/ is a new part")

    def test_a_part_that_never_had_a_row_is_not_new(self):
        self.write("prisma/migrations/1/up.sql", "1\n")
        self.commit("first migration")
        self.write("prisma/migrations/2/up.sql", "1\n")
        self.assertEqual(self.run_commit(), {})


class WhatIsInIt(Project):
    def test_looks_only_at_what_goes_into_the_commit(self):
        self.write("src/cart/b.ts", "// TODO: not yet\n")
        self.write("src/cart/c.ts", "let c;\n")
        self.git("add", "src/cart/c.ts")
        self.assertEqual(self.run_commit(command="git commit -m x"), {})
        self.assertEqual(self.run_commit(command="cd src/cart && git add c.ts && git commit -m x"), {})
        self.assertEqual(self.run_commit(command="git add -u && git commit -m x"), {})
        self.assertEqual(self.run_commit(command="git commit -m x -- src/cart/c.ts"), {})
        self.stopped("b.ts:1", command="cd src/cart && git add b.ts && git commit -m x")

    def test_a_commit_in_another_project_is_none_of_our_business(self):
        self.write("src/cart/b.ts", "// TODO: x\n")
        self.git("add", "-A")
        for command in ("cd .. && git commit -m x", "git -C .. commit -m x", "(cd .. && git commit -m x)"):
            self.assertEqual(self.run_commit(command=command), {}, command)
        self.stopped("b.ts:1", command="git -C src commit -m x")

    def test_a_repository_inside_this_one_has_its_own_commits(self):
        self.write("src/cart/b.ts", "// TODO: x\n")
        self.write("vendor/lib/x.js", "1\n")
        subprocess.run(["git", "init", "-q", os.path.join(self.root, "vendor/lib")], check=True)
        self.assertEqual(self.run_commit(command="cd vendor/lib && git add -A && git commit -m x"), {})

    def test_the_lines_of_a_merge_were_checked_elsewhere(self):
        self.git("switch", "-qc", "topic")
        self.write("src/cart/a.ts", "export const a = 2;\n")
        self.commit("mine")
        self.git("switch", "-q", "main")
        self.write("src/cart/a.ts", "// TODO: theirs\n")
        self.commit("theirs")
        self.git("merge", "-q", "topic", code=1)  # a conflict
        self.write("src/cart/a.ts", "// TODO: theirs, merged\n")
        self.assertEqual(self.made("git add src/cart/a.ts && git commit --no-edit"), "")
        self.assertEqual(self.git("log", "-1", "--format=%p").count(" "), 1)

    def test_the_git_settings_of_the_user(self):
        self.write("src/cart/a.ts", "// TODO: x\n")
        for n, (key, value) in enumerate((("diff.noprefix", "true"), ("diff.mnemonicPrefix", "true"),
                                          ("color.ui", "always"), ("diff.external", "echo"))):
            self.git("config", key, value)
            out = self.answer(GENESIS, "PreToolUse", ["commit"], tool_name="Bash", session_id="s%d" % n,
                              tool_input={"command": "git commit -am x"})
            self.assertIn("a.ts:1", out.get("permissionDecisionReason", ""), key)
            self.git("config", "--unset", key)

    def test_a_command_that_goes_on_in_the_next_line(self):
        self.write("src/cart/b.ts", "// TODO: x\n")
        self.stopped("b.ts:1", command="git add \\\n  src/cart/b.ts \\\n  && git commit -m x")

    def test_a_message_of_several_lines(self):
        self.write("src/cart/b.ts", "// TODO: x\n")
        self.stopped("b.ts:1", command="git add src && git commit -m \"$(cat <<'EOF'\nfeat: it's here\n\ncd down\nEOF\n)\"")

    def test_a_file_named_after_a_message_of_several_lines(self):
        self.write("src/cart/a.ts", "// TODO: x\n")
        for n, message in enumerate((
                '"feat: 5 % off; it\'s less\n\nCo-Authored-By: C <n@example.com>"',
                "'one && two\n\n-a'",
                '"$(cat <<\'EOF\'\nfeat: say "a; b"\n\nit\'s here\nEOF\n)"')):
            self.stopped("a.ts:1", session_id="m%d" % n,
                         command="git commit -m %s -- src/cart/a.ts; git status --short" % message)

    def test_the_words_of_a_message_are_not_options(self):
        self.write("src/cart/a.ts", "// TODO: not in this commit\n")
        self.write("src/cart/c.ts", "let c;\n")
        self.git("add", "src/cart/c.ts")
        self.assertEqual(self.run_commit(command='git commit -m "feat: drop -a\n\ngit add -A is gone\n"'), {})
        self.git("add", "src/cart/a.ts")
        self.stopped("a.ts:1", command='git commit -m "feat: a -- b\n\nmore\n"')

    def test_a_commit_of_everything_tracked(self):
        self.write("src/cart/a.ts", "// HACK\n")
        self.stopped("a.ts:1", command='git commit -am "x"')

    def test_other_commands_that_contain_the_word(self):
        self.write("src/cart/b.ts", "// TODO: x\n")
        self.git("add", "-A")
        for command in ("git log --grep=commit", "echo git commit", "git commit-graph write"):
            self.assertEqual(self.run_commit(command=command), {}, command)

    def test_warn_tells_without_stopping_and_off_is_silent(self):
        self.write("src/cart/b.ts", "// TODO: x\n")
        self.assertIn("b.ts:1", self.made(env={"GENESIS_G3": "warn"}))
        self.write("src/cart/b.ts", "// TODO: y\n")
        self.assertEqual(self.run_commit(env={"GENESIS_G3": "off"}), {})
        self.assertEqual(self.run_commit(env={"GENESIS_G2": "off"}), {})

    def test_an_agent_is_not_asked_for_entries_it_may_not_write(self):
        self.write("src/payments/pay.ts", "// TODO: x\n")
        self.assertEqual(self.run_commit(agent_id="a1"), {})

    def test_the_first_commit_of_a_repository(self):
        shutil.rmtree(os.path.join(self.root, ".git"))
        self.git("init", "-q")
        self.write("src/cart/b.ts", "// TODO: x\n")
        self.assertEqual(self.run_commit(), {})


class Stop(Project):
    def work(self, n, **kw):
        for _ in range(n):
            self.count = getattr(self, "count", 0) + 1
            self.write("src/cart/%d.ts" % self.count, "1\n")
            self.made(**kw)

    def stop(self, **kw):
        return self.answer(GENESIS, "Stop", ["stop"], **kw)

    def test_tells_the_user_once_about_a_session_without_a_handoff(self):
        self.work(2)
        self.work(1, agent_id="a1")
        self.assertIn("3 commits in this session", self.stop()["systemMessage"])
        self.assertEqual(self.stop(), {})

    def test_silent_for_small_work_and_for_commits_made_elsewhere(self):
        self.work(2)
        for i in range(4):  # pulled, on another branch, by a session next door
            self.write("src/cart/theirs%d.ts" % i, "1\n")
            self.commit("not made here")
        self.assertEqual(self.stop(), {})

    def test_a_commit_that_failed_is_not_counted(self):
        self.work(1)
        for _ in range(4):
            self.assertEqual(self.made("git commit -m nothing-to-commit; true"), "")
        self.assertEqual(self.stop(), {})

    def test_silent_when_the_handoff_is_written(self):
        self.work(4)
        self.write("docs/registry/SESSION_LOG.md", "## 2026-12-21 - New\n**Next:** x\n")
        self.assertEqual(self.stop(), {})
        self.work(3)
        self.assertIn("3 commits", self.stop()["systemMessage"])

    def test_block_makes_claude_write_it(self):
        self.work(3)
        self.assertEqual(self.stop(env={"GENESIS_G7": "block"}, stop_hook_active=True), {})
        self.assertEqual(self.stop(env={"GENESIS_G7": "block"})["decision"], "block")


class Commands(Project):
    def command(self, *args, cwd=None):
        r = subprocess.run([sys.executable, GENESIS, *args], cwd=cwd or self.root, capture_output=True, text=True,
                           env={k: v for k, v in dict(os.environ, HOME=self.tmp).items() if k != "CLAUDE_CONFIG_DIR"})
        self.assertEqual((r.returncode, r.stderr), (0, ""))
        return r.stdout

    def test_status(self):
        text = self.command("status")
        for part in ("Phase 2 - Pay", "take the money", "2026-12-20 - Cart", "1 open: 1 high", "clean"):
            self.assertIn(part, text)
        self.assertIn("/genesis:init", self.command("status", cwd=self.tmp))

    def test_the_templates_for_init(self):
        text = self.command("templates", cwd=self.tmp)
        for part in ("{{WHAT IT IS", "Later", "**Next:**", "G7 Handoff"):
            self.assertIn(part, text)

    def test_check_finds_slots_dead_paths_and_files_too_long_to_read(self):
        self.write("CLAUDE.md", "{{NAME}} `src/cart/` `src/gone/`\n")
        self.write("docs/registry/DECISIONS.md", "x" * 50000)
        text = self.command("check")
        for part in ("unfilled", "src/gone/", "DECISIONS.md 50,000", "the page of rules is missing"):
            self.assertIn(part, text)
        self.write(".claude/rules/genesis.md", "<!-- genesis 1.9 -->\n")
        self.assertIn("version 1.9", self.command("check"))

    def test_check_full_looks_at_the_whole_branch(self):
        self.git("switch", "-qc", "topic")
        self.write("src/cart/b.ts", "// TODO: x\n")
        self.write("src/pay/a.ts", "1\n")
        self.commit("topic")
        for part in ("b.ts:1", "src/pay/ is a new part"):
            self.assertIn(part, self.command("check", "full"))


class Usage(Project):
    def feed(self, five=10, seven=10, reset=3600, age=0):
        now = time.time()
        with open(os.path.join(self.tmp, "genesis-usage-rl.s1.json"), "w") as f:
            json.dump({"ts": now - age, "rate_limits": {
                "five_hour": {"used_percentage": five, "resets_at": now + reset},
                "seven_day": {"used_percentage": seven, "resets_at": now + 86400}}}, f)

    def sense(self, event="Stop", env=None, **kw):
        return self.answer(SENSOR, event, env=env, **kw)

    def test_warns_once_for_every_five_points(self):
        self.feed(five=40)
        self.assertEqual(self.sense(), {})
        self.feed(five=91)
        self.assertIn("5h usage 91%", self.sense()["systemMessage"])
        self.assertEqual(self.sense(), {})
        self.feed(five=96)
        self.assertIn("96%", self.sense()["systemMessage"])

    def test_a_high_week_does_not_hide_the_five_hours(self):
        self.feed(five=50, seven=97)
        self.assertIn("7d usage 97%", self.sense()["systemMessage"])
        self.feed(five=92, seven=97)
        self.assertIn("5h usage 92%", self.sense()["systemMessage"])

    def test_warns_again_after_the_window_was_reset(self):
        for five, heard in ((96, True), (5, False), (92, True)):
            self.feed(five=five)
            self.assertEqual(bool(self.sense()), heard, five)

    def test_enforce_blocks_only_in_a_project_and_keeps_the_warning_for_later(self):
        self.feed(five=95)
        on = {"GENESIS_USAGE_MODE": "enforce"}
        self.assertEqual(self.sense(env=on, stop_hook_active=True), {})
        self.assertEqual(self.sense(env=on, cwd=os.path.join(self.root, "src"))["decision"], "block")
        self.feed(five=100)
        self.assertIn("wrap up", self.sense(env=on, cwd=self.tmp)["systemMessage"])

    def test_between_tool_calls_only_when_switched_on(self):
        self.feed(five=95)
        self.assertEqual(self.sense("PostToolUse"), {})
        self.assertIn("95%", self.sense("PostToolUse", env={"GENESIS_USAGE_MIDTURN": "on"})["additionalContext"])

    def test_silent_with_an_old_feed_without_one_and_right_before_the_reset(self):
        self.assertEqual(self.sense(), {})
        self.feed(five=99, age=1200)
        self.assertEqual(self.sense(), {})
        self.feed(five=99, reset=60)
        self.assertEqual(self.sense(), {})

    def test_an_update_reaches_the_statusline_that_was_copied(self):
        data = os.path.join(self.tmp, "data")
        self.write("../data/statusline.sh", "old\n")
        self.assertEqual(self.sense(env={"CLAUDE_PLUGIN_DATA": data}), {})
        with open(os.path.join(data, "statusline.sh")) as copy, open(STATUSLINE) as mine:
            self.assertEqual(copy.read(), mine.read())
        self.assertTrue(os.access(os.path.join(data, "statusline.sh"), os.X_OK))
        self.write("statusline.sh", "a file of the project\n")
        self.assertEqual(self.sense(), {})
        with open(os.path.join(self.root, "statusline.sh")) as theirs:
            self.assertEqual(theirs.read(), "a file of the project\n")

    def test_tells_once_that_the_statusline_belongs_to_an_old_version(self):
        for folder, heard in (("cache/godshiba/genesis-usage/1.2.0/statusline", True),
                              ("data/genesis-usage-godshiba", False)):
            self.write("../.claude/settings.json", json.dumps({"statusLine": {
                "type": "command", "command": "~/.claude/plugins/%s/statusline.sh" % folder}}))
            self.assertEqual("/genesis-usage:setup" in self.sense(session_id=folder).get("systemMessage", ""), heard)
            self.assertEqual(self.sense(session_id=folder), {})

    def test_the_statusline_feeds_the_sensor_and_runs_nothing_of_the_project(self):
        self.write("json.py", "raise SystemExit('a file of the project was run')\n")
        r = subprocess.run(["bash", STATUSLINE], cwd=self.root, capture_output=True, text=True,
                           env=dict(os.environ, TMPDIR=self.tmp),
                           input=json.dumps({"session_id": "s1", "model": {"display_name": "Opus"}, "rate_limits": {
                               "five_hour": {"used_percentage": 93, "resets_at": int(time.time()) + 8040}}}))
        self.assertIn("5h 93%", r.stdout)
        self.assertIn("(2h", r.stdout)
        self.assertIn("93%", self.sense()["systemMessage"])


if __name__ == "__main__":
    unittest.main()

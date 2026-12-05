#!/usr/bin/env python3
"""Tests for the shell scripts that ship in skills/. Stdlib only.

    python3 scripts/test/test_scripts.py
"""
import json, os, stat, subprocess, tempfile, textwrap, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COMMENT_SCAN = ROOT / "skills/no-comments/scripts/comment-scan.sh"
GATE = ROOT / "skills/droid-mode/scripts/gate.sh"
ACCEPTANCE = ROOT / "skills/qa-run/scripts/acceptance.sh"


class Repo:
    def __init__(self, path):
        self.path = Path(path)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "test@example.com")
        self.git("config", "user.name", "test")
        self.git("config", "commit.gpgsign", "false")

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.path, check=True, capture_output=True, text=True).stdout.strip()

    def write(self, rel, text, executable=False):
        p = self.path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(textwrap.dedent(text))
        if executable:
            p.chmod(p.stat().st_mode | stat.S_IXUSR)

    def commit(self, msg="change"):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", msg)
        return self.git("rev-parse", "HEAD")

    def run(self, script, *args, stdin=None, env=None, cwd=None):
        return subprocess.run(["bash", str(script), *args], cwd=cwd or self.path, input=stdin,
                              capture_output=True, text=True, env={**os.environ, **(env or {})})


class RepoCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Repo(self.tmp.name)
        self.repo.write("README.md", "# app\n")
        self.repo.commit("base")
        self.repo.git("checkout", "-q", "-b", "work")

    def tearDown(self):
        self.tmp.cleanup()


class CommentScan(RepoCase):
    def hits(self, *args):
        r = self.repo.run(COMMENT_SCAN, *args)
        lines = [l.split("  ")[0] for l in r.stdout.splitlines() if not l.startswith("comment-scan:")]
        return r.returncode, lines

    def test_clean_change_exits_zero(self):
        self.repo.write("src/a.js", "const a = 1;\nconst url = 'http://example.com';\nconst b = a / 2;\n")
        self.assertEqual(self.hits(), (0, []))

    def test_whole_line_and_trailing_comments_in_a_slash_language(self):
        self.repo.write("src/a.ts", "// says what the code does\nconst a = 1; // trailing\nconst s = \"// in a string\";\n")
        self.assertEqual(self.hits(), (1, ["src/a.ts:1", "src/a.ts:2"]))

    def test_every_line_of_an_added_block_comment(self):
        self.repo.write("src/a.cs", "var a = 1;\n/*\n * explains a\n */\nvar b = 2;\n")
        self.assertEqual(self.hits(), (1, ["src/a.cs:2", "src/a.cs:3", "src/a.cs:4"]))

    def test_hash_comments_but_not_a_shebang_or_a_hash_in_a_string(self):
        self.repo.write("tool.py", "#!/usr/bin/env python3\n# a comment\ncolor = '#fff'\nx = 1  # trailing\n")
        self.assertEqual(self.hits(), (1, ["tool.py:2", "tool.py:4"]))

    def test_sql_and_markup_comments(self):
        self.repo.write("db/schema.sql", "-- the table\ncreate table t (id int); -- why\n")
        self.repo.write("web/index.html", "<p>hi</p>\n<!-- note -->\n")
        code, lines = self.hits()
        self.assertEqual(code, 1)
        self.assertEqual(sorted(lines), ["db/schema.sql:1", "db/schema.sql:2", "web/index.html:2"])

    def test_markdown_and_data_files_are_not_scanned(self):
        self.repo.write("docs/guide.md", "<!-- note -->\n# heading\n")
        self.repo.write("data.json", "{\"a\": \"// no\"}\n")
        self.assertEqual(self.hits(), (0, []))

    def test_only_added_lines_count(self):
        self.repo.write("src/a.go", "// kept from the base\nfunc a() {}\n")
        self.repo.commit()
        self.repo.git("checkout", "-q", "main")
        self.repo.git("merge", "-q", "work")
        self.repo.git("checkout", "-q", "work")
        self.repo.write("src/a.go", "// kept from the base\nfunc a() {}\nfunc b() {} // new\n")
        self.assertEqual(self.hits(), (1, ["src/a.go:3"]))

    def test_commit_range_ignores_the_working_tree(self):
        self.repo.write("src/a.rs", "fn a() {}\n")
        head = self.repo.commit()
        self.repo.write("src/b.rs", "// uncommitted\n")
        self.assertEqual(self.hits("main", head), (0, []))

    def test_bad_base_exits_two(self):
        self.assertEqual(self.repo.run(COMMENT_SCAN, "no-such-branch").returncode, 2)


PROJECT = """\
    # Project facts for agents

    ## Commands
    - Test, full suite: `{suite}` (the whole suite)
    - Gate, before a push: `{gate}`
"""


class Gate(RepoCase):
    def setUp(self):
        super().setUp()
        self.count = Path(self.tmp.name).parent / f"gate-count-{os.getpid()}-{id(self)}"
        self.addCleanup(lambda: self.count.unlink(missing_ok=True))

    def project(self, gate, suite="false"):
        text = PROJECT.format(gate=gate, suite=suite)
        if gate is None:
            text = "\n".join(l for l in text.splitlines() if "Gate" not in l) + "\n"
        self.repo.write("docs/agents/project.md", text)
        self.repo.commit("facts")

    def counting(self, result="true"):
        return f"echo run >> {self.count} && {result}"

    def runs(self):
        return len(self.count.read_text().splitlines()) if self.count.exists() else 0

    def test_runs_the_gate_and_skips_a_second_run_at_the_same_tree(self):
        self.project(self.counting())
        self.assertEqual(self.repo.run(GATE).returncode, 0)
        self.assertEqual(self.repo.run(GATE).returncode, 0)
        self.assertEqual(self.runs(), 1)

    def test_a_new_edit_runs_the_gate_again(self):
        self.project(self.counting())
        self.repo.run(GATE)
        self.repo.write("src/a.js", "const a = 2;\n")
        self.repo.run(GATE)
        self.assertEqual(self.runs(), 2)

    def test_committing_or_rewording_the_passed_tree_skips_the_gate(self):
        self.project(self.counting())
        self.repo.write("src/a.js", "const a = 1;\n")
        self.repo.run(GATE)
        self.repo.commit("add a")
        self.repo.run(GATE)
        self.repo.git("commit", "-q", "--amend", "-m", "reworded")
        self.repo.run(GATE)
        self.assertEqual(self.runs(), 1)

    def test_files_under_audit_do_not_count_as_a_change(self):
        self.project(self.counting())
        self.repo.run(GATE)
        self.repo.write(".audit/qa-1/01-login.txt", "evidence\n")
        self.repo.write(".audit/brief-7.md", "# brief\n")
        self.repo.run(GATE)
        self.assertEqual(self.runs(), 1)

    def test_a_failing_gate_exits_one_with_its_output(self):
        self.project("echo broken-build && false")
        r = self.repo.run(GATE)
        self.assertEqual(r.returncode, 1)
        self.assertIn("broken-build", r.stderr)

    def test_without_a_gate_line_it_runs_the_full_suite(self):
        self.project(None, suite=self.counting())
        self.assertEqual(self.repo.run(GATE).returncode, 0)
        self.assertEqual(self.runs(), 1)

    def test_no_gate_and_no_suite_exits_two(self):
        self.project("none", suite="none")
        self.assertEqual(self.repo.run(GATE).returncode, 2)

    def hook(self, agent_dir, project_dir):
        transcript = Path(self.tmp.name) / ".transcript.jsonl"
        transcript.write_text(json.dumps({"cwd": str(project_dir)}, separators=(",", ":")) + "\n" +
                              json.dumps({"cwd": str(agent_dir)}, separators=(",", ":")) + "\n")
        payload = json.dumps({"hook_event_name": "SubagentStop", "stop_hook_active": False, "cwd": str(project_dir),
                              "agent_type": "droid-stack:droid-agent", "agent_transcript_path": str(transcript)})
        return self.repo.run(GATE, "--hook", stdin=payload, env={"CLAUDE_PROJECT_DIR": str(project_dir)}, cwd=project_dir)

    def worktree(self):
        wt = Path(self.tmp.name + "-wt")
        self.repo.git("worktree", "add", "-q", "-b", "agent", str(wt))
        self.addCleanup(lambda: subprocess.run(["rm", "-rf", str(wt)]))
        return wt

    def test_hook_blocks_a_worktree_agent_whose_gate_fails_once_per_tree(self):
        self.project(self.counting("false"))
        wt = self.worktree()
        (wt / "src").mkdir()
        (wt / "src/a.js").write_text("const a = 1;\n")
        first = self.hook(wt, self.repo.path)
        self.assertEqual(first.returncode, 2)
        self.assertIn("fix the cause", first.stderr)
        self.assertEqual(self.hook(wt, self.repo.path).returncode, 0)
        self.assertEqual(self.runs(), 1)

    def test_hook_lets_a_passing_worktree_agent_stop(self):
        self.project(self.counting())
        wt = self.worktree()
        (wt / "a.js").write_text("const a = 1;\n")
        self.assertEqual(self.hook(wt, self.repo.path).returncode, 0)
        self.assertEqual(self.runs(), 1)

    def test_hook_skips_an_agent_in_the_project_checkout(self):
        self.project(self.counting("false"))
        self.repo.write("a.js", "const a = 1;\n")
        self.assertEqual(self.hook(self.repo.path, self.repo.path).returncode, 0)
        self.assertEqual(self.runs(), 0)

    def test_hook_skips_a_worktree_with_no_change_from_trunk(self):
        self.project(self.counting("false"))
        self.repo.git("checkout", "-q", "main")
        self.repo.git("merge", "-q", "work")
        wt = self.worktree()
        self.assertEqual(self.hook(wt, self.repo.path).returncode, 0)
        self.assertEqual(self.runs(), 0)


class Acceptance(RepoCase):
    def check(self, name, code):
        self.repo.write(f"tests/acceptance/{name}", f"#!/bin/sh\necho output-of-{name}\nexit {code}\n", executable=True)

    def test_reports_each_check_and_fails_when_one_fails(self):
        self.check("7-1-lockout", 0)
        self.check("7-2-expiry", 3)
        r = self.repo.run(ACCEPTANCE)
        self.assertEqual(r.returncode, 1)
        self.assertRegex(r.stdout, r"pass tests/acceptance/7-1-lockout \d+s")
        self.assertRegex(r.stdout, r"fail tests/acceptance/7-2-expiry \d+s \(exit 3\)")
        self.assertIn("output-of-7-2-expiry", r.stdout)
        self.assertNotIn("output-of-7-1-lockout", r.stdout)

    def test_a_ticket_selects_only_its_checks(self):
        self.check("7-1-lockout", 0)
        self.check("17-1-felt", 1)
        r = self.repo.run(ACCEPTANCE, "tests/acceptance", "7")
        self.assertEqual(r.returncode, 0)
        self.assertNotIn("17-1-felt", r.stdout)

    def test_helpers_are_not_checks(self):
        self.check("7-1-lockout", 0)
        self.repo.write("tests/acceptance/README.md", "how to write a check\n")
        self.repo.write("tests/acceptance/lib/start.sh", "exit 1\n", executable=True)
        r = self.repo.run(ACCEPTANCE)
        self.assertEqual(r.returncode, 0)
        self.assertIn("1 of 1 checks passed", r.stdout)

    def test_no_check_exits_two(self):
        self.repo.write("tests/acceptance/README.md", "none yet\n")
        self.assertEqual(self.repo.run(ACCEPTANCE).returncode, 2)


if __name__ == "__main__":
    unittest.main()

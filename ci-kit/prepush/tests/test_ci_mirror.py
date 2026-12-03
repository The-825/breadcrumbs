import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREPUSH = HERE.parent
sys.path.insert(0, str(PREPUSH))

import ci_mirror as m  # noqa: E402

CTX = {
    "github.base_ref": "main",
    "github.event.pull_request.base.ref": "main",
    "github.head_ref": "feature",
    "github.event_name": "pull_request",
    "github.workspace": "/w",
    "runner.temp": "/t",
}


def never(rt, floor=None):
    return None, None


WORKFLOW = """\
name: CI
on:
  pull_request:
    branches: [main]
  push:
    branches: [main]
jobs:
  checks:
    runs-on: ubuntu-latest
    env:
      LEVEL: strict
    steps:
      - uses: actions/checkout@v4
      - name: Install
        run: |
          npm ci --ignore-scripts
          echo hello
      - name: Lint   # trailing comment
        run: python3 -m unittest discover -s tests
        working-directory: sub
      - name: Only on PRs
        if: github.event_name == 'pull_request'
        run: echo "$BASE_REF"
        env:
          BASE_REF: ${{ github.base_ref }}
      - name: Only on push
        if: github.event_name == 'push'
        run: echo never
      - name: Secretive
        run: |
          curl -H "x: ${{ secrets.TOKEN }}" example.invalid
      - name: Opaque condition
        if: steps.cache.outputs.hit != 'true'
        run: echo cache
      - name: Talks to GitHub
        run: gh api repos/x/y
      - name: Browser
        run: npx playwright test
      - name: Audit
        run: npm audit --omit=dev
  services-job:
    runs-on: ubuntu-latest
    services:
      db:
        image: postgres
    steps:
      - run: echo db
  windows-job:
    runs-on: windows-latest
    steps:
      - run: echo win
"""


class MiniYamlTests(unittest.TestCase):
    def test_workflow_shape(self):
        doc = m._MiniYaml(WORKFLOW).parse()
        self.assertEqual("CI", doc["name"])
        self.assertEqual(["main"], doc["on"]["pull_request"]["branches"])
        steps = doc["jobs"]["checks"]["steps"]
        self.assertEqual("actions/checkout@v4", steps[0]["uses"])
        self.assertEqual("npm ci --ignore-scripts\necho hello\n", steps[1]["run"])
        self.assertEqual("Lint", steps[2]["name"])
        self.assertEqual("sub", steps[2]["working-directory"])
        self.assertEqual({"BASE_REF": "${{ github.base_ref }}"}, steps[3]["env"])

    def test_matches_pyyaml_when_available(self):
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML not installed")
        mine = m._MiniYaml(WORKFLOW).parse()
        theirs = yaml.safe_load(WORKFLOW)
        theirs["on"] = theirs.pop(True, theirs.get("on"))
        self.assertEqual(theirs, mine)

    def test_flow_collections_and_block_chomping(self):
        doc = m._MiniYaml("a: [x, 'y z', 3]\nb: {k: v}\nc: |-\n  one\n  two\nd: |\n  three\n").parse()
        self.assertEqual(["x", "y z", 3], doc["a"])
        self.assertEqual({"k": "v"}, doc["b"])
        self.assertEqual("one\ntwo", doc["c"])
        self.assertEqual("three\n", doc["d"])


class PlanTests(unittest.TestCase):
    def plan(self, text=WORKFLOW, **kw):
        return m.build_plan({"ci.yml": m._MiniYaml(text).parse()}, CTX, runtimes=never, **kw)

    def test_runs_what_it_can_and_names_every_skip(self):
        steps, skipped, setup = self.plan()
        self.assertEqual(
            ["Install", "Lint", "Only on PRs"], [s.name for s in steps],
        )
        reasons = {k.split("::")[-1]: why for k, why in skipped}
        self.assertIn("needs secrets", reasons["Secretive"])
        self.assertIn("cannot be evaluated", reasons["Opaque condition"])
        self.assertIn("GitHub", reasons["Talks to GitHub"])
        self.assertIn("browser", reasons["Browser"])
        self.assertIn("advisory", reasons["Audit"])
        self.assertIn("services", reasons["services-job"])
        self.assertIn("not Linux", reasons["windows-job"])
        self.assertNotIn("Only on push", reasons)

    def test_install_lines_are_setup_not_verification(self):
        steps, _, setup = self.plan()
        install = steps[0]
        self.assertEqual("echo hello", install.script.strip())
        self.assertEqual([("npm ci --ignore-scripts", "")], setup)

    def test_env_and_workdir_are_substituted(self):
        steps, _, _ = self.plan()
        self.assertEqual("strict", steps[1].env["LEVEL"])
        self.assertEqual("sub", steps[1].workdir)
        self.assertEqual("main", steps[2].env["BASE_REF"])

    def test_workflow_not_triggered_by_pull_request_is_ignored(self):
        steps, skipped, _ = self.plan("on: push\njobs:\n  j:\n    runs-on: ubuntu-latest\n    steps:\n      - run: echo x\n")
        self.assertEqual(([], []), (steps, skipped))

    def test_branch_filter_must_match_base(self):
        text = "on:\n  pull_request:\n    branches: [release]\njobs:\n  j:\n    runs-on: ubuntu-latest\n    steps:\n      - run: echo x\n"
        self.assertEqual([], self.plan(text)[0])

    def test_override_file_skip_is_reported(self):
        steps, skipped, _ = self.plan(overrides={"skip": ["::Lint$"]})
        self.assertNotIn("Lint", [s.name for s in steps])
        self.assertTrue(any("Lint" in k and m.OVERRIDE_FILE in why for k, why in skipped))

    def test_step_after_skipped_system_install_is_not_run(self):
        text = (
            "on: pull_request\njobs:\n  j:\n    runs-on: ubuntu-latest\n    steps:\n"
            "      - name: Tooling\n        run: sudo apt-get install -y thing\n"
            "      - name: Use it\n        run: thing --check\n"
        )
        steps, skipped, _ = self.plan(text)
        self.assertEqual([], steps)
        self.assertTrue(any("depends on skipped step" in why for _, why in skipped))

    def test_runtime_floor_skips_only_steps_that_use_the_runtime(self):
        text = (
            "on: pull_request\njobs:\n  j:\n    runs-on: ubuntu-latest\n    steps:\n"
            "      - uses: actions/setup-node@v4\n        with:\n          node-version: 24\n"
            "      - name: Node step\n        run: npm test\n"
            "      - name: Shell step\n        run: echo fine\n"
        )
        steps, skipped, _ = m.build_plan({"ci.yml": m._MiniYaml(text).parse()}, CTX,
                                         runtimes=lambda rt, floor=None: ((22, 0), None))
        self.assertEqual(["Shell step"], [s.name for s in steps])
        self.assertTrue(any("node 24 needed, 22 installed" in why for _, why in skipped))

    def test_pinned_toolchain_is_put_on_path(self):
        text = (
            "on: pull_request\njobs:\n  j:\n    runs-on: ubuntu-latest\n    steps:\n"
            "      - uses: actions/setup-node@v4\n        with:\n          node-version: 24\n"
            "      - run: npm test\n"
        )
        steps, _, _ = m.build_plan({"ci.yml": m._MiniYaml(text).parse()}, CTX,
                                   runtimes=lambda rt, floor=None: ((24, 0), "/pinned/bin"))
        self.assertTrue(steps[0].env["PATH"].startswith("/pinned/bin"))


class ConditionTests(unittest.TestCase):
    def test_decidable_conditions(self):
        self.assertTrue(m.eval_condition(None, CTX))
        self.assertTrue(m.eval_condition("${{ github.event_name == 'pull_request' }}", CTX))
        self.assertFalse(m.eval_condition("github.event_name != 'pull_request'", CTX))
        self.assertTrue(m.eval_condition("success() && github.event_name == 'pull_request'", CTX))

    def test_unknown_condition_is_unsupported_not_true(self):
        with self.assertRaises(m.Unsupported):
            m.eval_condition("needs.build.result == 'success'", CTX)


def sh(cwd, *args, env=None, check=True):
    full = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
                GIT_COMMITTER_EMAIL="t@t", GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null")
    full.update(env or {})
    return subprocess.run(args, cwd=cwd, env=full, capture_output=True, text=True, check=check)


CI = "on: pull_request\njobs:\n  j:\n    runs-on: ubuntu-latest\n    steps:\n      - name: Gate\n        run: %s\n"


class HookEndToEnd(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.remote = root / "remote.git"
        self.repo = root / "work"
        sh(root, "git", "init", "-q", "--bare", "-b", "main", str(self.remote))
        sh(root, "git", "clone", "-q", str(self.remote), str(self.repo))
        sh(self.repo, "git", "checkout", "-q", "-b", "main")
        self.write_ci("echo base")
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-q", "-m", "base")
        sh(self.repo, "git", "push", "-q", "origin", "main")
        sh(self.repo, "git", "remote", "set-head", "origin", "main")
        hook = self.repo / ".git" / "hooks" / "pre-push"
        hook.write_text('#!/bin/sh\nexec "%s" "$@"\n' % (PREPUSH / "pre-push"))
        hook.chmod(0o755)
        sh(self.repo, "git", "checkout", "-q", "-b", "claude/feature")

    def tearDown(self):
        self.tmp.cleanup()

    def write_ci(self, command):
        wf = self.repo / ".github" / "workflows"
        wf.mkdir(parents=True, exist_ok=True)
        (wf / "ci.yml").write_text(CI % command)

    def commit_and_push(self, command, **kw):
        self.write_ci(command)
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-q", "-m", "change")
        return sh(self.repo, "git", "push", "origin", "claude/feature", check=False, **kw)

    def remote_has_branch(self):
        out = sh(self.repo, "git", "ls-remote", "--heads", "origin", "claude/feature").stdout
        return "claude/feature" in out

    def test_failing_ci_step_blocks_the_push(self):
        r = self.commit_and_push("exit 3")
        self.assertNotEqual(0, r.returncode)
        self.assertIn("FAILED", r.stdout + r.stderr)
        self.assertIn("push blocked", r.stdout + r.stderr)
        self.assertFalse(self.remote_has_branch())

    def test_passing_ci_step_lets_the_push_through(self):
        r = self.commit_and_push("test -f .github/workflows/ci.yml")
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("1 passed, 0 FAILED", r.stdout + r.stderr)
        self.assertTrue(self.remote_has_branch())

    def test_bypass_is_loud_and_checks_nothing(self):
        r = self.commit_and_push("exit 3", env={"PREPUSH_CI_SKIP": "1"})
        self.assertEqual(0, r.returncode)
        self.assertIn("BYPASSED", r.stdout + r.stderr)

    def test_snapshot_is_removed_after_the_run(self):
        self.commit_and_push("exit 3")
        self.assertEqual([], [p for p in os.listdir(self.tmp.name) if p.startswith("prepush-ci-")])
        self.assertNotIn("prepush-ci", sh(self.repo, "git", "worktree", "list").stdout)

    def test_pushed_commit_is_tested_with_the_base_branch_merged_in(self):
        # main gains a file after the branch point; the step passes only on the merged tree.
        sh(self.repo, "git", "checkout", "-q", "main")
        (self.repo / "from_main.txt").write_text("x")
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-q", "-m", "main moves")
        sh(self.repo, "git", "push", "-q", "origin", "main")
        sh(self.repo, "git", "checkout", "-q", "claude/feature")
        r = self.commit_and_push("test -f from_main.txt")
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)

    def test_host_secrets_do_not_reach_pr_steps(self):
        env = dict(os.environ, CANARY_API_TOKEN="canary-secret", GH_TOKEN="gh-secret")
        r = self.commit_and_push('test -z "$CANARY_API_TOKEN" && test -z "$GH_TOKEN"', env=env)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)

    def test_home_is_a_scratch_dir_not_the_real_one(self):
        real = os.path.expanduser("~")
        r = self.commit_and_push('test "$HOME" != "%s" && test -d "$HOME"' % real)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)

    def test_pass_env_opt_in_forwards_a_named_variable(self):
        env = dict(os.environ, CANARY_API_TOKEN="canary-secret", PREPUSH_CI_PASS_ENV="CANARY_API_TOKEN")
        r = self.commit_and_push('test "$CANARY_API_TOKEN" = canary-secret', env=env)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)

    def test_a_step_whose_tool_refuses_root_does_not_block_a_root_shell(self):
        if not m._is_root():
            self.skipTest("needs a root shell")
        r = self.commit_and_push('if [ "$(id -u)" = 0 ]; then echo "tool cannot be run as root" >&2; exit 1; fi')
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("0 passed, 0 FAILED, 1 skipped", r.stdout + r.stderr)
        self.assertIn("CI covers it", r.stdout + r.stderr)
        self.assertTrue(self.remote_has_branch())

    def big_change(self):
        (self.repo / "feature.txt").write_text("line\n" * 40)
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-q", "-m", "feature")
        return sh(self.repo, "git", "push", "origin", "claude/feature", check=False)

    def record_review(self, reviewer="peer"):
        return sh(self.repo, sys.executable, str(PREPUSH / "review_gate.py"), "record",
                  "--reviewer", reviewer, "--session", "test-run", "--verdict", "clean", check=False)

    def test_large_agent_branch_push_needs_an_independent_review(self):
        r = self.big_change()
        self.assertNotEqual(0, r.returncode)
        self.assertIn("no independent review", r.stdout + r.stderr)
        self.assertFalse(self.remote_has_branch())

    def test_receipt_for_the_exact_tree_lets_the_push_through(self):
        (self.repo / "feature.txt").write_text("line\n" * 40)
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-q", "-m", "feature")
        self.assertEqual(0, self.record_review().returncode)
        r = sh(self.repo, "git", "push", "origin", "claude/feature", check=False)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertTrue(self.remote_has_branch())

    def test_code_changed_after_the_review_needs_a_new_review(self):
        (self.repo / "feature.txt").write_text("line\n" * 40)
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-q", "-m", "feature")
        self.record_review()
        (self.repo / "feature.txt").write_text("line\n" * 41)
        sh(self.repo, "git", "commit", "-q", "-am", "tweak")
        r = sh(self.repo, "git", "push", "origin", "claude/feature", check=False)
        self.assertNotEqual(0, r.returncode)
        self.assertIn("no independent review", r.stdout + r.stderr)

    def test_review_bypass_is_loud(self):
        (self.repo / "feature.txt").write_text("line\n" * 40)
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-q", "-m", "feature")
        r = sh(self.repo, "git", "push", "origin", "claude/feature", check=False, env={"PREPUSH_REVIEW_SKIP": "1"})
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("BYPASSED by PREPUSH_REVIEW_SKIP", r.stdout + r.stderr)

    def test_non_agent_branch_is_not_gated(self):
        sh(self.repo, "git", "checkout", "-q", "-b", "jovan/hand-edit")
        (self.repo / "feature.txt").write_text("line\n" * 40)
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-q", "-m", "feature")
        r = sh(self.repo, "git", "push", "origin", "jovan/hand-edit", check=False)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)

    def test_a_pr_cannot_switch_off_its_own_review(self):
        (self.repo / ".prepush-ci.json").write_text('{"review": "off"}')
        (self.repo / "feature.txt").write_text("line\n" * 40)
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-q", "-m", "feature plus self-exemption")
        r = sh(self.repo, "git", "push", "origin", "claude/feature", check=False)
        self.assertNotEqual(0, r.returncode)
        self.assertIn("no independent review", r.stdout + r.stderr)

    def commit_big(self):
        (self.repo / "feature.txt").write_text("line\n" * 40)
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-q", "-m", "feature")

    def test_small_diff_needs_no_review(self):
        (self.repo / "tiny.txt").write_text("a\nb\n")
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-q", "-m", "tiny")
        r = sh(self.repo, "git", "push", "origin", "claude/feature", check=False)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)

    def test_unmeasurable_diff_blocks_instead_of_passing(self):
        self.commit_big()
        sh(self.repo, "git", "remote", "rename", "origin", "upstream")
        sh(self.repo, "git", "update-ref", "-d", "refs/remotes/upstream/main")
        r = sh(self.repo, "git", "push", "upstream", "claude/feature", check=False)
        self.assertNotEqual(0, r.returncode)
        self.assertIn("could not be measured", r.stdout + r.stderr)

    def test_same_commit_pushed_to_two_refs_is_gated_on_the_agent_ref(self):
        self.commit_big()
        r = sh(self.repo, "git", "push", "origin", "HEAD:tmp/x", "HEAD:claude/feature", check=False)
        self.assertNotEqual(0, r.returncode)
        self.assertIn("no independent review", r.stdout + r.stderr)

    def test_blocked_message_names_the_exact_sha_to_record(self):
        self.commit_big()
        head = sh(self.repo, "git", "rev-parse", "HEAD").stdout.strip()
        r = sh(self.repo, "git", "push", "origin", "claude/feature", check=False)
        self.assertIn("--sha %s" % head, r.stdout + r.stderr)

    def test_review_survives_a_rebase_onto_a_newer_base(self):
        self.commit_big()
        self.record_review()
        sh(self.repo, "git", "checkout", "-q", "main")
        (self.repo / "from_main.txt").write_text("x")
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-q", "-m", "main moves")
        sh(self.repo, "git", "push", "-q", "origin", "main")
        sh(self.repo, "git", "checkout", "-q", "claude/feature")
        sh(self.repo, "git", "rebase", "-q", "main")
        r = sh(self.repo, "git", "push", "origin", "claude/feature", check=False)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)

    def test_whitespace_change_after_review_voids_it(self):
        (self.repo / "m.py").write_text("if x:\n    a = 1\n    b = 2\n" + "# pad\n" * 20)
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-q", "-m", "m")
        self.record_review()
        (self.repo / "m.py").write_text("if x:\n    a = 1\nb = 2\n" + "# pad\n" * 20)
        sh(self.repo, "git", "commit", "-q", "-am", "dedent")
        r = sh(self.repo, "git", "push", "origin", "claude/feature", check=False)
        self.assertNotEqual(0, r.returncode)
        self.assertIn("no independent review", r.stdout + r.stderr)

    def test_forced_diff_color_does_not_collapse_every_review_into_one(self):
        sh(self.repo, "git", "config", "color.ui", "always")
        (self.repo / "a.txt").write_text("a\n" * 40)
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-q", "-m", "a")
        self.assertEqual(0, self.record_review().returncode)
        (self.repo / "b.txt").write_text("b\n" * 40)
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-q", "-m", "b")
        r = sh(self.repo, "git", "push", "origin", "claude/feature", check=False)
        self.assertNotEqual(0, r.returncode)
        self.assertIn("no independent review", r.stdout + r.stderr)

    def test_non_utf8_content_can_be_reviewed_and_pushed(self):
        (self.repo / "latin.txt").write_bytes(b"caf\xe9\n" * 30)
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-q", "-m", "latin")
        blocked = sh(self.repo, "git", "push", "origin", "claude/feature", check=False)
        self.assertIn("no independent review", blocked.stdout + blocked.stderr)
        self.assertNotIn("Traceback", blocked.stderr)
        self.assertEqual(0, self.record_review().returncode)
        r = sh(self.repo, "git", "push", "origin", "claude/feature", check=False)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)

    def test_crlf_conversion_after_review_voids_it(self):
        (self.repo / "run.sh").write_bytes(b"echo hi\n" * 20)
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-q", "-m", "run")
        self.record_review()
        (self.repo / "run.sh").write_bytes(b"echo hi\r\n" * 20)
        sh(self.repo, "git", "commit", "-q", "-am", "crlf")
        r = sh(self.repo, "git", "push", "origin", "claude/feature", check=False)
        self.assertNotEqual(0, r.returncode)
        self.assertIn("no independent review", r.stdout + r.stderr)

    def commit_big_as(self, name="t", trailer=""):
        (self.repo / "feature.txt").write_text("line\n" * 40)
        sh(self.repo, "git", "add", "-A")
        msg = "feature\n\n" + trailer if trailer else "feature"
        sh(self.repo, "git", "-c", "user.name=" + name, "-c", "user.email=" + name + "@x", "commit", "-q",
           "--author", "%s <%s@x>" % (name, name), "-m", msg)

    def read_log(self):
        out = sh(self.repo, sys.executable, str(PREPUSH / "review_gate.py"), "log", "-n", "50", check=False)
        return out.stdout

    def test_a_fresh_reviewer_agent_records_without_a_human_and_is_logged(self):
        self.commit_big_as("t")
        r = sh(self.repo, sys.executable, str(PREPUSH / "review_gate.py"), "record", "--reviewer",
               "reviewer-agent", "--kind", "agent", "--session", "run-42", "--verdict", "clean", check=False)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        p = sh(self.repo, "git", "push", "origin", "claude/feature", check=False)
        self.assertEqual(0, p.returncode, p.stdout + p.stderr)
        self.assertIn("reviewed by reviewer-agent (agent)", p.stdout + p.stderr)
        log = self.read_log()
        self.assertIn("recorded", log)
        self.assertIn("reviewer-agent (agent)", log)
        self.assertIn("run-42", log)

    def test_the_author_cannot_record_its_own_review(self):
        self.commit_big_as("t")
        r = self.record_review(reviewer="T")
        self.assertNotEqual(0, r.returncode)
        self.assertIn("cannot record this review", r.stdout + r.stderr)
        p = sh(self.repo, "git", "push", "origin", "claude/feature", check=False)
        self.assertNotEqual(0, p.returncode)
        self.assertIn("refused", self.read_log())

    def test_the_agent_trailer_name_cannot_review_its_own_commit(self):
        self.commit_big_as("t", trailer="Agent: claude")
        r = self.record_review(reviewer="Claude")
        self.assertNotEqual(0, r.returncode)
        self.assertEqual(0, self.record_review(reviewer="claude-reviewer").returncode)

    def test_an_agent_reviewer_without_a_session_id_is_refused(self):
        self.commit_big_as("t")
        r = sh(self.repo, sys.executable, str(PREPUSH / "review_gate.py"), "record", "--reviewer",
               "reviewer-agent", "--verdict", "clean", check=False)
        self.assertNotEqual(0, r.returncode)
        self.assertIn("--session", r.stdout + r.stderr)
        self.assertIn("refused", self.read_log())

    def test_a_vague_reviewer_name_is_refused(self):
        self.commit_big_as("t")
        for name in ("self", "me", "Reviewer", " "):
            self.assertNotEqual(0, self.record_review(reviewer=name).returncode, name)

    def test_findings_are_logged_with_the_reviewer_and_make_no_receipt(self):
        self.commit_big_as("t")
        r = sh(self.repo, sys.executable, str(PREPUSH / "review_gate.py"), "record", "--reviewer",
               "reviewer-agent", "--session", "r-1", "--verdict", "findings", check=False)
        self.assertNotEqual(0, r.returncode)
        self.assertIn("findings", self.read_log())
        p = sh(self.repo, "git", "push", "origin", "claude/feature", check=False)
        self.assertNotEqual(0, p.returncode)

    def test_a_pure_rename_is_counted_as_small(self):
        sh(self.repo, "git", "checkout", "-q", "main")
        (self.repo / "old.txt").write_text("line\n" * 40)
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-q", "-m", "old")
        sh(self.repo, "git", "push", "-q", "origin", "main")
        sh(self.repo, "git", "checkout", "-q", "claude/feature")
        sh(self.repo, "git", "merge", "-q", "main")
        sh(self.repo, "git", "mv", "old.txt", "new.txt")
        sh(self.repo, "git", "commit", "-q", "-m", "rename")
        r = sh(self.repo, "git", "push", "origin", "claude/feature", check=False)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)

    def test_ci_skip_does_not_skip_the_review_gate(self):
        self.commit_big()
        r = sh(self.repo, "git", "push", "origin", "claude/feature", check=False, env={"PREPUSH_CI_SKIP": "1"})
        self.assertNotEqual(0, r.returncode)
        self.assertIn("no independent review", r.stdout + r.stderr)

    def test_a_pushed_step_cannot_write_its_own_receipt(self):
        gate = PREPUSH / "review_gate.py"
        self.write_ci('%s record --reviewer self --verdict clean --sha HEAD' % ("python3 " + str(gate)))
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-q", "-m", "ci writes receipt")
        (self.repo / "feature.txt").write_text("line\n" * 40)
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-q", "-m", "feature")
        r = sh(self.repo, "git", "push", "origin", "claude/feature", check=False)
        self.assertNotEqual(0, r.returncode)
        self.assertIn("no independent review", r.stdout + r.stderr)

    def test_base_branch_can_turn_the_review_off(self):
        sh(self.repo, "git", "checkout", "-q", "main")
        (self.repo / ".prepush-ci.json").write_text('{"review": "off"}')
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-q", "-m", "opt out")
        sh(self.repo, "git", "push", "-q", "origin", "main", check=False)
        sh(self.repo, "git", "checkout", "-q", "claude/feature")
        sh(self.repo, "git", "merge", "-q", "main")
        r = self.big_change()
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)

    def test_direct_push_to_base_is_reported_not_checked(self):
        sh(self.repo, "git", "checkout", "-q", "main")
        (self.repo / "x.txt").write_text("x")
        sh(self.repo, "git", "add", "-A")
        sh(self.repo, "git", "commit", "-q", "-m", "direct")
        r = sh(self.repo, "git", "push", "origin", "main", check=False)
        self.assertEqual(0, r.returncode, r.stdout + r.stderr)
        self.assertIn("NOTHING was checked", r.stdout + r.stderr)


class RootRefusalTests(unittest.TestCase):
    def run_step(self, script, is_root):
        step = m.Step("ci.yml", "j", "Gate", script, {}, "", "bash")
        saved, m._is_root = m._is_root, (lambda: is_root)
        try:
            with tempfile.TemporaryDirectory() as tmp:
                snap = os.path.join(tmp, "tree")
                os.mkdir(snap)
                return m.run_step(step, snap, m.scrubbed_env(tmp))[:2]
        finally:
            m._is_root = saved

    SHY = 'echo "initdb: error: cannot be run as root" >&2; exit 1'

    def test_a_tool_refusing_root_under_a_root_shell_is_skipped_with_the_reason(self):
        status, why = self.run_step(self.SHY, is_root=True)
        self.assertEqual("SKIPPED", status)
        self.assertIn("refuses to run as root", why)
        self.assertIn("not verified", why)

    def test_the_same_message_from_a_non_root_shell_is_a_real_failure(self):
        self.assertEqual(("FAILED", "exit 1"), self.run_step(self.SHY, is_root=False))

    def test_an_ordinary_failure_under_a_root_shell_still_fails(self):
        self.assertEqual(("FAILED", "exit 3"), self.run_step("echo 2 tests failed; exit 3", is_root=True))

    def test_a_passing_step_that_mentions_the_refusal_is_still_passed(self):
        self.assertEqual(("PASSED", ""), self.run_step('echo "note: cannot be run as root"', is_root=True))

    def test_refusal_wording_is_recognised_and_ordinary_failures_are_not(self):
        for line in ("initdb: error: cannot be run as root", "pg_ctl: cannot be run as root",
                     '"root" execution of the PostgreSQL server is not permitted',
                     "Running as root without --no-sandbox is not supported"):
            self.assertTrue(m.REFUSES_ROOT.search(line), line)
        self.assertFalse(m.REFUSES_ROOT.search("AssertionError: expected root node to be a div"))


class InstallerTests(unittest.TestCase):
    def test_install_is_idempotent_and_respects_foreign_hooks(self):
        with tempfile.TemporaryDirectory() as tmp:
            home, work = Path(tmp) / "home", Path(tmp) / "work"
            home.mkdir()
            work.mkdir()
            env = {"HOME": str(home), "PREPUSH_CI_HOME": str(home / "share"), "GIT_CONFIG_GLOBAL": str(home / ".gitconfig")}
            for name in ("plain", "foreign", "own-hooks-path"):
                sh(work, "git", "init", "-q", name, env=env)
            foreign = work / "foreign" / ".git" / "hooks" / "pre-push"
            foreign.write_text("#!/bin/sh\nexit 0\n")
            sh(work / "own-hooks-path", "git", "config", "core.hooksPath", ".githooks", env=env)
            for _ in range(2):
                sh(work, "sh", str(PREPUSH / "install.sh"), "plain", "foreign", "own-hooks-path", env=env)
            shim = (work / "plain" / ".git" / "hooks" / "pre-push").read_text()
            self.assertIn("prepush-ci shim", shim)
            self.assertEqual("#!/bin/sh\nexit 0\n", foreign.read_text())
            self.assertFalse((work / "own-hooks-path" / ".git" / "hooks" / "pre-push").exists())
            self.assertTrue((home / "share" / "git-template" / "hooks" / "pre-push").exists())
            sh(work, "git", "init", "-q", "later", env=env)
            self.assertTrue((work / "later" / ".git" / "hooks" / "pre-push").exists())


if __name__ == "__main__":
    unittest.main()

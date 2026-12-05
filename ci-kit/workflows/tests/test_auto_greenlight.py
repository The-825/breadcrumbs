"""Rules for auto_greenlight.py: only provably safe agent PRs get the label."""

import importlib.util
import json
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("auto_greenlight", ROOT / "auto_greenlight.py")
ag = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ag)

HEAD = "a" * 40
REPO = {"full_name": "o/r"}


def pr(**kw):
    base = {"draft": False, "labels": [], "mergeable_state": "clean",
            "head": {"ref": "claude/x", "sha": HEAD, "repo": REPO},
            "base": {"ref": "main", "repo": REPO}}
    base.update(kw)
    return base


def codex(code_sha=HEAD, status="completed", unresolved=False, sec_sha=None, **code_fields):
    state = {"code_review": {"commit_sha": code_sha, "status": status, "has_unresolved_findings": unresolved},
             "security_review": {"commit_sha": sec_sha, "status": "completed" if sec_sha else None,
                                 "has_unresolved_findings": None}}
    state["code_review"].update(code_fields)
    return review_comment(state)


def review_comment(state):
    body = "<!-- codex-review-state:v1 " + json.dumps(state).replace("{", "&#123;").replace("}", "&#125;") + " -->"
    return [{"user": {"login": ag.CODEX_BOT}, "body": body}]


GREEN = [{"name": "Syntax checks", "status": "completed", "conclusion": "success"},
         {"name": "automerge", "status": "completed", "conclusion": "failure"}]
FILES = [{"filename": "src/app.js", "status": "modified"}]


def run(p=None, runs=GREEN, comments=None, files=FILES):
    return ag.decide(p or pr(), runs, codex() if comments is None else comments, files,
                     ["claude/", "codex/"], "main", "ship-it")


class AutoGreenlightTests(unittest.TestCase):
    def test_safe_pr_is_labeled(self):
        self.assertEqual(run(), (True, "safe"))

    def test_codex_branch_is_eligible(self):
        p = pr(); p["head"]["ref"] = "codex/y"
        self.assertTrue(run(p)[0])

    def test_blockers(self):
        cases = {
            "draft": pr(draft=True),
            "labeled": pr(labels=[{"name": "ship-it"}]),
            "conflict": pr(mergeable_state="dirty"),
            "unknown": pr(mergeable_state="unknown"),
            "base": pr(base={"ref": "staging", "repo": REPO}),
            "human branch": pr(head={"ref": "feature/x", "sha": HEAD, "repo": REPO}),
            "fork": pr(head={"ref": "claude/x", "sha": HEAD, "repo": {"full_name": "fork/r"}}),
        }
        for name, p in cases.items():
            with self.subTest(name):
                self.assertFalse(run(p)[0])

    def test_checks_must_be_green(self):
        self.assertFalse(run(runs=[])[0])
        self.assertFalse(run(runs=[{"name": "ci", "status": "in_progress"}])[0])
        self.assertFalse(run(runs=[{"name": "ci", "status": "completed", "conclusion": "failure"}])[0])

    def test_codex_must_be_clean_on_head(self):
        self.assertEqual(run(comments=[])[1], "codex review none")
        self.assertEqual(run(comments=codex(code_sha="b" * 40))[1], "codex review stale")
        self.assertEqual(run(comments=codex(status="running"))[1], "codex review running")
        self.assertEqual(run(comments=codex(unresolved=True))[1], "codex review findings")

    def test_security_only_review_cannot_authorize(self):
        for unresolved in (False, None):
            with self.subTest(unresolved=unresolved):
                comments = review_comment({"security_review": {
                    "commit_sha": HEAD, "status": "completed", "has_unresolved_findings": unresolved}})
                self.assertEqual(run(comments=comments), (False, "codex review none"))

    def test_code_review_requires_explicit_false(self):
        state = {"code_review": {"commit_sha": HEAD, "status": "completed"}}
        self.assertEqual(run(comments=review_comment(state)), (False, "codex review inconclusive"))
        for unresolved in (None, 0, ""):
            with self.subTest(unresolved=unresolved):
                self.assertEqual(run(comments=codex(unresolved=unresolved)),
                                 (False, "codex review inconclusive"))
        self.assertEqual(run(comments=codex(has_any_findings=True)), (True, "safe"))
        self.assertEqual(run(comments=codex(sec_sha="b" * 40)), (True, "safe"))

    def test_supplemental_security_review_can_block(self):
        for status, unresolved, verdict in (("pending", None, "running"), ("completed", True, "findings")):
            with self.subTest(status=status, unresolved=unresolved):
                comments = codex() + review_comment({"security_review": {
                    "commit_sha": "b" * 40, "status": status, "has_unresolved_findings": unresolved}})
                self.assertEqual(run(comments=comments), (False, f"codex review {verdict}"))

    def test_operator_only_paths(self):
        for name in (".github/workflows/ci.yml", "netlify.toml", "db/migrations/001.sql",
                     "package.json", "scripts/deploy.sh", ".env.local", "AGENTS.md", "CLAUDE.md"):
            with self.subTest(name):
                self.assertFalse(run(files=[{"filename": name, "status": "modified"}])[0])
        self.assertFalse(run(files=[{"filename": "a.md", "status": "removed"}])[0])
        self.assertFalse(run(files=[{"filename": "a.md", "status": "renamed"}])[0])

    def test_ignores_untrusted_codex_lookalike(self):
        fake = codex()
        fake[0]["user"]["login"] = "someone"
        self.assertFalse(run(comments=fake)[0])


class HeadRecheckTests(unittest.TestCase):
    """A push that lands while the script evaluates must not keep the label."""

    def run_main(self, head_after_label):
        from unittest import mock
        state = {"labeled": False}
        clean = codex()

        def fake_json(path):
            if path == "repos/o/r":
                return {"default_branch": "main"}
            if path.endswith("/pulls/7"):
                p = pr(state="open")
                if state["labeled"]:
                    p["head"]["sha"] = head_after_label
                return p
            if "check-runs" in path:
                return [{"name": "ci", "status": "completed", "conclusion": "success"}]
            if "/comments" in path:
                return clean
            if "/files" in path:
                return [{"filename": "src/a.py", "status": "modified"}]
            raise AssertionError(path)

        calls = []

        def fake_run(cmd, **kw):
            calls.append(cmd)
            if "POST" in cmd:
                state["labeled"] = True
            return mock.Mock(stdout="", returncode=0)

        env = {"REPO": "o/r", "APPROVAL_LABEL": "greenlight", "ONLY_PR": "7",
               "AGENT_PREFIX": "claude/", "MERGE_GATE_WORKFLOW": "automerge.yml"}
        with mock.patch.object(ag, "gh_json", fake_json), \
                mock.patch.object(ag.subprocess, "run", fake_run), \
                mock.patch.dict(ag.os.environ, env, clear=False):
            ag.os.environ.pop("GITHUB_STEP_SUMMARY", None)
            ag.main()
        return calls

    def test_unchanged_head_keeps_label_and_nudges_gate(self):
        calls = self.run_main(HEAD)
        self.assertFalse(any("DELETE" in c for c in calls))
        self.assertTrue(any("workflow" in c for c in calls))

    def test_moved_head_withdraws_label_and_skips_gate(self):
        calls = self.run_main("b" * 40)
        self.assertTrue(any("DELETE" in c for c in calls))
        self.assertFalse(any("workflow" in c for c in calls))


if __name__ == "__main__":
    unittest.main()

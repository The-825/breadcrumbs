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


def codex(code_sha=HEAD, status="completed", unresolved=False, sec_sha=None):
    state = {"code_review": {"commit_sha": code_sha, "status": status, "has_unresolved_findings": unresolved},
             "security_review": {"commit_sha": sec_sha, "status": "completed" if sec_sha else None,
                                 "has_unresolved_findings": None}}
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

    def test_security_only_review_must_match_head(self):
        self.assertTrue(run(comments=codex(code_sha=None, sec_sha=HEAD))[0])
        self.assertFalse(run(comments=codex(code_sha=None, sec_sha="b" * 40))[0])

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


if __name__ == "__main__":
    unittest.main()

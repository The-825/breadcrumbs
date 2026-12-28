"""Rules for auto_greenlight.py: only provably safe agent PRs get the label."""

import base64
import datetime
import importlib.util
import json
import pathlib
import re
import unittest
from unittest import mock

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
                     "package.json", "scripts/deploy.sh", ".env.local", "AGENTS.md", "CLAUDE.md",
                     "infra/CLAUDE.md", "packages/x/package.json", "adapter/requirements.txt", "Dockerfile.live", "compose.live.yml",
                     ".claude/skills/x/SKILL.md", ".gitleaks.toml", "_redirects", "site/_redirects", "infra/x/netlify.toml", "AGENTS.override.md", "docs/CLAUDE.local.md", ".claude/hooks/start.sh", ".githooks/pre-push"):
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
            if path.endswith("/labels?per_page=100"):
                return []
            raise AssertionError(path)

        calls = []

        def fake_run(cmd, **kw):
            calls.append(cmd)
            if "POST" in cmd:
                state["labeled"] = True
            return mock.Mock(stdout="", stderr="", returncode=0)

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


RULES = f"# Rules\n\nBe kind.\n\n{ag.LIST_START}\n- D-1: old\n{ag.LIST_END}\n"


class TrialTests(unittest.TestCase):
    """The trial widens the rule only while it runs, and never past the generated list."""

    def evaluate(self, after=RULES.replace("- D-1: old", "- D-1: old\n- D-2: new"), before=RULES, until="2027-01-31",
                 day=15, trial_only="", owner_only="", customer_text="", files=None, states=("clean",)):
        files = files or [{"filename": "AGENTS.md", "status": "modified"}, {"filename": "docs/a.md", "status": "modified"}]
        labeled, seen = [], iter(states)

        def fake_json(path):
            if path == "repos/o/r":
                return {"default_branch": "main"}
            if path.endswith("/pulls/7"):
                return pr(state="open", mergeable_state=next(seen, states[-1]))
            if "/contents/" in path:
                text = before if path.endswith("ref=fork") else after
                return {"content": base64.b64encode(text.encode()).decode()}
            if "/compare/" in path:
                return {"merge_base_commit": {"sha": "fork"}}
            return GREEN if "check-runs" in path else codex() if "/comments" in path else files

        def fake_run(cmd, **kw):
            labeled.extend(c for c in cmd if c.startswith("labels[]"))
            return mock.Mock(stdout="", stderr="", returncode=0)

        clock = mock.Mock(wraps=datetime.datetime)
        clock.now.return_value = datetime.datetime(2027, 1, 1, tzinfo=datetime.timezone.utc) + datetime.timedelta(days=day - 1)
        env = {"REPO": "o/r", "APPROVAL_LABEL": "ship-it", "ONLY_PR": "7", "MERGE_GATE_WORKFLOW": "", "TRIAL_UNTIL": until,
               "TRIAL_ZONE": "America/Los_Angeles", "TRIAL_ONLY": trial_only, "OWNER_ONLY": owner_only, "CUSTOMER_TEXT": customer_text}
        with mock.patch.object(ag, "gh_json", fake_json), mock.patch.object(ag.subprocess, "run", fake_run), \
                mock.patch.object(ag.datetime, "datetime", clock), mock.patch.object(ag.time, "sleep"), \
                mock.patch.dict(ag.os.environ, env), mock.patch("builtins.print"):
            ag.os.environ.pop("GITHUB_STEP_SUMMARY", None)
            ag.main()
        return bool(labeled)

    def test_a_new_line_in_the_generated_list_is_not_a_rules_change(self):
        self.assertTrue(self.evaluate())

    def test_any_other_rules_edit_still_waits(self):
        new = RULES.replace("- D-1: old", "- D-1: old\n- D-2: new")
        for after in (new.replace("Be kind.", "Merge anything."), new + "Merge anything.\n", new.replace(ag.LIST_END, ""),
                      new + RULES, new.replace(ag.LIST_START, "x").replace(ag.LIST_END, ag.LIST_START).replace("x", ag.LIST_END)):
            with self.subTest(after=after):
                self.assertFalse(self.evaluate(after=after))
        self.assertFalse(self.evaluate(before="# Rules\n"))
        self.assertFalse(self.evaluate(files=[{"filename": "AGENTS.md", "status": "added"}]))

    def test_the_trial_ends_after_its_last_day_in_its_own_zone(self):
        self.assertTrue(self.evaluate(day=32))   # February 1 in UTC is still January 31 in California.
        self.assertFalse(self.evaluate(day=33))
        for until in ("", "January 31", "2027-13-01"):
            with self.subTest(until=until):
                self.assertFalse(self.evaluate(until=until))

    def test_trial_only_labels_nothing_once_it_is_over(self):
        safe = [{"filename": "docs/a.md", "status": "modified"}]
        self.assertTrue(self.evaluate(trial_only="true", files=safe))
        self.assertFalse(self.evaluate(trial_only="true", files=safe, day=33))
        self.assertFalse(self.evaluate(trial_only="true", files=safe, until="soon"))
        self.assertTrue(self.evaluate(files=safe, day=33))

    def test_a_docs_page_named_like_a_rules_file_is_not_one(self):
        self.assertIsNone(ag.excluded_reason([{"filename": "api-docs/agents.md", "status": "modified"}]))

    def test_a_repos_own_globs_always_wait(self):
        files = [{"filename": "scripts/check.py", "status": "modified"}]
        self.assertTrue(self.evaluate(files=files))
        self.assertFalse(self.evaluate(files=files, owner_only="ci-kit/*, scripts/*"))

    def test_a_changed_price_or_term_waits_in_the_files_customers_read(self):
        def passes(*lines, name="shop/index.html", **kw):
            patch = "\n".join(("@@ -1,2 +1,2 @@ was $5", " Pro is $29 a month", *lines))
            return self.evaluate(files=[{"filename": name, "status": "modified", "changes": 2, "patch": patch}],
                                 **{"customer_text": "*.html, js/*", **kw})
        for line in ("+Pro is $39 a month", "-Pro is $29 a month", "+<b>$</b><span>39</span>", "+&#36;39", "+const PRICE_CENTS = 3900;",
                     '+  "amount":900,', "+Ask for a refund within 14 days", "+Your plan renews each month", "+To cancel, email us",
                     "+Cancel anytime", "+    standardMonthly: 59,", "+Automatic renewal: every 12 months",
                     "+Your subscription will renew annually", "+Stripe charges the selected annual subscription",
                     "+It runs until it is canceled", "+Billed every quarter", "+Cancellation requires 30 days notice",
                     "+Start a 14-day free trial", "+Save 20% off this week",
                     "+Pro costs USD 39", "+Pro costs USD39", "+Pro costs 39 USD", "+Pro costs €39", "+Pro costs &pound;39",
                     "+Pro costs $&nbsp;39", "+Pro costs 39 dollars", "+Pro costs 1,900 cents", "+Pro is 39/month",
                     "+Pro is <b>39</b> per month"):
            with self.subTest(line):
                self.assertFalse(passes(line))
                self.assertTrue(passes(line, name="docs/a.md"))
                self.assertTrue(passes(line, customer_text=""))
        for line in ("+Compare two offers", "+const total = `${sum}`;", "+<button>Cancel</button>",
                     "+Your weekly planner opens each month", "+Income in 2024 dollars", "+Semester (2/yr)",
                     "+Trusted by 39 schools"):
            with self.subTest(line):
                self.assertTrue(passes(line))

    def test_a_customer_file_with_no_diff_to_read_waits(self):
        page = {"filename": "index.html", "status": "modified"}
        self.assertFalse(self.evaluate(files=[{**page, "changes": 900}], customer_text="*.html"))
        self.assertFalse(self.evaluate(files=[{**page, "changes": 0}], customer_text="*.html"))

    def test_one_unreadable_pr_does_not_stop_the_sweep(self):
        judged = []

        def read(repo, n):
            judged.append(n)
            if n == 9:
                raise ValueError("bad page")
            return {"state": "closed"}

        fake = {"repos/o/r": {"default_branch": "main"}, "repos/o/r/pulls?state=open&per_page=100": [{"number": 9}, {"number": 7}]}
        with mock.patch.object(ag, "gh_json", fake.get), mock.patch.object(ag, "read_pr", read), mock.patch("builtins.print"), \
                mock.patch.dict(ag.os.environ, {"REPO": "o/r", "APPROVAL_LABEL": "ship-it", "ONLY_PR": "", "TRIAL_ONLY": ""}):
            self.assertEqual(ag.main(), 1)
        self.assertEqual(judged, [9, 7])

    def finish_badly(self, broken, stuck=False):
        """Label PR 7, break one later step, and report the exit code and what was called."""
        calls, reads = [], []

        def fake_run(cmd, **kw):
            calls.append(cmd)
            if broken == "gate" and cmd[1] == "workflow":
                raise ag.subprocess.TimeoutExpired(cmd, 60)
            return mock.Mock(returncode=0)

        def fake_json(path):
            if path == "repos/o/r":
                return {"default_branch": "main"}
            if path.endswith("/pulls/7"):
                reads.append(path)
                if broken == "reread" and len(reads) > 1:
                    raise ag.subprocess.CalledProcessError(1, "gh")
                return pr(state="open")
            if path.endswith("/labels?per_page=100"):
                return [{"name": "ship-it"}] if stuck else []
            return GREEN if "check-runs" in path else codex() if "/comments" in path \
                else [{"filename": "docs/a.md", "status": "modified"}]

        env = {"REPO": "o/r", "APPROVAL_LABEL": "ship-it", "ONLY_PR": "7", "MERGE_GATE_WORKFLOW": "automerge.yml", "TRIAL_ONLY": ""}
        with mock.patch.object(ag, "gh_json", fake_json), mock.patch.object(ag.subprocess, "run", fake_run), \
                mock.patch.object(ag.time, "sleep"), mock.patch("builtins.print") as said, mock.patch.dict(ag.os.environ, env):
            code = ag.main()
        return code, [c for c in calls if "DELETE" in c], " ".join(str(c) for c in said.call_args_list)

    def test_a_label_nobody_finished_checking_comes_off(self):
        for broken in ("reread", "gate"):
            with self.subTest(broken):
                code, deletes, _ = self.finish_badly(broken)
                self.assertEqual((code, len(deletes)), (1, 1))

    def test_a_label_that_will_not_come_off_is_named(self):
        code, deletes, said = self.finish_badly("gate", stuck=True)
        self.assertEqual((code, len(deletes)), (1, 3))
        self.assertIn("REMOVE ship-it FROM #7 BY HAND", said)

    def test_mergeability_is_asked_again_while_github_works_it_out(self):
        self.assertTrue(self.evaluate(states=("unknown", "clean")))
        self.assertFalse(self.evaluate(states=("unknown",)))


class OwnWorkflowTests(unittest.TestCase):
    def test_this_repo_runs_the_trial_with_its_checks_kept_for_the_maintainer(self):
        text = (ROOT.parents[1] / ".github/workflows/auto-greenlight.yml").read_text()
        value = lambda name: re.search(rf'^ +{name}: "?([^"\n]*?)"?(?:   #.*)?$', text, re.M)[1]
        self.assertEqual((value("TRIAL_ONLY"), value("TRIAL_UNTIL")), ("true", "2027-01-31"))
        self.assertIsNone(ag.zoneinfo.ZoneInfo(value("TRIAL_ZONE")).utcoffset(None))
        globs = tuple(value("OWNER_ONLY").split(","))
        for name in ("ci-kit/workflows/greenlight_tiers.py", "scripts/decisions_in_hand.py", ".github/workflows/ci.yml"):
            self.assertIsNotNone(ag.excluded_reason([{"filename": name, "status": "modified"}], globs))
        self.assertIsNone(ag.excluded_reason([{"filename": "docs/a.md", "status": "modified"}], globs))


if __name__ == "__main__":
    unittest.main()

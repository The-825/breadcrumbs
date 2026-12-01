"""Run the branch updater script against a fake `gh` and check what it does.

The cases pin the three decisions that matter: only approved PRs are updated,
nothing is updated without a PAT (the new head would have no pull_request run),
and the approval label is refreshed only when it was fresh on the old head.
"""

import json
import os
import pathlib
import subprocess
import tempfile
import textwrap
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[3]
SOURCE = (ROOT / "ci-kit/workflows/auto-update-branches.yml").read_text(encoding="utf-8")
# The updater is the file's only step, so its script is everything after `run: |`.
SCRIPT = textwrap.dedent(SOURCE.split("        run: |\n", 1)[1])

FAKE_GH = r'''#!/usr/bin/env python3
import json, os, subprocess, sys
state = json.load(open(os.environ["FAKE_STATE"]))
args = sys.argv[1:]
with open(os.environ["FAKE_LOG"], "a") as log:
    log.write(" ".join(args) + "\n")
method = "GET"
jq = None
slurp = False
rest = []
i = 0
while i < len(args):
    a = args[i]
    if a == "-X":
        method = args[i + 1]; i += 2
    elif a == "--jq":
        jq = args[i + 1]; i += 2
    elif a == "--slurp":
        slurp = True; i += 1
    elif a in ("--paginate", "--silent"):
        i += 1
    elif a in ("-f", "-F"):
        i += 2
    else:
        rest.append(a); i += 1
path = rest[1] if rest and rest[0] == "api" else ""
repo = state["repo"]
n = str(state["pr"]["number"])
body = None
if method != "GET":
    # A successful update-branch moves the head to the commit the scenario names.
    if method == "PUT" and path.endswith("/update-branch") and state.get("new_head"):
        state["pr"]["head"]["sha"] = state["new_head"]
        json.dump(state, open(os.environ["FAKE_STATE"], "w"))
    sys.exit(0)
if path.startswith(f"repos/{repo}/labels/"):
    body = {}
elif path.startswith(f"repos/{repo}/pulls?"):
    body = [state["pr"]]
elif path == f"repos/{repo}/pulls/{n}":
    body = state["pr"]
elif path.startswith(f"repos/{repo}/commits/"):
    body = state["commits"][path.rsplit("/", 1)[1]]
elif path.startswith(f"repos/{repo}/compare/"):
    body = {"behind_by": state["behind"]}
elif path.startswith(f"repos/{repo}/actions/runs"):
    body = {"workflow_runs": state["runs"]}
elif path.startswith(f"repos/{repo}/issues/{n}/timeline"):
    body = state["timeline"]
else:
    sys.stderr.write("unhandled " + path + "\n"); sys.exit(1)
if slurp:
    body = [body]
text = json.dumps(body)
if jq:
    text = subprocess.run(["jq", "-r", jq], input=text, capture_output=True, text=True, check=True).stdout
print(text)
'''


def pr(labels, mstate="clean"):
    return {
        "number": 7, "draft": False, "mergeable_state": mstate,
        "head": {"ref": "claude/x", "sha": "a" * 40, "repo": {"full_name": "o/r"}},
        "base": {"ref": "main"}, "labels": [{"name": n} for n in labels],
    }


OLD, NEW = "a" * 40, "b" * 40


def update_commit(parent=OLD, committer="web-flow", verified=True):
    return {
        "parents": [{"sha": parent}, {"sha": "c" * 40}],
        "committer": {"login": committer},
        "commit": {"verification": {"verified": verified}},
    }


def run(labels, *, pat, runs_at, labeled_at, behind=2, new_commit=None):
    runs = [{"head_sha": "a" * 40, "created_at": runs_at, "pull_requests": [{"number": 7}]}] if runs_at else []
    runs.append({"head_sha": NEW, "created_at": "2026-12-01T12:30:00Z", "pull_requests": [{"number": 7}]})
    timeline = [{"event": "labeled", "label": {"name": "ship-it"}, "created_at": labeled_at}] if labeled_at else []
    state = {"repo": "o/r", "pr": pr(labels), "behind": behind, "runs": runs, "timeline": timeline,
             "new_head": NEW, "commits": {NEW: new_commit or update_commit()}}
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        (tmp / "gh").write_text(FAKE_GH)
        (tmp / "gh").chmod(0o755)
        (tmp / "sleep").write_text("#!/bin/sh\n")
        (tmp / "sleep").chmod(0o755)
        (tmp / "state.json").write_text(json.dumps(state))
        env = {
            **os.environ, "PATH": f"{tmp}:{os.environ['PATH']}",
            "FAKE_STATE": str(tmp / "state.json"), "FAKE_LOG": str(tmp / "log"),
            "GH_TOKEN": "x", "REPO": "o/r", "BASE": "main", "AGENT_PREFIXES": "claude/,codex/",
            "LABEL": "needs-conflict-resolution", "APPROVAL_LABELS": "ship-it,greenlight",
            "RELABEL_AFTER_UPDATE": "true", "HAS_PAT": "true" if pat else "false",
        }
        done = subprocess.run(["bash", "-c", SCRIPT], env=env, capture_output=True, text=True)
        log = (tmp / "log").read_text() if (tmp / "log").exists() else ""
    return done, log


class UpdaterTests(unittest.TestCase):
    def test_fresh_approved_pr_is_updated_and_relabeled(self):
        done, log = run(["ship-it"], pat=True, runs_at="2026-12-01T10:00:00Z", labeled_at="2026-12-01T11:00:00Z")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("-X PUT repos/o/r/pulls/7/update-branch", log)
        self.assertIn("-X DELETE repos/o/r/issues/7/labels/ship-it", log)
        self.assertIn("-X POST repos/o/r/issues/7/labels", log)

    def test_head_that_is_not_the_update_commit_gets_no_approval(self):
        # Someone pushed during the wait: the head's first parent is not the
        # approved head, so the label must not be re-applied.
        for bad in (update_commit(parent="d" * 40), update_commit(committer="someone"), update_commit(verified=False)):
            done, log = run(["ship-it"], pat=True, runs_at="2026-12-01T10:00:00Z",
                            labeled_at="2026-12-01T11:00:00Z", new_commit=bad)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertIn("update-branch", log)
            self.assertNotIn("DELETE repos/o/r/issues/7/labels/ship-it", log)
            self.assertIn("not the update commit", done.stdout + done.stderr)

    def test_stale_approval_is_updated_but_not_refreshed(self):
        done, log = run(["ship-it"], pat=True, runs_at="2026-12-01T12:00:00Z", labeled_at="2026-12-01T11:00:00Z")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("update-branch", log)
        self.assertNotIn("DELETE repos/o/r/issues/7/labels/ship-it", log)

    def test_no_pat_updates_nothing(self):
        done, log = run(["ship-it"], pat=False, runs_at="2026-12-01T10:00:00Z", labeled_at="2026-12-01T11:00:00Z")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotIn("update-branch", log)
        self.assertIn("AUTOMERGE_PAT is not set", done.stdout + done.stderr)

    def test_unapproved_pr_is_not_updated(self):
        done, log = run([], pat=True, runs_at="2026-12-01T10:00:00Z", labeled_at=None)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotIn("update-branch", log)

    def test_up_to_date_pr_is_left_alone(self):
        done, log = run(["ship-it"], pat=True, runs_at="2026-12-01T10:00:00Z", labeled_at="2026-12-01T11:00:00Z", behind=0)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertNotIn("update-branch", log)


if __name__ == "__main__":
    unittest.main()

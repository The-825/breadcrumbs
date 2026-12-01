#!/usr/bin/env python3
"""Independent-review receipt gate for the pre-push hook.

Local checks find red CI. They do not find the logic errors a second reviewer finds
after the push, which is where most follow-up commits on agent PRs come from. This
gate makes the second look happen before the push: an agent branch cannot be pushed
until someone other than the author has reviewed that exact tree and left a receipt.

Assumes: git, Python 3.9+, agent branches named claude/, codex/ or gemini/.
Ships: the receipt format, the check the hook calls, and the record command.
Does not ship: the reviewer. Who reviews is the repo's call (see README).

A receipt is an honor-system record, not proof. It stops the common failure (pushing
without any second look) and leaves a name to ask when the look was skipped.
"""
import argparse
import fnmatch
import json
import os
import subprocess
import sys
import time

AGENT_BRANCHES = ("claude/*", "codex/*", "gemini/*")
SMALL_DIFF_LINES = 10
RECEIPT_DIR = "prepush-review"


def _git(repo, *args):
    return subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)


def tree_of(repo, sha):
    return _git(repo, "rev-parse", "%s^{tree}" % sha).stdout.strip()


def receipt_path(repo, tree):
    common = _git(repo, "rev-parse", "--git-common-dir").stdout.strip()
    common = common if os.path.isabs(common) else os.path.join(repo, common)
    return os.path.join(common, RECEIPT_DIR, tree + ".json")


def changed_lines(repo, sha, base):
    r = _git(repo, "diff", "--numstat", "origin/%s...%s" % (base, sha))
    total = 0
    for line in r.stdout.splitlines():
        a, b = (line.split("\t") + ["0", "0"])[:2]
        total += (int(a) if a.isdigit() else 1000) + (int(b) if b.isdigit() else 1000)
    return total


def review_mode(repo, base):
    """Read from the base branch, never from the pushed commit: a PR must not be able
    to switch off the review of itself."""
    r = _git(repo, "show", "origin/%s:.prepush-ci.json" % base)
    try:
        return str((json.loads(r.stdout or "{}") or {}).get("review", "required"))
    except ValueError:
        return "required"


def check(repo, sha, branch, base):
    """Returns (ok, message)."""
    if not any(fnmatch.fnmatch(branch, p) for p in AGENT_BRANCHES):
        return True, ""
    if review_mode(repo, base) == "off":
        return True, ""
    if changed_lines(repo, sha, base) <= SMALL_DIFF_LINES:
        return True, ""
    tree = tree_of(repo, sha)
    path = receipt_path(repo, tree)
    if os.path.exists(path):
        try:
            rec = json.load(open(path))
            if rec.get("verdict") == "clean" and rec.get("tree") == tree:
                return True, "reviewed by %s" % rec.get("reviewer", "?")
        except ValueError:
            pass
    script = os.path.abspath(__file__)
    return False, (
        "no independent review of this exact code (tree %s).\n"
        "  1. Have someone other than the author review the diff against origin/%s\n"
        "     (a fresh reviewer agent, Codex, or a peer thread). Fix every P1 and P2 finding.\n"
        "  2. Record the clean result:  python3 %s record --reviewer <name> --verdict clean\n"
        "  3. Push again. Changing the code after the review needs a new review.\n"
        "  Bypass once and loudly: PREPUSH_REVIEW_SKIP=1 git push" % (tree[:10], base, script))


def record(repo, sha, reviewer, verdict, note):
    tree = tree_of(repo, sha)
    path = receipt_path(repo, tree)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    rec = {"tree": tree, "head": sha, "reviewer": reviewer, "verdict": verdict,
           "note": note, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    with open(path, "w") as f:
        json.dump(rec, f)
    return path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("record", help="write a review receipt for HEAD (or --sha)")
    r.add_argument("--reviewer", required=True)
    r.add_argument("--verdict", choices=("clean", "findings"), required=True)
    r.add_argument("--note", default="")
    r.add_argument("--sha", default="HEAD")
    c = sub.add_parser("check", help="exit 0 when HEAD (or --sha) may be pushed")
    c.add_argument("--sha", default="HEAD")
    c.add_argument("--branch", default="")
    c.add_argument("--base", default="main")
    a = ap.parse_args(argv)
    repo = _git(".", "rev-parse", "--show-toplevel").stdout.strip()
    sha = _git(repo, "rev-parse", a.sha).stdout.strip()
    if a.cmd == "record":
        if a.verdict != "clean":
            print("review_gate: verdict 'findings' is not recorded. Fix the findings, review again, record clean.")
            return 1
        print("review_gate: receipt written to %s" % record(repo, sha, a.reviewer, a.verdict, a.note))
        return 0
    branch = a.branch or _git(repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    ok, msg = check(repo, sha, branch, a.base)
    print(("review_gate: " + msg) if msg else "review_gate: not required here")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Independent-review receipt gate for the pre-push hook.

Local checks find red CI. They do not find the logic errors a second reviewer finds
after the push. This gate makes the second look happen before the push: an agent branch cannot be pushed
until someone other than the author has reviewed those exact changes and left a receipt.

Assumes: git, Python 3.9+, agent branches named claude/, codex/ or gemini/.
Ships: the receipt format, the check the hook calls, and the record command.
Does not ship: the reviewer. Who reviews is the repo's call (see README).

A receipt is an honor-system record, not proof. It stops the common failure (pushing
without any second look) and leaves a name to ask when the look was skipped.
"""
import argparse
import fnmatch
import hashlib
import json
import os
import subprocess
import sys
import time

AGENT_BRANCHES = ("claude/*", "codex/*", "gemini/*")
SMALL_DIFF_LINES = 10
RECEIPT_DIR = "prepush-review"
FETCH_TIMEOUT = 60


def _git(repo, *args, timeout=60):
    return subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True, timeout=timeout)


def _gitb(repo, *args, timeout=60):
    """Raw bytes: diffs can hold any encoding, and a decode error here would block a push forever."""
    return subprocess.run(["git", "-C", repo] + list(args), capture_output=True, timeout=timeout)


def receipt_path(repo, key):
    common = _git(repo, "rev-parse", "--git-common-dir").stdout.strip()
    common = common if os.path.isabs(common) else os.path.join(repo, common)
    return os.path.join(common, RECEIPT_DIR, key + ".json")


def _diff_key(raw):
    """Hash of the diff bytes with the parts a rebase changes removed (blob ids, hunk line
    numbers) and everything else kept, whitespace and line endings included: indentation
    and CRLF change behavior. Splits on newline bytes only."""
    keep = []
    for line in raw.split(b"\n"):
        if line.startswith(b"index "):
            continue
        if line.startswith(b"@@"):
            line = b"@@" + line[line.find(b"@@", 2) + 2:]
        keep.append(line)
    return hashlib.sha256(b"\n".join(keep)).hexdigest()


def measure(repo, sha, base):
    """Returns (changed_lines, diff_key) of the branch's own changes against the base, or
    (None, reason) when they cannot be measured. A rebase or a merge of the base keeps
    the key, so routine branch updates do not void a review."""
    ref = "origin/%s" % base
    if _git(repo, "rev-parse", "--verify", "-q", ref).returncode != 0:
        try:
            _git(repo, "fetch", "-q", "origin", base, timeout=FETCH_TIMEOUT)
        except subprocess.TimeoutExpired:
            pass
    stat = _gitb(repo, "diff", "--numstat", "-z", "--no-color", "%s...%s" % (ref, sha))
    if stat.returncode != 0:
        why = (stat.stderr.decode("utf-8", "replace").strip().splitlines() or ["no merge base"])[-1]
        return None, "could not diff %s against %s (%s)" % (sha[:10], ref, why)
    total = 0
    for rec in stat.stdout.split(b"\0"):
        x, tab, rest = rec.partition(b"\t")
        y = rest.partition(b"\t")[0]
        if tab:
            total += (int(x) if x.isdigit() else 1000) + (int(y) if y.isdigit() else 1000)
    patch = _gitb(repo, "diff", "--no-color", "--no-ext-diff", "--no-textconv", "--binary", "%s...%s" % (ref, sha))
    if patch.returncode != 0 or (total and not patch.stdout.strip()):
        return None, "could not read the diff of %s against %s" % (sha[:10], ref)
    return total, _diff_key(patch.stdout)


def review_mode(repo, base):
    """Read from the base branch, never from the pushed commit: a PR must not be able
    to switch off the review of itself."""
    r = _git(repo, "show", "origin/%s:.prepush-ci.json" % base)
    try:
        return str((json.loads(r.stdout or "{}") or {}).get("review", "required"))
    except ValueError:
        return "required"


def check(repo, sha, branches, base):
    """Returns (ok, message). branches is every remote ref this commit is being pushed to."""
    if isinstance(branches, str):
        branches = [branches]
    if not any(fnmatch.fnmatch(b, p) for b in branches for p in AGENT_BRANCHES):
        return True, ""
    if review_mode(repo, base) == "off":
        return True, ""
    lines, key = measure(repo, sha, base)
    script = os.path.abspath(__file__)
    if lines is None:
        return False, ("the size of this change could not be measured: %s.\n"
                       "  Fetch the base (git fetch origin %s, git fetch --unshallow if shallow) and push again.\n"
                       "  Bypass once and loudly: PREPUSH_REVIEW_SKIP=1 git push" % (key, base))
    if lines <= SMALL_DIFF_LINES:
        return True, ""
    path = receipt_path(repo, key)
    if os.path.exists(path):
        try:
            rec = json.load(open(path))
            if rec.get("verdict") == "clean" and rec.get("key") == key:
                return True, "reviewed by %s" % rec.get("reviewer", "?")
        except ValueError:
            pass
    return False, (
        "no independent review of these changes (%d lines, id %s).\n"
        "  1. Have someone other than the author review the diff against origin/%s\n"
        "     (a fresh reviewer agent, Codex, or a peer thread). Fix every P1 and P2 finding.\n"
        "  2. Record the clean result:\n"
        "       python3 %s record --reviewer <name> --verdict clean --sha %s --base %s\n"
        "  3. Push again. Changing the code after the review needs a new review; a rebase does not.\n"
        "  Bypass once and loudly: PREPUSH_REVIEW_SKIP=1 git push" % (lines, key[:10], base, script, sha, base))


def record(repo, sha, base, reviewer, verdict, note):
    lines, key = measure(repo, sha, base)
    if lines is None:
        raise SystemExit("review_gate: %s" % key)
    path = receipt_path(repo, key)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    rec = {"key": key, "head": sha, "reviewer": reviewer, "verdict": verdict, "note": note,
           "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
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
    r.add_argument("--base", default="main")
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
        print("review_gate: receipt written to %s" % record(repo, sha, a.base, a.reviewer, a.verdict, a.note))
        return 0
    branch = a.branch or _git(repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    ok, msg = check(repo, sha, branch, a.base)
    print(("review_gate: " + msg) if msg else "review_gate: not required here")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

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

A fresh reviewer agent that did not write the diff runs `record` itself, under its own
identity, with no human in the loop. The author never records its own review: `record`
refuses a reviewer that matches an author of the changes. Eligible attempts are
logged under the claimed identity. A clean receipt requires a matching audit row.
"""
import argparse
import fnmatch
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time

AGENT_BRANCHES = ("claude/*", "codex/*", "gemini/*")
SMALL_DIFF_LINES = 10
RECEIPT_DIR = "prepush-review"
LOG_NAME = "log.jsonl"
AUDIT_FIELDS = ("key", "head", "reviewer", "kind", "session", "verdict", "note")
FETCH_TIMEOUT = 60
KINDS = ("agent", "human")
# Names that say "me" rather than who: a reviewer must be identifiable in the log.
SELF_NAMES = {"self", "author", "me", "myself", "same", "reviewer", "none", "n/a", "unknown", "anonymous"}


def _git(repo, *args, timeout=60):
    return subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True, timeout=timeout)


def _gitb(repo, *args, timeout=60):
    """Raw bytes: diffs can hold any encoding, and a decode error here would block a push forever."""
    return subprocess.run(["git", "-C", repo] + list(args), capture_output=True, timeout=timeout)


def receipt_path(repo, key):
    common = _git(repo, "rev-parse", "--git-common-dir").stdout.strip()
    common = common if os.path.isabs(common) else os.path.join(repo, common)
    return os.path.join(common, RECEIPT_DIR, key + ".json")


def log_path(repo):
    return os.path.join(os.path.dirname(receipt_path(repo, "x")), LOG_NAME)


def _log(repo, entry):
    """Append-only, one JSON object per line. The receipt says who passed a diff; the log
    also keeps who was refused and who found problems."""
    path = log_path(repo)
    entry = dict(entry, at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, sort_keys=True) + "\n")
            f.flush()
            os.fsync(f.fileno())
    except OSError as e:
        raise SystemExit("review_gate: could not write the review log %s (%s). No new receipt was published."
                         % (path, e))


def authors(repo, sha, base):
    """Every identity that wrote or co-wrote the branch's own commits: author name and
    email, Co-Authored-By names and emails, and the Agent trailer. Casefolded."""
    res = _git(repo, "log", "--format=%an%n%ae%n%(trailers:key=Agent,valueonly,separator=%x0a)"
               "%n%(trailers:key=Co-Authored-By,valueonly,separator=%x0a)", "origin/%s..%s" % (base, sha))
    if res.returncode != 0:
        # Needs git 2.24+ for the trailers placeholder; never skip the author check silently.
        raise SystemExit("review_gate: could not read the commit authors (%s). Needs git 2.24 or newer."
                         % ((res.stderr.strip().splitlines() or ["git log failed"])[-1]))
    found = set()
    for line in res.stdout.splitlines():
        line = line.strip()
        if not line:
            continue
        if "<" in line and line.endswith(">"):
            name, _, mail = line.partition("<")
            found.update(x.strip().casefold() for x in (name, mail[:-1]) if x.strip())
        else:
            found.add(line.casefold())
    return found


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


def has_recorded_audit(repo, receipt):
    if not all(field in receipt for field in AUDIT_FIELDS):
        return False
    try:
        with open(log_path(repo), encoding="utf-8") as log:
            for line in log:
                try:
                    row = json.loads(line)
                except ValueError:
                    continue
                if (isinstance(row, dict) and row.get("event") == "recorded"
                        and all(field in row and row[field] == receipt[field] for field in AUDIT_FIELDS)):
                    return True
    except (OSError, UnicodeError):
        return False
    return False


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
            with open(path, encoding="utf-8") as f:
                rec = json.load(f)
            if (isinstance(rec, dict) and rec.get("verdict") == "clean" and rec.get("key") == key
                    and has_recorded_audit(repo, rec)):
                return True, "reviewed by %s (%s)" % (rec["reviewer"], rec["kind"])
        except (OSError, ValueError):
            pass
    return False, (
        "no independent review accepted for these changes (%d lines, id %s). A matching audit record is required.\n"
        "  1. Have someone other than the author review the diff against origin/%s\n"
        "     (a fresh reviewer agent, Codex, or a peer thread). Fix every P1 and P2 finding.\n"
        "  2. The reviewer records its own clean result under its own name. The author does not:\n"
        "       python3 %s record --reviewer <reviewer-name> --kind agent --session <run id> --verdict clean --sha %s --base %s\n"
        "  3. Push again. Changing the code after the review needs a new review; a rebase does not.\n"
        "  Bypass once and loudly: PREPUSH_REVIEW_SKIP=1 git push" % (lines, key[:10], base, script, sha, base))


def record(repo, sha, base, reviewer, verdict, note, kind="agent", session=""):
    lines, key = measure(repo, sha, base)
    if lines is None:
        raise SystemExit("review_gate: %s" % key)
    who = reviewer.strip()
    entry = {"reviewer": who, "kind": kind, "session": session, "verdict": verdict,
             "head": sha, "key": key, "base": base, "lines": lines, "note": note}
    wrote = authors(repo, sha, base)
    if not who or who.casefold() in SELF_NAMES or who.casefold() in wrote:
        _log(repo, dict(entry, event="refused"))
        raise SystemExit("review_gate: reviewer %r cannot record this review: it names no one or "
                         "matches an author of these changes. A reviewer that did not write the diff "
                         "records under its own name." % who)
    if kind == "agent" and not session.strip():
        _log(repo, dict(entry, event="refused"))
        raise SystemExit("review_gate: an agent reviewer must pass --session <its run id> so the log "
                         "can tell it from the author.")
    if verdict != "clean":
        _log(repo, dict(entry, event="findings"))
        return None
    path = receipt_path(repo, key)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    rec = {"key": key, "head": sha, "reviewer": who, "kind": kind, "session": session,
           "verdict": verdict, "note": note, "authors": sorted(wrote),
           "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    _log(repo, dict(entry, event="recorded"))
    if not has_recorded_audit(repo, rec):
        raise SystemExit("review_gate: the audit record could not be read back. No new receipt was published.")
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=os.path.dirname(path),
                                         delete=False) as f:
            temporary = f.name
            json.dump(rec, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temporary, path)
    except OSError as e:
        raise SystemExit("review_gate: could not publish the review receipt (%s)." % e)
    finally:
        if temporary is not None and os.path.exists(temporary):
            os.unlink(temporary)
    return path


def show_log(repo, count):
    try:
        with open(log_path(repo)) as f:
            rows = f.read().splitlines()[-max(count, 1):]
    except OSError:
        rows = []
    for row in rows:
        try:
            e = json.loads(row)
        except ValueError:
            continue
        print("%s %-8s %s (%s) head %s lines %s %s" % (e.get("at", "?"), e.get("event", "?"),
              e.get("reviewer", "?"), e.get("kind", "?"), str(e.get("head", ""))[:10],
              e.get("lines", "?"), e.get("session", "")))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("record", help="write a review receipt for HEAD (or --sha)")
    r.add_argument("--reviewer", required=True)
    r.add_argument("--verdict", choices=("clean", "findings"), required=True)
    r.add_argument("--note", default="")
    r.add_argument("--kind", choices=KINDS, default="agent", help="what the reviewer is")
    r.add_argument("--session", default="", help="the reviewer's session or run id, for the log")
    r.add_argument("--sha", default="HEAD")
    r.add_argument("--base", default="main")
    g = sub.add_parser("log", help="show the latest review log entries")
    g.add_argument("-n", type=int, default=20)
    c = sub.add_parser("check", help="exit 0 when HEAD (or --sha) may be pushed")
    c.add_argument("--sha", default="HEAD")
    c.add_argument("--branch", default="")
    c.add_argument("--base", default="main")
    a = ap.parse_args(argv)
    repo = _git(".", "rev-parse", "--show-toplevel").stdout.strip()
    if a.cmd == "log":
        return show_log(repo, a.n)
    sha = _git(repo, "rev-parse", a.sha).stdout.strip()
    if a.cmd == "record":
        path = record(repo, sha, a.base, a.reviewer, a.verdict, a.note, a.kind, a.session)
        if path is None:
            print("review_gate: verdict 'findings' logged, no receipt. Fix the findings, review again, record clean.")
            return 1
        print("review_gate: receipt written to %s (reviewer %s, %s)" % (path, a.reviewer, a.kind))
        return 0
    branch = a.branch or _git(repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    ok, msg = check(repo, sha, branch, a.base)
    print(("review_gate: " + msg) if msg else "review_gate: not required here")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

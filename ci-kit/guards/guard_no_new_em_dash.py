#!/usr/bin/env python3
"""Guard: a change adds no em-dash.

The failure this exists for: the rules file says "no em-dashes", every session
agrees, and the next page an agent writes has four of them. A person catches it
after it is published, or nobody does. A style rule that only lives in prose
gets followed until the first busy day.

It reads only the lines a change adds, so text that was there before the rule
never blocks anyone. It looks for the character itself and for its HTML
entities, which put the same mark on the page.

Sometimes the character belongs there, such as the exact title of a paper. Put a
reason of at least two words on the same line:

    <!-- em-dash-ok: exact paper title -->

A file that cannot hold a comment, such as JSON, goes in EXCLUDE below.

Assumes git and Python 3.9+, standard library only. It compares whole lines: an
old line counts as new once you edit it, and so does a line you move inside a
file. A renamed file does not. A file git treats as binary is not read, and a new
file counts once git tracks it (`git add`).

Usage:
    guard_no_new_em_dash.py --since origin/main
    guard_no_new_em_dash.py path [path ...]
--since checks what your branch adds, uncommitted edits included. It is not in
run_guards.sh, because it needs a branch to compare with: run it as its own pull
request step, with enough git history to find where the branch started. Explicit
path -> self-test mode: every line of the file counts and EXCLUDE is skipped.
Exit 1 on violation, 0 if clean, 2 if the change or a path could not be read.
"""
import os
import re
import subprocess
import sys

# ---- Configuration: edit for your repo layout --------------------------------
EXCLUDE = ("ci-kit/guards/tests/bad_fixtures/", "/vendor/", "/node_modules/")
ALLOW_RE = re.compile(r"em-dash-ok:\s*\w\S*\s+\S*\w")  # a marker with no reason does not count
# -------------------------------------------------------------------------------

EM_DASH_RE = re.compile("\u2014|&(?:mdash|#0*8212|#x0*2014);", re.IGNORECASE)
HUNK_RE = re.compile(r"^@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
MESSAGE = "new em-dash: use a comma, a period or parentheses, or add 'em-dash-ok: <why>'"


def _excluded(name):
    return any(part in "/" + name for part in EXCLUDE)


def _git(*args):
    # Split on \n only. Other line breaks inside a line would shift the count.
    return subprocess.run(["git", *args], capture_output=True, check=True).stdout.decode("utf-8", "replace")


def added_lines(ref):
    """(file, line number, text) of every line added since the branch left ref."""
    base = _git("merge-base", ref, "HEAD").strip()
    diff = _git("-c", "core.quotePath=false", "diff", "--unified=0", "--inter-hunk-context=0", "-M",
                "--no-relative", "--no-ext-diff", "--no-textconv", "--no-color", "--src-prefix=a/",
                "--dst-prefix=b/", base)
    name, number, old_left, new_left = "", 0, 0, 0
    for line in diff.split("\n"):
        # Counting down the hunk keeps an added line that reads "++ b/x" from passing as a file header.
        if new_left and line.startswith("+"):
            yield name, number, line[1:]
            number, new_left = number + 1, new_left - 1
        elif old_left and line.startswith("-"):
            old_left -= 1
        elif line.startswith("+++ "):
            name = line[4:].rstrip("\t").strip('"')[2:]
        else:
            hunk = HUNK_RE.match(line)
            if hunk:
                old_left, number, new_left = int(hunk.group(1) or 1), int(hunk.group(2)), int(hunk.group(3) or 1)


def lines_of(path):
    with open(path, encoding="utf-8", errors="replace", newline="\n") as handle:
        for number, text in enumerate(handle, 1):
            yield path, number, text


def main(argv):
    args = argv[1:]
    since = args[:1] == ["--since"]
    if not args or (since and len(args) != 2) or (not since and args[0].startswith("-")):
        print("usage: guard_no_new_em_dash.py --since <ref> | path [path ...]", file=sys.stderr)
        return 2
    try:
        if since:
            lines = [item for item in added_lines(args[1]) if not _excluded(item[0])]
        else:
            lines = [item for path in args for item in lines_of(path)]
    except subprocess.CalledProcessError as error:
        reason = error.stderr.decode("utf-8", "replace").strip() or f"no shared history with {args[1]}"
        print(f"guard_no_new_em_dash: could not read the change: {reason}", file=sys.stderr)
        return 2
    except OSError as error:
        print(f"guard_no_new_em_dash: could not read a file: {error}", file=sys.stderr)
        return 2
    fail = 0
    for path, number, text in lines:
        if EM_DASH_RE.search(text) and not ALLOW_RE.search(text):
            print(f"{path}:{number}: {MESSAGE}")
            fail = 1
    print("guard_no_new_em_dash: " + ("FAILED" if fail else "clean"))
    return fail


if __name__ == "__main__":
    sys.exit(main(sys.argv))

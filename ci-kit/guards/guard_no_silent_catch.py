#!/usr/bin/env python3
"""Guard: a caught error may not disappear.

The failure this exists for: a nightly job catches an error, does nothing with
it, and exits 0. Everyone reads the green run as "it worked". Weeks later
someone notices the data stopped. A caught error has to be logged, shown or
raised again. If silence is right, the code says why.

A catch is silent when all it does is pass, continue, break or return an empty
value (None, False, 0, "", an empty list, dict, set or tuple). The same goes
for contextlib.suppress. To allow one on purpose, put a reason of at least two
words in a comment on one of its lines:

    except FileNotFoundError:  # silent-ok: first run, no cache yet
        return None

Assumes Python source and Python 3.9+, standard library only. It does not read
JavaScript or any other language, and it cannot tell a useful log line from a
useless one.

Usage:
    guard_no_silent_catch.py [path ...]
    guard_no_silent_catch.py --since origin/main
No args -> CI mode: scans DEFAULT_PATHS with DEFAULT_EXCLUDE applied. A repo
with none of those folders passes vacuously. --since checks every Python file
in the repo, but only the catches your change touched, so old ones do not block
unrelated work. A new file counts once git tracks it (`git add`). Explicit path -> self-test mode: exclusions are skipped. Exit 1
on violation, 0 if clean, 2 if the change or a path could not be read.
"""
import ast
import io
import os
import re
import subprocess
import sys
import tokenize

# ---- Configuration: edit for your repo layout --------------------------------
DEFAULT_PATHS = ["backend", "src", "app"]  # Python code scanned in CI mode
DEFAULT_EXCLUDE = ("ci-kit/guards/tests/bad_fixtures/", "/.git/", "__pycache__", "/vendor/", "/node_modules/")
ALLOW_RE = re.compile(r"silent-ok:\s*\w\S*\s+\S*\w")  # a marker with no reason does not count
# -------------------------------------------------------------------------------

EMPTY_CALLS = {"dict", "list", "set", "tuple", "frozenset", "str", "bytes"}
HUNK_RE = re.compile(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@")


def _is_empty(node):
    if node is None:
        return True
    if isinstance(node, ast.Constant):
        return node.value is not ... and not node.value
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        return not node.elts
    if isinstance(node, ast.Dict):
        return not node.keys
    return (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in EMPTY_CALLS
            and not node.args and not node.keywords)


def _says_nothing(statement):
    return (isinstance(statement, (ast.Pass, ast.Continue, ast.Break))
            or (isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Constant))
            or (isinstance(statement, ast.Return) and _is_empty(statement.value)))


def _is_suppress(node):
    if not (isinstance(node, ast.Call) and node.args):
        return False
    if isinstance(node.func, ast.Attribute):
        return node.func.attr == "suppress" and getattr(node.func.value, "id", "") == "contextlib"
    return getattr(node.func, "id", "") == "suppress"


def silent_catches(source):
    """(first line, last line) of every silent catch that carries no reason."""
    spans = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.ExceptHandler) and all(_says_nothing(item) for item in node.body):
            spans.append((node.lineno, node.end_lineno))
        elif isinstance(node, (ast.With, ast.AsyncWith)):
            spans += [(node.lineno, item.context_expr.end_lineno) for item in node.items
                      if _is_suppress(item.context_expr)]
    comments = {token.start[0]: token.string for token in tokenize.tokenize(io.BytesIO(source).readline)
                if token.type == tokenize.COMMENT} if spans else {}
    return sorted(span for span in spans
                  if not any(ALLOW_RE.search(comments.get(line, "")) for line in range(span[0], span[1] + 1)))


def _iter_files(paths, apply_exclude):
    for p in paths:
        if os.path.isfile(p):
            yield p
        elif os.path.isdir(p):
            for root, _dirs, files in os.walk(p):
                for name in sorted(files):
                    fp = os.path.join(root, name)
                    if name.endswith(".py") and not (apply_exclude and _excluded(fp)):
                        yield fp


def _excluded(fp):
    path = "/" + fp.replace("\\", "/")
    return any(part in path for part in DEFAULT_EXCLUDE)


def _git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace", check=True).stdout


def changed_lines(ref):
    """{file: changed line numbers} since the branch left ref, uncommitted edits included."""
    os.chdir(_git("rev-parse", "--show-toplevel").strip())  # from a subfolder, git would show only that folder
    base = _git("merge-base", ref, "HEAD").strip()
    fields = iter(_git("diff", "--name-status", "--diff-filter=d", "-M", "-z", base, "--", "*.py").split("\0"))
    changed = {}
    for status in fields:
        if not status:
            continue
        paths = [next(fields)]
        if status[0] in "RC":  # both names, or a moved file reads as all new
            paths.append(next(fields))
        name = paths[-1]
        if _excluded(name):
            continue
        lines = changed.setdefault(name, set())
        for line in _git("diff", "--unified=0", "-M", "--no-ext-diff", "--no-color", base, "--", *paths).splitlines():
            hunk = HUNK_RE.match(line)
            if hunk:
                start, count = int(hunk.group(1)), int(hunk.group(2) or 1)
                # A pure deletion has no new lines. Count its neighbors: the log call may be the line that went.
                lines.update(range(start, start + count) if count else (start, start + 1))
    return changed


def check_file(fp, only=None):
    try:
        with open(fp, "rb") as handle:
            catches = silent_catches(handle.read())
    except OSError as error:
        return [(fp, 1, f"cannot be opened, so it was not checked: {error.strerror}")]
    except (SyntaxError, ValueError) as error:
        return [(fp, getattr(error, "lineno", None) or 1, "cannot be parsed as Python, so it was not checked")]
    return [(fp, first, "this catch hides the error: log it, show it, raise it, or add '# silent-ok: <why>'")
            for first, last in catches if only is None or any(first <= line <= last for line in only)]


def main(argv):
    args = argv[1:]
    if args and args[0] == "--since":
        if len(args) != 2:
            print("usage: guard_no_silent_catch.py --since <ref>", file=sys.stderr)
            return 2
        try:
            targets = sorted(changed_lines(args[1]).items())
        except subprocess.CalledProcessError as error:
            print(f"guard_no_silent_catch: could not read the change: {error.stderr.strip()}", file=sys.stderr)
            return 2
    else:
        missing = [path for path in args if not os.path.exists(path)]
        if missing:
            print(f"guard_no_silent_catch: no such path: {', '.join(missing)}", file=sys.stderr)
            return 2
        targets = [(fp, None) for fp in _iter_files(args or DEFAULT_PATHS, not args)]
    fail = 0
    for fp, only in targets:
        for path, line, msg in check_file(fp, only):
            print(f"{path}:{line}: {msg}")
            fail = 1
    print("guard_no_silent_catch: " + ("FAILED" if fail else "clean"))
    return fail


if __name__ == "__main__":
    sys.exit(main(sys.argv))

#!/usr/bin/env python3
"""ci_mirror: run the repo's own pull_request CI steps locally, on the exact commit you
are about to push, merged with the base branch the way GitHub merges a PR.

The failure this prevents: a hand-kept pre-push hook is always a subset of CI, so every
check that only CI runs becomes a future red PR, and every red PR costs a re-run of the
whole check set. This tool does not keep a list. It reads the workflow files in the
commit being pushed, takes the `run:` steps of every job that triggers on
`pull_request`, and runs them. When a team adds a CI step, the hook picks it up on the
next push with no edit here.

What it does, in order:
  1. Reads .github/workflows/*.yml from the pushed commit.
  2. Builds a throwaway git worktree of that commit, then merges the freshly fetched
     base branch into it (the tree a pull_request run actually tests).
  3. Runs each eligible run step in workflow order with the step's own env and
     working-directory. Dependency installs are not rerun; a missing node_modules is
     installed once in the real checkout using the workflow's own install line.
  4. Prints PASSED, FAILED or SKIPPED per step, with the reason for every skip, and
     exits 1 if any step failed.

A step it cannot faithfully run is SKIPPED with the reason, never counted as passed:
unevaluable `if:` conditions and `${{ }}` expressions, steps that talk to GitHub or need
secrets, jobs that need services or containers, browser end-to-end runs, a command that is
not installed, a tool that refuses to run as root when the hook is root, and anything over
the step timeout.

Assumes: Python 3.9+ stdlib only (PyYAML is used when importable, with a small built-in
parser as the fallback), git, bash, and GitHub Actions workflow files. Ships as a hook
(see pre-push and install.sh next to this file) plus this runner.

Usage:
    ci_mirror.py --hook <remote> <url>     # as a git pre-push hook (refs on stdin)
    ci_mirror.py --sha <commit> [--base main]   # check one commit by hand
    ci_mirror.py --list [--sha <commit>]   # show the plan without running anything
    PREPUSH_CI_SKIP=1 git push             # bypass once; prints a loud notice
    python3 -m unittest discover -s ci-kit/prepush/tests
"""

import argparse
import fnmatch
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

STEP_TIMEOUT = int(os.environ.get("PREPUSH_CI_STEP_TIMEOUT", "600"))
FETCH_TIMEOUT = 60
OVERRIDE_FILE = ".prepush-ci.json"
ZERO_SHA = "0" * 40

# Lines that install dependencies are setup, not verification. They are removed from
# a step before it runs so a local run never wipes the real node_modules.
INSTALL_LINE = re.compile(
    r"^\s*(sudo\s+)?(npm\s+(ci|install|i)\b|pnpm\s+install\b|yarn\s+install\b|"
    r"(python3?\s+-m\s+)?pip3?\s+install\b|npx\s+playwright\s+install\b|"
    r"apt(-get)?\s+(update|install)\b)"
)
# Steps that cannot be mirrored without GitHub or an account behind them.
NEEDS_GITHUB = re.compile(r"(^|[\s;&|(])(gh\s+(api|pr|run|release|auth)\b|git\s+push\b)")
NEEDS_BROWSER = re.compile(r"\bplaywright\s+test\b|\bcypress\s+run\b")
# Result depends on live advisory data, not on the diff, so a local pass or fail says nothing.
LIVE_ADVISORY = re.compile(r"\b(npm|pnpm|yarn)\s+audit\b|\bpip-audit\b")
# A failure caused only by a package this machine lacks says nothing about the diff.
MISSING_PACKAGE = re.compile(r"ModuleNotFoundError|No module named|ERR_MODULE_NOT_FOUND|Cannot find (package|module) ['\"@\w]")
# Tools that refuse to start as root (initdb, pg_ctl, the postgres server, Chromium). GitHub-hosted
# runners are not root, so under a root shell (many cloud containers) the refusal is an environment gap.
REFUSES_ROOT = re.compile(r"cannot be run as root|(must|should) not be run as root|\"root\" execution of"
                          r"|Running as root without --no-sandbox", re.I)
# Only these host variables reach a step. A pushed branch can carry workflow
# code its pusher did not write, so tokens and keys stay out unless named in
# PREPUSH_CI_PASS_ENV. Proxy and CA vars stay because steps may need the network.
ENV_ALLOW = ("PATH", "LANG", "LANGUAGE", "TZ", "TERM", "TMPDIR", "SHELL", "USER", "LOGNAME",
             "HTTP_PROXY", "HTTPS_PROXY", "NO_PROXY", "ALL_PROXY", "SSL_CERT_FILE", "SSL_CERT_DIR",
             "REQUESTS_CA_BUNDLE", "NODE_EXTRA_CA_CERTS", "CURL_CA_BUNDLE", "GIT_SSL_CAINFO")
ENV_ALLOW_PREFIX = ("LC_",)
CI_PLUMBING_VARS = ("GITHUB_OUTPUT", "GITHUB_ENV", "GITHUB_STEP_SUMMARY", "GITHUB_PATH")


class Unsupported(Exception):
    """An expression or condition this runner cannot evaluate faithfully."""


# --- workflow parsing -------------------------------------------------------


def _scalar(val):
    v = val.strip()
    if v.startswith("[") or v.startswith("{"):
        return _flow(v)
    if len(v) >= 2 and v[0] == v[-1] == "'":
        return v[1:-1].replace("''", "'")
    if len(v) >= 2 and v[0] == v[-1] == '"':
        return bytes(v[1:-1], "utf-8").decode("unicode_escape")
    low = v.lower()
    if low in ("true", "false"):
        return low == "true"
    if low in ("null", "~", ""):
        return None
    if re.fullmatch(r"-?\d+", v):
        return int(v)
    return v


def _split_top(s, sep=","):
    parts, depth, quote, cur = [], 0, None, ""
    for ch in s:
        if quote:
            cur += ch
            if ch == quote:
                quote = None
        elif ch in "'\"":
            quote = ch
            cur += ch
        elif ch in "[{":
            depth += 1
            cur += ch
        elif ch in "]}":
            depth -= 1
            cur += ch
        elif ch == sep and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    if cur.strip():
        parts.append(cur)
    return parts


def _flow(v):
    if v.startswith("["):
        return [_scalar(p) for p in _split_top(v[1:-1])]
    out = {}
    for part in _split_top(v[1:-1]):
        k, _, rest = part.partition(":")
        out[_scalar(k)] = _scalar(rest)
    return out


def _strip_comment(s):
    quote = None
    for i, ch in enumerate(s):
        if quote:
            if ch == quote:
                quote = None
        elif ch in "'\"":
            quote = ch
        elif ch == "#" and (i == 0 or s[i - 1] in " \t"):
            return s[:i].rstrip()
    return s.rstrip()


def _split_kv(body):
    quote = None
    for i, ch in enumerate(body):
        if quote:
            if ch == quote:
                quote = None
        elif ch in "'\"":
            quote = ch
        elif ch == ":" and (i + 1 == len(body) or body[i + 1] in " \t"):
            return _scalar(body[:i]), body[i + 1:].strip()
    return None


class _MiniYaml:
    """The subset of YAML that GitHub workflow files use. No anchors, no tags."""

    def __init__(self, text):
        self.lines = text.replace("\r\n", "\n").split("\n")
        self.i = 0

    def _skip(self):
        while self.i < len(self.lines):
            s = self.lines[self.i].strip()
            if s and not s.startswith("#") and s != "---":
                return
            self.i += 1

    @staticmethod
    def _ind(line):
        return len(line) - len(line.lstrip(" "))

    def parse(self):
        self._skip()
        if self.i >= len(self.lines):
            return None
        return self._node(self._ind(self.lines[self.i]))

    def _node(self, ind):
        body = self.lines[self.i][ind:]
        if body.startswith("- ") or body == "-":
            return self._seq(ind)
        return self._map(ind)

    def _seq(self, ind):
        out = []
        while True:
            self._skip()
            if self.i >= len(self.lines):
                break
            line = self.lines[self.i]
            body = line[ind:]
            if self._ind(line) != ind or not (body.startswith("- ") or body == "-"):
                break
            rest = body[2:] if body != "-" else ""
            if not rest.strip():
                self.i += 1
                self._skip()
                nxt = self.lines[self.i] if self.i < len(self.lines) else ""
                out.append(self._node(self._ind(nxt)) if self._ind(nxt) > ind else None)
            elif _split_kv(_strip_comment(rest)) and not rest.lstrip().startswith(("[", "{", "'", '"')):
                self.lines[self.i] = " " * (ind + 2) + rest
                out.append(self._map(ind + 2))
            else:
                self.i += 1
                out.append(_scalar(_strip_comment(rest)))
        return out

    def _map(self, ind):
        out = {}
        while True:
            self._skip()
            if self.i >= len(self.lines):
                break
            line = self.lines[self.i]
            body = line[ind:]
            if self._ind(line) != ind or body.startswith("- "):
                break
            kv = _split_kv(_strip_comment(body))
            if kv is None:
                raise ValueError("unparsed line %d: %r" % (self.i + 1, line))
            key, val = kv
            self.i += 1
            if re.fullmatch(r"[|>][+-]?\d*", val):
                out[key] = self._block(ind, val)
            elif val == "":
                self._skip()
                nxt = self.lines[self.i] if self.i < len(self.lines) else ""
                nind = self._ind(nxt)
                if self.i < len(self.lines) and (
                    nind > ind or (nind == ind and nxt[ind:].startswith("- "))
                ):
                    out[key] = self._node(nind)
                else:
                    out[key] = None
            else:
                while val.count("[") > val.count("]") or val.count("{") > val.count("}"):
                    val += " " + _strip_comment(self.lines[self.i].strip())
                    self.i += 1
                out[key] = _scalar(val)
        return out

    def _block(self, ind, header):
        buf = []
        while self.i < len(self.lines):
            line = self.lines[self.i]
            if line.strip() and self._ind(line) <= ind:
                break
            buf.append(line)
            self.i += 1
        while buf and not buf[-1].strip():
            buf.pop()
        nonblank = [l for l in buf if l.strip()]
        cut = min((self._ind(l) for l in nonblank), default=0)
        text = [l[cut:] if l.strip() else "" for l in buf]
        joined = "\n".join(text) if header.startswith("|") else " ".join(t for t in text if t)
        return joined if header.endswith("-") else joined + "\n"


def parse_workflow(text):
    try:
        import yaml  # type: ignore

        return yaml.safe_load(text)
    except ImportError:
        return _MiniYaml(text).parse()


# --- expressions and conditions ---------------------------------------------

_EXPR = re.compile(r"\$\{\{\s*(.*?)\s*\}\}")


def substitute(text, ctx):
    def one(m):
        key = m.group(1)
        if key in ctx:
            return ctx[key]
        raise Unsupported("expression ${{ %s }}" % key)

    return _EXPR.sub(one, text)


def eval_condition(cond, ctx):
    """True/False for the few conditions that are decidable locally, else Unsupported."""
    if cond is None:
        return True
    expr = str(cond).strip()
    m = _EXPR.fullmatch(expr)
    if m:
        expr = m.group(1)
    for clause in [c.strip() for c in expr.split("&&")]:
        if clause in ("true", "success()", "always()"):
            continue
        m = re.fullmatch(r"github\.event_name\s*(==|!=)\s*'([^']*)'", clause)
        if m:
            if (ctx["github.event_name"] == m.group(2)) != (m.group(1) == "=="):
                return False
            continue
        raise Unsupported("condition %r" % clause)
    return True


# --- planning -----------------------------------------------------------------


def _ver(text):
    m = re.match(r"v?(\d+)(?:\.(\d+))?", str(text or "").strip().lstrip("<>=^~ "))
    return (int(m.group(1)), int(m.group(2) or 0)) if m else None


def required_runtimes(job, read_file):
    """Floors a job declares through setup-node / setup-python, as {'node': (24, 0), ...}."""
    out = {}
    for raw in job.get("steps") or []:
        uses, with_ = str(raw.get("uses", "")), raw.get("with") or {}
        if uses.startswith("actions/setup-node"):
            v = with_.get("node-version") or (read_file(with_["node-version-file"]) if with_.get("node-version-file") else None)
            if _ver(v):
                out["node"] = _ver(v)
        elif uses.startswith("actions/setup-python") and _ver(with_.get("python-version")):
            out["python"] = _ver(with_.get("python-version"))
    return out


def local_runtime(name, floor=None):
    """(installed major, bin dir to prepend or None). A pinned toolchain under ~/.local/node<major>
    (the layout `npm install --prefix ~/.local/node24 node@24` makes) is used when the system one is too old."""
    cmd = {"node": ["node", "--version"], "python": [sys.executable, "--version"]}[name]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        have = _ver(r.stdout or r.stderr)
    except (OSError, subprocess.TimeoutExpired):
        have = None
    if name == "node" and floor and (have is None or have[0] < floor[0]):
        pinned = os.path.join(os.path.expanduser("~"), ".local", "node%d" % floor[0], "node_modules", ".bin")
        if os.path.exists(os.path.join(pinned, "node")):
            return (floor[0], 0), pinned
    return have, None


class Step:
    def __init__(self, workflow, job, name, script, env, workdir, shell):
        self.workflow, self.job, self.name = workflow, job, name
        self.needs = {}
        self.script, self.env, self.workdir, self.shell = script, env, workdir, shell
        self.setup_lines = []

    @property
    def key(self):
        return "%s::%s::%s" % (self.workflow, self.job, self.name)


def _triggers_on_pr(doc, base):
    on = doc.get("on", doc.get(True))
    if isinstance(on, str):
        return on == "pull_request"
    if isinstance(on, list):
        return "pull_request" in on
    if isinstance(on, dict) and "pull_request" in on:
        cfg = on["pull_request"] or {}
        branches = cfg.get("branches") if isinstance(cfg, dict) else None
        if branches:
            return any(fnmatch.fnmatch(base, b) for b in branches)
        return True
    return False


def _first_line(script):
    for line in script.splitlines():
        if line.strip() and not line.strip().startswith("#"):
            return line.strip()[:60]
    return "(empty)"


def build_plan(workflows, ctx, overrides=None, read_file=lambda path: None, runtimes=local_runtime):
    """workflows: {filename: parsed doc}. Returns (steps, skipped, setup_lines).

    skipped is a list of (key, reason). Nothing is dropped silently.
    """
    skip_patterns = [re.compile(p) for p in (overrides or {}).get("skip", [])]
    steps, skipped, setup = [], [], []
    for wf_name in sorted(workflows):
        doc = workflows[wf_name]
        if not isinstance(doc, dict) or not _triggers_on_pr(doc, ctx["github.base_ref"]):
            continue
        defaults = (doc.get("defaults") or {}).get("run") or {}
        for job_id, job in (doc.get("jobs") or {}).items():
            where = "%s::%s" % (wf_name, job_id)
            runs_on = str(job.get("runs-on", ""))
            if "ubuntu" not in runs_on and "${{" not in runs_on:
                skipped.append((where, "runs on %s, not Linux" % runs_on))
                continue
            if job.get("services") or job.get("container"):
                skipped.append((where, "needs services or a container"))
                continue
            if (job.get("strategy") or {}).get("matrix"):
                skipped.append((where, "matrix job"))
                continue
            try:
                if not eval_condition(job.get("if"), ctx):
                    continue
            except Unsupported as e:
                skipped.append((where, "job " + str(e)))
                continue
            job_env = job.get("env") or {}
            blocked_by = None
            floors = required_runtimes(job, read_file)
            jdefaults = (job.get("defaults") or {}).get("run") or defaults
            for idx, raw in enumerate(job.get("steps") or []):
                if "run" not in raw:
                    continue
                name = raw.get("name") or _first_line(raw["run"])
                step = Step(wf_name, job_id, name, raw["run"], {}, raw.get("working-directory")
                            or jdefaults.get("working-directory"), raw.get("shell") or jdefaults.get("shell"))
                if blocked_by:
                    skipped.append((step.key, "depends on skipped step %r" % blocked_by))
                    continue
                if any(p.search(step.key) for p in skip_patterns):
                    skipped.append((step.key, "skipped by %s" % OVERRIDE_FILE))
                    continue
                if "secrets." in raw["run"] or any("secrets." in str(v) for v in (raw.get("env") or {}).values()):
                    skipped.append((step.key, "needs secrets"))
                    continue
                try:
                    if not eval_condition(raw.get("if"), ctx):
                        continue
                    script = substitute(raw["run"], ctx)
                    step.env = {k: substitute(str(v), ctx) for k, v in {**job_env, **(raw.get("env") or {})}.items()}
                    if step.workdir:
                        step.workdir = substitute(str(step.workdir), ctx)
                except Unsupported as e:
                    skipped.append((step.key, str(e) + " cannot be evaluated locally"))
                    continue
                lines = script.splitlines()
                if any(re.match(r"^\s*(sudo\s+)?apt(-get)?\s", l) for l in lines):
                    skipped.append((step.key, "installs system packages (needs root)"))
                    blocked_by = step.name  # later steps in this job assume the install happened
                    continue
                kept = [l for l in lines if not INSTALL_LINE.match(l)]
                step.setup_lines = [(l.strip(), step.workdir or "") for l in lines if INSTALL_LINE.match(l)]
                setup.extend(step.setup_lines)
                step.script = "\n".join(kept)
                body = "\n".join(l for l in kept if l.strip() and not l.strip().startswith("#"))
                if not body.strip():
                    continue
                if NEEDS_GITHUB.search(step.script):
                    skipped.append((step.key, "talks to GitHub"))
                    continue
                if NEEDS_BROWSER.search(step.script) and not os.environ.get("PREPUSH_CI_E2E"):
                    skipped.append((step.key, "browser end-to-end run (set PREPUSH_CI_E2E=1 to include)"))
                    continue
                if LIVE_ADVISORY.search(step.script):
                    skipped.append((step.key, "depends on live advisory data, not the diff"))
                    continue
                if re.search(r"\bsudo\b", step.script):
                    skipped.append((step.key, "needs sudo"))
                    blocked_by = step.name  # later steps in this job assume the install happened
                    continue
                uses_tool = {"node": re.search(r"\b(node|npm|npx|pnpm|yarn)\b", step.script),
                             "python": re.search(r"\bpython3?\b|\bpip3?\b", step.script)}
                too_old = []
                for rt, floor in floors.items():
                    if not uses_tool.get(rt):
                        continue
                    have, bindir = runtimes(rt, floor)
                    if have is not None and have[0] < floor[0]:
                        too_old.append("%s %d needed, %d installed" % (rt, floor[0], have[0]))
                    elif bindir:
                        step.env.setdefault("PATH", bindir + os.pathsep + os.environ.get("PATH", ""))
                if too_old:
                    skipped.append((step.key, "runtime too old here (%s)" % ", ".join(too_old)))
                    continue
                steps.append(step)
    return steps, skipped, list(dict.fromkeys(setup))


# --- execution ------------------------------------------------------------------


def _git(repo, *args, timeout=None, check=False):
    return subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True,
                          timeout=timeout, check=check)


def default_base(repo):
    r = _git(repo, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    if r.returncode == 0 and "/" in r.stdout:
        return r.stdout.strip().split("/", 1)[1]
    return "main"


def load_workflows(repo, sha):
    names = _git(repo, "ls-tree", "--name-only", sha, ".github/workflows/").stdout.split()
    out, errors = {}, []
    for n in names:
        if not n.endswith((".yml", ".yaml")):
            continue
        text = _git(repo, "show", "%s:%s" % (sha, n)).stdout
        try:
            out[os.path.basename(n)] = parse_workflow(text)
        except Exception as e:  # a workflow this parser cannot read must surface, not vanish
            errors.append((os.path.basename(n), "unparseable workflow: %s" % e))
    return out, errors


def make_snapshot(repo, sha, base):
    """Worktree of sha, merged with origin/base. Returns (path, note)."""
    # Beside the repo, not inside .git or a dot directory: servers and test fixtures that refuse
    # dotfile paths would fail on the snapshot while passing in CI. Same filesystem lets node_modules hardlink.
    parent = os.path.dirname(os.path.abspath(repo))
    tmp = tempfile.mkdtemp(prefix="prepush-ci-", dir=parent if os.access(parent, os.W_OK) else None)
    snap = os.path.join(tmp, "tree")
    _git(repo, "worktree", "add", "--detach", "--quiet", snap, sha, check=True)
    note = ""
    try:
        _git(repo, "fetch", "--quiet", "--no-tags", "origin", base, timeout=FETCH_TIMEOUT)
    except subprocess.TimeoutExpired:
        note = "base fetch timed out; used the last fetched origin/%s" % base
    if _git(repo, "rev-parse", "--verify", "--quiet", "origin/%s" % base).returncode != 0:
        return snap, "no origin/%s to merge; tested the branch tip alone" % base
    if _git(snap, "merge-base", "--is-ancestor", "origin/%s" % base, "HEAD").returncode == 0:
        return snap, note
    merged = _git(snap, "-c", "user.name=prepush", "-c", "user.email=prepush@localhost",
                  "merge", "--no-edit", "--no-ff", "--quiet", "origin/%s" % base)
    if merged.returncode != 0:
        _git(snap, "merge", "--abort")
        return snap, ("CONFLICT: this branch does not merge cleanly with origin/%s, so CI would not "
                      "run on a PR. Tested the branch tip alone." % base)
    return snap, note


def ensure_history(repo):
    """Checks that read git history (pinned revisions, ancestry) fail falsely on a shallow clone."""
    shallow = _git(repo, "rev-parse", "--is-shallow-repository").stdout.strip() == "true"
    if not shallow:
        return None
    print("prepush-ci: shallow clone, fetching full history and tags once", flush=True)
    try:
        r = _git(repo, "fetch", "--quiet", "--unshallow", "--tags", "origin", timeout=300)
    except subprocess.TimeoutExpired:
        return "shallow clone and the unshallow fetch timed out; history-reading steps may fail falsely"
    return None if r.returncode == 0 else "shallow clone and unshallow failed; history-reading steps may fail falsely"


def _npm_dir(line):
    m = re.search(r"--prefix\s+(\S+)", line)
    return m.group(1) if m else ""


def ensure_deps(repo, setup):
    """Install once in the real checkout when a lockfile exists but its node_modules does not."""
    for line, workdir in setup:
        if not re.match(r"^npm\s+(ci|install|i)\b", line):
            continue
        d = os.path.join(workdir, _npm_dir(line))
        if os.path.exists(os.path.join(repo, d, "package-lock.json")) and not os.path.isdir(os.path.join(repo, d, "node_modules")):
            print("prepush-ci: %s/node_modules missing, running: %s" % (d or ".", line), flush=True)
            r = subprocess.run(line, shell=True, cwd=os.path.join(repo, workdir), capture_output=True, text=True, timeout=600)
            if r.returncode != 0:
                return "dependency install failed: %s" % r.stderr.strip()[-200:]
    return None


def link_deps(repo, snap, setup):
    """Give the snapshot the installed node_modules as real directories (a symlink would show up as
    an untracked file and fail 'build leaves the checkout clean' steps). Hardlinks, copy as fallback."""
    dirs = {""} | {os.path.join(w, _npm_dir(l)) for l, w in setup if re.match(r"^npm\b", l)}
    for d in sorted(dirs):
        src, dst = os.path.join(repo, d, "node_modules"), os.path.join(snap, d, "node_modules")
        if os.path.isdir(src) and not os.path.exists(dst):
            try:
                shutil.copytree(src, dst, symlinks=True, copy_function=os.link)
            except OSError:
                shutil.rmtree(dst, ignore_errors=True)
                shutil.copytree(src, dst, symlinks=True)


def scrubbed_env(root, extra=None):
    """The environment a PR-authored step sees: an allowlist, a scratch HOME with no
    credential files, and whatever PREPUSH_CI_PASS_ENV names (comma separated)."""
    names = set(ENV_ALLOW)
    names.update(n.strip() for n in os.environ.get("PREPUSH_CI_PASS_ENV", "").split(",") if n.strip())
    keep = {k: v for k, v in os.environ.items()
            if k in names or k.upper() in names or k.startswith(ENV_ALLOW_PREFIX)}
    home = os.path.join(root, "home")
    os.makedirs(home, exist_ok=True)
    keep.update(HOME=home, GIT_AUTHOR_NAME="prepush-ci", GIT_AUTHOR_EMAIL="prepush-ci@localhost",
                GIT_COMMITTER_NAME="prepush-ci", GIT_COMMITTER_EMAIL="prepush-ci@localhost",
                GIT_TERMINAL_PROMPT="0")
    keep.update(extra or {})
    return keep


def _is_root():
    return hasattr(os, "geteuid") and os.geteuid() == 0


def run_step(step, snap, env_base):
    cwd = os.path.join(snap, step.workdir) if step.workdir else snap
    sink = os.path.join(os.path.dirname(snap), "ci_sink")
    open(sink, "a").close()
    env = dict(env_base)
    env.update({v: sink for v in CI_PLUMBING_VARS})
    env.update(step.env)
    flags = ["-e", "-o", "pipefail"] if step.shell == "bash" else ["-e"]
    cmd = ["bash", "--noprofile", "--norc"] + flags + ["-c", step.script]
    start = time.time()
    try:
        r = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=STEP_TIMEOUT)
    except subprocess.TimeoutExpired:
        return "SKIPPED", "timed out after %ds, not verified" % STEP_TIMEOUT, "", time.time() - start
    out = (r.stdout + r.stderr).strip()
    if r.returncode == 0:
        return "PASSED", "", out, time.time() - start
    if r.returncode == 127:
        return "SKIPPED", "command not installed here, not verified", out, time.time() - start
    if MISSING_PACKAGE.search(out):
        return "SKIPPED", "a dependency is not installed here, not verified", out, time.time() - start
    if _is_root() and REFUSES_ROOT.search(out):
        # Not retried as another user: that run would see a different checkout owner, git and PATH
        # than CI does, and a pass from it could not be trusted.
        return "SKIPPED", "a tool refuses to run as root and this shell is root; not verified, CI covers it", out, time.time() - start
    return "FAILED", "exit %d" % r.returncode, out, time.time() - start


def verify(repo, sha, base, list_only=False):
    """Returns 0 when nothing failed, 1 otherwise."""
    workflows, parse_errors = load_workflows(repo, sha)
    branch = (_git(repo, "name-rev", "--name-only", "--no-undefined", sha).stdout.strip() or "HEAD")
    ctx = {"github.base_ref": base, "github.event.pull_request.base.ref": base,
           "github.head_ref": branch, "github.event_name": "pull_request", "github.sha": sha,
           "github.event.pull_request.head.sha": sha}
    try:
        overrides = json.loads(_git(repo, "show", "%s:%s" % (sha, OVERRIDE_FILE)).stdout or "{}")
    except ValueError:
        overrides = {}
        parse_errors.append((OVERRIDE_FILE, "invalid JSON, ignored"))
    probe = dict(ctx, **{"github.workspace": "<workspace>", "runner.temp": "<tmp>"})
    def read_file(path):
        return _git(repo, "show", "%s:%s" % (sha, path)).stdout

    steps, skipped, setup = build_plan(workflows, probe, overrides, read_file=read_file)
    skipped = parse_errors + skipped
    if list_only:
        for s in steps:
            print("WOULD RUN  %s" % s.key)
        for k, why in skipped:
            print("SKIPPED    %s  (%s)" % (k, why))
        return 0
    if not steps and not skipped:
        print("prepush-ci: no pull_request workflow steps in %s. NOTHING was checked." % sha[:10])
        return 0
    print("prepush-ci: checking %s against origin/%s (%d steps)" % (sha[:10], base, len(steps)), flush=True)
    dep_error = "; ".join(e for e in (ensure_history(repo), ensure_deps(repo, setup)) if e) or None
    snap, note = make_snapshot(repo, sha, base)
    root = os.path.dirname(snap)
    try:
        link_deps(repo, snap, setup)
        ctx = dict(ctx, **{"github.workspace": snap, "runner.temp": root})
        steps, skipped2, _ = build_plan(workflows, ctx, overrides, read_file=read_file)
        env_base = scrubbed_env(root, dict(CI="true", GITHUB_ACTIONS="true", GITHUB_EVENT_NAME="pull_request",
                                           GITHUB_BASE_REF=base, GITHUB_WORKSPACE=snap, RUNNER_TEMP=root))
        results = []
        if note:
            print("prepush-ci: %s" % note, flush=True)
        if dep_error:
            skipped2.append(("dependencies", dep_error))
        for step in steps:
            status, why, out, secs = run_step(step, snap, env_base)
            print("  %-7s %s (%.0fs)%s" % (status, step.key, secs, "  " + why if why else ""), flush=True)
            if status == "FAILED":
                print("\n".join("      | " + l for l in out.splitlines()[-40:]), flush=True)
            results.append((status, step.key, why))
        failed = [r for r in results if r[0] == "FAILED"]
        extra = [(k, w) for k, w in parse_errors + skipped2] + [(k, w) for s, k, w in results if s == "SKIPPED"]
        passed = sum(1 for r in results if r[0] == "PASSED")
        print("prepush-ci: %d passed, %d FAILED, %d skipped" % (passed, len(failed), len(extra)))
        for k, why in extra:
            print("  skipped: %s (%s)" % (k, why))
        if failed:
            print("prepush-ci: push blocked. Fix the failing step(s) above, or PREPUSH_CI_SKIP=1 to bypass.")
            return 1
        return 0
    finally:
        _git(repo, "worktree", "remove", "--force", snap)
        shutil.rmtree(root, ignore_errors=True)
        _git(repo, "worktree", "prune")


def run_hook(remote, stdin_lines):
    repo = _git(".", "rev-parse", "--show-toplevel").stdout.strip()
    base = default_base(repo)
    shas = []
    branches = {}
    for line in stdin_lines:
        parts = line.split()
        if len(parts) < 4:
            continue
        local_ref, local_sha, remote_ref = parts[0], parts[1], parts[2]
        if local_sha == ZERO_SHA or not remote_ref.startswith("refs/heads/"):
            continue
        if remote_ref == "refs/heads/%s" % base:
            print("prepush-ci: direct push to %s, not a PR. NOTHING was checked." % base)
            continue
        if local_sha not in shas:
            shas.append(local_sha)
        branches.setdefault(local_sha, []).append(remote_ref[len("refs/heads/"):])
    # Decided before any pushed workflow step runs, so a step cannot write its own receipt.
    review = {}
    if os.environ.get("PREPUSH_REVIEW_SKIP"):
        print("prepush-review: BYPASSED by PREPUSH_REVIEW_SKIP. No independent review was required.", file=sys.stderr)
    else:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import review_gate
        for sha in shas:
            review[sha] = review_gate.check(repo, sha, branches[sha], base)
    rc = 0
    if os.environ.get("PREPUSH_CI_SKIP"):
        print("prepush-ci: BYPASSED by PREPUSH_CI_SKIP. CI steps were not run. The review gate still applies.", file=sys.stderr)
    else:
        for sha in shas:
            rc = max(rc, verify(repo, sha, base))
    for sha, (ok, msg) in review.items():
        print("prepush-review: %s" % (msg or "not required for this branch or size") if ok
              else "prepush-review: push blocked, %s" % msg)
        rc = max(rc, 0 if ok else 1)
    return rc


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--hook", nargs="*", help="run as a git pre-push hook: <remote> <url>")
    ap.add_argument("--sha")
    ap.add_argument("--base")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--needed-node", action="store_true",
                    help="print Node majors this repo's PR workflows need that are newer than the installed one")
    a = ap.parse_args(argv)
    if a.hook is not None:
        return run_hook(a.hook[0] if a.hook else "", sys.stdin.read().splitlines())
    repo = _git(".", "rev-parse", "--show-toplevel").stdout.strip()
    sha = _git(repo, "rev-parse", a.sha or "HEAD").stdout.strip()
    if a.needed_node:
        workflows, _ = load_workflows(repo, sha)
        have = local_runtime("node")[0]
        need = {f[0] for d in workflows.values() if isinstance(d, dict) for j in (d.get("jobs") or {}).values()
                for f in [required_runtimes(j, lambda path: _git(repo, "show", "%s:%s" % (sha, path)).stdout).get("node")]
                if f and have and f[0] > have[0]}
        print(" ".join(str(n) for n in sorted(need)))
        return 0
    return verify(repo, sha, a.base or default_base(repo), list_only=a.list)


if __name__ == "__main__":
    sys.exit(main())

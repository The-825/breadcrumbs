#!/usr/bin/env python3
"""Auto-greenlight: label open agent PRs that are provably safe to merge.

TEMPLATE companion to auto-greenlight.yml. Synced verbatim to
.github/scripts/auto_greenlight.py by sync-ci-kit.yml.

A PR earns the approval label only when ALL of these hold on its current head:
  1. Head branch is in AGENT_PREFIX, same repository, base is the default
     branch, and the PR is not a draft.
  2. At least one check run exists and every check run completed without
     failure, cancellation, timeout or action_required, ignoring the merge
     gate's own job (it runs before the label exists).
  3. GitHub reports no merge conflict (mergeable_state not dirty/unknown).
  4. Codex reviewed this exact head and finished with no unresolved findings
     (see codex_verdict). No Codex review at all fails closed.
  5. No changed file is on the operator-only list (EXCLUDED plus the repo's
     own OWNER_ONLY globs), and the PR deletes or renames nothing. Those still
     wait for a human label.
  6. In the files customers read or pay from (the repo's CUSTOMER_TEXT globs),
     no added or removed line states a price or a refund or renewal term. This
     reads one line at a time, so a price put together from parts, or wording
     that names neither, is not caught. List whole terms pages in OWNER_ONLY.

A time-boxed trial can widen this. TRIAL_UNTIL is its last day (YYYY-MM-DD,
in TRIAL_ZONE). While it runs, an AGENTS.md change that touches nothing
outside the generated decision list does not count as a rules change, because
the list only repeats a ledger the same PR shows. With TRIAL_ONLY=true the
labeler does nothing once the trial is over. No date, or an unreadable one,
means no trial.

A label that is already present is left alone. A new push changes the head,
so every rule is evaluated again on the next run; the workflow's strip job
removes the label on that push, and after labeling the script re-reads the
head and withdraws the label if a push landed mid-evaluation. The script never merges;
it applies the label and asks the merge gate to re-evaluate.
"""
from __future__ import annotations

import base64
import datetime
import fnmatch
import html
import json
import os
import re
import subprocess
import sys
import time
import zoneinfo

CODEX_BOT = "chatgpt-codex-connector[bot]"
CODEX_MARKER = "codex-review-state:v1"
BAD_CONCLUSIONS = {"failure", "cancelled", "timed_out", "action_required", "startup_failure", "stale"}
# "relied on" judges the PR body, which can be fixed without a new head, so its earlier failures stay on
# the head for good. A gate that asks for that line checks it again itself before it merges.
GATE_JOB_NAMES = {"relied on", "automerge", "auto-merge", "merge", "squash merge", "auto-merge agent prs", "label agent prs"}

# Operator-only paths: merge machinery, deploy and promotion, schema changes,
# secrets and environment config, dependency manifests. Globs use fnmatch,
# so "*" also matches "/".
EXCLUDED = (
    ".github/*",
    "*.env", "*.env.*", ".env*", "*secret*", "*credential*", "*.pem", ".npmrc", "*/.npmrc", ".gitleaks*",
    "netlify.toml", "*/netlify.toml", "vercel.json", "fly.toml", "Dockerfile*", "*/Dockerfile*", "app.yaml",
    "compose*.y*ml", "*/compose*.y*ml", "docker-compose*", "*/docker-compose*", "_redirects", "*/_redirects", "supabase/config.toml",
    "cloudbuild*.yaml",
    "*deploy*", "*promot*", "*release*",
    "*migration*", "*migrations/*", "*.sql",
    "package.json", "package-lock.json", "pnpm-lock.yaml", "yarn.lock",
    "*/package.json", "*/package-lock.json", "*/pnpm-lock.yaml", "*/yarn.lock",
    "requirements*.txt", "pyproject.toml", "poetry.lock", "Pipfile*", "uv.lock",
    "*/requirements*.txt", "*/pyproject.toml", "*/poetry.lock", "*/Pipfile*", "*/uv.lock",
    "AGENTS.md", "CLAUDE.md", "GEMINI.md",
    ".claude/*", ".agents/*", ".githooks/*", ".codex/*", ".mcp.json",
)
# Agent tools load these from any folder, by this exact spelling. A docs page named agents.md is not one.
RULES_NAMES = {"AGENTS.md", "AGENTS.override.md", "CLAUDE.md", "CLAUDE.local.md", "GEMINI.md"}
RULES_FILE = "AGENTS.md"
LIST_START, LIST_END = "<!-- decisions in force: start -->", "<!-- decisions in force: end -->"

# What a customer is promised: an amount ("$29", "$<b>29", "USD 29", "29/month"), a price set in code
# ("standardMonthly: 49"), or a refund, renewal, billing period or cancellation term.
PERIOD = r"(?:month|annual|year|quarter|week)(?:ly)?"
CURRENCY = r"(?:USD|EUR|GBP|CAD|AUD)"
GAP = r"(?:\s|&nbsp;|&#0*160;|<[^>]*>)*"
PROMISE = re.compile(
    rf"(?:[$€£¥]|&#0*36;|&(?:dollar|euro|pound|yen);|\b{CURRENCY}){GAP}\d"
    # "39 USD", "39 dollars", "39/month". Not a year of money ("2024 dollars") or "2/yr".
    rf"|\d{GAP}{CURRENCY}\b"
    r"|(?<!\d)(?!(?:19|20)\d\d\s)\d[\d,.]*\s?(?:dollars|euros|pounds|cents)\b"
    rf"|\d\d{GAP}(?:/|\bper\b|\ban?\b)\s?(?:month|mo|year|yr)\b"
    rf"|(?:price|amount|usd|{PERIOD})(?:_?(?:cents|minor|amount|price|usd))?[\"']?\s*[:=]\s*[\"']?\d"
    r"|refund|money[- ]back|\brenew(?:s|als?|ed|ing)?\b|cancell?ation|\bnotice period\b|\bfree trial\b|\bdiscount|\d ?% off\b"
    rf"|\b(?:{PERIOD}|recurring)\s+(?:\w+\s+)?(?:subscription|plan|billing|charge|payment)s?\b"
    rf"|\b(?:billed|charged)\s+(?:\w+\s+)?(?:{PERIOD}|each|every|per)\b"
    r"|\bto cancel\b|\bcancel (?:any ?time|your|my)\b|\buntil (?:\w+ ){0,3}cancel",
    re.IGNORECASE)


def trial_running(until: str, zone: str, now: datetime.datetime | None = None) -> bool:
    """Whether today, in that zone, is on or before the trial's last day."""
    if not until:
        return False
    try:
        last, tz = datetime.date.fromisoformat(until), zoneinfo.ZoneInfo(zone)
    except (ValueError, zoneinfo.ZoneInfoNotFoundError) as exc:
        print(f"trial off: cannot read its last day {until!r} in zone {zone!r}: {exc}")
        return False
    return (now or datetime.datetime.now(datetime.timezone.utc)).astimezone(tz).date() <= last


def outside_list(text: str) -> tuple[str, str] | None:
    """The rules file without its generated list, or None when the markers are not one clean pair."""
    if text.count(LIST_START) != 1 or text.count(LIST_END) != 1:
        return None
    before, rest = text.split(LIST_START)
    if LIST_END not in rest:
        return None
    return before, rest.split(LIST_END)[1]


def list_only_change(before: str, after: str) -> bool:
    old, new = outside_list(before), outside_list(after)
    return old is not None and old == new


def excluded_reason(files: list[dict], extra: tuple[str, ...] = ()) -> str | None:
    for f in files:
        name = f.get("filename", "")
        status = f.get("status", "")
        if status in ("removed", "renamed"):
            return f"{status}: {name}"
        low = name.lower()
        for pattern in EXCLUDED + extra:
            if fnmatch.fnmatch(low, pattern.lower()):
                return f"operator-only path: {name}"
        if name.rsplit("/", 1)[-1] in RULES_NAMES:
            return f"operator-only path: {name}"
    return None


def promise_reason(files: list[dict], customer_text: tuple[str, ...]) -> str | None:
    """Why a change to what customers are promised needs the operator, or None when nothing shows one."""
    for f in files:
        name = f.get("filename", "")
        if not any(fnmatch.fnmatch(name.lower(), g.lower()) for g in customer_text):
            continue
        patch = f.get("patch")
        if patch is None:
            # GitHub leaves the diff out when a file is binary or too large. No changed lines means nothing to read.
            if f.get("changes"):
                return f"customer file too large to check: {name}"
            continue
        if any(line[:1] in "+-" and PROMISE.search(line) for line in patch.splitlines()):
            return f"customer price or terms: {name}"
    return None


def checks_green(runs: list[dict]) -> tuple[bool, str]:
    runs = [r for r in runs if (r.get("name") or "").strip().lower() not in GATE_JOB_NAMES]
    if not runs:
        return False, "no check runs on head"
    if any(r.get("status") != "completed" for r in runs):
        return False, "checks still running"
    bad = [r.get("name") for r in runs if (r.get("conclusion") or "") in BAD_CONCLUSIONS]
    if bad:
        return False, "checks failing: " + ", ".join(sorted(set(map(str, bad))))
    return True, "green"


def _codex_state(body: str) -> dict | None:
    text = html.unescape(body or "")
    i = text.find(CODEX_MARKER)
    if i < 0:
        return None
    j, k = text.find("{", i), text.find("-->", i)
    if j < 0 or k < j:
        return None
    try:
        return json.loads(text[j:k].strip())
    except ValueError:
        return None


def codex_verdict(head_sha: str, comments: list[dict]) -> str:
    """clean | running | stale | none | failed | findings | inconclusive.

    A completed code review of the head must explicitly report no unresolved
    findings. The security track remains supplemental and can block approval.
    """
    states = [st for c in comments
              if (c.get("user") or {}).get("login") == CODEX_BOT
              and (st := _codex_state(c.get("body") or ""))]
    if not states:
        return "none"
    code = [st["code_review"] for st in states
            if isinstance(st.get("code_review"), dict) and st["code_review"].get("commit_sha")]
    sec = [st["security_review"] for st in states
           if isinstance(st.get("security_review"), dict) and st["security_review"].get("commit_sha")]
    current = [r for r in code if r.get("commit_sha") == head_sha]
    if not current:
        return "stale" if code else "none"
    reviews = current + sec
    if any(r.get("status") in (None, "running", "queued", "pending") for r in reviews):
        return "running"
    if any(r.get("status") != "completed" for r in reviews):
        return "failed"
    if any(r.get("has_unresolved_findings") for r in reviews):
        return "findings"
    if any(r.get("has_unresolved_findings") is not False for r in current):
        return "inconclusive"
    return "clean"


def decide(pr: dict, runs: list[dict], comments: list[dict], files: list[dict],
           prefixes: list[str], default_branch: str, label: str,
           owner_only: tuple[str, ...] = (), customer_text: tuple[str, ...] = ()) -> tuple[bool, str]:
    head = pr.get("head") or {}
    if pr.get("draft"):
        return False, "draft"
    if not any((head.get("ref") or "").startswith(p) for p in prefixes):
        return False, "not an agent branch"
    if (head.get("repo") or {}).get("full_name") != (pr.get("base") or {}).get("repo", {}).get("full_name"):
        return False, "cross-repository head"
    if (pr.get("base") or {}).get("ref") != default_branch:
        return False, "base is not the default branch"
    if any(lb.get("name") == label for lb in pr.get("labels") or []):
        return False, "already labeled"
    state = pr.get("mergeable_state")
    if state in (None, "unknown"):
        return False, "mergeability not computed yet"
    if state == "dirty":
        return False, "merge conflict"
    reason = excluded_reason(files, owner_only) or promise_reason(files, customer_text)
    if reason:
        return False, reason
    ok, why = checks_green(runs)
    if not ok:
        return False, why
    verdict = codex_verdict(head.get("sha", ""), comments)
    if verdict != "clean":
        return False, f"codex review {verdict}"
    return True, "safe"


def gh_json(path: str) -> list | dict:
    out = subprocess.run(["gh", "api", "--paginate", "--slurp", path],
                         capture_output=True, text=True, check=True, timeout=120).stdout
    pages = json.loads(out)
    if pages and isinstance(pages[0], list):
        return [x for page in pages for x in page]
    if pages and isinstance(pages[0], dict) and "check_runs" in pages[0]:
        return [x for page in pages for x in page["check_runs"]]
    return pages[0] if pages else {}


def read_pr(repo: str, n: int) -> dict:
    """The PR once GitHub has worked out whether it merges. The first read is what starts that work."""
    for wait in (3, 6, 0):
        pr = gh_json(f"repos/{repo}/pulls/{n}")
        if pr.get("state") != "open" or pr.get("mergeable_state") not in (None, "unknown"):
            break
        time.sleep(wait)
    return pr


def without_list_change(repo: str, pr: dict, files: list[dict]) -> list[dict]:
    """The files that still need judging: AGENTS.md drops out when only its generated list changed."""
    if not any(f.get("filename") == RULES_FILE and f.get("status") == "modified" for f in files):
        return files

    def text(ref: str) -> str:
        # Errors are left in as marks, so a file that is not clean text can still be compared.
        return base64.b64decode(gh_json(f"repos/{repo}/contents/{RULES_FILE}?ref={ref}")["content"]).decode(errors="surrogateescape")

    head = pr["head"]["sha"]
    base = gh_json(f"repos/{repo}/compare/{pr['base']['ref']}...{head}?per_page=100")["merge_base_commit"]["sha"]
    if not list_only_change(text(base), text(head)):
        return files
    return [f for f in files if f.get("filename") != RULES_FILE]


def withdraw(repo: str, n: int, label: str) -> None:
    """Take the label off, trying three times. An already missing label is fine."""
    path = f"repos/{repo}/issues/{n}/labels"
    for wait in (2, 5, 0):
        try:
            subprocess.run(["gh", "api", "-X", "DELETE", f"{path}/{label}"], capture_output=True, timeout=60)
            if label not in [x["name"] for x in gh_json(f"{path}?per_page=100")]:
                return
            problem = "still there after a delete"
        except (subprocess.SubprocessError, ValueError) as exc:
            problem = str(exc)
        print(f"::warning::#{n} could not withdraw {label}: {problem}")
        time.sleep(wait)
    raise RuntimeError(f"REMOVE {label} FROM #{n} BY HAND: it was not finished and could not be withdrawn ({problem})")


def main() -> int:
    trial = trial_running(os.environ.get("TRIAL_UNTIL", "").strip(), os.environ.get("TRIAL_ZONE", "UTC").strip())
    if os.environ.get("TRIAL_ONLY", "").strip().lower() == "true" and not trial:
        print("The trial is over, so approval labels are the operator's again.")
        return 0
    owner_only, customer_text = (tuple(g.strip() for g in os.environ.get(key, "").split(",") if g.strip())
                                 for key in ("OWNER_ONLY", "CUSTOMER_TEXT"))
    repo = os.environ["REPO"]
    label = os.environ["APPROVAL_LABEL"]
    prefixes = [p for p in os.environ.get("AGENT_PREFIX", "claude/,codex/").split(",") if p]
    gate = os.environ.get("MERGE_GATE_WORKFLOW", "")
    only = os.environ.get("ONLY_PR", "").strip()
    default_branch = gh_json(f"repos/{repo}")["default_branch"]
    numbers = [int(only)] if only else [p["number"] for p in gh_json(f"repos/{repo}/pulls?state=open&per_page=100")]
    summary = ["## Auto-greenlight", "", "| PR | Verdict |", "|---|---|"]

    def evaluate(n: int) -> str | None:
        pr = read_pr(repo, n)
        if pr.get("state") != "open":
            return None
        sha = pr["head"]["sha"]
        runs = gh_json(f"repos/{repo}/commits/{sha}/check-runs?per_page=100")
        comments = gh_json(f"repos/{repo}/issues/{n}/comments?per_page=100")
        files = gh_json(f"repos/{repo}/pulls/{n}/files?per_page=100")
        if len(files) >= 3000:
            ok, why = False, "file list truncated"
        else:
            ok, why = decide(pr, runs, comments, without_list_change(repo, pr, files) if trial else files,
                             prefixes, default_branch, label, owner_only, customer_text)
        if ok:
            keep = False
            try:
                subprocess.run(["gh", "api", "-X", "POST", f"repos/{repo}/issues/{n}/labels",
                                "-f", f"labels[]={label}"], check=True, capture_output=True, timeout=60)
                # A push between the evaluation above and the label would leave an
                # approval on a head nobody checked, and its synchronize event ran
                # before the label existed, so the strip job had nothing to remove.
                # Re-read the head after labeling and withdraw if it moved.
                now = gh_json(f"repos/{repo}/pulls/{n}")["head"]["sha"]
                if now != sha:
                    return f"head moved {sha[:7]} -> {now[:7]} while labeling; label withdrawn"
                if gate:
                    subprocess.run(["gh", "workflow", "run", gate, "--repo", repo, "-f", f"pr_number={n}"],
                                   check=True, capture_output=True, text=True, timeout=60)
                keep = True
                why = f"labeled {label} on {sha[:7]}"
            finally:
                # A label nobody finished checking could merge a newer head, or read
                # as done while the gate never woke.
                if not keep:
                    withdraw(repo, n, label)
        return why

    failed = False
    for n in numbers:
        try:
            why = evaluate(n)
        except (subprocess.SubprocessError, RuntimeError, ValueError, KeyError, TypeError) as exc:
            # One unreadable PR must not stop the rest. The run still ends red.
            failed, why = True, f"not finished: {exc}"
            print(getattr(exc, "stderr", None) or "")
            print(f"::error::#{n} {why}")
        if why is None:
            continue
        summary.append(f"| #{n} | {why} |")
        print(f"#{n}: {why}")
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a") as fh:
            fh.write("\n".join(summary) + "\n")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())

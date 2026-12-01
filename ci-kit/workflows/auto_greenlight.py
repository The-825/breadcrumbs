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
  5. No changed file is on the operator-only list (EXCLUDED), and the PR
     deletes or renames nothing. Those still wait for a human label.

A label that is already present is left alone. A new push changes the head,
so every rule is evaluated again on the next run; the workflow's strip job
removes the label on that push, and after labeling the script re-reads the
head and withdraws the label if a push landed mid-evaluation. The script never merges;
it applies the label and asks the merge gate to re-evaluate.
"""
from __future__ import annotations

import fnmatch
import html
import json
import os
import subprocess
import sys

CODEX_BOT = "chatgpt-codex-connector[bot]"
CODEX_MARKER = "codex-review-state:v1"
BAD_CONCLUSIONS = {"failure", "cancelled", "timed_out", "action_required", "startup_failure", "stale"}
GATE_JOB_NAMES = {"automerge", "auto-merge", "merge", "squash merge", "auto-merge agent prs", "label agent prs"}

# Operator-only paths: merge machinery, deploy and promotion, schema changes,
# secrets and environment config, dependency manifests. Globs use fnmatch,
# so "*" also matches "/".
EXCLUDED = (
    ".github/*",
    "*.env", "*.env.*", ".env*", "*secret*", "*credential*",
    "netlify.toml", "vercel.json", "fly.toml", "Dockerfile", "*/Dockerfile", "app.yaml", "cloudbuild*.yaml",
    "*deploy*", "*promot*", "*release*",
    "*migration*", "*migrations/*", "*.sql",
    "package.json", "package-lock.json", "pnpm-lock.yaml", "yarn.lock",
    "requirements*.txt", "pyproject.toml", "poetry.lock", "Pipfile*", "uv.lock",
    "AGENTS.md", "CLAUDE.md", "GEMINI.md", ".claude/settings*.json", ".codex/*", ".mcp.json",
)


def excluded_reason(files: list[dict]) -> str | None:
    for f in files:
        name = f.get("filename", "")
        status = f.get("status", "")
        if status in ("removed", "renamed"):
            return f"{status}: {name}"
        low = name.lower()
        for pattern in EXCLUDED:
            if fnmatch.fnmatch(low, pattern.lower()):
                return f"operator-only path: {name}"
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
    """clean | running | stale | none | failed | findings.

    The code track, when it has run on this PR, must have reviewed the head.
    The security track runs once at open and is judged on its own commit;
    when it is the only track, it must also have reviewed the head.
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
    if code:
        current = [r for r in code if r.get("commit_sha") == head_sha]
        if not current:
            return "stale"
        reviews = current + sec
    else:
        current = [r for r in sec if r.get("commit_sha") == head_sha]
        if not current:
            return "stale" if sec else "none"
        reviews = current
    if any(r.get("status") in (None, "running", "queued", "pending") for r in reviews):
        return "running"
    if any(r.get("status") != "completed" for r in reviews):
        return "failed"
    if any(r.get("has_unresolved_findings") for r in reviews):
        return "findings"
    return "clean"


def decide(pr: dict, runs: list[dict], comments: list[dict], files: list[dict],
           prefixes: list[str], default_branch: str, label: str) -> tuple[bool, str]:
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
    reason = excluded_reason(files)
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


def main() -> int:
    repo = os.environ["REPO"]
    label = os.environ["APPROVAL_LABEL"]
    prefixes = [p for p in os.environ.get("AGENT_PREFIX", "claude/,codex/").split(",") if p]
    gate = os.environ.get("MERGE_GATE_WORKFLOW", "")
    only = os.environ.get("ONLY_PR", "").strip()
    default_branch = gh_json(f"repos/{repo}")["default_branch"]
    numbers = [int(only)] if only else [p["number"] for p in gh_json(f"repos/{repo}/pulls?state=open&per_page=100")]
    summary = ["## Auto-greenlight", "", "| PR | Verdict |", "|---|---|"]
    for n in numbers:
        pr = gh_json(f"repos/{repo}/pulls/{n}")
        if pr.get("state") != "open":
            continue
        sha = pr["head"]["sha"]
        runs = gh_json(f"repos/{repo}/commits/{sha}/check-runs?per_page=100")
        comments = gh_json(f"repos/{repo}/issues/{n}/comments?per_page=100")
        files = gh_json(f"repos/{repo}/pulls/{n}/files?per_page=100")
        if len(files) >= 3000:
            ok, why = False, "file list truncated"
        else:
            ok, why = decide(pr, runs, comments, files, prefixes, default_branch, label)
        if ok:
            subprocess.run(["gh", "api", "-X", "POST", f"repos/{repo}/issues/{n}/labels",
                            "-f", f"labels[]={label}"], check=True, capture_output=True, timeout=60)
            # A push between the evaluation above and the label would leave an
            # approval on a head nobody checked, and its synchronize event ran
            # before the label existed, so the strip job had nothing to remove.
            # Re-read the head after labeling and withdraw if it moved.
            now = gh_json(f"repos/{repo}/pulls/{n}")["head"]["sha"]
            if now != sha:
                subprocess.run(["gh", "api", "-X", "DELETE", f"repos/{repo}/issues/{n}/labels/{label}"],
                               check=True, capture_output=True, timeout=60)
                why = f"head moved {sha[:7]} -> {now[:7]} while labeling; label withdrawn"
            else:
                if gate:
                    subprocess.run(["gh", "workflow", "run", gate, "--repo", repo, "-f", f"pr_number={n}"],
                                   capture_output=True, timeout=60)
                why = f"labeled {label} on {sha[:7]}"
        summary.append(f"| #{n} | {why} |")
        print(f"#{n}: {why}")
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a") as fh:
            fh.write("\n".join(summary) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

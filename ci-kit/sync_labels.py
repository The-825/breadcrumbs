#!/usr/bin/env python3
"""sync_labels.py: make a repo's labels match ci-kit/labels.json.

Why: when some repos only know the old approval label and others accept the new one,
the owner has to guess which label to apply per repo. One manifest, applied the
same way everywhere, ends the guessing.

Creates missing labels and corrects name case, color or description drift. A case
fix renames the label in place, which keeps it on every PR and issue. It never
deletes a label, because deleting strips it from everything that carries it.

Assumes: Python 3.9+, the GitHub CLI (`gh`) authenticated with write access to the
repo's issues. Dry run by default.

Usage:
    python3 ci-kit/sync_labels.py OWNER/REPO                       # show the plan
    python3 ci-kit/sync_labels.py OWNER/REPO --apply
    python3 ci-kit/sync_labels.py OWNER/REPO --groups core,dependabot --apply
    python3 ci-kit/sync_labels.py --selftest
"""

import argparse
import json
import subprocess
import sys
import urllib.parse
from pathlib import Path

MANIFEST = Path(__file__).with_name("labels.json")


def load_groups(groups, manifest=MANIFEST):
    data = json.loads(Path(manifest).read_text())["groups"]
    unknown = [g for g in groups if g not in data]
    if unknown:
        raise SystemExit("unknown group(s): " + ", ".join(unknown))
    return [label for g in groups for label in data[g]]


def plan(wanted, existing):
    """Return (creates, updates). existing maps lowercase name -> label dict."""
    creates, updates = [], []
    for label in wanted:
        have = existing.get(label["name"].lower())
        if have is None:
            creates.append(label)
            continue
        same = (have["name"] == label["name"]
                and have["color"].lower() == label["color"].lower()
                and (have.get("description") or "") == label["description"])
        if not same:
            updates.append((have["name"], label))
    return creates, updates


def gh(args):
    done = subprocess.run(["gh", "api", *args], capture_output=True, text=True)
    if done.returncode:
        raise SystemExit("gh api %s failed: %s" % (" ".join(args[:3]), done.stderr.strip()))
    return done.stdout


def fetch_existing(repo):
    existing, page = {}, 1
    while True:
        rows = json.loads(gh(["repos/%s/labels?per_page=100&page=%d" % (repo, page)]))
        for row in rows:
            existing[row["name"].lower()] = row
        if len(rows) < 100:
            return existing
        page += 1


def apply_plan(repo, creates, updates):
    for label in creates:
        gh(["-X", "POST", "repos/%s/labels" % repo, "-f", "name=" + label["name"],
            "-f", "color=" + label["color"], "-f", "description=" + label["description"]])
    for current, label in updates:
        gh(["-X", "PATCH", "repos/%s/labels/%s" % (repo, urllib.parse.quote(current, safe="")),
            "-f", "new_name=" + label["name"], "-f", "color=" + label["color"],
            "-f", "description=" + label["description"]])


def selftest():
    wanted = [
        {"name": "ship-it", "color": "0E8A16", "description": "d"},
        {"name": "bug", "color": "D73A4A", "description": "b"},
        {"name": "greenlight", "color": "0E8A16", "description": "alias"},
    ]
    existing = {
        "ship-it": {"name": "ship-it", "color": "0e8a16", "description": "d"},
        "greenlight": {"name": "greenlight", "color": "0e8a16", "description": ""},
    }
    creates, updates = plan(wanted, existing)
    assert [c["name"] for c in creates] == ["bug"], creates
    assert [u[0] for u in updates] == ["greenlight"], updates
    assert plan(wanted[:1], existing) == ([], []), "case-insensitive color match must be a no-op"
    # GitHub label names are case-insensitive, but gates compare names exactly.
    _, updates = plan(wanted[:1], {"ship-it": {"name": "Ship-It", "color": "0E8A16", "description": "d"}})
    assert [u[0] for u in updates] == ["Ship-It"], updates
    manifest = json.loads(MANIFEST.read_text())["groups"]
    names = [label["name"] for group in manifest.values() for label in group]
    assert len(names) == len(set(names)), "duplicate label in manifest"
    assert all(len(label["color"]) == 6 for group in manifest.values() for label in group)
    print("sync_labels selftest: ok")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("repo", nargs="?")
    ap.add_argument("--groups", default="core")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    if not args.repo:
        ap.error("repo is required")
    wanted = load_groups([g for g in args.groups.split(",") if g])
    creates, updates = plan(wanted, fetch_existing(args.repo))
    for label in creates:
        print("create  " + label["name"])
    for current, label in updates:
        print("update  " + current)
    if not creates and not updates:
        print("labels already match")
    if args.apply:
        apply_plan(args.repo, creates, updates)
        print("applied: %d created, %d updated" % (len(creates), len(updates)))
    elif creates or updates:
        print("dry run; add --apply to make these changes")


if __name__ == "__main__":
    sys.exit(main())

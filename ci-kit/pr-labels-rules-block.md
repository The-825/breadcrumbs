Assumes the label-driven merge gate and auto-greenlight from this kit. Paste everything between the markers into your rules file.

<!-- pr-labels:begin -->
## PR labels and merge

- `ship-it` is the one approval label. `greenlight` is a deprecated alias that every gate still accepts; never apply it to new PRs.
- A PR with a current `ship-it` merges once required checks are green. Never merge by hand.
- Auto-greenlight applies `ship-it` itself when a PR is ready, green, conflict-free and reviewed clean on its current head and touches nothing on the operator-only list. A push removes the label.
- The standard label set is `labels.json` in the breadcrumbs CI kit. From a breadcrumbs checkout, `python3 ci-kit/sync_labels.py OWNER/REPO --apply` matches a repo to it. It creates and updates, never deletes.
<!-- pr-labels:end -->

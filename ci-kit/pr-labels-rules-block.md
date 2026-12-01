<!-- pr-labels:begin -->
## PR labels and merge

- `ship-it` is the one approval label. `greenlight` is a deprecated alias that every gate still accepts; never apply it to new PRs.
- A PR with a current `ship-it` merges once required checks are green. Never merge by hand.
- Auto-greenlight applies `ship-it` itself when a PR is ready, green, conflict-free and reviewed clean on its current head and touches nothing on the operator-only list. A push removes the label.
- Standard labels live in `ci-kit/labels.json`. Run `python3 ci-kit/sync_labels.py OWNER/REPO --apply` to match them. It creates and updates, never deletes.
<!-- pr-labels:end -->

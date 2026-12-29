# CI kit

The failure this kit prevents: an agent-written PR that quietly breaks an invariant no
human re-checked, a raw view definition outside the versioned layer, a duplicate
migration number, a merge nobody actually approved. Everything here is runnable
enforcement, not advice: copy it into your repo, adapt the parameters at the top of each
file, and the invariants hold on every PR from then on. Adopt it at commit one if you
can ([docs/day-one-mandates.md](../docs/day-one-mandates.md), mandate 1); a gate added
late launches with grandfathered violations to burn down.

## What's in the kit

| Piece | What it is |
|---|---|
| [guards/](guards/) | Nine parameterized lint guards (inline style/script, env-var registry, raw fetch, magic limits, raw CREATE VIEW, PII in fixtures, silent catches, context budget, valid UTF-8), each proven by must-fail and must-pass fixtures under `guards/tests/`. The PII guard also ships a `--stdin` mode so a pre-push git guard and a PreToolUse outbound hook can share its detector instead of each growing their own; see `../templates/hooks/outbound-pii-screen.md`. Three more guards on the shelf do not walk the tree, so they get their own workflow step rather than a row in `run_guards.sh`: the authority-citation guard (see [../docs/authority-ledger.md](../docs/authority-ledger.md)), `guard_no_provenance_leak.py`, which screens commit messages and PR bodies before they become public, and `guard_no_new_em_dash.py`, which fails on an em-dash in a line the change added and leaves older text alone. The silent-catch guard has a `--since <branch>` mode that checks only the errors a change touched, so a repo with old ones can adopt it today. |
| [migrations/](migrations/README.md) | The migration runner (numbering integrity plus the applied ledger) and the merge-time policy checks, with tests. Its README carries the claim-first ledger rule. |
| [workflows/](workflows/) | The fail-closed automerge gate (`automerge.yml`) and the unprivileged `merge-gate-signal.yml` that wakes it on ready and approval, with its extracted decision script and tests, the merge-lane companion workflows (`greenlight-all.yml`, `greenlight-command.yml`, `auto-greenlight.yml` with its rules in `auto_greenlight.py`), a [secret scan](workflows/secret-scan.yml) of the whole history, and two pattern docs: [AUTOMERGE_GOTCHAS.md](workflows/AUTOMERGE_GOTCHAS.md) and [MERGE_LANE_COMPANIONS.md](workflows/MERGE_LANE_COMPANIONS.md). |
| [`.github/workflows/sync-ci-kit.yml`](../.github/workflows/sync-ci-kit.yml) | Reusable `workflow_call` that keeps a downstream repo's copy of the greenlight workflows and the auto-greenlight rules script in step with the templates above. A one-time copy-paste adoption drifts silently after that (the same bug got fixed independently in six different repos before this existed); a thin per-repo wrapper calling this on a schedule turns future template fixes into a PR instead of a rediscovery. Preview-only by default. [App setup](workflows/sync-app-setup.md) enables scoped PR publishing. Not specific to this repo: any repo can call it. |
| [preflight/](preflight/README.md) | Catches the branch collision BEFORE the push: whether the branch is behind its base, whether another open branch touches the same files (the stacked-PR problem GitHub does not solve), placeholder commit subjects, and repeated base merges. A check that cannot run reports SKIPPED, never PASSED. 19 self-tests. |
| [prepush/](prepush/README.md) | Runs the repo's own `pull_request` CI steps on the exact commit you are about to push, merged with the base branch, so a red check is found before the push instead of after the re-run. It reads the workflow files rather than keeping its own list, so a step added to CI is checked on the next push. Anything it cannot run is listed SKIPPED with the reason. Also blocks an agent-branch push until a second reviewer has looked at that exact code (`review_gate.py`), recorded by a fresh reviewer agent under its own name and logged. Installer, hook and a paste-in rules block included. |
| [run_guards.sh](run_guards.sh) | The aggregate gate your checks workflow calls: every guard in one pass, all violations reported at once, no short-circuit. |
| [labels.json](labels.json), [sync_labels.py](sync_labels.py), [pr-labels-rules-block.md](pr-labels-rules-block.md) | The standard label set as data (`ship-it` as the one approval label, `greenlight` as a deprecated alias), a script that makes any repo match it without ever deleting a label, and a short rules block to paste into each repo's rules file. |
| [pull_request_template.md](pull_request_template.md) | The judgment-only PR body template (Summary / Versions / Test plan / What's NOT in scope); copy it to `.github/`. |

## Run it

```bash
./ci-kit/run_guards.sh   # every guard over the repo, all findings in one pass
python3 -m unittest discover -s ci-kit/guards/tests   # the self-tests that prove each guard bites; same form for migrations/tests and workflows/tests
```

In your own repo, `run_guards.sh` fails on its first run until you add a
`CONTEXT_BUDGET.md` at the root: the context budget guard reads its line budgets from
that file and fails closed when it is missing. Use [this repo's](../CONTEXT_BUDGET.md)
as the shape, but keep only rows for files that exist in your repo: a row naming a
missing file also fails. A table with just the header row passes. Or drop that guard
from `run_guards.sh` if you do not want it.

Each piece stands alone; the table rows point at the file that explains it. Nothing in
this README is the source of truth for how a piece works.

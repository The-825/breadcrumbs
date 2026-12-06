# SESSION_STATE.md · living handoff

> How to use this file: read it FIRST at session start. Refresh it fully when
> the operator says "checkpoint". Move finished work out so this file never
> grows into a log. Durable rules belong in CLAUDE.md, durable rulings in
> `planning/DECISIONS.md`; this file holds only the rolling state.

Last refreshed: 2026-12-04 UTC by Claude Code; open PR lines rechecked 2026-12-05
Checkpoint status: partly verified (main, PRs, issues and the decisions ledger checked 2026-12-04; "Carried forward" items were not re-checked)
Owning repository: `The-825/breadcrumbs`
Source revisions: `origin/main` `70e71d7` (PR #228)

## Recovery pointer

- Owning record: nothing in flight on main. The launch-week PRs #215 to #228 have all
  landed; the collaborative intelligence rename (#227, D-91) and the README origin and
  scan line (D-92) are part of them.
- Next action (noted 2026-12-05): #229 to #231 have merged and #232
  is an open draft. Start from the open PR and issue lists below, and confirm with the
  maintainer before touching anything not listed.

## Current state

- Open PRs on 2026-12-05: #232 (draft). Open issues: #185 (four
  preserved documentation drafts), #147 (consumer merge-gate audit) and #39 (docketed,
  scheduled inward discovery).
- Merge lane: agent PRs on `claude/*` and `codex/*` branches are merged only by the gate
  in `.github/workflows/`. `ship-it` is the one approval label (D-89; `greenlight` stays
  accepted). The kit ships automatic labeling (D-87) that this repo does not install; here the
  gate treats a label older than the head as stale, and approved PRs update with main (D-88).
- Pre-push: the CI mirror (#221) and the independent review receipt (#222) block a push
  until a reviewer other than the author records a clean result (D-90, #226).
- The public term is "collaborative intelligence" (D-91). File paths keep the old
  spelling because other sites link to them: `docs/cooperative-intelligence.md`,
  `docs/cooperative-intelligence-evaluation.md` and
  `templates/COOPERATIVE_INTELLIGENCE_EVALUATION_TEMPLATE.md`. The research archive and
  `site/data/` still say "cooperative" until StaleToast's next export lands.
- The maintainer's employer may be named as credit, never its data (D-86). The README
  carries one origin sentence and one line to the free repository scan (D-92); the longer
  "Also from The 825" block waits for 2026-12-09.
- The public pages no longer name the retired coordination tool (D-83, D-84).
  `docs/workflow-routing.json` carries `route_ids` with `RT-001` to `RT-006`. Older ledger
  entries and the research archive under `docs/` keep the old names on purpose.
- Research and repository catalog ownership moved to `The-825/staletoast` (D-67).
  The research files under `docs/` are a read-only archive.
- Other sites link into this repo by file path (the practice exercises, the collaborative
  intelligence essay, the templates folder). Treat paths under `docs/practice/` and
  `templates/` as stable, and check inbound links before moving or renaming any of them.

## What just landed

- 2026-12-03: pre-push hook skips a CI step whose tool refuses root, #228. Collaborative
  intelligence wording, README origin sentence and scan line, #227 (D-91, D-92). Plain
  language rule set and output style, #225. Reviewer-agent review receipts, #226 (D-90).
- 2026-12-01: label manifest and sync script, #223 (D-89). Merge-gate and Pages fixes and
  branch updates, #224 (D-88). Independent review receipt before an agent push, #222. Pre-push
  CI mirror, #221. Auto-greenlight, #219 and #220 (D-87). Merge gate wake without
  `pull_request_target`, #216. Employer credit, #217 (D-86). Agent-local settings ignored,
  #205. Stale routing link fixed, #218.
- 2026-11-28 and 29: policy-to-controls checklist, #214 (D-85); launch-readiness fixes, #215.

## Next steps (in order)

1. #232: the full "Also from The 825" block waits for 2026-12-09 (D-92).
2. Anything outside this repo that read `docs/jarvis-workflow-routing.json` or
   `jarvis_routes` needs the new names (`docs/workflow-routing.json`, `route_ids`).
   A search of the other portfolio repos on 2026-12-01 found no remaining readers in the
   repos this session could reach.
3. Carried over from the 2026-11-10 refresh, not re-checked: `templates/memory-desk/gardener/promote.py`
   has no test; the memory desk states Python 3.8+ while CI checks 3.9 and 3.11; issue
   #185 preserves four `claude/*` heads, so confirm with the maintainer before deleting
   any remote branch.

## Carried forward, not re-verified this refresh

These came from the 2026-09-11 handoff. Confirm each before acting on it.

- Run the evaluation template in an owning system before promoting any
  work-allocation or multi-agent capability into a shipped claim.
- Keep the first repository self-assessment private until independent review and
  a specific publication approval exist.
- The Atlas independent rerun waits on the maintainer. Keep the 2026-08-12
  self-audit pinned as historical evidence.
- Research follow-ups (full-text appraisal, code traces, memory exam extensions)
  now belong to StaleToast. Do not start them in this checkout.

## Pending decisions

- `docs/figure-citation.md` is pattern-only: build its checker, or leave it labeled.
- Issue #39 dockets the codebase-flywheel port for the next standing-agents expansion.

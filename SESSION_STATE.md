# SESSION_STATE.md · living handoff

> How to use this file: read it FIRST at session start. Refresh it fully when
> the operator says "checkpoint". Move finished work out so this file never
> grows into a log. Durable rules belong in CLAUDE.md, durable rulings in
> `planning/DECISIONS.md`; this file holds only the rolling state.

Last refreshed: 2026-11-29 UTC by Claude Code
Checkpoint status: partly verified (PR, issue and main state checked 2026-11-29; "Carried forward" items were not re-checked)
Owning repository: `The-825/breadcrumbs`
Source revisions: `origin/main` `26cfa69` (PR #214)

## Recovery pointer

- Owning record: nothing in flight on main. The D-84 rename (#213) and the
  policy-to-controls checklist (#214, D-85) have both landed.
- Next action: none pending from the previous owner. Start from the open PR and issue
  lists below, and confirm with the maintainer before touching anything not listed.

## Current state

- Open PRs at last check: #205 (draft, ignore agent-local settings and `.env` files).
  It is not mine; do not push to it. Open issues: #185 (four preserved documentation
  drafts), #147 (consumer merge-gate audit) and #39 (docketed, scheduled inward discovery).
- The public pages no longer name the retired coordination tool (D-83, D-84).
  `docs/workflow-routing.json` carries `route_ids` with `RT-001` to `RT-006`. Older ledger
  entries and the research archive under `docs/` keep the old names on purpose.
- The front page opens with a "Use it now" block (D-80) and plain terms (D-81); the kit
  essays follow (D-82). The old essay URL `docs/the-airport-model.md` no longer exists;
  use `docs/pointers-and-trails.md`.
- Research and repository catalog ownership moved to `The-825/staletoast` (D-67).
  The research files under `docs/` are a read-only archive.
- Other sites link into this repo by file path (the practice exercises, the collaborative
  intelligence essay, the templates folder). Treat paths under `docs/practice/` and
  `templates/` as stable, and check inbound links before moving or renaming any of them.

## What just landed

- 2026-11-28: policy-to-controls checklist, #214 (D-85).
- 2026-11-26: workflow routing names, #213 (D-84). Intro clip on the home page, #212.
  Coordination-tool names out of public pages, #211 (D-83). README claim about other
  vendors corrected, #210. Kit essays in plain terms, #209 (D-82). Handoff packet
  template, #206. Plain-terms README and banner, #208 (D-81). "Use it now" block, #207 (D-80).
- 2026-11-24: first-run docs #200, checkpoint team as adopter config #202 (D-78),
  security policy #203 (D-79), archive separated in the docs index #204.

## Next steps (in order)

1. Anything outside this repo that read `docs/jarvis-workflow-routing.json` or
   `jarvis_routes` needs the new names (`docs/workflow-routing.json`, `route_ids`).
   A search of the other portfolio repos on 2026-12-01 found no remaining readers in the
   repos this session could reach.
2. Carried over from the 2026-11-10 refresh, not re-checked: `templates/memory-desk/gardener/promote.py`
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

# SESSION_STATE.md · living handoff

> How to use this file: read it FIRST at session start. Refresh it fully when
> the operator says "checkpoint". Move finished work out so this file never
> grows into a log. Durable rules belong in CLAUDE.md, durable rulings in
> `planning/DECISIONS.md`; this file holds only the rolling state.

Last refreshed: 2026-12-25 by Claude Code
Checkpoint status: partly verified (main, PRs, issues and the decisions ledger checked 2026-12-25; "Carried forward" items were not re-checked)
Owning repository: `The-825/breadcrumbs`
Source revisions: `origin/main` `edbd117` (PR #239)

## Recovery pointer

- Owning record: the decisions hand-over PR (D-99). It
  waits for the maintainer's approval; no agent labels it.
- Next action: answer its review, then start from the open issue list below. Confirm with
  the maintainer before touching anything not listed.

## Current state

- Open PRs on 2026-12-25: none before the hand-over PR. Open issues: #185 (four
  preserved documentation drafts), #147 (consumer merge-gate audit) and #39 (docketed,
  scheduled inward discovery).
- The README leads with the shared memory in Drive (D-94), the Home template has five
  parts (D-95), and nine book worksheets ship as fillable copies (D-96) with a start page
  for readers new to GitHub (D-97). Nothing else from the book crosses.
- Merge lane: agent PRs on `claude/*` and `codex/*` branches are merged only by the gate
  in `.github/workflows/`. `ship-it` is the one approval label (D-89; `greenlight` stays
  accepted). Automatic labeling (D-87) is not installed here; a label older than the head is
  stale. The branch updater (D-88) has no runs (gate merges fire no push); dispatch it by hand.
- Pre-push: the CI mirror (#221) and the independent review receipt (#222) block a push
  until a reviewer other than the author records a clean result (D-90, #226).
- The public term is "collaborative intelligence" (D-91). File paths keep the old
  spelling because other sites link to them: `docs/cooperative-intelligence.md`,
  `docs/cooperative-intelligence-evaluation.md` and
  `templates/COOPERATIVE_INTELLIGENCE_EVALUATION_TEMPLATE.md`. The research archive and
  `site/data/` still say "cooperative" until StaleToast's next export lands.
- The maintainer's employer may be named as credit, never its data (D-86). The README
  carries one origin sentence, one line to the free repository scan (D-92) and the "Also
  from The 825" block (#232).
- The public pages no longer name the retired coordination tool (D-83, D-84).
  `docs/workflow-routing.json` carries `route_ids` with `RT-001` to `RT-006`. Older ledger
  entries and the research archive under `docs/` keep the old names on purpose.
- Research and repository catalog ownership moved to `The-825/staletoast` (D-67).
  The research files under `docs/` are a read-only archive.
- Other sites link into this repo by file path (the practice exercises, the collaborative
  intelligence essay, the templates folder). Treat paths under `docs/practice/` and
  `templates/` as stable, and check inbound links before moving or renaming any of them.

## What just landed

- 2026-12-26: the site leads with the shared memory, adds a Worksheets page and a light
  ground, #241 (D-100). The remade intro clip waits for the maintainer's approval.
- 2026-12-25: layered Atlas, goal record, stop switch and two checks, #239 (D-98).
- 2026-12-25: fillable book worksheets and the start page for new readers, #238 (D-96, D-97).
- 2026-12-24: the shared memory starter, its guide and the working models, #236 (D-94). Six
  practices up front, with the four missing pieces, #235 (D-93). Five-part Home, #237 (D-95).
- 2026-12-05 to 20: description card, "Also from The 825" block, continuity exercise, #230 to #234.

## Next steps (in order)

1. This repo now hands its decisions to agents and checks what a PR relied on (D-99).
   Offer it as a kit template once it has held up in use, not before.
2. Anything outside this repo that read `docs/jarvis-workflow-routing.json` or
   `jarvis_routes` needs the new names (`docs/workflow-routing.json`, `route_ids`).
   A search of the other portfolio repos on 2026-12-01 found no remaining readers in the
   repos this session could reach.
3. Memory desk: `mem reject` journals a `decision`, which `promote.py --apply` turns into
   a row under the retired key with no source, so `mem check` fails. Decide if it should skip.
4. Carried over from the 2026-11-10 refresh, not re-checked: issue #185 preserves four
   `claude/*` heads, so confirm with the maintainer before deleting any remote branch.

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

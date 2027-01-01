# Docs

Pattern essays: the reasoning behind the kit's artifacts, in this repo's own words. Read
the essay when you want to know why a piece is shaped the way it is; copy the matching
artifact from `ci-kit/`, `skills/`, `templates/`, or `checklists/` when you just want
the piece.

| Essay | Why read it |
|---|---|
| [new-to-github.md](new-to-github.md) | For a reader who has never used GitHub: what a repo is, three ways to take a file, and which folders to skip. No account needed. |
| [Improve My Workflow](practice/README.md) | A public, pattern-only practice series built around simple steps: understand the work, improve one part, keep human judgment, check the result, and refine a system others can use. The examples are fictional and each exercise builds on a reviewed result. |
| [portfolio-coordination.md](portfolio-coordination.md) | Pattern-only coordination across projects and providers: layered context, bounded delegation, owning-system pointers, authority receipts, milestone evidence, and human escalation. |
| [breadcrumbs-whitepaper.md](breadcrumbs-whitepaper.md) | The working paper, version 2.0: how a person and several AI agents share one memory, a worked example to copy, test results with the failures left in, and the five mechanisms underneath. Start here for the whole argument. |
| [cooperative-intelligence.md](cooperative-intelligence.md) | Collaborative intelligence, the wider purpose behind the kit: a public research and pattern layer for people, AI systems, and the records they use together. It defines the promotion rule that keeps research, private implementations, and public claims separate. |
| [workflow-registry.md](workflow-registry.md) | A generated public discovery view of evidence-screened agent workflows, with community signals kept separate from quality and adoption. The [machine registry](workflow-registry.json) and [routing projection](workflow-routing.json) are the canonical agent-readable surfaces. |
| [discovery-charts-and-workflows.md](discovery-charts-and-workflows.md) | Dated StaleToast charts, practical Breadcrumbs articles, build commands and the discovery review boundary. |
| [workflow-source-contract.md](workflow-source-contract.md) | Versioned primary-source intake pins and evidence requirements for workflow discovery. |
| [workflow-intake-2026-10-13.md](workflow-intake-2026-10-13.md) | First pinned primary workflow article, source receipts, overlap review and proposed consumer completion check. |
| [prompt-library.md](prompt-library.md) | Original reusable prompts for workflows, data stacks and systems, with synthetic examples, explicit outputs and acceptance checks. [Machine catalog](prompt-library.json). |
| [cooperative-intelligence-evaluation.md](cooperative-intelligence-evaluation.md) | How to evaluate collaborative intelligence. Pattern-only evaluation for work shared by people and AI: compare the right baseline, then measure orientation, handoff, correction, ownership, and recovery separately. |
| [governing-agents-that-act.md](governing-agents-that-act.md) | The operational half of the paper: what to log, what an agent may never decide alone, how to prove afterward that a correction landed, plus a ten-question self-assessment you can run on your own deployment. |
| [versioning-is-not-governance.md](versioning-is-not-governance.md) | Git-backed agent memory is shipped by others now, so storage is the floor rather than the claim. What versioning answers, what it cannot, and how to tell which problem your last bad week actually was. |
| [cue-placement-ladder.md](cue-placement-ladder.md) | Which of five places a rule should live, ranked by how much each depends on the model remembering it, plus the promotion rule that stops every worry migrating to the top. The framework the other memory docs are instances of. |
| [skill-invocation-gap.md](skill-invocation-gap.md) | Past a dozen skills, the only ones that fire are the ones you already remember. Derive triggers from the registry you keep, then measure the gap against real commit history. |
| [context-budget.md](context-budget.md) | Price what every session auto-loads, and enforce the budget in CI so it cannot silently regrow. |
| [pointers-and-trails.md](pointers-and-trails.md) | Two kinds of cue: pointers say where to go next, trails say what already happened. One warehouse is a set of pointers, an institution is an operation, and the operation is reflected in code. |
| [floating-memory.md](floating-memory.md) | Agent memory shared across sessions: a git-backed memory branch, a fold protocol where completion is asserted and oracle-gated, trust-ranked decay plus use-stamped decay, and the operational sweeps (expiring broadcasts, a known-broken list, orphan matching, abandoned-claim SLAs, single-threaded ownership). |
| [drive-at-the-center.md](drive-at-the-center.md) | Any agent, one shared memory: why the shared records live in Google Drive and code in GitHub, the six paths agents take to find, record and hand over work, and how each product connects. The [starter files](../templates/drive-atlas/README.md) ship, the connections do not. |
| [working-models.md](working-models.md) | Twelve questions a shared agent system has to answer, from decision, judgment, risk and trust to learning and voice, each with one rule, an everyday example and what ships here. |
| [memory-desk.md](memory-desk.md) | The read side refined: make retrieval mechanical and maintenance intelligent. One lookup verb over a flat, gardener-maintained fact index, misses that print the next command, so the cheapest session finds settled facts without judgment calls. |
| [fleet-presence-beat.md](fleet-presence-beat.md) | Replace a self-reported status board (which rots in hours) with presence upserted at fixed moments and cross-checked against real activity. |
| [prospective-memory-watches.md](prospective-memory-watches.md) | Acting when a condition becomes true, not on a date: a checkable predicate, an intention written in advance, cheap evaluation, expensive action. |
| [memory-threat-model.md](memory-threat-model.md) | Write the threat model for a shared memory system separately from the mechanics: four failure modes, the mechanism that answers each, and an explicit extraction boundary. |
| [composite-persona-method.md](composite-persona-method.md) | Tell true stories from protected data without exposing anyone: fictional people built pattern-first from verified aggregates, with receipts. |
| [day-one-mandates.md](day-one-mandates.md) | Nine practices that are cheap at commit one and expensive as retrofits, with a starter checklist. |
| [self-improvement-loop.md](self-improvement-loop.md) | The evidence-driven loop that makes the rules compound: instrument session exhaust, retro every arc, land each lesson as exactly one artifact. Plus the inward-discovery rotation, so the system also learns by looking instead of only by breaking. |
| [specification-debt.md](specification-debt.md) | A correction you keep re-issuing means your spec is missing a rule: count across sessions, patch past three, route by correction type. |
| [artifact-correction-ledger.md](artifact-correction-ledger.md) | Bind corrections to the artifact, not the conversation, and replay them before every regeneration so an accepted fix survives being rebuilt. |
| [figure-citation.md](figure-citation.md) | Numbers that cannot rot silently: a generated facts ledger plus inline fact citations on quoted figures, checked by CI on every PR so a stale number fails loudly instead of misleading a reader. |
| [batched-decision-blocks.md](batched-decision-blocks.md) | Front-load ambiguity into one numbered block of questions with recommended picks. Question density correlates with low turn count, not high. |
| [authority-ledger.md](authority-ledger.md) | Who is allowed to say yes, written down: standing grants with scope and expiry, so authority is not a hallway rule. |
| [trap-fixtures.md](trap-fixtures.md) | Plant the exact questions your system once got wrong and grade them deterministically across model tiers; routing-shaped traps discriminate, fact-shaped ones only confirm the kernel. Plus the process drill: stage a deliberate conflict to prove the dormant machinery actually fires. |
| [memory-measurement.md](memory-measurement.md) | Test whether your memory layer actually surfaces: reachability verdicts, a lane probe, use-stamp readout, and a search-miss ledger. Writing is instrumented; retrieval usually is not. |
| [outcome-focused-collaboration.md](outcome-focused-collaboration.md) | Working guidance for exploring, acting on a directive, checking in, verifying a result and passing work on. Not an installed runtime gate. |
| [delivery-pattern.md](delivery-pattern.md) | What "ship it" authorizes: the named scope through in-scope corrections, branch update, checks, merge, deployment and verification, without re-asking for the same approval. |
| [decision-capture.md](decision-capture.md) | Why rulings get written down the same turn they land, not at end of session. |
| [four-founding-docs.md](four-founding-docs.md) | The four files a disciplined repo is born with: rules, build order, parity, decisions. |
| [model-playbook.md](model-playbook.md) | Match the task to the model tier without losing accuracy: boot protocol, guardrails, counter-rules. |
| [second-family-review.md](second-family-review.md) | The agent that builds a change never approves it: a reviewer from another model family reads the exact commit, and the merge waits. Says which parts ship here and how to test whether it is worth the cost. |
| [multi-agent-hygiene.md](multi-agent-hygiene.md) | Several agents in one repo without trampling: worktrees, disjoint file sets, pre-assigned numbers. |
| [self-audit-atlas-rubric-2026-08-12.md](self-audit-atlas-rubric-2026-08-12.md) | This repo's two memory kits scored against an external rubric (the Agent Memory Atlas), pinned to a commit. A dated record, including the gaps it found in its own kits; read the ledger for what closed since. |
| [rules-spine.md](rules-spine.md) | The long-form guide to writing a binding CLAUDE.md, the file every other doc defers to. |
| [staging-promotion.md](staging-promotion.md) | The graduated merge lane: agent PRs flow to staging on green, one human switch in front of production. |
| [chorus.md](chorus.md) | Freeze the handful of facts where a miss is dangerous, verbatim at the top of the rules file, held by a unit test. |
| [enforcement-manifest.md](enforcement-manifest.md) | One JSON object per floor rule, bound to its honest enforcement point, with a coverage gate that makes downgrades tamper-evident. |
| [catalog-routing.md](catalog-routing.md) | Three narrow hops, kernel to catalog to file, that keep a large doc corpus reachable without loading it all. |
| [issue-backed-task-bus.md](issue-backed-task-bus.md) | GitHub issues as a lightweight, lockable task queue for multiple agents: labels as state machine, expiring claims, comments as audit trail. |
| [concept-lineage.md](concept-lineage.md) | Read-only view of where a concept came from and which consumers decided what, with origin evidence kept apart from consumer receipts and no authority claim. |
| [report-catalog-pattern.md](report-catalog-pattern.md) | Safe self-service data access: a catalog of pre-approved parameterized queries behind one endpoint, a hard row cap, and a role-gated escape hatch. |

## Research archive (read-only)

The research ledgers, repository catalog, scout receipts and chart history moved to
[StaleToast](https://github.com/The-825/staletoast), which owns them now. The copies
below stay so pinned links, build checks and migration hashes keep resolving, but
nothing new is added here and none of it is part of the kit. Start with the
ownership note if you are looking for current research.

| File | What it was |
|---|---|
| [staletoast-separation.md](staletoast-separation.md) | StaleToast's standalone catalog ownership, preserved history, legacy URL routes and Breadcrumbs' pinned evidence-only consumer export. |
| [collaborative-intelligence-research-ledger.md](collaborative-intelligence-research-ledger.md) | The first source-linked research cycle: common review fields, architecture-impact labels, corroboration, negative evidence, and ranked questions. |
| [staletoast-candidate-intake.md](staletoast-candidate-intake.md) | A public, pattern-only candidate queue and promotion procedure for continuing paper and repository research without replacing the existing ledgers. |
| [collaborative-intelligence-repository-landscape.md](collaborative-intelligence-repository-landscape.md) | A public ledger of 335 assessed repositories: 230 pinned detailed appraisals plus 105 triaged portable-only identity and provenance records. Read it with the [Wave R3 detailed inventory](collaborative-intelligence-repository-landscape-wave-r3.md), [Wave R4 review manifest](collaborative-intelligence-repository-wave-r4-reviews.json), [Wave R5 triage manifest](collaborative-intelligence-repository-wave-r5-triage.json), [repository appraisal method](collaborative-intelligence-repository-landscape-method.md), [machine-readable register](collaborative-intelligence-repository-landscape.json), and [collection log](collaborative-intelligence-repository-collection-log.md). |
| [staletoast-scout-2026-10-13.md](staletoast-scout-2026-10-13.md) | One paper candidate and one pinned repository, retained leads, counterevidence and a second dated chart edition. |
| [staletoast-scout-on-demand-2026-10-13.md](staletoast-scout-on-demand-2026-10-13.md) | Immediate scout execution, five retained leads and an idempotent ingestion/ranking verification without counting today's sources twice. |

Requested source expansion: [dated receipt](staletoast-expansion-2026-10-12.md), [all-source appraisal priorities](staletoast-appraisal-priorities.md), and [next-round pool](staletoast-next-round-pool.md). Other archived files under this folder: the claim register, method v2,
source appraisals, the repository waves and collection log, and
`staletoast-chart-history/`.

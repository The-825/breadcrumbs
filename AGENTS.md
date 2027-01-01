# AGENTS.md

This repo's agent instructions live in **[CLAUDE.md](CLAUDE.md)**. That file is
the single source of behavioral truth for every coding agent working here,
regardless of vendor or tool (Claude, Codex, Gemini, or anything after them).
Read it completely before touching anything.

Where this repo's memory lives:

- `SESSION_STATE.md`: the living handoff. Read it before resuming work.
- `planning/DECISIONS.md`: the D-numbered rulings ledger.
- Known issues: GitHub issues on this repo, not a file.
- Everything here is public the moment it lands: no private, production, or personal content, ever (rule 1).

Do not write policy into this file by hand. Durable rules stay in CLAUDE.md, and
a ruling that lands in chat is captured in the ledger the same turn. The list at
the end is made from the ledger, so it reaches every tool that loads this file.

Every agent PR names a decision it relied on, in one visible line of its body, or
the merge gate skips it:

    Relied on: D-3 "five or more exact words from the entry" | how it shaped the work

Quote the entry's text, not its title. The decision must already be in the ledger
on `main` and still be in force. Every agent follows the same branch, PR, and merge conventions
CLAUDE.md defines; no vendor default overrides them.

For cross-repository routing, read `kit.json` → `portfolio_contract`. It is the
machine-readable ownership and public-data boundary for this repository.

<!-- decisions in force: start -->
## Decisions in force

Made from `planning/DECISIONS.md` by `scripts/decisions_in_hand.py --write`, titles only. Open the
entries that touch your work before you start. The ledger wins if the two differ.

- D-1 (2026-08-06): This repo runs its own memory pattern
- D-2 (2026-08-06): Book references are pointers, never summaries
- D-3 (2026-08-06): Unbuilt tooling is named as unbuilt
- D-4 (2026-08-06): The predecessor repo is private and archived; breadcrumbs is the only public companion
- D-5 (2026-08-06): Silent about provenance, plain about the artifact
- D-6 (2026-08-06): The guard ships, the wordlist does not
- D-7 (2026-08-06): Commits and PRs here carry the flight metaphor
- D-9 (2026-08-06): The retrieval exam ships runnable after all
- D-10 (2026-08-06): D-5 wins over the old rule 1 wording; war stories say what a thing is
- D-11 (2026-08-08): The memory desk ships as the read-side refinement
- D-12 (2026-08-09): Tiered merge gate
- D-13 (2026-08-09): SESSION_STATE.md joins the tier safe set
- D-14 (2026-08-19): The axis is auditable memory, not remembering at all
- D-15 (2026-08-19): The axis is governed memory · amends D-14
- D-16 (2026-08-20): D-3 gets a mechanical check and a stated default
- D-17 (2026-08-20): Borrow mechanisms, not a memory platform
- D-18 (2026-08-21): Contradictions are proposals before they are mutations
- D-19 (2026-08-21): Negative memory guards derivation before it guards CI
- D-20 (2026-08-21): Consolidation starts as a durable proposal
- D-21 (2026-08-21): Retrieval quality is a committed corpus, not a demo
- D-22 (2026-08-21): Trust promotion has an authority ceiling
- D-23 (2026-08-21): Offline replay proposes before it teaches
- D-24 (2026-08-21): Rehearsal tests proposals without promoting them
- D-25 (2026-08-21): Learning must manifest before mastery is proposed
- D-26 (2026-08-21): Readiness separates evidence coverage from score
- D-27 (2026-08-21): A2A discovery may point to evidence without becoming a trust authority
- D-28 (2026-08-24): Scope is derived from trusted identity
- D-29 (2026-08-26): Research changes evidence before architecture
- D-30 (2026-08-26): Breadcrumbs is the public cooperative-intelligence pattern layer
- D-31 (2026-08-27): Cooperative intelligence is evaluated by separate concerns
- D-32 (2026-08-27): Research synthesis is claim-centered and profile-based
- D-33 (2026-08-27): Repository landscapes appraise mechanisms, not products
- D-34 (2026-08-27): Popularity selects candidates within an aspect
- D-35 (2026-08-27): The repository landscape stops at mechanism-family saturation
- D-36 (2026-08-28): Breadcrumbs has a public web front door
- D-37 (2026-08-28): Breadcrumbs extends the established editorial brand
- D-38 (2026-08-28): Catalog ratings remain multi-dimensional profiles
- D-39 (2026-08-28): Public profiles explain relationships visually
- D-40 (2026-08-28): Public labels must explain the model without prior knowledge
- D-41 (2026-08-28): Claims use one interactive landscape, not a long list
- D-42 (2026-08-28): Hugging Face is an evaluation lab, not a memory store
- D-43 (2026-08-28): Live benchmark matrices require a one-call preflight
- D-44 (2026-08-29): Breadcrumbs owns the portable public repository ledger
- D-45 (2026-08-29): Portfolio ownership is machine-routable
- D-46: Workflow discovery and detailed review promotion remain evidence-staged
- D-47: Close triage separately from appraisal and adoption
- D-48 (2026-09-06): Point readers to the live Book 1 listing
- D-49 (2026-09-11): Shared-work checkpoints remain adopter-owned control evidence
- D-50 (2026-09-11): StaleToast names the public research catalog
- D-51 (2026-10-06): Add portable workflow worksheets
- D-52 (2026-10-07): Name the workflow practice series
- D-53 (2026-10-11): Daily research intake targets
- D-54 (2026-10-12): Validate cumulative intake without rewriting history
- D-55 (2026-10-12): Keep appraisal ranking and retained leads distinct
- D-56 (2026-10-12): Promote the validated StaleToast intake through the main gate
- D-57 (2026-10-12): Dated charts and practical workflow articles
- D-58 (2026-10-13): Reproducible chart priorities
- D-59 (2026-10-13): Version primary workflow sources explicitly
- D-60 (2026-10-13): First primary workflow article
- D-61 (2026-10-13): Reader-facing evidence topics
- D-62 (2026-10-13): Publish after the approved merge gate
- D-63 (2026-10-13): Prompts as reviewed reusable resources
- D-64 (2026-10-13): Preserve complete source links and frozen chart history
- D-65 (2026-10-13): Complete a bounded daily intake and second chart edition
- D-66 (2026-10-13): Verify an on-demand daily scout without duplicate growth
- D-67 (2026-10-13): Separate StaleToast catalog ownership from Breadcrumbs
- D-68 (2026-10-25): Task outcomes before coordination details
- D-69 (2026-10-25): Keep recovery pointers small and evidence source-bound
- D-70 (2026-11-03): Bound the outcome-evidence experiment, leave the checkpoint contract unmodified
- D-71 (2026-11-03): Explain the book companion and memory method at the visitor entry point
- D-72 (2026-11-03): Describe continuity in everyday words
- D-73 (2026-11-04): Route outcome-focused collaboration through the loaded instructions
- D-74 (2026-11-04): Carry ship-it authority through one delivery pattern
- D-75 (2026-11-07): Scope sync publishing to an explicit App
- D-76 (2026-11-10): Enforce what the manifest claims
- D-77 (2026-10-27): Concept lineage is a read-only evidence view
- D-78 (2026-11-24): The shared-work checkpoint team is adopter configuration
- D-79 (2026-11-24): Security reports go through private reporting
- D-80 (2026-11-26): The README opens with a "Use it now" block
- D-81 (2026-11-26): The front page drops the airport metaphor
- D-82 (2026-11-26): The kit essays follow the front page into plain terms
- D-83 (2026-11-26): Public pages stop naming the retired coordination tool
- D-84 (2026-11-26): The workflow routing file and its key get neutral names
- D-85 (2026-11-28): A policy-to-controls checklist ships in checklists/
- D-86 (2026-12-01): Crediting the maintainer's employer is allowed, data is not
- D-87 (2026-12-01): Safe agent PRs get the approval label automatically
- D-88 (2026-12-01): Approved PRs follow the base: update, recheck, keep the approval
- D-89 (2026-12-01): ship-it is the single approval label
- D-90 (2026-12-02): A fresh reviewer agent records the review receipt itself
- D-91 (2026-12-03): The public term is "collaborative intelligence"
- D-92 (2026-12-03): The README links the free scan and says where it came from before launch
- D-93 (2026-12-24): The README leads with six practices worth copying
- D-94 (2026-12-24): Drive is the shared center, GitHub holds the code
- D-95 (2026-12-24): The Home template has five parts
- D-96 (2026-12-25): Book worksheets ship as fillable copies here
- D-97 (2026-12-25): A start page for readers new to GitHub
- D-98 (2026-12-25): The shared memory gets layers, and the kit catches up with current practice
- D-99 (2026-12-25): Decisions are handed over at the start, and a PR names the one it relied on
- D-100 (2026-12-26): The site opens as a front door on a paper ground
- D-101 (2026-12-26): Three more book worksheets ship in the kit
- D-102 (2026-12-26): Agent PRs merge themselves in a trial through January 31, 2027
- D-103 (2026-12-27): A free money toolkit ships for households
- D-104 (2026-12-28): A skill trial template ships, as a record with no runner
- D-105 (2026-12-28): The money toolkit covers renting, cars, college, savings and retirement, with prompts
- D-106 (2026-12-31): The site gets a system map page
- D-107 (2027-01-01): The white paper moves to version 2.0
<!-- decisions in force: end -->

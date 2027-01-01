# DECISIONS.md · decisions ledger

One entry per durable ruling, newest last. Append the entry the SAME turn the
ruling lands, before moving on to the work it unblocks. Superseded entries stay
in the ledger with a "Superseded by D-<n>" line added. Never silently rewrite
an entry.

This repo teaches the pattern in [`templates/DECISIONS_TEMPLATE.md`](../templates/DECISIONS_TEMPLATE.md)
and now runs it on itself. It should have from commit one.

## D-1 · 2026-08-06 · This repo runs its own memory pattern

Ruling: `breadcrumbs` keeps a `SESSION_STATE.md` handoff at repo root and this
decisions ledger, both built from its own templates, and its `CLAUDE.md` names
the known-issues ledger it uses.
Why: a continuity sweep found that the repo teaching cue-placement memory had
none of it, so a fresh session here booted blind. Publishing a pattern you do
not run on yourself is the cheapest kind of drift and the easiest to catch.
Source: cross-repo continuity sweep, 2026-08-06 session.

## D-2 · 2026-08-06 · Book references are pointers, never summaries

Ruling: public docs may point at *From Archivist to Architect* by title in one
line. They may not summarize its content, describe what a chapter argues, or
promote an unpublished later book by title and premise.
Why: `docs/the-airport-model.md` had grown a two paragraph summary of Book 1
and Book 2 including a retired series arc, which is book content sitting in a
public repo and stale on top of it. The pointer-only convention already existed
and needed a place where it binds.
Source: cross-repo continuity sweep, 2026-08-06 session.

## D-3 · 2026-08-06 · Unbuilt tooling is named as unbuilt

Ruling: no doc in this repo describes a script, check, or CI step as existing
unless it exists in the tree. Planned work is written as planned, with the
consequence of it being absent stated plainly.
Why: `skills/adoption-verifier.md` asserted that a `doctor` script "is" in the
CI kit and "runs on every PR." Neither was true, and the same paragraph
contradicted itself by calling it a roadmap item. A public kit that overstates
its own coverage is the one defect readers cannot verify around.
Source: cross-repo continuity sweep, 2026-08-06 session.

## D-4 · 2026-08-06 · The predecessor repo is private and archived; breadcrumbs is the only public companion

Ruling: `agent-ops-playbook` has been made private and archived. `The-825/breadcrumbs`
is the sole public companion repo, and every reader-facing pointer resolves here.
Why: two public repos carried near-duplicate copies of the kit and told different
stories, one of them still pitching the book in a way this repo deliberately does not.
A continuity sweep flagged it as the largest open item on the public surface. Archived
rather than deleted, so the history survives and the decision is reversible.
Source: Jovan, session 2026-08-06.

## D-5 · 2026-08-06 · Silent about provenance, plain about the artifact

Ruling: public commit messages, PR bodies, and docs in this repo never reference the
private origin of anything here. No employer, no client, no private repo, no book, no
business strategy, and no narration of a scrub ("de-identified", "removed the internal
example", "generalized from"). Technical defects in the kit itself ARE described plainly:
a fix says what was wrong and what now holds.
Why: the two halves are often confused and they pull in opposite directions. Not
publishing your private context is ordinary discretion. Concealing a defect in a public
kit is not, and it would cost more than it saves here, because this repo's whole argument
is that a system which catches itself and keeps the evidence beats one that claims never
to be wrong. The white paper's case study IS an admitted failure, and it is the most
persuasive thing in it. A history that never admits one would sit oddly beside it, and a
reader who later finds a papered-over defect loses the one claim the kit cannot prove any
other way. D-3 already rules that unbuilt things are named as unbuilt; this is the same
principle applied to history rather than to features.
Source: Jovan, session 2026-08-06, answering the (a)/(b) question directly with "a".

## D-6 · 2026-08-06 · The guard ships, the wordlist does not

Ruling: `ci-kit/guards/guard_no_provenance_leak.py` enforces D-5. The forbidden-term list
is local and gitignored (`.provenance-terms`); the repo ships only
`provenance-terms.example` with placeholder names.
Why: a public guard containing the literal list of names you are keeping out of public
view is a leak with extra steps, and precisely the mistake the guard exists to prevent.
The scrub-narration patterns are safe to ship because they name the ACT rather than the
subject. The general form is worth stating: ship the check, keep the sensitive parameter
out of the artifact.
Source: session 2026-08-06, design constraint found while writing the guard.
## D-7 · 2026-08-06 · Commits and PRs here carry the flight metaphor

Ruling: public-facing writing in this repo, including commit messages and PR titles and
bodies, keeps a light aviation or flight reference where one fits naturally. The repo
already runs on the airport and wayfinding model: signage that tells you the next hop
rather than the whole map. The history should sound like it belongs to the same building.
Why: theme consistency is a credibility signal on a public repo, and it costs nothing when
the metaphor is already load-bearing in the docs. Light is the operative word. One
image per message, chosen because it actually describes the mechanism, never a pun
stapled to the front of a technical sentence. If the metaphor does not fit the change,
skip it rather than force it.

## D-8 · 2026-08-06 · Memory measurement ships as a doc first, tooling later

Ruling: the retrieval-measurement layer (reachability exam, injection-lane probe,
use-stamp readout, search-miss ledger) enters this repo as a pattern essay plus a ledger
schema, not as a runnable checker. A generalized reachability script has to replay the
adopter's own matcher against the adopter's own tree, so a copy of one repo's version
would be a demo rather than a tool.
Why: the concept transfers cleanly and is what readers are missing; the implementation
does not transfer without knowing the reader's boot path. Naming that boundary is
honest, and it keeps the repo's no-unbuilt-claims rule intact.
Source: session 2026-08-06.
Superseded by D-9.

## D-9 · 2026-08-06 · The retrieval exam ships runnable after all

Ruling: D-8 is reversed. `templates/ledger-tools/retrieval_exam.py` ships as a working,
self-tested checker covering reachability, the injection-lane probe, and the use-stamp
readout, with a ratchetable baseline. The matcher stays configurable rather than read
from the adopter's hook, and the script says so in its own header.
Why: D-8 treated "cannot read your hook" as a reason not to ship, which leaves the reader
with an essay and no way to act on it. The matcher shape is common enough to model and
correct with a small config, and a tool that names its own assumption is more useful than
a doc that names the same assumption and stops. The operator asked for something people
can run.
Source: Jovan, session 2026-08-06.

## D-10 · 2026-08-06 · D-5 wins over the old rule 1 wording; war stories say what a thing is

Ruling: where D-5 (never narrate a removal) and the original rule 1 wording ("anonymized
war stories are fine and are labeled as such") conflicted, D-5 wins. Rule 1 is rewritten:
war stories stay welcome and are told as what the artifact IS, never as an account of
what was taken out to publish it. Three surfaces were corrected to match: the README
landing page, this rules file, and docs/memory-measurement.md.
Why: the two rules were both live after #13 merged and they contradicted, since the label
rule 1 demanded was the exact phrasing D-5 forbids. Announcing a removal tells a reader
there was something private to remove, which is the disclosure the removal was meant to
prevent, so the label defeats its own purpose. The guard already encoded D-5's side.
Source: Jovan, session 2026-08-06.

## D-11 · 2026-08-08 · The memory desk ships as the read-side refinement

Ruling: retrieval gets one mechanical door, `templates/memory-desk/`: a flat,
tool-queried fact index with a raw-capture journal, a scheduled gardener contract, and
a push-hook trio, designed so the lightest model tier on lowest effort navigates by
exact match instead of judgment. Catalog routing stays right for essay-shaped corpora;
the desk fronts it, and the two docs cross-reference rather than compete.
Why: the operator asked what a refined version of this memory system would look like,
and the honest answer is that weak sessions fail at retrieval judgment, not execution,
so judgment moves out of the session and into the index's maintenance loop.
Source: operator request, session 2026-08-08.

## D-12 · 2026-08-09 · Tiered merge gate
Ruling: The approval label gates by diff, not blanket. Safe set (docs/, checklists/, README.md, planning/DECISIONS.md, additive or modified only) merges on green unlabeled; deletions, renames, workflows, guards, templates, skills, kit.json, llms.txt, CLAUDE.md, and everything else keep the label. Policy lives in ci-kit/workflows/greenlight_tiers.py; the gate runs the base branch's copy.
Why: A blanket label past a few PRs a day becomes a batch rubber stamp that still looks like review; tiering keeps the human where a miss costs something.
Source: Operator directive, session 2026-08-09 ("automate the merge gate and place the human review at a more intentional component").

## D-13 · 2026-08-09 · SESSION_STATE.md joins the tier safe set
Ruling: Checkpoint refreshes of SESSION_STATE.md merge on green with no label (modification/addition only; deleting it still gates).
Why: The handoff refresh is routine, reviewed by its own next reader, and blocking it on the label defeats the checkpoint cadence.
Source: Operator directive, session 2026-08-09.

## D-14 · 2026-08-19 · The axis is auditable memory, not remembering at all
Ruling: The whitepaper's framing sharpens from "agents forget between sessions" to
"the question is whether what they remember is inspectable." Consumer assistants now
ship cross-session memory by default; the differentiator is not recall but whether a
stored fact can be read, dated, and verifiably corrected. Section 6 carries the
contrast plus a three-test rubric readers can apply to any memory system, this one
included, and states plainly that the automatic approach is the right choice for a
reader whose problem is convenience.
Why: The old framing was becoming false as products shipped memory, and it undersold
the actual claim. Prompted by a first-party observation: an assistant asked to describe
its own memory reported summarized impressions it could not show, diff, or date.
Source: session 2026-08-19, operator-run probe of a consumer assistant's self-description

## D-15 · 2026-08-19 · The axis is governed memory · amends D-14

Ruling: the positioning axis sharpens once more, from auditable memory to **governed**
memory. Inspectable storage is the floor; governance is the claim. D-14 was right that
recall is no longer the differentiator and wrong about what replaced it: it named the
property that a git-backed store gives you for free, which several products now ship.

Why: Letta shipped Context Repositories on 2026-02-12, storing a coding agent's context
as files that are "git-backed, so every change to memory is automatically versioned with
informative commit messages." Memoria and GitAgent occupy the same ground in open source.
So "you can read it and date it" is no longer a position, it is table stakes, and D-14
staked the paper on it the same week.

What survives is narrower and was already in the paper's body: write-time refusal,
verification gated on a named oracle rather than the writer's confidence, obligation
tracking, versioned staleness, and append-only supersession. Versioning answers what
changed. Governance answers who was allowed to write it, what had to be true first, and
whether a correction actually landed. A perfectly versioned memory can be confidently,
durably wrong, and the commit log will faithfully record every step of it being wrong.

Section 6 already argued this; only the headline was behind. Whitepaper goes to 1.3,
names Letta directly where it already disclaimed the git substrate, and adds the
storage-versus-process distinction to the three-test rubric.

Source: Jovan, 2026-08-19, on a market check that verified the Letta page directly.
Analysis in the BetterMe repo, `825/agent-ops-lane-v1.md`, and logged there as AL-8.

## D-16 · 2026-08-20 · D-3 gets a mechanical check and a stated default

Ruling: D-3 stands and gains two things. Where a doc claims a check exists, the
check gets built rather than the claim softened, when building it is cheap
(`docs/context-budget.md` claimed a budget guard; the guard now ships as
`ci-kit/guards/guard_context_budget.py` with `CONTEXT_BUDGET.md` as this repo's
real manifest). And every doc describing a mechanism now states, in its own
header, whether that mechanism ships here. Pattern-only is a fine answer; silence
is not, because a reader defaults to assuming it ships.
Why: an audit against the whole docs tree found one flat D-3 violation and seven
docs that made no false claim but never said which side of the line they were on.
The kit's own best examples (`floating-memory.md`, `cue-placement-ladder.md`) had
the label; the rest just never got it, which means the rule was being followed by
habit rather than by contract.
Source: claim-to-code audit of the docs tree, 2026-08-20, and the branch
`claude/context-budget-guard`.

## D-17 · 2026-08-20 · Borrow mechanisms, not a memory platform

Ruling: the runnable memory engine adds two focused mechanisms from the wider
agent-memory field: facts may cite the exact source episodes that produced them,
and episodic recall fuses lexical, action/tag, and recency rankings with reciprocal
rank fusion. The kit does not adopt an external database, autonomous memory
rewriting, or unverified agent-generated facts.
Why: the engine already ships bi-temporal replay, scoped assembly, oracle-gated
verification, supersession, and tombstones. Replacing that contract would add a
platform while weakening the governance distinction; provenance-linked writes and
deterministic fusion close real gaps without changing the storage model.
Source: operator-approved GitHub memory-system benchmark, 2026-08-20.

## D-18 � 2026-08-21 � Contradictions are proposals before they are mutations

Ruling: the runnable memory engine classifies normalized exact matches and
fully bounded non-overlapping validity windows deterministically, then returns
a typed review-only proposal for semantic conflicts. Missing, malformed, or
failed evaluator output remains unknown; it never becomes compatible by
default, and the proposal path never mutates facts or tombstones.
Why: contradiction resolution can improve correction quality only if a failed
probe cannot erase evidence or quietly authorize a write.
Source: operator-approved GitHub memory-system audit, 2026-08-21.

## D-19 ? 2026-08-21 ? Negative memory guards derivation before it guards CI

Ruling: the memory-desk gardener consults rejected-value tombstones before
promoting journal entries. A normalized key-and-answer match is refused without
changing the index; the existing post-write integrity check remains a backstop,
not the first point at which re-derivation is discovered.
Why: a pass that writes a known-wrong value and then fails leaves the derived
store wrong even though the failure was reported. Forgetting is incomplete until
retained evidence cannot launder the rejected answer back into ordinary recall.
Source: operator-approved Atlas lifecycle-strengthening pass, 2026-08-21.

## D-20 ? 2026-08-21 ? Consolidation starts as a durable proposal

Ruling: possible semantic duplicates found during gardening become stable,
typed, idempotent proposal records carrying both candidate and existing
lineage. Proposal creation never merges, hides, promotes, or rewrites memory;
durable mutation still requires human review through a later explicit path.
Why: an ephemeral warning cannot support headless review, while an autonomous
rewrite can silently discard nuance or evidence. A durable proposal preserves
both the work queue and the authorization boundary.
Source: operator-approved Atlas extraction-strengthening pass, 2026-08-21.

## D-21 ? 2026-08-21 ? Retrieval quality is a committed corpus, not a demo

Ruling: the runnable memory engine gains a versioned golden-query corpus and a
stdlib-only exam wired into CI. Cases name both expected and forbidden output
across fusion, scope, learned-time replay, valid-time filtering, and trust-time
masking; repeated cases must render identically.
Why: one happy-path selftest proves a mechanism can work. A committed corpus
proves the specific failures already judged unacceptable stay fixed as ranking
and lifecycle code evolve.
Source: operator-approved Atlas retrieval-strengthening pass, 2026-08-21.

## D-22 ? 2026-08-21 ? Trust promotion has an authority ceiling

Ruling: semantic facts record the actor and authority class that asserted them.
Verification requires evidence plus a distinct verifier whose authority is a
tool or human; agent authority cannot promote a claim, and the asserting actor
cannot verify itself. Repetition and added provenance preserve an existing
trust state but never raise it.
Why: separating evidence from authority prevents an agent-generated claim from
becoming verified merely because another agent repeated it or because the same
actor attached more sources. Trust changes require an independent boundary.
Source: operator-approved Atlas trust-strengthening pass, 2026-08-21.

## D-23 ? 2026-08-21 ? Offline replay proposes before it teaches

Ruling: offline replay may rank episodes and propose a fact, skill, watch, or
correction, but it cannot verify, activate, or rewrite anything. Every proposal
is source-linked, stable across retries, pending review, and explicitly
non-mutating; failed or malformed evaluation remains unknown.
Why: reflection can discover useful patterns only if the system does not treat
its own synthesis as evidence or authority.
Source: operator-approved governed-replay build, 2026-08-21.

## D-24 ? 2026-08-21 ? Rehearsal tests proposals without promoting them

Ruling: a replay proposal may be counterfactually rehearsed against explicit
expected and forbidden outcomes. Every scenario must pass; a failed scenario
fails the rehearsal, and missing or malformed evaluation remains unknown. Even
a passing rehearsal stays pending review and cannot increase trust, grant
authority, activate work, or mutate memory.
Why: simulated success is useful evidence about a proposed change, but it is
not an independent observation of the real world or operator approval.
Source: operator-approved brain-function build order, 2026-08-21.

## D-25 ? 2026-08-21 ? Learning must manifest before mastery is proposed

Ruling: sourced knowledge is not mastery. A learning cycle must preserve an
application or teach-back, externally evaluated understanding, and successful
transfer in a distinct context before it may create a stable mastery proposal.
The proposal remains pending review, cannot activate a skill, and cannot mutate
memory; failed and unknown attempts remain in the append-only learning cipher.
Why: recall demonstrates availability, while mastery requires demonstrated use
and transfer without granting an agent authority to certify itself.
Source: operator-approved governed-learning build, 2026-08-21.


## D-26 · 2026-08-21 · Readiness separates evidence coverage from score

Ruling: an agent or repository dimension is scored only when it cites permitted evidence. Unknown dimensions remain unscored and reduce coverage; they never become zeroes. A weighted readiness result requires at least five of eight dimensions, while any public-ready state also requires owner opt-in, human review, and a specific publication approval record.
Why: collapsing missing evidence into failure creates false rankings, while publishing an automated score without ownership and review turns a useful delegation signal into an unsupported endorsement.
Source: operator-approved Breadcrumb Score build, 2026-08-21.

## D-27 · 2026-08-21 · A2A discovery may point to evidence without becoming a trust authority

Ruling: a public A2A Agent Card may carry a non-required Breadcrumb Score extension only when the assessment is published, human reviewed, publication approved, unexpired, target-matched, and digest verified. The exporter refuses local endpoints, unknown public fields, and mutation of a signed card; the provider must re-sign any changed signed card.
Why: discovery metadata can make delegation evidence easier to find without replacing A2A, turning a score into authentication, or exposing authenticated card data.
Source: operator-approved agent-to-agent revenue and outreach program, 2026-08-21.

## D-28 · 2026-08-24 · Scope is derived from trusted identity

Ruling: memory context exposed to an untrusted caller must resolve the current principal through a host-owned adapter and derive clearance from fixed policy. Request input never supplies principal, audience, role, or clearance; ungranted principals fail closed. The engine's direct audience argument remains a low-level composition primitive, not an authorization boundary.
Why: filtering works only when the caller cannot select a broader filter than its authenticated identity permits.
Source: operator-approved independent catalog gap closure, 2026-08-24.

## D-29 · 2026-08-26 · Research changes evidence before architecture

Ruling: Collaborative-intelligence sources use one versioned review method with common
fields, architecture-impact labels, corroboration states, explicit negative evidence,
and a ranked question queue. Metadata changes are backfilled across prior reviews;
analytical changes require rereading the source. A literature gap never proves this
repository fills it, and a new implementation never creates a principle by itself.
Why: separating method evolution from architecture evolution prevents a growing paper
catalog from becoming a machine for confirming the design it was meant to test.
Source: operator-approved ChatGPT research checkpoint, 2026-08-26.

## D-30 · 2026-08-26 · Breadcrumbs is the public cooperative-intelligence pattern layer

Ruling: Breadcrumbs extends beyond agent memory into a public, reusable pattern kit for
human-AI cooperation. It owns generalized research, methods, and patterns, while each
implementation retains its own source records, authority, and private operational context.
Research reaches the kit only through source-linked, bounded claims and does not trigger
an automatic runtime change.
Why: a public kit can make proven mechanisms reusable without becoming a second memory
store or disclosing the private systems that generated the lessons.
Source: operator direction, 2026-08-26.

## D-31 · 2026-08-27 · Cooperative intelligence is evaluated by separate concerns

Ruling: Breadcrumbs evaluates bounded shared work through orientation, handoff,
correction, ownership, and recovery, while keeping individual throughput, quality, cost,
and burden as separate outcomes. A result must name its comparison baseline and may not
collapse those concerns into one collaboration score.
Why: a system can improve an individual's work without improving coordination, or hide a
correction and authority failure behind a faster result.
Source: operator-approved Breadcrumbs research expansion, 2026-08-27.

## D-32 · 2026-08-27 · Research synthesis is claim-centered and profile-based

Ruling: Method v2.0 treats a bounded claim, not a paper, as the unit of synthesis.
Sources retain identity and review history, receive a visible structural appraisal,
and link to stable claim IDs. Confidence remains a profile of directness, validity,
independence, consistency, transfer, and durability rather than one score. Source
count never substitutes for evidence independence, and research promotion requires
a null case, expiry conditions, and owning-system evidence.
Why: the 100-source audit showed that unique papers can share authors, datasets,
benchmarks, judges, or narrow settings; source identity verification does not verify
a claim; and a single confidence label hides the exact evidence weakness that should
drive the next test.
Source: operator-approved Method v2.0 and 100-source re-evaluation, 2026-08-27.

## D-33 · 2026-08-27 · Repository landscapes appraise mechanisms, not products

Ruling: public repository comparisons bind every observation to a canonical
repository, exact commit, evidence depth, and claim link. They classify visible,
partial, not-observed, and out-of-scope mechanisms without calculating a composite
framework score or inferring runtime performance from repository features. Maintenance,
migration, archive, licensing, and hosted-product boundaries remain explicit.
Why: feature counts and README claims can show how a theory was codified, but they do
not establish collaboration benefit, authority quality, recovery performance, cost, or
independent verification. Versioned observations make the map reproducible and allow
later code tracing without silently rewriting the earlier screen.
Source: operator-approved collaborative-intelligence repository landscape, 2026-08-27.

## D-34 · 2026-08-27 · Popularity selects candidates within an aspect

Ruling: repository star counts may order discovery inside a named
collaborative-intelligence aspect, but they never score quality or decide promotion.
The landscape deduplicates product lineages and overlapping mechanisms, retains a
lower-starred repository when it uniquely fills a mechanism gap, and records popular
screened-out alternatives with reasons and an observation date.
Why: a raw popularity ranking would overrepresent broad, older platforms and hide
specialized work on authority, memory, evaluation, observability, and guardrails.
Source: operator-approved 25-repository popularity-directed expansion, 2026-08-27.

## D-35 · 2026-08-27 · The repository landscape stops at mechanism-family saturation

Ruling: the public repository landscape may expand to 100 pinned,
README-screened repositories to cover orchestration, multi-agent research,
memory, retrieval, evaluation, guardrails, gateways, sandboxes, protocols, and
coding-agent control planes. Research artifacts and maintenance lineages remain
explicit lifecycle states. After this breadth pass, new repositories enter only
when they close a named mechanism gap; the default next step is code tracing and
bounded execution, not a higher source count.
Why: the 75-repository expansion closes major category gaps but confirms that
additional overlapping frameworks would add maintenance burden faster than
claim confidence. Depth is now the limiting evidence factor.
Source: operator-approved 100-repository landscape expansion, 2026-08-27.
Clarified by D-45: the saturation limit applies to detailed appraisals, not portable
public identity and provenance intake.

## D-36 · 2026-08-28 · Breadcrumbs has a public web front door

Ruling: Breadcrumbs presents its public research, repository landscape, memory patterns,
workflow patterns, and evaluation method through a GitHub Pages site called Breadcrumbs.
The primary visualization is the Trail Map. Research and repository catalogs are separate,
searchable pages with item detail pages and typed related links. Multi-dimensional profiles
keep popularity, evidence, directness, durability, and mechanism coverage separate rather
than collapsing them into one score. GitHub remains authoritative, and the site is built
only from public repository records.
Why: the repository contains linked evidence, but a file tree is not an accessible discovery
interface for people who do not already know how to navigate repositories.
Source: operator direction, 2026-08-28.

## D-37 · 2026-08-28 · Breadcrumbs extends the established editorial brand

Ruling: the Breadcrumbs web surface uses the established forest-green, jade, antique-gold,
and ivory visual system with Georgia display type and Arial working type. It does not use
the navy technical-dashboard palette inferred from the older repository banner.
Why: Breadcrumbs belongs to the same public body of work as the 825 and Architect's
Sandbox materials, so its visual identity should make that relationship recognizable.
Source: operator correction against the first public-site release, 2026-08-28.

## D-38 · 2026-08-28 · Catalog ratings remain multi-dimensional profiles

Ruling: the research catalog displays evidence order, directness, horizon, linked claims,
and citation signal as separate fields. Evidence order uses directness, then horizon, then
stable source ID. Citation popularity remains not collected until a reproducible source is
approved. The repository catalog displays global star rank, within-aspect star rank,
mechanism coverage, linked claims, evidence depth, and lifecycle separately.
Why: combining unlike signals into one rating would imply a quality verdict the evidence
does not support. Separate dimensions remain sortable, interpretable, and correctable.
Source: operator direction for expanded catalog ratings, 2026-08-28.

## D-39 · 2026-08-28 · Public profiles explain relationships visually

Ruling: the public Jarvis profile includes a content-free operating map from repository
truth through governed routing, bounded execution, and independent verification.
Repository and research profiles use small visual signal charts alongside prose. Charts
describe observed dimensions only and never imply a composite quality score.
Why: the public site needs to make system relationships and review findings legible without
copying the private Operator Board or adding unsupported decorative claims.
Source: operator direction for richer public profiles and visual explanation, 2026-08-28.

## D-40 · 2026-08-28 · Public labels must explain the model without prior knowledge

Ruling: public profiles use full claim titles, expanded evidence-family names, broader
repository categories, and specific selection lenses. Category rank replaces rankings
inside mostly unique selection lenses. Related items rank by shared claims and stop at five.
Why: internal IDs and one-of-one ranks are traceable but not meaningful to a new reader.
Source: operator walkthrough of the first public profile release, 2026-08-28.

## D-41 · 2026-08-28 · Claims use one interactive landscape, not a long list

Ruling: the public claim register presents four thematic clusters around Breadcrumbs.
Selecting a claim updates one detail inspector. Wide screens show four clusters, the
in-app view shows two, and only narrow mobile screens collapse to one column.
Why: the relationship among claims is more important than their document order.
Source: operator walkthrough of the graph-only claim release, 2026-08-28.

## D-42 · 2026-08-28 · Hugging Face is an evaluation lab, not a memory store

Ruling: Breadcrumbs may use public synthetic cases and Hugging Face model inference to
compare orientation accuracy, token use, and latency across model tiers. The benchmark
must keep measures separate, retain repository ownership, exclude private records, and
require execution-time confirmation before any potentially billable inference call.
Why: the first useful Hugging Face integration is evidence for the Version 1.5
orientation objective, not another memory backend or an uncontrolled data boundary.
Source: operator direction, 2026-08-28.

## D-43 · 2026-08-28 · Live benchmark matrices require a one-call preflight

Ruling: a Hugging Face benchmark must validate one live response for transport parsing,
authentication, and account capacity before launching a multi-call matrix. The runner
fails closed after a preflight error and retains only response metadata and a digest when
the provider payload cannot be parsed.
Why: the first live orientation run recorded sixteen unusable attempts. Evidence:
`responses.jsonl` and `results.json` from the local 2026-08-28 run. The light-model
responses could not be parsed, the strong-model responses reached payment-required, and
no valid comparative scores were produced. The correction is transport-aware parsing
plus a mandatory one-call preflight. Follow-up diagnostics showed that Granite 4.2's
default thinking mode exhausted the original 160-token generation cap and returned empty
final content, so the benchmark now disables thinking explicitly and uses the model-card
sampling defaults. The prevention check is a passing preflight artifact with non-empty
final content before any matrix authorization.
Source: live benchmark correction, 2026-08-28.

## D-44 · 2026-08-29 · Breadcrumbs owns the portable public repository ledger

Ruling: Breadcrumbs is the authoritative owner of the reusable, public repository
assessment ledger. Imports use case-insensitive owner/repository keys, preserve
evidence-only aliases and unknown fields, collapse duplicates, and never grant
authority. Operated repositories, private portfolio identities, internal paths, and
private evidence remain outside the public artifact and are reported only as aggregate
exclusions.
Why: a reusable public assessment layer belongs with the public pattern kit, while
restricted systems retain only their own evidence and data.
Source: operator repository-ownership correction, 2026-08-29.

## D-45 · 2026-08-29 · Portfolio ownership is machine-routable

Ruling: `kit.json` carries the versioned cross-repository ownership and transfer
contract. Breadcrumbs owns reusable public patterns and external public repository
assessment metadata, while source repositories retain source evidence, private records,
and operational authority. Portable identity and provenance intake is distinct from the
100 detailed appraisals governed by D-35.
Why: prose made the correct destination inferable but not deterministic for an agent.
The machine contract prevents local repository context from silently becoming ownership.
Source: cross-repository ownership incident review and operator-approved prevention work,
2026-08-29.

## D-46 — Workflow discovery and detailed review promotion remain evidence-staged

Date: 2026-09-01

Decision: Breadcrumbs keeps positively verified public repository identities in
the portable ledger even when they do not qualify for detailed promotion. Wave
R4 promotes 106 identities only after pinned README screening and preserves all
hardened transfer provenance, bringing the ledger to 206 detailed appraisals and
105 portable-only records without changing the 311 total. Community workflow
posts enter a separate versioned registry as discovery evidence. Popularity is
not a quality score, and a screened description is not reproduced or adopted.
Jarvis receives a public routing projection while live state and authority remain
in their owning repositories.

Why: deleting non-promoted identities would collapse discovery coverage into an
appraisal shortlist. Treating community posts as proven workflows would make the
same evidence-depth error in the opposite direction.

## D-47 — Close triage separately from appraisal and adoption

Date: 2026-09-01

Decision: every portable-only record receives an explicit public relevance
disposition, but remains in the registry unless the public identity or provenance
is invalidated. Workflow patterns may move to reproduced after their local public
contract passes deterministic synthetic tests. Reproduced does not mean adopted,
externally effective, installed, or authorized.

Why: complete coverage requires a disposition for every record, while evidence
honesty requires separate stages for identity intake, relevance triage, detailed
appraisal, local reproduction, and operational adoption.

## D-48 · 2026-09-06 · Point readers to the live Book 1 listing

Ruling: The README links the existing one-paragraph Book 1 pointer to the verified
Amazon Kindle listing at https://www.amazon.com/dp/B0HHZS6K32. It does not copy book
content or turn this public kit into a marketing repository.
Why: The listing is live, and the companion repository should complete the promised
reader path while preserving its standalone purpose and public-content boundary.
Source: Live KDP verification and Jovan's launch instruction, 2026-09-06.

## D-49 · 2026-09-11 · Shared-work checkpoints remain adopter-owned control evidence

Ruling: Breadcrumbs ships the shared-work checkpoint v1 contract as a strict,
copy-and-adapt ledger tool, schema, synthetic fixture, and lifecycle load seam.
Adopters retain their ledger and source records. Exact model and release claims
require trusted runtime receipts, and uninstrumented external sessions stay unknown.
Why: portable interfaces can prevent stale handoffs without turning this public kit
into an operational memory store or treating configured state as observed evidence.
Source: Jovan's authorized portable checkpoint implementation request, 2026-09-11.

## D-50 · 2026-09-11 · StaleToast names the public research catalog

Ruling: The public research catalog displays the name StaleToast. Breadcrumbs remains
the repository, codebase, governed-memory kit, paper identity, and GitHub Pages path.
Jarvis remains the applied runtime profiled by the catalog.
Why: a distinct display name separates the public evidence catalog from the reusable
Breadcrumbs kit without breaking repository links or technical consumers.
Source: Jovan's authorized public catalog rename, 2026-09-11.

## D-51 · 2026-10-06 · Add portable workflow worksheets

Ruling: Breadcrumbs includes copy-and-adapt worksheets for workflow capacity
estimation, small-change requests, and routine maintenance handoffs. They are
pattern-only documents and make no claim of software support or operational approval.

Why: readers can use practical planning and handoff formats alongside the kit's
repository and agent-operation patterns.

Source: Jovan's request to prepare generic supporting worksheets, 2026-10-06.

## D-52 · 2026-10-07 · Name the workflow practice series

Ruling: The public practice series is named Improve My Workflow and opens with
Embrace the Principles. Keep it simple is the first principle. The sequence then
examines current steps, automates one part, keeps human judgment, tests and
validates results, builds a system, and applies what was learned to refine it.

Why: readers should see a usable way to improve their own work without starting
with tool mechanics or a complicated memory process.

Source: Jovan's series naming and principles instruction, 2026-10-07.

## D-53 · 2026-10-11 · Daily research intake targets

Ruling: Daily StaleToast scouting targets one or two new research articles and
one or two public repositories through identity verification, deduplication,
bounded appraisal, ledger ingestion, and recorded editorial reassessment. Quality
gates take precedence over the count target; record shortfalls rather than filler.
The cumulative ledgers remain uncapped, and public sharing requires the normal
review boundary. This kit does not implement the external daily scheduler.

Why: discovery should produce reviewable ledger growth while preserving source
depth, historical evidence, and the difference between priority and adoption.

Source: maintainer instruction, 2026-10-11.

## D-54 · 2026-10-12 · Validate cumulative intake without rewriting history
Ruling: Validate live review totals against actual rows while preserving the historical import summary and identifying post-import rows separately. Require direct intake popularity dates and render their own observation dates.
Why: Fixed historical totals blocked legitimate growth, while a global observation date misdated new star counts.
Source: Operator-directed local repair of the daily intake validator; current invariant and catalog tests.

## D-55 · 2026-10-12 · Keep appraisal ranking and retained leads distinct
Ruling: Rerank every existing paper and repository in a source-bound appraisal routing projection, retaining ties and separate evidence states. Retain all unselected discovery leads with reason and next check in the next-round pool.
Why: Priority is not validity, popularity or adoption, and unselected leads should not disappear.
Source: Operator-requested 10-paper/20-repository expansion and explicit next-round-pool instruction.

## D-56 · 2026-10-12 · Promote the validated StaleToast intake through the main gate
Ruling: Publish the validated growth/provenance infrastructure and cumulative source intake through separate PRs and the repository merge workflow. Findings retain their existing appraisal limits; publication does not grant adoption or runtime authority.
Why: The operator approved promotion to main after reviewing today's growth.
Source: Operator instruction, "Lets promote to main."

## D-57 · 2026-10-12 · Dated charts and practical workflow articles
Ruling: Publish separate dated Research and Repository Hot 100 editions from the source-bound appraisal projection, preserving priority ties, candidate states and the uncapped archive. Publish practical workflow articles from the existing public registry with source evidence, synthetic examples and completion checks.
Why: Readers need an ordered discovery surface and usable workflow instructions without confusing editorial attention with evidence strength or adoption permission.
Source: Operator's chart and workflow-guide direction and renewed instruction to promote to main; implementation and content are reviewed through separate PRs.

## D-58 · 2026-10-13 · Reproducible chart priorities
Ruling: Ship a standard-library priority builder that regenerates the source-bound JSON and Markdown views from the owning ledgers, retaining the existing editorial method and evidence states. Check both projections in CI before building charts, without editing prior chart editions.
Why: A task-local generator cannot support repeatable daily intake or detect an incomplete source/appraisal update.
Source: Chart and workflow-guide implementation audit following main promotion.

## D-59 · 2026-10-13 · Version primary workflow sources explicitly
Ruling: Add an explicit workflow registry 1.1 contract for pinned primary documentation and research sources, while preserving 1.0 community records and routing compatibility. Require source identity, version, retrieval date, content digest and license status for new primary sources; preserve descriptive authority and require evidence records for reproduced and adopted states.
Why: A workflow guide needs sources beyond community posts without silently relaxing its source or adoption boundary.
Source: Workflow discovery implementation audit against the operator's guide and best-practice feedback goal.

## D-60 · 2026-10-13 · First primary workflow article
Ruling: Migrate the public workflow registry explicitly to 1.1 and add WF-006 from pinned primary approval-and-resume documentation, retaining screened status and all legacy records. Route its public proposal through JR-006 and retain the unselected recovery lead in the existing next-round pool.
Why: The workflow guide should grow through source review and usable procedures while keeping observed documentation, proposed safeguards, reproduction and consumer adoption distinct.
Source: Primary-source intake and overlap review for the operator's workflow discovery and best-practice feedback goal.

## D-61 · 2026-10-13 · Reader-facing evidence topics
Ruling: Present plain-English topic labels in charts, catalog filters, links and claim pages. Preserve stable claim IDs in data and URLs, with an optional evidence-reference disclosure for traceability.
Why: Readers should understand the subject without learning internal claim codes first.
Source: Operator instruction to replace reader-facing CI-006, CI-012 and related coding with human terms.

## D-62 · 2026-10-13 · Publish after the approved merge gate
Ruling: Resolve Pages releases from current main after direct main triggers or a successful merge-gate run with a matching main PR merged in its observation window. Build the exact revision, recheck main before upload and leave existing deployment alone when no new merge qualifies.
Why: Token-authored merges did not produce the push-triggered Pages runs, so approved catalog updates stayed unpublished until a manual dispatch.
Source: Observed releases for PR169 through PR176, GitHub workflow-event documentation and release-gate tests.

## D-63 · 2026-10-13 · Prompts as reviewed reusable resources
Ruling: Extend Breadcrumbs with a public prompt catalog for workflows, data stacks and systems, using original templates, named inputs, synthetic examples, expected output and concrete checks. Keep editorial selection separate from model-output evaluation, installed instructions and consumer adoption.
Why: A reusable prompt needs a clear task and a way to judge its result; calling it best does not establish measured model performance.
Source: Operator's expanded objective to include prompts for workflows, data stacks and systems.

## D-64 · 2026-10-13 · Preserve complete source links and frozen chart history
Ruling: Use one quoted-link and escaped-cell parser for research catalogs and editorial priorities. Restore the complete DOI for source 059 through an explicit, source-bound link erratum in derived chart data, preserving frozen editions, rankings and evidence states.
Why: A regex stopped at an inner URL parenthesis, breaking a live source link; archive corrections must not silently rewrite history.
Source: Live-source audit of the chart and research catalog, pinned ledger readback and parser/correction tests.

## D-65 · 2026-10-13 · Complete a bounded daily intake and second chart edition
Ruling: Add one abstract-screened candidate and one pinned README-screened repository through the existing canonical ledgers, retain counterevidence and deferred leads, and freeze a second dated chart edition from the reviewed all-source priorities. Preserve prior rows, import metadata and chart files unchanged.
Why: A real intake and rank-history transition verify the growth path without mistaking documentation screens for runtime or finding validation.
Source: October 13 source collection, native validator results and comparison against the October 12 edition.

## D-66 · 2026-10-13 · Verify an on-demand daily scout without duplicate growth
Ruling: An owner-requested immediate scout may execute the existing discovery and ranking workflow directly, counting each dated ingestion once and retaining additional leads for later appraisal. Record on-demand execution separately from the recurring timer trigger, and rerun frozen chart generation without rewriting an existing edition.
Why: Waiting for the timer does not verify the requested immediate execution, while counting the same sources again would invent growth.
Source: Owner request to run the daily scout now and verify the full ingestion and ranking workflow, primary-source screens and idempotent native rerun.

## D-67 · 2026-10-13 · Separate StaleToast catalog ownership from Breadcrumbs
Ruling: The-825/staletoast owns public research and repository intake, appraisals, rankings, chart history and retained leads. Breadcrumbs owns workflow guides, prompts and implementation patterns, consumes a revision/digest-pinned evidence-only export and preserves legacy records and URLs as compatibility routes.
Why: Readers and maintainers need distinct product responsibilities and one authoritative research ledger without losing existing source IDs, links or history.
Source: Owner instruction to create a standalone StaleToast repository and GitHub Pages site, followed by migration history, source-hash and immutable-export checks.


## D-68 · 2026-10-25 · Task outcomes before coordination details
Ruling: Reusable task views lead with intended outcome, actionable steps, performed versus validated work, remaining blocker, next action and completion acceptance. Ownership and interrupted-work recovery support that flow; runtime status and partial child completion do not establish parent completion.
Why: A reader needs to know what result remains and what evidence will close it before learning coordination mechanics.
Source: Operator direction to simplify human/agent collaboration around tasks, steps, validation and parent-project contribution.

## D-69 · 2026-10-25 · Keep recovery pointers small and evidence source-bound
Ruling: The living handoff starts with owner, owning-record pointer and next action. Detailed requirement, decision, custody, acknowledgment and separate evidence stages stay in the existing owning record; unknown origins and superseded snapshots remain explicit.
Why: A reader must recover the next safe action without turning a summary or completed slice into authority or parent completion.
Source: Owner-authorized October 21 workflow correction; templates/SESSION_STATE_TEMPLATE.md and templates/commands/checkpoint.md. This is a local behavioral template change, not runtime activation.
Identity: First drafted on 2026-10-21 as D-68 in commit 05b689938397e1bd56b3c7857e77d2ab37bb3f6c. Assigned D-69 during draft/main reconciliation; the published task-outcome D-68 and its text remain unchanged.

## D-70 · 2026-11-03 · Bound the outcome-evidence experiment, leave the checkpoint contract unmodified
Ruling: Add one public, synthetic, offline experiment in benchmarks/outcome-evidence/ that preserves each raw verdict, audits twelve invented outcomes against a separate typed observation registry with an allowlisted synthetic observer, and keeps unsupported or missing evidence at unknown. The shipped shared_work_checkpoint.py, its fixture and schema are unmodified; the experiment only calls the store as a baseline and reports acceptance as recording behavior, not outcome. Observer trust is a caller-supplied fixture assumption, not authentication or production enforcement, and no accuracy or efficiency claim follows.
Why: The StaleToast C-125 assessment found free-text completion evidence cannot separate a self-report from an observation; a bounded fixture checks that distinction without changing a production contract.
Source: arXiv 2610.01491v1 as assessed in the pinned StaleToast review (https://github.com/The-825/staletoast/blob/3d4715691857f8cf8d171377bdf1681236d25e0f/docs/staletoast-system-fit-appraisals-2026-11-03.md, entry C-125); benchmarks/outcome-evidence/README.md.

## D-71 · 2026-11-03 · Explain the book companion and memory method at the visitor entry point
Ruling: Breadcrumbs presents two connected paths: apply From Archivist to Architect with the free companion, or explore the scoped memory method through a small handoff, workflows and prompts. Governing Agents That Act remains one operational essay. Jarvis is a historical case study. StaleToast remains the separate canonical catalog, with no consumer-pin or archive change from this presentation work.
Why: Visitors need to understand the relationship and their next useful action without learning internal record codes or treating a source screen as validated practice.
Source: Jovan's November 3 visitor UX request and book/companion clarification; bounded Fable design review and local Codex resolution. Candidate pages require their own release gate.

## D-72 · 2026-11-03 · Describe continuity in everyday words
Ruling: Visitor headings and actions describe picking up where you left off, clear notes for next time, and helping the next person get started. Technical filenames, source titles, registry identities and original prompt instructions remain intact.
Why: Readers need the familiar idea of carrying work across a shift or session, without learning internal terminology first.
Source: Jovan approved the wording correction and publication of the reviewed visitor UX candidates in this task.

## D-73 · 2026-11-04 · Route outcome-focused collaboration through the loaded instructions
Ruling: CLAUDE.md routes exploration, directives, check-ins, user-surface verification and the next real transfer of work to docs/outcome-focused-collaboration.md. Reuse the existing continuity and retrospective rules; record source adoption separately from first observed use.
Why: Candidate ideas must not silently become commitments, and an implementation receipt must not substitute for a usable outcome or repeated manual repair.
Source: Maintainer direction to apply portable collaboration refinements across repositories. Existing privacy, ownership, review and release boundaries remain binding.

## D-74 · 2026-11-04 · Carry ship-it authority through one delivery pattern
Ruling: Use ship it as the human release instruction, retain historical technical aliases, and require fresh final-head checks, intended-target integration and merge-bound deployment receipts. Inventory all open PRs, including drafts, and refresh the target before each sibling integration.
Why: Per-PR fixes and stale approval wording hide shared delivery failures and repeat settled permission requests.
Source: Maintainer direction to reconcile, ship and deploy ready open work while preserving existing security, scope and funding boundaries.

## D-75 · 2026-11-07 · Scope sync publishing to an explicit App
Ruling: Template sync renders without writes by default. Publishing requires explicit opt-in and a repository-scoped GitHub App token with contents, pull requests and workflows write permissions. No built-in-token fallback. Existing human release gates remain.
Why: Workflow-file updates need a credential capability that the built-in token does not supply; implicit publishing would repeat failures or broaden authority unnoticed.
Source: Maintainer instruction to build the dedicated CI sync authentication path after inspecting the existing workflow. App installation, secrets and activation are separate from source preparation.

## D-76 · 2026-11-10 · Enforce what the manifest claims
Ruling: CI now runs the guards over this repo's own tree, runs every manifest selftest again on Python 3.9, and fails when a direct child of `templates/`, `ci-kit/` or `benchmarks/` has no `kit.json` row or problem route. A valid-UTF-8 guard joins the file-scan set. The 3.9 floor stays as stated.
Why: Three claims had no check behind them. The context budget was documented as build-failing while CI only ran its selftest, a 3.10-only call sat behind the 3.9 claim, and fifteen shipped artifacts had no manifest row.
Source: Maintainer go-ahead for the `ci:` follow-up to the 2026-11-10 codebase review.

## D-77 · 2026-10-27 · Concept lineage is a read-only evidence view
Ruling: Concept lineage ships as a portable standard-library validator and renderer with a fixed contract. Origin evidence is concept-scoped and separate from consumer use receipts. Labels describe supplied evidence and grant no authority, authenticity or adoption claim.
Why: A reader needs to see where an idea came from and which consumers decided what without a blended score or an inferred release state.
Source: Approved concept lineage design with owner-resolved origin and receipt-binding rules.
Identity: First drafted on 2026-10-27 as D-69 in commit 9fd1ab3. Assigned D-77 during reconciliation with main on 2026-11-11; the published D-69 through D-76 and their text remain unchanged.

## D-78 · 2026-11-24 · The shared-work checkpoint team is adopter configuration
Ruling: `shared_work_checkpoint.py` reads its planning and implementation teams from one `STAGE_POLICY` table at the top of the file instead of hardcoded principals and models. The shipped values are an example with a generic `owner` principal, and the fixture and schema follow it.
Why: The tool was listed as portable, but any team other than the example one failed every contract with a PermissionError until the code was edited.
Source: Maintainer approval of the 2026-11-24 new-user readiness follow-ups.

## D-79 · 2026-11-24 · Security reports go through private reporting
Ruling: `SECURITY.md` routes vulnerability reports to GitHub private vulnerability reporting on this repo, scoped to the merge gates, guards, workflows and hooks people copy. No email address and no response-time promise.
Why: A flaw in a copied gate spreads to every adopter, so it needs a private path to the maintainer before it is described in public.
Source: Maintainer approval of the 2026-11-24 new-user readiness follow-ups.

## D-80 · 2026-11-26 · The README opens with a "Use it now" block
Ruling: The README puts a two-step "Use it now" block directly under the banner. It points at the five starting files and the browser start page, so a new reader reaches the steps without reading the essay first.
Why: The five steps sat about 200 lines down, after the essay, and the readiness check found a first-time reader had to work out what to copy.
Source: Maintainer approval of the 2026-11-24 new-user readiness follow-ups, confirmed 2026-11-26.

## D-81 · 2026-11-26 · The front page drops the airport metaphor
Ruling: The README essay and the banner describe the pattern in plain terms. The airport framing is removed from the README and `assets/banner.svg`. The pattern, the five cues and every claim stay as they were. The deeper essays under `docs/` keep the framing until they get their own pass.
Why: The maintainer moved past the metaphor, and a first-time reader should meet the problem and the fix directly, before any analogy.
Source: Maintainer direction of 2026-11-26.

## D-82 · 2026-11-26 · The kit essays follow the front page into plain terms
Ruling: `docs/the-airport-model.md` is rewritten and renamed `docs/pointers-and-trails.md`. The white paper, `floating-memory.md` and the smaller essays drop the airport and grocery-store framing. Mechanisms borrowed from aviation and logistics keep a parenthetical credit to their source. No claim, number or evidence changes, and the white paper keeps Version 1.5 with a dated revision note. The research archive under `docs/` and the older ledger entries are left as written.
Why: D-81 moved the README and banner off the airport framing, and the essays it links to still opened with it.
Source: Maintainer direction of 2026-11-26.

## D-83 · 2026-11-26 · Public pages stop naming the retired coordination tool
Ruling: The white paper, `docs/cooperative-intelligence.md`, `docs/portfolio-coordination.md`, `llms.txt`, the orientation benchmark notes and the workflow registry column header describe "a coordination layer" in plain terms instead of naming the tool. The case-study page (`site/jarvis.html`), its home-page card and its styles and tests are removed, so no public page presents the retired tool. The benchmark notes also stop naming the employer. File names and field keys (`jarvis-workflow-routing.json`, `jarvis_routes`) stay for now because renaming them touches scripts, tests and the manifest; that rename is left for a separate ruling. The white paper's bound is unchanged. Older ledger entries and the research archive are left as written.
Why: The tool is retired and the repo is public, so stale names would ship with the launch.
Source: Maintainer direction of 2026-11-26.

## D-84 · 2026-11-26 · The workflow routing file and its key get neutral names
Ruling: `docs/jarvis-workflow-routing.json` is now `docs/workflow-routing.json`, the registry key `jarvis_routes` is `route_ids`, and route IDs move from `JR-NNN` to `RT-NNN`. The routing text says "live runtime state" instead of naming the retired tool. Older ledger entries keep the old names on purpose.
Why: The tool is retired and this repo is public with a launch on 2026-12-08, so the old names would ship in the file list, the manifest and the machine-readable registry. D-83 did the prose; this is the data contract.
Source: Maintainer direction of 2026-11-26.

## D-85 · 2026-11-28 · A policy-to-controls checklist ships in checklists/
Ruling: `checklists/policy-to-controls.md` ships. It maps each line of a written AI use policy to the control that enforces it, the layer it runs at and the evidence it leaves, and it says per row whether the mechanism ships in this kit or is pattern only.
Why: Teams are being told to write an AI use policy, and a written rule with no control behind it does not change what an agent does. The kit already ships most of the controls; nothing connected them to the policy.
Source: Maintainer direction of 2026-11-28.

## D-86 · 2026-12-01 · Crediting the maintainer's employer is allowed, data is not
Ruling: D-5's "no employer" clause is narrowed. Public docs, PR bodies and case studies may name UCR and the maintainer's role there as credit for where a pattern came from. Everything else in D-5 stands: no narrating a scrub, no private repo, no book, no business strategy, and no student data, PII, individual records or operational specifics (schemas, live figures, staff or student detail) in any form.
Why: The earlier blanket rule over-reached. The concern was accidental data leakage, not the name, and a named, real origin adds credibility to a kit whose argument is that these patterns survived production. A local `.provenance-terms` file that lists the employer should drop it, or the guard will keep blocking text the rule now allows.
Source: Maintainer direction of 2026-12-01.

## D-87 · 2026-12-01 · Safe agent PRs get the approval label automatically
Ruling: The CI kit ships `auto-greenlight.yml` and `auto_greenlight.py`, synced to every consuming repo. The approval label is applied without an operator when CI is green on the head, there is no conflict, the Codex review of that head is clean, and no operator-only path changed. Merge machinery, deploy, migrations, secrets, dependency manifests, rules files, deletions and renames still wait for a human label.
Why: Green, reviewed agent PRs were piling up behind a manual label, and the label added no information the checks did not already carry for low-risk changes.
A new push to a labeled PR removes the label, so approval always binds to the head it was given for.
Source: Maintainer direction of 2026-12-01.

## D-88 · 2026-12-01 · Approved PRs follow the base: update, recheck, keep the approval
Ruling: When the base branch moves, `auto-update-branches.yml` merges it into every open approved agent PR and the checks re-run on that head, so a PR is tested together with the PR that landed first. It updates only under `AUTOMERGE_PAT` (a head pushed with `GITHUB_TOKEN` has no `pull_request` run, so its approval reads stale and the PR strands). When the approval was fresh on the old head and the merge was clean, the job re-applies the label on the new head. A stale approval is never refreshed, and unapproved PRs are never updated. The approval is carried only onto the exact signed web-flow update commit whose first parent is the approved head. The job runs only from the base branch's copy (push to base, manual dispatch), never from a `pull_request` label event.
Why: A prerequisite PR kept landing and follow-up PRs, tested only against the old base, either failed late or merged untested together. Updating every open PR on every merge would multiply CI minutes, so it is limited to the PRs about to merge.
Supersedes the label-removal line of D-87 only for a clean base-only update by the updater; a push from anyone else still removes the label.
Source: Maintainer direction of 2026-12-01.

## D-89 · 2026-12-01 · ship-it is the single approval label
Ruling: `ship-it` is the one approval label in every repo that runs the merge gate. Gates keep accepting `greenlight` as a deprecated alias so no old PR or in-flight label breaks, and the label is never deleted without its own ruling. The kit ships `labels.json` and `sync_labels.py` so every repo gets the same label set; the script never deletes.
Why: Some repos accepted either label and others only the old one, so the owner had to guess which to apply based on the repo.
Source: Maintainer decision-card answer of 2026-12-01.

## D-90 · 2026-12-02 · A fresh reviewer agent records the review receipt itself
Ruling: The pre-push review gate accepts a receipt recorded by an agent that did not write the diff, with no human step. That reviewer records under its own name (`--reviewer`, `--kind agent`, and a required `--session` run id). The author never records its own review: `record` refuses a reviewer that matches a commit author, a `Co-Authored-By` name or the `Agent:` trailer, and vague names. Every `record` call, including refused and `findings` ones, is appended to a local log with the reviewer's identity. The rules block `ci-kit/prepush/review-rules-block.md` carries this into each repo's rules file.
Why: Agents were refused when recording a receipt, so the owner had to type the command each time. Whether the work was independently reviewed is the question; who types the command is not.
Source: Maintainer decision-card answer of 2026-12-02 (item 7).

## D-91 · 2026-12-03 · The public term is "collaborative intelligence"
Ruling: Public text uses "collaborative intelligence", not "cooperative intelligence". The two essays, the evaluation template, the papers page, the synthesis page and the pages that index them change title and wording. File paths keep the old spelling (`docs/cooperative-intelligence.md`, `docs/cooperative-intelligence-evaluation.md`, `templates/COOPERATIVE_INTELLIGENCE_EVALUATION_TEMPLATE.md`) because the825.co links to them by path. Older ledger entries (D-30, D-31, D-83) and the quoted wording of the research archive keep their original spelling on purpose.
Why: The maintainer, StaleToast and the825.co already say "collaborative", so two of the three published papers used a different name for the same idea.
Source: Maintainer direction of 2026-12-03.

## D-92 · 2026-12-03 · The README links the free scan and says where it came from before launch
Ruling: The README gets one origin sentence (built by studying top-ranked repos and research, run against a production system at UCR, credited per D-86 with no data or specifics) and one plain line to the free Trust Plane repo scan at `trust.the825.co/scan`. This moves the earlier, unrecorded call (2026-11-28) to hold any Trust Plane line until after launch up to before the 2026-12-08 launch. The full "Also from The 825" block still waits for 2026-12-09.
Why: The scan is free and needs no sign-in, so a single line gives launch-day visitors a next step without leading with the paid plan.
Source: Maintainer decision-card answer of 2026-12-03.

## D-93 · 2026-12-24 · The README leads with six practices worth copying
Ruling: The README names six practices up front: run and try to break the change, review by a second model family, a dated handoff, product and security principles, scheduled agents, and a scored rubric. Each row says what ships and what is only a pattern. The kit gains `docs/second-family-review.md`, `/verify-change`, and templates for product principles, security principles and a system rubric.
Why: The strongest pieces were spread across the kit, and four of the six had a gap a reader would hit on the first visit.
Source: Maintainer direction of 2026-12-24.

## D-94 · 2026-12-24 · Drive is the shared center, GitHub holds the code
Ruling: The README leads with one shared memory that any AI assistant can open from its own app: a Home page, an Atlas, a facts record and an agent log in Google Drive, with code in GitHub. The kit gains `templates/drive-atlas/` with an offline checker, `docs/drive-at-the-center.md` for the real connections and handoff paths, and `docs/working-models.md` for the twelve models. Examples are invented and come from everyday settings.
Why: The system has to work with any agent, and chat assistants usually connect to Drive, not to a repository. The first showcase taught review habits and left that out.
Source: Maintainer direction of 2026-12-24.

## D-95 · 2026-12-24 · The Home template has five parts
Ruling: `templates/drive-atlas/HOME_TEMPLATE.md` runs in this order: the purpose, one table of everything under Home, how agents connect, the working models, and a few rules. The connection table keeps "seen working" apart from "not checked", and ships with every row unchecked.
Why: A page that only lists folders tells an agent where files are, not how to reach them, how to hand work over or how to decide.
Source: Maintainer direction of 2026-12-24.

## D-96 · 2026-12-25 · Book worksheets ship as fillable copies here
Ruling: The nine worksheets from *From Archivist to Architect* ship in `templates/workflow-worksheets/` as standalone, pattern-only files. Only the worksheets cross. The book's chapters, figures and other text stay out of this repo.
Why: The book names this repo as its companion, and an ebook reader cannot fill in a table on the page.
Source: Maintainer ruling in the book's working session, 2026-12-25: "Yes add those worksheets from the book as well".

## D-97 · 2026-12-25 · A start page for readers new to GitHub
Ruling: `docs/new-to-github.md` is the entry point for a reader who has never used GitHub. The README and the worksheets folder link to it. It assumes a browser only and no account.
Why: The book sends non-technical readers here for worksheets, and the README opens in the language of coding agents.
Source: Maintainer direction of 2026-12-25 to cover how to use this repo for someone new to GitHub.

## D-98 · 2026-12-25 · The shared memory gets layers, and the kit catches up with current practice
Ruling: The Drive Atlas starter becomes layered: a map of everything, a map for each area and each project, a readable Atlas page that is changed first, and a JSON copy checked against it. When a map and the file it points to disagree, the file wins. The kit gains shared notes and whiteboard pages, a goal record, a stop switch (pattern only), a silent-catch guard and a secret scan. Whatever is young or pattern-only says so where a reader meets it.
Why: The starter showed one flat list of topics, which stops working once there are several projects, and a sweep of the kit found four practices in daily use that a reader could not copy.
Source: Maintainer direction of 2026-12-25 for a full continuity sweep. The pull request waits for the maintainer's approval.

## D-99 · 2026-12-25 · Decisions are handed over at the start, and a PR names the one it relied on
Ruling: `AGENTS.md` carries a generated list of every decision in force, and `CLAUDE.md` imports it, so each coding tool loads it without being asked. An agent PR merges only when its body quotes the text of a decision in this ledger that is still in force and says how it shaped the work. `scripts/decisions_in_hand.py` makes the list and checks both. It runs this repo and is not yet a kit template. This narrows D-12: a pull request that adds or retires a ruling now changes `AGENTS.md`, so it needs the approval label.
Why: An instruction to go and read a file is easy to skip, and nothing showed whether it had been followed. The check proves a real entry was opened, not that it was understood, so a reviewer still judges whether it fits.
Source: Maintainer direction of 2026-12-25.

## D-100 · 2026-12-26 · The site opens as a front door on a paper ground
Ruling: The public site leads with the core idea: a shared memory of short notes in one place, so every new session starts from the same context, named for the trail in Hansel and Gretel. What grew from it comes next: workflow guides and prompts, the book worksheets, worksheets for a recurring task, and the kit for agents on a codebase. A Worksheets page joins the navigation and routes to every shipped worksheet by the problem it solves. Pages read as dark ink on paper, with forest kept for the header, front-page band and footer. The palette and type of D-37 stay, and both paths of D-71 stay.
Why: The maintainer described the concept on 2026-12-26 as a small trail that leads to the bigger thing, with one shared memory at the center and the rest built out from it. The site opened with an exercise before saying what it was, never mentioned the worksheets, and scrolled sideways on a phone.
Source: Maintainer request of 2026-12-26 to improve this site the way the825.co was improved. The pull request waits for the maintainer's approval.

## D-101 · 2026-12-26 · Three more book worksheets ship in the kit
Ruling: `templates/workflow-worksheets/` gains three pattern-only worksheets from *From Archivist to Architect*: an office in order starter, a run receipt, and practice records. They follow the same rules as the earlier nine: each stands alone, states what it assumes, and carries placeholders only.
Why: The book sends readers here for fillable copies, and these three tools were in the current edition with no copy to fill in.
Source: Maintainer request, 2026-12-26.

## D-102 · 2026-12-26 · Agent PRs merge themselves in a trial through January 31, 2027
Ruling: Through January 31, 2027, Pacific, this repo runs the kit's own `auto-greenlight.yml`. An agent PR gets the approval label by itself once its checks pass and Codex reviewed that exact version with nothing unresolved. The maintainer approves only changes to the merge rules, automated checks or agent rules, deletions and renames, and secrets, deploy settings, database changes and new dependencies. The tests beside the code they cover are not among those checks: they change with the code, and the review reads both. A line this ledger adds to the generated list in `AGENTS.md` is not an agent rule change, so for the trial this suspends the last sentence of D-99. After the last day the maintainer labels every gated PR again, unless a later ruling extends it.
Why: Approving by hand had become the bottleneck, and the checks and the review already look at every version.
Source: Maintainer decision-card answer of 2026-12-26, "Trial through January 31". The list exception and the line about tests are the agent's reading, put to the maintainer with the pull request. `.github/workflows/auto-greenlight.yml`.

## D-103 · 2026-12-27 · A free money toolkit ships for households
Ruling: `templates/money-toolkit/` ships free, open source workbooks for household money: budgets for a household, a first job, a teenager and a parent on a fixed income, and calculators for loans, debts, student loans, debt-to-income and buying a home. They serve a different reader than the rest of the kit, so they get their own front door, `site/money.html`, and say plainly that no agent, repo or code is needed. They hold made-up numbers only, and each rule or limit they use names its source. Building them needs openpyxl and LibreOffice. Using and checking them needs neither.
Why: The maintainer asked for these as free tools for every age, kept apart from the data kits that are sold.
Source: Maintainer direction of 2026-12-27. The separate front door is the agent's reading, put to the maintainer with the pull request.

## D-104 · 2026-12-28 · A skill trial template ships, as a record with no runner
Ruling: `templates/SKILL_TRIAL_TEMPLATE.md` ships as a hand-filled record for testing one skill against no skill: the same model on the same tasks, a bar written before the first run, a judge who cannot tell the two results apart, and three answers, shown, not shown or worse. No runner or judge ships with it, and the template says so where a reader meets it.
Why: The kit helps a reader keep a skill library healthy and notice unused skills, but had nothing for the first question, whether a skill changes the result at all.
Source: Maintainer direction of 2026-12-28 to build the gaps found in a review of public skill collections. Shipping it as a record with no runner is the agent's reading, put to the maintainer with the pull request.

## D-105 · 2026-12-28 · The money toolkit covers renting, cars, college, savings and retirement, with prompts
Ruling: `templates/money-toolkit/` grows from five workbooks to nine: a renter budget, renting and car calculators, a college comparison, and savings and retirement calculators. It also ships `AI_PROMPTS.md`, one prompt for each calculator, with test numbers and the right answer so a reader can tell whether the sheet an assistant builds is correct. The checker compares those answers with the example workbooks. The college comparison keeps student and parent borrowing on separate rows and counts every year. D-103 still sets the audience, the front door and the sourcing rule.
Why: The maintainer asked for free, printable calculators for renters, students and parents, and said they could be AI prompts too. A prompt with no known answer would hand a reader a sheet they cannot check.
Source: Maintainer direction of 2026-12-28. The grouping into four new workbooks and the test answers are the agent's reading, put to the maintainer with the pull request.

## D-106 · 2026-12-31 · The site gets a system map page
Ruling: `site/map.html` draws one request from the reader's ask to the finished result, with shared memory above it and the reader's approval in it. It uses an invented example and general roles, never a real setup's machines or tool names. The five handoff steps, blind second opinions and the map itself are pattern-only, and the page says so. It is linked from the home page's lookup list, not the menu.
Why: The kit explains each part on its own page, but a reader with several AI tools had no one picture of how the parts connect, or a way to draw their own.
Source: Maintainer request and approval of the draft, 2026-12-31. Leaving it out of the menu is the agent's reading, put to the maintainer with the pull request.

## D-107 · 2027-01-01 · The white paper moves to version 2.0
Ruling: `docs/breadcrumbs-whitepaper.md` is rewritten as version 2.0. It opens with the reader's problem and the person's part, in plain words, and keeps the five mechanisms in the second half. It prints the maintainer's own small test results, including the failed passing marks, and a starting system score of 46 out of 100, and it says what each number does not show. Those results are reported by the author from the author's own runs; the raw runs are not in this repository, and the paper does not say they are. Later scores use the same version of the rubric. Breadcrumbs is the name of both the trail and the whole system in the paper. Version 1.5 stays in the git history.
Why: Agents now keep their own memories, so the paper's opening problem had changed, and version 1.5 claimed a gap in the research that has since been filled.
Source: Maintainer request of 2026-12-30, comments on the draft, and approval to go live on 2027-01-01. Reporting the results without the raw runs is the agent's reading, put to the maintainer with the pull request.

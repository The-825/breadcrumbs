# Breadcrumbs: cue-placement memory for AI agent fleets

*A working paper from one practitioner. Version 1.5, August 20, 2026. This describes a
pattern I run in production, generalized so you can run it too. The memory layer here
is a personal insight project, built on my own time out of my own need to stop
re-explaining context to my tools; it sits alongside the day job rather than being
part of it. It is not a product and there is nothing to buy; the companion artifacts
are in this repository under MIT.*

*Revised November 26, 2026: wording only. The airport and grocery-store framing is removed,
and two mentions of a retired coordination tool are reworded, in favor of plain
description; no claim, number or evidence changed.*

## Abstract

Not every coding-agent environment carries working context from one session into a
fresh session. I encountered that gap while running many Claude Code sessions each week
across multiple concurrent efforts in one repository system. Common remedies emphasize
retrieval through vector stores, knowledge graphs, and ranking layers that answer "what
should the agent remember?" In my experience, retrieval was not the central failure
mode. My failures were governance failures: a session claiming work was done when it
was not, redoing work a previous session had finished, or acting confidently on a fact
that had changed underneath it. This paper describes a different approach: design the
environment so participants do not have to reconstruct it. The system may carry
a great deal of logistical complexity, but each model should experience only the part
that is local to its task: the relevant material is easy to recognize, the labels are
clear, and the next action is close at hand. Five mechanisms, all
implementable with git, shell hooks, and plain text files, support that experience:
event-triggered context placement, refusal at consequential boundaries, oracle-gated
verification, grounded versioned handoffs, and append-only supersession. The original
design problem was continuity among concurrent Claude Code sessions working against a
moving repository while context windows filled and compacted. The design objective is
to preserve the smallest vivid account of current state so any assigned session,
including a lighter subagent, spends as little context and effort as possible reaching
the real work. That objective is testable and not yet proven. I include the incident
that convinced me to publish, in which the system caught a false memory about itself,
and an explicit account of what I have not proven.

## 1. The problem is not recall

A fresh agent session without reliable continuity pays a tax before any real work
happens: re-reading files to
guess the current state, re-deriving decisions already made, being re-briefed by a
human who has explained the same context many times before. Bigger context windows and
better retrieval shrink parts of this tax, but three failure modes survive any amount
of recall, because they are failures of discipline, not of memory capacity:

1. **False completion.** A session reports "done" while an obligation still dangles: a
   follow-up unshipped, a migration half-applied, part two of three quietly dropped.
2. **Duplicate work.** A session redoes what a predecessor finished, because the
   predecessor's record of finishing was buried in a transcript nobody reads.
3. **Stale action.** A session acts on a fact that changed after it last looked, with
   no signal that the ground moved.
4. **Parallel drift.** One session works on component A while another changes component
   B or advances the main branch, and neither receives the small update that would have
   changed its next decision.
5. **Compaction loss.** A long session compresses its context and drops the exact job,
   decision, identifier, or unresolved obligation that the next step depends on.

Retrieval systems make these worse in one specific way: they let the model write its
own confidence. A memory entry that says "verified" because the model felt sure is a
liability with a timestamp.

The cost is not only correctness. Every re-read, repeated explanation, and oversized
boot packet consumes context that could have been spent on the task. The memory system
therefore has to preserve vivid state while remaining smaller than the history it
replaces.

## 2. The design stance: architect the environment

Drop an experienced engineer into a repository they have never seen and they still move
through it almost as fast as their own. Drop a newcomer into that same repository and
they are anxious and slow, reading every file twice, asking someone at every junction.
Same repository, same files, wildly different experience. The experienced engineer is
not fast because they memorized this particular repo. They are fast because they learned
how repositories work as a system: what a file header means, what to ignore, what to
trust, where the pattern holds regardless of which repo they are in.

The more useful observation is what happens to the newcomer by their second project.
Nobody hands them a manual between jobs. They do it once, notice the pattern underneath
the specifics, and carry it forward. The second project is not easier because it is
simpler; it is easier because they stopped treating the first one as a one-off and
started treating it as an instance of a system they now understand. That gap, not a
bigger archive, is the design target here: not "give the agent
more to remember," but give the environment enough structure that a session on its
first visit can move with less uncertainty.

Underneath, the system coordinates repositories, evidence, permissions, handoffs,
verification, routing, and recovery all at once. At the point of work, a participant
should recognize where it is, see only the material relevant to its task, know what it
may take or change, and find an obvious path to finish. Breadcrumbs is the architect of
that environment. It does not
make every participant equally capable. It keeps them from spending their capability
reconstructing the building.

Applied to agents: instead of building a smarter archive the agent must remember to
consult, place cues at the moments where agent behavior already happens, at the
exact spot the decision gets made. The moments
are few and predictable: session start, a relevant prompt, first contact with a governed
file, finishing work, claiming certainty, requesting authority, and handing off.
Discipline is encoded as refusals rather than reminders where consequences justify it,
because a reminder can be ignored and a refusal cannot.

## 2.5 This is not folk wisdom: the science underneath the cues

I arrived at cue placement by irritation, but the pattern has names, and I found them
after the fact, which I take as a good sign: the design converged on things that are
known to be true about memory in general.

**Cue-dependent memory.** The psychology of recall (Tulving's encoding specificity,
decades old and well replicated) says retrieval works best when the context at recall
matches the context at encoding. That is the literal mechanism behind placing a cue at the
point of decision rather than a general map up front. Event-triggered placement works because it recreates the
working context, this repo, this branch, these open obligations, at the exact moment
recall is needed, instead of asking the agent to fetch it cold from an archive it has
to remember exists.

**Distributed cognition.** Studies of ship crews and airline cockpits (Hutchins,
*Cognition in the Wild*) found that the cognition of a working system does not live in
any one head; it lives in the ensemble of people and instruments. A pilot does not
remember the altitude. The altimeter holds it, and the pilot's competence is knowing
where to look. The same distribution holds in any large operation: each role
handles its own part, and none of them needs the whole picture to do their job well. That is the honest
description of what this system is: I am not giving an agent a better memory. I am
building a small cognitive system in which the memory does not have to live in the
agent at all, and a competent session is one that knows where to look.

**Prompts at the point of ability.** Behavior design (the Fogg model: behavior needs
motivation, ability, and a prompt arriving together) explains why reminders fail and
placed cues work. A reminder gambles that motivation will exist later, somewhere else.
A cue at session start fires at the moment of maximum ability, before the agent has
invested in any wrong path, which is why session start is the highest-leverage place for a
cue. And a refusal removes motivation from the equation entirely.

**Never trust, always verify.** Security engineering already has the vocabulary for
my oracle rule: zero trust. No claim is trusted because of who makes it, including
the system's own components; verification comes from an independent check or it is
not verification. An agent marking its own work "verified" is a self-signed
certificate, and it should be treated exactly the way you treat those.

**Organizational memory.** The literature on how institutions retain knowledge (Walsh
and Ungson's retention bins) observes that most knowledge loss happens because
knowledge lives only in individuals, and individuals leave. Coding environments that
do not preserve reliable session-to-session context reproduce that loss repeatedly. So
the durable parts have to live in the other bins, the procedures, the roles, and the
archives, which is why the design keeps pushing continuity out of the participants and
into the structure.

### The hierarchy: from custody to efficient action

Reading the five mechanisms as a flat list undersells how they depend on each other.
The functional hierarchy is:

1. **Custody.** The authoritative record has a named owner and survives beyond any
   participant or session.
2. **Relevance.** The participant receives the smallest context that fits the current
   task instead of the whole archive.
3. **Provenance.** Every consequential claim points back to its source and records when
   it became available.
4. **Authority.** The system distinguishes what a participant may read, propose,
   verify, decide, or execute for this audience and consequence level.
5. **Verification.** Confidence is not evidence. A claim earns standing through a
   named oracle or remains explicitly asserted.
6. **Correction and recovery.** Supersession, tombstones, validity windows, and
   handoffs contain errors without erasing how they happened.
7. **Efficiency.** Once the lower layers hold, participants spend less effort locating
   and validating their starting state and more effort on the actual objective.

The last layer is the design target, not a result this paper has already established.
The case study that follows shows correction and recovery working once in one system.

## 3. The five mechanisms

**3.1 Event-triggered context placement.** Every session starts with a small injected
packet it did not have to ask for: the short list of facts that must never be wrong
(frozen verbatim and pinned by a test, so a missing line fails a build), the open
obligations no session has finished, and a delta of what changed since this session last
acted. Narrower cues can arrive when a prompt matches an indexed topic or when a
governed file is first touched. Every injection is a tax, so it is budgeted and has to
earn its place.

**3.2 Refusal at consequential boundaries.** A session cannot simply assert "done."
It records a completion claim, and the recorder refuses the claim while obligations
dangle. The same pattern applies when a participant lacks authority to publish, merge,
send, expose a protected audience, or reintroduce a tombstoned answer. The options are
to satisfy the condition, park the work with the leftovers explicitly attached, or
defer a named item with an owner and a deadline. The system refuses the unsafe boundary,
not the entire workflow.

**3.3 Oracle-gated verification.** No agent may mark its own claim "verified."
Verified status requires naming an objective oracle: a CI result, a data assertion
against a live store, a deployment probe, or another check independent of the writer.
Everything else is stamped "asserted," and every future reader of an asserted entry
sees an instruction to re-verify before acting on it. A human ruling establishes
authority or a decision, not automatically factual proof. The grammar keeps those
functions distinct: owner-ratified decisions, oracle-verified claims, observed or tested
evidence, asserted claims, and unattributable material held in quarantine.

**3.4 Grounded versioned handoffs.** Shared memory state carries a version marker, and each
session acknowledges the version it booted on, the way pilots read back that they have
"information Bravo." Staleness becomes visible at a glance instead of surfacing as a
wrong decision. Session-to-session handoffs are written briefs with a replay guard:
read what your predecessor actually did before you redo it. Durable decisions are
written down in the same turn they are made, because a ruling that lives only in a
transcript gets re-litigated by the next session. The acknowledgement matters: a
handoff is not complete merely because one participant wrote it. The next participant
must be able to identify the current state, scope, limits, and unresolved work.

**3.5 Append-only supersession.** No memory entry is edited in place. A wrong entry is
killed by a newer entry that names it and explains the correction. The record of being
wrong survives, which is what makes the system auditable, and what made the incident
below tellable at all.

The implementation adds four refinements on the same principle:

- **Tombstones with redirects.** A correction that only overwrites is half a
  correction: the next session that re-derives the old value writes it right back.
  A rejected value gets a tombstone keyed on the value itself, with a mandatory
  reason; the store refuses to re-assert it until the tombstone is deliberately
  lifted, on the record. The tombstone can also name the value to use instead, so
  hitting it is a redirect rather than a dead end. And because a tombstone is only
  as good as retrieval honoring it, a standing forbidden-hit check asserts that a
  superseded value never wins the injection lane again; a hit is regression, not
  correction.
- **Validity windows.** A fact can be true for an era rather than forever. An entry
  may carry an optional valid-from and valid-until, so a session reasoning about a
  past period applies the rule that governed then, not today's, and asks the window
  instead of inferring it from supersession order.
- **Audience scoping.** Every fact carries a scope (public, internal, or regulated),
  and context assembly filters by the audience it is being built for, failing closed:
  an unscoped tier is omitted entirely rather than guessed at.
- **Verification timing, distinct from recording timing.** The Atlas's review of this
  system (section 6) found the sharpest gap in all of it here: a replay that asks
  "what did the memory know as of time T" checked only when a fact was recorded,
  never when it was verified, so a fact verified weeks later replayed as verified at
  any T in between, an oracle the session at T did not actually have. Verification now
  carries its own timestamp, and a replay before it shows the honest state, asserted,
  not verified. Ledgers written before the fix get a one-time soft backfill rather
  than a sudden, unearned trust drop: the best available signal stands in for the
  missing timestamp, flagged as inferred rather than observed, so the two are never
  confused later.

Two mechanisms outside this list appear in the lighter companion kit that ships with
this paper's artifacts, which uses a settled-facts index rather than the full
supersession ledger above. Its promotion step is executable, and its staleness horizon
reads each ledger's own re-check cadence instead of imposing one fixed number on every
ledger. Neither changes the five mechanisms; both keep the kit's behavior aligned with
its stated contract.

## 4. Case study: the day it caught itself

This is correction and recovery observed in the wild, once, in my one office: the
system holding a false belief about itself, discovering it through its own machinery,
and correcting the record without destroying the evidence.

In plain terms first, because the mechanics obscure how ordinary the failure was: I
wrote down that I had done something. I had not done it. Because my own written record
was wrong, every session had been quietly starting with less than half the memory it
was supposed to have, for days, and nothing complained.

The detail. There is a limit on how much of the memory files get loaded into each
session at startup, and a separate check that enforces that limit. I raised the limit
so sessions could carry more. In the permanent record I wrote that I had raised the
enforcing check to match. I had not. The check stayed at the old, smaller number, so
every session began loading its memory, hit the old limit, and was cut off partway
through. Nothing failed loudly; sessions simply started knowing less than they should
have.

Weeks later, a pass that reads every claim in the written record and compares it
against what the code actually does found the entry, checked it, and reported it false.
The entry had even pointed at the wrong file. That morning's own session startup was
the live evidence.

The fix took an hour: the guard resized from measured data, a test added that fails if
anyone shrinks the cap without re-measuring, and the false ledger entry superseded on
the record by a correction explaining exactly what was wrong. Nothing was deleted.

I offer this instead of a benchmark. The practical fear with agent memory is not
forgetting; it is confident false state. And the specific thing worth noticing is that
this was not a bug in code. It was a false entry in the documentation, which is a
harder problem, because a wrong note does not look wrong. Nothing normally checks a
written record against reality, which is exactly why bad documentation survives in
organizations for years. A system that can hold a false belief about itself, notice it
through its own machinery, and correct the record while keeping the evidence of having
been wrong, answers the real fear in a way a retrieval score cannot. It is also
difficult to fake, because the entire history sits in version control.

## 4.5 Auditing the archive: what eighteen months of my own sessions showed

The case study above is one incident. It is fair to ask whether the mechanisms address
anything more than the failure that produced them. So I did the obvious thing and had
never done: I exported eighteen months of my own session history, 216 conversations and
roughly 1,300 of my own turns, and read it as evidence rather than as nostalgia.

I recommend this to anyone building a memory system, and I want to be precise about why
it is not merely an interesting exercise. A memory design has two very different failure
modes that look identical from the inside. Either the store you needed does not exist,
or it exists and nobody used it. You cannot tell which from the design, and you cannot
tell from a single session. You can tell from the archive, because the archive records
what you actually asked for, over and over, and what you never once reached for. The
audit is the only instrument I have found that distinguishes a missing mechanism from an
unused one, and the two need opposite fixes.

The counts below are turn and thread counts, not impressions. They are unflattering on
purpose.

**Re-derivation is the dominant cost, and most of it had a home already.** Nine separate
threads across eight weeks re-derived the same question about how my tooling should be
arranged, each producing a recommendation, none producing a record the next thread could
read. The current version of a document corpus was re-established at least eleven times
across five threads, and the tell was the escalation: I kept widening the search radius
because the answer kept coming back incomplete. Basic identity facts were re-stated
across nine and eleven threads respectively. Nearly all of this belonged in stores I had
already built. The decisions ledger existed. The settled-facts store existed. Neither
carried this class of fact, because nothing classified "where should this kind of work
live" as ruling-shaped. That is an unused mechanism, and the fix is a trigger, not a new
store.

**Repeated corrections are specification bugs, and mine were legible.** One rule about
document voice was issued six times across five threads. The no-em-dash rule was issued
six times across three threads, including one explicit request to push it into the
generating prompts rather than apply it per artifact. That request landed and the rule
was still being applied by hand months later. My rules were enforced on code, by parse
checks and lint guards and CI, and not at all on generated documents. This is the
[specification debt](specification-debt.md) signal, and the archive is what made it
countable.

**A correction that does not survive regeneration is the single most expensive pattern
I found.** In one thread the same two corrections appear five times each, four of them
near-verbatim re-pastes with small clarifying additions. I was re-pasting because the
artifact was being rebuilt and the correction was not carried into the rebuild. A
project-scoped decisions ledger cannot catch this, because the correction is not
project-shaped, it is artifact-shaped. That was a genuinely missing mechanism, and it
became the [artifact correction ledger](artifact-correction-ledger.md).

**Boundaries leak in ways nobody logs.** Thirty-four bare "Continue" turns across twelve
threads, sixteen of them in a single thread. Every one is a resume from truncated state
where a partial deliverable can drop an item unnoticed. Fifty-one turns carried an
attachment and no text at all, so the intent lived only in the file and later
reconstruction had nothing to grip. Neither of these shows up in any conventional
measure of how a session went.

**The most useful finding was positive, which I did not expect.** The sessions that went
best all shared one structure: a numbered block of questions, each carrying a recommended
answer, blocking on a single reply. Twenty-five questions resolved in twenty-one turns.
Eighteen in fourteen. Twelve in nineteen. Seven in fourteen. Against that, the two worst
sessions in the archive carried six and sixteen questions across two hundred eighty-five
and one hundred six turns. Question density correlates with low turn count, which is the
opposite of the intuition, and the reason is that a block front-loads ambiguity into one
exchange instead of leaking it across fifty turns of rework. That pattern was emergent
and unnamed. Naming it is the whole intervention. It is written up as
[batched decision blocks](batched-decision-blocks.md).

The honest limits of this evidence. It is a retrospective self-audit by the person being
audited, on one operator's archive, and the counts measure how often I asked, not how
much any single ask cost. Most of the archive predates most of the mechanisms above, so
it measures the problem well and says almost nothing about the fix. What it establishes
is narrower than a result and more useful than an anecdote: the failures a cue-placement
design targets are real, frequent, and countable in ordinary work, and roughly half of
them were failures of a mechanism I already had and never pointed at the right corpus.

## 5. The continuity protocol

The original system joined Claude Code sessions working concurrently against one
repository environment. A participating session needed only to follow a small loop:

1. Read the compact boot packet: current branch and repository state, active work,
   relevant decisions, unresolved obligations, and pointers to deeper evidence.
2. Follow narrow cues only when the task, prompt, or file makes them relevant.
3. Do the work, while checking whether another session or the main branch moved the
   shared state underneath it.
4. Record what is now true, what remains open, what evidence anchors the claim, and
   which memory version the session used.

The point is compression without flattening. The boot packet must be small enough to
protect the context window, but vivid enough to preserve the identifiers, dependencies,
decisions, and unfinished work that a generic summary tends to lose. Pointers keep the
packet small. Placed cues make the referenced detail arrive only when the participant
reaches the relevant file.

Model capability can change the quality of the final work without changing the route
to it. A primary session or a lighter subagent should be able to reach the same
authoritative starting state without re-reading the whole repository or transcript.
That is the efficiency objective: reduce tokens, search, and re-explanation before the
real task begins. It is not a claim that different model tiers reason equally well.

The same protocol may transfer to other vendors, and my current workflow now includes
them, but that is not the evidence base for this paper. The claim here remains bounded
to the session-continuity problem that produced the system. Cross-vendor orchestration
and deciding when one or several agents should work belong to the broader
collaborative-intelligence evaluation, not to this memory result.

## 6. Related work, briefly and honestly

The retrieval tier (episodic and semantic memory stores with ranked recall) is mature
and well served by existing open-source and commercial systems; this paper takes no
position on which to use, because the pattern here sits beside them, not in place of
them.

Using git as a memory substrate is likewise not novel, and I make no claim to it. The
clearest instance is Letta's Context Repositories, shipped February 2026, which stores
a coding agent's context as files and, in their words, is "git-backed, so every change
to memory is automatically versioned with informative commit messages." That is the
same substrate choice made here, made independently and shipped inside a real runtime.
Anyone deciding between approaches on storage alone should look at theirs first: it is
integrated, it is maintained by a team, and it costs a slash command to turn on, where
this is a pattern you assemble yourself. Two open-source projects, Memoria and
GitAgent, occupy the same ground.

Which is the useful place to say what the substrate does and does not buy you.
Versioning answers what changed and when. It does not answer who was allowed to write
it, what had to be true before the write was accepted, or whether a correction actually
landed rather than being merely asserted. A perfectly versioned memory can be
confidently, durably wrong, and the commit log will faithfully record every step of it
being wrong.

What I have not found elsewhere, and what this paper is actually about, is the
governance layer: write-time refusal, verification gated on named oracles rather than
model confidence, obligation tracking with deadlines, versioned staleness signaling,
and append-only supersession, running together in one production system. Recent
academic work has begun naming the failure modes this layer answers (stale
propagation, contradiction persistence, provenance collapse), which I read as evidence
the layer is real rather than a private habit of mine.

There is a second comparison worth drawing, and it is not with a research system.
Consumer assistant products now ship cross-session memory by default, and it is the
version of this idea most readers have actually used. Asked to describe its own memory,
one such assistant reported holding summarized impressions of past conversations rather
than transcripts, updated in the background, with a search tool for retrieving older
chats when the summary came up short. That is a reasonable design and it optimizes for
the right thing for its use case: memory that costs the user nothing to maintain and
requires no discipline to keep working.

The trade it makes is visibility. A summarized impression cannot be diffed, dated, or
corrected in place. You cannot ask when a fact entered, what it superseded, or whether
it is still true, because the artifact holding it is not a document you can open. When
such a system is wrong about you, the repair path is to say so and hope the next
summarization pass absorbs it.

That is the axis this paper is actually on, and it is worth stating more precisely than
"agents forget between sessions." They increasingly do not forget, and increasingly they
store what they remember somewhere you could read. The question that survives both is
whether the memory is **governed**: whether a claim can be refused at the moment it is
written, whether calling something verified requires an oracle outside the writer, and
whether a correction is provably landed rather than merely announced. Inspectable is the
floor. Governed is the claim.

Three tests get you to the floor, and they apply to any memory system including the one
described here:

1. **Can you read it?** Not a summary of it, the actual stored artifact.
2. **Can you date it?** When did this enter, and what did it replace?
3. **Can a correction be verified as landed?** Not "I told it," but a durable record
   showing the old value retired and the new one in place.

A git-backed store passes the first two by construction. The third is where storage
stops helping, because it is not a question about the artifact, it is a question about
the process that wrote to it. That is the whole of section 3.

Every mechanism in section 3 exists to answer yes to those, and the cost is real: this
approach requires maintenance that an automatic summarizer does not. A reader whose
problem is convenience should use the automatic one. A reader who has been burned by an
agent acting confidently on a fact that changed underneath it is reading the right
paper, because that failure is invisible until you can audit the memory, and by then
the wrong action has already been taken.

The most useful single survey I have found is the
[Agent Memory Atlas](https://neoneye.github.io/agent-memory-atlas/), a field guide
analyzing open-source agent memory systems and distilling them into named design
patterns. When I last checked, in late November 2026, it listed 911 systems and 21
patterns, and the catalog keeps growing, so read its current count rather than trusting
mine. My comparison below was run against an earlier, smaller edition of it. Its
central thesis, that correction rather than retrieval is where memory fails, is the
same conclusion this paper's incident forced on me independently, and that convergence
is worth more than either claim alone. I mined its full catalog programmatically and checked this system against it both ways: several of its
patterns turned out to be things already running here under other names
(evidence-before-belief, scope as a first-class key, correction reaching every
derived artifact), and several were genuine deltas I borrowed and shipped, including
the rejected-value tombstone's must-not-come-back test, keep-records so a reviewed
curation proposal is not re-proposed forever, a deliberate search for contradicting
evidence before asserting a positive, and a write guard under which a model-inferred
entry cannot silently supersede a human-stated one. Borrowing on the record is part
of the pattern too: each of those carries its source in the commit that landed it.
Its review of this system also found a real defect, the verification-timing gap
section 3.5 now describes, which is the useful kind of external review: not a score,
a place to look. After that fix landed I ran the Atlas's own seven-mechanism rubric
against this system myself rather than waiting for its next external pass, the same
inspect-trace-separate-synthesize method, pinned to a commit, published alongside
this paper. Self-review is not a substitute for the outside eye that found the gap in
the first place, and the writeup says so.

There is a neighboring distinction this system now makes explicitly: governing an
agent is not the same as governing the work the agent produces. Jason Stanley names
these as separate objects. Actor governance asks what a human or agent may access and
do. Work governance asks whether this particular unit of work was authorized, reviewed
at the level its stakes require, reproducible from evidence, and assigned to an
accountable owner. That distinction improved the implementation here. The shared task
contract now declares stakes, review mode, task-specific evaluation criteria, and the
judgments that remain human-owned instead of assuming that a well-scoped worker makes
every output well-governed. See [Governing Work in the Era of Agents](https://jasonstanley.substack.com/p/governing-work-in-the-era-of-agents).

Three other public practices sharpen how that contract should be used. Alli Kirkley's
shared vocabulary for autonomy, authority, consequential events, operational context,
and accountability makes scope inspectable before execution, not reconstructed after
it. Ethan Mollick's recommendation to benchmark models on the work an organization
actually performs argues for task-specific evaluation criteria rather than faith in a
general model ranking. Marc Watkins's emphasis on human context and judgment is why the
contract names decisions that remain human-owned. Anne-Laure Le Cunff's tiny-experiment
practice supplies the operating posture for uncertain improvements: try one bounded
action for a bounded period, preserve what was learned, and do not silently promote the
trial into standing authority. These are influences, not evidence that those authors
reviewed or endorsed this system. Sources: [AI Agent Governance](https://allikirkley.substack.com/p/ai-agent-governance-shared-language),
[Making AI Work](https://www.oneusefulthing.org/p/making-ai-work-leadership-lab-and),
[Context Is All You Need](https://marcwatkins.substack.com/p/context-is-all-you-need), and
[How tiny experiments can set you free](https://nesslabs.com/tiny-experiments-tedx-nashville-transcript).

## 7. Limitations

This began and was observed in one office, mine, across concurrent Claude Code sessions
working in one repository environment and operated by the person who designed it.
Evidence so far is
incidents caught and work not redone, counted by hand; instrumentation for measuring
which injected memories actually change behavior is new, and numbers from it will
follow rather than be promised. The instruments themselves are written up in
[memory-measurement.md](memory-measurement.md), so the method can be reviewed and run
elsewhere while the results are still owed. Structured handoffs are known from hospital
shift-change research to help the site that designed them more than adopting sites; I
assume that applies to me. Adversarial settings (a malicious fleet member poisoning
the shared record) are addressed only by the trust ladder's quarantine rank and the
append-only forensic trail, and deserve fuller treatment.

Three specific things I want to be unambiguous about, because they are easy to assume
from the design and none is earned yet:

**Orientation parity is a design objective, not a measured result.** I have not yet run
matched lighter-model and heavier-model trials against the same frozen repository state
and task. The claim here is that the environment can be designed to reduce avoidable
orientation work. Whether different models reach the same verified starting state with
comparable effort remains an evaluation question.

**This is one continuity system, not evidence for cross-vendor orchestration.**
Everything here describes multiple Claude Code sessions, over time, sharing memory for
one repository environment. My current workflow now uses other vendors' agents and a
separate coordination layer, but that later setup does not retroactively become evidence
for the original memory result.

**Nothing here internalizes anything, and that ceiling looks structural.** The whole
design gets a standard in front of every session, in identical words, without fail.
That is the stating half of a shared understanding, and it is more reliable than most
human teams manage, because it never gets skipped on a busy week. It buys nothing past
that. A person repeated at often enough eventually makes a principle their own and
starts applying it to cases nobody wrote down, including telling you when you are the
one getting it wrong. A session complies exactly and ends knowing nothing; the next one
starts from the same cold beginning. Total compliance and zero internalization are
different things, and only the first is on offer here. Plan the rest of the system
accordingly, because compliance covers the cases you already anticipated and nothing
else.

## 8. Try it

Start with one cue, not the whole system. Pick the single moment your agents
most often act on stale state and place one cue there that fires automatically; for me
that was session start. Add the refusal second, because it is the piece with teeth. The
copy-and-adapt artifacts (a session handoff file, a decisions ledger, a settled-facts
store, a bootable rules file, and a fail-closed merge gate) are in this repository,
MIT licensed. If you try the pattern and it breaks somewhere, open an issue and tell
me how: I am one investigator with one data point, and the pattern gets better the
more repositories it runs in.

---

*Mr. Jovan Smith. Feedback, failed replications, and improvements are all welcome as
issues on this repository.*

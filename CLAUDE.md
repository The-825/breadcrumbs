# CLAUDE.md

@AGENTS.md

> Resuming work? Resolve the owning checkout, then read
> [`SESSION_STATE.md`](SESSION_STATE.md) at the repo root FIRST as the candidate
> handoff. Read this file completely, then verify repository identity, branch,
> worktree, source revisions, and current PR state before acting. Refresh the handoff
> fully when the operator says "checkpoint". Durable rulings go in
> [`planning/DECISIONS.md`](planning/DECISIONS.md) the same turn they land. Known issues
> are tracked as GitHub issues on this repo, not in a file.

This file is the behavioral contract for coding agents working in this repo. Read it top
to bottom before touching anything.

It is also a worked example. This repo teaches the rules-file pattern, so it runs on one.
If you are here to copy something, copy [`templates/CLAUDE_TEMPLATE.md`](templates/CLAUDE_TEMPLATE.md)
rather than this file: the template is the general skeleton, and this is one filled-in
instance of it, shaped by what this particular repo ships.

---

## WHAT THIS REPO IS

A public kit of agent-operations machinery: templates, a CI kit, command skills,
checklists, and the pattern docs behind them. Readers arrive with a specific problem,
usually that their agent sessions have no memory across a repo that matters, and leave
with files they can copy.

Cross-repository consumers discover this repo's ownership and transfer boundary in the
versioned `portfolio_contract` inside `kit.json`. That contract routes reusable public
patterns, workflow guides and prompts here. Repository assessment intake goes to
StaleToast, and nothing here is a private or production store.

**Everything here is public and world-readable the moment it lands.** That is the single
most important fact about this repo, and it drives most of the rules below.

Research and repository catalog ownership moved to `The-825/staletoast`.
Breadcrumbs owns workflow guides, reusable prompts and implementation templates.
Its catalog builder consumes `staletoast-consumer.json`; legacy research source
files and validators remain a read-only migration archive. New source intake,
appraisals, rankings and chart freezes must run in the StaleToast checkout.
Read `docs/staletoast-separation.md` before changing that boundary.

**Audience:** working developers and analysts running coding agents against a codebase
they cannot afford to break. Professional, direct, not academic and not dumbed down.

---

## BINDING RULES

Commit-time rules. Every change is judged against them. The integrity floor does not
decay for small fixes or for work done by subagents. If a rule has to break, stop and ask
the maintainer first.

**Integrity floor (never decays)**

1. **No private, production, or personal content, ever.** No schemas, records, reports,
   credentials, operational state, internal planning, or identifying detail about any
   organization or individual. Naming the maintainer's employer and role as credit is fine
   (D-86); its data never is. War stories are welcome and are the most persuasive thing
   here, but tell them as what the artifact IS, never as an account of what was taken out
   to publish it. "The guard missed underscored names" ships. A sentence announcing that
   private detail was stripped does not, because announcing it tells a reader there was
   something private there, which is the disclosure the removal was meant to prevent
   (D-5, enforced by `ci-kit/guards/guard_no_provenance_leak.py`, whose blocked phrasings are the tell).
2. **No plagiarized or unattributed content.** Quotes and data carry their source at the
   point of claim.
3. **No unsourced numbers.** If a figure appears in a doc, it traces to something real in
   this repo or it does not ship.
4. **Confirm before deleting anything** (files, branches, published content). Flag
   irreversible actions before taking them, not after.

**Content quality**

5. **Every artifact stands alone.** A reader landing on one file gets the whole point of
   it without reading four others first. Cross-links add depth; they never carry the
   load.
6. **Say what a piece assumes, and whether it ships.** Every artifact that assumes a
   language, platform, or workflow states that in its own header so a reader can adapt
   or skip without discovering the mismatch halfway through. A doc that describes a
   mechanism also says whether that mechanism ships in this kit: pattern-only is a fine
   answer, silence is not, because a reader defaults to assuming it ships (D-3, D-16).
7. **No "fix it next PR" TODOs.** Fix it in the change, or log it in the issue ledger.

---

## BRANCH / PR CONVENTIONS

- Feature branches are `claude/<feature-slug>`, named after the work
  (`claude/migration-runner-tests`), never after a session or a generated id. Cut the
  branch first thing.
- PR titles carry intent tags: `feat:` / `fix:` / `docs:` / `chore:` / `refactor:` /
  `test:` / `ci:`.
- PR body template: **Summary / Test plan / What's NOT in scope.** The last section is
  what keeps scope honest. The body also needs a `Relied on:` line (form in `AGENTS.md`).
- One concern per PR: a content addition OR repo infrastructure, not both.
- **"Ship it" is the release instruction, tiered by diff.** A PR whose changed
  files are ALL in the safe set (`docs/`, `checklists/`, `README.md`, the decisions
  ledger, `SESSION_STATE.md`; no deletions or renames) merges on green with no label. Other changes require current "ship it" authority, carried through in-scope repairs
  using the ship-it label (historical greenlight stays compatible). Through January 31, 2027
  the label adds itself to a safe, green, Codex-clean PR (D-102), so after your last push,
  comment `@codex review` on the PR. The policy is
  `ci-kit/workflows/greenlight_tiers.py` (the gate runs the base branch's copy). Never
  merge by hand; the gate in `.github/workflows/` does the merging.
- **Verify before you push.** Re-read the full diff, run the cheapest check that covers
  the change, and confirm the diff matches the PR's stated scope. No "push then clean up."

---

## DECISION CAPTURE

**Write a ruling down the same turn it lands.** When a durable call gets made about this
repo (structure, naming, what ships, licensing), record it before moving on to the work
it unblocks. A ruling that lives only in a transcript gets re-litigated by the next
session, every time.

Format, one entry per decision, newest last:

```
## D-<n> · <date> · <topic>
Ruling: <the decision, one or two sentences>
Why: <one line of rationale>
Source: <where it landed>
```

Superseded decisions stay in the ledger with a "Superseded by D-<n>" line added. Never
silently rewrite an entry. After any ledger change run
`python3 scripts/decisions_in_hand.py --write`; CI fails while the list in `AGENTS.md`
is behind. That file is not in the safe set, so a new or retired ruling waits for "ship it",
except during the D-102 trial. The general pattern is
[`docs/decision-capture.md`](docs/decision-capture.md); the template is
[`templates/DECISIONS_TEMPLATE.md`](templates/DECISIONS_TEMPLATE.md).

---

## CONTINUITY CHECK

After changing any artifact, sweep the surfaces that cite it before finishing: the
README, the directory README that indexes it, and any doc that links to it. A renamed
file, a restructured directory, or a reworded claim has to match everywhere it appears.

Fix only the impacted files. Never touch consistent ones. If everything is consistent,
say "no drift" and change nothing. Drift found but out of scope for the current change
goes in the issue ledger, not a silent pass. The full procedure is
[`checklists/continuity-sweep.md`](checklists/continuity-sweep.md).

The portable planning and checkpoint contract lives in
[`templates/CLAUDE_TEMPLATE.md`](templates/CLAUDE_TEMPLATE.md),
[`templates/SESSION_STATE_TEMPLATE.md`](templates/SESSION_STATE_TEMPLATE.md), and
[`templates/commands/checkpoint.md`](templates/commands/checkpoint.md). These are
behavioral templates. They do not prove that a hook, model gate, or external action ran.
Agents working in this repository must follow that plan and checkpoint contract.
The standing model split is Astra 6 or Fable 5.1 for planning and review, and Sol
or independently verified Sonnet 5 for implementation. Verify the selected model
from current host or provider metadata and never silently substitute another model.

---

## RETRO

After a substantial change, ask what should have been known and was re-derived, what
friction repeated, and what a rule should now encode. Land each lesson as exactly one
durable artifact: a decision entry, a rule edit here, or an issue-ledger row. Nothing
stays only in chat. Refinement runs on evidence, never on a schedule; a retro with no
findings changes nothing and says so.

---

## WRITING RULES (binding for everything written here)

Applies to docs, templates, code comments, PR bodies, and commit messages.

- **No em-dashes.** Use commas, periods, or parentheticals.
- Plain, direct English. Lead with the answer, then the context.
- No filler, no motivation, no hype vocabulary, nothing that reads as generated.
- Second person for instructions. The reader is doing the work, not watching someone
  else do it.
- Name the concrete failure a rule prevents before stating the rule. A rule whose cost is
  invisible gets dropped the first time it is inconvenient.
- Walk through complex topics step by step rather than dumping them at once.

---

## SESSION EFFICIENCY

Follow [outcome-focused collaboration](docs/outcome-focused-collaboration.md) when
exploring, acting on a directive, checking in, verifying a result or passing work on.

- Grep to locate, then read the narrow range. Do not read a whole file when 30 lines
  answer the question.
- Reuse a prior read only while its source revision and dependent assumptions are
  unchanged. Re-read the affected range after an edit, branch change, pull, merge,
  generated-file refresh, or conflicting evidence.
- Cap tool output (`| head -30`, `--limit`).
- No "let me check X" preface before a tool call. Run the tool.
- End-of-turn summary: two sentences or fewer. Corrections: one.

---

## REPO MAP

```
README.md          Landing page: the problem, the one-afternoon path, the map
CLAUDE.md          This file
CONTRIBUTING.md    How to send a fix
LICENSE            MIT
kit.json           Machine-readable inventory (paths, assumptions, selftests); CI-verified
llms.txt           The agent-facing map: route by problem
CONTEXT_BUDGET.md  Line budgets for the boot set; guard_context_budget.py parses it
templates/         Copy-and-adapt working files
  commands/        Slash-command definitions
  hooks/           Harness-side hooks
  test-harness/    In-process test harness skeleton
  ledger-tools/    Ledger hygiene tools
  standing-agents/ The standing-agent fleet kit
  memory-desk/     The one-door memory kit: fact index, mem CLI, journal, gardener, push hooks
ci-kit/            The runnable enforcement kit
  guards/          Lint guards plus the fixtures that prove they bite
  migrations/      Migration runner and policy checks, with tests
  workflows/       CI workflow templates around the fail-closed merge gate
skills/            Paste-able rule sets for your own rules file
checklists/        Operational checklists
docs/              Pattern essays: the reasoning behind each artifact
benchmarks/         Public synthetic evaluations; no private or production traces
playbook/          How the pieces fit together; multi-agent operation
```

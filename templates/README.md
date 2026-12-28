# Templates

Copy-paste starting points for the working files an agent-assisted repo needs. To adopt one: copy the file, fill the angle-bracket placeholders, delete what does not apply, and commit it to your repo root or docs directory. Each template's intro explains the failure it prevents, so read that before deciding whether you need it.

| File | What it is |
|---|---|
| [CLAUDE_TEMPLATE.md](CLAUDE_TEMPLATE.md) | Starter rules file for any agent-assisted repo: operating tier, binding rules, PR conventions, known-issues ledger |
| [SESSION_STATE_TEMPLATE.md](SESSION_STATE_TEMPLATE.md) | The living handoff file, refreshed on "checkpoint", so a new session picks up mid-flight |
| [FLAKE_LEDGER_TEMPLATE.md](FLAKE_LEDGER_TEMPLATE.md) | One row per flake sighting, pass-on-retry included; pairs with the deflake command and the retries-green-but-filed CI posture. |
| [DECISIONS_TEMPLATE.md](DECISIONS_TEMPLATE.md) | Append-only decisions ledger: durable rulings captured the turn they land, plus the rebuild variant pairing each day-one decision with the failure it prevents |
| [CONCLUSIONS_TEMPLATE.md](CONCLUSIONS_TEMPLATE.md) | JSONL store of settled facts, keyed by path, read at session start so knowledge survives sessions |
| [PARITY_TEMPLATE.md](PARITY_TEMPLATE.md) | Zero-regression parity inventory for a rebuild or migration, bucketed and checked with evidence |
| [PRODUCT_TEMPLATE.md](PRODUCT_TEMPLATE.md) | One page of product principles an agent can decide with: who it is for, what wins when two good things conflict, and what to ask about first |
| [SECURITY_PRINCIPLES_TEMPLATE.md](SECURITY_PRINCIPLES_TEMPLATE.md) | One page on what you protect, from whom, what is fine without asking, what needs a yes, and which risks you have accepted |
| [SYSTEM_RUBRIC_TEMPLATE.md](SYSTEM_RUBRIC_TEMPLATE.md) | A self-score that is hard to inflate: written rules alone stop at 5, a cap on any area whose strongest criticism is unanswered, and a receipt for every change |
| [SKILL_TRIAL_TEMPLATE.md](SKILL_TRIAL_TEMPLATE.md) | One fair trial of a skill against no skill: same model, same tasks, a bar written before the first run, a blind judge, and "not shown" as an honest answer. Template only |
| [ADR_TEMPLATE.md](ADR_TEMPLATE.md) | One-page architecture decision records, framed for data platforms, with a filled example |
| [BLUEPRINT_TEMPLATE.md](BLUEPRINT_TEMPLATE.md) | Phased build order for a disciplined rebuild: floor before features, exit criteria per phase, every old retrofit converted to a day-one rule |
| [AGENT_PREAMBLE_TEMPLATE.md](AGENT_PREAMBLE_TEMPLATE.md) | Numbered binding blocks that every skill, command, and spawned-agent prompt references instead of restating, so rule wording never forks |
| [INCIDENT_TEMPLATE.md](INCIDENT_TEMPLATE.md) | Incident postmortem format whose load-bearing section is misdiagnosis lessons: where the diagnosis went wrong and what check would have caught it sooner |
| [HANDOFF_PACKET_TEMPLATE.md](HANDOFF_PACKET_TEMPLATE.md) | One handoff packet shape for work passing between agents or people: topic, settled decisions, dated sources, freshness, next action, and a status ladder that never skips from delivered to done |
| [GOAL_RECORD_TEMPLATE.md](GOAL_RECORD_TEMPLATE.md) | One record per goal that every session adds to: holds that expire, a `Checked:` line behind every "done", what was ruled out, and what someone had to say twice. A young pattern |
| [STOP_SWITCH_TEMPLATE.md](STOP_SWITCH_TEMPLATE.md) | One page every agent reads before it acts: anyone can stop the work, only the owner restarts it, and a switch that cannot be read means stopped. Pattern only |
| [DESCRIPTION_CARD_TEMPLATE.md](DESCRIPTION_CARD_TEMPLATE.md) | One card per reported count: purpose, period, owner, source of record, optional source revision and last refresh, counting rule, a prior period only when it reports a comparison, keywords, and where to verify it (saved query, checked result, rerun check), with a filled fictional example |
| [MECHANICAL_FACTS_TEMPLATE.md](MECHANICAL_FACTS_TEMPLATE.md) | One regenerated home for rot-prone counts, so prose points at the numbers instead of restating figures that drift |
| [AUTHORITY_LEDGER_TEMPLATE.md](AUTHORITY_LEDGER_TEMPLATE.md) | Append-only JSONL record of standing permission grants, the permissions sibling of the conclusions store; pairs with [authority_ledger.jsonl](authority_ledger.jsonl), the ready-to-copy starter |
| [ENFORCEMENT_MANIFEST_TEMPLATE.json](ENFORCEMENT_MANIFEST_TEMPLATE.json) | One JSON object per floor rule, bound to its honest enforcement point, with the non-delegable flag; the contract is explained in [docs/enforcement-manifest.md](../docs/enforcement-manifest.md) |
| [COOPERATIVE_INTELLIGENCE_EVALUATION_TEMPLATE.md](COOPERATIVE_INTELLIGENCE_EVALUATION_TEMPLATE.md) | Collaborative intelligence evaluation record. Bounded record for human-AI work: separate orientation, handoff, correction, ownership, recovery, and best-baseline comparison before claiming collaboration improved. |
| [breadcrumb-score/](breadcrumb-score/README.md) | Evidence-scoped readiness scoring for agents and repositories: unknown stays unscored, cited dimensions produce coverage and a deterministic result, and public-ready output requires owner review. |
| [a2a-score-export/](a2a-score-export/README.md) | Non-required A2A Agent Card extension linking a public card to an unexpired, publication-approved Breadcrumb Score assessment. |
| [commands/](commands/README.md) | Copy-paste slash-command definitions for Claude Code, each a markdown file with frontmatter; its README carries the install steps and the full table |
| [test-harness/](test-harness/README.md) | In-process test harness skeleton: boot the real app, fake only the edges, prove route behavior on every PR in seconds |
| [ledger-tools/](ledger-tools/README.md) | Tools that keep a long-lived conclusions ledger trustworthy: provenance tiers, a staleness auditor, the capture nudge, union-merge hygiene |
| [standing-agents/](standing-agents/README.md) | The fleet-of-one kit: specialist registry, boot packs, summon protocol, desk lifecycle, task bus, wake routing, skills registry |
| [hooks/](hooks/README.md) | Harness-side hooks: the window-aware batch-cadence stop hook plus the pre/post-compaction pair |
| [output-styles/](output-styles/README.md) | Installable Claude Code output styles. First one: K.I.S.S., plain-language replies for readers who do not write code, with the next step up top. |
| [drive-atlas/](drive-atlas/README.md) | Shared memory for any AI assistant, kept in Google Drive: one Home page, a map for the whole and one for each project, an Atlas of which source answers which question, shared notes, a facts record, an agent log, and an offline checker. No Drive connection ships. |
| [memory-desk/](memory-desk/README.md) | The one-door memory kit: a flat fact index queried by a tiny CLI (exact match first, misses print the next command), a raw-capture journal, a weekly gardener contract, and hooks that push rows at session start, prompt time, and first edit |
| [concept-lineage/](concept-lineage/README.md) | Read-only concept lineage validator and renderer: where an idea came from, which consumers decided what, and the receipts behind each decision. Labels describe supplied evidence and grant no authority. |
| [intake-follow-up/](intake-follow-up/README.md) | Local synthetic browser prototype of an intake and follow-up workflow, with Node checks. Invented records only; nothing is connected, sent, or persisted. |
| [workflow-worksheets/](workflow-worksheets/README.md) | Copy-and-adapt worksheets for estimating workflow capacity, requesting a bounded change, and handing routine maintenance between owners, plus fillable copies of the twelve worksheets from *From Archivist to Architect* |
| [money-toolkit/](money-toolkit/README.md) | Free budget workbooks for renters, households, first jobs, teenagers and parents on a fixed income. Calculators for rent, cars, college, loans, savings, 529 plans, retirement and homes, and a prompt to build your own. For any household, no agents or code |

The templates reference each other (the rules file points at the state file, the ledger, and the conclusions store). They work fine alone, but they were designed as a set.

CONCLUSIONS_TEMPLATE.md pairs with [conclusions.jsonl](conclusions.jsonl), a ready-to-copy starter store, and the same-turn capture practice behind the ledger and the store is written up in [docs/decision-capture.md](../docs/decision-capture.md).

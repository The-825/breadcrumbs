# breadcrumbs

![breadcrumbs: memory and guardrails for coding agents](assets/banner.svg)

**Continue the project without repeating the brief.** [Try the portal example](https://the-825.github.io/breadcrumbs/#portal-example). Give two sessions different jobs on the same feature, change direction once, and see what a fresh session picks up.

**Use it now:**

1. Copy the [five starting files](#steal-this-start-in-one-afternoon): a handoff, a decisions ledger,
   a settled-facts store, a rules file and a merge gate. About an afternoon.
2. Or [build your first handoff in the browser](https://the-825.github.io/breadcrumbs/start.html)
   with the free templates, then check whether a fresh session can find its next step.

**New to GitHub?** [Start here](docs/new-to-github.md): what this page is, how to copy one file,
and how to take the whole folder with no account.

**Find a workflow or prompt:** [Breadcrumbs](https://the-825.github.io/breadcrumbs/workflows.html) is the practical field guide.
[StaleToast](https://the-825.github.io/staletoast/) separately owns research, repository
appraisal and Hot100 charts. [Migration and ownership](docs/staletoast-separation.md)
explain the pinned export and compatibility routes.

**Check your own repo:** [scan a public GitHub repo for free](https://trust.the825.co/scan?src=from-breadcrumbs), with no
sign-in, to see which protections it is missing.

*One person's working answer to a specific problem: how do I get the most out of AI
coding models without re-explaining everything at the start of every session? Not a
framework launch. A pattern I built for my own work that I think you can
steal in an afternoon. I'm sharing it because the parts that worked surprised me and
the part that failed surprised me more.*

I built it by studying the top-ranked repos and research and keeping what held up, while
running agent sessions against a production system at UCR, where I develop and run data
systems for the University Honors Program.

## Any agent, one shared memory

Every AI vendor keeps its own memory, so you end up carrying the story from one assistant to the next. Put the shared memory in a place you own that they can all open. Here that is Google Drive, because most chat assistants can already connect to it. GitHub keeps the code.

Use Claude, ChatGPT, Grok or Gemini in its own app. Each one starts from the same Home page, reads the same sources, and picks up where the last one stopped. An app that can read your Drive but not write to it hands you its log row to paste.

```mermaid
flowchart LR
    Chat["Any assistant, in its own app"] --> H["Home<br/>purpose, priorities"]
    subgraph D["Google Drive"]
        H --> A["Atlas<br/>every project, and which source answers which question"]
        A --> L["Project map<br/>plan, shared notes, files"]
        A --> F["Facts record"]
        A --> G["Agent log<br/>who did what, who is next"]
    end
    Chat -- "one row when it stops" --> G
    A -- "copy" --> R["GitHub: code"]
    R -- "pull request link" --> G
```

| Start here | What you get |
|---|---|
| [Map your AI system](https://the-825.github.io/breadcrumbs/map.html) | One request drawn from your ask to the finished result, with a list and a prompt for mapping your own setup |
| [Drive at the center](docs/drive-at-the-center.md) | The six paths agents take to find, record and hand over work, and how each product connects |
| [Drive Atlas starter](templates/drive-atlas/README.md) | A Home page, [maps from the whole world down to one project](templates/drive-atlas/MAP_TEMPLATES.md), shared notes, a facts record and an agent log to copy, plus a checker that finds stale entries and tells an agent where to look |
| [The working models](docs/working-models.md) | Twelve rules for what agents do inside it: decision, judgment, risk, trust, learning and more, each with an everyday example |

The checker ships and runs offline. Connecting an agent to your Drive happens in that agent's own settings, and copying the Atlas into a repo is a step you do by hand or schedule yourself.

## Six practices worth copying

New to the kit? Start with the [five files](#steal-this-start-in-one-afternoon). These are what to add next, by the problem you have. Each one stands alone.

| When this keeps happening | Do this | Start here | What ships |
|---|---|---|---|
| "Done" turns out not to be done | Run the change, try to break it, report what ran | [`/verify-change`](templates/commands/verify-change.md) | A command to copy |
| The author's review misses the author's mistake | Have a different model family review the exact commit | [Second-family review](docs/second-family-review.md) | A pre-push review receipt (honor system); the family check is a pattern |
| The next session starts from a stale handoff | Pass work on in one dated packet that names what to re-check | [Handoff packet](templates/HANDOFF_PACKET_TEMPLATE.md) | A template, and a separate [checkpoint tool](templates/ledger-tools/shared_work_checkpoint.py) that rejects a stale plan revision |
| Agents guess what matters, or refuse harmless steps | Write one page on the product and one on what you protect | [Product](templates/PRODUCT_TEMPLATE.md) and [security](templates/SECURITY_PRINCIPLES_TEMPLATE.md) principles | Two templates |
| Chores wait for someone to remember them | Give a scheduled agent a closed list of files it may change | [Unattended agent contract](playbook/unattended-agent-contract.md) | A contract and a [prompt template](templates/standing-agents/routine-prompt.template.md); you supply the scheduler and wire its guard |
| You cannot tell whether your setup is improving | Score it, and cap any area with an unanswered criticism | [System rubric](templates/SYSTEM_RUBRIC_TEMPLATE.md) | A template |

## Why a bigger memory is not the fix

Agents used to forget everything between sessions, and the answer has mostly been bigger
recall: vector stores, knowledge graphs, retrieval layers, and now assistants that quietly
summarize your past conversations for you. Those answer "what should the agent
remember?" My problem was different. I run many agent sessions a week against one
production system, and what kept breaking was not recall. It was that one session would
claim something was done when it wasn't, or redo work a yesterday-session already did,
or act on a fact that had changed underneath it. And every fresh session opened with me
re-framing, re-contextualizing, re-explaining, paying the same tax again before any real
work happened.

I did not need a smarter archive. I needed the repo itself to tell every session what it
needs at the moment it needs it, so a cheap model on its first visit finds the right
file, rule and threshold about as fast as an expensive model on its hundredth. The goal
is not to make any one session remember more. It is to put competence in the
structure: no session needs the whole picture, it only needs the one relevant note at
the moment it acts. That is the actual design target here: not a bigger memory, but a
structure that hands over just enough, when it is needed, so the work does not depend on
what any one session managed to remember.

## The cues, at the moments they fire

My setup is ordinary on purpose: a git repo, some shell hooks, plain text and JSONL
files. No memory vendor, no new database. The cues live at the moments where agent
behavior already happens:

- **At the door (session start).** Every session boots with a small injected packet:
  the handful of facts that must never be wrong (frozen and test-pinned, so a missing
  line fails a build), the open obligations nobody has finished, and what changed since
  this session last acted. The agent does not go looking. The environment says it at
  the door.
- **At the claim (finishing work).** A session cannot just say "done." It records what
  it finished, and the record is refused if obligations still dangle: an unshipped
  follow-up, a "part 2 of 3" left hanging. It can park work with the leftovers named,
  or formally defer an item with a deadline. What it cannot do is quietly drop the
  leftover.
- **At the boast (claiming certainty).** An agent never marks its own claim "verified."
  Verified requires evidence plus a distinct tool or human verifier; agent authority
  and self-verification are refused. Everything else is stamped "asserted," and every
  future reader sees "re-verify before acting." Most memory systems let models grade their own homework.
  Mine are not allowed to.
- **At the handoff.** When one session hands work to the next, the handoff is a written
  brief plus a replay guard: read what your predecessor actually did before you redo
  it. Decisions get written down the same turn they land, because a ruling that lives
  only in a transcript gets re-litigated by the next session, every time.
- **Underneath everything.** Nothing is edited in place. A wrong entry is superseded by
  a newer one that names what it kills, and a rejected value is tombstoned so it cannot
  be quietly re-asserted; the tombstone can name the value to use instead, so hitting it
  is a redirect rather than a dead end. The record of being wrong survives, and a
  standing check asserts the dead value never wins retrieval again.

Total cost: a few scripts, git, and discipline encoded as refusals rather than
reminders.

## The token angle

I am a heavy user paying for my own usage, so this is also an economics project. Good
cue placement is what lets a smaller, cheaper model navigate the repo as surely as the
expensive one, and what stops the expensive one from burning its budget re-reading the
repo to find out where things are.

There is a second goal folded into that one: I want every model, from the lightest
tier on low effort to the heaviest on max, spending its budget doing and using its
tools, not thinking its way to information it could have been handed. Different
tiers will produce different work, and that is expected. What should NOT differ is
how fast any of them gets to the right file, the right threshold, the right
predicate. Good cues equalize the route to the answer; the model's horsepower then goes
to the actual job. When I probe this with planted-trap questions, the light tier
answers the traps the system carries as well as the heavy one does, and the misses
that remain are routing misses, which is exactly where another cue goes. The boot packet is budgeted in bytes because injection is a tax
every session pays. And instead of letting one long session silt up, I clear early
and often: checkpoint the handoff file, wipe the context, boot clean off the cues. A
clean sheet plus good breadcrumbs beats a full context window that is mostly
archaeology.

The public [orientation benchmark](benchmarks/orientation/README.md) turns that claim
into a bounded test. It compares an unstructured history with a Breadcrumbs cue packet
across model tiers, while reporting accuracy, token use, and latency separately. The
fixtures are synthetic, and live inference requires a separate execution-time cost
confirmation.

A second, smaller [outcome-evidence experiment](benchmarks/outcome-evidence/README.md)
checks twelve invented records so that a claim of success stays `unknown` unless a
separately supplied typed observation backs it. It is synthetic and experimental, not
observer authentication or production enforcement.

## Two of my own sessions, colliding

The forgetting that actually costs money is not a session forgetting me. It is my
sessions not knowing about each other.

I run several agent sessions at once. One finishes a piece of work and commits it to a
branch. Another session, started an hour earlier or on a different surface, has no idea
that branch exists. It picks up the same task from the same to-do list, reasons its way
through the same problem, and burns a real token budget rebuilding something that is
already sitting in an unmerged commit. The worst version is when it discovers the
duplicate only near the end, because the discovery costs almost as much as the work.
And it is not only my sessions: main shifts underneath them too. A scheduled bot
commits directly to main by design, a merge lands from another lane, and a session
reasoning from an hours-old picture of the repo builds on ground that has already
moved.

No amount of model intelligence fixes this, because nothing was wrong with the
reasoning. Each session acted correctly on the world it could see. The failure is that
the world it could see was stale, and the fix is environmental, not cognitive: a
preflight that checks the remote for sibling branches and in-flight work touching the
same files before a session starts building; a handoff file that says what is already
in motion, so picking up a task starts with "read what your predecessors did," not with
a blank slate; and a boot packet that leads with what changed since this session last
acted. The pattern's test for all three is blunt: could a second session, started cold
right now, avoid redoing or colliding with the first one? If not, a cue is missing.

## The day it caught itself

Here is the part that made me want to publish, told plainly because it is more
convincing than any benchmark.

I wrote down that I had done something. I had not done it. And because my own written
record was wrong, every session had been quietly starting with less than half the
memory it should have had, for days, while nothing complained.

The specifics: there is a limit on how much of my notes get loaded into a session at
startup, and a separate check that enforces that limit. I raised the limit so sessions
could carry more, and I wrote in my permanent record that I had raised the enforcing
check to match. I had not. The check stayed at the old, smaller number, so every session
started loading its memory, hit the old limit, and got cut off partway through. Nothing
broke loudly. Sessions just started knowing less than they were supposed to.

What caught it, weeks later, was a pass that reads every claim in my written record and
checks it against what the code actually does. It found the entry, compared it, and
reported it false. The entry had even named the wrong file. That morning's own startup
was the evidence.

The fix took an hour, and the false entry was corrected on the record rather than
deleted, so the mistake is still visible next to its correction.

Here is why I keep telling this one. It was not a bug in code. It was a lie in the
paperwork, which is harder, because a wrong note does not look wrong. Nothing normally
checks documentation against reality, which is why bad documentation survives in
organizations for years. A system that can hold a false belief about itself, catch it,
and correct the record without hiding the evidence is worth more to me than one that
promises never to be wrong.

## Steal this: start in one afternoon

Everything in this repo is a starting piece for the pattern above. Runnable artifacts
say what they ship and include checks where this kit can prove them; pattern-only essays
say so in their own headers. What you get here is the mechanism, stated generally enough
to drop into whatever you work on. Nothing here depends *by design* on
which model you use; a fleet member is anything that can read a file at start and append
a line at the end. Codex already reads, reviews and opens pull requests against this system
under the same merge gate, which works and is useful. The evidence for the memory
pattern itself still comes from Claude Code sessions, and the white paper is explicit
about which half is proven. Do these in order and stop when you have had enough for the day:

1. **A handoff file.** Copy [`templates/SESSION_STATE_TEMPLATE.md`](templates/SESSION_STATE_TEMPLATE.md)
   to your repo root. Only what is in flight: branch, open PR, half-done edits, next
   steps. Refresh it on a trigger word you say out loud, not on "keep it updated,"
   which means never.
2. **A decisions ledger.** Copy [`templates/DECISIONS_TEMPLATE.md`](templates/DECISIONS_TEMPLATE.md).
   Numbered entries, newest last, written the same turn the call lands.
3. **A settled-facts store.** Copy [`templates/CONCLUSIONS_TEMPLATE.md`](templates/CONCLUSIONS_TEMPLATE.md).
   One fact per line, read at session start, so nothing already known gets re-derived.
4. **A rules file.** Copy [`templates/CLAUDE_TEMPLATE.md`](templates/CLAUDE_TEMPLATE.md)
   and delete what does not apply. This is the file every session boots from, so it is the
   first thing every session reads.
5. **A merge gate with teeth.** [`ci-kit/workflows/`](ci-kit/workflows/) ships a
   fail-closed automerge: merges happen only when every required check is green on the
   exact head commit, and only with an approval label, applied by you or, for low-risk
   PRs, by the optional auto-greenlight companion. Read
   [`AUTOMERGE_GOTCHAS.md`](ci-kit/workflows/AUTOMERGE_GOTCHAS.md) first; the naive
   version has eighteen non-obvious ways to fail.

## What is in here

| Directory | What it gives you |
|---|---|
| [`templates/`](templates/) | Copy-and-adapt working files: rules file, session handoff, decision and authority ledgers, incident and ADR templates, slash commands, hooks, a test-harness skeleton, the memory desk, the [Drive Atlas starter](templates/drive-atlas/README.md), and [workflow worksheets](templates/workflow-worksheets/README.md) for task outcomes and validation, capacity, small changes, and maintenance handoffs. Also here, for any household and separate from the agent kit: the free [money toolkit](templates/money-toolkit/README.md), with workbooks and AI prompts for budgets, rent, cars, college, loans, savings and retirement |
| [`ci-kit/`](ci-kit/) | The runnable part: lint guards that ship with fixtures proving they bite, a migration runner with policy checks, a preflight that catches branch collisions before you push, and the fail-closed merge gate |
| [`skills/`](skills/) | Paste-able rule sets for your own rules file |
| [`checklists/`](checklists/) | Two-minute operational checklists |
| [`docs/`](docs/) | The reasoning behind each piece, including [collaborative intelligence](docs/cooperative-intelligence.md) and [`floating-memory.md`](docs/floating-memory.md), the fuller memory architecture the cues above grew into. The research ledgers and repository catalog now live in [StaleToast](https://github.com/The-825/staletoast); the copies under `docs/` are a read-only archive ([why](docs/staletoast-separation.md)) |
| [`playbook/`](playbook/) | How the pieces fit together, and patterns for running more than one agent at a time |
| [`kit.json`](kit.json) | Machine-readable inventory: problem-to-artifact routing, per-artifact assumptions, and selftest commands, so you or your agent can adopt programmatically. CI verifies every path in it resolves and that every shipped template, tool, and benchmark has a row |
| [`llms.txt`](llms.txt) | The same map for an agent reading this repo: route by problem, one line per artifact |

## What I have not proven

Honesty section. This runs in one office, mine, at one scale, a few hundred agent
sessions a month. My evidence is incidents caught and work not redone, counted by hand;
the instrumentation that will give me real usage numbers is new, and I would rather say
"counted by hand" than dress it up. Structured handoffs help the site that designed
them more than anyone else; that finding comes from hospital shift-change research and
I assume it applies to me too. If you try this pattern and it fails somewhere, that is
exactly the report I want.

## Try it

Start with one cue, not the whole system: pick the single moment your agents most
often act on stale state, and place one cue there that fires automatically. For me that
was session start. Add the refusal second; it is the piece with teeth. Then open an
issue here and tell me what happened, what worked, what broke, what you changed. I am
one investigator with one data point, and the pattern gets better the more repos it
runs in.

Want to send a fix rather than a report? [CONTRIBUTING.md](CONTRIBUTING.md) is short.

Curious what your own repo looks like from an agent's side before you change anything?
[`templates/ledger-tools/retrieval_exam.py`](templates/ledger-tools/retrieval_exam.py)
has a survey mode that needs nothing installed and no adoption first. From a clone of
this repo:

```
python3 templates/ledger-tools/retrieval_exam.py --survey --root /path/to/your/repo
```

It reports what your sessions are handed automatically, what they pay for it, and which
of your documents nothing links to, so a session never opens them on its own. Run it
here first if you want to see the shape of the output; this repo's own run is in
[docs/memory-measurement.md](docs/memory-measurement.md).

Everything is MIT licensed. See [LICENSE](LICENSE). Take it, adapt it, ship it.

## Also from The 825

The repo stands on its own. These are the other things I build:

- [Trust Plane](https://trust.the825.co/): keeps work moving between AI agents, so the goal,
  the finished work and the next step travel with each handoff.
- [Data Kits](https://the825.co/services/public-data/): public data packaged for people and
  their agents, with free sample files you can inspect before buying.
- [*From Archivist to Architect*](https://the825.co/archivist-to-architect/): the book behind
  this repo, on the path from maintaining records to designing the system beneath them.

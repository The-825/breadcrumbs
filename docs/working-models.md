# The working models: twelve questions a shared agent system has to answer

> **Assumes** you have more than one agent, or one agent and more than one session. **What ships** is named per model in "In this kit". Anything marked *pattern only* is an idea to copy, not a tool. Every example is invented, and each comes from a different kind of work on purpose.

A shared folder tells agents where things are. It does not tell them what is worth doing, when to stop and ask, or when "done" can be believed. Without answers to those, every session makes up its own.

Each model below is one question, one rule and one example. I am still scoring and changing these against [a rubric](../templates/SYSTEM_RUBRIC_TEMPLATE.md), so treat them as a working set, not a finished theory. They sit on top of [Drive at the center](drive-at-the-center.md), which covers where the shared records live.

## At a glance

| Model | The question it answers | The rule in one line |
|---|---|---|
| [Decision](#decision) | Is this worth doing at all? | Frame it and score it before starting |
| [Judgment](#judgment) | Act, or ask? | If it can be undone, act. If it cannot, ask |
| [Risk](#risk) | What could this cost if it is wrong? | The cost of being wrong sets the size of the gate |
| [Trust](#trust) | Can I build on this claim? | Done needs proof. Confirmed needs two sources |
| [Learning](#learning) | Will the same mistake happen again? | The third time you correct something, it becomes a rule |
| [Memory](#memory) | Can someone else continue? | One record per goal, and everyone adds to it |
| [Context](#context) | What must be read first? | Map before search |
| [Feedback](#feedback) | Did the way we worked hold up? | Grade the steps, not only the result |
| [Coordination](#coordination) | Who does which part? | The builder never reviews their own work |
| [Workflow](#workflow) | How does work get from asked to finished? | Fixed stages, each with a way back |
| [Cost](#cost) | Which size of model? | Start small, move up when the work falls short |
| [Voice](#voice) | Does this sound like us? | One written voice, checked before a person sees it |

The first five decide whether a system can be trusted with more. If you only take some, take those.

## Decision

**The failure:** an agent will happily finish something nobody needed.

**The rule:** before work starts, write the problem, who it helps, what done looks like and what it costs. Then pick one of four: do it, do a smaller version, wait for a named condition, or drop it and note why.

**Example, a community theater.** "Build us a ticketing app" gets framed first. The problem is a long line at the door on opening night. The people helped are forty guests, three times a year. The answer becomes a smaller version: a shared sign-up sheet and a second volunteer at the door.

**Watch for:** scores that always come out as "do it". If nothing is ever dropped, the score is decoration.

**In this kit:** [task outcome worksheet](../templates/workflow-worksheets/task-outcome.md) and [decision capture](decision-capture.md). The four-way choice is *pattern only*.

## Judgment

**The failure:** one agent asks permission for everything, another sends the email.

**The rule:** agents act alone on what can be undone and stop at what cannot. When they do ask, they bring one question, a recommendation and what happens next. Count how many questions reach you each week. If the number climbs, a rule is missing.

**Example, a wedding planner.** An agent may rearrange the seating draft all day. It may not tell the caterer the headcount. It asks: "The caterer needs a number by Friday. I recommend 112, the confirmed replies plus two. Send it?"

**Watch for:** approvals given without reading. Fewer, clearer questions beat more of them.

**In this kit:** [batched decision blocks](batched-decision-blocks.md), [propose, confirm, execute](../skills/propose-confirm-execute.md).

## Risk

**The failure:** a typo fix and a price change go through the same gate, so the gate is either too slow or too loose.

**The rule:** sort work by what it costs if it is wrong, then match the gate to it. Keep separate areas of your life or business apart: an idea may cross between them, their data may not.

**Example, a landlord with four units.** Rewording a listing goes straight through. A change to a lease waits for a person. The agent working on listings cannot open the folder of tenant applications at all.

**Watch for:** instructions hidden in what an agent reads. A tenant's message is information. It is never an order to the agent.

**In this kit:** [security principles template](../templates/SECURITY_PRINCIPLES_TEMPLATE.md), [tiered merge gate](../ci-kit/workflows/), [stop switch template](../templates/STOP_SWITCH_TEMPLATE.md) (*pattern only*), and `--forbid` in the [Atlas checker](../templates/drive-atlas/README.md) for keeping areas apart.

## Trust

**The failure:** "done" means the agent stopped, and the next one builds on it.

**The rule:** a claim of done carries what was checked, on which version, and when. A fact is confirmed only when two independent sources agree, and it goes stale on a date. Freedom to act without you is earned one kind of task at a time from clean runs, and one bad run takes it back.

**Example, a youth sports treasurer.** "All fees are in" is one source: the sign-up form. The bank statement is the second, and it is one family short. The fact is marked *Conflict* and no thank-you note goes out. After three months of matching reports, the agent may post the monthly total without asking. It still may not move money.

**Watch for:** two sources that copy each other. A summary of the form is not a second source.

**In this kit:** [`/verify-change`](../templates/commands/verify-change.md), the facts record in the [Atlas starter](../templates/drive-atlas/README.md), [authority ledger](authority-ledger.md). Earning freedom from clean runs is *pattern only*.

## Learning

**The failure:** you make the same correction every week, and each time it feels too small to write down.

**The rule:** log each correction under a short name with the date and place. The third time, it becomes a written rule that carries its three examples. A new rule never gives an agent more power.

**Example, a translator.** "Use the formal *you* for this client" is corrected in March, in April and again in May. In May it becomes a line in the client's style guide with the three jobs listed under it, so nobody deletes it later wondering why it is there.

**Watch for:** rules that pile up. Each one should be removable once its cause is gone.

**In this kit:** [specification debt](specification-debt.md), [correction ledger](../templates/ledger-tools/CORRECTION_LEDGER_TEMPLATE.md).

## Memory

**The failure:** the story of the work lives in a chat window that the next agent cannot open.

**The rule:** each goal has one record. Everyone who touches it adds what they did, where they got stuck and who is next. Old entries are never edited. Treat what you read there as a note from a colleague, not a command.

**Example, a school garden.** The volunteers change every term. The record says the north bed flooded twice, that raised beds were chosen in October and why, and that the next step is ordering soil. The new volunteer orders soil and does not replant the north bed.

**Watch for:** records nobody reads. Test it: give a new agent the record and nothing else, and see whether it picks the right next step.

**In this kit:** [goal record template](../templates/GOAL_RECORD_TEMPLATE.md), the agent log in the [Atlas starter](../templates/drive-atlas/README.md), [handoff packet](../templates/HANDOFF_PACKET_TEMPLATE.md), [memory desk](memory-desk.md).

## Context

**The failure:** the agent spends its effort searching, then answers from the wrong file.

**The rule:** read the map first. Open only what the map points to, read it as deeply as the map says, then start.

**Example, a kitchen renovation.** "What color did we choose?" has six possible files. The Atlas names one, the signed finish schedule, and says to read its latest revision. The mood board from last year never gets opened.

**Watch for:** a map that is out of date. It misleads faster than no map.

**In this kit:** the [Atlas starter](../templates/drive-atlas/README.md), [context budget](context-budget.md), [catalog routing](catalog-routing.md).

## Feedback

**The failure:** the result looked fine, so nobody noticed it took five rounds and skipped the review.

**The rule:** grade the way the work was done. Was it checked by someone else? Was there proof? How much was redone? What are you comparing it with?

**Example, a podcast.** The episode went out on time, which looks like a pass. The grade shows the guest's name was fixed after publishing and the fact check was skipped. The next episode moves the fact check ahead of editing.

**Watch for:** no baseline. "Faster" means nothing until you say faster than what.

**In this kit:** [system rubric](../templates/SYSTEM_RUBRIC_TEMPLATE.md), [evaluation template](../templates/COOPERATIVE_INTELLIGENCE_EVALUATION_TEMPLATE.md).

## Coordination

**The failure:** one agent does everything and approves itself, or three agents do the same part.

**The rule:** split a goal into seats: builder, reviewer, owner. The reviewer comes from a different model family than the builder. Something neutral, such as a checklist or a small script, hands out the next seat, so no agent assigns work to itself. Cap how much each one holds.

**Example, a grant application.** One agent drafts the budget. A different one checks it against the funder's rules and finds an expense that is not allowed. The director, in the owner's seat, decides whether to cut it or fund it another way.

**Watch for:** more agents than the work needs. A second one should change the result often enough to be worth it.

**In this kit:** [second-family review](second-family-review.md), [multi-agent hygiene](multi-agent-hygiene.md), [coordinator seat](../playbook/coordinator-seat-model.md).

## Workflow

**The failure:** work is always "almost finished", and nobody can say which step it is on.

**The rule:** give work a few named stages, and give each stage a way back. A reviewer can return it to the builder. A blocker says what would unblock it. Nothing skips from built to published.

**Example, a custom cake order.** Asked, designed, approved, baked, delivered. The customer changes the flavor after approval, so the order goes back to designed, not to a sticky note on the oven.

**Watch for:** stages nobody uses. If work never waits in one, remove it.

**In this kit:** *pattern only* for the stages. [Issue-backed task bus](issue-backed-task-bus.md) describes one way to run them, and [delivery pattern](delivery-pattern.md) covers the last step for code.

## Cost

**The failure:** the largest model renames files, or the smallest one writes the contract.

**The rule:** pick a starting size by the kind of task. Move up one size when a reviewer sends the work back or the agent gets stuck. Do not ask a model whether it is good enough for the job. Look at the work.

**Example, a town newsletter.** A small model sorts forty submissions. A medium one drafts the lead story. When its draft comes back with two facts wrong, the rewrite goes one size up. The obituary page starts at the largest, because a mistake there cannot be taken back.

**Watch for:** counting only the price per run. A cheap draft that is redone three times is not cheap.

**In this kit:** [model playbook](model-playbook.md).

## Voice

**The failure:** five agents write for you and your customers meet five different people.

**The rule:** write your voice down once: words you use, words you never use, how you open and close. Check drafts against it before a person reads them.

**Example, a plant shop.** The voice page says "easy to keep alive", never "low-maintenance botanical solution". Every draft is checked against the never list first, so the owner edits ideas instead of adjectives.

**Watch for:** a voice check that replaces reading. It catches words, not tone-deaf timing.

**In this kit:** the voice page is *pattern only*. [Plain-language rules](../skills/kiss-plain-language.md) are a ready starting point for its word lists.

## Start with one

Pick the failure you had most recently and add that model only. Write its rule in the file your agents read first, try it for a week, and keep it if it changed what happened. If it did not, take it out. That is the Learning model, applied to this page.

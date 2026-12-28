# Skill trial template

Assumes: Markdown, filled by hand. You can run the same model twice on the same task, once with a skill loaded and once without, and someone other than the skill's author can judge the results. Template only, no runner or judge ships with it. The filled example is fictional.

A skill feels useful to the person who wrote it. That feeling is the only evidence most skill libraries have. The skill gets added, the library grows, every session pays to load it, and nobody ever checks whether the work came out better than it would have with no skill at all. A skill that does nothing still costs context, and one that makes things worse looks exactly like one that helps until you compare.

This template is one small, fair comparison: same model, same tasks, with the skill and without it, judged by someone who cannot tell which is which. It answers one question, "does this skill change the result on these tasks?", and it has three possible answers: shown, not shown, or worse.

"Not shown" is a real answer and the most common one for a small trial. It does not mean the skill is useless. It means this trial did not show a difference, so the claim stays unmade.

This is not the place to check whether a skill gets used at all. That is a different failure, covered in [the skill nobody remembers to call](../docs/skill-invocation-gap.md).

## Five rules that keep it fair

1. **Write the bar before the first run.** Decide how many clear wins count as "shown" and write it in the record. A bar chosen after you see results always lands just below what you got.
2. **Change one thing.** Same model, same settings, same task wording, same files and tools. The only difference between the two arms is whether the skill is loaded. If the model or the task changed too, you tested that instead.
3. **The judge is blind.** Strip anything that reveals the arm, label the two results A and B in an order set by a coin flip per task, and keep the key away from the judge until every verdict is in. The skill's author does not judge.
4. **Ties are ties.** The judge may say "no clear difference", and should, often. A forced pick turns noise into wins.
5. **Tasks come from real work.** Use tasks you actually did or will do, picked before the trial, not ones written to show the skill off. Keep any task the skill was written from out of the set, or mark it and count it separately.

## Sizing the first run

Start small: one skill, a handful of tasks, one run per arm. That is enough to catch a skill that clearly helps or clearly hurts, and it costs little. It is not enough to detect a small effect, and the record should say so.

Set the bar to fit the size. With a handful of tasks, ask for clear wins on most of them and no clear loss. If you want a tighter claim than "most of a handful", run more tasks, and repeat each one, because the same model gives different results on the same task from run to run.

## The record

```markdown
# Skill trial: <skill name>

**Skill version:** <commit id or date of the skill file>
**Model and settings:** <exact model id, and anything you set: effort, temperature, tools>
**Run by:** <who ran both arms> **Judged by:** <who judged, and that they did not write the skill>
**Date:** <date>

## What the skill claims

<One sentence a user would recognize: "With this skill, <kind of task> comes out <better in this way>.">

## The bar, written before the first run

- Shown: clear wins for the skill on at least <n> of <total> tasks, and no clear loss.
- Worse: clear losses for the skill on at least <n> of <total> tasks.
- Anything else: not shown.

## What the judge checks

<Two to four things a result must get right, in plain words. The judge decides on these, not on length or polish.>

## Tasks

| # | Task (the exact prompt, or a link to it) | Where it came from | Was the skill written from it? |
|---|---|---|---|
| 1 | <prompt> | <real job, date> | <no, or yes and counted separately> |

## Results

| # | Which was A | Judge's verdict (A, B or no clear difference) | Judge's reason, one line | Winner once unblinded |
|---|---|---|---|---|
| 1 | <with skill or without> | <A, B or tie> | <reason> | <skill, no skill or tie> |

## Verdict

**<Shown, not shown or worse>**, by the bar above: <wins> wins, <ties> ties, <losses> losses on <total> tasks.

## What this does not show

- <The model it was not run on, the kinds of task left out, how few runs there were.>
- <Cost: how much context the skill adds to every session that loads it, if you measured it.>

## What happens next

<Keep the skill and say what it is for. Or change it and rerun. Or retire it. Or run a larger trial, with the reason.>
```

## A filled example

Everything below is made up to show the shape.

```markdown
# Skill trial: release-notes

**Skill version:** skill file as of 2026-03-02
**Model and settings:** one model, default settings, the same repository checkout for both arms
**Run by:** the maintainer **Judged by:** a teammate who did not write the skill
**Date:** 2026-03-04

## What the skill claims

With this skill, release notes drafted from a list of merged changes name what a user will notice, not what the code did.

## The bar, written before the first run

- Shown: clear wins for the skill on at least 4 of 5 tasks, and no clear loss.
- Worse: clear losses for the skill on at least 2 of 5 tasks.
- Anything else: not shown.

## What the judge checks

- Every user-visible change in the list appears in the notes.
- Nothing appears that is not in the list.
- A user could tell from each line whether it affects them.

## Tasks

| # | Task | Where it came from | Was the skill written from it? |
|---|---|---|---|
| 1 | Draft notes for the February release from its list of merged changes | Real release | No |
| 2 | Draft notes for the January release | Real release | No |
| 3 | Draft notes for a release with one breaking change | Real release | No |
| 4 | Draft notes for a release with only internal changes | Real release | No |
| 5 | Draft notes for a release with twenty small fixes | Real release | No |

## Results

| # | Which was A | Judge's verdict | Judge's reason | Winner once unblinded |
|---|---|---|---|---|
| 1 | Without | B | A listed a refactor users cannot see | Skill |
| 2 | With | No clear difference | Both complete, both readable | Tie |
| 3 | With | A | B buried the breaking change in the middle | Skill |
| 4 | Without | No clear difference | Both said there was nothing to notice | Tie |
| 5 | Without | A | B dropped two of the twenty fixes | No skill |

## Verdict

**Not shown**, by the bar above: 2 wins, 2 ties, 1 loss on 5 tasks.

## What this does not show

- One model, one run per arm. The loss on task 5 could be chance, and so could the wins.
- Nothing about releases larger than twenty changes.

## What happens next

Task 5 suggests the skill's "group small fixes" step drops items. Fix that step, then run a new trial on five tasks the skill has not seen, with two runs per arm, before deciding whether to keep it. Task 5 helped shape the fix, so rerun it as a regression check and report it on its own line, outside the new count.
```

## Reading a result

- **Shown** means shown for these tasks on this model. Say that when you repeat the claim, and rerun when the model or the skill changes.
- **Not shown** after a small trial means either the skill does little or the trial was too small to see it. Look at the reasons column before running more: it often names the step to fix.
- **Worse** is worth as much as shown. Retire the skill or fix the step the judge's reasons point at.
- A skill that never wins or loses, only ties, may still earn its place by being faster or cheaper. That is a different claim and needs its own measure.

## Pairs with

- [System rubric](SYSTEM_RUBRIC_TEMPLATE.md): a trial record is a receipt for a score change.
- [Collaborative intelligence evaluation](COOPERATIVE_INTELLIGENCE_EVALUATION_TEMPLATE.md): the same compare-against-the-best-baseline idea, for people and AI working together.
- [Skills registry](standing-agents/skills-registry.md): link each skill's latest trial from its registry row.

# System rubric template

Assumes: Markdown, filled by hand, kept in the repo it scores so changes to it are reviewed. Template only, no scorer ships with it. The filled example is fictional.

"Is our agent setup getting better?" usually gets answered by mood. A score helps only if it is hard to inflate, and most self-scores are easy to inflate: you write a rule, feel better, and raise the number. In this rubric, written rules alone stop at 5, and it caps any area whose strongest criticism has no answer.

Use it to decide what to work on next in a system you run. To summarize evidence about an agent or repo for someone else, use [Breadcrumb Score](breadcrumb-score/README.md).

## The levels

Every area uses the same scale:

| Level | Points | What has to be true |
|---|:---:|---|
| Idea | 0 to 2 | Someone has said it. Nothing exists |
| Written | 3 to 5 | A rule people or agents follow, or some pieces run |
| In code | 6 to 8 | A script or gate enforces it, with tests |
| Proven | 9 to 10 | In code, measured, and used on real work by more than its builder |

## Three rules that keep it honest

1. **Criticism caps the score.** List the strongest criticisms and past failures of each area. The area cannot pass 5 until its strongest one is answered by a guard, a test or a check. It cannot pass 8 until every one is answered, or the owner has accepted it as a named risk.
2. **Proven means watched.** No area scores 9 or 10 unless a scheduled check looks at it and alerts someone when it slips.
3. **Every point has a receipt.** A score change links to what earned it. No link, no change. Scores go down too, and the reason gets recorded the same way.

## The rubric

```markdown
# <System> rubric

**Owner:** <a role. This person accepts risks and settles disputed scores>
**Scored on:** <date> **Version:** <commit id>

| Area | Score | What earned it (link) | Strongest criticism | Answered by |
|---|:---:|---|---|---|
| <area> | <0 to 10> | <link> | <the best argument against it> | <check, accepted risk, or "nothing yet"> |

## Every known weakness

| Weakness | Area | Answered by | Accepted by (owner and date, only if accepted) |
|---|---|---|---|

## What changed since last time

| Area | Before | Now | Why (link) |
|---|:---:|:---:|---|

## Next

<The one area to work on, what would raise it, and who has to act>
```

## How to run it

- **Choose areas you would act on.** Useful starting ones: picking up work cold, shared memory, checking work, permissions, recovery, cost, and how much a person has to step in.
- **Have someone other than the builder score it.** A fresh session or another person works. A [second model family](../docs/second-family-review.md) is better.
- **Keep the whole list of weaknesses, not only the strongest one.** Once the strongest is answered, the next one sets the cap. An agent can propose accepting one as a risk. Only the owner can accept it.
- **Read each area, not an average.** An average hides a 2 behind several 8s.
- **Rescore on a schedule, and only what changed.** Weekly is plenty. If nothing moved, say so and leave the numbers alone.
- **Change the rubric in its own pull request.** Editing the scale and the score together makes both meaningless.

## Filled example (fictional)

```markdown
# Tool library agents rubric

**Owner:** lead volunteer
**Scored on:** a Monday in March **Version:** (commit id)

| Area | Score | What earned it (link) | Strongest criticism | Answered by |
|---|:---:|---|---|---|
| Picking up work cold | 6 | Handoff check runs in CI (PR link) | The handoff can be out of date | The check fails when the handoff names a merged branch |
| Checking work | 5 | Review rule in the rules file, tests on every PR (link) | The author reviews its own change | Nothing yet, so capped at 5 |
| Recovery | 3 | Backup steps written down (link) | Nobody has tried a restore | Nothing yet |

## What changed since last time

| Area | Before | Now | Why (link) |
|---|:---:|:---:|---|
| Recovery | 4 | 3 | The backup script was removed and not replaced (PR link) |

## Next

Recovery. Restore last week's backup into an empty folder and record what
happened. The lead volunteer has to provide the storage login.
```

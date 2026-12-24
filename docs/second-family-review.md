# A second model family reviews before anything merges

**Assumes:** pull requests, a merge gate that can wait for a check, and access to two AI coding tools built on models from different companies.

**Ships:** partly. Two pieces run, and the model-family check is a pattern you wire up yourself.

- The [pre-push gate](../ci-kit/prepush/README.md) blocks a push from a `claude/`, `codex/` or `gemini/` branch with more than 10 changed lines until a reviewer other than the author records a clean result. It is an honor-system record with a bypass, not proof. It follows the content of the diff, so a rebase keeps the review.
- The [merge gate](../ci-kit/workflows/AUTOMERGE_GOTCHAS.md) waits for green checks on the exact commit.

Neither one checks which model family did the review.

## The problem

An agent that writes a change and then reviews it tends to miss the same thing twice. The wrong assumption that shaped the code also shapes the review. Starting a fresh session helps, because the reviewer no longer sees the author's reasoning. It still shares the author's training, so it can share the same blind spot.

The result looks safe. The pull request says "reviewed," the tests pass, and the mistake ships.

## The practice

The agent that builds a change never approves it. A reviewer from a different model family reads the exact version that would merge, without the author's explanation, and the merge waits for its answer.

1. **Record who wrote it.** Name every model family that touched the change. A branch prefix such as `claude/` or `codex/` is enough until two families work on the same branch. Then write both down, because neither can be the reviewer.
2. **Review one exact commit.** The reviewer gets the commit id, the diff and the repo's rules. It does not get the author's summary of why the change is correct.
3. **Record the answer against that commit.** A review of an earlier version says nothing about the current one. If the author pushes again, the old answer no longer counts. Bring the branch up to date with main before you ask, because an update after the review makes a new commit too.
4. **Send the findings back to the author.** The reviewer reports and does not edit. If it fixes the code itself, it becomes an author and you need another reviewer.
5. **Merge when everything agrees.** The review is clean, the checks are green, there are no conflicts and any human approval you require is in place, all on the same commit.

## The record

Post these as pull request comments, or keep them wherever your gate reads from:

```text
Review: author
Commit: <full commit id>
Author families: <family, or several separated by commas>
```

```text
Review: verdict
Commit: <the same full commit id>
Reviewer: <a family not listed above, or a named person>
Evidence: <link to the review run>
Result: <clean | findings>
```

## What the gate decides

| Situation | Decision |
|---|---|
| No verdict for the current commit | Wait |
| The verdict is for an earlier commit | Wait for a new review |
| The verdict was not posted by the reviewer's own identity | Ignore it and wait |
| The reviewer's family is also an author | Refuse |
| The author families are unknown | Wait. Do not guess |
| The review found something to fix | Block until the author pushes a fix and it is reviewed again |
| The author thinks a finding is wrong | Block until the reviewer posts a new verdict or a person decides. The author never dismisses it alone |
| One reviewer says clean and another has findings | Block. The findings win until they are settled |
| Every available family helped write the change | Hand it to a person, who records the verdict |
| A clean verdict on this commit from another family or that person | This condition passes. The other checks still apply |

The gate has to know the verdict really came from the reviewer. If both agents post through one account, either can write the other's verdict. Give the reviewer its own identity, such as a separate GitHub App, and have the gate check who posted. Until you have that, treat the verdict as an honest note, not as proof.

## What it does not do

- **It does not replace tests.** A reviewer gives an opinion about the code. A test shows what the code does. Run [`/verify-change`](../templates/commands/verify-change.md) before you ask for a review.
- **It does not make a claim true.** Two models can agree and both be wrong.
- **It does not remove the person.** Deployments, deletions, spending and publishing still need someone with the authority to say yes.
- **It costs time and tokens.** Skip it where a miss is cheap to undo, such as a typo fix.

## What is known, and what is not

The maintainer uses this practice. That is experience, not a measured result, and no catch rate is claimed here.

The research side is also open. The claim register's [CI-017](collaborative-intelligence-claim-register.md) holds that critique from the same model family can improve an output but cannot independently verify it. It records that claim as moderate and not fully appraised. It also names what would prove it wrong: same-model critique catching serious errors as often as an independent reviewer does.

You can test that in your own repo. On a sample of pull requests, run two extra reviews of the same commit: one from the author's family in a fresh session, one from a different family. Neither sees the other's answer. Then compare the serious findings that turn out to be real. Any second look finds something, so the comparison is the point. If the other family adds nothing over a fair number of changes, it is not earning its cost.

## Start small

Pick one repo and one kind of change where a mistake is expensive. Ask the other tool to review the next one by hand, using the prompt in the [pre-push guide](../ci-kit/prepush/README.md#independent-review-before-the-push). If you have not installed that gate, leave out the prompt's `record` step. Automate the wait only after the reviews have caught something worth catching.

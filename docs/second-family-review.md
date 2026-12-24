# A second model family reviews before anything merges

**Assumes:** pull requests, a merge gate that can wait for a check, and access to two AI coding tools built on models from different companies.

**Ships:** partly. This kit ships a [pre-push gate](../ci-kit/prepush/README.md) that blocks an agent's push until a reviewer other than the author records a clean result, and a [merge gate](../ci-kit/workflows/AUTOMERGE_GOTCHAS.md) that waits for green checks on the exact commit. Neither one checks which model family did the review. That part is a pattern you wire up yourself, described below.

## The problem

An agent that writes a change and then reviews it tends to miss the same thing twice. The wrong assumption that shaped the code also shapes the review. Starting a fresh session helps, because the reviewer no longer sees the author's reasoning. It still shares the author's training, so it can share the same blind spot.

The result looks safe. The pull request says "reviewed," the tests pass, and the mistake ships.

## The practice

The agent that builds a change never approves it. A reviewer from a different model family reads the exact version that would merge, without the author's explanation, and the merge waits for its answer.

1. **Record who wrote it.** Name every model family that touched the change. A branch prefix such as `claude/` or `codex/` is enough until two families work on the same branch. Then write both down, because neither can be the reviewer.
2. **Review one exact commit.** The reviewer gets the commit id, the diff and the repo's rules. It does not get the author's summary of why the change is correct.
3. **Record the answer against that commit.** A review of an earlier version says nothing about the current one. If the author pushes again, the old answer no longer counts.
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
Reviewer family: <a family not listed above>
Evidence: <link to the review run>
Result: <pass | findings>
```

## What the gate decides

| Situation | Decision |
|---|---|
| No verdict for the current commit | Wait |
| The verdict is for an earlier commit | Wait for a new review |
| The reviewer's family is also an author | Refuse |
| The author families are unknown | Wait. Do not guess |
| The review found something to fix | Block until the author pushes a fix and it is reviewed again |
| Every available family helped write the change | Hand it to a person |
| A clean verdict from another family on this commit | This condition passes. The other checks still apply |

The gate has to know the verdict really came from the reviewer. If both agents post through one account, either can write the other's verdict. Give the reviewer its own identity, such as a separate GitHub App, and have the gate check who posted. Until you have that, treat the verdict as an honest note, not as proof.

## What it does not do

- **It does not replace tests.** A reviewer gives an opinion about the code. A test shows what the code does. Run [`/verify-change`](../templates/commands/verify-change.md) before you ask for a review.
- **It does not make a claim true.** Two models can agree and both be wrong.
- **It does not remove the person.** Deployments, deletions, spending and publishing still need someone with the authority to say yes.
- **It costs time and tokens.** Skip it where a miss is cheap to undo, such as a typo fix.

## What is known, and what is not

The maintainer uses this practice in two separate areas of work. That is experience, not a measured result, and no catch rate is claimed here.

The research side is also open. The claim register's [CI-017](collaborative-intelligence-claim-register.md) holds that critique from the same model family can improve an output but cannot independently verify it. It records that claim as moderate and not fully appraised. It also names what would prove it wrong: same-model critique catching serious errors as often as an independent reviewer does.

You can test that in your own repo. For each pull request, count the serious findings the second family raised after a same-family review had already passed. If the count stays at zero over a fair number of changes, the second family is not earning its cost.

## Start small

Pick one repo and one kind of change where a mistake is expensive. Ask the other tool to review the next one by hand, using the prompt in the [pre-push guide](../ci-kit/prepush/README.md#independent-review-before-the-push). Automate the wait only after the reviews have caught something worth catching.

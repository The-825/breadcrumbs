---
description: Run the change for real, try to break it, and report exactly what was run and what happened. Fixes nothing and never claims a check it did not run.
argument-hint: "[what to verify, defaults to the current branch's change]"
allowed-tools: Bash, Grep, Read
---

Verify **$ARGUMENTS** (default: the change on this branch) by using it, not by reading it. `/adversarial-verify` argues with the diff. This command runs the result.

Fill these before first use: `<main-branch>`, `<run-command>` (how a person starts the real thing), `<safe-environment>` (where running it can do no harm: a local copy, a staging site, a scratch folder).

Work only in `<safe-environment>`. If the change can only be exercised by touching production, real records, money or other people, stop and report `INCOMPLETE` with that reason.

## Step 1: say what should happen

Run `git fetch origin <main-branch>`, then `git diff origin/<main-branch>...HEAD --stat` and `git status -s`. If there are no committed or uncommitted changes and `$ARGUMENTS` names nothing, say so and stop.

Record the commit id, and whether uncommitted changes are included. Then write one to three sentences a user would recognize: "When I do X, I should see Y." If you cannot write one, ask what the change is for. Do not verify a guess.

## Step 2: run the real thing

Start it with `<run-command>` and do what the user would do: load the page, call the endpoint, run the script on a real-shaped input. A passing test suite is worth reporting, but it does not replace this step. Save the output you will quote.

For a bug fix, reproduce the bug on the old version first. If the old version does not fail, you have not shown that the change fixed anything.

## Step 3: try to break it

Pick the attempts that fit the change, and run at least three:

- empty, missing or malformed input
- the largest input a user could plausibly send
- the same action twice in a row, or stopped halfway and started again
- a user without permission
- a dependency that is slow, down or returning an error
- the neighboring feature that shares the code you changed

A failure that prints a clear message is a pass. A failure that looks like success is the worst result here, so check that errors are actually reported.

## Step 4: report

| What I ran | Expected | What happened | Result |
|---|---|---|---|
| <exact command or action> | <what should happen> | <what you saw, quoted if short> | PASSED, FAILED or NOT RUN |

Then finish with:

- **Version checked:** the commit id, plus "with uncommitted changes" if there were any.
- **Not checked:** everything you skipped, and why. Never leave this empty by omission. Write "nothing skipped" if that is true.
- **Verdict:** one line. Take the first rule that applies:
  1. `FAILED` if any row failed.
  2. `INCOMPLETE` if any of these is true: Step 2 did not finish, any row is `NOT RUN`, a bug was not reproduced on the old version, fewer than three Step 3 attempts ran, or `<safe-environment>` could not exercise the change. Name which one.
  3. `VERIFIED` otherwise. It covers only the version that ran. If that included uncommitted changes, say so, and run this again after committing.

End with one line to paste wherever the work is tracked:

`Checked: <what you ran>, <verdict>, <version>, <date and time with time zone>`

Do not fix what you find. Report it, let the author fix it, and run this again on the new commit. An edit after the run makes the old report out of date.

## Design notes (not part of the output)

- `NOT RUN` exists because the common failure is not a false pass. It is a check that was planned, skipped and then summarized as if it had happened.
- The person or agent who built the change can run this. It is a self-check and does not count as independent review. For that, see [a second model family reviews before anything merges](../../docs/second-family-review.md).

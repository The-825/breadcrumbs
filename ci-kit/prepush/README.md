# Pre-push CI mirror

Run the same steps CI will run, on the commit you are about to push, before you push it.

Assumes: git, bash, Python 3.9 or later (standard library only), and GitHub Actions workflow
files. Ships: the runner (`ci_mirror.py`), the review-receipt gate (`review_gate.py`), the git hook (`pre-push`), an installer
(`install.sh`) and self-tests. It does not ship a scheduler, a CI service or any network
component.

## The problem

A hand-written pre-push hook is a copy of a subset of CI. Every check that exists only in a
workflow file is a failure that reaches a pull request, and every red pull request costs a
re-run of the whole check set. The fix is rarely the check that just failed. It is that the
hook and the workflow are two lists, and the second one grows without telling the first.

This keeps one list. It reads the workflow files in the commit being pushed and runs their
`run:` steps, so a step added to CI is checked locally on the next push with no edit here.

## What it does

1. Reads `.github/workflows/*.yml` from the commit being pushed (not the working tree).
2. Makes a throwaway worktree of that commit and merges the freshly fetched base branch into
   it, which is the tree a `pull_request` run actually tests.
3. Runs every eligible `run:` step of every job that triggers on `pull_request`, in workflow
   order, with the step's own `env`, `working-directory` and `shell`.
4. Prints PASSED, FAILED or SKIPPED per step, with a reason for every skip. A failed step
   blocks the push and prints the last lines of its output.

## What it skips, and says so

A check that cannot run reports SKIPPED, never PASSED. Skips are listed in the summary:

| Skipped | Why |
|---|---|
| Steps with a `${{ }}` expression it cannot resolve, or an `if:` it cannot decide | Running them anyway would test something CI does not |
| Steps that need secrets, call `gh`, or push | They need an account the local machine does not act as |
| Jobs with `services:`, a `container:`, a matrix, or a non-Linux runner | Not reproducible with a plain shell |
| Browser end-to-end runs | Heavy and needs a browser download. `PREPUSH_CI_E2E=1` includes them |
| `npm audit` and similar | The result depends on live advisory data, not on your diff |
| Steps that install system packages, and the steps after them in that job | Needs root; later steps assume the install happened |
| A step whose command is not installed, or that fails only on a missing package | An environment gap says nothing about your change |
| A Node or Python step when the installed major is older than the workflow's `setup-node` or `setup-python` version | Unreliable results. A pinned toolchain under `~/.local/node<major>` is used when present |
| A step that fails because a tool refuses to run as root (`initdb`, `pg_ctl`, the PostgreSQL server, Chromium without `--no-sandbox`), when the hook itself runs as root | GitHub-hosted runners are not root, so the refusal says nothing about your change |
| A step that exceeds `PREPUSH_CI_STEP_TIMEOUT` seconds (default 600) | Not verified |

The root skip covers the whole of that one step: once the refusal shows in its output, any
other failure in the same step goes unreported too. Later steps in the job still run, so a step
that needs what the skipped one would have set up (a database it started, say) is reported
FAILED and blocks the push. Skip those steps in `.prepush-ci.json` (below), which skips them on every machine,
or run the hook as an ordinary user.

Dependency installs (`npm ci`, `pip install`, `apt-get`) are not rerun as part of a step.
When a lockfile exists and its `node_modules` does not, the workflow's own install line runs
once in the real checkout. A shallow clone is unshallowed once, with tags, because steps
that read history fail falsely on a shallow clone.

If the branch does not merge cleanly with the base, the tool says so and tests the branch tip
alone. A conflicted pull request gets no `pull_request` run from GitHub, so that is a finding,
not a pass.

## Install

```
sh ci-kit/prepush/install.sh [repo ...]     # default: every ./*/ that is a git repo
```

The installer copies the runner to `~/.local/share/prepush-ci`, writes a one-line shim at
`.git/hooks/pre-push` in each repo, and sets a git template directory so repos cloned later
get the shim too. It leaves alone any repo with its own `core.hooksPath` and any pre-push hook
it did not write, and it installs a newer Node under `~/.local/node<major>` when a workflow
needs one. It is idempotent and always exits 0, so putting it in an environment setup script
cannot fail the session.

Run by hand without installing:

```
python3 ci-kit/prepush/ci_mirror.py            # check HEAD
python3 ci-kit/prepush/ci_mirror.py --list     # show the plan, run nothing
```

## Per-repo opt-outs

A repo can commit `.prepush-ci.json` with regexes matched against `workflow::job::step`:

```json
{"skip": ["::e2e::", "slow-visual-diff"]}
```

Skipped steps are still listed in the summary as skipped by that file. `PREPUSH_CI_SKIP=1 git push`
bypasses everything once and prints that nothing was checked.

## Independent review before the push

Green local checks do not find logic errors. Those come back after the push as review
findings, each one a follow-up commit and another full CI run. A local run cannot find
them, a second reader can, and it is cheaper before the push than after it.

On a `claude/`, `codex/` or `gemini/` branch whose diff against the base is over 10 lines,
the push is blocked until a receipt exists for those exact changes:

1. A reviewer that did not write the diff reads it. Use a fresh reviewer agent that sees the
   diff and the repo's rules file but not the author's reasoning, or Codex where it is signed
   in, or a peer thread. It fixes nothing; it reports. The author fixes every P1 and P2 and
   asks again.
2. The reviewer records its own verdict, with no human step, under its own name:
   `python3 ~/.local/share/prepush-ci/review_gate.py record --reviewer <reviewer-name> --kind agent --session <run id> --verdict clean --sha <sha> --base main`.
   An agent reviewer must pass its `--session` run id.
   The author never records its own review. `record` refuses a reviewer that matches an author
   of the branch's commits (author name or email, a `Co-Authored-By` name, or the `Agent:` trailer)
   and refuses vague names like `self` or `reviewer`. Matching is exact, not fuzzy. The same refusal covers a human owner whose git identity wrote the agent commits; for that case use `PREPUSH_REVIEW_SKIP=1`. A `--verdict findings` call is logged and writes no receipt.
3. Push. The receipt is keyed to a hash of the branch's own diff (whitespace included), so a rebase or a merge
   of the base does not void it, and any change to the code after the review does.

The audit log in the repository's Git directory records clean, findings and refused
attempts that can measure the diff and read the authors. It stores the claimed reviewer,
kind, session, head, diff id, size and outcome. A clean entry is flushed and checked
before the receipt is published. The push check requires a matching entry. If an older
receipt lacks an audit entry, the reviewer needs to record it again. A recorded entry
can remain after a receipt write fails. It does not mean the receipt was published or
the push passed. Use `review_gate.py log -n 20` to read the log.

The matching rules for your repo's rules file are in [review-rules-block.md](review-rules-block.md). Needs git 2.24 or newer.

Prompt for the reviewer agent (paste into the subagent or fresh session; fill in the sha):

> Review the diff of `<sha>` against `origin/main` for correctness bugs, broken repo rules and
> security problems. You did not write it, so judge it cold. Report each finding as P1, P2 or
> nit with file and line. If there is no P1 or P2, run the `record` command above with your own
> name as `--reviewer` and `--verdict clean`. If there is one, run it with `--verdict findings`
> and stop. Do not edit the code.

Details that matter:

- The decision is made before any workflow step of the pushed commit runs, so a step cannot
  write its own receipt.
- If the change cannot be measured (no `origin/<base>`, no merge base in a shallow clone),
  the push is blocked with that reason. It never passes because a diff failed.
- A commit pushed to several refs is gated if any of them is an agent branch.
- `PREPUSH_CI_SKIP` skips the CI steps only. `PREPUSH_REVIEW_SKIP=1` bypasses the review,
  loudly.
- Set `{"review": "off"}` in `.prepush-ci.json` on the base branch to turn it off for a
  repo. A branch cannot turn it off for itself: the setting is read from the base.
- The receipt is an honor-system record, not proof. Code on your machine can still write one
  by hand, and a name that differs from the author's proves nothing about who ran it. It stops the usual failure, pushing with
  no second look, and leaves a name and a log to ask. The author agent running `record` under a made-up reviewer
  name is a rule violation, not something the tool can detect.

## Trust boundary

The hook runs the steps of the commit you are pushing, with your user's file access. If a
branch carries workflow code you did not write, that code runs here. Two guards limit the
damage, and neither is a sandbox:

- Steps get an allowlisted environment (PATH, locale, proxy and CA settings) and a scratch
  `HOME` with no credential files. Tokens and keys in your shell are not passed. To forward
  one on purpose, name it: `PREPUSH_CI_PASS_ENV=NAME1,NAME2`.
- The network is not blocked and the filesystem is not isolated. A step can still read
  files your user can read and call out over the network. Do not push a branch whose
  workflows you have not read.

## Limits

- It mirrors the steps, not the runner. A step that depends on GitHub's runner image, cache
  or services is skipped or may behave differently.
- A repo with its own thorough pre-push hook (a tracked `.githooks` directory) keeps that hook
  and is not given this one.
- It runs the steps one after another, so a push takes about as long as the repo's CI would
  take if its jobs ran in a single queue.

Self-tests: `python3 -m unittest discover -s ci-kit/prepush/tests`. They include a push into a
local bare remote that must be blocked by a failing step and let through by a passing one.

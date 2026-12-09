# Automerge gotchas: eighteen failure modes a naive automerge hits

`automerge.yml` squash-merges an agent PR only when every required check is green on the PR
head SHA, fail-closed. It stands in for GitHub's paid auto-merge feature on Free-plan private
repos. The workflow looks simple. It is not. Every gotcha below is a real failure mode that was
hit in production use of this pattern. Gotchas 1 through 6 are encoded in the shipped
`automerge.yml`; gotchas 7 through 12 arrived with the second generation of the same gate (the
operator label, the extracted decision script, the label-free lanes, and the
staging-promotion model, documented in
[docs/staging-promotion.md](../../docs/staging-promotion.md)) and bind any variant that
grows those parts. Gotchas 13 through 18 are later additions from continued production use and
bind any variant, first generation included (18 where the gate publishes Pages). Read
this before adapting the template, and re-read it before "simplifying" it.

The reusable core is a single `requiredChecksGreen(headSha)` gate driven by an explicit
`REQUIRED_CHECKS` list. Each named check must be completed + success on the head SHA; anything
missing, pending, or failed returns false and skips the merge.

## Gotcha 1: `checks: read` permission is required or the gate 403s

Without `checks: read` in the workflow's `permissions:` block, `checks.listForRef` returns 403
and the gate can never confirm green, so nothing ever merges. The failure is silent from the
PR's point of view: checks are green, the PR just sits there.

> **Incident (anonymized).** In the production repo this pattern was extracted from, the
> missing `checks: read` scope was discovered only after green PRs stopped merging, and it took
> a dedicated fix PR to close it.

## Gotcha 2: draft-to-ready must re-fire the gate

Flipping a draft PR to ready-for-review fires no new check run. A PR whose checks went green
during the draft window never re-evaluates, so it sits unmerged until someone hand-merges it.
Fix: an unprivileged `merge-gate-signal.yml` workflow on `pull_request: [ready_for_review, labeled]`
that does nothing but succeed, plus a `workflow_run` trigger on it in automerge.yml, so the
identical gate runs from the default branch.

Ready and label events can race. The shipped workflows now reconcile a 405 or
409 against a fresh PR read: success requires the exact checked head to be
merged with a merge commit. The specific 405 "Merge already in progress" can
wait for bounded read-only confirmation; it never retries the merge. Unconfirmed
or unrelated errors still fail. The executable contract tests cover these cases
for both the installed workflow and portable template. See the public
[failure investigation](https://github.com/The-825/staletoast/blob/main/docs/pr-pipeline-failure-investigation.md)
for observed run links and the limits of mocked verification.

## Gotcha 3: verify required checks on the head SHA, never the workflow_run conclusion

The gate calls `checks.listForRef({ ref: pr.head.sha })` and requires every named check to be
completed + success there. Trusting `workflow_run.conclusion` instead means only the triggering
workflow gates the merge; any required check that lives outside it silently stops being a gate.
Verifying the head SHA makes every required check a real gate on every trigger path.

## Gotcha 4: automerge does not fire on `synchronize`

New commits on the PR branch do not re-trigger this workflow directly. Re-evaluation comes only
via the checks workflow's `workflow_run` completion (and the ready_for_review path). This is
fine, and it is worth understanding why: a push (including a merge of main into the branch)
re-fires the checks workflow, and that workflow's completion re-drives the merge gate. If you
add trigger types, keep the gate identical on every path.

## Gotcha 5: an explicit `permissions:` block zeroes all unlisted scopes

Declaring `permissions:` at all switches the token from default scopes to exactly what you
list. Every scope the script needs must be enumerated: `contents: write` (the squash merge),
`pull-requests: write` (the merge API), `checks: read` (the gate). Forgetting one does not fail
the workflow at parse time; it silently breaks the corresponding API call at run time.

## Gotcha 6: both required checks must be jobs in ONE workflow (the separate-workflow never-merge trap)

The check names in `REQUIRED_CHECKS` ("Static checks", "E2E checks") are job names inside one
workflow ("Required checks") on purpose. If the e2e job lived in its own workflow, the
`workflow_run` trigger keyed on the first workflow would fire when it finished, the head-SHA
gate would (correctly, fail-closed) skip because e2e was still pending, and nothing would ever
re-fire once e2e went green. The PR would sit unmerged forever with all checks passing.
Co-locating the jobs makes one `workflow_run` completion cover both. If you must keep separate
workflows, add a `workflow_run` trigger per checks workflow; the head-SHA gate stays correct
either way, but every checks workflow needs to be able to re-drive the merge.

## Gotcha 7: labels are read from the frozen event payload

If you adopt an operator label (as the gate on rung one of the maturity ladder below, or as
the override on rung two), the workflow reads the PR's labels from
`github.event.pull_request.labels`: the payload frozen at the moment the triggering event
fired. Two consequences. First, a label added after the event fired is invisible to the run
already in flight. Second, and nastier: label-adds performed through the API with the default
workflow token emit no workflow-triggering events at all (the same recursion guard behind the
`GITHUB_TOKEN` merge trap below). So a convenience workflow that applies the label for the
operator, a batch labeler or a comment-command labeler, does not re-fire the gate. The label
sits on the PR and is only evaluated on the PR's next event: a new commit, a
ready-for-review flip, or a human toggling the label in the UI, which fires a real `labeled`
event. Ship the limitation as documentation on the labeler itself, and teach the unstick
move: toggle the label off and on by hand.

## Gotcha 8: without pipefail, a crashed gate reads as "waiting" forever

Once the decision logic is its own script, the gate step's natural shape is a pipeline: run
the script, `tee` the output into the log, `grep` the verdict out of it. The default Actions
run shell is `bash -e {0}`: errexit on, pipefail OFF. So when the script crashes, the
pipeline's exit code is the last command's, the verdict parses empty, empty is not "merge",
and the job ends green having merged nothing. On every event. Forever. The same class hides
in `grep -c`, which exits 1 on zero matches: a counting grep at the end of a pipeline either
crashes a healthy step or, with no pipefail, helps swallow an upstream crash into a silent
never-merge. Fix: `set -o pipefail` at the top of the gate step, and design the script to
exit 0 for every computed verdict, "wait" included, so pipefail only turns real failures red.
A waiting PR must read as green; a broken gate must read as red; the default shell gives you
neither for free.

> **Incident (anonymized).** In the production repo this pattern comes from, the decision
> script crashed on every event for a stretch and every gate run ended green with
> merge=false. Green PRs piled up "waiting" with all checks passing until someone read the
> step log. The crash itself had a trivial cause (gotcha 9); the silence was the real bug.

## Gotcha 9: a base branch that predates the decision script no-ops the gate

Run the BASE branch's copy of the decision script, never the PR's: a PR that edits its own
merge gate must not influence its own gate run (the default `pull_request` checkout is the
merge ref, which contains the PR's version of the script). That posture is correct and has a
startup corner: the gate will eventually evaluate a PR whose base branch does not contain
the script at all. The PR that introduces the gate. A PR into a long-lived branch cut before
the gate landed. A freshly reset integration branch. The base checkout has no script, the
call crashes, and combined with gotcha 8's silence the gate no-ops on every event with no
red anywhere. Guard explicitly: test that the script exists in the base checkout before
calling it, and treat missing as a loud wait or a red step, never as merge.

## Gotcha 10: an unlistable changed-file set must fail closed

Protected paths and content-policy lanes only work if the gate can see what changed, and the
changed-files listing is an API call that can fail. When it does, the only safe answer is
"wait for the operator's label": if you cannot see what changed, you cannot clear it.
Defaulting open ("listing failed, assume nothing protected was touched") turns any API
hiccup into a hole through the one list that must hold. Two smaller edges in the same
listing: paginate it (the un-paginated files field caps out on large PRs, and a protected
file at position two hundred is still protected), and count a rename as touching BOTH paths,
so renaming a file out of a protected directory does not slip it past the gate.

## Gotcha 11: judge only the newest run per check name, or one duplicate event poisons the SHA

A push can fire duplicate workflow events, and duplicate events create separate check
suites. The superseded suite's run finishes `cancelled` and stays attached to the head SHA
forever, right next to the newer suite's `success` of the same check name. A gate that
reads "any completed failing run means fail" then blocks that SHA permanently, and nothing
on the PR looks wrong: the checks tab shows green, the gate keeps saying a check failed,
and only an empty-commit push (a new SHA) unblocks it. The platform's "latest" filter does
not protect you, because it collapses runs within one suite, not across suites. The fix is
to dedup check runs to the newest run per check name before judging them; run ids are
assigned in creation order, so newest is the max id. Keep runs that carry no id at all,
which preserves fail-closed behavior for payloads that lack the field. Both generations
need it: the first-generation inline check loop and the second-generation decision script
in this directory carry the dedup.

## Gotcha 12: a lane deployed separately from main needs the SAME protected-path check, not a lighter one

If you run the staging-first promotion model (`../../docs/staging-promotion.md`),
the staging lane is a second deployment of this gate, not a lighter cousin of it.
A natural shortcut is to skip `PROTECTED_PATHS` on the staging lane's copy, on the
reasoning that every change reaches production only through the label-gated
promotion PR anyway, so the extra check on staging is redundant. That reasoning
misses that the gate is SELF-MODIFYING on every lane it runs on: the workflow
checks out the BASE branch's copy of the decision script (gotcha 9), so once a
machinery change (the workflow file, the decision script, a labeler workflow, the
file that grants CI its token scopes) lands on staging with no protected-path
check, it starts judging every SUBSEQUENT staging-lane PR, long before a human
ever sees the promotion PR. And the promotion greenlight is a bulk approval over a
whole batch of feature work, not the specific, deliberate look at a
merge-machinery diff that `PROTECTED_PATHS` exists to force.

Generalized: a self-modifying gate must enforce its protected-path list on every
lane or branch it governs, not just the lane nearest production. If you support a
staging-to-main promotion lane, the staging lane needs the same protected-path
check as main, sourced from the same base-branch read, not a main-only list with
staging exempted.

> **Incident (anonymized).** In the production repo this pattern was extracted
> from, the staging lane's copy of the gate returned "merge" for any agent branch
> before it ever reached the protected-path check, so an agent PR touching the
> automerge workflow, the decision script, or the CI-permissions file self-merged
> onto staging with no human look. The lane's own docstring already carried the
> rule this violated ("an agent PR that edits its own merge gate must never
> self-merge"); the staging lane just never implemented it. Fixed by routing the
> staging lane through the identical protected-path check as main, with the same
> fail-closed posture on an unlistable file set.

## Gotcha 13: default squash bodies QUOTE constituent commit messages, and a commit-message lint guard will eat itself on them

If you lint commit messages for banned content (a model-name trailer, a session
URL, anything your rules file forbids in shared history), the guard and the
default squash merge are on a collision course. `gh pr merge --squash` with no
explicit `--body` lets the host compose the squash body from every constituent
commit's FULL message. A promotion or batch merge therefore QUOTES whatever its
constituents carried, verbatim, into one new commit on the base branch. One
banned line anywhere in the wave and the squash commit itself now violates the
guard.

The blast radius is what makes this a gotcha rather than a nuisance: the guard
scans the tree's recent history, so the moment the quoting squash lands on the
base branch, EVERY downstream PR inherits the violation and goes red, no matter
how clean its own commits are. A session cannot fix it by writing compliant
commits, because the violation is in history it merged in, not history it wrote.
The only unblock for already-merged history is re-anchoring the guard's
grandfather cutoff past the offending commit, and each re-anchor invites the
next one: the pattern repeats every time a batch quotes a violation.

The mechanism fix is to stop letting the host compose the body. Have the merge
step build an explicit squash body, subjects only (bodies are where trailers
live, and each constituent's full message is already durable in its own branch
history), filtered line by line through the SAME regexes the lint guard
enforces, imported from the guard rather than copied so the two can never
drift. Pass it on every merge path the workflow has, including any REST
fallback, because a fallback that omits the body silently reverts to the
quoting default. Make the composer fail SAFE to an empty body: an empty squash
body is still guard-clean, and a body-composition bug must never block a merge.

One circularity to expect on the day you ship this: the body-composer PR
itself cannot merge while the base branch is red with the violations it
prevents. Plan one final re-anchor to break the loop, then the class is closed.

> **Incident.** In the production repo this pattern was extracted from, the
> guard's grandfather cutoff was re-anchored five times in a single day. Two
> of those were fresh violations from concurrent sessions, but the rest were
> quoting squashes: each promotion embedded a banned trailer from some
> constituent commit, went red repo-wide after the base reset onto it, and
> forced another anchor. The re-anchors were correct individually and futile
> collectively; only the explicit guard-filtered squash body ended the class.

## Gotcha 14: retargeting a PR's base branch emits `edited`, which your trigger list probably ignores

A common shape: you open a child PR against a parent branch that is about to merge, the
parent lands, and you retarget the child onto the integration branch. GitHub records that
as a `pull_request` event with action `edited`.

The usual trigger list is `opened`, `synchronize`, `labeled`, `ready_for_review`, and
sometimes `reopened`. `edited` is not in it. So the gate never re-evaluates that PR, and it
sits green and unmerged until some unrelated event nudges it back into the queue.

It reads exactly like a stuck gate, which is the expensive part: you go looking at the
decision logic, the check names, and the permissions block, and the actual gap is one
missing word in the `types:` list.

Add `edited` to the trigger list, and be aware it also fires on title and body edits, so
the gate will run more often than before. That is fine if the gate is cheap and idempotent,
which it should already be for Gotcha 11's reasons.

## Gotcha 15: a greenlight outlives the head it approved, and commit dates cannot tell you when

The approval label is applied to a PR, not to a commit. Push after the label and the PR still
carries it, so a gate that only asks "is the label present?" merges code nobody looked at.

The obvious fix is a workflow that removes the label on `synchronize`. It is not enough. With
`cancel-in-progress` concurrency, a later reopen, ready-for-review, or dispatch can cancel
the clearing run. Without concurrency, the clear can still be slow, fail, or never be
delivered. The label then survives, and the merge gate trusts it.

The next obvious fix is to compare the label time against the PR timeline's `committed`
items. That is a trap. Those items are ordered by committer date, which whoever pushes sets
freely, and their `created_at` is null. A commit made before the greenlight but pushed after
it reads as older than the label and passes.

What works is deciding freshness inside the merge gate, from server timestamps only:

- the head time is the earliest `pull_request` workflow run GitHub created for the head SHA
  on this PR (not a run from another PR, and not a `push` run for the same SHA), moved later
  by any `head_ref_force_pushed` event, which covers a force push back to an old SHA;
- the latest `labeled` event for the exact approval label name must be strictly newer, and
  the label must still be present on a fresh read;
- anything missing or unparseable, or a tie, counts as stale, and a stale label counts as no
  label (a tier-safe PR can still merge label-free);
- page through the whole timeline, since a busy PR passes 100 events.

The cost is small: applying the label within the same second GitHub creates the head's run
reads as a tie, and the operator re-applies it. The shipped `automerge.yml` implements this as
`greenlightIsFresh()`, and `tests/test_automerge_contract.py` covers an early-dated commit
pushed late, a force push, a remove and re-add, a tie, and a 150-event timeline. It needs
`actions: read` and `issues: read` on top of Gotcha 1's scopes.

## Gotcha 16: a privileged PR event can run the PR's own workflow code

With `contents: write` and `pull-requests: write`, a `pull_request` trigger can
run the merge ref's version of this workflow. A same-repository PR that edits
the workflow can therefore change its inline script before any label or check
guard executes. Checking out the base branch protects files read after checkout,
but does not change the workflow definition that GitHub already loaded.

Route the ready and labeled events through `workflow_run` instead. A tiny
`merge-gate-signal.yml` runs on `pull_request` with `permissions: {}` and no
checkout; when it succeeds, automerge.yml runs through `workflow_run`, which
always loads the default branch's workflow. A PR that edits the signal file can
only start or skip an evaluation, never pass one. Keep all executable code on
the base branch, and never check out the PR head in the privileged job. Read the
PR fresh, then reject an unexpected base or a head from another repository
before considering its label or checks.

Earlier versions used `pull_request_target` for these two events. GitHub blocks
that trigger by default in public repositories from 2026-12-02
([changelog](https://github.blog/changelog/2026-11-02-pull_request_target-blocked-by-default-december-2/)),
and it hands fork events a write token, so the signal workflow replaces it. See
GitHub's [event context reference](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows).

## Gotcha 17: a waiting PR must end the gate run green, or the red runs bury the real ones

Four outcomes of a merge attempt on a correct PR are waiting states, not failures:
the PR has merge conflicts with its base, the head moved after the checks passed, a
sibling run is already merging it ("Merge already in progress"), and CI is still
running or was cancelled by a newer push. A gate that fails red on each of these
produced 13 red runs on green PRs in three days, so the red column stopped meaning
anything. The reconcile step now ends a same-head conflict with a warning and a green
run; the push that resolves it re-runs the gate.

Do not turn a real error green. Keep three guards: the merge call still passes the
exact head SHA, a different-head merge or a closed-unmerged PR still rethrows, and a
405 or 409 with any other text still rethrows. `tests/test_automerge_contract.py`
pins each of those.

Gates that poll for CI inside a `pull_request_target` job need two more changes,
or "end green" leaves the PR stuck. Add a `workflow_run` trigger on the CI workflow
so a wait that gave up is picked up when CI completes, and serialize runs per PR with
a concurrency group that falls back to the `workflow_run` PR number, never
cancelling a run that is merging. Exit the wait loop at once when the PR head is no
longer the head the run started on, because the run for the new head decides.

## Gotcha 18: publishing a Pages site from a gate run needs a retry, a dedupe and a path check

Merges made with `GITHUB_TOKEN` do not fire `push`, so a Pages workflow listens for the
gate's `workflow_run`. That path has three failure modes that a `push` trigger with a
`paths:` filter does not.

- **`deploy-pages` finds no artifact.** The upload finalizes, and the next step looks the
  artifact up a second later through an index that can lag. The error reads "No artifacts
  named github-pages were found for this workflow run" on an upload that succeeded. Retry
  the deploy step after a wait. Nothing was created by the failed attempt, so the retry is
  safe.
- **One merge publishes several times.** The gate runs more than once per merge (the CI
  completion and the ready or label signal), and each run publishes. Check for a successful
  `github-pages` deployment of the same SHA inside the deploy job, after the concurrency
  group admits it, and skip the rebuild.
- **Every merge publishes, site file or not.** The `paths:` filter never applies to
  `workflow_run`. Read the merge commit's file list and publish only when it touches a path
  the site is built from. An unknown or truncated list publishes, because a skipped publish
  leaves a stale site and no red run to show it.

A build that finds main already moved should skip the deploy and start a fresh run on
current main, not fail red: failing hides that a republish is needed, and the commit that
moved main may touch no site path and so never start one itself.

## Design trade-offs from two generations of this workflow

The shipped file is the simplified distillation. An earlier, more elaborate production
variant of the same pattern made three choices worth knowing about before you adopt; what
that variant later grew into is the second-generation gate at the end of this doc.

### The operator-label gate

The earlier variant required an operator-applied label (its convention: a "greenlight" label)
on PRs from the primary agent's branch namespace before they could merge to the production
branch. Checks-green alone was not enough; a human explicitly released each merge, and the gate
failed closed (a PR with no labels never merged). Other, lower-stakes agent namespaces merged
on green checks alone. The file shipped here has that gate on by default: `REQUIRE_LABEL`
and `APPROVAL_LABEL` sit in automerge.yml's EDIT ME block, the label is read from a fresh API
fetch inside the gate (never from the triggering event's frozen payload, so a stale payload
cannot vouch for it), a missing labels array counts as unlabeled (fail closed), and
the signal workflow's `labeled` trigger is wired through `workflow_run` so applying the label to an
already-green PR merges it without waiting for another checks run.

The label gate buys a human in the loop before production at the cost of one manual action
per PR. Setting `REQUIRE_LABEL = false` restores the hands-free flow on green checks alone;
do that deliberately, once trust is earned, not by default.

### The GITHUB_TOKEN recursion-guard trap

A squash-merge performed with the default `GITHUB_TOKEN` does not trigger push-event workflows
on the target branch. That is GitHub's deliberate infinite-loop guard, and it means your
deploy-on-push and smoke-test-on-push workflows DO NOT RUN for auto-merged PRs.

> **Incident (anonymized).** In the earlier production variant, every auto-merged PR reached
> the production branch with no deploy and no smoke run, silently, until the workflow was
> extended to explicitly `workflow_dispatch` the deploy and smoke workflows after a successful
> merge. The dispatch API is the recursion guard's one exemption.

If your automerge target branch has push-triggered workflows, either dispatch them explicitly
post-merge or switch the merge to a PAT/GitHub App token (which re-introduces loop risk you
must then guard yourself). The template shipped here does not include a post-merge dispatch
because it assumes no push-triggered deploy; add one if you have one.

### Poll-loop vs event-driven

The earlier variant polled check-run status in a wait loop after its trigger fired, and had to
mirror the lint workflow's path filters exactly; when the filters drifted, a docs-only PR could
merge without waiting for a required scan (a documented hole in that repo). The event-driven
head-SHA gate shipped here removes both needs: no polling, no filter mirroring, because the
gate re-evaluates on every checks-workflow completion and verifies actual check runs. Use the
poll loop only if you genuinely cannot restructure your required checks into one workflow.

## The second generation: extract the decision, then graduate trust

What the production variant grew into once PR volume made one human label per PR the
bottleneck. Three moves, in order. The files are in this directory: `decision_script.py` is
the parameterized second-generation gate, `tests/test_decision_script.py` its suite.

### Move 1: extract the merge decision to a tested script

The first generation's decision lives in workflow YAML and inline JavaScript, which means it
is tested in production, by merging things. The second generation splits the gate in two: the
workflow gathers inputs (branches, labels, draft state, changed files, check runs, mergeable
state) and a pure-function script decides. Two phases match two workflow steps: `lane` (may
this PR merge at all once green: branch lanes, draft guard, label, protected paths, content
policies) and `checks` (is it green right now: required checks, nothing failing, zero-runs
fail-closed, mergeable state clean). Three verdicts: `merge`, `wait` (exit green; a waiting
PR is not a broken PR; the next event re-evaluates), `fail` (a check is red; exit red so the
failure is visible). Every fail-closed guarantee becomes a unit test instead of a comment.

### Move 2: run the base branch's copy, and protect the machinery

One rule shapes the protected list: **a PR that edits its own merge gate must never
self-merge.** Two enforcement halves. The workflow checks out the BASE branch and runs THAT
copy of the decision script, so a PR's edit to the gate cannot influence its own gate run
(mind gotcha 9). And the gate's moving parts (the automerge workflow, the decision script,
any labeler workflows, the file that grants CI its token scopes) stay on `PROTECTED_PATHS`
no matter how far trust graduates, so a change to the gate always waits for the operator.

### Move 3: graduate trust one rung at a time (the maturity ladder)

- **Rung one: label-gated.** Every agent PR waits for the operator's approval label even
  with green checks; the label is the merge instruction. This is the kit's shipped default
  (`REQUIRE_LABEL = True` in the script; the operator-label hardening described above for
  the single-file workflow). Checks prove the change is safe to merge; the label says the
  operator wants it merged. Start here.
- **Rung two: label-free with protected paths.** Agent PRs into the main branch self-merge
  on green; the label gates only `PROTECTED_PATHS` (the machinery, plus high-blast-radius
  trees with no CI policy lane). The label keeps working everywhere as the explicit override
  and the unstick mechanism. The operator's reasoning when one production repo took this
  rung: by the time work reaches a PR, its concepts were already approved in the session
  that produced it; the label was re-approving nothing. Whether that holds for YOUR repo
  depends on how much judgment lives between "PR opened" and "PR safe", which is exactly
  what rung three makes explicit.
- **Rung three: content-policy lanes.** A path family leaves the protected list only when a
  content lint replaces the judgment the label was buying. Worked example:
  `../migrations/policy_checks.py` (forward-only lint, flag seeds default OFF with a
  quoted-approval escape header, duplicate-number guard). A violation does not fail the PR;
  it re-attaches the label requirement, and the label stays the override for legitimately
  destructive work.

Which rung is right is an operator decision, not a destination. A repo with one PR a day
loses nothing to rung one; a repo merging dozens of agent PRs a day feels rung one as a
queue. Climb deliberately, one rung at a time, and write the current rung down where your
agents read it. The fail-closed floor never graduates: drafts, zero check runs, failing
checks, dirty or unknown mergeable state, and unlistable file sets never merge, on any rung.

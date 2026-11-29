# Policy-to-controls checklist

**Assumes:** you have a written AI use policy, or are about to write one, and at least one coding agent working in a git repository with CI. **Ships:** this file is a checklist. It points at mechanisms that ship in this kit and marks the ones that are pattern only.

An AI use policy says "approved tools only, no sensitive data in prompts, a person signs off before anything goes out." The agent session never reads it. Nothing stops the first breach, and it is found weeks later by accident. A rule nobody enforces is a wish. This checklist turns each line of the policy into a control that runs, and into a record that proves it ran.

Run it when the policy is written, and again whenever the policy changes.

## The checklist

- [ ] **Write each rule as one testable sentence.** "Be careful with data" cannot be tested. "No file under `fixtures/` holds a real name or ID" can. A line that cannot be tested is a value: keep it in the policy, and do not pretend a control covers it.
- [ ] **Pick the earliest layer that can stop the breach.** In order: it cannot happen (a permission or allowlist), it is blocked before it leaves the machine (a hook or pre-push guard), it is blocked at merge (a CI gate), it is caught afterwards (a log review). Later layers cost more per catch, so only fall back when the earlier one is impossible.
- [ ] **Name the evidence the control leaves.** A guard's CI result, a label with a timestamp, a ledger entry. If a control leaves no record, you cannot show anyone that it ran.
- [ ] **Prove the control bites.** Feed it one input that should fail and watch it fail. A guard that has never rejected anything is untested.
- [ ] **Name the owner and the exception path.** Who can approve an exception, and where that approval is written down. An exception that lives in a chat message is a hole.
- [ ] **Fill in the table below for your own policy**, one row per rule, and keep it next to the policy.

## Common policy lines and the control behind each

| Policy line | Control | Layer | Evidence | In this kit |
|---|---|---|---|---|
| Approved tools only | A tool allowlist in the agent's permission settings. Anything else asks a person. | Cannot happen | The settings file in version control | Pattern only. The settings live in your agent harness. |
| No sensitive data in prompts or outbound messages | A screen on outbound text, plus a guard on test fixtures | Before it leaves | Hook output, CI result | Ships: [`templates/hooks/outbound-pii-screen.sh`](../templates/hooks/outbound-pii-screen.sh), [`ci-kit/guards/guard_no_pii_in_fixtures.py`](../ci-kit/guards/guard_no_pii_in_fixtures.py) |
| A person approves before anything merges or publishes | A fail-closed merge gate that waits for an owner's label on the current head | At merge | The label event and the merge record | Ships: [`ci-kit/workflows/`](../ci-kit/workflows/) |
| A new outside tool or data source is reviewed before use | A registry file with one entry per source (terms, permitted use, date checked) and a test that fails when code reads a source that is not in it | At merge | The registry diff in the PR | Pattern only |
| Decisions are written down | A decisions ledger, and a same-turn reminder when a prompt contains ruling-shaped language | Afterwards | The ledger entry | Ships: [`templates/DECISIONS_TEMPLATE.md`](../templates/DECISIONS_TEMPLATE.md), [`templates/ledger-tools/capture_nudge.py`](../templates/ledger-tools/capture_nudge.py) |

## When a rule has no control

Some rules will end the exercise with an empty Control column. Say so in the policy: "this rule relies on people." That is an honest answer, and it tells the reader where to look first when something goes wrong. Leaving the column blank and the policy unchanged is how a written rule and the real behavior drift apart without anyone deciding it.

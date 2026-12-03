# Collaborative intelligence evaluation record

> Use this template in the repository or system that owns the work. It prevents a
> throughput claim from being mistaken for a collaboration claim. Do not copy private
> source content into this file if the repository is public.

**Status:** pattern-only template. It does not create a score, authorize an action, or
replace the owning system's approval policy.

## 1. Work item and boundary

- **Work item:**
- **Outcome being evaluated:**
- **Owning system:**
- **Authority boundary:**
- **Source pointers:**
- **Private-data handling:**
- **Participants and roles:**
- **Tool or model versions:**
- **Handoff condition:**

### Workflow profile

- **Stakes and consequence:**
- **Reversibility:**
- **Feedback latency:**
- **Participant expertise:**
- **Task decomposability:**
- **Privacy and authority constraints:**
- **Expected duration or repetition:**
- **Model, prompt, tool, policy, and data versions:**

## 2. Comparison conditions

| Condition | Roles and tools | Same outcome and inputs? | Result pointer | Comparison limitation |
|---|---|---|---|---|
| Human-only | | | | |
| AI-only, if safe and authorized | | | | |
| Collaborative | | | | |
| Previous workflow, if different | | | | |

State the best available baseline and why. If a condition was not safe, authorized, or
meaningfully comparable, leave it unavailable and explain why. Do not substitute an
easier comparison without saying so.

## 3. Concern results

Use only: `supported in this evaluation`, `failed in this evaluation`, `unknown`, or
`not evaluated`.

| Concern | Result | Evidence pointer | Failure signal or limitation | Follow-up owner |
|---|---|---|---|---|
| Orientation | | | | |
| Handoff | | | | |
| Correction | | | | |
| Ownership | | | | |
| Recovery | | | | |

## 4. Conditional modules

Select only modules required by the workflow profile. Use the same result values
as the core concerns. Delete unused example rows or mark them `not evaluated`.

| Module | Why activated | Result | Evidence pointer | Failure signal or limitation | Follow-up owner |
|---|---|---|---|---|---|
| Grounding | | | | | |
| Reliance and deferral | | | | | |
| Explanation behavior | | | | | |
| Mode and reentry | | | | | |
| Skill retention | | | | | |
| Portfolio diversity | | | | | |
| Fairness and accessibility | | | | | |
| Retrieval and memory governance | | | | | |
| Adversarial safety | | | | | |

## 5. Stage outcomes

| Stage | Owner | Outcome measure | Collaborative result | Best-baseline comparison | Limitation |
|---|---|---|---|---|---|
| Orientation | | | | | |
| Generation | | | | | |
| Selection or review | | | | | |
| Correction | | | | | |
| Closeout or recovery | | | | | |

## 6. Safe drill or replay

- **Premise, handoff, correction, or recovery check:**
- **Where it ran:**
- **Observed result:**
- **Did it avoid harmful production disruption?:**
- **Evidence pointer:**

## 7. Change and expiry manifest

| Change type | Tested version or condition | Change that requires revalidation | Replay owner |
|---|---|---|---|
| Model | | | |
| Prompt or instructions | | | |
| Tool or connector | | | |
| Policy or authority | | | |
| Data or task distribution | | | |
| Participant expertise or role | | | |

- **Evaluation review date:**
- **Expiry state:** current, stale, superseded, or unknown
- **Superseding evaluation, if any:**

## 8. Bounded conclusion

- **What this evaluation supports:**
- **What failed or remains unknown:**
- **What it does not establish:**
- **Selected module results that must remain separate from productivity:**
- **Can any finding be generalized outside this system?:** No, unless the promotion
  rule is met with independent support and a named null case.
- **Next verification or experiment:**

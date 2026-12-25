# Continuity test

> Assumes an office depends on a locally built system and has, or can name, a backup owner. This is a pattern-only worksheet from the book [*From Archivist to Architect*](https://the825.co/archivist-to-architect/); it is a document to copy and fill in, not software. Use made-up or role-level entries until your office has approved where real records may go.

Use this checklist before calling a system sustainable. The test is whether the office can keep operating, understand the system, recover from a failure, and transfer responsibility without one person's memory.

## Checklist

- [ ] A current architecture map shows the components, data movement, and institutional boundaries.
- [ ] Every consequential field and rule has one authoritative home and a named owner.
- [ ] A backup owner has the access, training, and authority the role requires.
- [ ] Repository, deployment, service-account, vendor, and secrets responsibilities can transfer without the primary builder.
- [ ] Runbooks cover routine operation, failed runs, rejected records, policy changes, deployments, restoration, escalation, and return to service.
- [ ] The operating calendar records recurring work and deadlines that code does not explain.
- [ ] Decisions, dependencies, licenses, costs, and vendor-specific components are documented and reviewed.
- [ ] Logs, run receipts, checks, reconciliation, and alerts expose system health at the appropriate scale.
- [ ] Backup scope, retention, recovery objectives, and excluded components are explicit.
- [ ] A representative restore has been completed by someone other than the primary builder.
- [ ] An absence rehearsal has been completed by someone other than the primary builder.
- [ ] Policy changes carry authorization, effective dates, impact previews, validation, history, and recovery.
- [ ] Obsolete components have a decommissioning plan.
- [ ] Staffing and institutional support are reassessed as dependency and scope grow.

## Evidence for the two rehearsals

| Check | Last tried | By whom | Evidence | Still needed |
|---|---|---|---|---|
| Representative restore | [ ] | [ ] | [ ] | [ ] |
| Absence rehearsal | [ ] | [ ] | [ ] | [ ] |

For the absence rehearsal, say which it was: a simulated absence, or a week the team actually ran the system on its own. A checked box without evidence in the table is a plan.

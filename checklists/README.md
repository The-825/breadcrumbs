# Checklists

Operational checklists, ready to run as-is. Each is tied to a moment in the work: run `pr-discipline.md` before opening a PR, `pre-push.md` before every push, and `continuity-sweep.md` after any change to a fact that other surfaces cite. Each one takes under two minutes; each one exists because skipping it has a documented cost.

| File | What it is |
|---|---|
| [pr-discipline.md](pr-discipline.md) | Pre-open checklist for PR shape: one concern, the ~500-line split question, intent-tagged titles, feature-slug branches, the scope-forcing body template. |
| [pre-push.md](pre-push.md) | Verify-before-push: re-read the diff, run the cheapest covering check, confirm scope. Includes the change-type to check table. |
| [continuity-sweep.md](continuity-sweep.md) | After-change sweep: drift check (every citing surface matches the canonical source) plus completeness check (surfaces that should now reflect the change and do not). |
| [policy-to-controls.md](policy-to-controls.md) | Turn each line of an AI use policy into a control that runs and a record that proves it ran. Includes a table of common policy lines, the layer that enforces each, and which mechanisms ship in this kit. |
| [description-card-checks.md](description-card-checks.md) | Three manual checks on a folder of [description cards](../templates/DESCRIPTION_CARD_TEMPLATE.md): duplicate names, broken source links, stale dates. Checklist only, no script ships with it. |

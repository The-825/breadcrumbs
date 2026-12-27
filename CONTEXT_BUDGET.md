# Context budget

The line budgets for this repo's boot set, in one table, parsed by
`ci-kit/guards/guard_context_budget.py` on every run of `ci-kit/run_guards.sh`.
Over budget fails the build. The pattern and the reasoning behind it are in
[docs/context-budget.md](docs/context-budget.md); this file is the worked
instance of it, the numbers that actually bind here.

Raising a budget is allowed in the same PR that needs it, with a reason in the
Notes column. Shrinking one when a restructure lands is the ratchet: run
`python3 ci-kit/guards/guard_context_budget.py --report` to see the headroom
each file is currently carrying.

| File | Class | budget_lines | Notes |
|---|---|---:|---|
| `CLAUDE.md` | kernel | 228 | Binding rules plus the repo map. Reference detail routes to docs/. Raised from 220 to load `AGENTS.md` and to state how its decision list is kept current, and from 226 for the D-102 trial, whose lines leave with it. |
| `AGENTS.md` | router | 170 | Router plus one generated line per decision in force, loaded by every coding tool. Grows by a line per ruling; supersede old rulings before raising it. |
| `SESSION_STATE.md` | handoff | 90 | Rolling handoff; refreshed on checkpoint, never accumulated. |
| `llms.txt` | router | 153 | The agent-facing map. Route by problem, one line per destination. Raised from 130 to route the memory desk, the single-file templates, and the intake example, which had no route. Raised from 140 to route the second-family review, `/verify-change`, the principles pages and the system rubric. Raised from 144 to route the Drive Atlas starter, its guide and the working models. Raised from 149 to route the goal record, the stop switch, and the two checks for leaked keys and swallowed errors. Raised from 152 to route the household money toolkit. |

Not budgeted, deliberately: `README.md` (a reader lands on it by choice, it is
not attached to every session) and `kit.json` (machine inventory, read by tools
rather than loaded into a window). Routed docs are unbudgeted by design; the
discipline for them is reachability, not size.

# Source-to-action contract

> Assumes your office depends on at least one list, report, or action that is built from information arriving from somewhere else. This is a pattern-only worksheet from the book [*From Archivist to Architect*](https://the825.co/archivist-to-architect/); it is a document to copy and fill in, not software. Use made-up or role-level entries until your office has approved where real records may go.

Use this worksheet to trace one operational output backward to its source. Choose one output your office depends on and fill in every row.

| Contract field | Your answer |
|---|---|
| Data element | [ ] |
| Authoritative source | [ ] |
| Arrival method | [ ] |
| Refresh cadence | [ ] |
| Stable join key | [ ] |
| Expected type and accepted values | [ ] |
| Cleaning and normalization rule | [ ] |
| Permitted writer | [ ] |
| Human override or exception path | [ ] |
| Validation and freshness check | [ ] |
| Where will I get the expected list? | [ ] |
| Who investigates a missing or unexpected record? | [ ] |
| Staff list, report, or action produced | [ ] |

If any row is blank, you have found the next piece to design. The row about the expected list matters most when a run succeeds on the records it received but some records never arrived.

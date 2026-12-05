# Description card template

Assumes: Markdown, filled by hand, kept next to the report or number it describes. Template only, no tooling ships with it. The example is fictional and its file paths point to nothing real.

A report number travels without its rules. Someone sees "412 students this term" and cannot tell who owns it, what counts as one, which source it came from, or how to check it. The next person recounts from a different source and gets a different figure, and nobody can say which one is right. A description card puts the answers to those questions in one place, small enough that people actually read it.

It describes one count. The exercise in [Make a number explainable](../docs/practice/04-make-a-number-explainable.md) has you trace a single number to its source, and this is a reusable shape for keeping that answer. The [report catalog pattern](../docs/report-catalog-pattern.md) covers a whole library of counts.

## The card

```markdown
# <Report or count name>

**Purpose:** <one sentence: the decision or report this number feeds>
**Reporting period:** <the window, and how often it is counted>
**Owner:** <a role, not a personal name>
**Source of record:** <the one source that wins when sources disagree>
**Counting rule:** <what counts as one, and how often one thing may count>
**Search keywords:** <words a person would type to find this card>

## Where to verify the result

**Saved query:** <path or link to the exact query, not a description of it>
**Checked result:** <path or link to the output someone compared against the source>
**Rerun check:** <what to rerun, what must not change, and what to do if it does>
```

## How to fill each field

- **Purpose.** Name the one use the number was built for. A number built for a funder report can mislead in a staffing plan, and this line is what lets a reader see that.
- **Reporting period.** State the window and the cadence together, such as "fall term, one count per week." Say which day a week starts on if it matters.
- **Owner.** Use a role, so the card survives a job change. The owner answers questions and approves changes to the counting rule.
- **Source of record.** Name one source. If two sources can disagree, say which one wins and write the other one's name beside it.
- **Counting rule.** This is the grain. Write what one row means and when the same thing may be counted twice. Two or three short lines are enough.
- **Search keywords.** Include the words a tired colleague would type, including the wrong ones. Add the old name if the report was renamed.
- **Saved query.** Point to a file someone can run. A query pasted into chat is not saved.
- **Checked result.** Point to the output a person compared against the source by hand. If no one has done that yet, write `not yet checked`. Do not link an unchecked result as if it were checked.
- **Rerun check.** Say what to rerun and what must stay the same, then what to do when it moves. "Stop and read the note before reporting" is a valid answer; "investigate" is not.

If you do not know a field, write `not recorded` and name who can fill it. An invented value is worse than a visible gap.

## Filled example (fictional)

A made-up tutoring program, used only to show the shape. Nothing here is real data.

```markdown
# Weekly tutoring attendance

**Purpose:** Count unique students for a funder report.
**Reporting period:** Fall term, one count per week, Monday to Sunday.
**Owner:** Program coordinator, Maple Street Tutoring.
**Source of record:** Corrected sign-in register.
**Counting rule:**
- One record per student per session.
- One count per student per week.
**Search keywords:** attendance, unique students, tutoring visits, funder report, weekly count, sign-in register

## Where to verify the result

**Saved query:** queries/weekly_unique_students.sql
**Checked result:** results/fall-week-07-unique-students.csv
**Rerun check:** Re-import the register, then rerun the saved query. The unique-student count must not change. If it moves, stop and read the rejected-records note before reporting.
```

## Limits

A card says how a number is meant to be counted. It does not prove the number is right, and it does not approve publishing it. The person who owns the card still has to reopen the source and check the rows, then save the checked result.

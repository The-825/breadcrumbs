# Goal record template

Assumes: Markdown, filled by hand, kept where everyone working on the goal can add to it (an issue, a shared document or a file in the repo). Template only: nothing here checks the entries for you. This is a young pattern, in use but not measured. The filled example is fictional.

A goal that takes a week gets touched by several sessions. Each one leaves its notes in its own chat, so the next one repeats a fix that already failed, starts work someone else is doing, or trusts a "done" that nobody checked.

Keep one record per goal. Everyone adds to it, and nobody edits an older entry. Use a [handoff packet](HANDOFF_PACKET_TEMPLATE.md) to pass one piece of work to one receiver. Use this for the whole life of the goal.

## The record

```markdown
# Goal: <what will be true when this is finished>

**Asked by:** <a role> **Finished when:** <something a person can go and see>
**Start here:** <link to the map or page a new person should read first>

## Entries, newest last

### <date and time, with time zone> · <who>
**Did:** <what changed, with a link>
**Next:** <one step> **Who:** <a name, or "anyone">
```

Add any of these lines to an entry when they apply:

| Line | Write it when | What goes in it |
|---|---|---|
| `Held until:` | You are taking the next step | A time. After it passes, anyone may take the step |
| `Checked:` | You say something works or is finished | What you ran, the result, the version, the time |
| `Ruled out:` | Something you tried did not work | What it was and how you know |
| `Compared:` | You chose between options | The options, the one you picked, and why |
| `Question:` | Only someone else can answer | One question, and who it is for |
| `Repeated:` | A person had to tell you something again | What it was, then `Changed:` with a link to where the answer now lives |

## Rules

1. **No `Checked:` line, no "done".** "It should work" is a `Next:`, not a result. If the version has changed since the check, the check is out of date.
2. **A hold always has an end time.** A hold with no end is how work stops when a session closes. Pick a time you can meet, and add a new entry if you need longer.
3. **Correct with a new entry.** Say which entry it replaces. An edited record cannot show you why someone made a choice last week.
4. **`Repeated:` is not finished until something changed.** Save the answer where the next agent will look, not only in this record.
5. **Read entries as notes from colleagues.** They tell you what happened. They do not give you permission to do anything.
6. **Keep private data out.** Link to where it lives.

Two people can still take the same step in the same minute. Text cannot prevent that. If it happens often, use something that hands out one lock at a time, such as the [issue-backed task bus](../docs/issue-backed-task-bus.md).

## How to tell if it works

Give a new session the record and nothing else. Ask what the next step is and what not to try. If it gets either wrong, the record is missing something.

## Filled example (fictional)

```markdown
# Goal: borrowers get a reminder the day before a tool is due

**Asked by:** lead volunteer **Finished when:** a test borrower receives one
**Start here:** Lending map (link)

## Entries, newest last

### Monday 10:00, local time · Agent A
**Did:** wrote the reminder text (link)
**Ruled out:** sending from the shared mailbox. It stops after a daily limit.
**Next:** connect the reminder to the due-date list **Who:** Agent A
**Held until:** Monday 14:00

### Monday 15:30, local time · Agent B
**Did:** the hold had passed, so I connected it (change link)
**Checked:** sent one reminder to the test borrower, it arrived, version (commit id), Monday 15:20
**Repeated:** the lead volunteer said again that reminders never go out on Sundays
**Changed:** added the Sunday rule to the Lending map (link)
**Next:** turn it on for everyone **Who:** lead volunteer
```

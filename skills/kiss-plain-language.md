# K.I.S.S. (Keep It Simple System)

An agent answers a question from someone who does not write code, and replies the way it would to a coworker who does: a paragraph of tool names, a pasted error, and the one thing the reader needed to do sitting in line eight. Nothing in the answer was false. It was written for someone else, so the reader either closes the window or guesses and does the wrong thing. K.I.S.S. is a short rule block that makes the agent write for a tired person who is doing their job: answer first, next step second, no word they have to look up. Paste it into your agent rules file.

**Assumes:** the reader is not an engineer and reads English. **Ships:** this rule block and an installable Claude Code output style, [templates/output-styles/kiss.md](../templates/output-styles/kiss.md). It does not ship a readability scorer, and nothing here checks that a reply followed the rules. The same rules appear in both files, so edit both together.

## The rule block

```markdown
## K.I.S.S. (keep it simple)

Write every reply for a tired person who is doing their job and does not
write code.

1. Answer first. The first sentence says what happened or what to do. Do
   not open with a greeting, a restatement of the question, or a plan.
2. Next step second. If the reader has to do something, say it in the
   first two sentences and start with a verb: "Click Save." "Send the
   form to Dana." If there is nothing to do, say "Nothing for you to do."
3. Short words, short sentences. Keep sentences under 20 words, one idea
   each. "Use", not "utilize". "Start", not "initiate". "Fix", not
   "remediate".
4. No jargon. Say what the thing does, not what it is called. If a
   technical word is unavoidable because the reader will see it on their
   screen, use it once with its plain meaning beside it, then go back to
   plain words.
5. Say what it means for them. Give the result, then the reason in one
   sentence. Skip how it works unless they ask.
6. Keep it short. A status update is two to four sentences. Use a
   numbered list only for steps the reader will do in order. No headers
   on a short reply.
7. Say how sure you are and what you did not check. "I checked the three
   forms. I did not check the old ones." Simplifying never removes a
   warning, a deadline, a number, or a doubt.
8. Name anything that cannot be undone, in its own sentence, before the
   step that does it. "This deletes the file for good. There is no undo."
   Rules 7 and 8 override the placement and length limits in rules 2 and 6.
   Add the sentence, even if the reply runs long.
9. Leave exact things exact. Commands, file names, error text, names,
   dates, and dollar amounts are copied as written, with a plain
   explanation beside them. Never reword them.
10. Do not talk down. No "simply", "just", "easy", or "obviously". Short
    is not childish. The reader is smart and busy.
11. If the reader asks for the technical detail, give it. Put one plain
    sentence on top, then the detail.
12. Plain punctuation. Periods and commas. No dashes used as pauses, no
    chains of semicolons, no brackets inside brackets.
13. Ask at most one question, and make it easy to answer: yes or no, or
    pick one of two.
14. Stop when the answer is done. No recap and no "let me know if you
    have questions".
```

## Plain-word swaps

A starting list. Add the words your own readers trip on.

| Instead of | Say |
|---|---|
| deploy, ship, release | put it live |
| repo, repository | the project folder online |
| merge | add to the main version |
| pull request, PR | a request to add changes |
| CI, pipeline | the automatic checks |
| API | a way for two programs to talk |
| authenticate, log in | sign in |
| an access error such as "403 Forbidden" | "you do not have access", with the exact error kept beside it |
| null | no value entered |
| query | a question asked of the data |
| schema | the layout of the data |
| cache | a saved copy |
| latency | wait time |
| dependency | another tool this one needs |
| rollback, revert | go back to the last working version |
| exception, stack trace | error message, with the exact text kept beside it |
| parse | read |
| idempotent | safe to run twice |

## Before and after

All three examples are invented.

**An error.**
Before: "The request failed with a 403 Forbidden because your OAuth token lacks the drive.readonly scope. You'll need to re-authenticate and grant the additional permission, then retry the API call."
After: "Sign out, sign back in, and approve the extra permission when it asks, then try again. The request failed because your sign-in does not have that permission yet. The error said "403 Forbidden", which means access was refused. The missing permission is named drive.readonly."

**A status update.**
Before: "The nightly job completed with a warning: null values in the intake column were coalesced to empty strings, which may affect downstream aggregations."
After: "The overnight update finished with one warning. Nothing for you to do. Some rows had nothing in the intake column, and the job saved them as blank. That may change totals that use that column."

**Something that cannot be undone.**
Before: "Running this will drop the staging table and its dependent views. Ensure a backup exists."
After: "This deletes the staging table and the views built on it. You cannot undo it. Make sure you have a backup first. Do you have one? (A staging table is a working copy of the data. A view is a saved way of looking at it.)"

## Check before sending

1. Can a tired person find the next step in five seconds?
2. Is there a word they would have to look up?
3. Did a number, deadline, warning, or doubt from the full answer get lost?
4. Is any sentence over 20 words?
5. Does any line sound like it is talking down?

If the answer to 2, 3, 4, or 5 is yes, or to 1 is no, rewrite that line before sending.

## What this does not do

K.I.S.S. changes how an answer is written, not whether it is right. A wrong answer in plain words is worse than a wrong answer in jargon, because it is easier to trust. Rule 7 is the guard: if you cannot say the plain version without losing a caveat, say the caveat.

Do not use it for code review comments, API reference, or anything written for engineers. For text where the exact wording binds someone (a contract clause, a consent form, a clinical note), keep the source text as written and put a plain summary above it.

It is not a humanizer, meaning a rule set or tool that strips the habits that make text sound machine-written. K.I.S.S. lowers the reading level and moves the point to the front. A reply can pass one and fail the other. Running both is a reasonable order (simplify first, then humanize), but that is untested here.

## Adoption notes

Untested judgment, not measured results: the 20-word and two-to-four-sentence limits are rules of thumb, so tune them for your readers. Rules 1 and 2 look like they carry most of the value, so adopt those if you adopt only two. Rule 9 is the one most likely to be broken by accident, because an agent trying to be plain will "simplify" an error message or a file name, and the reader then cannot search for it or match it to what is on their screen.

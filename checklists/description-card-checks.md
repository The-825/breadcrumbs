# Description card checks

Assumes: Markdown description cards, one per reported count, kept in a folder next to the reports they describe, and a person who runs this by hand on a schedule. Checklist only. No script ships with it, so every check below is a manual read or a search you run yourself.

A card is only useful while it is still true. Cards fail quietly. Two cards end up with the same name and a reader opens the wrong one. A saved query gets moved and the card still points at the old path. A count stops being refreshed and the card still reads as current. Run these three checks on a schedule that matches how often your counts change, and after any rename or move of a report.

The card itself is the [description card template](../templates/DESCRIPTION_CARD_TEMPLATE.md). This page does not repeat its fields. It checks that the cards you filled in still hold up.

The example is fictional, from a made-up tutoring program. Its file names and dates point to nothing real.

## Check 1: duplicate keys

A reader finds a card by its name, so the name is its key. Two cards with the same name mean the reader opens whichever one the search shows first, and the other one goes unread.

- [ ] **List every card name in the folder.** Read the heading line of each card. Sort the list and look for any name that appears twice, including near-copies that differ only by case, a trailing "v2" or a date.
- [ ] **Open each pair and decide what it is.** The same count described twice should become one card, with the older one retired. Two different counts that share a name need two different names, so the name says which one a person is looking at.
- [ ] **Check the counting rules, not only the names.** Two cards may carry different names and nearly identical counting rules. If so, ask whether one of them is a copy that drifted.
- [ ] **Leave shared search keywords alone.** The same keyword on two cards is expected, since one word can lead to several counts. Only the name has to be unique.

Fictional example: the folder holds two cards both named "Weekly tutoring attendance". One counts sign-ins, the other counts unique students. Neither name tells a reader which. Rename them "Weekly tutoring visits" and "Weekly tutoring unique students", and move the old name into the search keywords of both so a search for it still lands somewhere.

## Check 2: broken source links

A card points at the places a person would go to check it: the source of record, the saved query and the checked result. If a pointer no longer resolves, the card still looks like proof and proves nothing.

- [ ] **Open every pointer on every card.** That means the saved query, the checked result and any file named in the rerun check. Open it, do not assume it. The source of record is often a name, not a path, such as "Corrected sign-in register". For a name, confirm the source still exists and still goes by that name.
- [ ] **A pointer that fails is a finding, even if the file exists elsewhere.** Find where it moved, fix the card, and note the old path in your sweep record so you can search for other cards that cite it.
- [ ] **Look for pointers that resolve to the wrong thing.** A saved query that exists but now counts something else, or a result file overwritten by a later run, is worse than a missing one. Once per sweep, run the card's own rerun check against the source revision the card names, and compare the output with the checked result. A difference is a finding to explain, such as a source that changed since, and not automatically a fault.
- [ ] **Treat `not recorded` and `not yet checked` as open items.** They are honest, but they are not links. Add each to your list with the owner role named on the card as the one to fill it.

Fictional example: the card for "Weekly tutoring unique students" names `results/fall-week-07-unique-students.csv`. After the program coordinator reorganizes the results folder by month, that path opens nothing. The check finds the file under a new month folder, the card is corrected, and a search for the old path turns up one other card that needs the same fix.

## Check 3: stale dates

A count that has not been rerun reads the same as one that has. The dates on the card are the only signal a reader has, so check them against how often the count is supposed to change.

- [ ] **Compare the last refresh to the reporting period.** A weekly count whose last refresh is more than one cycle old is stale, once you allow the owner's normal turnaround. The example below treats six weeks as clearly stale. A term count refreshed once, at the end of the term, is not. The reporting period on the card sets the horizon, so do not invent a single number of days for every card.
- [ ] **Check the source revision against the source.** If the card names the version or export date of the source the count was run on, look at the source now. A newer export means the count may no longer match.
- [ ] **Treat a missing date as stale until proven otherwise.** Last refresh is optional on the template, but a card without one cannot be called current, so for this check it counts as missing information to fix. Mark it unverified and ask the owner.
- [ ] **A stale card gets one of three outcomes.** Rerun the count and update the dates, retire the card because the report ended, or mark it stale on its face until the owner reruns it. Never leave an old date standing as if it were current.
- [ ] **Do not refresh the date without rerunning the count.** Changing the date alone makes the card lie in a more convincing way.

Fictional example: the card for "Weekly tutoring visits" says one count per week and shows a last refresh from six weeks ago. The reporting period says weekly, so it is stale. The coordinator reruns the saved query, compares the result against the register, saves the new checked result and updates both dates.

## Record the sweep

- [ ] **Write the outcome where the next person will find it.** For each card, one of: fixed (say what), retired, or "no findings". Say "no findings" explicitly when a card is clean, because silence reads as "not run".
- [ ] **Log what you could not fix.** A finding that needs the owner goes to the owner by role, with the card name, the check that found it and what you saw.

## Limits

These checks find cards that are duplicated, unreachable or out of date. They do not find a card that is current and wrong. A card with a live link, a fresh date and a counting rule that no longer matches how the count is done passes all three checks. That still takes the owner reopening the source and checking the rows, as the [template](../templates/DESCRIPTION_CARD_TEMPLATE.md) says.

A scheduled routine that runs the checks by script is a separate piece of work and is not part of this page.

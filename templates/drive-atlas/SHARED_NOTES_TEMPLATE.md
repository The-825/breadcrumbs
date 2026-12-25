# Shared notes template

Assumes: one Google Doc per project (or any page every agent can open), linked from the [project's map](MAP_TEMPLATES.md). Template only. Nothing checks that agents read it or write to it.

Each AI app keeps its own private memory. Tell Claude on Monday that Sam prefers text messages, and Codex emails Sam on Tuesday. Nobody can see what the other one learned, and you end up saying everything twice.

Give each project one page of notes that every agent reads before it starts and adds to when it learns something. Keep only habits about one app in that app's own memory.

**How it differs from its neighbors.** The [agent log](agent-log.example.csv) says what happened and who is next. The [facts record](facts.example.csv) holds claims with two sources. Shared notes hold what someone would otherwise have to ask you again.

## The rules

1. **What was decided comes first.** It is the part people need most.
2. **Add a line, with the date and who said it.** Quote the owner word for word. A summary drifts a little each time it is rewritten.
3. **Never rewrite or shorten an old line.** If it is out of date, add a new line that says so.
4. **Say who is speaking.** An agent's guess and the owner's decision must not look alike.
5. **Split it when it gets long.** Move lasting decisions to their own page and leave the dated notes here. If the two disagree, the decisions page wins.
6. **Cannot edit the page?** Save a new file in a folder called Agent notes, named with the project, the agent and the date. The next agent that can edit copies it in.
7. **Keep out** passwords, private records and anything from another area.

## Copy this

> # Lending | Shared notes
>
> You are here: [World](https://drive.example.com/world-map) > [Tool library](https://drive.example.com/tool-library/atlas) > [Lending](https://drive.example.com/tool-library/lending-map) > Shared notes
>
> Working notes. Check anything that may have changed. Add lines, do not rewrite them.
>
> ## What was decided
>
> - 2026-01-14, Priya: "The late fee is $2 a day. The app is wrong, not the policy."
> - 2026-01-15, Priya: "Text people first. Only email if they don't answer in two days."
>
> ## How we work
>
> - 2026-01-12, Sam: "Don't lend the table saw until I've changed the blade."
> - 2026-01-19, Sam: "New blade is in. The table saw can go out again." (Replaces the line above.)
>
> ## What cost us time
>
> - 2026-01-14, Codex: the loan sheet can be a day behind the return desk notes. Check both before you call a tool overdue.
>
> ## Still open
>
> - 2026-01-15, Claude: should a member with two overdue tools get one message or two? Waiting on Priya.

## Test it

Give a fresh agent the project map and nothing else. Ask it something you have already answered once. If it asks you again, either the note is missing or the map does not lead to it.

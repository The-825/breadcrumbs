# Drive at the center: any agent, one shared memory

> **Assumes** Google Drive for documents and records, GitHub for code, and at least one AI assistant that can open your Drive. **What ships:** the Home page, maps, shared notes, facts record and agent log in [templates/drive-atlas/](../templates/drive-atlas/README.md), with a checker. **What does not:** the connections themselves, or anything that copies files for you. You set those up in each product. Product details were read on 2026-12-24 and are linked, because they change.

You ask Claude about a project on Monday, ChatGPT on Tuesday and a coding agent on Wednesday. Each one starts from nothing, because each vendor's memory stays with that vendor. You become the messenger, pasting the same background into three windows.

The fix is to stop keeping the shared memory inside any agent. Put it in a place you own that all of them can open.

**Why Drive, and not GitHub?** Because the test is whether *any* agent can reach it from the app you already use it in. Claude, ChatGPT, Grok, Gemini and others offer a Drive connection inside their ordinary chat. You keep each one for what it does well, with its own features and history, and they all read the same files. Swap one out next year and the memory stays. GitHub still matters, for code and its tests. It should not be where someone has to go to find out what you decided about a caterer.

This is the shape of my own setup. The example on this page is invented. I have not found a test of this exact layout, so the last section shows how to try it on your own files.

## The whole system on one screen

```mermaid
flowchart TD
    P["You: decide, approve, change direction"]
    subgraph D["Google Drive: the shared center"]
        H["Home: purpose and what comes first"]
        A["Atlas: the projects, and which source answers which question"]
        M["Project map: plan, status, decisions, folders"]
        L["Shared notes and working files"]
        F["Facts record: source, date, owner"]
        G["Agent log: who did what, who is next"]
        H --> A
        A --> M
        M --> L
        A --> F
        A --> G
    end
    subgraph R["GitHub: the code"]
        C["Copy of the Atlas"]
        PR["Pull requests and checks"]
    end
    P <--> H
    D <--> C1["Chat apps: Claude, ChatGPT, Grok"]
    D --> C2["Read-only apps: Gemini"]
    C2 -- "a row to paste" --> P
    D <--> C3["Tools that take a Drive server: Antigravity"]
    A -- "copied after each change" --> C
    C --> C4["Coding agents: Claude Code, Codex"]
    C4 --> PR
    PR -- "link goes in the log" --> G
```

Each kind of thing has one home:

| Kind of thing | Lives in | Why there |
|---|---|---|
| Purpose, plans, policies, guides | Google Docs | You can read and edit them on a phone |
| Facts, logs, lists | Google Sheets | One row per entry, easy to add to, easy to check |
| Maps: world, Atlas, one per project | Google Docs, with the Atlas also kept as JSON in the repo | The Docs serve chat apps that cannot open JSON. The repo copy serves scripts and agents that only see code |
| What was decided and learned | One shared notes Doc per project | Every agent reads it, whichever company made the agent |
| Ideas that are not work yet | A whiteboard folder, one file per idea | Nobody mistakes an idea for approved work |
| Code and its tests | GitHub | Every change is reviewed and reversible |
| Old versions | An Archive folder | So nobody opens one by mistake |

## The six paths agents take

Agents in this system almost never talk to each other directly. They leave work where the next one will look.

### 1. Finding: Home, Atlas, project map, file

One map for everything either stays too thin or grows until nobody reads it. So there is one small map per level, and each holds only enough to reach the next:

| Level | What it holds | Example |
|---|---|---|
| World map | Your areas, and nothing about what is inside them | Tool library, household |
| Atlas, the area's map | That area's projects, one sentence each | Lending, booking app, spring fair |
| Project map | Links to the plan, the live status, decisions, folders and code | Lending |
| Folder, then file | The work itself. No map needed, open it or search by name | The loan sheet |

An agent that knows its area opens two maps, the Atlas and the project's. Maps hold no dates or counts, because those change. If a map and a file disagree, the file wins and the map gets fixed. [The map templates](../templates/drive-atlas/MAP_TEMPLATES.md) say what earns a line on each level.

Some tasks are a question instead of a project. For those, the agent matches a **topic**. A topic names the question, the one source that settles it, how much of that source to read, and a second place to check.

"How much to read" matters more than it looks. An agent that searches a sheet for "ladder" sees one row saying it was borrowed. The return is three rows down. "The whole Open loans tab, not a search result" prevents that answer.

### 2. Writing back: one row, and one note

What happened goes in the log. What you would otherwise have to say again goes in the notes.

When an agent finishes, stops or gets stuck, it adds one row to the agent log: what happened, the link that proves it, who is next and what they should do. It never edits an old row. Two agents adding rows rarely get in each other's way. Two agents editing one paragraph do.

If the agent learned something that lasts, such as a decision you made or a trap in a file, it adds a dated line to the project's [shared notes](../templates/drive-atlas/SHARED_NOTES_TEMPLATE.md), in the words of whoever said it. An agent's own memory is the wrong place, because the next agent may come from another company and cannot see it.

Some assistants can read your Drive but not write to it. Those hand you the finished row, and you paste it in. That is still one paste instead of retelling the story.

### 3. Agent to agent: through the log

When you or an agent hand work over, put the project map's link in the request itself. A rule set up weeks ago is easy to miss. A link in the message is not.

The next agent reads the newest row for the goal and continues. No one retells the story. It works across vendors because a spreadsheet row does not care who wrote it.

```
Send January overdue reminders
  Jan 14 09:10  Claude  listed four overdue tools             next: Codex, check the return desk notes
  Jan 14 11:30  Codex   the ladder came back, so it is three  next: Priya, approve the drafts
  Jan 15 10:20  Priya   approved and sent                     done
```

That second row is why a second agent is worth having. It checked a different source and changed the answer.

### 4. Drive to GitHub: a copy, in one direction

Coding agents often start inside a repo with no Drive connection. So the Atlas is kept as a JSON file in the repo too, and the agent reads it there. Change the Doc in Drive first, then the file, in the same sitting. The copy only ever goes from Drive to the repo. If both sides could be edited, you would have two maps and no way to tell which is right. `atlas.py check --page` tells you when their links differ.

### 5. GitHub to Drive: a link, not a paste

Code work ends as a pull request, a proposed change that gets reviewed before it goes in. The log gets its link, never the code. Anyone reading Drive can see that the work landed and open the proof.

### 6. Agent to you: one decision, ready to make

Some rows end with your name: a payment, a message to someone outside, two sources that disagree. The agent brings one question with its recommendation. Your answer goes in the log as its own row, so the next agent does not ask again.

## How each agent connects

Every row points at the maker's own page. Where a product can only read, it still belongs here, because it answers from the same files.

| Agent | Path to Drive | What to know |
|---|---|---|
| Claude | The [Google Drive connector](https://claude.com/docs/connectors/google/drive) | It searches, reads and creates files. It may not be able to rename, move, share or trash a file it did not create. Editing the inside of a Doc, Sheet or Slides file needs the separate connector for that type |
| ChatGPT | The [Google Drive app](https://help.openai.com/en/articles/10929079-google-drive-app-and-setup-in-chatgpt) | Docs, Sheets and Slides work through the same app. What it can change depends on your plan, workspace settings and Google permissions |
| Grok | The [Google Drive connector](https://docs.grok.com/grok/connectors/google-drive) | It searches and reads. If you allow the optional write permission, it can also create, change and trash files across your whole Drive, so decide whether you need that |
| Gemini | The [Google Workspace app](https://support.google.com/gemini/answer/15229592) in Gemini | It finds and summarizes Docs, Sheets, Slides and PDFs. It cannot manage files, or open anything outside those types. Give it the readable Atlas page, not the JSON |
| Muse | [Connectors](https://www.meta.com/help/superintelligence/1687253048996149/) in its settings | You can also have it build a custom one. Meta's page does not say what its Google connection can do in Drive, so test it before you count on it |
| Antigravity and other apps that accept MCP servers (MCP is a common way to plug a tool into an agent) | Google's own [Drive MCP server](https://developers.google.com/workspace/drive/api/guides/configure-mcp-server) at `https://drivemcp.googleapis.com/mcp/v1` | Google's guide asks for two permissions: read everything (`drive.readonly`), and create or change only files opened or shared with the app (`drive.file`) |
| Claude Code, Codex and other coding agents | The Atlas copy in the repo | Enough for most code work. They can also add tool servers ([Codex settings](https://learn.chatgpt.com/docs/extend/mcp)). Try one read before you rely on it |
| A scheduled job | The Drive API, with its own sign-in key | Google can [notify an app when files change](https://developers.google.com/workspace/drive/api/guides/events-overview). Start by running the copy by hand. Automate it once the map has settled |

Three habits make this hold together:

- **Sign in with the right account.** If you keep work and personal drives, name the account in each topic's `opens_with`. An agent on the wrong account reports "not found", which reads like "does not exist".
- **Give the least access that works.** Reading widely and creating new files covers most of this. Adding a row to a log you made yourself can need more: a Sheets connector, or sharing that one file with the app. If you would rather not grant it, have the agent hand you the row.
- **Test the write path, not only the read path.** Ask each agent to add one test row to the log before you depend on it. Connectors differ on what they can change, and the limits move.

## Two examples from other kinds of work

**A family planning a move.** Home says the move is June 1 and who decides on money. The Atlas has a topic "What have we been quoted?", pointing at the quotes sheet and, second, at the emailed PDF. One agent collects quotes. Another notices that one quote leaves out stairs, marks that fact *Conflict*, and hands it to the parent who decides.

**A small bakery.** A topic "What is in the walnut loaf?" points at the recipe book, whole page, and second at the supplier's label. The label changed after the recipe was last checked, so the checker flags the entry the next time it runs with Drive's modified times. Until a person rereads the label, the agent says it does not know what is in the loaf. For a question about allergies, that is the right answer.

## Where this breaks

- **The purpose page exists and nothing points to it.** Agents then build something reasonable that is not what you meant. The checker refuses an Atlas with no `purpose` link for this reason.
- **Several files say "start here".** Keep one Home, and have everything else link up to it.
- **A correct-looking date.** The checker compares dates. It cannot tell that a summary was wrong on the day it was written.
- **Text that gives orders.** A shared file can carry instructions planted by someone else. Google's guide [warns about this](https://developers.google.com/workspace/drive/api/guides/configure-mcp-server) for Drive. Agents should treat everything they read as information, and sending, paying, publishing and deleting should wait for you.
- **A name in the log is a claim.** Anyone who can edit the sheet can type "Codex". Keep edit access small, and follow the proof link when it matters.
- **A map that tries to be the record.** Someone adds "12 tools overdue" to the project map, and next week it is wrong. Link to the sheet.
- **A project nobody mapped.** The checker reads the lines that are there. It cannot tell you one is missing, so the [weekly map check](../templates/drive-atlas/MAP_TEMPLATES.md#check-the-maps-every-week) looks for project folders with no line.
- **Areas leaking into each other.** Work, home and a client each get their own Atlas. They may link to each other. They do not share contents.

## Try it in one sitting

1. Copy the [starter](../templates/drive-atlas/README.md) and write Home.
2. Make a map and a notes page for one project, and add the five questions you answer most often as topics.
3. Ask two different assistants the same question, each in its own app. If they open different files, fix the topic, not the agent.
4. Give one agent a small task and have a different company's agent finish it, using only the log.

If step 4 works without you explaining anything, the shared memory is real.

The rules that decide what agents may do inside this system are in [the working models](working-models.md).

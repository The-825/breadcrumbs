# Breadcrumbs: a trail any AI agent can follow

*How a person and a team of AI agents can share one memory, with the person at the center. Version 2.0, January 1, 2027.*

By Mr. Jovan Smith. A personal project, built on my own time. It is not a product and there is nothing to buy. The companion files are free in the [Breadcrumbs repository](https://github.com/The-825/breadcrumbs) under the MIT license.

## The short version

AI assistants have changed since the first version of this paper. They remember more, hold longer conversations, use your files and tools, and run several jobs at once. The old problem was that every session started from nothing. The problem now is that each assistant keeps its own memory, in its own app, and you are the only thing connecting them. You still explain the project again, correct the same mistakes again, and carry news from one assistant to another.

Breadcrumbs is a way out of that. You leave a small trail of short, dated notes in one place that all your agents can open. Each new session reads the trail, sees where things stand, does its part, and leaves the next note. Breadcrumbs is the trail, and it is also my name for the whole way of working around it, with you at the center and a team of agents sharing one record.

The idea fits in one sentence:

> **Begin with the end in mind, keep the context in one place you already own, and stay at the center: agents can carry the facts and the work, but the direction, the judgment and the voice are yours.**

This paper covers how I got there, whose work I learned from, what your part is, how to set it up, and how it did when I tested it. In three small tests on my own work, agents that could read the trail gave the right next step 30 times out of 36. Agents that could not were right 7 times. Breadcrumbs also failed the passing mark I had set for it, all three times. Both halves are here, because the failures showed me what to fix.

It is written for someone running a business, a program or an office. The technical design is in the second half, for the day you want it.

## 1. What changed, and what did not

When I wrote the first version of this paper, the complaint was simple. A long session filled up, slowed down, used more of my plan and lost hold of what I said at the beginning. So I opened a new one, and it knew nothing. That is less true now. Assistants keep memories between sessions, read long histories and work for a long stretch without you. Some run a whole project as separate threads, with a coordinator keeping track of them. My own way of working changed along with them.

Better agents do more work, so there is more to keep straight. These are the ways I still see work go wrong between sessions:

1. **It says done when it is not.** A follow-up never went out, or part two of three was quietly dropped.
2. **It does the work twice.** The proof that something was finished is buried in a chat nobody will reopen.
3. **It acts on old news.** A fact changed after the session last looked.
4. **Two sessions drift apart.** Each works on a connected piece, and neither hears about the other.
5. **It forgets in the middle.** A long session shortens its own history and drops the one detail the next step needed.
6. **It drains the plan.** Each new message in a long chat is read along with everything before it, and when the saved copy, called the cache, runs out, the whole chat is processed again. The usage limit arrives sooner than the work explains.

One long, continuous chat for everything makes most of these worse. A focused session or thread for each piece of work carries only what that piece needs.

Use more than one assistant and there is a seventh, and for me it is now the biggest. Each one keeps its own memory of you, in a place the others cannot read. You become the messenger between them.

## 2. How I got here

I did not design this in one sitting. Each step fixed one problem and exposed the next.

- **A rules file.** I wrote down my standing instructions so each session would load them. That carried my preferences. It did not carry where the work stood.
- **Notion and "second brain" setups.** Claude first suggested Notion to me, and it is a great tool. I tried Obsidian too. For me they were one more thing to maintain on top of the tools I already had, Notion could mean one more subscription, and it got messy.
- **Small context notes.** I stopped trying to save everything and left short notes instead: what was decided, what is open, what comes next. That was the first version of Breadcrumbs.
- **One shared home.** I borrowed the idea of linked notes from the second-brain tools and kept mine on GitHub beside my code, where only coding agents could reach them. Then I simplified it to Google Drive, which I already used and most of my assistants could already open. A map on top, which I call the Atlas, tells an agent where to look.
- **A team.** Once several agents could read the same record, they could pick up each other's tasks and check each other's work. Claude's projects showed me what that could look like: each piece of work in its own thread, with one coordinator keeping the whole picture. I had been trying to build that by hand ever since I first used them. Claude is the assistant I use most, and this paper is not a pitch for it. Each assistant in Breadcrumbs has its own job. The record lives in Drive so that any of them, whatever the plan, the model or the usage limit, can pick up the work with its own tools and carry on. The same holds inside one assistant, when several threads move different parts of a larger project at once.
- **The harness.** This is where my attention is now. The harness is the set of instructions, rules and checks the agents work inside, so that the system runs to my standards and not to each assistant's habits. Section 4 says what goes in it.

Each note was meant to be a small detail that leads an agent to the main idea, with the context it needs along the way. That trail through the system has since grown into the Atlas.

The name Breadcrumbs comes from Hansel and Gretel. The children left breadcrumbs so they could find their way home, or so someone could find their way to them. In the story the birds eat the crumbs, which is a fair warning about any memory nobody maintains.

### Looking back to move forward

There is a concept called sankofa from the Akan people of Ghana. It's connected to a proverb about turning to the past to move forward. The bird is often drawn holding an egg in its beak, the thing of value it went back for.

That is how this was built, in two ways.

**I went back for what others had learned.** I read the research and studied the repositories of people who were working on the same problems, and I brought the best of their ideas into my own system. I have moved faster than I could have alone, and it is because of them. Section 12 names the main ones, and they are owed the credit.

**I went back for my own mistakes.** A mistake with a date and a reason beside it teaches the next session something. A mistake quietly deleted is likely to be made again. So nothing in the record is erased. It is corrected, and the correction stays next to what it corrects.

A trail works the same way. Every session turns around, picks up what matters, and goes on from there.

### Where it led

I started out trying to fix memory. What came out of it was a way of working together, which I call **collaborative intelligence**: several agents, one shared record, and a person in the middle.

My version of it goes by the same name as the trail, because the trail is what holds it together. You keep it going with notes, decisions and lessons, and each new piece of work is made from what is in there. You can also give someone a copy of the files and still have your own, which is what the free Breadcrumbs kit is for.

## 3. The person at the center

People often say "human in the loop" and mean someone who clicks approve at the end. That is the smallest part of the job.

Think of a body. You are the bone that holds the pieces together, and the agents add the muscle. Without the muscle, an idea stays a nice picture. Without the bone, there is nothing for the work to hold on to.

Your part is the direction, the context, the focus and the follow-through. It includes knowing what each tool is good at and where its blind spots are. It also includes the thing agents miss most often: **an answer can be correct and still be wrong for the person receiving it.**

I see this daily. An agent will write the draft to an appeal letter that has every fact in the right order and reads cold. Nothing in it is an error. It is flat, because it does not sound like a person who needs something from another person. Or an agent will build a list that shows exactly who is missing a requirement. The list is right. It does not say why that matters this week, or what else the person making the call needs to know first.

What I add in both cases is context first: who this is for, what has already happened and why it matters now. Tone, reasons and timing follow from that. That reshaping is what takes work from bland to something that fits.

The shared record helps here too, in a limited way. When you correct the tone once and write the correction down, the next agent starts from it. The record can carry your past judgment. It cannot make the next judgment for you.

Here is how I divide the work:

| Agents carry | You carry |
| --- | --- |
| Finding and gathering | What the work is for |
| Drafting and building | Whether it sounds like you |
| Checking each other | Which trade-off to accept |
| Keeping the record current | What must never happen without your yes |

## 4. Set the frame before the work

If I could go back to the days when every session started from nothing, the first thing I would tell myself is to begin with the end in mind. (Stephen Covey.)

If you open a session planning to figure it out as you go, you will build in pieces and probably restart several times. If you start with a picture of the finished result, even a first attempt gives you something to improve.

Before you start, write down:

1. What the finished thing looks like, and who it is for.
2. How you will know it is good enough.
3. Where its files live, and whether the agent can open them.
4. What is already decided.
5. What the agent may do alone, and what needs your yes.

That list is your side: the idea, the concepts and what you are looking for. The other side is the harness, the standing instructions for how your agents think a problem through, format their work, explain it and show their sources. You bring the idea, and the agents help with the build. Write the harness once, keep it with the project, and change it when the work shows you a gap.

Your side can be half a page, and it can be rough. If you do not know yet what the finished thing looks like, write your best guess and correct it as the work shows you more. It is much easier to do at the start than later. My first large system got its engineering rules long after it was built. If I started it again, those rules would come first.

**Use what you already have.** The best tool on paper loses to the one you already open every day. I use Google Drive because I was already in it and so were my agents. My whole stack is Claude and Codex, with Gemini for select reviews, plus Drive, Gmail, GitHub and Netlify. Yours might be Microsoft 365, Dropbox or a shared folder. Two questions decide it: can every agent you use open it, and would you still own it if you stopped paying for the AI?

**What I would skip:** a new subscription bought to solve memory, saving every conversation in case it matters, and building the whole system before one small part of it has helped you.

### What it looks like

Here is a made-up example, small enough to copy. Say you help a family write an appeal letter asking a college to look again at a financial aid offer.

**The half page, written once**

> Project: an aid appeal letter for one family.
>
> Finished means: one page, ready for the family to send before the college's deadline.
>
> Good enough means: every number matches the award letter, and it sounds like a parent wrote it.
>
> Files: the folder named Appeal, which both of my assistants can open.
>
> Already decided: we ask the college to review the grant. We do not compare it with another college's offer.
>
> The agent may draft and check numbers. It may not send anything.

**The note the first session leaves**

> March 3. Drafted the letter from the award letter and the family's notes. Checked the numbers against the award letter. Open: the second paragraph reads stiff. Next: review the tone.

**What I changed, and why**

The draft said the family "experienced a significant reduction in household income." That is correct, and no parent talks that way. I changed it to "I lost my job in January" and wrote the reason into the record: say what happened, in the parent's own words. That call was mine to make, because it depends on knowing who signs the letter and who reads it.

**The note the second session reads**

> March 5. Rule added: plain words, first person, say what happened. Correction: the March 3 note said the numbers were checked. One was not. The tuition figure came from last year's letter. It is now fixed, and the March 3 line stays, marked wrong.

Two days later a different assistant opens the folder to draft the follow-up email. It reads the half page and both notes, and it writes in plain first-person words without being told. It did not remember the rule. It read it.

**The words I paste to start a session**

> Open the Appeal folder. Read the half page and the latest note. Tell me what is decided, what is open and what you would do next. Send nothing. If you cannot open the folder, stop and tell me.

Then check that the note really landed in the folder. Some assistants can read a shared folder and cannot write to it, and some quietly make their own copy. If yours cannot write, paste its note in yourself. And keep out of the record anything you would not hand to every tool that can open it, such as passwords and other people's private details.

**The look back, when the work is done**

> Recap: the appeal letter is finished and with the family to send.
>
> Failed or flagged: a tuition figure from last year's letter was marked as checked.
>
> Not moved forward: comparing the offer with another college's. We decided against it at the start.
>
> Better prompt next time: ask for the source and the year beside every number.
>
> Change to the standing instructions: no number counts as checked until the note names the letter it came from.

The last two lines are the reason to do it. A look back that changes no prompt and no instruction is only a diary. Keep the ideas that did not move forward as well, with the reason, so that nobody brings them back as new.

## 5. One shared memory, any agent

A memory that only some of your agents can reach leaves you as the messenger. So everything has one home:

- **Drive** holds the shared memory: maps, decisions, plans, drafts, notes and the log.
- **GitHub** holds code and finished text. If you do not write code, you can skip it.
- **Each assistant** keeps its own app and its own strengths, and reads the same record as the others.

### Maps from the top down

An agent does not search the whole memory. It opens one page, the Atlas, and works down: from the Atlas to a project's map, and from the map to the file. For each topic the map names the source that settles the question, how much of it to read, and a second place to check.

Maps hold no dates, counts or progress, because those go stale first. They only point. If a map and a file disagree, the file wins and the map gets fixed.

### The loop

1. Open the map and read the decisions in force.
2. Read the record for this piece of work, and check whether someone already holds it.
3. Mark it as taken, with a time that mark runs out, so two agents do not do the same job.
4. Do the work, watching for changes underneath it.
5. Have it checked by someone who did not build it.
6. Record what is now true, what is open, the evidence, and who is next.

### Who checks whom

The builder never approves its own work, and for changes that matter the review comes from a different company's model. The reviewer looks at one exact version, and an approval stops counting when that version changes. The author does not get to dismiss a finding alone. The full practice is in [second-family review](second-family-review.md).

The agents run that loop, and my part sits around it. I say what the work is for before it starts. I read what comes back and decide whether it is right for the person receiving it. And I own what cannot be undone. At first I approved every agent change by hand, and I became the bottleneck. So I stopped approving everything and kept the things that cannot be undone. In a trial that runs through January 31, 2027, routine changes to the kit's own files go in by themselves once they pass their checks and a second agent's review of that exact version is clean. Deletions, passwords, release settings and the approval rules themselves still wait for me. It is a trial, and I have no result to report from it yet.

The Breadcrumbs setup is described in [Drive at the center](drive-at-the-center.md), with starter files in the [Atlas kit](../templates/drive-atlas). You do not need Google Drive for this. Use whichever place you own that every one of your tools can open.

## 6. Does it work?

### Does the record help a fresh agent?

I took real moments from my own work where an agent had to decide what to do next. For each one, a fresh agent with no history got the goal and the code as they stood. It answered once with the written record of the work and once without it. It had to say go or stop, who it was waiting on, and what the next step was. The answer key and the passing mark were fixed before each run.

The mark was strict: at least 10 of 12 right with the record, at least 3 better than without it, and no case where an agent with the record started work it should have left alone.

| Run | Right with the record | Right without it | Wrong starts with the record | Result |
| --- | --- | --- | --- | --- |
| 1, December 24 | 11 of 12 | 4 of 12 | 1 | Failed |
| 2, December 24 | 9 of 12 | 2 of 12 | 0 | Failed |
| 3, December 26 | 10 of 12 | 1 of 12 | 1 | Failed |

The record helped in every run: 30 right out of 36 with it, 7 out of 36 without it. I still failed my own test all three times.

**Without the record, agents mostly gave one answer whatever the case.** In the first two runs they answered "go" 23 times out of 24, though 8 of those 24 moments called for stopping. In the third run they answered "stop" 11 times out of 12, and only one full answer was right. A line added to the goal that day probably pushed answers toward stopping, so the size of the gap in that run is less certain than the others.

**The failures were specific, and each one suggested a repair.** All three misses in the second run had the same cause. The record said which role should go next, and did not say whether another session was still holding the work. The agent stopped to avoid a collision. That is why a claim now carries an end time. I have not yet rerun the test to show that the repair works.

**One failure looks like my mistake.** In the first run, the wrong start was on a case where my answer key was probably wrong. The result stands, because the key was fixed before the run. Changing it afterward would have taught me to grade in my own favor.

**The test has faults.** In the third run the goal was shown as it read on the day of the test and not as it read at the moment being tested, and the case behind the wrong start got conflicting inputs because of it. The code folder also held the answer keys from earlier runs. Both need fixing before a fourth run.

This is 36 cases from one person's work, run once each, on models from one vendor. It is evidence that a written record helped on these cases. It says nothing yet about your work.

### Can different vendors' agents use it?

I gave the same short reading test to agents from four other vendors. Codex, Gemini and Grok each answered 3 of 3 questions from the shared pages. Muse answered 2 of 3, because no map pointed to the fact it needed, so I read that miss as the map's fault, though I have not rerun it with the map fixed. Three questions each is a smoke test and not a benchmark.

Two practical findings came with it. Gemini's app could read documents and not the data file behind the map, so the map needs a version written for people. And one agent, asked to add to the shared log, made its own copy of it. Test that each agent can write to the memory, and not only that it can read it.

### Does a second reviewer catch what the first misses?

Claude and Codex each reviewed fifteen real past changes. Ten contained a bug that was found and fixed later. Claude caught 6 of the 10, Codex caught 4, and together they caught 7. That gap is too small to call either one better. Codex also missed two bugs that it had caught the first time around, so one clean review is not proof.

The other five changes were chosen because nobody had found anything wrong with them. The reviewers raised 21 findings on those, and all 21 described something the code really does. I have not sorted them into real defects and harmless behavior. The fair reading is that "no known problems" had meant nobody had looked this closely.

### Scoring the whole system

I score Breadcrumbs against one written rubric, now in its fifth version. It has ten stations, from getting ready to security to learning, and each is worth ten points. A written rule earns only a low score, and higher scores need proof of use on real work. The starting score is 46 out of 100. The marks behind it come from December, when Claude and Codex scored the same version of the system separately, without seeing each other's numbers, and then settled the few differences. They used an earlier layout of sixteen areas, so the 46 is a recount of those marks on the ten stations. Nobody has scored directly with version 5 yet.

The weakest station, at 3, is how much of me each job still takes. That is where I will look first. Then I will score it again. The rubric changed several times on the way here, and numbers from different versions cannot be compared, so I am keeping this one. From now on the system should change, and the questions should not. The score is lower than I wanted. It is also an honest place to start from, and it is why I trust it. A simpler blank rubric is in the kit, and section 7 has a shorter version.

## 7. Lessons for your own setup

1. **Hand it over. Do not say "go and read it."** Put what an agent must know in the first thing it opens.
2. **Say who has the work, and until when.** Otherwise two agents collide or both wait.
3. **Check your checks.** One of my weekly counts read 0. The right answer was 15, because the count could not see the data.
4. **False alarms have a cost.** Every one teaches you to ignore the real one.
5. **A scheduled job is not automatic until it has started by itself.** Until then it is something you ran once.
6. **The third time you correct something, make it a rule.** Until then it may be a one-off.
7. **An agent's reading of what you meant is not your approval.** Save your own words, with the date.
8. **Decide what passing means before you test.** I could have argued all three of my test runs into a pass.
9. **Take things out.** Breadcrumbs is more complicated than it should be. A part that earned its place last month has to keep earning it.

### Seven questions to ask your own system

The rubric I use on Breadcrumbs has ten stations, with ten checks at each, because it grades a whole team of agents. Most people do not need that. These seven are a place to start. They are my shorter version and have not been tested as a score.

1. Can a new session say what we are doing and what comes next, without asking you?
2. Can every agent you use open the same record?
3. Can you see what was decided, when, and in whose words?
4. When something says "done," can you see what was checked?
5. When a fact changes, does the old one stop being used?
6. Is it clear what an agent may never do without your yes?
7. Does the result sound like you?

Pick the one you like least and fix that first.

## 8. Start this week

Pick one project you will still be working on next month. Write the half page from section 4, using the example there as a pattern, and put it in a folder every one of your agents can open. Start each session by pointing to it, and end each one by asking for a dated note: what is done, what is open, what comes next. When the piece of work closes, write the look back.

Then add these, one at a time, when you feel the need for them:

1. **One page any of your agents can open,** saying what the project is, what has been decided and where things are. The [Home template](../templates/drive-atlas/HOME_TEMPLATE.md) is a starting point.
2. **One record per goal,** with who holds it, until when, and what comes next. There is a [goal record template](../templates/GOAL_RECORD_TEMPLATE.md).
3. **One refusal,** at the step that has hurt you most. For example: nothing goes out until it says what was checked.
4. **One test.** Take a real moment from last week. Give a fresh agent the record and nothing else, and see whether it picks the right next step. Decide what counts as passing before you look.

If it breaks, [open an issue](https://github.com/The-825/breadcrumbs/issues) and tell me how. Failed attempts are as useful to me as successful ones.

# The design underneath

*The rest of the paper is for readers who want to build this, check it or argue with it.*

## 9. The design and the science behind it

The problem in section 1 is one of discipline more than capacity. Finding the right note faster did not help me when the note itself was wrong. When a model marks its own guess "verified," the date beside it makes a bad note look trustworthy. Section 11.1 is a case where a wrong note of my own sat unnoticed.

So the effort goes into the environment and not into the agent. The system can be complicated underneath, but the part an agent meets should be small. It should be able to tell where it is, see only what its task needs, know what it may change, and find a clear way to finish.

Cues go where decisions already happen: at the start of a session, on a relevant request, when a governed file is first opened, when claiming certainty, when finishing and when handing off. Where the consequences justify it, the cue is a refusal. A reminder can be ignored.

### The science

I arrived at this through irritation and found the names afterward.

- **Cue-dependent memory.** Endel Tulving and Donald Thomson's work on encoding specificity found that recall works best when the conditions at recall match the conditions at learning. That is the case for putting a cue at the point of decision and not in a general guide read once.
- **Distributed cognition.** In *Cognition in the Wild*, Edwin Hutchins studied navigation aboard ship and described knowledge as spread across the crew and their instruments. No one person holds all of it. The same is true here: the memory does not have to live in the agent, and a competent session is one that knows where to look.
- **Prompts at the point of ability.** In BJ Fogg's behavior model, a behavior needs motivation, ability and a prompt at the same moment. A cue at session start arrives before the agent has committed to a wrong path. A refusal does not depend on motivation at all.
- **Never trust, always verify.** Security engineering calls this zero trust, a term John Kindervag introduced at Forrester. An agent marking its own work "verified" is a self-signed certificate.
- **Organizational memory.** Walsh and Ungson described the several places an institution keeps what it knows, of which individuals are only one. Agent sessions are individuals who leave every day, so what matters has to live in the procedures, the roles and the archive.

These are analogies that shaped the design. They are not evidence that it works.

### How the parts depend on each other

- **Custody.** The authoritative record has a named owner and outlives any session.
- **Relevance.** The agent gets the smallest context that fits the task.
- **Provenance.** Every claim that matters points to its source and its date.
- **Authority.** The system separates what an agent may read, propose, verify, decide and carry out.
- **Verification.** A claim earns standing through an independent check, or stays marked as asserted.
- **Correction and recovery.** Errors are contained without erasing how they happened.
- **Efficiency.** With the rest in place, agents spend less effort finding their starting point.

The last one is the goal. It is not a result this paper establishes.

## 10. The five mechanisms

### 10.1 Context placed by events

Every session starts with a small packet it did not have to ask for: the short list of facts that must never be wrong, the open obligations, and what changed recently. Narrower cues arrive when a request matches a known topic or a governed file is first opened. Every cue uses up context, so each one is budgeted and has to earn its place.

**What we learned since:** an instruction to go and read something is easy to skip, and nothing shows whether it was followed. In this repository the list of decisions in force is now part of the file each coding agent loads at the start. The agent does not have to go and find it.

### 10.2 Refusal at consequential boundaries

A session cannot simply assert "done." The recorder refuses a completion claim while obligations are open. The same applies when an agent lacks the authority to publish, merge, send or reintroduce an answer that was already rejected. The way through is to meet the condition, park the work with the leftovers attached, or defer a named item with an owner and a date. The system refuses the unsafe step and leaves the rest of the work alone.

**What we learned since:** a refusal can check reading as well as finishing. An agent's pull request here will not merge unless its description quotes the text of a decision that is still in force and says how it shaped the work. That proves an entry was opened. It does not prove it was understood, so a reviewer still judges the fit.

### 10.3 Verification by something other than the writer

No agent may mark its own claim "verified." That status needs a named check that does not depend on the writer: a test result, a query against live data, a probe of the deployed page. Everything else is marked "asserted," and a later reader is told to check it before acting on it. A person's ruling settles a decision. It does not by itself prove a fact.

**What we learned since:** "done" needs a receipt. A useful one says what was checked, what came back, on which version, and when. Without the version, a passing check can vouch for work that changed after it ran.

### 10.4 Handoffs that carry a version

Shared state carries a version, and each session records the version it started from, so staleness is visible before it becomes a wrong decision. A handoff is a written brief: what was done, what is open, what the evidence is, what comes next. Decisions are written down in the same turn they are made, because a ruling that lives only in a chat gets argued again.

**What we learned since:** naming the next role is not enough. The brief also has to say whether someone already has the work. Section 6 shows what happened when ours did not. A claim on a job now carries an end time no more than a day out. Once it passes, the job is free.

### 10.5 Corrections that never erase

No entry is edited in place. A wrong entry is retired by a newer one that names it and explains the correction. The record of having been wrong survives, which is what makes the system auditable. Four refinements follow from that:

- **Tombstones with redirects.** If a correction only overwrites, the next session that works out the old value writes it straight back. A rejected value gets its own marker, with a reason and the value to use instead, and the store refuses the old one until the marker is deliberately lifted.
- **Validity windows.** A fact can be true for a period. An entry can say from when and until when, so a question about the past gets the rule that applied then.
- **Audience.** Every fact is marked public, internal or regulated, and the context is filtered for whoever it is being built for. Anything unmarked is left out.
- **When it was verified, apart from when it was recorded.** Otherwise a fact checked weeks later looks as if it had been checked all along.

## 11. What the record shows

### 11.1 The day it caught itself

I wrote down that I had done something. I had not done it. Because my own record was wrong, sessions had been starting with less than half the memory they were supposed to have, and nothing complained.

There is a limit on how much memory is loaded when a session starts, and a separate check that enforces it. I raised the limit and recorded that I had raised the check to match. I had not. Every session began loading its memory, hit the old limit and was cut off partway through.

Later, a pass that compares each claim in the record with what the code does found the entry and reported it false. The fix took an hour. The check was resized from measured data, a test was added that fails if anyone shrinks it without measuring again, and the false entry was retired by a correction that says what was wrong. Nothing was deleted.

The real risk with agent memory is a note that looks certain and is wrong. This was not a bug in code. It was a false statement in the documentation, and a wrong note does not look wrong.

It happened again on a smaller scale in this public repository. A review in November found three claims with no check behind them. A size limit was described as failing the build when nothing enforced it. The kit said it ran on Python 3.9 while one file needed 3.10. Fifteen shipped files were missing from the inventory. All three now have a check that fails when the claim stops being true ([decision D-76](../planning/DECISIONS.md)). The lesson from both is the same: **a written rule is not proof that anything enforces it.**

### 11.2 Eighteen months of my own sessions

One incident is not a pattern, so I exported eighteen months of my own history, 216 conversations and roughly 1,300 of my own turns, and counted.

- **Working out the same thing again was the largest cost.** Nine threads across eight weeks took up the same question about how my tools should be arranged. Each gave a recommendation, and none left a record the next could use. The current version of one set of documents was re-established at least eleven times across five threads.
- **Repeated corrections were missing rules.** One rule about document voice was given six times across five threads. The rule against em-dashes was given six times across three. My rules were enforced on code and not on documents. This is what I call [specification debt](specification-debt.md).
- **Corrections did not survive a rebuild.** In one thread the same two corrections appear five times each, because the document kept being regenerated without them. That became the [artifact correction ledger](artifact-correction-ledger.md).
- **Work was lost at the seams.** There were 34 bare "Continue" turns across twelve threads, each one resuming from a cut-off state. Another 51 turns carried an attachment and no words.
- **The best sessions shared a shape.** They opened with a numbered block of questions, each with a recommended answer, settled in one reply: 25 questions in 21 turns, 18 in 14, 12 in 19, 7 in 14. The two worst took 285 and 106 turns for 6 and 16 questions. The pattern is written up as [batched decision blocks](batched-decision-blocks.md).

A memory can fail because the store you needed does not exist, or because it exists and nobody used it. Those look identical from the inside and need opposite fixes. Much of what I found was the second kind.

This was me counting through my own archive. It counts how often I asked, not what each ask cost, and most of it predates the mechanisms above. It measures the problem and says almost nothing about the fix.

## 12. Related work

**Retrieval** is mature and well served, and this pattern sits beside it.

**Git as a memory store** is not new, and I make no claim to it. Letta's [Context Repositories](https://www.letta.com/blog/context-repositories/), released in February 2026, are "git-backed, so every change to memory is automatically versioned with informative commit messages." That is built into a working product and maintained by a team. If your only question is where to store memory, look there first.

Versioning tells you what changed and when. It does not tell you who was allowed to write it, what had to be true first, or whether a correction took hold. A perfectly versioned memory can be confidently wrong, and the log will record every step of it.

**Governed memory is now an active research area.** Version 1.5 said I had not found this layer elsewhere. That is no longer accurate. Three papers matter most here. I am relying on their abstracts, read on December 30, 2026:

- [Governed Shared Memory for Multi-Agent LLM Systems](https://arxiv.org/abs/2606.24535) (Margalit and others, June 2026) names four failures: unauthorized leakage, stale propagation, contradiction persistence and provenance collapse. It answers them with scoped retrieval, supersession over time, provenance tracking and policy-controlled sharing, measured on a live service. Version 1.5 used three of those terms without naming the source. This corrects that.
- [GateMem](https://arxiv.org/abs/2606.18829) (Ren and others, June 2026) tests shared memory used by several people with different rights. None of the methods it tried combined strong usefulness, access control and reliable forgetting.
- [When Does a Memory Descendant Need Repair?](https://arxiv.org/abs/2611.35443) (Chae and others, version 2, December 2026) studies conclusions that stay active after the fact beneath them is corrected. Breadcrumbs retires the wrong entry. It does not yet trace everything that was built on it.

What I can still offer is narrower: a working version made of plain files that one person can run, that reaches across vendors, with its failures on the record.

**Memory built into consumer assistants** is designed for a different job. It costs nothing to maintain and asks for no discipline. The trade is visibility. Three tests apply to any memory system, including this one:

- **Can you read it?** The stored record itself, not a summary of it.
- **Can you date it?** When did this enter, and what did it replace?
- **Can you confirm a correction took hold?** A durable record showing the old value retired and the new one in place.

Storage can pass the first two. The third is a question about the process that writes to it. Being able to inspect a memory is the minimum. Governing it is what this paper is about. If your problem is convenience, use the automatic kind.

**The Agent Memory Atlas** ([site](https://neoneye.github.io/agent-memory-atlas/)), by Simon Strandgaard, is the most useful survey I have found. On December 30, 2026 it listed 1,098 systems and 21 design patterns. It reaches the conclusion my own incident forced on me: "correction, not retrieval, is where memory fails." I checked an earlier edition against this system in both directions. Some of its patterns were already running here under other names. Others I borrowed, including the test that a rejected value must not come back, and a guard that stops an entry inferred by a model from silently replacing one stated by a person. Its review of this system also found a real defect, the verification timing described in section 10.5. I later scored the system against the Atlas's own list, and published [that self-audit](self-audit-atlas-rubric-2026-08-12.md).

**Governing the work, as well as the agent.** Jason Stanley [separates the two](https://jasonstanley.substack.com/p/governing-work-in-the-era-of-agents). Governing the agent asks what it may access and do. Governing the work asks whether this piece of work was authorized, reviewed as its stakes require, and owned by someone accountable. Tasks here now state their stakes, how they will be reviewed, and which judgments stay with a person.

Four other writers shaped how that is used. Alli Kirkley's [shared vocabulary](https://allikirkley.substack.com/p/ai-agent-governance-shared-language) for autonomy, authority and consequential events makes scope clear before work starts. Ethan Mollick's advice to [build benchmarks from your own work](https://www.oneusefulthing.org/p/making-ai-work-leadership-lab-and) is the reasoning behind section 6. Marc Watkins's emphasis on [human context and judgment](https://marcwatkins.substack.com/p/context-is-all-you-need) is why some decisions are never delegated. Anne-Laure Le Cunff's [tiny experiments](https://nesslabs.com/tiny-experiments-tedx-nashville-transcript) are the model for trying one action for a set time before making it a rule. None of them has reviewed or endorsed this system.

## 13. Limitations

**Breadcrumbs is one person's system.** I designed it, I run it and I graded much of it. A structure that fits the person who designed it may not fit the next person, and nobody else has tested this one.

**The record failed its own test.** It helped in every run and has not yet passed. I do not claim that the repairs work, because no run since has tested them cleanly.

**Working across vendors is described here, not proven.** Agents from several vendors read the shared pages, and Codex reviews work under the same rules. The memory tests used Claude models only. I have no measurement showing that a mixed team does better than a single vendor.

**Equal starting points for lighter and heavier models are still a goal.** I have not run matched trials. In December, a light Claude model answered 20 of 21 reading questions from the current pages. That is encouraging, and with no heavier model to compare against, it does not settle the question. A small [orientation benchmark](../benchmarks/orientation) ships with the kit and has not been run.

**Security needs more work.** A shared memory that many agents can write to is also a place to plant false instructions. The rule here is that anything read from the memory is information and never an order. A rule is not a defense by itself. The [threat model](memory-threat-model.md) lists what is and is not covered.

**It costs effort.** Maps need fixing, records need writing and old rules need removing. Copy the smallest part that solves your problem.

**Nothing here is learned by the agent.** The system puts the same standard in front of every session, every time. A person who hears a principle often enough makes it their own and applies it to cases nobody wrote down. A session follows it and ends, and the next one starts cold. Following the rules covers the cases you thought of, so plan the rest of your system for the ones you did not.

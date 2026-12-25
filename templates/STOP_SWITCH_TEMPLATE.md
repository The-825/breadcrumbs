# Stop switch template

Assumes: more than one agent or scheduled job, and one place all of them can read. Pattern only: no switch, script or hook ships with it.

Something goes wrong at night. You tell the agent in front of you to stop, and it does. The four others keep going, because nothing told them, and two of them start new work.

A stop switch is one shared place that every agent looks at before it starts and before it does anything that leaves its own workspace. Fill this page in, link it from your rules file, and practice it once before you need it.

## The page

```markdown
# Stop switch

**Where it is:** <one link, such as an issue that is open when work is stopped>
**Right now:** <running | stopped>
**Who can stop:** anyone, person or agent, for any reason
**Who can start again:** <the owner, by role>. Never an agent.

## To stop
1. <The one action, such as "reopen the issue and say why">
2. Say what you saw. One sentence is enough.

## When agents check it
- Before starting a piece of work
- Before pushing, publishing, sending, paying or deleting
- At the start of every scheduled run

## What each answer means
| The switch says | The agent does |
|---|---|
| Running | Carries on |
| Stopped | Saves its place, writes down what is unfinished, and tells the owner |
| Cannot be read | The same as stopped |

## What a stop does not reach
- <Chats already open. They see it at their next check, not before>
- <Projects or accounts that do not read this page>
- <Work already sent, published or paid>

For each one, how to stop it by hand: <link or steps>

## Last practiced
<date>, <who>, <how long until everything stopped>, <what kept going>
```

## Why these rules

- **Anyone can stop, one person can start.** A wrong stop costs an hour. A wrong start can cost much more.
- **Cannot be read means stopped.** If a failed check counts as "running", the switch goes missing on the day the network does.
- **List what it does not reach.** A switch that people think covers everything is worse than none, because nobody goes to look at the rest.
- **Practice it.** Stop everything on a quiet afternoon and time it. Whatever kept going belongs on the list above.

An agent that checks because a rule tells it to can forget. Put the check in code wherever you can: the first step of each scheduled job, and a hook that runs before a push.

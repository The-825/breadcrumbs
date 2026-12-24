# Security principles template

Assumes: Markdown, filled by hand, one page. Template only, no tooling ships with it. The filled example is fictional.

An agent with no statement of what matters gets security wrong in both directions. It refuses a harmless step because the step sounds risky, and it waves through a harmful one because nothing said otherwise. A list of known holes does not fix this. It says what is broken, not what you are protecting.

This page says what you protect, from whom, and what is fine. Save it as `docs/SECURITY_PRINCIPLES.md` and link it from your rules file. It is a different document from a root `SECURITY.md`, which tells outsiders how to report a flaw.

## The page

```markdown
# Security principles

## What we protect, in order

1. <The thing whose loss would hurt most, and who it would hurt>
2. <...>

## Who we protect it from

- <A realistic person or mistake, not "hackers">

## Fine without asking

- <Ordinary steps an agent should not hesitate over>

## Needs a yes first

- <Steps that are allowed, but only after a named role approves>

## Never

- <A step no approval in a chat can unlock> (held by: <the control, or "relies on people">)

## Risks we have accepted

- <The risk, why we accept it, who accepted it, and when to look again>

## If something looks wrong

<Who to tell, where, and what to leave untouched>
```

## How to fill it

- **Rank what you protect.** Without an order, every asset looks equally urgent.
- **Include mistakes.** A tired teammate or a confused agent is a more likely cause than an attacker.
- **Fill "Fine without asking" with care.** It stops the needless refusals, and it is the section people leave out.
- **Keep "Never" short, and enforce it.** A written rule does not stop anything by itself. Bind each line to a real control with the [policy-to-controls checklist](../checklists/policy-to-controls.md) and name it beside the line. If there is none, write "relies on people".
- **Put no secrets or how-to for an attack here.** Every agent reads this page, and in a public repo so does everyone else. Keep the details of unfixed holes in a private list. In a public repo, keep accepted risks there too.

## Filled example (fictional, from a private repo)

```markdown
# Security principles

## What we protect, in order

1. Borrowers' phone numbers and addresses. A leak could put someone at risk
   at home.
2. The loan history. Losing it means we cannot tell who has what.

## Who we protect it from

- A volunteer who exports the list to a personal laptop.
- An agent that pastes a real record into a test or a bug report.

## Fine without asking

- Reading any code, and running the tests and the local copy.
- Changing sample data. All of it is invented.

## Needs a yes first

- Adding a dependency or an outside service: the lead volunteer.
- Any change to who can see borrower details: the lead volunteer.

## Never

- Real borrower details in code, tests, logs or chat. (held by: a check on
  every pull request for code and tests; logs and chat rely on people)
- Deleting loan history. (held by: the app's account cannot delete)

## Risks we have accepted

- Volunteers share one tablet login, because the shed has one tablet.
  Accepted by the lead volunteer in March. Look again if we add a second.

## If something looks wrong

Tell the lead volunteer in person or by phone. Do not delete anything.
```

Pair it with [PRODUCT_TEMPLATE.md](PRODUCT_TEMPLATE.md).

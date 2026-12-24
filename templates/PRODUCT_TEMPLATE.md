# Product principles template

Assumes: Markdown, filled by hand, one page. Template only, no tooling ships with it. The filled example is fictional.

An agent that does not know who the product is for fills the gap with a guess. It adds a settings page nobody asked for, writes an error message for a developer when the reader is a front desk worker, or treats speed and accuracy as equal when one clearly matters more. Each guess is reasonable alone. Together they pull the product away from what it is for.

This page states the calls you would otherwise repeat in every session. Save it as `docs/PRODUCT.md` and link it from your rules file. It is not a roadmap or a feature list, because those change weekly and this should not.

## The page

```markdown
# Product principles

**Who it is for:** <one kind of person, and the moment they reach for this>
**What it does for them:** <one sentence, in their words>
**What it is not:** <the neighboring product people will ask you to become>

## When two good things conflict

1. <The thing that wins> over <the thing that loses>, because <reason>.
2. <...>
3. <...>

## What good looks like

- <Something you could watch a user do, not an adjective>

## Always ask first

- <Changes an agent should propose and not make on its own>
```

## How to fill it

- **Name one kind of person.** "Everyone" gives an agent nothing to decide with.
- **Write the conflicts as real choices.** "We value quality" settles nothing. "A correct number tomorrow over a fast number today" does.
- **Order the conflicts.** When two of them disagree, the higher one wins.
- **Keep it to one page.** Every line competes for attention in every session that reads it.
- **Change it when a decision changes.** If you overrule an agent twice for the same reason, that reason belongs here.

## Filled example (fictional)

```markdown
# Product principles

**Who it is for:** a volunteer who runs a neighborhood tool library, checking
items in and out while people wait in line.
**What it does for them:** "I can see who has the ladder and when it is due."
**What it is not:** a store. There are no payments, and we will not add them.

## When two good things conflict

1. A checkout that works offline over a feature that needs a connection,
   because the shed has poor signal.
2. Fewer steps over more detail, because there is a line.
3. A plain warning over a hard block, because volunteers know the borrowers.

## What good looks like

- A new volunteer checks out an item without being shown how.

## Always ask first

- Anything that adds a step to checkout.
- Any message sent to borrowers.
```

Pair it with [SECURITY_PRINCIPLES_TEMPLATE.md](SECURITY_PRINCIPLES_TEMPLATE.md), which does the same job for what you protect.

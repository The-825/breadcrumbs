# Money toolkit

Free workbooks for a budget and for the big money questions: a place to rent, a car, a loan,
a college, a home, savings and retirement. Type in the yellow boxes, and the charts and a
one-page report fill themselves in. Want your own version? Copy
[a prompt for an AI assistant](AI_PROMPTS.md).

**Assumes:** Google Sheets, Excel or LibreOffice. No account here, no code, no macros, no
bank connection. Dollars and United States rules.
**Ships:** yes. Nine workbooks, each blank and as a filled-in example, a prompt for each
calculator, and the scripts that build and check them.
**Not:** financial, tax or legal advice. These do arithmetic on the numbers you type.

This folder is for anyone with bills. Most of this repo is written for people who run AI
agents on a codebase, and you need none of that here.

## Pick one

| You are | Open | What it answers |
|---|---|---|
| Living on Social Security, a pension or a steady check, or helping a parent who is | Household money plan: [blank](workbooks/household-money-plan.xlsx), [example](workbooks/household-money-plan-example.xlsx) | Does the money last until the next check? Which day is the tightest? |
| Running a household | Monthly budget: [blank](workbooks/monthly-budget.xlsx), [example](workbooks/monthly-budget-example.xlsx) | What did we plan, what happened, and where did it go? |
| Renting | Renter budget: [blank](workbooks/renter-budget.xlsx), [example](workbooks/renter-budget-example.xlsx) | Where does the money go, and what is left once the rent is paid? |
| Starting your first full-time job | First job budget: [blank](workbooks/first-job-budget.xlsx), [example](workbooks/first-job-budget-example.xlsx) | How does my split compare with the 50/30/20 guide? |
| A teenager, or a parent setting one up | My first budget: [blank](workbooks/my-first-budget.xlsx), [example](workbooks/my-first-budget-example.xlsx) | What do I have left, and when can I buy the thing? |
| Looking for a place or a car | Renting and car calculators: [blank](workbooks/renting-and-car-calculators.xlsx), [example](workbooks/renting-and-car-calculators-example.xlsx) | What does it cost each month, past the rent or the payment? |
| A student or parent choosing a college | College comparison: [blank](workbooks/college-comparison.xlsx), [example](workbooks/college-comparison-example.xlsx) | What does each college cost over every year, and who would owe it? |
| Saving for something, for college or for later | Savings and retirement calculators: [blank](workbooks/savings-and-retirement-calculators.xlsx), [example](workbooks/savings-and-retirement-calculators-example.xlsx) | What do I put away each month, and where does it get me? |
| About to borrow, pay off or buy a home | Loan and home calculators: [blank](workbooks/loan-and-home-calculators.xlsx), [example](workbooks/loan-and-home-calculators-example.xlsx) | What does it cost in all, and what can I carry? |

Each calculators workbook has one tab per question. Use one and skip the rest.

**Renting and car calculators**

- **Rent that fits:** a rent you can carry after your other bills.
- **Compare places:** up to four, with fees and the cash to move in.
- **Rent or buy:** the first year buying costs less, if it does.
- **Compare cars:** up to three, with gas, insurance, repairs and resale counted.

**College comparison**

- **Side by side:** up to four colleges over every year. Student loans and parent loans stay
  on separate rows, next to the likely pay and the graduation rate.

**Savings and retirement calculators**

- **Savings goal:** what to put away each month to have it by a date.
- **Savings account:** what a balance grows to, and what a better rate is worth.
- **529 plan:** how much of college the savings could cover.
- **Retirement:** a 401(k), 403(b), 457(b) or IRA, with the match and the yearly limits.
- **Yearly bills:** the once-a-year ones, turned into one monthly amount.

**Loan and home calculators**

- **Loan payoff:** the monthly payment, the full payment schedule, and what paying extra saves.
- **Debt payoff:** several debts at once, smallest first next to highest rate first.
- **Student loans:** the same balance paid over 10, 15, 20 and 25 years.
- **Debt-to-income:** how much of your pay is already promised, next to published lender limits.
- **Home purchase:** the full monthly cost, the cash to get in, and a home price that fits your limit.
- **One-time money:** how far a refund, bonus or loan payout goes down your list.

## Take a copy

1. Click a workbook above, then **Download raw file** at the top right.
2. Open it in Excel. For Google Sheets, go to [sheets.new](https://sheets.new), then
   **File, Import, Upload**, and pick the file.
3. Start with the example to see how it works. Then fill in the blank one.

To save or share a month, open the Report tab (This month in the household plan) and print
it to PDF. Every tab is set up for letter-size paper, so you can also print a blank one and
fill it in by hand while you look at places, cars or colleges.

Your numbers stay in your copy, and nothing is sent here. Leave out account numbers,
passwords and Social Security numbers. The workbooks never need them.

## Where the rules and limits come from

Check the source before you rely on one, because these change. The first group was read on
December 27, 2026.

| In the workbook | Source |
|---|---|
| Debt-to-income is monthly debt payments divided by monthly pay before taxes | [CFPB](https://www.consumerfinance.gov/ask-cfpb/what-is-a-debt-to-income-ratio-en-1791/) |
| Fannie Mae limits of 36%, 45% and 50% | [Selling Guide B3-6-02](https://selling-guide.fanniemae.com/sel/b3-6-02/debt-income-ratios) |
| FHA limits of 31% for housing and 43% for all debt, for loans a person reviews | [HUD](https://answers.hud.gov/FHA/s/article/What-are-the-maximum-qualifying-ratio-requirements-for-manually-underwritten-loans) |
| Mortgage insurance can come off at 80% of the original value and ends at 78% | [CFPB](https://www.consumerfinance.gov/ask-cfpb/when-can-i-remove-private-mortgage-insurance-pmi-from-my-loan-en-202/) |
| Federal Tiered Standard plan: 10 to 25 years, set by how much you owe | [Federal Student Aid](https://cri.studentaid.gov/content/tieredstandard), [Department of Education](https://www.ed.gov/about/news/press-release/fact-sheet-trump-administration-simplifying-student-loan-repayment) |
| 50/30/20 guide | Elizabeth Warren and Amelia Warren Tyagi, *All Your Worth*, 2005 |

These were read on December 28, 2026:

| In the workbook | Source |
|---|---|
| Housing is called affordable at 30% of income or less, utilities included | [HUD glossary](https://www.huduser.gov/archives/portal/glossary/glossary_all.html) |
| Federal undergraduate loans: $5,500, $6,500 and $7,500 a year and $31,000 in all for a dependent student; $9,500, $10,500, $12,500 and $57,500 for an independent one; 1.057% fee | [Definitions](https://studentaid.gov/announcements-events/big-updates/definitions), [Direct Loans](https://studentaid.gov/understand-aid/types/loans/subsidized-unsubsidized) |
| Loan rates from July 2026 through June 2027: 6.52% undergraduate, 9.07% Parent PLUS | [Federal Student Aid](https://fsapartners.ed.gov/knowledge-center/library/electronic-announcements/2026-06-04/interest-rates-federal-direct-loans-first-disbursed-between-july-1-2026-and-june-30-2027) |
| Parent PLUS: $20,000 a year and $65,000 in all per student for most new borrowers, 4.228% fee, and it stays the parent's debt | [Parent PLUS](https://studentaid.gov/understand-aid/types/loans/plus/parent) |
| Pay by major is the middle pay in the fourth full year after finishing, for students who got federal aid | [College Scorecard](https://collegescorecard.ed.gov/data/glossary/) |
| 2027 limits: $25,500 in a 401(k), 403(b) or 457(b), $8,500 more from age 50, $11,750 more instead at 60 to 63; IRA $7,500, and $1,100 more from age 50; Roth IRA income ranges | [IRS Notice 2026-66](https://www.irs.gov/pub/irs-drop/n-26-66.pdf) |
| 403(b) 15-year catch-up: up to $3,000 a year and $15,000 in a lifetime | [IRS](https://www.irs.gov/retirement-plans/plan-participant-employee/retirement-topics-403b-contribution-limits) |
| 529 plans: what counts, and the K-12, student loan and Roth IRA limits | [IRS Topic 313](https://www.irs.gov/taxtopics/tc313) |
| 2027 gift tax exclusion of $20,000 | [IRS](https://www.irs.gov/businesses/small-businesses-self-employed/frequently-asked-questions-on-gift-taxes) |

Growth, inflation, taxes, insurance and closing costs in the examples are made up. Put in your own.

## What was checked, and what was not

`check_workbooks.py` works every answer out again without the spreadsheet and compares.
`build/test_math.py` fills the blank workbooks with random and awkward numbers and runs
the same comparison. Both pass. The checker also compares the answers marked in
[AI_PROMPTS.md](AI_PROMPTS.md) with the example workbooks. Google Sheets gave the same answers as LibreOffice for the
two workbooks tried there on December 27, 2026.

Not checked: the renter, renting, college and savings workbooks in Google Sheets, desktop
Excel, phone apps, the prompts in every assistant, and whether a real family finds these easy to use.
A lender's own figures can differ by its fees and rounding.

## How this was built, and how to change it

An AI agent wrote the scripts from a plain request: free sheets for renters, students and
parents, easy to fill in and print. Each rule was looked up at its source first. Then a
second program, written apart from the formulas, worked out every answer again. That order
is worth copying for any sheet you build: **say the question, find the rule, build it, then
test it with an answer you already know.** The [prompts](AI_PROMPTS.md) follow it.

The workbooks are made by scripts, so a fix goes in the script and not the file.

```bash
python3 templates/money-toolkit/check_workbooks.py             # standard library only
python3 templates/money-toolkit/check_workbooks.py --selftest  # also proves a wrong answer fails
python3 templates/money-toolkit/build/build_all.py             # needs openpyxl and LibreOffice
python3 templates/money-toolkit/build/test_math.py             # needs the same two
```

MIT license. Copy, change and share them.

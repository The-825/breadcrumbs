# Money toolkit

Free workbooks for a household budget and for the big money questions: a loan, a debt, a
student loan, a home. Type in the yellow boxes, and the charts and a one-page report fill
themselves in.

**Assumes:** Google Sheets, Excel or LibreOffice. No account here, no code, no macros, no
bank connection. Dollars and United States rules.
**Ships:** yes. Five workbooks, each blank and as a filled-in example, plus the scripts
that build and check them.
**Not:** financial, tax or legal advice. These do arithmetic on the numbers you type.

This folder is for anyone with bills. Most of this repo is written for people who run AI
agents on a codebase, and you need none of that here.

## Pick one

| You are | Open | What it answers |
|---|---|---|
| Living on Social Security, a pension or a steady check, or helping a parent who is | Household money plan: [blank](workbooks/household-money-plan.xlsx), [example](workbooks/household-money-plan-example.xlsx) | Does the money last until the next check? Which day is the tightest? |
| Running a household | Monthly budget: [blank](workbooks/monthly-budget.xlsx), [example](workbooks/monthly-budget-example.xlsx) | What did we plan, what happened, and where did it go? |
| Starting your first full-time job | First job budget: [blank](workbooks/first-job-budget.xlsx), [example](workbooks/first-job-budget-example.xlsx) | How does my split compare with the 50/30/20 guide? |
| A teenager, or a parent setting one up | My first budget: [blank](workbooks/my-first-budget.xlsx), [example](workbooks/my-first-budget-example.xlsx) | What do I have left, and when can I buy the thing? |
| About to borrow, pay off or buy | Loan and home calculators: [blank](workbooks/loan-and-home-calculators.xlsx), [example](workbooks/loan-and-home-calculators-example.xlsx) | See the list below |

The calculators workbook has one tab per question. Use one and skip the rest.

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
it to PDF.

Your numbers stay in your copy, and nothing is sent here. Leave out account numbers,
passwords and Social Security numbers. The workbooks never need them.

## Where the rules and limits come from

Read on December 27, 2026. Check the source before you rely on one, because these change.

| In the workbook | Source |
|---|---|
| Debt-to-income is monthly debt payments divided by monthly pay before taxes | [CFPB](https://www.consumerfinance.gov/ask-cfpb/what-is-a-debt-to-income-ratio-en-1791/) |
| Fannie Mae limits of 36%, 45% and 50% | [Selling Guide B3-6-02](https://selling-guide.fanniemae.com/sel/b3-6-02/debt-income-ratios) |
| FHA limits of 31% for housing and 43% for all debt, for loans a person reviews | [HUD](https://answers.hud.gov/FHA/s/article/What-are-the-maximum-qualifying-ratio-requirements-for-manually-underwritten-loans) |
| Mortgage insurance can come off at 80% of the original value and ends at 78% | [CFPB](https://www.consumerfinance.gov/ask-cfpb/when-can-i-remove-private-mortgage-insurance-pmi-from-my-loan-en-202/) |
| Federal Tiered Standard plan: 10 to 25 years, set by how much you owe | [Federal Student Aid](https://cri.studentaid.gov/content/tieredstandard), [Department of Education](https://www.ed.gov/about/news/press-release/fact-sheet-trump-administration-simplifying-student-loan-repayment) |
| 50/30/20 guide | Elizabeth Warren and Amelia Warren Tyagi, *All Your Worth*, 2005 |

Rates, taxes, insurance and closing costs in the examples are made up. Put in your own.

## What was checked, and what was not

`check_workbooks.py` works every answer out again without the spreadsheet and compares.
`build/test_math.py` fills the blank workbooks with random and awkward numbers and runs
the same comparison. Both pass. Google Sheets gave the same answers as LibreOffice for the
two workbooks tried there on December 27, 2026.

Not checked: desktop Excel, phone apps, and whether a real family finds these easy to use.
A lender's own figures can differ by its fees and rounding.

## Change or rebuild them

The workbooks are made by scripts, so a fix goes in the script and not the file.

```bash
python3 templates/money-toolkit/check_workbooks.py             # standard library only
python3 templates/money-toolkit/check_workbooks.py --selftest  # also proves a wrong answer fails
python3 templates/money-toolkit/build/build_all.py             # needs openpyxl and LibreOffice
python3 templates/money-toolkit/build/test_math.py             # needs the same two
```

MIT license. Copy, change and share them.

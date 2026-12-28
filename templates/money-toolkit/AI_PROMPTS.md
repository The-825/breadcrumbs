# Build your own with AI

A prompt for each calculator in the [money toolkit](README.md), so you can have an AI
assistant make a version that fits you. Copy one, paste it, and change what you want.

**Assumes:** an AI assistant that can make a spreadsheet file, such as Claude, ChatGPT or
Gemini. The prompts also work if it can only give you formulas to paste. No code needed.
**Ships:** yes. The prompts are here, and the finished workbooks are in [`workbooks/`](workbooks/).
If a finished one already fits, it is quicker and its math has been checked.
**Not:** financial, tax or legal advice.

## How to use one

1. Copy the whole box and paste it into your assistant.
2. Open the file it makes and type in the test numbers under the box.
3. Compare the answers. A dollar or two off is rounding. More than that means a formula is
   wrong, so paste this back: "I typed in [the numbers] and got [your answer]. The right
   answer is [the answer below]. Find the formula that is wrong and fix it."
4. Once it matches, put in your own numbers.

Test before you trust it. An assistant can make a sheet that looks finished and adds up
wrong, and the test is how you catch that.

Keep account numbers, passwords and Social Security numbers out of the chat and the sheet.
You can build and test with the made-up numbers here, then type your real ones into the
file yourself, so the assistant never sees them.

The test numbers come from the filled-in example workbooks. `check_workbooks.py` compares
every answer marked on this page with those files. The prompts themselves have not been
run through every assistant, so your sheet may look different from ours.

## Monthly budget

For a household, a renter, a first job or a teenager. Change the first sentence to fit you.

```text
Build me a spreadsheet I can open in Google Sheets or Excel. Make it an .xlsx file. If
you can't make files, give me each cell and its formula to paste in. It is a monthly
budget for [a renter / a household of 4 / my first job / a teenager].

- A Plan tab: my take-home pay, and about 25 lines grouped as housing, getting around,
  food, personal, debt and savings. Each line has a planned amount I can change.
- A Log tab: date, what it was, which line it belongs to (picked from a list), and the
  amount.
- A Report tab: pick a month, then see planned next to spent for each line, what is
  left, and the three lines that ran furthest over.

Use live formulas, not typed-in results, so everything updates when I change a number.
Put my inputs in yellow boxes at the top with a plain label beside each one. Under them,
put the answer in one plain sentence, then the numbers behind it, then a chart. Leave
results blank until I fill in the inputs. Make it print on letter-size paper. List every
guess you made on my behalf.
```

Try it with $3,720 of take-home pay and a plan of $1,230 for rent, $420 for groceries,
$385 for debt and $250 for savings. The plan adds up to $2,285 and leaves $1,435. Then
log a $500 grocery trip. Groceries should show $80 over.

## Rent that fits

What rent can I carry after my other bills?

```text
Build me a spreadsheet I can open in Google Sheets or Excel. Make it an .xlsx file. If
you can't make files, give me each cell and its formula to paste in. It tells me the
most rent I can carry.

- Inputs: pay a month before taxes, take-home pay a month, share of pay for housing
  (30%), utilities, renters insurance, debt payments, everything else I spend, savings,
  and how many times the rent a landlord wants my pay to be (3).
- Limit 1: pay before taxes times the housing share, minus utilities.
- Limit 2: take-home pay minus utilities, renters insurance, debt payments, everything
  else and savings.
- Limit 3: pay before taxes divided by the landlord's number.
- The answer is the lowest of the three. Say which one set it. Never show a limit below
  zero.

Use live formulas, not typed-in results, so everything updates when I change a number.
Put my inputs in yellow boxes at the top with a plain label beside each one. Under them,
put the answer in one plain sentence, then the numbers behind it, then a chart. Leave
results blank until I fill in the inputs. Make it print on letter-size paper. List every
guess you made on my behalf.
```

Test it with $4,600 before taxes, $3,720 take-home, 30%, $150 utilities, $18 insurance,
$385 debt, $1,520 for everything else, $250 savings and 3 times the rent. The right
answer is $1,230. The other two limits are $1,397 and $1,533.

<!-- answer: workbooks/renting-and-car-calculators-example.xlsx | Rent that fits!B17 | $1,230 -->
<!-- answer: workbooks/renting-and-car-calculators-example.xlsx | Rent that fits!H17 | $1,397 -->
<!-- answer: workbooks/renting-and-car-calculators-example.xlsx | Rent that fits!K17 | $1,533 -->

## Compare apartments

Which place costs less once the fees are in?

```text
Build me a spreadsheet I can open in Google Sheets or Excel. Make it an .xlsx file. If
you can't make files, give me each cell and its formula to paste in. It compares up to
four places to rent, one to a column.

- Monthly inputs: rent, utilities the rent doesn't cover, parking, pet rent and other
  fees, renters insurance, and getting to work.
- One-time inputs: deposit, application and move-in fees, months of rent due up front,
  and moving costs. Lease inputs: months on the lease and months free.
- Cash to move in is the deposit, the fees, the moving costs and the rent due up front.
- Whole lease cost is rent times the months I pay for, plus the other monthly costs
  times every month on the lease, plus fees and moving costs. Leave the deposit out.
- Real cost a month is the whole lease cost divided by the months on the lease. Name the
  cheapest place and the one that takes the least cash.

Use live formulas, not typed-in results, so everything updates when I change a number.
Put my inputs in yellow boxes at the top with a plain label beside each one. Under them,
put the answer in one plain sentence, then the numbers behind it, then a chart. Leave
results blank until I fill in the inputs. Make it print on letter-size paper. List every
guess you made on my behalf.
```

Test it with one place: $1,495 rent, $60 utilities, $110 parking, $85 fees, $16
insurance, $60 to get to work, a $500 deposit, $425 in fees, 1 month up front, $450 to
move, and 13 months with 1 free. The right answers are $2,870 to move in and $1,778 a
month.

<!-- answer: workbooks/renting-and-car-calculators-example.xlsx | Compare places!E25 | $2,870 -->
<!-- answer: workbooks/renting-and-car-calculators-example.xlsx | Compare places!E27 | $1,778 -->

## Rent or buy

How long would I have to stay for buying to cost less?

```text
Build me a spreadsheet I can open in Google Sheets or Excel. Make it an .xlsx file. If
you can't make files, give me each cell and its formula to paste in. It compares renting
a home with buying one, for every year from 1 to 30.

- Inputs: rent and renters insurance a month, how much they rise a year, home price,
  down payment, closing costs, loan rate and years, property tax, home insurance a year,
  HOA a month, mortgage insurance rate, upkeep, home value growth, cost to sell, what my
  cash could earn, and years I plan to stay.
- Renting costs all the rent and renters insurance paid, minus what the down payment and
  closing costs would have earned as savings, compounded once a year.
- Buying costs the down payment and closing costs, plus every loan payment, property tax
  and upkeep (each a share of the home's value at the start of that year), home
  insurance and HOA (rising like rent), and mortgage insurance. Then subtract what I
  would walk away with: the home's value after the cost to sell, minus what I still owe.
- Charge mortgage insurance for a year only if I owe more than 80% of the price when the
  year starts, as a share of what I owe then.
- Tell me which costs less for my years, and the first year buying wins, or that it
  never does.

Use live formulas, not typed-in results, so everything updates when I change a number.
Put my inputs in yellow boxes at the top with a plain label beside each one. Under them,
put the answer in one plain sentence, then the numbers behind it, then a chart. Leave
results blank until I fill in the inputs. Make it print on letter-size paper. List every
guess you made on my behalf.
```

Test it with $2,100 rent, $18 insurance, 3% rises, a $380,000 home, 10% down, 3%
closing, 6.5% for 30 years, 1.15% tax, $2,000 home insurance, no HOA, 0.6% mortgage
insurance, 1% upkeep, 3% growth, 7% to sell, 4% on cash and 7 years. The right answers
are $179,142 to rent and $197,319 to buy, with buying ahead from year 10.

<!-- answer: workbooks/renting-and-car-calculators-example.xlsx | Rent or buy!B25 | $179,142 -->
<!-- answer: workbooks/renting-and-car-calculators-example.xlsx | Rent or buy!E25 | $197,319 -->
<!-- answer: workbooks/renting-and-car-calculators-example.xlsx | Rent or buy!H25 | 10 -->

## Compare cars

What does each car cost to own, past the payment?

```text
Build me a spreadsheet I can open in Google Sheets or Excel. Make it an .xlsx file. If
you can't make files, give me each cell and its formula to paste in. It compares up to
three cars, one to a column.

- Inputs to buy it: price, tax and fees, down payment and trade-in, loan rate, and years
  to pay.
- Inputs to run it: insurance a month, miles a month, miles per gallon, price of gas,
  charging a month, repairs a month, registration a year, and parking a month. Inputs
  for later: years I keep it, and what I could sell it for then.
- Work out the loan payment, the interest over the whole loan, and what I still owe on
  the day I sell.
- Whole cost is the down payment, the loan payments I make while I own it, anything
  still owed when I sell, and every running cost, minus the sale price.
- Show the whole cost a month and a mile. Name the cheapest car to own. If a different
  car has the lowest payment, say so.

Use live formulas, not typed-in results, so everything updates when I change a number.
Put my inputs in yellow boxes at the top with a plain label beside each one. Under them,
put the answer in one plain sentence, then the numbers behind it, then a chart. Leave
results blank until I fill in the inputs. Make it print on letter-size paper. List every
guess you made on my behalf.
```

Test it with a $16,500 car, $1,600 tax and fees, $3,000 down, 8.9% for 3 years, $135
insurance, 950 miles at 29 miles per gallon, $3.90 gas, $95 repairs, $190 registration,
kept 6 years and sold for $6,500. The right answers are a $479 payment and $565 a month
to own.

<!-- answer: workbooks/renting-and-car-calculators-example.xlsx | Compare cars!C27 | $479 -->
<!-- answer: workbooks/renting-and-car-calculators-example.xlsx | Compare cars!C33 | $565 -->

## Loan payoff schedule

What does this loan cost, and what does paying extra save? Works for a mortgage, a car or a personal loan.

```text
Build me a spreadsheet I can open in Google Sheets or Excel. Make it an .xlsx file. If
you can't make files, give me each cell and its formula to paste in. It is an
amortization schedule for one loan.

- Inputs: amount borrowed, yearly rate, years, first payment date, extra every month,
  one extra payment, and which payment number it goes with.
- The schedule has one row for each payment, up to 360: date, payment, interest,
  principal, extra, and what I still owe. Round interest to the cent. Stop at zero.
- Work it out again with no extra, and show the interest and the time I save.
- Chart what I owe over time, with and without the extra. Repeat the header row on every
  printed page.

Use live formulas, not typed-in results, so everything updates when I change a number.
Put my inputs in yellow boxes at the top with a plain label beside each one. Under them,
put the answer in one plain sentence, then the numbers behind it, then a chart. Leave
results blank until I fill in the inputs. Make it print on letter-size paper. List every
guess you made on my behalf.
```

Test it with $24,000 at 6.9% for 5 years, $75 extra each month, and one extra $1,000
with payment 6. The right answers are a $474.10 payment, $3,435 in interest and $1,011
saved.

<!-- answer: workbooks/loan-and-home-calculators-example.xlsx | Loan payoff!B15 | $474.10 -->
<!-- answer: workbooks/loan-and-home-calculators-example.xlsx | Loan payoff!H15 | $3,435 -->
<!-- answer: workbooks/loan-and-home-calculators-example.xlsx | Loan payoff!K15 | $1,011 -->

## Debt payoff

I owe on several things. Which one goes first?

```text
Build me a spreadsheet I can open in Google Sheets or Excel. Make it an .xlsx file. If
you can't make files, give me each cell and its formula to paste in. It compares two
ways to clear several debts: smallest balance first, and highest rate first.

- Inputs: up to 10 debts with a name, what I owe, the yearly rate and the smallest
  payment, plus the extra I can add each month.
- Go month by month. Add one month of interest to each debt, rounded to the cent. Pay
  the smallest payment on all of them. Put the extra, and the payments from debts
  already cleared, on the debt whose turn it is. Pass on anything left over to the next
  one.
- Show how long each way takes, the interest each one costs, and the month each debt is
  gone.
- Warn me if a payment doesn't cover its own interest.

Use live formulas, not typed-in results, so everything updates when I change a number.
Put my inputs in yellow boxes at the top with a plain label beside each one. Under them,
put the answer in one plain sentence, then the numbers behind it, then a chart. Leave
results blank until I fill in the inputs. Make it print on letter-size paper. List every
guess you made on my behalf.
```

Test it with a $640 card at 28.9% ($35 a month), a $4,200 card at 23.99% ($126), an
$8,900 car loan at 7.25% ($285), a $1,150 medical bill at 0% ($50), a $3,100 loan at
12.9% ($110), and $150 extra. The right answers are $2,816 of interest for smallest
first and $2,458 for highest rate first.

<!-- answer: workbooks/loan-and-home-calculators-example.xlsx | Debt payoff!F19 | $2,816 -->
<!-- answer: workbooks/loan-and-home-calculators-example.xlsx | Debt payoff!J19 | $2,458 -->

## Student loan payoff

What does a longer plan do to the payment and the total?

```text
Build me a spreadsheet I can open in Google Sheets or Excel. Make it an .xlsx file. If
you can't make files, give me each cell and its formula to paste in. It compares paying
off student loans over 10, 15, 20 and 25 years.

- Inputs: up to 10 loans with what I owe and the yearly rate, and my yearly pay before
  taxes.
- Combine them: add up what I owe, and average the rates weighted by balance.
- For each length, show the payment, the total interest, and the payment as a share of
  my pay.
- In the sentence, say what going from 10 years to 20 does to the payment and to the
  interest.

Use live formulas, not typed-in results, so everything updates when I change a number.
Put my inputs in yellow boxes at the top with a plain label beside each one. Under them,
put the answer in one plain sentence, then the numbers behind it, then a chart. Leave
results blank until I fill in the inputs. Make it print on letter-size paper. List every
guess you made on my behalf.
```

Test it with $3,500 at 5.5%, $4,500 at 4.99%, $7,500 at 6.53%, $7,500 at 6.39%. The
right answers are $256 a month and $7,685 of interest over 10 years, and $165 a month
and $16,656 over 20.

<!-- answer: workbooks/loan-and-home-calculators-example.xlsx | Student loans!E21 | $256 -->
<!-- answer: workbooks/loan-and-home-calculators-example.xlsx | Student loans!G21 | $7,685 -->
<!-- answer: workbooks/loan-and-home-calculators-example.xlsx | Student loans!E23 | $165 -->
<!-- answer: workbooks/loan-and-home-calculators-example.xlsx | Student loans!G23 | $16,656 -->

## Home purchase

What would this home cost a month, and how much cash do I need?

```text
Build me a spreadsheet I can open in Google Sheets or Excel. Make it an .xlsx file. If
you can't make files, give me each cell and its formula to paste in. It works out the
full cost of buying one home.

- Inputs: price, down payment, rate, years, property tax, home insurance a year, HOA a
  month, mortgage insurance rate, closing costs, moving costs, cash I have, household
  pay a month before taxes, and other debt payments a month.
- Monthly cost is the loan payment, property tax, home insurance, HOA, and mortgage
  insurance if I put less than 20% down.
- Cash to get in is the down payment, closing costs and moving costs. Show what is left
  of my cash, in red if it is short.
- Debt-to-income is the monthly home cost plus my other debt payments, divided by my pay
  before taxes.

Use live formulas, not typed-in results, so everything updates when I change a number.
Put my inputs in yellow boxes at the top with a plain label beside each one. Under them,
put the answer in one plain sentence, then the numbers behind it, then a chart. Leave
results blank until I fill in the inputs. Make it print on letter-size paper. List every
guess you made on my behalf.
```

Test it with a $320,000 home, 10% down, 6.5% for 30 years, 1.15% tax, $1,900 insurance,
no HOA, 0.6% mortgage insurance, 3% closing, $4,000 to move, $8,200 of pay and $420 of
other debt. The right answers are $2,429 a month, $45,600 in cash and 34.7% debt-to-
income.

<!-- answer: workbooks/loan-and-home-calculators-example.xlsx | Home purchase!B23 | $2,429 -->
<!-- answer: workbooks/loan-and-home-calculators-example.xlsx | Home purchase!E23 | $45,600 -->
<!-- answer: workbooks/loan-and-home-calculators-example.xlsx | Home purchase!K23 | 34.7% -->

## College comparison

What would each college cost over every year, and who would owe it?

```text
Build me a spreadsheet I can open in Google Sheets or Excel. Make it an .xlsx file. If
you can't make files, give me each cell and its formula to paste in. It compares up to
four colleges, one to a column, for a student and a parent.

- Inputs for each: first-year tuition and fees, housing and food, books, travel; grants
  and scholarships; the share of grants kept after year one; what the family and the
  student can pay a year; years to finish; yearly cost increase; likely pay for the
  major; graduation rate.
- Loan inputs I can change: the yearly and total limits, rates and fees for a federal
  student loan and a federal Parent PLUS loan. Look up this year's numbers at
  studentaid.gov and show me the link and the date for each one.
- For each year: raise the cost, subtract grants, then subtract what we pay. The student
  borrows the rest up to the limit. The parent borrows what is still missing. Raise each
  loan so the money left after its fee covers the need.
- Add simple interest on each loan from the start of its year until six months after the
  last year. Then work out the payments. Use 10 years if that borrower owes under
  $25,000, 15 under $50,000, 20 under $100,000, and 25 above that.
- Keep student debt and parent debt on separate rows. Say that a Parent PLUS loan is in
  the parent's name and stays theirs.
- Whole cost is what we pay along the way plus every loan payment. Compare the student's
  payment with the likely pay. Flag a college that goes past the parent loan limits.

Use live formulas, not typed-in results, so everything updates when I change a number.
Put my inputs in yellow boxes at the top with a plain label beside each one. Under them,
put the answer in one plain sentence, then the numbers behind it, then a chart. Leave
results blank until I fill in the inputs. Make it print on letter-size paper. List every
guess you made on my behalf.
```

Test it with $30,700 for the first year, $9,200 of grants kept every year, $8,500 a year
from the family and student, 4 years and 3% increases. Use student limits of $5,500,
$6,500 and $7,500 a year and $31,000 in all, at 6.52% with a 1.057% fee. Use 9.07% with
a 4.228% fee for the parent. The right answers are $91,637 after grants, $27,000
borrowed by the student, $32,288 by the parent, and a whole cost of $159,395.

<!-- answer: workbooks/college-comparison-example.xlsx | Side by side!C9 | $91,637 -->
<!-- answer: workbooks/college-comparison-example.xlsx | Side by side!C11 | $27,000 -->
<!-- answer: workbooks/college-comparison-example.xlsx | Side by side!C12 | $32,288 -->
<!-- answer: workbooks/college-comparison-example.xlsx | Side by side!C19 | $159,395 -->

## Savings goal

How much do I put away each month to have it in time?

```text
Build me a spreadsheet I can open in Google Sheets or Excel. Make it an .xlsx file. If
you can't make files, give me each cell and its formula to paste in. It works out what
to save each month for one goal.

- Inputs: what it is for, what it costs, saved so far, start date, the date I need it,
  the APY on the account, and what I can add a month.
- Count whole months between the two dates. The monthly rate is (1 + APY) to the power
  of 1/12, minus 1. Add money at the end of each month.
- Show the monthly amount it takes, rounded up to the dollar. Then show when I would get
  there at the amount I can add, and how late that is.

Use live formulas, not typed-in results, so everything updates when I change a number.
Put my inputs in yellow boxes at the top with a plain label beside each one. Under them,
put the answer in one plain sentence, then the numbers behind it, then a chart. Leave
results blank until I fill in the inputs. Make it print on letter-size paper. List every
guess you made on my behalf.
```

Test it with a $4,800 goal, $900 saved, January 1, 2027 to June 1, 2028, 4% APY and $175
a month. The right answers are $221 a month, and 5 months late at $175.

<!-- answer: workbooks/savings-and-retirement-calculators-example.xlsx | Savings goal!H15 | $221 -->

## Savings account

What does my balance grow to, and what is a better rate worth?

```text
Build me a spreadsheet I can open in Google Sheets or Excel. Make it an .xlsx file. If
you can't make files, give me each cell and its formula to paste in. It compares the
interest from two savings accounts.

- Inputs: balance now, what I add each month, my APY, another bank's APY, and years.
- The monthly rate is (1 + APY) to the power of 1/12, minus 1. Add money at the end of
  each month.
- Show what I put in, the interest I earn, the balance, and the balance at the other
  bank.

Use live formulas, not typed-in results, so everything updates when I change a number.
Put my inputs in yellow boxes at the top with a plain label beside each one. Under them,
put the answer in one plain sentence, then the numbers behind it, then a chart. Leave
results blank until I fill in the inputs. Make it print on letter-size paper. List every
guess you made on my behalf.
```

Test it with $2,500, $150 a month, 0.45% APY, 4.1% at the other bank and 5 years. The
right answers are $11,657 with $157 of interest, and $13,007 at the other bank.

<!-- answer: workbooks/savings-and-retirement-calculators-example.xlsx | Savings account!H13 | $11,657 -->
<!-- answer: workbooks/savings-and-retirement-calculators-example.xlsx | Savings account!E13 | $157 -->
<!-- answer: workbooks/savings-and-retirement-calculators-example.xlsx | Savings account!K13 | $13,007 -->

## 529 plan

How much of college could these savings cover?

```text
Build me a spreadsheet I can open in Google Sheets or Excel. Make it an .xlsx file. If
you can't make files, give me each cell and its formula to paste in. It forecasts a 529
college savings plan for one child.

- Inputs: child's age, age when college starts, years of college, saved so far, monthly
  amount, growth a year, what one year of college costs today, how much that rises a
  year, and the share I want to cover.
- Grow the savings by month until college starts. The monthly rate is (1 + yearly
  growth) to the power of 1/12, minus 1. Add money at the end of each month.
- Work out the bill for each year of college at that year's price. Bills are due at the
  start of each year, and the savings keep growing until each one is due.
- Share covered is the savings divided by what those bills are worth on the day college
  starts. Show the monthly amount that reaches my share. If college starts now, show the
  amount still needed instead.
- Say that growth is a guess. Tell me to check whether my state gives a tax break, and
  link irs.gov for the 529 rules.

Use live formulas, not typed-in results, so everything updates when I change a number.
Put my inputs in yellow boxes at the top with a plain label beside each one. Under them,
put the answer in one plain sentence, then the numbers behind it, then a chart. Leave
results blank until I fill in the inputs. Make it print on letter-size paper. List every
guess you made on my behalf.
```

Test it with a 6-year-old starting at 18, 4 years, $3,200 saved, $125 a month, 5%
growth, $27,000 a year today, 3% increases and a 50% share. The right answers are
$30,165 saved, 20% covered, and $354 a month to cover half.

<!-- answer: workbooks/savings-and-retirement-calculators-example.xlsx | 529 plan!B17 | $30,165 -->
<!-- answer: workbooks/savings-and-retirement-calculators-example.xlsx | 529 plan!H17 | 20% -->
<!-- answer: workbooks/savings-and-retirement-calculators-example.xlsx | 529 plan!K17 | $354 -->

## Retirement: 401(k), 403(b), 457(b) or IRA

Where could I end up, and am I getting the whole match?

```text
Build me a spreadsheet I can open in Google Sheets or Excel. Make it an .xlsx file. If
you can't make files, give me each cell and its formula to paste in. It forecasts my
retirement savings, one row a year.

- Inputs: age this year, age I want to stop, saved so far, yearly pay, share of pay I
  put in, what my employer adds per dollar, the share of pay the match stops at, what I
  put in an IRA a year, yearly raise, growth, inflation, and the share I would draw a
  year.
- Look up this year's limits at irs.gov, including the extra for age 50 and up and for
  ages 60 to 63. Put them in yellow boxes with the link and the date. Cap what I put in
  at the limit, and raise the limits with inflation.
- The match is on my own money up to the share where it stops. Each year, grow the
  balance and then add that year's money at the end. My IRA amount rises with my raises.
- Show the balance in today's dollars, what I could draw a month, and how much match I
  miss a year. Chart my growth guess, 2 points lower and 2 points higher.
- If I say it is a 403(b), add a box for the 15-year catch-up and tell me to ask the
  plan whether I qualify. Say that taxes, a pension and Social Security are left out.

Use live formulas, not typed-in results, so everything updates when I change a number.
Put my inputs in yellow boxes at the top with a plain label beside each one. Under them,
put the answer in one plain sentence, then the numbers behind it, then a chart. Leave
results blank until I fill in the inputs. Make it print on letter-size paper. List every
guess you made on my behalf.
```

Test it with age 34 stopping at 67, $28,000 saved, $62,000 of pay, 5% put in, $0.50 per
dollar up to 6%, $600 to an IRA, 3% raises, 6% growth, 2.5% inflation and a 4% draw. The
right answers are $409,271 in today's dollars, $1,364 a month, and $310 of match missed
a year.

<!-- answer: workbooks/savings-and-retirement-calculators-example.xlsx | Retirement!B21 | $409,271 -->
<!-- answer: workbooks/savings-and-retirement-calculators-example.xlsx | Retirement!E21 | $1,364 -->
<!-- answer: workbooks/savings-and-retirement-calculators-example.xlsx | Retirement!H21 | $310 -->

## Bills that come once or twice a year

Car insurance, registration, gifts and school costs, turned into one monthly amount.

```text
Build me a spreadsheet I can open in Google Sheets or Excel. Make it an .xlsx file. If
you can't make files, give me each cell and its formula to paste in. It turns my once-a-
year bills into one amount to set aside each month.

- Inputs: a start date, and up to 12 bills with a name, the amount, times a year, the
  next due date, and what I have saved for it.
- For each bill, set aside what is still missing divided by the months until it is due,
  with 1 month as the least.
- Show the total to set aside now, rounded up to the dollar. Then show what it settles
  to once each bill has been paid once: every bill's yearly cost divided by 12.

Use live formulas, not typed-in results, so everything updates when I change a number.
Put my inputs in yellow boxes at the top with a plain label beside each one. Under them,
put the answer in one plain sentence, then the numbers behind it, then a chart. Leave
results blank until I fill in the inputs. Make it print on letter-size paper. List every
guess you made on my behalf.
```

Test it from January 1, 2027 with car insurance ($780, twice a year, due April 15, $300
saved), registration ($240, June 1), gifts ($600, December 1), renters insurance ($190,
September 1), school supplies ($350, August 1) and a vet checkup ($160, May 1, $60
saved). The right answers are $362 a month now, and $259 once it settles.

<!-- answer: workbooks/savings-and-retirement-calculators-example.xlsx | Yearly bills!B23 | $362 -->
<!-- answer: workbooks/savings-and-retirement-calculators-example.xlsx | Yearly bills!E23 | $259 -->

## Print any of them

If a sheet spills onto extra pages, paste this:

```text
Set this workbook up to print. Use letter-size paper, portrait, with half-inch margins.
Fit each tab to one page wide. Repeat the header row on long tables. Add one tab called
Report that pulls every answer sentence onto a single page, and link it so it updates.
```

MIT license. Copy, change and share them.

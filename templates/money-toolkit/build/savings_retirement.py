"""Savings calculators: a goal, a savings account, a 529 plan, retirement accounts, and bills that aren't monthly.

Every calculator works on its own. The Report tab repeats each one's answer in a sentence.
"""
import datetime as dt

from style import *

W = [3] + [9.3] * 12
D = dt.date
NB, AGES = 12, 60
BILLS = [("Car insurance", 780, 2, D(2027, 4, 15), 300), ("Car registration", 240, 1, D(2027, 6, 1), 0),
         ("Holiday gifts", 600, 1, D(2027, 12, 1), 0), ("Renters insurance", 190, 1, D(2027, 9, 1), 0),
         ("School supplies", 350, 1, D(2027, 8, 1), 0), ("Vet checkup", 160, 1, D(2027, 5, 1), 60)]


def whole(x):
    """The next whole dollar. Without the MAX, zero minus the tiny allowance would round away from zero to -1."""
    return f"ROUNDUP(MAX(0,{x}-0.000001),0)"


def note(s, a, b, text):
    s.merge_cells(f"{a}:{b}")
    put(s, a, text, f(11, c=MID), al=Alignment(wrap_text=True, vertical="top"))


def whole_months(start, end):
    """Months that finish on or before the end date, so January 31 to February 1 is none."""
    raw = f"((YEAR({end})-YEAR({start}))*12+MONTH({end})-MONTH({start}))"
    return f"({raw}-IF(EDATE({start},{raw})>{end},1,0))"


def build(sample, out):
    wb = new_book()
    X = lambda v: v if sample else None
    e = wb.create_sheet("Engine")
    start_here(
        wb, "Savings and retirement calculators", "What to put away each month, and what it could turn into.",
        [
            "Pick the tab for your question. Each one works by itself, so you can skip the rest.",
            '"Savings goal": what to put away each month to have the money by a date.',
            '"Savings account": what a balance grows to, and what a better rate is worth.',
            '"529 plan": how much of a child\'s college your savings could cover.',
            '"Retirement": a 401(k), 403(b), 457(b) or IRA, with the employer match and the 2027 limits.',
            '"Yearly bills": the ones that come once or twice a year, turned into one monthly amount.',
            '"Report" puts every answer on one page you can print.',
        ],
        ([SAMPLE_NOTE] if sample else []) + [
            "Yellow boxes are yours to fill in. Everything else fills itself in, so leave it alone.",
            "Type rates with the percent sign, like 4.1%.",
            "Growth rates are guesses. Money in stocks and funds can lose value, and nobody can promise a rate. Try a low guess and a high one.",
            "The IRS posts new limits each fall. They sit in yellow boxes at the bottom of Retirement, so you can change them.",
        ] + COMMON_NOTES)

    # ---- Savings goal
    s = sheet(wb, "Savings goal", W, GOLD)
    title(s, "Savings goal", "What to put away each month to have it in time.", 13)
    fields(s, 4, [
        ("What it is for", X("New apartment"), None, None),
        ("What it costs", X(4800), MONEY, None),
        ("Saved so far", X(900), MONEY, None),
        ("Starting", X(D(2027, 1, 1)), DATE, None),
        ("When you need it", X(D(2028, 6, 1)), DATE, None),
        ("Rate the account pays", X(0.04), "0.00%", "The APY on your statement. Zero is fine."),
        ("What you can add a month", X(175), MONEY, "Leave it blank to see only what it takes."),
    ], vc="F")
    e["A1"], e["A2"], e["A3"], e["A4"], e["A5"] = "Months", "Monthly rate", "Grown", "Needed", "Months at yours"
    q = lambda n: f"'Savings goal'!$F${n}"
    e["B1"] = f"=IF(AND(N({q(7)})>0,N({q(8)})>0),MAX(0,{whole_months(q(7), q(8))}),0)"
    e["B2"] = f"=(1+{q(9)})^(1/12)-1"
    e["B3"] = f"={q(6)}*(1+B2)^B1"
    e["B4"] = f"=IF(B1=0,MAX(0,{q(5)}-{q(6)}),MAX(0,({q(5)}-B3)/IF(B2=0,B1,((1+B2)^B1-1)/B2)))"
    e["B5"] = f"=IF({q(6)}>={q(5)},0,IF(N({q(10)})=0,-1,ROUNDUP(MAX(0,IF(B2=0,({q(5)}-{q(6)})/{q(10)},NPER(B2,-{q(10)},-{q(6)},{q(5)}))-0.000001),0)))"
    ok = "AND(N($F$5)>0,N($F$7)>0,N($F$8)>0)"
    late = "(Engine!$B$5-Engine!$B$1)"
    need = whole("Engine!$B$4")
    banner(s, 12, f'=IF({ok},IF(Engine!$B$4<=0,IF($F$6>=$F$5,"You already have enough put away.","Interest alone should cover the last "&{dollars(whole("$F$5-$F$6"))}&" in time, if the rate holds."),IF(Engine!$B$1=0,"You need "&{dollars(need)}&" more right away.","Put away "&{dollars(need)}&" a month to have "&{dollars("$F$5")}&" by "&TEXT($F$8,"mmmm yyyy")&"."))'
           f'&IF(OR(Engine!$B$5<=0,Engine!$B$1=0),""," At "&{dollars("$F$10")}&" a month you get there in "&{span("Engine!$B$5")}&IF({late}>0,", "&{span(late)}&" late.",", in time.")),"Fill in the yellow boxes to see what it takes.")', 13)
    tiles(s, 14, [("Still to save", f'=IF({ok},MAX(0,$F$5-$F$6),"")', MONEY), ("Months to go", f'=IF({ok},Engine!$B$1,"")', "0"),
                  ("Needed a month", f'=IF({ok},{need},"")', MONEY),
                  ("You get there", f'=IF(AND({ok},Engine!$B$5>=0,Engine!$B$5<=1200),EDATE($F$7,Engine!$B$5),"")', "mmm yyyy")])
    sec(s, "B17", "Your balance, month by month")
    e["D1"], e["E1"], e["F1"] = "Month", "At the amount it takes", "At what you can add"
    for i in range(13):
        r = 2 + i
        grow = lambda add: f"IF($B$2=0,{q(6)}+{add}*D{r},{q(6)}*(1+$B$2)^D{r}+{add}*((1+$B$2)^D{r}-1)/$B$2)"
        e[f"D{r}"], e[f"E{r}"], e[f"F{r}"] = f"=ROUND($B$1*{i}/12,1)", f"={grow('$B$4')}", f"={grow('N(' + q(10) + ')')}"
        e[f"E{r}"].number_format = e[f"F{r}"].number_format = MONEY
    lines(s, "B18", e, (4, 2, 14), [(5, 2, 14), (6, 2, 14)], 21, 7.2, [GREEN, GOLD], 1)
    small(s, "B33", "Months from the start, left to right. This adds your money at the end of each month.")

    # ---- Savings account
    s = sheet(wb, "Savings account", W)
    title(s, "Savings account", "What a balance grows to, and what a better rate is worth.", 13)
    fields(s, 4, [
        ("Balance now", X(2500), MONEY, None),
        ("You add each month", X(150), MONEY, None),
        ("Rate your account pays", X(0.0045), "0.00%", "The APY, on your statement or the bank's site."),
        ("Rate at another bank", X(0.041), "0.00%", "Leave it blank if you aren't comparing."),
        ("Years", X(5), "0.0", None),
    ], vc="F")
    q = lambda n: f"'Savings account'!$F${n}"
    e["H1"], e["I1"], e["J1"], e["K1"] = "Years", "Your account", "The other bank", "What you put in"
    e["H14"], e["I14"], e["J14"] = "Monthly rate", f"=(1+{q(6)})^(1/12)-1", f"=(1+{q(7)})^(1/12)-1"
    for i in range(11):
        r = 2 + i
        e[f"H{r}"] = f"=ROUND({q(8)}*{i}/10,1)"
        m = f"({q(8)}*12*{i}/10)"
        for c in "IJ":
            e[f"{c}{r}"] = f"=IF({c}$14=0,{q(4)}+{q(5)}*{m},{q(4)}*(1+{c}$14)^{m}+{q(5)}*((1+{c}$14)^{m}-1)/{c}$14)"
        e[f"K{r}"] = f"={q(4)}+{q(5)}*{m}"
        for c in "IJK":
            e[f"{c}{r}"].number_format = MONEY
    ok = "AND(N($F$4)+N($F$5)>0,N($F$8)>0)"
    banner(s, 10, f'=IF({ok},"In "&$F$8&IF($F$8=1," year"," years")&" you would have about "&{dollars("Engine!$I$12")}&". "&{dollars("Engine!$I$12-Engine!$K$12")}&" of it is interest."'
           f'&IF(N($F$7)>0," The other bank would pay "&{dollars("ABS(Engine!$J$12-Engine!$I$12)")}&IF(Engine!$J$12>=Engine!$I$12," more."," less."),""),"Fill in the yellow boxes to see it grow.")', 13)
    tiles(s, 12, [("You put in", f'=IF({ok},Engine!$K$12,"")', MONEY), ("Interest you earn", f'=IF({ok},Engine!$I$12-Engine!$K$12,"")', MONEY),
                  ("You would have", f'=IF({ok},Engine!$I$12,"")', MONEY), ("At the other bank", f'=IF(AND({ok},N($F$7)>0),Engine!$J$12,"")', MONEY)])
    sec(s, "B15", "The balance over the years")
    lines(s, "B16", e, (8, 2, 12), [(9, 2, 12), (10, 2, 12)], 21, 7.2, [GREEN, GOLD], 1)
    small(s, "B31", "Banks can change the rate on a savings account any day. Interest is taxed as income, which isn't counted here.")

    # ---- 529 plan
    s = sheet(wb, "529 plan", W, GOLD)
    title(s, "529 plan", "How much of college the savings could cover.", 13)
    fields(s, 4, [
        ("Child's age now", X(6), "0", None),
        ("Age when college starts", 18, "0", None),
        ("Years of college", 4, "0", "From 1 to 6."),
        ("Saved so far", X(3200), MONEY, None),
        ("You add each month", X(125), MONEY, "Grandparents and others can add too."),
        ("Growth a year", X(0.05), PCT, "A guess. Try 2% and 7% as well."),
        ("One year of college today", X(27000), MONEY, "Tuition, housing, food and books."),
        ("College costs go up a year", X(0.03), PCT, "A guess."),
        ("Share you want to save for", X(0.5), "0%", "It doesn't have to be all of it."),
    ], vc="F")
    dv(s, "F6", type="whole", operator="between", formula1="1", formula2="6", error="Type years, from 1 to 6.")
    dv_rate(s, "F12")
    q = lambda n: f"'529 plan'!$F${n}"
    for i, (n, v) in enumerate([
        ("Years to go", f"=MAX(0,{q(5)}-{q(4)})"), ("Monthly growth", f"=(1+{q(9)})^(1/12)-1"),
        ("What a dollar a month becomes", "=IF(N2=0,N1*12,((1+N2)^(N1*12)-1)/N2)"),
        ("Savings when college starts", f"={q(7)}*(1+N2)^(N1*12)+{q(8)}*N3"),
        ("Needed that day for every year", "=SUM(Q2:Q7)"),
        ("A month to reach the share", f"=MAX(0,{q(12)}*N5-{q(7)}*(1+N2)^(N1*12))/IF(N3=0,1,N3)"),
        ("Total bill", "=SUM(P2:P7)"),
    ]):
        e[f"M{1 + i}"], e[f"N{1 + i}"] = n, v
    e["P1"], e["Q1"] = "Bill that year", "Needed when college starts"
    for y in range(6):
        e[f"P{2 + y}"] = f"=IF({y}<{q(6)},{q(10)}*(1+{q(11)})^($N$1+{y}),0)"
        e[f"Q{2 + y}"] = f"=P{2 + y}/(1+{q(9)})^{y}"
    ok, share_need = "AND(N($F$5)>0,N($F$6)>0,N($F$10)>0)", whole("Engine!$N$6")
    banner(s, 14, f'=IF({ok},"The savings could reach "&{dollars("Engine!$N$4")}&" when college starts. That covers about "&TEXT(Engine!$N$4/Engine!$N$5,"0%")&" of the cost."'
           f'&IF(N($F$12)=0,"",IF(Engine!$N$4>=$F$12*Engine!$N$5-0.005," You are on track for the share you picked."," To cover "&TEXT($F$12,"0%")&IF(Engine!$N$3=0,", you need about "&{dollars(share_need)}&" more now.",", put in about "&{dollars(share_need)}&" a month."))),"Fill in the yellow boxes to see how far it goes.")', 13, 54)
    tiles(s, 16, [("Saved by then", f'=IF({ok},Engine!$N$4,"")', MONEY), ("Bill for every year", f'=IF({ok},Engine!$N$7,"")', MONEY),
                  ("Share covered", f'=IF({ok},Engine!$N$4/Engine!$N$5,"")', "0%"),
                  ('=IF(AND(N($F$5)>0,Engine!$N$3=0),"Still needed now","A month for your share")', f'=IF({ok},{share_need},"")', MONEY)])
    sec(s, "B19", "What you put in, and what it could become")
    e["S1"], e["T1"], e["U1"] = "Age", "Savings with growth", "What you put in"
    for i in range(11):
        r, m = 2 + i, f"($N$1*12*{i}/10)"
        e[f"S{r}"] = f"=ROUND(N({q(4)})+$N$1*{i}/10,1)"
        e[f"T{r}"] = f"={q(7)}*(1+$N$2)^{m}+{q(8)}*IF($N$2=0,{m},((1+$N$2)^{m}-1)/$N$2)"
        e[f"U{r}"] = f"={q(7)}+{q(8)}*{m}"
        e[f"T{r}"].number_format = e[f"U{r}"].number_format = MONEY
    lines(s, "B20", e, (19, 2, 12), [(20, 2, 12), (21, 2, 12)], 21, 7, [GREEN, GOLD], 1)
    small(s, "B34", "The child's age, left to right.")
    sec(s, "B36", "Rules worth knowing")
    note(s, "B37", "M44", "The IRS doesn't let you deduct what you put in, but growth comes out tax-free when it pays for approved costs. Some states give their own tax break, so check yours. "
         "Approved costs include college, apprenticeships, some training programs, up to $20,000 a year for K-12, and up to $10,000 in a lifetime toward student loans. "
         "If the child doesn't use it all, you can change to another family member. Or up to $35,000 in a lifetime can move to the child's own Roth IRA, if the account has been open at least 15 years. "
         "Yearly Roth limits apply, and money added in the last 5 years can't move. "
         "In 2027 one person can give a child $20,000 without filing a gift tax return, and that counts 529 money. IRS, read December 28, 2026.")

    # ---- Retirement
    s = sheet(wb, "Retirement", W)
    title(s, "Retirement", "A 401(k), 403(b), 457(b) or IRA, with the match counted.", 13)
    fields(s, 4, [
        ("Age you turn this year", X(34), "0", None),
        ("Age you want to stop", X(67), "0", None),
        ("Saved so far, all accounts", X(28000), MONEY, None),
        ("Pay a year, before taxes", X(62000), MONEY, None),
        ("Share of pay you put in", X(0.05), PCT, "401(k), 403(b) or 457(b)."),
        ("Employer adds, per dollar", X(0.5), "$0.00", "0.50 means 50 cents for each dollar you put in."),
        ("On up to this share of pay", X(0.06), PCT, "Ask HR: \"What is the match, and up to what percent?\""),
        ("Extra 403(b) room a year", X(0), MONEY, "Only if your 403(b) plan confirms the 15-year rule."),
        ("You put in an IRA a year", X(600), MONEY, "Roth or regular."),
        ("Your pay goes up a year", X(0.03), PCT, "A guess."),
        ("Growth a year", X(0.06), PCT, "A guess. The chart shows 2 points lower and higher."),
        ("Prices go up a year", X(0.025), PCT, "A guess. Turns the answer into today's dollars."),
        ("Share you would draw a year", X(0.04), PCT, "A guess, once you stop working."),
    ], vc="F")
    dv_num(s, "F11", 0, 3000, "The 15-year rule allows up to $3,000 a year.")
    sec(s, "B45", "Yearly limits, from the IRS")
    fields(s, 46, [
        ("401(k), 403(b), 457(b): you put in", 25500, MONEY, "2027. All 401(k) and 403(b) plans share this one limit."),
        ("More if you are 50 or older", 8500, MONEY, "2027."),
        ("More at ages 60 to 63 instead", 11750, MONEY, "2027, if your plan allows it."),
        ("IRA: you put in", 7500, MONEY, "2027, all your IRAs together."),
        ("IRA: more if 50 or older", 1100, MONEY, "2027."),
    ], vc="F")
    k = {n: f"Retirement!$F${4 + i}" for i, n in enumerate("age stop have pay share rate cap extra ira raise grow inf draw".split())}
    lim = {n: f"Retirement!$F${46 + i}" for i, n in enumerate("base c50 c60 ira ira50".split())}
    cols = dict(zip("t age pay you match ira low mid high real room".split(), [L(i) for i in range(23, 34)]))
    c = cols
    for n, a in cols.items():
        e[f"{a}1"] = n
    e[f"{c['t']}2"], e[f"{c['age']}2"] = 0, f"={k['age']}"
    for n in ("low", "mid", "high", "real"):
        e[f"{c[n]}2"] = f"=N({k['have']})"
    for t in range(1, AGES + 1):
        r = 2 + t
        on = f"{c['age']}{r}<{k['stop']}"
        a, up = f"{c['age']}{r}", f"(1+{k['inf']})^({t}-1)"
        e[f"{c['t']}{r}"], e[a] = t, f"={k['age']}+{t}-1"
        e[f"{c['pay']}{r}"] = f"=IF({on},{k['pay']}*(1+{k['raise']})^({t}-1),0)"
        # The 15-year rule adds up to $15,000 in a lifetime.
        e[f"{c['room']}{r}"] = (f"=({lim['base']}+IF(AND({a}>=60,{a}<=63),{lim['c60']},IF({a}>=50,{lim['c50']},0)))*{up}"
                                f"+MAX(0,MIN({k['extra']},15000-{k['extra']}*({t}-1)))")
        e[f"{c['you']}{r}"] = f"=MIN({c['pay']}{r}*{k['share']},{c['room']}{r})"
        e[f"{c['match']}{r}"] = f"={k['rate']}*MIN({c['you']}{r},{c['pay']}{r}*{k['cap']})"
        e[f"{c['ira']}{r}"] = f"=IF({on},MIN({k['ira']}*(1+{k['raise']})^({t}-1),({lim['ira']}+IF({a}>=50,{lim['ira50']},0))*{up}),0)"
        for n, d in (("low", "-0.02"), ("mid", ""), ("high", "+0.02")):
            e[f"{c[n]}{r}"] = f"={c[n]}{r - 1}*(1+{k['grow']}{d})+{c['you']}{r}+{c['match']}{r}+{c['ira']}{r}"
        e[f"{c['real']}{r}"] = f"={c['mid']}{r}/(1+{k['inf']})^{t}"
    last = 2 + AGES
    yrs = f"MAX(0,MIN({AGES},{k['stop']}-{k['age']}))"
    end = lambda n: f"INDEX(Engine!${c[n]}$2:${c[n]}${last},{yrs}+1)"
    total = lambda n: f"SUM(Engine!${c[n]}$3:${c[n]}${last})"
    ok = "AND(N($F$4)>0,N($F$5)>$F$4)"
    real, mid = end("real"), end("mid")
    yours, theirs = f"{total('you')}+{total('ira')}", total("match")
    missed = f"MAX(0,$F$9*$F$7*$F$10-Engine!${c['match']}$3)"
    over = f"$F$7*$F$8>Engine!${c['room']}$3+0.005"
    banner(s, 18, f'=IF({ok},"By age "&$F$5&" you could have about "&{dollars(f"ROUND({real},-3)")}&" in today\'s dollars. "&IF({missed}>=1,"You are leaving about "&{dollars(missed)}&" a year of your employer\'s match behind.",'
           f'IF($F$9*$F$10*$F$7>0,"You are getting the full match.",""))&IF({over}," You typed more than the yearly limit, so this uses the limit.",""),"Fill in the yellow boxes to see where you could end up.")', 13, 54)
    tiles(s, 20, [("In today's dollars", f'=IF({ok},{real},"")', MONEY), ("To draw a month, today's $", f'=IF({ok},{real}*$F$16/12,"")', MONEY),
                  ("Match missed a year", f'=IF({ok},{missed},"")', MONEY), ("Your limit this year", f'=IF({ok},Engine!${c["room"]}$3,"")', MONEY)])
    s.conditional_formatting.add("H21:J21", FormulaRule(formula=["AND(ISNUMBER($H$21),$H$21>=1)"], font=f(20, True, RED), fill=fill(PINK)))
    s.merge_cells("B22:M22")
    s.row_dimensions[22].height = 32
    put(s, "B22", f'=IF({ok},"Without taking prices into account, the balance would read "&{dollars(mid)}&". You would have put in "&{dollars(yours)}&" and your employer "&{dollars(theirs)}&".","")',
        f(11, c=MID), al=Alignment(wrap_text=True, vertical="top"))
    sec(s, "B24", "How it could grow, in the dollars of each year")
    a0 = 35
    for i, n in enumerate(("Age", "Your guess", "2 points lower", "2 points higher")):
        e.cell(1, a0 + i, n)
    for i in range(11):
        r, w = 2 + i, f"ROUND({yrs}*{i}/10,0)"
        e.cell(r, a0, f"=N({k['age']})+{w}")
        for j, n in enumerate(("mid", "low", "high"), 1):
            e.cell(r, a0 + j, f"=INDEX({c[n]}$2:{c[n]}${last},{w}+1)").number_format = MONEY
    lines(s, "B25", e, (a0, 2, 12), [(a0 + 1, 2, 12), (a0 + 2, 2, 12), (a0 + 3, 2, 12)], 21, 7.4, [GREEN, GOLD, BAR], 1)
    small(s, "B40", "Your age, left to right. New money goes in at the end of each year, and the limits rise with prices.")
    note(s, "B41", "M43", "Taxes are not taken out. Money from a regular 401(k), 403(b) or IRA is taxed as income when you draw it. Roth money mostly isn't. A pension or Social Security comes on top of this.")
    note(s, "B52", "M57", "In 2027 you can put the full amount in a Roth IRA if you file single and make under $158,000, or file jointly and make under $250,000. It shrinks to zero at $173,000 and $260,000. "
         "Some 403(b) plans let people with 15 years at the same school, hospital or church put in up to $3,000 more a year, up to $15,000 in a lifetime. The plan has to work out your amount. "
         "A government 457(b) has its own limit, separate from a 403(b). IRS, read December 28, 2026.")

    # ---- Yearly bills
    s = sheet(wb, "Yearly bills", W, GOLD)
    title(s, "Yearly bills", "Bills that come once or twice a year, turned into one monthly amount.", 13)
    put(s, "B4", "Starting", f(12, True))
    s.merge_cells("F4:G4")
    inp(s, "F4", X(D(2027, 1, 1)), DATE)
    s["G4"].border = BOX
    dv_date(s, "F4")
    hd = [("B", "D", "Bill"), ("E", "F", "Amount"), ("G", "G", "Times a year"), ("H", "I", "Next due"), ("J", "K", "Saved for it"), ("L", "M", "Set aside a month")]
    for a, b, h in hd:
        if a != b:
            s.merge_cells(f"{a}6:{b}6")
        head(s, 6, s[f"{a}1"].column, [h], {"Amount", "Times a year", "Next due", "Saved for it", "Set aside a month"})
    s.row_dimensions[6].height = 34
    e["AO1"], e["AP1"], e["AQ1"] = "Bill", "Set aside a month", "Settles to"
    for i in range(NB):
        r = 7 + i
        v = BILLS[i] if sample and i < len(BILLS) else (None,) * 5
        months = f"MAX(1,{whole_months('$F$4', f'H{r}')})"
        out_f = f'=IF(AND(N(E{r})>0,N(H{r})>0,N($F$4)>0),MAX(0,E{r}-J{r})/{months},"")'
        for (a, b, _), x, nf in zip(hd, (*v, out_f), (None, MONEY, "0", DATE, MONEY, CENTS)):
            if a != b:
                s.merge_cells(f"{a}{r}:{b}{r}")
            if a == "L":
                put(s, f"{a}{r}", x, nf=nf, bd=True)
            else:
                inp(s, f"{a}{r}", x, nf)
            for col in range(s[f"{a}1"].column, s[f"{b}1"].column + 1):
                s.cell(r, col).border = BOX
        s.row_dimensions[r].height = 21
        e[f"AO{2 + i}"] = f"=IF('Yearly bills'!B{r}=\"\",\"\",'Yearly bills'!B{r})"
        e[f"AP{2 + i}"] = f"=N('Yearly bills'!L{r})"
        e[f"AQ{2 + i}"] = f"=IF('Yearly bills'!L{r}=\"\",0,'Yearly bills'!E{r}*IF(N('Yearly bills'!G{r})=0,1,'Yearly bills'!G{r})/12)"
        e[f"AP{2 + i}"].number_format = e[f"AQ{2 + i}"].number_format = '$#,##0;-$#,##0;'
    z = 6 + NB
    dv_num(s, f"E7:E{z}")
    dv(s, f"G7:G{z}", type="whole", operator="between", formula1="1", formula2="12", error="Type how many times a year, from 1 to 12.")
    dv_date(s, f"H7:H{z}")
    dv_num(s, f"J7:J{z}")
    now, later = f"SUM(Engine!$AP$2:$AP${1 + NB})", f"SUM(Engine!$AQ$2:$AQ${1 + NB})"
    banner(s, 20, f'=IF(COUNT($L$7:$L${z})=0,"Fill in the yellow boxes to see one monthly amount.","Set aside about "&{dollars(whole(now))}&" a month for now. Once each bill has been paid once, it settles to about "&{dollars(whole(later))}&" a month.")', 13)
    tiles(s, 22, [("A month for now", f'=IF(COUNT($L$7:$L${z})=0,"",{whole(now)})', MONEY), ("Settles to", f'=IF(COUNT($L$7:$L${z})=0,"",{whole(later)})', MONEY),
                  ("All of them, a year", f'=IF(COUNT($L$7:$L${z})=0,"",{later}*12)', MONEY), ("Biggest one now", f'=IF(COUNT($L$7:$L${z})=0,"",MAX($L$7:$L${z}))', MONEY)])
    sec(s, "B25", "What to set aside for each one now")
    hbar(s, "B26", e, (41, 2, 1 + NB), [(42, 2, 1 + NB)], 21, 9, [BAR])
    small(s, "B45", "Keep this money in its own savings account, so it is there when the bill lands. If the times a year are blank, this counts one.")

    report(wb, (("Savings goal", "B12"), ("Savings account", "B10"), ("529 plan", "B14"), ("Retirement", "B18"), ("Yearly bills", "B20")),
           ["These are estimates from the numbers you typed. Change one and every page updates.",
            "Growth is a guess, not a promise. Plan with the low one, and be glad if the high one happens.",
            "An employer match is part of your pay. If you don't put in enough to get all of it, that part goes uncollected."])
    for name in ("Savings goal", "Savings account", "529 plan", "Retirement", "Yearly bills"):
        print_pages(wb[name], [45] if name == "Retirement" else [], 68)
    finish(wb, ["Start here", "Report", "Savings goal", "Savings account", "529 plan", "Retirement", "Yearly bills", "Engine"],
           ["Engine"], "Report" if sample else "Start here", out)

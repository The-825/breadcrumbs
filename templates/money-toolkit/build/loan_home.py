"""Loan and home calculators: payoff, debt order, student loans, debt-to-income, home price, one-time money.

Every calculator works on its own. The Report tab repeats each one's answer in a sentence.
"""
import datetime as dt

from style import *

NM = 360  # 30 years of months
D = dt.date
GUIDES = [
    ("Fannie Mae, reviewed by hand", 0.36),
    ("FHA loan, reviewed by hand", 0.43),
    ("Fannie Mae, by hand with strong credit and savings", 0.45),
    ("Fannie Mae, its automated system", 0.50),
]
DEBTS = [("Store card", 640, 0.289, 35), ("Credit card", 4200, 0.2399, 126), ("Car loan", 8900, 0.0725, 285),
         ("Medical bill", 1150, 0, 50), ("Personal loan", 3100, 0.129, 110)]
LOANS = [("Loan 1", 3500, 0.0550), ("Loan 2", 4500, 0.0499), ("Loan 3", 7500, 0.0653), ("Loan 4", 7500, 0.0639)]
ORDER = [("Pay off the credit card", 5200, 5200), ("Fix the roof", 6500, 9800), ("Three months of bills in savings", 7500, 9000),
         ("New water heater", 1400, 2300), ("Paint the house", 3000, 5500)]


def dollars(x):
    return f'TEXT({x},"$#,##0")'


def span(n):
    """A month count as '3 years 4 months'."""
    y, m = f"INT(({n})/12)", f"MOD({n},12)"
    return (f'IF({y}>0,{y}&IF({y}=1," year"," years"),"")&IF(AND({y}>0,{m}>0)," ","")'
            f'&IF({m}>0,{m}&IF({m}=1," month"," months"),"")')


def fields(s, r, rows, lc="B", vc="E"):
    """Yellow boxes, one per row: (label, value, format, help)."""
    for i, (label, v, nf, tip) in enumerate(rows):
        q = r + i
        put(s, f"{lc}{q}", label)
        nxt = L(s[f"{vc}{q}"].column + 1)
        s.merge_cells(f"{vc}{q}:{nxt}{q}")
        inp(s, f"{vc}{q}", v, nf)
        s[f"{nxt}{q}"].border = BOX
        if tip:
            put(s, f"{L(s[f'{vc}{q}'].column + 2)}{q}", tip, f(11, c=MID), al=Alignment(vertical="center", horizontal="left", indent=1))
        s.row_dimensions[q].height = 22
        a = f"{vc}{q}"
        if nf == DATE:
            dv_date(s, a)
        elif nf in (PCT, "0.00%"):
            dv_rate(s, a)
        else:
            dv_num(s, a)


def build(sample, out):
    wb = new_book()
    X = lambda v: v if sample else None
    e = wb.create_sheet("Engine")
    start_here(
        wb, "Loan and home calculators", "What a loan really costs, and what a home really takes.",
        [
            'Pick the tab for your question. Each one works by itself, so you can skip the rest.',
            '"Loan payoff": any car, home or personal loan. See the full payment schedule and what paying extra does.',
            '"Debt payoff": several debts at once. Compare paying the smallest first with paying the highest rate first.',
            '"Student loans": compare paying over 10, 15, 20 and 25 years.',
            '"Debt-to-income": the number lenders look at, next to some published limits.',
            '"Home purchase": the full monthly cost, the cash you need, and a price that fits your limit.',
            '"One-time money": a refund, a bonus or a loan payout. See how far it goes down your list.',
            '"Report" puts every answer on one page you can print.',
        ],
        ([SAMPLE_NOTE] if sample else []) + [
            "Yellow boxes are yours to fill in. Everything else fills itself in, so leave it alone.",
            "Type rates with the percent sign, like 6.5%.",
            "Real lenders set their own rates, fees and rounding. Use these answers to plan and to ask better questions, then go by the lender's papers.",
        ] + COMMON_NOTES)
    W = [3] + [9.3] * 12

    # ---- Loan payoff
    s = sheet(wb, "Loan payoff", W, GOLD)
    title(s, "Loan payoff", "One loan, payment by payment.", 13)
    fields(s, 4, [
        ("Amount borrowed", X(24000), MONEY, None),
        ("Yearly rate", X(0.069), "0.00%", None),
        ("Years to pay", X(5), "0.##", "Up to 30."),
        ("First payment", X(D(2027, 2, 1)), DATE, None),
        ("Extra every month", X(75), MONEY, "Zero if none."),
        ("One extra payment", X(1000), MONEY, "Like a tax refund. Zero if none."),
        ("Made with payment number", X(6), "0", None),
    ])
    dv(s, "E6", type="decimal", operator="between", formula1="0.08", formula2="30", error="Type years, from 1 to 30.")
    ok = "AND(N($E$4)>0,N($E$6)>0)"
    N, P = "Engine!$B$2", "Engine!$B$3"
    e["A2"], e["B2"] = "Payments", f"=IF('Loan payoff'!E6>0,MIN({NM},ROUND('Loan payoff'!E6*12,0)),0)"
    e["A3"], e["B3"] = "Payment", "=IF(AND('Loan payoff'!E4>0,B2>0),ROUND(IF(N('Loan payoff'!E5)=0,'Loan payoff'!E4/B2,-PMT('Loan payoff'!E5/12,B2,'Loan payoff'!E4)),2),0)"
    q0 = 5
    q1 = q0 + NM - 1
    SC = "'Payment schedule'!"
    paid = f"COUNT({SC}$B${q0}:$B${q1})"
    int_x, int_0 = f"SUM({SC}$E${q0}:$E${q1})", f"SUM(Engine!$E$10:$E${9 + NM})"
    banner(s, 12, f'=IF({ok},"The payment is "&TEXT({P},"$#,##0.00")&" a month. "&IF(ROUND({int_0}-{int_x},2)>0,"With the extra, it is paid off in "&{span(paid)}'
           f'&" and you keep "&{dollars(f"{int_0}-{int_x}")}&" that would have gone to interest.","Over "&{span(N)}&" you pay "&{dollars(int_0)}&" in interest."),"Fill in the yellow boxes to see the loan.")', 13, 52)
    tiles(s, 14, [("Monthly payment", f'=IF({ok},{P},"")', CENTS), ("Paid off", f'=IF({ok},MAX({SC}$C${q0}:$C${q1}),"")', "mmm yyyy"),
                  ("Interest you pay", f'=IF({ok},{int_x},"")', MONEY), ("Interest saved", f'=IF({ok},{int_0}-{int_x},"")', MONEY)])
    sec(s, "B17", "What you still owe")
    e["H1"], e["I1"], e["J1"] = "Month", "With your extra", "Without extra"
    for i in range(41):  # 40 even steps, so a 3-year loan and a 30-year loan both fill the chart
        r = 2 + i
        e[f"H{r}"] = f"=ROUND($B$2*{i}/40,0)"
        for col, src in (("I", f"{SC}$H${q0}:$H${q1}"), ("J", f"$F$10:$F${9 + NM}")):
            e[f"{col}{r}"] = f"=IF(H{r}=0,N('Loan payoff'!E4),N(INDEX({src},H{r})))"
            e[f"{col}{r}"].number_format = MONEY
    lines(s, "B18", e, (8, 2, 42), [(9, 2, 42), (10, 2, 42)], 21, 7.5, [GREEN, GOLD], 4)
    small(s, "B33", "Months from the start, left to right.")
    small(s, "B34", 'Every payment is listed in "Payment schedule".')
    sc = sheet(wb, "Payment schedule", [3, 8, 14, 15, 15, 15, 15, 17])
    title(sc, "Payment schedule", "Where each payment goes. This page fills itself in from Loan payoff.", 8)
    names = ["No.", "Date", "Payment", "Interest", "Principal", "Extra", "Still owed"]
    head(sc, q0 - 1, 2, names, set(names))
    lp = "N('Loan payoff'!$E${})".format
    for i in range(NM):
        r = q0 + i
        prev = lp(4) if i == 0 else f"N(H{r - 1})"
        go = f"AND({lp(6)}>0,{prev}>0.004)"
        # The last scheduled payment clears whatever cents rounding left behind.
        for c, v, nf in (
            ("B", f'=IF({go},{i + 1},"")', "0"),
            ("C", f'=IF(B{r}="","",EDATE(IF({lp(7)}=0,DATE(2027,1,1),{lp(7)}),{i}))', "mmm yyyy"),
            ("D", f'=IF(B{r}="","",IF(B{r}={N},{prev}+E{r},MIN({P},{prev}+E{r})))', CENTS),
            ("E", f'=IF(B{r}="","",ROUND({prev}*{lp(5)}/12,2))', CENTS),
            ("F", f'=IF(B{r}="","",D{r}-E{r})', CENTS),
            ("G", f'=IF(B{r}="","",MIN({prev}-F{r},{lp(8)}+IF(B{r}={lp(10)},{lp(9)},0)))', CENTS),
            ("H", f'=IF(B{r}="","",ROUND({prev}-F{r}-G{r},2))', CENTS),
        ):
            put(sc, f"{c}{r}", v, f(11), nf=nf)
        k = 10 + i
        p0 = lp(4) if i == 0 else f"F{k - 1}"
        e[f"D{k}"] = i + 1
        e[f"E{k}"] = f"=IF({p0}>0,ROUND({p0}*{lp(5)}/12,2),0)"
        e[f"F{k}"] = f"=IF(D{k}>=$B$2,0,MAX(0,ROUND({p0}+E{k}-$B$3,2)))"
    sc.freeze_panes = f"A{q0}"
    sc.print_title_rows = f"{q0 - 1}:{q0 - 1}"
    e["D9"], e["E9"], e["F9"] = "No.", "Interest", "Owed without extra"

    # ---- Debt payoff
    d = wb.create_sheet("Debts")
    s = sheet(wb, "Debt payoff", W, GOLD)
    title(s, "Debt payoff", "Several debts, two ways to clear them.", 13)
    small(s, "B3", "When one debt is gone, its payment moves to the next one. Use what you owe today and stop adding to it.")
    ND, R0 = 6, 6
    for a, b, h in (("B", "E", "Debt"), ("F", "G", "You owe"), ("H", "I", "Yearly rate"), ("J", "K", "Smallest payment")):
        s.merge_cells(f"{a}5:{b}5")
        head(s, 5, s[f"{a}1"].column, [h], {"You owe", "Yearly rate", "Smallest payment"})
    for i in range(ND):
        r = R0 + i
        v = DEBTS[i] if sample and i < len(DEBTS) else (None,) * 4
        for (a, b), x, nf in zip((("B", "E"), ("F", "G"), ("H", "I"), ("J", "K")), v, (None, MONEY, "0.00%", MONEY)):
            s.merge_cells(f"{a}{r}:{b}{r}")
            for k in range(s[f"{a}1"].column, s[f"{b}1"].column + 1):
                s.cell(r, k).border = BOX
            inp(s, f"{a}{r}", x, nf)
    s.row_dimensions[5].height = 34
    dv_num(s, "F6:G11")
    dv_rate(s, "H6:I11")
    dv_num(s, "J6:K11")
    put(s, "B13", "Extra you can add each month", f(12, True))
    s.merge_cells("F13:G13")
    inp(s, "F13", X(150), MONEY)
    s["G13"].border = BOX
    dv_num(s, "F13")
    # Debts tab: sort once by each rule, then run the months. Column k is the k-th debt in line.
    T0, T1 = 12, 11 + NM
    q = "'Debt payoff'!"
    d["A1"], d["A2"] = "Total each month", f"=SUMIF({q}F6:F11,\">0\",{q}J6:J11)+N({q}F13)"
    d["B1"] = "Sort keys: smallest first, highest rate first"
    for i in range(ND):
        r = 2 + i
        d[f"B{r}"] = f"=IF(N({q}F{R0 + i})>0,N({q}F{R0 + i})+{i + 1}/100000,1E+12+{i})"
        d[f"C{r}"] = f"=IF(N({q}F{R0 + i})>0,-N({q}H{R0 + i})*1000000+N({q}F{R0 + i})/1000000+{i + 1}/1000000000,1E+12+{i})"
    ways = {}
    for w, (label, key) in enumerate([("Smallest first", "B"), ("Highest rate first", "C")]):
        c0 = 6 + w * 21
        own, ext, bal, tot, intr = c0, c0 + 6, c0 + 12, c0 + 18, c0 + 19
        d.cell(1, c0, label)
        for k in range(ND):
            at = f"MATCH(SMALL(${key}$2:${key}$7,{k + 1}),${key}$2:${key}$7,0)"
            c = L(own + k)
            d[f"{c}2"] = f"={at}"
            d[f"{c}3"] = f'=IF(N(INDEX({q}$F$6:$F$11,{c}2))>0,INDEX({q}$B$6:$B$11,{c}2)&"","")'
            for row, col in ((4, "F"), (5, "H"), (6, "J")):
                d[f"{c}{row}"] = f"=N(INDEX({q}${col}$6:${col}$11,{c}2))"
            b = L(bal + k)
            d[f"{b}{T0 - 1}"] = f"={c}4"
            d[f"{c}7"] = f'=IF({c}3="","",IFERROR(MATCH(0,{b}{T0}:{b}{T1},0),"over 30 years"))'
        d[f"{L(tot)}{T0 - 2}"] = label
        d[f"{L(tot)}{T0 - 1}"] = f"=SUM({L(bal)}{T0 - 1}:{L(bal + 5)}{T0 - 1})"
        for i in range(NM):
            r = T0 + i
            for k in range(ND):
                o, x, b = L(own + k), L(ext + k), L(bal + k)
                d[f"{o}{r}"] = f"=ROUND({b}{r - 1}*(1+{o}$5/12),2)"
                before = f"-SUM({L(ext)}{r}:{L(ext + k - 1)}{r})" if k else ""
                d[f"{x}{r}"] = f"=MIN({o}{r}-MIN({o}{r},{o}$6),MAX(0,{L(intr)}{r}{before}))"
                d[f"{b}{r}"] = f"=ROUND({o}{r}-MIN({o}{r},{o}$6)-{x}{r},2)"
            # Money left for extra payments after every smallest payment is made.
            d[f"{L(intr)}{r}"] = "=$A$2-" + "-".join(f"MIN({L(own + k)}{r},{L(own + k)}$6)" for k in range(ND))
            d[f"{L(tot)}{r}"] = f"=SUM({L(bal)}{r}:{L(bal + 5)}{r})"
        tl = L(tot)
        months = f"Debts!${tl}$3"
        d[f"{tl}3"] = f"=IF({tl}{T0 - 1}=0,0,IFERROR(MATCH(0,{tl}{T0}:{tl}{T1},0),0))"
        d[f"{tl}4"] = (f"=SUM({L(own)}{T0}:{L(own + 5)}{T1})-SUM({L(bal)}{T0 - 1}:{L(bal + 5)}{T1 - 1})")
        ways[label] = (months, f"Debts!${tl}$4", own, tot)
    m1, i1, own1, tot1 = ways["Smallest first"]
    m2, i2, own2, tot2 = ways["Highest rate first"]
    has = f"Debts!${L(tot1)}${T0 - 1}>0"
    done = f"AND({m1}>0,{m2}>0)"
    banner(s, 15, f'=IF({has},IF({done},"Highest rate first clears everything in "&{span(m2)}&". "&IF(ROUND({i1}-{i2},0)>0,"It costs "&{dollars(f"{i1}-{i2}")}&" less interest than smallest first. "'
           f'&"Smallest first knocks out the small ones early, which some people find easier to stick with.","Both ways cost about the same here."),"These payments don\'t clear the debt in 30 years. Add more each month, or ask the lender for a lower rate."),"Fill in the yellow boxes to compare.")', 13, 54)
    for a, b, h in (("B", "E", ""), ("F", "I", "Smallest first"), ("J", "M", "Highest rate first")):
        s.merge_cells(f"{a}17:{b}17")
        head(s, 17, s[f"{a}1"].column, [h], {"Smallest first", "Highest rate first"})
    for i, (label, v1, v2, nf) in enumerate([("Debt free in", m1, m2, None), ("Interest you pay", i1, i2, MONEY)]):
        r = 18 + i
        s.merge_cells(f"B{r}:E{r}")
        put(s, f"B{r}", label, bd=True)
        for a, b, m, v in (("F", "I", m1, v1), ("J", "M", m2, v2)):
            s.merge_cells(f"{a}{r}:{b}{r}")
            val = f'=IF({has},IF({m}>0,{span(m) if nf is None else v},"Over 30 years"),"")'
            put(s, f"{a}{r}", val, f(12, True), SOFT, nf, Alignment(horizontal="right", vertical="center", indent=1), True)
        s.row_dimensions[r].height = 22
    sec(s, "B21", "What you still owe in total")
    e["L1"], e["M1"], e["N1"] = "Month", "Smallest first", "Highest rate first"
    end = f"IF({done},MAX({m1},{m2}),{NM})"
    for i in range(41):  # 40 even steps, so short and long plans both fill the chart
        r = 2 + i
        e[f"L{r}"] = f"=ROUND({end}*{i}/40,0)"
        for c, t in (("M", tot1), ("N", tot2)):
            e[f"{c}{r}"] = f"=INDEX(Debts!${L(t)}${T0 - 1}:${L(t)}${T1},L{r}+1)"
            e[f"{c}{r}"].number_format = MONEY
    lines(s, "B22", e, (12, 2, 42), [(14, 2, 42), (13, 2, 42)], 21, 7.5, [GREEN, GOLD], 4)
    small(s, "B37", "Months from now, left to right.")
    sec(s, "B39", "Which debt to put the extra on")
    for a, b, h in (("B", "B", ""), ("C", "E", "Smallest first"), ("F", "G", "Gone in month"), ("H", "K", "Highest rate first"), ("L", "M", "Gone in month")):
        if a != b:
            s.merge_cells(f"{a}40:{b}40")
        head(s, 40, s[f"{a}1"].column, [h], {"Gone in month"})
    for k in range(ND):
        r = 41 + k
        put(s, f"B{r}", k + 1, f(12, True, GOLD), al=Alignment(horizontal="center"), bd=True)
        for (a, b), own, row in ((("C", "E"), own1, 3), (("F", "G"), own1, 7), (("H", "K"), own2, 3), (("L", "M"), own2, 7)):
            s.merge_cells(f"{a}{r}:{b}{r}")
            put(s, f"{a}{r}", f"=Debts!{L(own + k)}{row}", nf="0" if row == 7 else None, bd=True)

    # ---- Student loans
    s = sheet(wb, "Student loans", W, GOLD)
    title(s, "Student loans", "What a longer plan does to the payment and the total.", 13)
    for a, b, h in (("B", "E", "Loan"), ("F", "G", "You owe"), ("H", "I", "Yearly rate")):
        s.merge_cells(f"{a}4:{b}4")
        head(s, 4, s[f"{a}1"].column, [h], {"You owe", "Yearly rate"})
    NL = 10
    for i in range(NL):
        r = 5 + i
        v = LOANS[i] if sample and i < len(LOANS) else (None,) * 3
        for (a, b), x, nf in zip((("B", "E"), ("F", "G"), ("H", "I")), v, (None, MONEY, "0.00%")):
            s.merge_cells(f"{a}{r}:{b}{r}")
            inp(s, f"{a}{r}", x, nf)
            s[f"{b}{r}"].border = BOX
    dv_num(s, "F5:G14")
    dv_rate(s, "H5:I14")
    put(s, "B16", "Your yearly pay before taxes", f(12, True))
    s.merge_cells("F16:G16")
    inp(s, "F16", X(52000), MONEY)
    s["G16"].border = BOX
    dv_num(s, "F16")
    total = "SUM($F$5:$F$14)"
    terms = [10, 15, 20, 25]
    tier = f"IF({total}<25000,10,IF({total}<50000,15,IF({total}<100000,20,25)))"
    e["P1"], e["Q1"], e["R1"], e["S1"] = "Years", "Payment", "Total interest", "Label"
    for j, y in enumerate(terms):
        c = L(21 + j)
        e[f"{c}1"] = f"{y} years"
        for i in range(NL):
            bal, rt = f"N('Student loans'!F{5 + i})", f"N('Student loans'!H{5 + i})"
            e[f"{c}{2 + i}"] = f"=IF({bal}=0,0,IF({rt}=0,{bal}/{y * 12},-PMT({rt}/12,{y * 12},{bal})))"
        r = 2 + j
        e[f"P{r}"], e[f"S{r}"] = y, f"{y} years"
        e[f"Q{r}"] = f"=SUM({c}2:{c}11)"
        e[f"R{r}"] = f"=Q{r}*{y * 12}-SUM('Student loans'!$F$5:$F$14)"
        e[f"Q{r}"].number_format = e[f"R{r}"].number_format = MONEY
    banner(s, 18, f'=IF({total}>0,"You owe "&{dollars(total)}&" at an average rate of "&TEXT(SUMPRODUCT($F$5:$F$14,$H$5:$H$14)/{total},"0.00%")&". Going from 10 years to 20 drops the payment by "'
           f'&{dollars("Engine!Q2-Engine!Q4")}&" a month and adds "&{dollars("Engine!R4-Engine!R2")}&" in interest.","Fill in the yellow boxes to compare plans.")', 13, 54)
    names = [("B", "D", "Pay it off in"), ("E", "F", "Each month"), ("G", "I", "Interest in all"), ("J", "K", "Share of pay"), ("L", "M", "")]
    for a, b, h in names:
        s.merge_cells(f"{a}20:{b}20")
        head(s, 20, s[f"{a}1"].column, [h], {"Each month", "Interest in all", "Share of pay"})
    for j, y in enumerate(terms):
        r = 21 + j
        for (a, b, _), v, nf in zip(names, (f"{y} years", f'=IF({total}>0,Engine!Q{2 + j},"")', f'=IF({total}>0,Engine!R{2 + j},"")',
                                            f'=IF(AND({total}>0,N($F$16)>0),Engine!Q{2 + j}/($F$16/12),"")',
                                            f'=IF(AND({total}>0,{tier}={y}),"Standard plan*","")'), (None, CENTS, MONEY, PCT, None)):
            s.merge_cells(f"{a}{r}:{b}{r}")
            put(s, f"{a}{r}", v, nf=nf, bd=True)
            s[f"{b}{r}"].border = BOX
    s.merge_cells("B25:M27")
    put(s, "B25", "* The years on the Tiered Standard plan for this balance, if these are all federal loans made on or after July 1, 2026: 10 years under $25,000, "
        "15 up to $49,999, 20 up to $99,999, and 25 from $100,000. Older and private loans differ. Plans based on income are not worked out here. "
        "Check yours at studentaid.gov.", f(11, c=MID), al=Alignment(wrap_text=True, vertical="top"))
    sec(s, "B29", "Payment each month")
    hbar(s, "B30", e, (19, 2, 5), [(17, 2, 5)], 21, 4.6, [BAR])
    sec(s, "B40", "Interest you pay in all")
    hbar(s, "B41", e, (19, 2, 5), [(18, 2, 5)], 21, 4.6, [GOLD])

    # ---- Debt-to-income
    s = sheet(wb, "Debt-to-income", W, GOLD)
    title(s, "Debt-to-income", "How much of your pay is already promised.", 13)
    sec(s, "B4", "Pay each month, before taxes")
    fields(s, 5, [("Your pay", X(5200), MONEY, None), ("A partner's pay", X(0), MONEY, "Only if you will apply together."), ("Other steady income", X(0), MONEY, None)], vc="F")
    sec(s, "B9", "Payments each month")
    fields(s, 10, [
        ("Rent or house payment", X(1250), MONEY, "With property tax, insurance and any HOA."),
        ("Car payments", X(285), MONEY, None), ("Student loans", X(262), MONEY, None),
        ("Credit cards", X(126), MONEY, "The smallest payment on each bill, not the balance."),
        ("Other loans", X(0), MONEY, None), ("Child support or alimony you pay", X(0), MONEY, None),
    ], vc="F")
    small(s, "B16", "Leave out groceries, power, phone and other living costs. Lenders don't count them in this number.")
    inc, pay = "SUM($F$5:$F$7)", "SUM($F$10:$F$15)"
    dti = f"{pay}/{inc}"
    banner(s, 18, f'=IF({inc}>0,"Your debt-to-income is "&TEXT({dti},"0%")&". Of every $100 you earn before taxes, $"&TEXT({dti}*100,"0")&" is already promised to housing and debt.","Fill in the yellow boxes to see your number.")', 13)
    tiles(s, 20, [("All debt", f'=IF({inc}>0,{dti},"")', PCT), ("Housing alone", f'=IF({inc}>0,N($F$10)/{inc},"")', PCT),
                  ("Pay each month", f'=IF({inc}>0,{inc},"")', MONEY), ("Promised", f'=IF({inc}>0,{pay},"")', MONEY)])
    sec(s, "B23", "Next to some published limits")
    e["Z1"], e["AA1"], e["AB1"] = "Name", "Yours", "Limits"
    for i, (name, v) in enumerate([("You", None)] + GUIDES):
        e[f"Z{2 + i}"] = name
        e[f"AA{2 + i}"] = f"=IF(SUM('Debt-to-income'!F5:F7)>0,SUM('Debt-to-income'!F10:F15)/SUM('Debt-to-income'!F5:F7),0)" if i == 0 else 0
        e[f"AB{2 + i}"] = v or 0
        e[f"AA{2 + i}"].number_format = e[f"AB{2 + i}"].number_format = "0%;;"
    hbar(s, "B24", e, (26, 2, 6), [(27, 2, 6), (28, 2, 6)], 21, 6.2, [GREEN, PALE], "0%;;").overlap = 100
    s.merge_cells("B37:M41")
    put(s, "B37", "Different lenders and loans use different limits, and the limit is a ceiling, not a target. FHA: 31% for housing and 43% for all debt when a person reviews the file "
        "and nothing else makes up for a higher number (HUD). Fannie Mae: 36% when a person reviews it, up to 45% with enough credit score and savings, "
        "and up to 50% through its automated system (Selling Guide B3-6-02). Checked December 27, 2026.", f(11, c=MID), al=Alignment(wrap_text=True, vertical="top"))

    # ---- Home purchase
    s = sheet(wb, "Home purchase", W, GOLD)
    title(s, "Home purchase", "The full monthly cost, the cash to get in, and a price that fits.", 13)
    fields(s, 4, [
        ("Home price", X(320000), MONEY, None),
        ("Down payment", X(0.1), PCT, "Share of the price."),
        ("Yearly rate", X(0.065), "0.00%", "Ask two or three lenders."),
        ("Years to pay", X(30), "0", "Most are 30 or 15."),
        ("Property tax a year", X(0.0115), "0.00%", "Share of the price. The county sets it."),
        ("Home insurance a year", X(1900), MONEY, "Get a real quote. It varies a lot."),
        ("HOA each month", X(0), MONEY, "Zero if none."),
        ("Mortgage insurance a year", X(0.006), "0.00%", "Share of the loan. Counted only under 20% down."),
        ("Closing costs", X(0.03), PCT, "Share of the price. Your lender's estimate has the real one."),
        ("Moving and first repairs", X(4000), MONEY, None),
        ("Cash you have for this", X(45000), MONEY, None),
        ("Household pay a month", X(8200), MONEY, "Before taxes."),
        ("Other debt payments a month", X(420), MONEY, "Cars, cards, student loans."),
        ("Your own debt-to-income limit", 0.36, PCT, "36% is a careful pick. See Debt-to-income."),
        ("Home value growth a year", X(0.02), PCT, "A guess. Try zero to be careful."),
    ], vc="F")
    dv(s, "F7", type="whole", operator="between", formula1="1", formula2="30", error="Type years, from 1 to 30.")
    e["AD1"], e["AE1"] = "Each month", "Amount"
    H = "'Home purchase'!$F$"
    hk = {k: H + str(4 + i) for i, k in enumerate("price down rate years tax ins hoa pmi close move cash pay debts limit grow".split())}
    loan = f"({hk['price']}*(1-{hk['down']}))"
    e["AG1"], e["AG2"] = "Payment per dollar borrowed", f"=IF(N({hk['years']})=0,0,IF(N({hk['rate']})=0,1/({hk['years']}*12),-PMT({hk['rate']}/12,{hk['years']}*12,1)))"
    pmi_on = f"IF({hk['down']}<0.2,{hk['pmi']},0)"
    for i, (name, v) in enumerate([
        ("Loan payment", f"={loan}*AG2"), ("Property tax", f"={hk['price']}*{hk['tax']}/12"), ("Home insurance", f"={hk['ins']}/12"),
        ("HOA", f"=N({hk['hoa']})"), ("Mortgage insurance", f"={loan}*{pmi_on}/12"),
    ]):
        e[f"AD{2 + i}"], e[f"AE{2 + i}"] = name, v
        e[f"AE{2 + i}"].number_format = MONEY
    full = "SUM(Engine!$AE$2:$AE$6)"
    ok = "AND(N($F$4)>0,N($F$7)>0)"
    need = "($F$4*($F$5+$F$12)+$F$13)"
    # The most the loan side can cost, divided by what each dollar of price costs per month.
    e["AG4"], e["AG5"] = "Highest price inside your limit", (
        f"=IF(AG2=0,0,MAX(0,({hk['pay']}*{hk['limit']}-{hk['debts']}-{hk['ins']}/12-{hk['hoa']})"
        f"/((1-{hk['down']})*(AG2+{pmi_on}/12)+{hk['tax']}/12)))")
    e["AG7"], e["AG8"] = "Month the loan reaches 80% of the price", (
        f"=IF(OR(N({hk['price']})=0,AG2=0,N({hk['down']})>=0.2),0,ROUNDUP(IF(N({hk['rate']})=0,({loan}-0.8*{hk['price']})/({loan}*AG2),"
        f"NPER({hk['rate']}/12,-{loan}*AG2,{loan},-0.8*{hk['price']})),0))")
    banner(s, 20, f'=IF({ok},"This home costs about "&{dollars(full)}&" a month and takes "&{dollars(need)}&" in cash to get in. "&IF(N($F$15)=0,"Add your pay to see a price that fits.",'
           f'"With your limit of "&TEXT($F$17,"0%")&", the price that fits is about "&{dollars("ROUNDDOWN(Engine!AG5,-3)")}&"."),"Fill in the yellow boxes to see the full cost.")', 13, 54)
    tiles(s, 22, [("Each month", f'=IF({ok},{full},"")', MONEY), ("Cash you need", f'=IF({ok},{need},"")', MONEY),
                  ("Cash left after", f'=IF({ok},$F$14-{need},"")', MONEY), ("Debt-to-income", f'=IF(AND({ok},N($F$15)>0),({full}+$F$16)/$F$15,"")', PCT)])
    s.conditional_formatting.add("H23:J23", FormulaRule(formula=["AND(ISNUMBER($H$23),$H$23<0)"], font=f(20, True, RED), fill=fill(PINK)))
    s.conditional_formatting.add("K23:M23", FormulaRule(formula=["AND(ISNUMBER($K$23),$K$23>$F$17)"], font=f(20, True, RED), fill=fill(PINK)))
    small(s, "B24", "Red means more than the cash you have, or over your own limit.")
    sec(s, "B26", "Where the monthly cost goes")
    hbar(s, "B27", e, (30, 2, 6), [(31, 2, 6)], 21, 5.4, [BAR])
    sec(s, "B39", "What the home is worth and what you owe")
    e["AI1"], e["AJ1"], e["AK1"] = "Year", "Home value", "Still owed"
    for y in range(31):
        r = 2 + y
        e[f"AI{r}"] = y
        e[f"AJ{r}"] = f"={hk['price']}*(1+{hk['grow']})^AI{r}"
        e[f"AK{r}"] = (f"=IF(AI{r}>=N({hk['years']}),0,MAX(0,IF(N({hk['rate']})=0,{loan}*(1-AI{r}/{hk['years']}),"
                       f"-FV({hk['rate']}/12,AI{r}*12,-{loan}*AG2,{loan}))))")
        e[f"AJ{r}"].number_format = e[f"AK{r}"].number_format = MONEY
    lines(s, "B40", e, (35, 2, 32), [(36, 2, 32), (37, 2, 32)], 21, 7.5, [GREEN, GOLD], 5)
    small(s, "B55", "Years after you buy, left to right. Upkeep is not in any of these numbers. Plan for it.")
    s.merge_cells("B56:M58")
    put(s, "B56", f'=IF(Engine!AG8>0,"Your payments bring the loan down to 80% of the price in about "&{span("Engine!AG8")}&". ","")&"On most regular mortgages you can ask to drop mortgage insurance '
        'at 80% of the original value, and the lender must drop it at 78% if you are up to date (CFPB). FHA and VA loans follow other rules."',
        f(11, c=MID), al=Alignment(wrap_text=True, vertical="top"))
    s.row_dimensions[56].height = 18

    # ---- One-time money
    s = sheet(wb, "One-time money", W, GOLD)
    title(s, "One-time money", "A refund, a bonus, a gift or a loan payout. How far does it go?", 13)
    put(s, "B4", "Money coming in", f(12, True))
    s.merge_cells("F4:G4")
    inp(s, "F4", X(21000), MONEY)
    s["G4"].border = BOX
    dv_num(s, "F4")
    small(s, "B5", "List what you want it for, most important first. Not sure of the cost? Put a low and a high guess.")
    hd = [("B", "E", "What for"), ("F", "G", "Low"), ("H", "I", "High"), ("J", "K", "Left if high"), ("L", "M", "Covered?")]
    for a, b, h in hd:
        s.merge_cells(f"{a}7:{b}7")
        head(s, 7, s[f"{a}1"].column, [h], {"Low", "High", "Left if high"})
    NO = 10
    e["AM1"], e["AN1"], e["AO1"] = "What for", "Left if low", "Left if high"
    for i in range(NO):
        r = 8 + i
        v = ORDER[i] if sample and i < len(ORDER) else (None,) * 3
        e[f"AM{2 + i}"] = f"=IF('One-time money'!B{r}=\"\",\"\",'One-time money'!B{r})"
        e[f"AN{2 + i}"] = f"='One-time money'!F$4-SUM('One-time money'!F$8:F{r})"
        before = f"AO{1 + i}" if i else "N('One-time money'!F4)"
        e[f"AO{2 + i}"] = f"={before}-MAX(N('One-time money'!F{r}),N('One-time money'!H{r}))"
        for (a, b, _), x, nf, kind in zip(hd, (v[0], v[1], v[2], f'=IF(B{r}="","",Engine!AO{2 + i})',
                                              f'=IF(OR(B{r}="",N($F$4)=0),"",IF(Engine!AO{2 + i}>=0,"Yes",IF(Engine!AN{2 + i}>=0,"If costs stay low","No")))'),
                                          (None, MONEY, MONEY, MONEY, None), "iiioo"):
            s.merge_cells(f"{a}{r}:{b}{r}")
            if kind == "i":
                inp(s, f"{a}{r}", x, nf)
            else:
                put(s, f"{a}{r}", x, nf=nf, bd=True)
            for k in range(s[f"{a}1"].column, s[f"{b}1"].column + 1):
                s.cell(r, k).border = BOX
    dv_num(s, "F8:I17")
    s.conditional_formatting.add("L8:M17", FormulaRule(formula=['$L8="No"'], font=f(12, True, RED), fill=fill(PINK)))
    s.conditional_formatting.add("L8:M17", FormulaRule(formula=['$L8="Yes"'], font=f(12, True, GREEN), fill=fill(SOFT)))
    low, high = "SUM($F$8:$F$17)", "($F$4-Engine!$AO$11)"
    banner(s, 19, f'=IF(AND(N($F$4)>0,{high}>0),"The whole list runs "&{dollars(low)}&" to "&{dollars(high)}&". "&IF({high}<=$F$4,"It is all covered, even at the high prices.",'
           f'"Even at the high prices, the first "&COUNTIF($L$8:$L$17,"Yes")&" on the list "&IF(COUNTIF($L$8:$L$17,"Yes")=1,"is","are")&" covered."),"Fill in the yellow boxes to see how far it goes.")', 13)
    sec(s, "B21", "Each thing on the list, low and high")
    e["AQ1"], e["AR1"], e["AS1"] = "What for", "Low", "High"
    for i in range(NO):
        r = 8 + i
        e[f"AQ{2 + i}"] = f"=AM{2 + i}"
        e[f"AR{2 + i}"] = f"=N('One-time money'!F{r})"
        e[f"AS{2 + i}"] = f"=MAX(N('One-time money'!F{r}),N('One-time money'!H{r}))"
        e[f"AR{2 + i}"].number_format = e[f"AS{2 + i}"].number_format = MONEY
    shown = 1 + (len(ORDER) if sample else NO)
    hbar(s, "B22", e, (43, 2, shown), [(44, 2, shown), (45, 2, shown)], 21, 8.5, [BAR, GOLD], titled=True)
    small(s, "B39", "If the money is borrowed, like a home equity loan, put it in Loan payoff too. It has to be paid back.")

    # ---- Report
    s = sheet(wb, "Report", [3, 26, 82])
    title(s, "Report", "Every answer on one page. Print it, or save it as a PDF.", 3)
    r = 4
    for tab, cell in (("Loan payoff", "B12"), ("Debt payoff", "B15"), ("Student loans", "B18"), ("Debt-to-income", "B18"),
                      ("Home purchase", "B20"), ("One-time money", "B19")):
        put(s, f"B{r}", tab, f(13, True, GREEN), al=Alignment(vertical="center", horizontal="left", indent=1), bd=True)
        put(s, f"C{r}", f"='{tab}'!{cell}", f(12), al=Alignment(wrap_text=True, vertical="center", horizontal="left", indent=1), bd=True)
        s.row_dimensions[r].height = 58
        r += 1
    sec(s, f"B{r + 1}", "Before you decide")
    for i, t in enumerate(["These are estimates from the numbers you typed. Change one and every page updates.",
                           "Before you sign for a loan, compare the interest you pay in all, not just the monthly payment.",
                           "A free or low-cost housing counselor approved by HUD can go over a home purchase with you: consumerfinance.gov/find-a-housing-counselor"]):
        put(s, f"B{r + 2 + i}", "•", f(14, True, GOLD), al=Alignment(horizontal="right", vertical="top"))
        put(s, f"C{r + 2 + i}", t, al=Alignment(wrap_text=True, vertical="top"))
        s.row_dimensions[r + 2 + i].height = 34
    for name, breaks in (("Loan payoff", []), ("Debt payoff", []), ("Student loans", []), ("Debt-to-income", []),
                         ("Home purchase", [39]), ("One-time money", [])):
        print_pages(wb[name], breaks, 68)
    finish(wb, ["Start here", "Report", "Loan payoff", "Payment schedule", "Debt payoff", "Student loans", "Debt-to-income",
                "Home purchase", "One-time money", "Engine", "Debts"], ["Engine", "Debts"], "Report" if sample else "Start here", out)

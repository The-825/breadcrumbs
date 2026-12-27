"""Household money plan: does the money last until the next check?

For someone on a steady income, or the family member helping them: checks and
bills land on their real dates, and one page shows the lowest day of the month.
"""

import datetime as dt

from style import *

D = dt.date
FREQ = [
    "Every month",
    "Every 2 weeks",
    "Every week",
    "Every 3 months",
    "Once a year",
    "Just once",
    "2nd Wednesday",
    "3rd Wednesday",
    "4th Wednesday",
]
MONTHS = [
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
]
BCAT = [
    "Home",
    "Utilities",
    "Phone and internet",
    "Insurance",
    "Health",
    "Debt payments",
    "Subscriptions",
    "Giving",
    "Savings",
    "Other bills",
]
ECAT = [
    "Groceries",
    "Gas and rides",
    "Eating out",
    "Medicine and copays",
    "Clothes and personal",
    "Gifts and family",
    "Fun",
    "Everything else",
]
INCOME = [
    ("Social Security", 1640, "3rd Wednesday", D(2027, 1, 20)),
    ("Part-time job", 430, "Every 2 weeks", D(2027, 1, 8)),
]
BILLS = [
    ("Rent", "Home", 995, "Every month", D(2027, 1, 1)),
    ("Electric and gas", "Utilities", 118, "Every month", D(2027, 1, 12)),
    ("Water and trash", "Utilities", 64, "Every 3 months", D(2027, 2, 15)),
    ("Phone", "Phone and internet", 45, "Every month", D(2027, 1, 9)),
    ("Internet", "Phone and internet", 55, "Every month", D(2027, 1, 18)),
    ("Car insurance", "Insurance", 372, "Every 3 months", D(2027, 3, 5)),
    ("Credit card payment", "Debt payments", 85, "Every month", D(2027, 1, 14)),
    ("TV streaming", "Subscriptions", 18, "Every month", D(2027, 1, 6)),
    ("Church", "Giving", 20, "Every week", D(2027, 1, 3)),
    ("Car registration", "Other bills", 214, "Once a year", D(2027, 6, 10)),
    ("Savings", "Savings", 50, "Every month", D(2027, 1, 22)),
]
PLAN = [340, 90, 60, 45, 40, 50, 30, 40]
LOG = [
    (D(2027, 1, 2), "Grocery store", "Groceries", 84.12),
    (D(2027, 1, 4), "Pharmacy", "Medicine and copays", 22),
    (D(2027, 1, 5), "Gas", "Gas and rides", 41.5),
    (D(2027, 1, 7), "Lunch with a friend", "Eating out", 27.4),
    (D(2027, 1, 9), "Grocery store", "Groceries", 96.35),
    (D(2027, 1, 11), "Birthday gift", "Gifts and family", 35),
    (D(2027, 1, 13), "Shoes", "Clothes and personal", 52.99),
    (D(2027, 1, 15), "Takeout", "Eating out", 38.2),
    (D(2027, 1, 16), "Grocery store", "Groceries", 71.08),
]
NI, NB, NL = 8, 24, 400
RIGHT = {
    "Amount",
    "First date",
    "First due date",
    "Money in",
    "Bills out",
    "Bills",
    "Everyday money",
    "Everyday plan",
    "In the bank",
    "Left over",
    "Plan for the month",
    "Date",
}


def build(SAMPLE, out):
    wb = new_book()

    # ---------- Start here
    steps = [
        'Open "My numbers". Fill in the yellow boxes: the month, what is in the bank on the 1st, money coming in, and bills.',
        "For each check or bill, put the first date it lands and pick how often it repeats. The plan works out every date after that.",
        "Set a monthly amount for everyday spending, like groceries and gas.",
        'Open "This month". It shows your lowest day, where the money goes, and what is left.',
        'When you spend, add a line in "Spending". It takes a few seconds and updates the chart.',
        'Open "Whole year" to spot the hard months, such as when car insurance comes due.',
    ]
    notes = [
        "Yellow boxes are yours to fill in. Everything else fills itself in, so leave it alone.",
        "Social Security usually pays on a Wednesday set by the birth date: 1st to 10th is the 2nd Wednesday, 11th to 20th is the 3rd, 21st to 31st is the 4th. People on SSI, or who started before May 1997, follow different dates. Check yours at ssa.gov.",
        "If a payday or due date falls on a weekend or holiday, the real date can move by a day or more.",
    ]
    if SAMPLE:
        notes.insert(0, SAMPLE_NOTE)
    start_here(
        wb, "Household money plan", "See if the money lasts until the next check.", steps, notes + COMMON_NOTES
    )

    # ---------- My numbers
    m = sheet(wb, "My numbers", [3, 30, 22, 14, 19, 18], GOLD)
    title(m, "My numbers", "Fill in the yellow boxes. Skip any you don't need.", 6)

    def box(a, v=None, nf=None):
        return inp(m, a, v, nf)

    put(m, "B4", "The month", f(15, True, GREEN))
    for r, (name, v, nf) in enumerate(
        [
            ("Month", "January", None),
            ("Year", 2027, "0"),
            ("In the bank on the 1st", 1310 if SAMPLE else None, MONEY),
            ("Try to never go below", 100 if SAMPLE else None, MONEY),
        ],
        5,
    ):
        put(m, f"B{r}", name)
        box(f"C{r}", v, nf)
        m.row_dimensions[r].height = 22
    put(m, "B10", "Money coming in", f(15, True, GREEN))
    head(m, 11, 2, ["From", "", "Amount", "How often", "First date"], RIGHT)
    I0 = 12
    for k in range(NI):
        r = I0 + k
        x = INCOME[k] if SAMPLE and k < len(INCOME) else (None,) * 4
        box(f"B{r}", x[0])
        box(f"C{r}")
        m.merge_cells(f"B{r}:C{r}")
        box(f"D{r}", x[1], MONEY)
        box(f"E{r}", x[2])
        box(f"F{r}", x[3], DATE)
        m.row_dimensions[r].height = 20
    BH = I0 + NI + 2
    put(m, f"B{BH-1}", "Bills and savings", f(15, True, GREEN))
    head(m, BH, 2, ["Bill", "Type", "Amount", "How often", "First due date"], RIGHT)
    B0 = BH + 1
    for k in range(NB):
        r = B0 + k
        x = BILLS[k] if SAMPLE and k < len(BILLS) else (None,) * 5
        box(f"B{r}", x[0])
        box(f"C{r}", x[1])
        box(f"D{r}", x[2], MONEY)
        box(f"E{r}", x[3])
        box(f"F{r}", x[4], DATE)
        m.row_dimensions[r].height = 20
    EH = B0 + NB + 2
    put(m, f"B{EH-1}", "Everyday spending plan", f(15, True, GREEN))
    print_pages(m, [EH - 1])
    head(m, EH, 2, ["Type", "Plan for the month"], RIGHT)
    E0 = EH + 1
    for k, c in enumerate(ECAT):
        put(m, f"B{E0+k}", c)
        box(f"C{E0+k}", PLAN[k] if SAMPLE else None, MONEY)
        m.row_dimensions[E0 + k].height = 20
    I1, B1, E1 = I0 + NI - 1, B0 + NB - 1, E0 + 7
    dv(m, f"E{I0}:E{I1}", type="list", formula1="Lists!$A$2:$A$10", error="Pick one from the list.")
    dv(m, f"E{B0}:E{B1}", type="list", formula1="Lists!$A$2:$A$10", error="Pick one from the list.")
    dv(m, f"C{B0}:C{B1}", type="list", formula1="Lists!$C$2:$C$11", error="Pick one from the list.")
    dv(m, "C5", type="list", formula1="Lists!$B$2:$B$13", error="Pick a month from the list.")
    dv(m, "C6", type="whole", operator="between", formula1="2020", formula2="2100", error="Type a year, like 2027.")
    for rng in (f"D{I0}:D{I1}", f"D{B0}:D{B1}", f"C{E0}:C{E1}"):
        dv(m, rng, type="decimal", operator="greaterThanOrEqual", formula1="0", error="Type an amount, like 45.")
    for rng in (f"F{I0}:F{I1}", f"F{B0}:F{B1}"):
        dv(m, rng, type="date", operator="greaterThan", formula1="36526", error="Type a date, like 1/15/2027.")
    # a half-filled row silently counting as zero would make the plan look better than it is
    for a, b in ((I0, I1), (B0, B1)):
        put(m, f"G{a-1}", "", f())
        for r in range(a, b + 1):
            need = (
                f"AND(COUNTA(B{r}:F{r})>0,COUNT(D{r})*COUNTA(E{r})*COUNT(F{r})"
                + (f"*COUNTA(C{r})" if a == B0 else "")
                + "=0)"
            )
            put(m, f"G{r}", f'=IF({need},"Finish this row","")', f(12, True, "B3261E"))
    m.column_dimensions["G"].width = 18
    for c in "G":
        for r in (1, 2):
            m[f"{c}{r}"].fill = fill(DEEP)
    m.freeze_panes = "A3"

    # ---------- Lists
    l = wb.create_sheet("Lists")
    for c, (h, v) in enumerate([("How often", FREQ), ("Month", MONTHS), ("Bill type", BCAT), ("Everyday", ECAT)], 1):
        l.cell(1, c, h).font = f(b=True)
        l.column_dimensions[L(c)].width = 24
        for i, x in enumerate(v, 2):
            l.cell(i, c, x).font = f()

    # ---------- Engine: one row per check/bill; A-H facts, then 31 day columns, then 12 month columns
    e = wb.create_sheet("Engine")
    e["A1"] = "First of month"
    e["B1"] = "=DATE('My numbers'!C6,MATCH('My numbers'!C5,Lists!B2:B13,0),1)"
    e["C1"] = "Last of month"
    e["D1"] = "=EOMONTH(B1,0)"
    e["B1"].number_format = e["D1"].number_format = DATE
    for i, h in enumerate(
        ["Kind", "Name", "Type", "Amount", "How often", "First date", "Month gap", "Date this month"], 1
    ):
        e.cell(3, i, h).font = f(b=True)
    DC, YC = 9, 41
    for d in range(31):
        c = e.cell(3, DC + d, f'=IF($B$1+{d}<=$D$1,$B$1+{d},"")')
        c.number_format = "d"
    for k in range(12):
        c = e.cell(3, YC + k, f"=DATE('My numbers'!$C$6,{k+1},1)")
        c.number_format = "mmm"
    R0 = 4
    rows = [("In", I0 + k) for k in range(NI)] + [("Out", B0 + k) for k in range(NB)]

    def nth(freq, first):
        return f"{first}+MOD(4-WEEKDAY({first}),7)+7*(LEFT({freq},1)-1)"

    for k, (kind, src) in enumerate(rows):
        r = R0 + k
        q = f"'My numbers'!"
        e[f"A{r}"] = kind
        e[f"B{r}"] = f'={q}B{src}&""'
        e[f"C{r}"] = "Income" if kind == "In" else f'={q}C{src}&""'
        ok = f'AND(COUNT({q}D{src})=1,{q}E{src}<>"",COUNT({q}F{src})=1' + (
            f',{q}C{src}<>"")' if kind == "Out" else ")"
        )
        e[f"D{r}"] = f"=IF({ok},{q}D{src},0)"
        e[f"E{r}"] = f'={q}E{src}&""'
        e[f"F{r}"] = f"=IF({ok},{q}F{src},0)"
        e[f"F{r}"].number_format = DATE
        e[f"G{r}"] = f"=(YEAR($B$1)-YEAR(F{r}))*12+MONTH($B$1)-MONTH(F{r})"
        due = (
            lambda gap: f'OR(AND(OR($E{r}="Every month",RIGHT($E{r},9)="Wednesday"),{gap}>=0),AND($E{r}="Every 3 months",{gap}>=0,MOD({gap},3)=0),AND($E{r}="Once a year",{gap}>=0,MOD({gap},12)=0),AND($E{r}="Just once",{gap}=0))'
        )
        e[f"H{r}"] = (
            f'=IF($D{r}=0,0,IF({due(f"$G{r}")},IF(RIGHT($E{r},9)="Wednesday",{nth(f"$E{r}","$B$1")},MIN($B$1+DAY($F{r})-1,$D$1)),0))'
        )
        e[f"H{r}"].number_format = DATE
        step = f'IF($E{r}="Every week",7,14)'
        rep = f'OR($E{r}="Every week",$E{r}="Every 2 weeks")'
        for d in range(31):
            x = f"{L(DC+d)}$3"
            e.cell(
                r,
                DC + d,
                f'=IF(OR({x}="",$D{r}=0),0,IF({rep},IF(AND({x}>=$F{r},MOD({x}-$F{r},{step})=0),$D{r},0),IF({x}=$H{r},$D{r},0)))',
            )
        for j in range(12):
            x = f"{L(YC+j)}$3"
            gap = f"((YEAR({x})-YEAR($F{r}))*12+MONTH({x})-MONTH($F{r}))"
            cnt = f"(MAX(0,INT((EOMONTH({x},0)-$F{r})/{step})+1)-MAX(0,INT(({x}-1-$F{r})/{step})+1))"
            e.cell(r, YC + j, f"=IF($D{r}=0,0,$D{r}*IF({rep},{cnt},IF({due(gap)},1,0)))")
    RI = R0 + NI - 1
    RB0 = RI + 1
    RB = R0 + len(rows) - 1

    # ---------- Day by day
    d = sheet(wb, "Day by day", [3, 20, 16, 16, 18, 16, 46])
    title(d, "Day by day", "What should be in the bank each day if you follow the plan.", 7)
    head(d, 4, 2, ["Date", "Money in", "Bills out", "Everyday money", "In the bank", "What happens"], RIGHT)
    for k in range(31):
        r = 5 + k
        col = L(DC + k)
        on = f'Engine!{col}$3=""'
        put(d, f"B{r}", f'=IF({on},"",Engine!{col}$3)', nf="ddd, mmm d")
        put(d, f"C{r}", f'=IF({on},"",SUM(Engine!{col}${R0}:{col}${RI}))', nf='$#,##0;-$#,##0;""')
        put(d, f"D{r}", f'=IF({on},"",SUM(Engine!{col}${RB0}:{col}${RB}))', nf='$#,##0;-$#,##0;""')
        put(d, f"E{r}", f"=IF({on},\"\",SUM('My numbers'!$C${E0}:$C${E1})/DAY(Engine!$D$1))", nf=CENTS)
        prev = "'My numbers'!$C$7" if k == 0 else f"F{r-1}"
        put(d, f"F{r}", f'=IF({on},"",{prev}+C{r}-D{r}-E{r})', f(b=True), nf=MONEY)
        names = "&".join(f'IF(Engine!{col}{q}>0,", "&Engine!$B{q},"")' for q in range(R0, RB + 1))
        put(d, f"G{r}", f'=IF({on},"",MID({names},3,200))', f(11, c=MID))
        for c in "BCDEFG":
            d[f"{c}{r}"].border = Border(bottom=thin)
    d.conditional_formatting.add("B5:G35", FormulaRule(formula=['AND($F5<>"",$F5<$F$3)'], fill=fill("F9DEDC")))
    put(d, "F3", "='My numbers'!C8", f(11, c=MID), nf='"Floor: "$#,##0')
    d.freeze_panes = "A5"

    # ---------- Spending
    p = sheet(wb, "Spending", [3, 18, 34, 26, 16], GOLD)
    title(p, "Spending", "Add a line each time you spend. Leave bills out, they are already in the plan.", 5)
    head(p, 4, 2, ["Date", "Where or what", "Type", "Amount"], RIGHT)
    for k in range(NL):
        r = 5 + k
        x = LOG[k] if SAMPLE and k < len(LOG) else (None,) * 4
        for c, v, nf in zip("BCDE", x, (DATE, None, None, CENTS)):
            put(p, f"{c}{r}", v, f(), INPUT, nf, bd=True)
    PL = 5 + NL - 1
    dv(p, f"D5:D{PL}", type="list", formula1="Lists!$D$2:$D$9", error="Pick one from the list.")
    dv(p, f"B5:B{PL}", type="date", operator="greaterThan", formula1="36526", error="Type a date, like 1/15/2027.")
    dv(
        p,
        f"E5:E{PL}",
        type="decimal",
        operator="between",
        formula1="-100000",
        formula2="100000",
        error="Type an amount, like 24.50.",
    )
    for r in range(5, PL + 1):
        put(
            p,
            f"F{r}",
            f'=IF(AND(COUNTA(B{r}:E{r})>0,COUNT(B{r})*COUNTA(D{r})*COUNT(E{r})=0),"Finish this row","")',
            f(12, True, "B3261E"),
        )
    p.column_dimensions["F"].width = 18
    p["F1"].fill = p["F2"].fill = fill(DEEP)
    p.freeze_panes = "A5"

    # ---------- chart data (on Engine, below)
    Q = R0 + len(rows) + 3
    e[f"A{Q}"] = "Where it goes"
    for k, c in enumerate(BCAT + ["Everyday spending"]):
        r = Q + 1 + k
        e[f"A{r}"] = c
        e[f"B{r}"] = (
            f"=SUMPRODUCT((Engine!$C${RB0}:$C${RB}=A{r})*Engine!${L(DC)}${RB0}:${L(DC+30)}${RB})"
            if k < 10
            else f"=SUM('My numbers'!C{E0}:C{E1})"
        ) + f"+ROW()/10000000"
        e[f"D{r}"] = f"=INDEX($A${Q+1}:$A${Q+11},MATCH(E{r},$B${Q+1}:$B${Q+11},0))"
        e[f"E{r}"] = f"=LARGE($B${Q+1}:$B${Q+11},{k+1})"
        e[f"E{r}"].number_format = "$#,##0;;"
    W = Q + 14
    e[f"A{W}"] = "Everyday"
    e[f"B{W}"] = "Plan"
    e[f"C{W}"] = "Spent so far"
    for k in range(8):
        r = W + 1 + k
        e[f"A{r}"] = f"=Lists!D{k+2}"
        e[f"B{r}"] = f"='My numbers'!C{E0+k}+0"
        e[f"C{r}"] = (
            f'=SUMIFS(Spending!$E$5:$E${PL},Spending!$D$5:$D${PL},A{r},Spending!$B$5:$B${PL},">="&$B$1,Spending!$B$5:$B${PL},"<="&$D$1)'
        )
        for c in "BC":
            e[f"{c}{r}"].number_format = MONEY
    V = W + 11
    e[f"A{V}"] = "Balance line"
    e[f"B{V}"] = "In the bank"
    e[f"C{V}"] = "Your floor"
    for k in range(31):
        r = V + 1 + k
        e[f"A{r}"] = f"=IF('Day by day'!B{5+k}=\"\",\"\",DAY('Day by day'!B{5+k}))"
        e[f"B{r}"] = f"=IF('Day by day'!B{5+k}=\"\",NA(),'Day by day'!F{5+k})" if k > 27 else f"='Day by day'!F{5+k}"
        e[f"C{r}"] = "='My numbers'!$C$8+0"

    # ---------- charts
    # ---------- This month
    t = sheet(wb, "This month", [2] + [10.5] * 12 + [2])
    title(t, None, None, 14)
    t["B1"] = "='My numbers'!C5&\" \"&'My numbers'!C6"
    t["B2"] = "Your month on one page."
    tiles = [
        ("Money coming in", "=SUM('Day by day'!C5:C35)"),
        ("Bills and savings", "=SUM('Day by day'!D5:D35)"),
        ("Everyday plan", f"=SUM('My numbers'!C{E0}:C{E1})"),
        ("Left over this month", "=B5-E5-H5"),
    ]
    for i, (a, b) in enumerate(tiles):
        c = 2 + 3 * i
        t.merge_cells(start_row=4, end_row=4, start_column=c, end_column=c + 2)
        t.merge_cells(start_row=5, end_row=5, start_column=c, end_column=c + 2)
        for r in (4, 5):
            for x in range(c, c + 3):
                t.cell(r, x).fill = fill(SOFT if i < 3 else PAPER)
        put(
            t,
            f"{L(c)}4",
            a,
            f(12, c=MID),
            SOFT if i < 3 else PAPER,
            al=Alignment(horizontal="center", vertical="bottom"),
        )
        put(
            t,
            f"{L(c)}5",
            b,
            f(22, True, DEEP),
            SOFT if i < 3 else PAPER,
            MONEY,
            Alignment(horizontal="center", vertical="center"),
        )
    t.row_dimensions[4].height = 26
    t.row_dimensions[5].height = 38
    t.conditional_formatting.add("K5", FormulaRule(formula=["$K$5<0"], font=Font(color="B3261E", bold=True)))
    low = "MIN('Day by day'!F5:F35)"
    ld = f"INDEX('Day by day'!B5:B35,MATCH({low},'Day by day'!F5:F35,0))"
    mon = 'TEXT({},"$#,##0")'
    msg = (
        f'=IF(COUNTIF(\'My numbers\'!G{I0}:G{B1},"Finish*")+COUNTIF(Spending!F5:F{PL},"Finish*")>0,"Some rows are missing a date, amount or type, so they aren\'t counted yet. Look for \'Finish this row\'.",'
        f'IF(B5+E5+H5=0,"Fill in the yellow boxes in My numbers to see your month.",'
        f'IF({low}<0,"The money runs out. Your lowest day is "&TEXT({ld},"mmm d")&", short by "&TEXT(-{low},"$#,##0")&". Move a bill or trim spending before then.",'
        f'IF({low}<\'My numbers\'!C8,"It gets tight. Your lowest day is "&TEXT({ld},"mmm d")&", with "&TEXT({low},"$#,##0")&" in the bank. That is under your "&TEXT(\'My numbers\'!C8,"$#,##0")&" floor.",'
        f'"You make it through the month. Your lowest day is "&TEXT({ld},"mmm d")&", with "&TEXT({low},"$#,##0")&" in the bank."))))'
    )
    t.merge_cells("B7:M7")
    put(
        t,
        "B7",
        msg,
        f(14, True, DEEP),
        PAPER,
        al=Alignment(wrap_text=True, vertical="center", horizontal="left", indent=1),
    )
    t.row_dimensions[7].height = 48
    for x in range(2, 14):
        t.cell(7, x).fill = fill(PAPER)
    t["B7"].border = Border(left=Side(style="thick", color=GOLD))
    sec(t, "B9", "Does the money last?")
    put(t, "B10", "What should be in the bank each day if you follow the plan.", f(11, c=MID))
    c = LineChart()
    c.add_data(Reference(e, min_col=2, max_col=3, min_row=V, max_row=V + 31), titles_from_data=True)
    c.set_categories(Reference(e, min_col=1, min_row=V + 1, max_row=V + 31))
    base(c, 23.4, 7.6, True)
    for se, col, w, ds in ((c.series[0], GREEN, 28575, None), (c.series[1], GOLD, 19050, "dash")):
        se.smooth = False
        se.marker.symbol = "none"
        se.graphicalProperties = GraphicalProperties(ln=LineProperties(solidFill=col, w=w, prstDash=ds))
    c.x_axis.tickLblPos = "low"
    c.x_axis.tickLblSkip = 2
    c.x_axis.number_format = "0"
    t.add_chart(c, "B11")
    sec(t, "B27", "Where the money goes")
    put(t, "B28", "This month, biggest first.", f(11, c=MID))
    c = BarChart()
    c.type = "bar"
    c.add_data(Reference(e, min_col=5, min_row=Q + 1, max_row=Q + 11))
    c.set_categories(Reference(e, min_col=4, min_row=Q + 1, max_row=Q + 11))
    base(c, 11.3, 10.5, False)
    bars(c, [BAR], 45)
    c.x_axis.scaling.orientation = "maxMin"
    c.y_axis.delete = True
    c.y_axis.majorGridlines = None
    lab(c.series[0], "$#,##0;;")
    t.add_chart(c, "B29")
    sec(t, "H27", "Everyday spending so far")
    put(t, "H28", "What you planned and what you logged.", f(11, c=MID))
    c = BarChart()
    c.type = "bar"
    c.add_data(Reference(e, min_col=2, max_col=3, min_row=W, max_row=W + 8), titles_from_data=True)
    c.set_categories(Reference(e, min_col=1, min_row=W + 1, max_row=W + 8))
    base(c, 11.3, 10.5, True)
    bars(c, ["DDE5DF", BAR], 50)
    c.x_axis.scaling.orientation = "maxMin"
    c.y_axis.delete = True
    c.y_axis.majorGridlines = None
    [lab(x) for x in c.series]
    t.add_chart(c, "H29")

    # ---------- Whole year
    y = sheet(wb, "Whole year", [3, 16, 16, 16, 18, 16, 30])
    title(y, None, None, 7)
    y["B1"] = "='My numbers'!C6&\" at a glance\""
    y["B2"] = "Plan for each month, using the dates in My numbers."
    put(
        y,
        "B4",
        '="Set aside "&TEXT(C23,"$#,##0")&" a month for bills that don\'t come every month."',
        f(14, True, DEEP),
        PAPER,
        al=Alignment(horizontal="left", vertical="center", indent=1),
    )
    for x in range(2, 8):
        y.cell(4, x).fill = fill(PAPER)
    y.row_dimensions[4].height = 34
    y["B4"].border = Border(left=Side(style="thick", color=GOLD))
    head(y, 6, 2, ["Month", "Money in", "Bills", "Everyday plan", "Left over", ""], RIGHT)
    for k in range(12):
        r = 7 + k
        col = L(YC + k)
        put(y, f"B{r}", MONTHS[k], al=Alignment(horizontal="left", vertical="center", indent=1))
        put(y, f"C{r}", f"=SUM(Engine!{col}{R0}:{col}{RI})", nf=MONEY)
        put(y, f"D{r}", f"=SUM(Engine!{col}{RB0}:{col}{RB})", nf=MONEY)
        put(y, f"E{r}", f"=SUM('My numbers'!$C${E0}:$C${E1})", nf=MONEY)
        put(y, f"F{r}", f"=C{r}-D{r}-E{r}", f(b=True), nf=MONEY)
        put(y, f"G{r}", f'=IF(F{r}<0,"Short this month","")', f(12, True, "B3261E"))
        for q in "BCDEFG":
            y[f"{q}{r}"].border = Border(bottom=thin)
    put(y, "B19", "Whole year", f(b=True), SOFT, al=Alignment(horizontal="left", vertical="center", indent=1))
    for q in "CDEF":
        put(y, f"{q}19", f"=SUM({q}7:{q}18)", f(b=True), SOFT, MONEY)
    y["G19"].fill = fill(SOFT)
    y.conditional_formatting.add("F7:F19", FormulaRule(formula=["F7<0"], font=Font(color="B3261E", bold=True)))
    sec(y, "B21", "Bills that don't come every month")
    irr = f'((Engine!E{RB0}:E{RB}="Every 3 months")+(Engine!E{RB0}:E{RB}="Once a year")+(Engine!E{RB0}:E{RB}="Just once"))'
    put(y, "B22", "Total this year")
    put(y, "C22", f"=SUMPRODUCT({irr}*Engine!{L(YC)}{RB0}:{L(YC+11)}{RB})", nf=MONEY)
    put(y, "B23", "Per month")
    put(y, "C23", "=C22/12", f(b=True), nf=MONEY)
    sec(y, "B25", "Left over each month")
    put(y, "B26", "Below the line means more is going out than coming in.", f(11, c=MID))
    c = BarChart()
    c.add_data(Reference(y, min_col=6, min_row=7, max_row=18))
    c.set_categories(Reference(y, min_col=2, min_row=7, max_row=18))
    base(c, 21, 8.5, False)
    bars(c, [BAR], 50)
    lab(c.series[0], "$#,##0;-$#,##0")
    c.x_axis.tickLblPos = "low"
    y.add_chart(c, "B27")

    finish(
        wb,
        ["Start here", "This month", "My numbers", "Spending", "Day by day", "Whole year", "Lists", "Engine"],
        ["Lists", "Engine"],
        "This month" if SAMPLE else "Start here",
        out,
    )

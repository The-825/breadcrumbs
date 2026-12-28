"""Monthly budget, in four versions: a household, a renter, a first job, and a teenager.

One generator, four profiles. The tabs and formulas are the same; the categories,
the groups and the wording change with the reader.
"""
import datetime as dt
import random
from dataclasses import dataclass, field

from style import *

NIN, NLOG, NGOAL, TOP = 5, 1500, 5, 8
MONEY_IN = "Money in"


@dataclass
class Profile:
    name: str
    sub: str
    groups: list
    cats: list  # (category, group, planned amount in the sample)
    rows: int
    income: list
    goals: list
    notes: list
    save: str = "Savings"
    guide: list = field(default_factory=list)  # (group, share) from a published rule of thumb
    guide_note: str = ""
    seed: int = 1


D = dt.date
HOUSEHOLD = Profile(
    "Monthly budget",
    "Plan the month, log what you spend, and read the report.",
    ["Home", "Food", "Auto", "Health", "Kids", "Pets", "Personal", "Fun", "Shopping", "Debt", "Fees", "Savings"],
    [
        ("Rent or mortgage", "Home", 1850), ("Electric and gas", "Home", 160), ("Water and trash", "Home", 75),
        ("Phones and internet", "Home", 170), ("Home repairs", "Home", 100),
        ("Groceries", "Food", 720), ("Eating out", "Food", 220),
        ("Car payment", "Auto", 385), ("Gas", "Auto", 210), ("Car insurance", "Auto", 165), ("Car repairs", "Auto", 60),
        ("Doctor and dentist", "Health", 90), ("Medicine", "Health", 35),
        ("Child care", "Kids", 420), ("School and activities", "Kids", 95),
        ("Pet food and vet", "Pets", 70),
        ("Haircuts and care", "Personal", 60), ("Gym", "Personal", 35),
        ("Streaming", "Fun", 42), ("Outings", "Fun", 120),
        ("Clothes", "Shopping", 90), ("Household items", "Shopping", 80), ("Gifts", "Shopping", 50),
        ("Credit card", "Debt", 150), ("Student loan", "Debt", 240),
        ("Bank and late fees", "Fees", 5),
        ("Emergency fund", "Savings", 250), ("Vacation", "Savings", 100),
    ],
    40,
    [("Paycheck 1", 3650), ("Paycheck 2", 2700)],
    [("Emergency fund", 9000, 3400, 250, D(2028, 6, 1)), ("Vacation", 2400, 600, 100, D(2027, 12, 1)),
     ("Next car", 6000, 0, 0, D(2029, 1, 1))],
    ["For a bill that comes once or twice a year, divide it by 12 and plan that much each month."],
    seed=7,
)
FIRST_JOB = Profile(
    "First job budget",
    "Your first real paychecks, planned before they are spent.",
    ["Needs", "Wants", "Savings"],
    [
        ("Rent and utilities", "Needs", 1180), ("Groceries", "Needs", 330), ("Gas or transit", "Needs", 140),
        ("Car insurance", "Needs", 135), ("Phone", "Needs", 45), ("Student loan payment", "Needs", 295),
        ("Health costs", "Needs", 40),
        ("Eating out", "Wants", 220), ("Going out", "Wants", 150), ("Streaming and apps", "Wants", 38),
        ("Clothes", "Wants", 85), ("Travel", "Wants", 120),
        ("Emergency fund", "Savings", 300), ("Retirement", "Savings", 180), ("Extra on debt", "Savings", 90),
    ],
    26,
    [("Take-home pay", 3480)],
    [("Emergency fund", 6000, 900, 300, D(2028, 12, 1)), ("Move to my own place", 3500, 400, 150, D(2028, 6, 1))],
    [
        "Plan with take-home pay, the amount that reaches your bank, not the salary in your offer letter.",
        "The 50/30/20 guide is from All Your Worth by Elizabeth Warren and Amelia Warren Tyagi (2005): up to half of take-home pay for needs, up to 30% for wants, and at least 20% for savings and debt. It is a rule of thumb. Where rent is high, needs often run over.",
        "Here the smallest payment you must make on a loan is a Need. Anything extra you pay on debt goes under Savings.",
    ],
    guide=[("Needs", 0.5), ("Wants", 0.3), ("Savings", 0.2)],
    guide_note="Needs and wants: stay at or under the guide. Savings: reach it or go over.",
    seed=11,
)
RENTER = Profile(
    "Renter budget",
    "Rent, bills and roommates planned first, so the rest of the month is yours.",
    ["Housing", "Getting around", "Food", "Personal", "Debt", "Savings"],
    [
        ("Rent", "Housing", 1050), ("Electric, gas and water", "Housing", 85), ("Internet", "Housing", 35),
        ("Renters insurance", "Housing", 16), ("Parking or pet rent", "Housing", 40), ("Laundry and supplies", "Housing", 35),
        ("Car payment", "Getting around", 245), ("Gas or transit", "Getting around", 120), ("Car insurance", "Getting around", 130),
        ("Groceries", "Food", 340), ("Eating out", "Food", 140),
        ("Phone", "Personal", 45), ("Health costs", "Personal", 50), ("Streaming", "Personal", 25), ("Fun", "Personal", 110),
        ("Clothes and haircuts", "Personal", 60),
        ("Credit card", "Debt", 75), ("Student loan", "Debt", 160),
        ("Emergency fund", "Savings", 150), ("Next move", "Savings", 100),
    ],
    32,
    [("Take-home pay", 2980), ("Side work", 160)],
    [("Emergency fund", 4500, 700, 150, D(2029, 1, 1)), ("Next move: deposit and first month", 2800, 500, 100, D(2028, 9, 1))],
    [
        "Living with roommates? Put in only your share of the rent and bills.",
        "Your deposit is your money until the landlord has a reason to keep some. Take photos the day you move in.",
        "Looking for a place? The renting and car calculators show what rent fits and compare places side by side.",
    ],
    seed=17,
)
TEEN = Profile(
    "My first budget",
    "Know what you have, what you spent, and when you can buy the thing.",
    ["Save", "Spend", "Give"],
    [
        ("Big goal", "Save", 60), ("Rainy day", "Save", 20),
        ("Food with friends", "Spend", 45), ("Games and apps", "Spend", 15), ("Clothes", "Spend", 30),
        ("Gas or bus", "Spend", 25), ("Fun", "Spend", 20),
        ("Gifts and giving", "Give", 15),
    ],
    14,
    [("Part-time job", 210), ("Allowance or gifts", 30)],
    [("Laptop", 700, 180, 60, D(2027, 10, 1)), ("Rainy day", 200, 60, 20, None)],
    [
        "Start with what you earned last month. If it changes a lot, plan with your smallest month.",
        "If a parent is helping, fill in the Plan tab together once. After that the Log tab is yours.",
    ],
    save="Save",
    seed=5,
)


def sample_log(p):
    """January to April 2027, made up from the plan with a fixed seed so rebuilds match."""
    rnd, out = random.Random(p.seed), []
    fixed = {"Rent", "Internet", "Renters insurance", "Parking or pet rent", "Rent or mortgage", "Car payment", "Car insurance", "Rent and utilities", "Phone", "Streaming",
             "Student loan", "Student loan payment", "Child care", "Gym", "Phones and internet", "Streaming and apps"}
    for mo in range(1, 5):
        for name, amount in p.income:
            out.append((D(2027, mo, 1), name, MONEY_IN, amount))
        for name, group, amount in p.cats:
            if name in fixed or group == p.save:
                out.append((D(2027, mo, rnd.randint(2, 9)), name, name, amount))
                continue
            total, visits = amount * rnd.uniform(0.62, 1.24), 1 if amount < 60 else rnd.randint(2, 4)
            for _ in range(visits):
                out.append((D(2027, mo, rnd.randint(3, 27)), name, name, round(total / visits * rnd.uniform(0.8, 1.2), 2)))
    return sorted(out, key=lambda r: r[0])


def build(p, sample, out):
    wb = new_book()
    n, ng = p.rows, len(p.groups)
    G0, C0, Y0 = 9, 17, 12  # first rows: income plan, categories, Year categories
    G1, C1, Y1 = G0 + NIN - 1, C0 + n - 1, Y0 + n - 1
    first, last = 6, 6 + NLOG - 1
    LD, LC, LA = (f"Log!${c}${first}:${c}${last}" for c in "BDE")

    steps = [
        'Open "Plan". Type what you expect to come in each month and how much you want each category to get.',
        f'Open "Log". Each time money moves, add a line: date, what it was, category, amount. For pay, pick "{MONEY_IN}".',
        'Open "Report" and pick a month. It shows your plan next to what happened, where the money went, and the months so far.',
        'Open "Goals" to see when you will reach what you are saving for.',
        '"Year" adds up every category for every month. You never have to type in it.',
    ]
    notes = ["Yellow boxes are yours to fill in. Everything else fills itself in, so leave it alone.",
             "You can rename any category in Plan. Give each one its own name.",
             "Got money back? Log it in the same category with a minus sign, like -20.",
             "To save or share a month, open Report and print it to PDF."] + p.notes
    if sample:
        notes.insert(0, SAMPLE_NOTE)
    start_here(wb, p.name, p.sub, steps, notes + COMMON_NOTES)

    # Plan
    s = sheet(wb, "Plan", [3, 32, 18, 16, 3, 30, 16], GOLD)
    title(s, "Plan", "Fill in the yellow boxes once, then change them when life changes.", 7)
    put(s, "B4", "Year", f(12, True))
    inp(s, "C4", 2027, "0")
    dv(s, "C4", type="whole", operator="between", formula1="2020", formula2="2100", error="Type a year, like 2027.")
    sec(s, f"B{G0 - 2}", "Money in, each month")
    head(s, G0 - 1, 2, ["From", "", "Amount"], {"Amount"})
    for i in range(NIN):
        r = G0 + i
        name, amount = p.income[i] if i < len(p.income) else (None, None)
        s.merge_cells(f"B{r}:C{r}")
        inp(s, f"B{r}", name)
        s[f"C{r}"].border = BOX
        inp(s, f"D{r}", amount if sample else None, MONEY)
    dv_num(s, f"D{G0}:D{G1}")
    sec(s, f"B{C0 - 2}", "Money out, each month")
    head(s, C0 - 1, 2, ["Category", "Group", "Amount"], {"Amount"})
    for i in range(n):
        r = C0 + i
        name, group, amount = p.cats[i] if i < len(p.cats) else (None, None, None)
        inp(s, f"B{r}", name)
        inp(s, f"C{r}", group)
        inp(s, f"D{r}", amount if sample else None, MONEY)
    dv_num(s, f"D{C0}:D{C1}")
    dv_list(s, f"C{C0}:C{C1}", f"=Lists!$D$2:$D${1 + ng}")
    sec(s, f"F{G0 - 2}", "Does the plan fit?")
    PIN, POUT = f"SUM(Plan!$D${G0}:$D${G1})", f"SUM(Plan!$D${C0}:$D${C1})"
    for i, (label, v) in enumerate([("Planned money in", "=" + PIN), ("Planned money out", "=" + POUT),
                                    ("Not planned yet", f"=G{G0}-G{G0 + 1}")]):
        put(s, f"F{G0 + i}", label, f(12, i == 2), SOFT, bd=True)
        put(s, f"G{G0 + i}", v, f(12, i == 2), SOFT, MONEY, bd=True)
    s.merge_cells(f"F{G0 + 3}:G{G0 + 4}")
    put(s, f"F{G0 + 3}", f'=IF(G{G0}+G{G0 + 1}=0,"",IF(G{G0 + 2}<0,"The plan spends more than comes in. Trim something.",'
        f'IF(G{G0 + 2}=0,"Every dollar is planned.","This much has no plan yet. Put it somewhere on purpose.")))',
        f(12, c=MID), al=Alignment(wrap_text=True, vertical="top"))
    s.conditional_formatting.add(f"G{G0 + 2}", FormulaRule(formula=[f"$G${G0 + 2}<0"], font=f(12, True, RED), fill=fill(PINK)))
    s.freeze_panes = "A3"

    # Log
    s = sheet(wb, "Log", [3, 16, 34, 26, 16, 34], GOLD)
    title(s, "Log", "One line each time money moves.", 6)
    small(s, "B3", f'Pick "{MONEY_IN}" for pay. For everything else, pick the category it came out of.')
    head(s, 5, 2, ["Date", "What", "Category", "Amount", "Note (if you want)"], {"Date", "Amount"})
    rows = sample_log(p) if sample else []
    for i in range(NLOG):
        r = first + i
        a = rows[i] if i < len(rows) else (None,) * 4
        for col, v, nf in (("B", a[0], DATE), ("C", a[1], None), ("D", a[2], None), ("E", a[3], CENTS), ("F", None, None)):
            inp(s, f"{col}{r}", v, nf)
    dv_date(s, f"B{first}:B{last}")
    dv_list(s, f"D{first}:D{last}", f"=Lists!$B$2:$B${2 + n}")
    dv_num(s, f"E{first}:E{last}", -100_000_000)
    s.freeze_panes = "A6"

    # Year
    s = sheet(wb, "Year", [3, 28, 14] + [10.5] * 12 + [12])
    title(s, "Year", "Every category, every month. This page fills itself in.", 16)
    s.page_setup.orientation = "landscape"
    put(s, "B4", '="Year: "&Plan!C4', f(12, True, MID))
    short = [m[:3] for m in MONTHS]
    head(s, 5, 2, ["", ""] + short + ["Year"], set(short) | {"Year"})
    head(s, Y0 - 1, 2, ["Category", "Group"] + short + ["Year"], set(short) | {"Year"})

    def month_sum(cat, k):
        return (f'SUMIFS({LA},{LC},{cat},{LD},">="&DATE(Plan!$C$4,{k},1),{LD},"<"&DATE(Plan!$C$4,{k + 1},1))')

    for i, label in enumerate(["Money in", "Spent", "Saved", "Left over"]):
        put(s, f"B{6 + i}", label, f(12, True), SOFT, bd=True)
        put(s, f"C{6 + i}", None, f(), SOFT, bd=True)
    for k in range(1, 13):
        c = L(3 + k)
        rng = f"{c}${Y0}:{c}${Y1}"
        saved = f'SUMIFS({rng},$C${Y0}:$C${Y1},"{p.save}")'
        for r, v in ((6, month_sum(f'"{MONEY_IN}"', k)), (7, f"SUM({rng})-{c}8"), (8, saved), (9, f"{c}6-{c}7-{c}8")):
            put(s, f"{c}{r}", "=" + v, f(11, True), SOFT, MONEY, bd=True)
    for i in range(n):
        r = Y0 + i
        put(s, f"B{r}", f'=IF(Plan!B{C0 + i}="","",Plan!B{C0 + i})', bd=True)
        put(s, f"C{r}", f'=IF(Plan!C{C0 + i}="","",Plan!C{C0 + i})', f(11, c=MID), bd=True)
        for k in range(1, 13):
            put(s, f"{L(3 + k)}{r}", f'=IF($B{r}="","",{month_sum(f"$B{r}", k)})', f(11), None, MONEY, bd=True)
    for r in [6, 7, 8, 9] + list(range(Y0, Y1 + 1)):
        tot = f"SUM(D{r}:O{r})"
        put(s, f"P{r}", "=" + (tot if r < Y0 else f'IF($B{r}="","",{tot})'), f(11, True), SOFT, MONEY, bd=True)
    s.freeze_panes = "C6"

    # Lists: pick lists and the numbers behind the Report
    s = sheet(wb, "Lists", [14, 26, 4, 14, 12, 12, 12, 12, 4, 26, 12, 14, 4, 10, 12, 12], MID)
    for i, h in enumerate(["Months", "Categories", "", "Group", "Planned", "Actual", "Share", "Guide", "", "Biggest", "Amount",
                           "Sort key", "", "Month", "Money in", "Spent and saved"], 1):
        s.cell(1, i, h or None)
    for i, m in enumerate(MONTHS):
        s.cell(2 + i, 1, m)
        s.cell(2 + i, 14, m[:3])
        s.cell(2 + i, 15, f"=Year!{L(4 + i)}6").number_format = MONEY
        s.cell(2 + i, 16, f"=Year!{L(4 + i)}7+Year!{L(4 + i)}8").number_format = MONEY
    s["B2"] = MONEY_IN
    s["A16"], s["A17"] = "Month picked", "=MATCH(Report!D4,A2:A13,0)"
    for i in range(n):
        s.cell(3 + i, 2, f'=IF(Plan!B{C0 + i}="","",Plan!B{C0 + i})')
        # A tiny amount per row keeps two equal categories from sharing a rank.
        s.cell(2 + i, 12, f"=N(Report!J{{t}})+{(n - i)}/10000000")
    for i, g in enumerate(p.groups):
        r = 2 + i
        s.cell(r, 4, g)
        s.cell(r, 5, f"=SUMIFS(Plan!$D${C0}:$D${C1},Plan!$C${C0}:$C${C1},D{r})").number_format = MONEY
        s.cell(r, 6, f"=SUMIFS(INDEX(Year!$D${Y0}:$O${Y1},0,$A$17),Year!$C${Y0}:$C${Y1},D{r})").number_format = MONEY
        if p.guide:
            s.cell(r, 7, f"=IF(INDEX(Year!$D$6:$O$6,$A$17)>0,F{r}/INDEX(Year!$D$6:$O$6,$A$17),0)").number_format = "0%"
            s.cell(r, 8, p.guide[i][1]).number_format = "0%"

    # Report
    s = sheet(wb, "Report", [3] + [9.3] * 12)
    title(s, "Report", p.sub, 13)
    put(s, "B4", "Pick a month", f(12, True))
    s.merge_cells("D4:F4")
    inp(s, "D4", "March" if sample else "January")
    for c in "EF":
        s[f"{c}4"].border = BOX
        s[f"{c}4"].fill = fill(INPUT)
    s.row_dimensions[4].height = 24
    dv_list(s, "D4", "=Lists!$A$2:$A$13")
    put(s, "G4", "=Plan!C4", f(12, True), nf="0", al=Alignment(horizontal="left", vertical="center", indent=1))
    pick = "INDEX(Year!$D${0}:$O${0},Lists!$A$17)".format
    IN, SP, SV, LF = pick(6), pick(7), pick(8), pick(9)
    d = lambda x: f'TEXT({x},"$#,##0")'
    banner(s, 6, f'=IF({IN}+{SP}+{SV}=0,"Nothing is logged for "&D4&" yet. Add lines in Log and this page fills in.",'
           f'"In "&D4&", "&{d(IN)}&" came in and "&{d(SP)}&" was spent. "&IF({SV}>0,"You saved "&{d(SV)}&". ","")'
           f'&IF({LF}>=0,{d(LF)}&" is left over.","That is "&{d("-" + LF)}&" more than came in."))', 13)
    tiles(s, 8, [("Money in", "=" + IN, MONEY), ("Spent", "=" + SP, MONEY), ("Saved", "=" + SV, MONEY), ("Left over", "=" + LF, MONEY)])
    s.conditional_formatting.add("K9:M9", FormulaRule(formula=["$K$9<0"], font=f(20, True, RED), fill=fill(PINK)))
    q = 11
    lists = wb["Lists"]
    if p.guide:
        sec(s, f"B{q}", "Your split next to the 50/30/20 guide")
        small(s, f"B{q + 1}", p.guide_note)
        c = hbar(s, f"B{q + 2}", lists, (4, 2, 1 + ng), [(7, 2, 1 + ng), (8, 2, 1 + ng)], 21, 6, [BAR, PALE], "0%", True)
        q += 15
    sec(s, f"B{q}", "Your plan and what happened")
    h = 2.6 + ng * 1.0
    hbar(s, f"B{q + 1}", lists, (4, 2, 1 + ng), [(5, 2, 1 + ng), (6, 2, 1 + ng)], 21, h, [PALE, BAR], titled=True)
    q += 3 + int(h / 0.53)
    top = min(TOP, len(p.cats))
    page2 = q
    sec(s, f"B{q}", "Where the most money went")
    h = 1 + top * 0.8
    hbar(s, f"B{q + 1}", lists, (10, 2, 1 + top), [(11, 2, 1 + top)], 21, h, [BAR])
    q += 3 + int(h / 0.53)
    sec(s, f"B{q}", "Month by month")
    c = BarChart()
    c.type = "col"
    for col in (15, 16):
        c.add_data(Reference(lists, min_col=col, min_row=1, max_row=13), titles_from_data=True)
    c.set_categories(Reference(lists, min_col=14, min_row=2, max_row=13))
    base(c, 21, 7.5, True)
    bars(c, [GREEN, GOLD], 70)
    s.add_chart(c, f"B{q + 1}")
    q += 17
    sec(s, f"B{q}", "Every category")
    small(s, f"B{q + 1}", "Red means more went out than you planned.")
    print_pages(s, [page2, q] if n > 20 else [page2])
    t = q + 2
    for a, b, name in (("B", "E", "Category"), ("F", "G", "Group"), ("H", "I", "Planned"), ("J", "K", "Actual"), ("L", "M", "Left")):
        s.merge_cells(f"{a}{t}:{b}{t}")
        head(s, t, s[f"{a}1"].column, [name], {"Planned", "Actual", "Left"})
        s[f"{b}{t}"].fill = fill(GREEN)
    for i in range(n):
        r, y = t + 1 + i, Y0 + i
        for a, b, v, nf in (
            ("B", "E", f"=Year!B{y}", None),
            ("F", "G", f"=Year!C{y}", None),
            ("H", "I", f'=IF(B{r}="","",N(Plan!D{C0 + i}))', MONEY),
            ("J", "K", f'=IF(B{r}="","",INDEX(Year!$D{y}:$O{y},Lists!$A$17))', MONEY),
            ("L", "M", f'=IF(B{r}="","",H{r}-J{r})', MONEY),
        ):
            s.merge_cells(f"{a}{r}:{b}{r}")
            put(s, f"{a}{r}", v, nf=nf, bd=True)
            for x in range(s[f"{a}{r}"].column, s[f"{b}{r}"].column + 1):
                s.cell(r, x).border = BOX
        lists.cell(2 + i, 12).value = lists.cell(2 + i, 12).value.format(t=r)
    e = t + n
    s.conditional_formatting.add(f"L{t + 1}:M{e}", FormulaRule(
        formula=[f'AND(ISNUMBER($L{t + 1}),$L{t + 1}<0,$F{t + 1}<>"{p.save}")'], font=f(12, True, RED), fill=fill(PINK)))
    for i in range(top):
        r = 2 + i
        key = f"LARGE($L$2:$L${1 + n},{i + 1})"
        at = f"MATCH({key},$L$2:$L${1 + n},0)"
        lists.cell(r, 10, f'=IF(K{r}<=0,"",INDEX(Report!$B${t + 1}:$B${e},{at}))')
        lists.cell(r, 11, f"=MAX(0,N(INDEX(Report!$J${t + 1}:$J${e},{at})))").number_format = MONEY
    # Totals that don't match mean a line was left out, or a name is used twice.
    m0 = "DATE(Plan!C4,Lists!A17,1)"
    m1 = "DATE(Plan!C4,Lists!A17+1,1)"
    s.merge_cells("B5:M5")
    put(s, "B5", f'=IF(ABS(SUMIFS({LA},{LD},">="&{m0},{LD},"<"&{m1})-{IN}-{SP}-{SV})>0.004,'
        '"Check Log: some lines this month have no category, or two categories in Plan share a name.",'
        f'IF(SUMPRODUCT((Plan!B{C0}:B{C1}<>"")*(Plan!C{C0}:C{C1}=""))>0,"Check Plan: pick a group for every category.",""))',
        f(12, True, RED))

    # Goals
    s = sheet(wb, "Goals", [3, 28, 14, 14, 14, 16, 14, 16, 16])
    title(s, "Goals", "What you are saving for, and when you get there.", 9)
    put(s, "B4", "Starting from", f(12, True))
    inp(s, "C4", D(2027, 1, 1), DATE)
    dv_date(s, "C4")
    head(s, 6, 2, ["Goal", "It costs", "Saved so far", "Each month", "Need it by", "Months to go", "You get there", "To make the date"],
         {"It costs", "Saved so far", "Each month", "Need it by", "Months to go", "You get there", "To make the date"})
    s.row_dimensions[6].height = 36
    for i in range(NGOAL):
        r = 7 + i
        g = p.goals[i] if sample and i < len(p.goals) else (None,) * 5
        for col, v, nf in zip("BCDEF", g, (None, MONEY, MONEY, MONEY, DATE)):
            inp(s, f"{col}{r}", v, nf)
        put(s, f"G{r}", f'=IF(N(C{r})=0,"",IF(D{r}>=C{r},0,IF(N(E{r})=0,"",ROUNDUP((C{r}-D{r})/E{r},0))))', nf="#,##0", bd=True)
        put(s, f"H{r}", f'=IF(N(C{r})=0,"",IF(G{r}="","Add an amount",IF(G{r}=0,"You made it",EDATE($C$4,G{r}))))', nf="mmm yyyy", bd=True)
        put(s, f"I{r}", f'=IF(OR(N(C{r})=0,N(F{r})=0),"",IF(D{r}>=C{r},0,IF(F{r}<=$C$4,"Date has passed",'
            f'(C{r}-D{r})/MAX(1,DATEDIF($C$4,F{r},"m")))))', nf='$#,##0"/month"', bd=True)
        s.row_dimensions[r].height = 22
        lists[f"R{2 + i}"] = f'=IF(B7="","",B7)'.replace("B7", f"Goals!B{r}")
        lists[f"S{2 + i}"] = f"=IF(N(Goals!C{r})=0,0,MIN(1,Goals!D{r}/Goals!C{r}))"
        lists[f"S{2 + i}"].number_format = "0%;;"
    lists["R1"], lists["S1"] = "Goal", "How far along"
    dv_num(s, "C7:E11")
    dv_date(s, "F7:F11")
    small(s, "B12", '"To make the date" is how much to put away each month to have it in time.')
    sec(s, "B14", "How far along")
    hbar(s, "B15", lists, (18, 2, 1 + NGOAL), [(19, 2, 1 + NGOAL)], 24, 5.5, [BAR], "0%").y_axis.scaling.max = 1
    s._charts[0].y_axis.scaling.min = 0

    finish(wb, ["Start here", "Report", "Plan", "Log", "Year", "Goals", "Lists"], ["Lists"], "Report" if sample else "Start here", out)

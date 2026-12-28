"""College comparison: up to four colleges, every year counted, and who ends up owing what."""
from style import *

COLS, NY = "CDEF", 6


def build(sample, out):
    wb = new_book()
    XS = lambda *v: v if sample else [None] * len(v)
    e = wb.create_sheet("Engine")
    start_here(
        wb, "College comparison", "What each college costs for every year, who would owe it, and what the pay looks like after.",
        [
            'Open "Colleges". Copy the numbers from each award letter into the yellow boxes, one college to a column.',
            'Put in what your family can pay a year, and what the student can earn.',
            'Look up likely pay and the graduation rate for each college and major at collegescorecard.ed.gov.',
            'Open "Side by side". It adds up every year, splits the debt between student and parent, and shows the payments after.',
            '"Report" puts the answers on one page you can print and take to the financial aid office.',
        ],
        ([SAMPLE_NOTE + " The colleges are made up too."] if sample else []) + [
            "Yellow boxes are yours to fill in. Everything else fills itself in, so leave it alone.",
            "Going to a college fair or a visit? Print the blank Colleges tab and fill it in by hand.",
            "An award letter can mix grants, loans and work-study in one total. Only grants and scholarships are money you keep.",
            "Leave out names, student ID numbers and birth dates. The answers don't need them.",
            "Federal loan limits, rates and fees were read on December 28, 2026, for loans first paid out July 1, 2026 to June 30, 2027. New rates come out each year.",
        ] + COMMON_NOTES)

    s = sheet(wb, "Colleges", [3, 44] + [16.6] * 4, GOLD)
    title(s, "Colleges", "One college to a column. Use the numbers for one year.", 6)
    compare(s, 4, [
        ("College", XS("State university", "Private college", "Out of state", None) if sample else [f"College {i}" for i in range(1, 5)], None),
        "What the first year costs",
        ("Tuition and fees", XS(11800, 46500, 34200, None), MONEY), ("Housing and food", XS(15200, 15900, 14100, None), MONEY),
        ("Books and supplies", XS(1100, 1100, 1100, None), MONEY), ("Travel and personal", XS(2600, 2900, 4200, None), MONEY),
        "Money you keep and never pay back",
        ("Grants and scholarships from the college", XS(4000, 34500, 9000, None), MONEY),
        ("Pell, state and other grants", XS(5200, 3900, 2400, None), MONEY),
        ("Share of those you keep after the first year", XS(1, 1, 0.8, None), PCT),
        "How you would cover the rest, each year",
        ("Your family pays", XS(6000, 6000, 6000, None), MONEY), ("The student earns, with work-study or a job", XS(2500, 2500, 2500, None), MONEY),
        "Looking ahead",
        ("Years to finish", XS(4, 4, 4, None), "0"), ("Costs go up a year", XS(0.03, 0.04, 0.04, None), PCT),
        ("Likely pay a year, for the major you want", XS(58000, 61000, 58000, None), MONEY), ("Graduation rate", XS(0.71, 0.78, 0.69, None), "0%"),
    ], COLS)
    if sample:
        s["F4"] = "College 4"
    dv(s, "C18:F18", type="whole", operator="between", formula1="1", formula2=str(NY), error=f"Type years, from 1 to {NY}.")
    dv_rate(s, "C21:F21")
    small(s, "B22", "Likely pay and graduation rate: collegescorecard.ed.gov. Its pay by major is the middle pay in the fourth full year after finishing.")
    sec(s, "B24", "Loan rules, the same for every college")
    rules = [
        ("Student loan limit, first year", 5500, MONEY, "Federal, for a student who counts as a dependent."),
        ("Student loan limit, second year", 6500, MONEY, "Independent students: 9,500, then 10,500."),
        ("Student loan limit, third year and after", 7500, MONEY, "Independent students: 12,500."),
        ("Student loan limit, all years", 31000, MONEY, "Independent students: 57,500."),
        ("Student loan rate", 0.0652, "0.00%", "Federal, undergraduate."),
        ("Student loan fee", 0.01057, "0.000%", "Taken out of each loan before you get it."),
        ("Parent loan rate", 0.0907, "0.00%", "Federal Parent PLUS. A private loan sets its own."),
        ("Parent loan fee", 0.04228, "0.000%", "Taken out of each loan before you get it."),
        ("Parent loan limit, a year", 20000, MONEY, "For each student, for most new borrowers."),
        ("Parent loan limit, all years", 65000, MONEY, "For each student, for most new borrowers."),
        ("Pay a year without this degree", 40000 if sample else None, MONEY, "Your own guess, for the years of extra pay."),
    ]
    for i, (label, v, nf, tip) in enumerate(rules):
        r = 25 + i
        put(s, f"B{r}", label)
        inp(s, f"C{r}", v, nf)
        put(s, f"D{r}", tip, f(11, c=MID), al=Alignment(vertical="center", horizontal="left", indent=1))
        s.row_dimensions[r].height = 21
        (dv_rate if "%" in nf else dv_num)(s, f"C{r}")

    # ---- the years, one block of columns for each college
    C = lambda c, r: f"Colleges!{c}${r}"
    R = lambda r: f"Colleges!$C${r}"
    part = {}
    for j, c in enumerate(COLS):
        base_col = 1 + j * 7
        a = {n: L(base_col + i) for i, n in enumerate(("year", "net", "paid", "need", "stu", "par"))}
        part[c] = a
        for n, col in a.items():
            e[f"{col}1"] = f"{n} {j + 1}"
        for y in range(1, NY + 1):
            r = 1 + y
            on = f"{a['year']}{r}<=N({C(c, 18)})"
            e[f"{a['year']}{r}"] = y
            e[f"{a['net']}{r}"] = (f"=IF({on},MAX(0,SUM({C(c, 6)}:{C(c, 9).split('!')[1]})*(1+{C(c, 19)})^({y}-1)"
                                   f"-({C(c, 11)}+{C(c, 12)})*{1 if y == 1 else C(c, 13)}),0)")
            e[f"{a['paid']}{r}"] = f"=MIN({a['net']}{r},{C(c, 15)}+{C(c, 16)})"
            e[f"{a['need']}{r}"] = f"={a['net']}{r}-{a['paid']}{r}"
            before = f"SUM({a['stu']}$1:{a['stu']}{r - 1})"
            e[f"{a['stu']}{r}"] = f"=MAX(0,MIN({a['need']}{r}/(1-{R(30)}),{R(24 + min(y, 3))},{R(28)}-{before}))"
            e[f"{a['par']}{r}"] = f"=ROUND(MAX(0,{a['need']}{r}-{a['stu']}{r}*(1-{R(30)})),6)/(1-{R(32)})"

    s = sheet(wb, "Side by side", [3, 44] + [16.6] * 4)
    title(s, "Side by side", "Every year counted, not just the first bill.", 6)
    ok = lambda c: f"AND(SUM({C(c, 6)}:{C(c, 9).split('!')[1]})>0,N({C(c, 18)})>0)"
    when = lambda c, x: f'=IF({ok(c)},{x},"")'
    tot = lambda c, n: f"SUM(Engine!${part[c][n]}$2:${part[c][n]}${1 + NY})"
    term = lambda x: f"IF({x}<25000,10,IF({x}<50000,15,IF({x}<100000,20,25)))"

    def grown(c, n, rate):
        """What is owed when payments start: each loan plus simple interest until six months after the last year."""
        y, x = part[c]["year"], part[c][n]
        return f"SUMPRODUCT(Engine!${x}$2:${x}${1 + NY},1+{rate}*({C(c, 18)}-Engine!${y}$2:${y}${1 + NY}+1.5))"

    pay = lambda c, owed, years, rate: f"IF({c}{owed}=0,0,IF(N({rate})=0,{c}{owed}/({c}{years}*12),-PMT({rate}/12,{c}{years}*12,{c}{owed})))"
    rows = [
        ("Full price, first year", lambda c: when(c, f"SUM({C(c, 6)}:{C(c, 9).split('!')[1]})"), MONEY, False),
        ("Left after grants, first year", lambda c: when(c, f"Engine!{part[c]['net']}2"), MONEY, True),
        ("Left after grants, every year added up", lambda c: when(c, tot(c, "net")), MONEY, True),
        ("Paid along the way by family and student", lambda c: when(c, tot(c, "paid")), MONEY, False),
        ("Student borrows", lambda c: when(c, tot(c, "stu")), MONEY, False),
        ("Parent borrows", lambda c: when(c, tot(c, "par")), MONEY, False),
        ("Student owes when payments start", lambda c: when(c, grown(c, "stu", R(29))), MONEY, False),
        ("Student pays a month", lambda c: when(c, pay(c, 13, 15, R(29))), MONEY, True),
        ("For how many years", lambda c: when(c, f"IF({c}13=0,0,{term(c + '13')})"), "0", False),
        ("Parent owes when payments start", lambda c: when(c, grown(c, "par", R(31))), MONEY, False),
        ("Parent pays a month", lambda c: when(c, pay(c, 16, 18, R(31))), MONEY, True),
        ("For how many years", lambda c: when(c, f"IF({c}16=0,0,{term(c + '16')})"), "0", False),
        ("Whole cost, with interest and loan fees", lambda c: when(c, f"{c}10+{c}14*{c}15*12+{c}17*{c}18*12"), MONEY, True),
        ("Student payment as a share of likely pay", lambda c: f'=IF(AND({ok(c)},N({C(c, 20)})>0),{c}14*12/{C(c, 20)},"")', PCT, False),
        ("Years of extra pay to cover all of it", lambda c: f'=IF(AND({ok(c)},N({C(c, 20)})>0,N({R(35)})>0),IF({C(c, 20)}>{R(35)},{c}19/({C(c, 20)}-{R(35)}),"No extra pay"),"")', "0.0", True),
        ("Graduation rate", lambda c: f'=IF(AND({ok(c)},N({C(c, 21)})>0),{C(c, 21)},"")', "0%", False),
        ("Inside the federal parent loan limits?", lambda c: when(c, f'IF(OR(MAX(Engine!${part[c]["par"]}$2:${part[c]["par"]}${1 + NY})>{R(33)}+0.005,{c}12>{R(34)}+0.005),"No","Yes")'), None, False),
    ]
    answers(s, 6, lambda c: f"=Colleges!{c}4", rows, COLS)
    s.conditional_formatting.add("C23:F23", FormulaRule(formula=['C23="No"'], font=f(12, True, RED), fill=fill(PINK)))
    low = "MATCH(MIN($C$19:$F$19),$C$19:$F$19,0)"
    at = lambda r: f"INDEX($C${r}:$F${r},{low})"
    banner(s, 4, f'=IF(COUNT($C$19:$F$19)=0,"Fill in at least one college on the Colleges tab.",{at(6)}&" costs the least over all the years, about "&{dollars("MIN($C$19:$F$19)")}&" with interest. "'
           f'&IF({at(11)}+{at(12)}=0,"No one would need to borrow.","The student would borrow about "&{dollars(at(11))}&IF({at(12)}>0," and a parent about "&{dollars(at(12))},"")&"."))', 6)
    cx = 1 + 7 * 4  # chart table, after the four blocks
    for i, n in enumerate(("College", "Paid along the way", "Student borrows", "Parent borrows", "Whole cost with interest")):
        e.cell(1, cx + i, n)
    for i, c in enumerate(COLS):
        e.cell(2 + i, cx, f"=Colleges!{c}4")
        for q, r in enumerate((10, 11, 12, 19), 1):
            e.cell(2 + i, cx + q, f"=N('Side by side'!{c}{r})").number_format = HIDE_ZERO
    sec(s, "B25", "Who pays, and who borrows")
    hbar(s, "B26", e, (cx, 2, 5), [(cx + 1, 2, 5), (cx + 2, 2, 5), (cx + 3, 2, 5)], 21, 9, [PALE, BAR, GOLD], titled=True)
    sec(s, "B45", "Whole cost, with interest")
    hbar(s, "B46", e, (cx, 2, 5), [(cx + 4, 2, 5)], 21, 4.8, [GREEN])
    sec(s, "B57", "Read this before you borrow")
    texts = [
        "The student's loans belong to the student. A Parent PLUS loan belongs to the parent, in the parent's name, and it can't be moved to the student later.",
        "The two loans differ. The parent's has a higher rate and a higher fee, and you have to ask to wait until after graduation to start paying.",
        "This counts interest from the day of each loan until six months after the last year. Subsidized student loans cost less than shown, because they don't grow during school.",
        "Likely pay is the middle of the group, before taxes, and it isn't a promise. The years of extra pay leave out the pay a student gives up while in school.",
        "If a number doesn't work, call the financial aid office and say: \"We want to come, and there is a gap. Is there more grant money, and how do we ask for a review?\"",
    ]
    for i, t in enumerate(texts):
        r = 58 + i
        s.merge_cells(f"B{r}:F{r}")
        put(s, f"B{r}", "•  " + t, al=Alignment(wrap_text=True, vertical="top"))
        s.row_dimensions[r].height = 34

    report(wb, (("Side by side", "B4"),),
           ["These are estimates from the numbers you typed. Change one and every page updates.",
            "Compare what is left after grants for every year. The first year can be the cheapest one.",
            "Ask each college two things: do these grants come back every year, and what does the student have to do to keep them?"])
    s = wb["Report"]
    names = [("Left after grants, every year", 9, MONEY), ("Student borrows", 11, MONEY), ("Parent borrows", 12, MONEY), ("Student pays a month", 14, MONEY),
             ("Parent pays a month", 17, MONEY), ("Whole cost, with interest", 19, MONEY), ("Years of extra pay to cover it", 21, "0.0")]
    for i, w in enumerate([3, 40, 17, 17, 17, 17], 1):
        s.column_dimensions[L(i)].width = w
    for r in (1, 2):
        for c in range(4, 7):
            s.cell(r, c).fill = fill(DEEP)
    for r in (4, 7, 8, 9):
        s.merge_cells(f"C{r}:F{r}")
    for c in "DEF":
        s[f"{c}4"].border = BOX
    answers(s, 11, lambda c: f"=Colleges!{c}4", [(n, lambda c, r=r: f"='Side by side'!{c}{r}", nf, False) for n, r, nf in names], COLS)
    print_pages(wb["Colleges"], [], 68)
    print_pages(wb["Side by side"], [45], 68)
    finish(wb, ["Start here", "Report", "Colleges", "Side by side", "Engine"], ["Engine"], "Report" if sample else "Start here", out)

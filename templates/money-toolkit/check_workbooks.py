#!/usr/bin/env python3
"""Check the money workbooks: safe to open, no broken formulas, and right answers.

Assumes Python 3.9 or later and nothing else. It reads each .xlsx as the zip of XML
it is, works the answers out again on its own from the yellow boxes, and compares
them with the results stored in the file. It never runs the workbook.

    python3 templates/money-toolkit/check_workbooks.py             check the shipped files
    python3 templates/money-toolkit/check_workbooks.py --selftest  same, and prove a wrong answer fails

Limit: it checks the results saved in the file, not how a given spreadsheet app
recalculates them. Dollar answers may differ by up to a dollar over a 30-year loan
because of cents rounding.
"""
import calendar
import datetime as dt
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "workbooks"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
CHART = "{http://schemas.openxmlformats.org/drawingml/2006/chart}"
RID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
EPOCH = dt.date(1899, 12, 30)
MONTHS = list(calendar.month_name)[1:]
# Charts whose rows a person fills in. Each has to cover every row they can use.
FULL_CHARTS = {"Goals": ("Lists!R2:R6", "Lists!S2:S6"), "One-time money": ("Engine!AQ2:AQ11", "Engine!AR2:AR11", "Engine!AS2:AS11"),
               "Yearly bills": ("Engine!AO2:AO13", "Engine!AP2:AP13"), "Compare places": ("Engine!E2:E5", "Engine!F2:F5", "Engine!G2:G5"),
               "Compare cars": ("Engine!S2:S4", "Engine!T2:T4", "Engine!U2:U4"),
               "Side by side": tuple(f"Engine!A{c}2:A{c}5" for c in "CDEFG")}


def sheet_parts(path):
    """Map each worksheet's path inside the zip to its tab name."""
    with zipfile.ZipFile(path) as z:
        rels = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        tabs = ET.fromstring(z.read("xl/workbook.xml")).iter(NS + "sheet")
        return {"xl/" + rels[t.get(RID)].replace("/xl/", "").lstrip("/"): t.get("name") for t in tabs}


class Book:
    def __init__(self, path):
        self.path, self.cells, self.formulas = Path(path), {}, 0
        with zipfile.ZipFile(path) as z:
            self.parts = z.namelist()
            shared = []
            if "xl/sharedStrings.xml" in self.parts:
                shared = ["".join(t.text or "" for t in si.iter(NS + "t")) for si in ET.fromstring(z.read("xl/sharedStrings.xml"))]
            for part, name in sheet_parts(path).items():
                for c in ET.fromstring(z.read(part)).iter(NS + "c"):
                    v, kind = c.find(NS + "v"), c.get("t", "n")
                    self.formulas += c.find(NS + "f") is not None
                    if kind == "inlineStr":
                        value = "".join(t.text or "" for t in c.iter(NS + "t"))
                    elif v is None or v.text is None:
                        value = "" if kind == "str" else None
                    elif kind == "s":
                        value = shared[int(v.text)]
                    elif kind in ("str", "e"):
                        value = v.text
                    else:
                        value = float(v.text)
                    self.cells[name, c.get("r")] = value
            self.chart_ranges = {re.sub("[$']", "", r.text or "") for x in self.parts if x.startswith("xl/charts/chart")
                                 for r in ET.fromstring(z.read(x)).iter(CHART + "f")}
        self.tabs = list(sheet_parts(path).values())

    def get(self, tab, ref):
        return self.cells.get((tab, ref))

    def num(self, tab, ref):
        v = self.get(tab, ref)
        return v if isinstance(v, float) else 0.0

    def date(self, tab, ref):
        v = self.get(tab, ref)
        return EPOCH + dt.timedelta(int(v)) if isinstance(v, float) else None


class Tally:
    def __init__(self):
        self.count, self.problems = 0, []

    def same(self, got, want, what, slack=0.011):
        self.count += 1
        got = got if isinstance(got, (int, float)) else (0.0 if got in (None, "") else got)
        ok = abs(got - want) <= slack if isinstance(got, (int, float)) and isinstance(want, (int, float)) else got == want
        if not ok:
            self.problems.append(f"{what}: the file says {got!r}, it should be {want!r}")

    def true(self, ok, what):
        self.count += 1
        if not ok:
            self.problems.append(what)


def cents(x):
    return int(x * 100 + 0.5 + 1e-7) / 100


def payment(owed, rate, n):
    return owed / n if not rate else owed * (rate / 12) / (1 - (1 + rate / 12) ** -n)


def check_file(b, t):
    names = " ".join(b.parts)
    t.true("vbaProject" not in names, "has a macro in it")
    t.true("externalLink" not in names and "connections.xml" not in names, "links to another file or a data source")
    t.true(b.formulas > 0, "has no formulas")
    bad = [f"{tab}!{ref}" for (tab, ref), v in b.cells.items() if isinstance(v, str) and re.match(r"#(N/A|REF|VALUE|NAME|DIV/0|NUM|NULL)", v)]
    # The daily chart leaves a gap for days 29 to 31 in shorter months.
    bad = [x for x in bad if x not in {"Engine!B93", "Engine!B94", "Engine!B95"}]
    t.true(not bad, f"shows errors in {bad[:5]}")
    for tab in set(FULL_CHARTS) & set(b.tabs):
        for want in FULL_CHARTS[tab]:
            t.true(want in b.chart_ranges, f"{tab}: the chart leaves out rows a person can fill in, it should use {want}")


def due(day, first, often):
    """Does something that starts on `first` and repeats land on `day`?"""
    if first is None or not often:
        return False
    if often in ("Every week", "Every 2 weeks"):
        return day >= first and (day - first).days % (14 if "2" in often else 7) == 0
    gap = (day.year - first.year) * 12 + day.month - first.month
    if gap < 0:
        return False
    if often.endswith("Wednesday"):
        return day.weekday() == 2 and (day.day - 1) // 7 + 1 == int(often[0])
    if day.day != min(first.day, calendar.monthrange(day.year, day.month)[1]):
        return False
    return {"Every month": True, "Every 3 months": gap % 3 == 0, "Once a year": gap % 12 == 0, "Just once": gap == 0}[often]


def check_household(b, t):
    m = "My numbers"
    month, year = MONTHS.index(b.get(m, "C5")) + 1, int(b.num(m, "C6"))
    read = lambda a, z: [(b.num(m, f"D{r}"), b.date(m, f"F{r}"), b.get(m, f"E{r}")) for r in range(a, z)]
    money_in, bills = read(12, 20), read(23, 47)
    everyday = sum(b.num(m, f"C{r}") for r in range(50, 58))
    total = lambda rows, day: sum(a for a, first, often in rows if due(day, first, often))
    last, bank, low = calendar.monthrange(year, month)[1], b.num(m, "C7"), None
    for k in range(last):
        day = dt.date(year, month, k + 1)
        i, o = total(money_in, day), total(bills, day)
        bank += i - o - everyday / last
        for col, want in (("C", i), ("D", o), ("F", bank)):
            t.same(b.get("Day by day", f"{col}{5 + k}"), want, f"Day by day {day}")
        if low is None or bank < low[0] - 1e-6:
            low = bank, day
    for k in range(12):
        days = [dt.date(year, k + 1, d + 1) for d in range(calendar.monthrange(year, k + 1)[1])]
        for col, rows in (("C", money_in), ("D", bills)):
            t.same(b.get("Whole year", f"{col}{7 + k}"), sum(total(rows, d) for d in days), f"Whole year {MONTHS[k]} {col}")
    if any(a for a, _, _ in money_in + bills):
        t.true(f"{low[1]:%b} {low[1].day}" in b.get("This month", "B7"), "This month names the wrong lowest day")


def check_budget(b, t):
    year = int(b.num("Plan", "C4"))
    cats, r = [], 17
    while ("Plan", f"B{r}") in b.cells:
        cats.append((b.get("Plan", f"B{r}") or "", b.get("Plan", f"C{r}") or "", b.num("Plan", f"D{r}")))
        r += 1
    save = b.get("Lists", "D2") if b.get("Lists", "D2") == "Save" else "Savings"
    spent, r = {}, 6
    while ("Log", f"B{r}") in b.cells:
        day = b.date("Log", f"B{r}")
        if day and day.year == year:
            key = b.get("Log", f"D{r}") or "", day.month
            spent[key] = spent.get(key, 0) + b.num("Log", f"E{r}")
        r += 1
    col = lambda k: chr(ord("C") + k)
    totals = {}
    for k in range(1, 13):
        came = spent.get(("Money in", k), 0)
        for i, (name, _, _) in enumerate(cats):
            t.same(b.get("Year", f"{col(k)}{12 + i}"), spent.get((name, k), 0) if name else 0, f"Year {name} month {k}")
        saved = sum(spent.get((n, k), 0) for n, g, _ in cats if n and g == save)
        out = sum(spent.get((n, k), 0) for n, g, _ in cats if n and g != save)
        totals[k] = came, out, saved, came - out - saved
        for row, want in zip((6, 7, 8, 9), totals[k]):
            t.same(b.get("Year", f"{col(k)}{row}"), want, f"Year row {row} month {k}")
    k = MONTHS.index(b.get("Report", "D4")) + 1
    for ref, want in zip(("B9", "E9", "H9", "K9"), totals[k]):
        t.same(b.get("Report", ref), want, f"Report {ref}")
    r = 2
    while b.get("Lists", f"D{r}"):
        g = b.get("Lists", f"D{r}")
        t.same(b.get("Lists", f"E{r}"), sum(p for _, x, p in cats if x == g), f"Planned {g}")
        t.same(b.get("Lists", f"F{r}"), sum(spent.get((n, k), 0) for n, x, _ in cats if n and x == g), f"Actual {g}")
        r += 1
    ranked = sorted((spent.get((n, k), 0) for n, _, _ in cats if n), reverse=True)
    for i, want in enumerate(ranked[:min(8, len(ranked))]):
        if ("Lists", f"K{2 + i}") in b.cells:
            t.same(b.get("Lists", f"K{2 + i}"), max(0, want), f"Biggest number {i + 1}")
    start = b.date("Goals", "C4")
    for r in range(7, 12):
        cost, have, each = (b.num("Goals", f"{c}{r}") for c in "CDE")
        if cost and each and have < cost:
            n = int(-(-round((cost - have) / each, 9) // 1))
            t.same(b.get("Goals", f"G{r}"), n, f"Goal row {r} months")
            y, mo = divmod(start.month - 1 + n, 12)
            got = b.date("Goals", f"H{r}")
            t.true(got and (got.year, got.month) == (start.year + y, mo + 1), f"Goal row {r} lands in the wrong month")


def run_loan(owed, rate, n, extra, once, once_at):
    pay, interest, months = cents(payment(owed, rate, n)), 0.0, 0
    while owed > 0.004:
        months += 1
        i = cents(owed * rate / 12)
        due_now = owed + i if months == n else min(pay, owed + i)
        more = min(owed - (due_now - i), extra + (once if months == once_at else 0))
        owed, interest = cents(owed - (due_now - i) - more), interest + i
    return pay, months, interest


def run_debts(debts, extra, key):
    """debts: [(owed, rate, smallest payment)], paid with one fixed total each month."""
    line = sorted((d for d in debts if d[0] > 0), key=key)
    total, owed, interest, gone = sum(d[2] for d in line) + extra, [d[0] for d in line], 0.0, [None] * len(line)
    for month in range(1, 361):
        grown = [cents(o * (1 + d[1] / 12)) for o, d in zip(owed, line)]
        interest += sum(grown) - sum(owed)
        paid = [min(g, d[2]) for g, d in zip(grown, line)]
        left = total - sum(paid)
        for i, g in enumerate(grown):
            more = max(0, min(g - paid[i], left))
            paid[i], left = paid[i] + more, left - more
        owed = [cents(g - p) for g, p in zip(grown, paid)]
        gone = [month if o == 0 and x is None else x for o, x in zip(owed, gone)]
        if not any(owed):
            return month, interest, gone
    return 0, interest, gone


def check_loans(b, t):
    s = "Loan payoff"
    owed, rate, years, extra, once, at = (b.num(s, f"E{r}") for r in (4, 5, 6, 8, 9, 10))
    if owed and years:
        n = min(360, int(years * 12 + 0.5))
        pay, months, interest = run_loan(owed, rate, n, extra, once, int(at))
        base = run_loan(owed, rate, n, 0, 0, 0)[2]
        t.same(b.get(s, "B15"), pay, "Loan payment")
        t.same(b.get(s, "H15"), interest, "Loan interest", 1)
        t.same(b.get(s, "K15"), base - interest, "Loan interest saved", 1)
        t.same(sum(isinstance(b.get("Payment schedule", f"B{r}"), float) for r in range(5, 365)), months, "Number of payments", 0)

    s = "Debt payoff"
    debts = [(b.num(s, f"F{r}"), b.num(s, f"H{r}"), b.num(s, f"J{r}")) for r in range(6, 12)]
    if any(d[0] for d in debts):
        for (c, own), key in ((("F", 6), lambda d: d[0]), (("J", 27), lambda d: (-d[1], d[0]))):
            months, interest, gone = run_debts(debts, b.num(s, "F13"), key)
            what = "smallest first" if c == "F" else "highest rate first"
            if months:
                t.same(b.get(s, f"{c}19"), interest, f"Debt interest, {what}", 1)
            else:
                t.same(b.get(s, f"{c}19"), "Over 30 years", f"Debt interest, {what}")
            for i, g in enumerate(gone):
                t.same(b.get(s, f"{'F' if c == 'F' else 'L'}{41 + i}"), g or "over 30 years", f"Debt {i + 1} gone, {what}", 0)

    s = "Student loans"
    loans = [(b.num(s, f"F{r}"), b.num(s, f"H{r}")) for r in range(5, 15) if b.num(s, f"F{r}")]
    whole = sum(o for o, _ in loans)
    for r, y in zip(range(21, 25), (10, 15, 20, 25)):
        if loans:
            p = sum(payment(o, i, y * 12) for o, i in loans)
            t.same(b.get(s, f"E{r}"), p, f"Student loans over {y} years")
            t.same(b.get(s, f"G{r}"), p * y * 12 - whole, f"Student loan interest over {y} years", 1)
            std = 10 if whole < 25000 else 15 if whole < 50000 else 20 if whole < 100000 else 25
            t.true((b.get(s, f"L{r}") == "Standard plan*") == (std == y), f"Standard plan mark is wrong at {y} years")

    s = "Debt-to-income"
    pay = sum(b.num(s, f"F{r}") for r in range(5, 8))
    if pay:
        t.same(b.get(s, "B21"), sum(b.num(s, f"F{r}") for r in range(10, 16)) / pay, "Debt-to-income", 1e-6)
        t.same(b.get(s, "E21"), b.num(s, "F10") / pay, "Housing share", 1e-6)

    s = "Home purchase"
    price, down, rate, years, tax, ins, hoa, pmi, close, move, cash, pay, other, limit = (b.num(s, f"F{r}") for r in range(4, 18))
    if price and years:
        def monthly(p):
            loan = p * (1 - down)
            return payment(loan, rate, years * 12) + p * tax / 12 + ins / 12 + hoa + (loan * pmi / 12 if down < 0.2 else 0)

        need = price * (down + close) + move
        t.same(b.get(s, "B23"), monthly(price), "Home monthly cost")
        t.same(b.get(s, "E23"), need, "Home cash needed")
        t.same(b.get(s, "H23"), cash - need, "Home cash left")
        if pay:
            t.same(b.get(s, "K23"), (monthly(price) + other) / pay, "Home debt-to-income", 1e-6)
            fits = b.num("Engine", "AG5")
            room = pay * limit - other - ins / 12 - hoa
            t.true(abs(monthly(fits) + other - pay * limit) < 0.05 if room > 0 else fits == 0, "The price that fits does not land on the limit")
        if down < 0.2:
            loan, owed, k = price * (1 - down), price * (1 - down), 0
            p = payment(loan, rate, years * 12)
            while owed > 0.8 * price + 1e-6:
                owed, k = owed * (1 + rate / 12) - p, k + 1
            t.same(b.get("Engine", "AG8"), k, "Month the loan reaches 80%", 0)

    s = "One-time money"
    have, low_left, high_left = b.num(s, "F4"), b.num(s, "F4"), b.num(s, "F4")
    for r in range(8, 18):
        if have and b.get(s, f"B{r}"):
            low, high = b.num(s, f"F{r}"), max(b.num(s, f"F{r}"), b.num(s, f"H{r}"))
            low_left, high_left = low_left - low, high_left - high
            t.same(b.get(s, f"J{r}"), high_left, f"One-time money left, row {r}")
            t.same(b.get(s, f"L{r}"), "Yes" if high_left >= 0 else "If costs stay low" if low_left >= 0 else "No", f"One-time money covered, row {r}")


def balance_after(owed, rate, n, months):
    """What is still owed after some months, paid down one month at a time."""
    p = payment(owed, rate, n) if owed else 0
    for _ in range(min(months, n)):
        owed = owed * (1 + rate / 12) - p
    return 0 if months >= n else owed


def check_rent_car(b, t):
    s = "Rent that fits"
    pay, home, share, util, ins, debt, rest, save, times = (b.num(s, f"F{r}") for r in range(4, 13))
    limits = []
    for ref, ok, want in (("E17", pay, max(0, pay * share - util)), ("H17", home, max(0, home - util - ins - debt - rest - save)),
                          ("K17", pay and times, pay / times if times else 0)):
        if ok:
            limits.append(want)
            t.same(b.get(s, ref), want, f"{s} {ref}")
    if limits:
        t.same(b.get(s, "B17"), min(limits), "Rent that fits")

    s, real, cash = "Compare places", {}, {}
    for c in "CDEF":
        v = {r: b.num(s, f"{c}{r}") for r in range(6, 20)}
        if v[6] and v[18]:
            other = v[7] + v[8] + v[9] + v[10] + v[11]
            whole = v[6] * (v[18] - v[19]) + other * v[18] + v[14] + v[16]
            real[c], cash[c] = whole / v[18], v[13] + v[14] + v[16] + v[6] * v[15]
            for r, want in ((24, v[6] + other), (25, cash[c]), (26, whole), (27, real[c])):
                t.same(b.get(s, f"{c}{r}"), want, f"{s} {c}{r}")
    if real:
        names = b.get(s, f"{min(real, key=real.get)}4"), b.get(s, f"{min(cash, key=cash.get)}4")
        t.true(b.get(s, "B21").startswith(names[0]) and f". {names[1]} takes the least cash" in b.get(s, "B21"), "Compare places names the wrong place")

    s = "Rent or buy"
    rent, rins, up, price, down, close, rate, years, tax, ins, hoa, pmi, fix, grow, sell, earn, stay = (b.num(s, f"F{r}") for r in range(4, 21))
    if rent and price and years and stay:
        loan, cash_in = price * (1 - down), price * (down + close)
        p = payment(loan, rate, years * 12)
        owed, rented, owned, value, wins = loan, 0.0, cash_in, price, None
        for y in range(1, 31):
            rented += 12 * (rent + rins) * (1 + up) ** (y - 1)
            owned += value * (tax + fix) + (ins + 12 * hoa) * (1 + up) ** (y - 1)
            if owed > 0.8 * price + 0.005:
                owned += pmi * owed
            for _ in range(12):
                if y <= years:
                    owed, owned = owed * (1 + rate / 12) - p, owned + p
            owed = 0 if y >= years else owed
            value *= 1 + grow
            renting = rented - cash_in * ((1 + earn) ** y - 1)
            buying = owned - (value * (1 - sell) - owed)
            wins = y if wins is None and buying <= renting else wins
            if y == stay:
                t.same(b.get(s, "B25"), renting, "Cost of renting", 1)
                t.same(b.get(s, "E25"), buying, "Cost of buying", 1)
                t.true(f"{'buying' if buying < renting else 'renting'} costs about" in b.get(s, "B22"), "Rent or buy names the wrong one")
        t.same(b.get(s, "H25"), wins or "Never", "Year buying starts to win", 0)

    s, owning = "Compare cars", {}
    for c in "CDE":
        v = {r: b.num(s, f"{c}{r}") for r in range(6, 23)}
        owed = max(0, v[6] + v[7] - v[8])
        n, keep = int(v[10] * 12 + 0.5), int(v[21] * 12 + 0.5)
        if not v[6] or not keep or (owed and not n):
            continue
        p = payment(owed, v[9], n) if owed else 0
        fuel = (v[13] / v[14] * v[15] if v[14] else 0) + v[16]
        run = v[12] + fuel + v[17] + v[18] / 12 + v[19]
        left = balance_after(owed, v[9], n, keep) if owed else 0
        whole = min(v[8], v[6] + v[7]) + p * min(n, keep) + left + run * keep - v[22]
        owning[c] = whole / keep
        for r, want in ((27, p), (28, fuel), (29, p + run), (30, p * n - owed if owed else 0), (31, left), (32, whole), (33, owning[c])):
            t.same(b.get(s, f"{c}{r}"), want, f"{s} {c}{r}", 0.05)
        if v[13]:
            t.same(b.get(s, f"{c}34"), owning[c] / v[13], f"{s} {c}34")
    if owning:
        t.true(b.get(s, "B24").startswith(b.get(s, f"{min(owning, key=owning.get)}4") + " costs the least"), "Compare cars names the wrong car")


def check_college(b, t):
    s, out, whole = "Colleges", "Side by side", {}
    first, second, later, most, rate, fee, prate, pfee, year_cap, all_cap, without = (b.num(s, f"C{r}") for r in range(25, 36))
    for c in "CDEF":
        v = {r: b.num(s, f"{c}{r}") for r in range(6, 22)}
        price, grants, years = sum(v[r] for r in range(6, 10)), v[11] + v[12], int(v[18])
        if not price or not years:
            continue
        net_all = paid_all = stu_all = par_all = stu_owes = par_owes = biggest = 0
        for y in range(1, years + 1):
            net = max(0, price * (1 + v[19]) ** (y - 1) - grants * (1 if y == 1 else v[13]))
            paid = min(net, v[15] + v[16])
            short = net - paid
            stu = min(short / (1 - fee), {1: first, 2: second}.get(y, later), max(0, most - stu_all))
            par = max(0, short - stu * (1 - fee)) / (1 - pfee)
            wait = years - y + 1.5  # from the start of that year to six months after the last one
            net_all, paid_all, stu_all, par_all = net_all + net, paid_all + paid, stu_all + stu, par_all + par
            stu_owes, par_owes, biggest = stu_owes + stu * (1 + rate * wait), par_owes + par * (1 + prate * wait), max(biggest, par)
            if y == 1:
                t.same(b.get(out, f"{c}8"), net, f"{out} {c} first year")
        tier = lambda x: 0 if x < 0.005 else 10 if x < 25000 else 15 if x < 50000 else 20 if x < 100000 else 25
        a, z = tier(stu_owes), tier(par_owes)
        sp, pp = payment(stu_owes, rate, a * 12) if a else 0, payment(par_owes, prate, z * 12) if z else 0
        whole[c] = paid_all + sp * a * 12 + pp * z * 12
        for r, want in ((7, price), (9, net_all), (10, paid_all), (11, stu_all), (12, par_all), (13, stu_owes), (14, sp), (15, a),
                        (16, par_owes), (17, pp), (18, z), (19, whole[c])):
            t.same(b.get(out, f"{c}{r}"), want, f"{out} {c}{r}", 0.05)
        if v[20]:
            t.same(b.get(out, f"{c}20"), sp * 12 / v[20], f"{out} {c}20", 1e-6)
            if without:
                t.same(b.get(out, f"{c}21"), whole[c] / (v[20] - without) if v[20] > without else "No extra pay", f"{out} {c}21", 0.001)
        t.same(b.get(out, f"{c}23"), "No" if biggest > year_cap + 0.005 or par_all > all_cap + 0.005 else "Yes", f"{out} {c} parent limits")
    if whole:
        t.true(b.get(out, "B4").startswith(b.get(s, f"{min(whole, key=whole.get)}4") + " costs the least"), "Side by side names the wrong college")


def grow(have, add, yearly, months):
    """Month by month, with new money at the end of each month."""
    for _ in range(months):
        have = have * (1 + yearly) ** (1 / 12) + add
    return have


def whole_months(start, end):
    """Counts forward one month at a time, unlike the workbook's one-line formula."""
    n = 0
    while True:
        y, m = divmod(start.month + n, 12)
        first = dt.date(start.year + y, m + 1, 1)
        last = (first + dt.timedelta(31)).replace(day=1) - dt.timedelta(1)
        if first.replace(day=min(start.day, last.day)) > dt.date(end.year, end.month, end.day):
            return n
        n += 1


def check_savings(b, t):
    s = "Savings goal"
    cost, have, rate, add = b.num(s, "F5"), b.num(s, "F6"), b.num(s, "F9"), b.num(s, "F10")
    start, by = b.date(s, "F7"), b.date(s, "F8")
    if cost and start and by:
        n = whole_months(start, by)
        t.same(b.get(s, "E15"), n, "Months to the goal", 0)
        need = b.num("Engine", "B4")
        if n and need:
            t.same(grow(have, need, rate, n), cost, "Saving the amount shown should land on the goal", 0.05)
        elif n:
            t.true(grow(have, 0, rate, n) >= cost - 0.01, "Savings goal says nothing is needed, but it is short")
        t.true(0 <= b.num(s, "H15") - need < 1.001, "Savings goal rounds the wrong way")
        t.true(("already have enough" in b.get(s, "B12")) == (have >= cost), "Savings goal says it is funded when it is not")
        months = int(b.num("Engine", "B5"))
        if months > 0:
            t.true(grow(have, add, rate, months) >= cost - 0.01 > grow(have, add, rate, months - 1) - 0.02, "Savings goal date is off")

    s = "Savings account"
    have, add, rate, other, years = (b.num(s, f"F{r}") for r in range(4, 9))
    if (have or add) and years and abs(years * 12 - round(years * 12)) < 1e-9:
        n = round(years * 12)
        mine = grow(have, add, rate, n)
        t.same(b.get(s, "H13"), mine, "Savings account balance", 0.05)
        t.same(b.get(s, "E13"), mine - have - add * n, "Savings account interest", 0.05)
        if other:
            t.same(b.get(s, "K13"), grow(have, add, other, n), "The other bank", 0.05)

    s = "529 plan"
    age, start, years, have, add, rate, cost, up, share = (b.num(s, f"F{r}") for r in range(4, 13))
    if start and years and cost:
        n = int(max(0, start - age)) * 12
        saved = grow(have, add, rate, n)
        bills = [cost * (1 + up) ** (n / 12 + y) for y in range(int(years))]
        t.same(b.get(s, "B17"), saved, "529 savings", 0.05)
        t.same(b.get(s, "E17"), sum(bills), "Bill for every year of college", 0.05)
        # Spend the covered share of each bill at the start of its year. The money should run out exactly.
        left, covered = saved, b.num(s, "H17")
        for i, bill in enumerate(bills):
            left = (left if i == 0 else left * (1 + rate)) - bill * covered
        t.same(left, 0, "529 money should run out on the last bill", 0.05)
        need = b.num("Engine", "N6")
        t.true(0 <= b.num(s, "K17") - need < 1.001, "529 monthly amount rounds the wrong way")
        if n and need:
            whole = sum(x / (1 + rate) ** i for i, x in enumerate(bills))
            t.same(grow(have, need, rate, n), share * whole, "529 monthly amount should reach the share", 0.05)
        if not n and share:
            gap = share * sum(x / (1 + rate) ** i for i, x in enumerate(bills)) - have
            t.same(need, max(0, gap), "529 gap when college starts now", 0.05)
            t.true(b.get(s, "K16") == "Still needed now", "529 gap is labelled as a monthly amount")
            t.true(("more now" in b.get(s, "B14")) == (gap > 0.005), "529 sentence hides the gap")

    s = "Retirement"
    age, stop, have, pay, share, each, cap, extra, ira, up, rate, prices, draw = (b.num(s, f"F{r}") for r in range(4, 17))
    base, c50, c60, ira_max, ira50 = (b.num(s, f"F{r}") for r in range(46, 51))
    if age and stop > age:
        yours = theirs = own = 0
        low = high = mid = have
        for i in range(int(min(60, stop - age))):
            a, wage, rise = age + i, pay * (1 + up) ** i, (1 + prices) ** i
            more = c60 if a in (60, 61, 62, 63) else c50 if a >= 50 else 0
            room = (base + more) * rise + max(0, min(extra, 15000 - extra * i))
            you = min(wage * share, room)
            boss = each * min(you, wage * cap)
            roth = min(ira * (1 + up) ** i, (ira_max + (ira50 if a >= 50 else 0)) * rise)
            yours, theirs, own = yours + you, theirs + boss, own + roth
            low, mid, high = (x * (1 + rate + d) + you + boss + roth for x, d in ((low, -0.02), (mid, 0), (high, 0.02)))
            if i == 0:
                t.same(b.get(s, "H21"), max(0, each * cap * pay - boss), "Match missed")
                t.same(b.get(s, "K21"), room, "Limit this year")
        real = mid / (1 + prices) ** int(min(60, stop - age))
        t.same(b.get(s, "B21"), real, "Retirement in today's dollars", 0.5)
        t.same(b.get(s, "E21"), real * draw / 12, "Retirement a month", 0.05)
        for ref, want in (("AJ12", mid), ("AK12", low), ("AL12", high)):
            t.same(b.get("Engine", ref), want, f"Retirement chart {ref}", 0.5)
        said = [float(x.replace(",", "")) for x in re.findall(r"\$([\d,]+)", b.get(s, "B22"))]
        for got, want in zip(said, (mid, yours + own, theirs)):
            t.same(got, want, "Retirement sentence", 1)

    s = "Yearly bills"
    start, now, later = b.date(s, "F4"), 0, 0
    for r in range(7, 19):
        amount, due_on = b.num(s, f"E{r}"), b.date(s, f"H{r}")
        if start and amount and due_on:
            months = max(1, whole_months(start, due_on))
            each = max(0, amount - b.num(s, f"J{r}")) / months
            t.same(b.get(s, f"L{r}"), each, f"Yearly bill row {r}")
            now, later = now + each, later + amount * (b.num(s, f"G{r}") or 1) / 12
    if later:
        t.true(0 <= b.num(s, "B23") - now + 1e-6 < 1.001, "Yearly bills for now")
        t.true(0 <= b.num(s, "E23") - later + 1e-6 < 1.001, "Yearly bills settle to")
        said = [float(x.replace(",", "")) for x in re.findall(r"\$([\d,]+)", b.get(s, "B20"))]
        for got, want in zip(said, (now, later)):
            t.true(0 <= got - want + 1e-6 < 1.001, "Yearly bills sentence rounds the wrong way")


CHECKS = {"My numbers": check_household, "Plan": check_budget, "Loan payoff": check_loans, "Rent that fits": check_rent_car,
          "Colleges": check_college, "Retirement": check_savings}


def check(path):
    b, t = Book(path), Tally()
    check_file(b, t)
    CHECKS[next(x for x in CHECKS if x in b.tabs)](b, t)
    return t


PLANTED = 7  # five in the workbooks, two in the prompts (the number and the quote)
PROMPTS = ROOT.parent / "AI_PROMPTS.md"
ANSWER = re.compile(r"<!-- answer: (\S+\.xlsx) \| ([^|]+)!([A-Z]+\d+) \| (.+?) -->")


def check_prompts(text, t):
    """Every right answer quoted in AI_PROMPTS.md has to match the filled-in example it came from."""
    books = {}
    for part in text.split("\n## ")[1:]:
        found = ANSWER.findall(part)
        name = part.splitlines()[0]
        if "Test it with" in part:
            t.true(bool(found), f"{name}: the test has no answer to check")
        for file, tab, ref, shown in found:
            if file not in books:
                books[file] = Book(PROMPTS.parent / file)
            b = books[file]
            t.true(shown in part.split("<!-- answer")[0], f"{name}: the prompt doesn't quote {shown}")
            got, want = b.get(tab, ref), shown.replace("$", "").replace(",", "")
            if want.endswith("%"):
                t.same(got * 100, float(want[:-1]), f"{name}: {tab} {ref}", 0.51 if "." not in want else 0.051)
            elif re.fullmatch(r"[\d.]+", want):
                t.same(got, float(want), f"{name}: {tab} {ref}", 0.0051 if re.search(r"\.\d\d", want) else 0.051 if "." in want else 0.51)
            else:
                t.same(got, shown, f"{name}: {tab} {ref}")


def selftest():
    """A checker that can't fail proves nothing, so change one answer and expect a complaint."""
    book = Book(ROOT / "loan-and-home-calculators-example.xlsx")
    book.cells["Loan payoff", "B15"] += 1
    t = Tally()
    check_loans(book, t)
    book2 = Book(ROOT / "monthly-budget-example.xlsx")
    book2.cells["Report", "E9"] += 1
    check_budget(book2, t)
    for name, tab, ref, run in (("renting-and-car-calculators", "Compare cars", "C33", check_rent_car),
                                ("college-comparison", "Side by side", "D19", check_college),
                                ("savings-and-retirement-calculators", "Retirement", "B21", check_savings)):
        planted = Book(ROOT / f"{name}-example.xlsx")
        planted.cells[tab, ref] += 1
        run(planted, t)
    check_prompts(PROMPTS.read_text(encoding="utf-8").replace("| $221 -->", "| $222 -->"), t)
    # The Education Department's own example: $30,000 is $341 a month over 10 years and $262 over 15
    # (fact sheet, June 9, 2026). It doesn't state the rate. One rate, 6.52%, has to fit both.
    known = Tally()
    known.same(payment(30000, 0.0652, 120), 341, "Published 10-year payment", 1)
    known.same(payment(30000, 0.0652, 180), 262, "Published 15-year payment", 1)
    if len(t.problems) != PLANTED or known.problems:
        print("SELFTEST FAILED: planted errors caught:", t.problems, "published example:", known.problems)
        return 1
    print(f"Planted {PLANTED} wrong answers and every one was caught. The published loan example matches.")
    return 0


def main(argv=()):
    files = sorted(ROOT.glob("*.xlsx"))
    failed = 0 if files else 1
    for path in files:
        t = check(path)
        print(f"{'FAIL' if t.problems else 'ok  '} {path.name}: {t.count} checks")
        for p in t.problems[:10]:
            print("     ", p)
        failed += bool(t.problems)
    t = Tally()
    check_prompts(PROMPTS.read_text(encoding="utf-8"), t)
    print(f"{'FAIL' if t.problems else 'ok  '} {PROMPTS.name}: {t.count} checks")
    for p in t.problems:
        print("     ", p)
    failed += bool(t.problems)
    if not files:
        print("No workbooks found in", ROOT)
    if "--selftest" in argv:
        failed += selftest()
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

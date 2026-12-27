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
FULL_CHARTS = {"Goals": ("Lists!R2:R6", "Lists!S2:S6"), "One-time money": ("Engine!AQ2:AQ11", "Engine!AR2:AR11", "Engine!AS2:AS11")}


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


def check(path):
    b, t = Book(path), Tally()
    check_file(b, t)
    {"My numbers": check_household, "Plan": check_budget, "Loan payoff": check_loans}[
        next(x for x in ("My numbers", "Plan", "Loan payoff") if x in b.tabs)](b, t)
    return t


def selftest():
    """A checker that can't fail proves nothing, so change one answer and expect a complaint."""
    book = Book(ROOT / "loan-and-home-calculators-example.xlsx")
    book.cells["Loan payoff", "B15"] += 1
    t = Tally()
    check_loans(book, t)
    book2 = Book(ROOT / "monthly-budget-example.xlsx")
    book2.cells["Report", "E9"] += 1
    check_budget(book2, t)
    # The Education Department's own example: $30,000 is $341 a month over 10 years and $262 over 15
    # (fact sheet, June 9, 2026). It doesn't state the rate. One rate, 6.52%, has to fit both.
    known = Tally()
    known.same(payment(30000, 0.0652, 120), 341, "Published 10-year payment", 1)
    known.same(payment(30000, 0.0652, 180), 262, "Published 15-year payment", 1)
    if len(t.problems) != 2 or known.problems:
        print("SELFTEST FAILED: planted errors caught:", t.problems, "published example:", known.problems)
        return 1
    print("Planted 2 wrong answers and both were caught. The published loan example matches.")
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
    if not files:
        print("No workbooks found in", ROOT)
    if "--selftest" in argv:
        failed += selftest()
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

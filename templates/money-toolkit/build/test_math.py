#!/usr/bin/env python3
"""Fill blank workbooks with random and awkward numbers, recalculate, and check every answer.

Assumes openpyxl and LibreOffice. Takes a minute or two.

    python3 templates/money-toolkit/build/test_math.py
"""
import datetime as dt
import random
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from openpyxl import load_workbook

import build_all
from check_workbooks import MONTHS, ROOT, check

OFTEN = ["Every month", "Every 2 weeks", "Every week", "Every 3 months", "Once a year", "Just once",
         "2nd Wednesday", "3rd Wednesday", "4th Wednesday"]
D = dt.date


def household(wb, rnd, case):
    m, year = wb["My numbers"], rnd.choice([2027, 2028])
    m["C5"], m["C6"], m["C7"], m["C8"] = MONTHS[1 if case < 2 else rnd.randrange(12)], year, rnd.randint(-200, 3000), 100
    for first, most in ((12, 8), (23, 24)):
        for i in range(rnd.randint(1, most)):
            r = first + i
            m[f"B{r}"], m[f"D{r}"], m[f"E{r}"] = f"Item {r}", rnd.randint(1, 900), rnd.choice(OFTEN)
            m[f"F{r}"] = D(year, 1, 1) + dt.timedelta(rnd.randint(-400, 364))
            if first == 23:
                m[f"C{r}"] = rnd.choice(["Home", "Utilities", "Savings"])
    m["D12"], m["E12"], m["F12"] = 700, "Every month", D(year - 1, 1, 31)  # the 31st in short months
    for r in range(50, 58):
        m[f"C{r}"] = rnd.randint(0, 300)


def budget(wb, rnd, case):
    plan, log = wb["Plan"], wb["Log"]
    rows = [r for r in range(17, plan.max_row + 1) if plan[f"B{r}"].value]
    names = [plan[f"B{r}"].value for r in rows] + ["Money in"]
    plan["D9"] = rnd.randint(0, 9000)
    for r in rows:
        plan[f"D{r}"] = rnd.randint(0, 900)
    wb["Report"]["D4"] = rnd.choice(MONTHS)
    for i in range(rnd.choice([1, 40, 1500])):
        log[f"B{6 + i}"] = D(2027, 1, 1) + dt.timedelta(rnd.randint(-40, 400))
        log[f"D{6 + i}"], log[f"E{6 + i}"] = rnd.choice(names), round(rnd.uniform(-50, 600), 2)
    g = wb["Goals"]
    for r in range(7, 12):
        g[f"B{r}"], g[f"C{r}"], g[f"D{r}"], g[f"E{r}"] = f"Goal {r}", rnd.randint(1, 9000), rnd.randint(0, 5000), rnd.randint(0, 400)


def loans(wb, rnd, case):
    rate = lambda hi: rnd.choice([0, round(rnd.uniform(0.001, hi), 4), round(rnd.uniform(0.001, hi), 4)])

    def fill(tab, col, first, values):
        for i, v in enumerate(values):
            wb[tab][f"{col}{first + i}"] = v

    fill("Loan payoff", "E", 4, [rnd.randint(500, 900000), rate(0.3), rnd.choice([1, 2.5, 5, 15, 30]), D(2027, 1, 31),
                                 rnd.choice([0, 25, 900]), rnd.choice([0, 4000]), rnd.randint(1, 20)])
    for r in range(6, 6 + rnd.randint(1, 6)):
        owed = rnd.randint(50, 25000)
        fill("Debt payoff", "B", r, [f"Debt {r}"])
        fill("Debt payoff", "F", r, [owed])
        fill("Debt payoff", "H", r, [rate(0.32)])
        fill("Debt payoff", "J", r, [rnd.randint(1, 20) if case == 1 else max(15, owed // 40)])
    fill("Debt payoff", "F", 13, [0 if case == 1 else rnd.choice([0, 100, 1500])])
    for r in range(5, 5 + rnd.randint(1, 10)):
        fill("Student loans", "F", r, [rnd.randint(500, 20000)])
        fill("Student loans", "H", r, [rate(0.09)])
    fill("Debt-to-income", "F", 5, [rnd.randint(1000, 15000), rnd.randint(0, 5000)])
    fill("Debt-to-income", "F", 10, [rnd.randint(0, 4000) for _ in range(6)])
    fill("Home purchase", "F", 4, [rnd.randint(60000, 1500000), rnd.choice([0, 0.035, 0.1, 0.2, 0.4]), rate(0.12), rnd.choice([10, 15, 30]),
                                   rnd.uniform(0, 0.03), rnd.randint(0, 6000), rnd.randint(0, 600), rnd.uniform(0, 0.015), rnd.uniform(0, 0.06),
                                   rnd.randint(0, 9000), rnd.randint(0, 300000), rnd.randint(2000, 30000), rnd.randint(0, 4000),
                                   rnd.choice([0.28, 0.36, 0.43]), rnd.uniform(0, 0.05)])
    fill("One-time money", "F", 4, [rnd.randint(500, 40000)])
    for r in range(8, 8 + rnd.randint(1, 10)):
        low = rnd.randint(100, 9000)
        fill("One-time money", "B", r, [f"Thing {r}"])
        fill("One-time money", "F", r, [low])
        fill("One-time money", "H", r, [rnd.choice([None, low + 500, low * 2])])


def put(wb, tab, col, first, values):
    for i, v in enumerate(values):
        wb[tab][f"{col}{first + i}"] = v


def renting(wb, rnd, case):
    rate = lambda hi: rnd.choice([0, round(rnd.uniform(0.001, hi), 4), round(rnd.uniform(0.001, hi), 4)])
    put(wb, "Rent that fits", "F", 4, [rnd.choice([0, rnd.randint(900, 15000)]), rnd.randint(700, 11000), rnd.choice([0.25, 0.3, 0.5]), rnd.randint(0, 400),
                                       rnd.randint(0, 40), rnd.randint(0, 2000), rnd.randint(200, 4000), rnd.randint(0, 900), rnd.choice([0, 2.5, 3])])
    for c in "CDEF"[:rnd.randint(1, 4)]:
        put(wb, "Compare places", c, 6, [rnd.randint(300, 4000)] + [rnd.randint(0, 300) for _ in range(5)])
        put(wb, "Compare places", c, 13, [rnd.randint(0, 4000), rnd.randint(0, 800), rnd.choice([0, 1, 2, 3]), rnd.randint(0, 2000)])
        put(wb, "Compare places", c, 18, [rnd.choice([1, 6, 12, 13, 24]), rnd.choice([0, 0, 0.5, 1])])
    put(wb, "Rent or buy", "F", 4, [rnd.randint(500, 6000), rnd.randint(0, 40), rate(0.08), rnd.randint(60000, 1500000), rnd.choice([0, 0.035, 0.1, 0.2, 1]),
                                    rnd.uniform(0, 0.06), rate(0.12), rnd.choice([1, 10, 15, 30]), rnd.uniform(0, 0.03), rnd.randint(0, 6000), rnd.randint(0, 600),
                                    rate(0.015), rnd.uniform(0, 0.03), rate(0.08), rnd.uniform(0, 0.1), rate(0.08), rnd.randint(1, 30)])
    for c in "CDE"[:rnd.randint(1, 3)]:
        price = rnd.randint(1500, 90000)
        put(wb, "Compare cars", c, 6, [price, rnd.randint(0, 6000), rnd.choice([0, 2500, price * 2]), rate(0.25), rnd.choice([1, 3, 4.5, 7])])
        put(wb, "Compare cars", c, 12, [rnd.randint(0, 500), rnd.choice([0, 400, 2500]), rnd.choice([None, 22, 41.5]), rnd.uniform(2, 6), rnd.choice([None, 60]),
                                        rnd.randint(0, 300), rnd.randint(0, 900), rnd.randint(0, 200)])
        put(wb, "Compare cars", c, 21, [rnd.choice([1, 2.5, 6, 12]), rnd.randint(0, price)])


def college(wb, rnd, case):
    for c in "CDEF"[:rnd.randint(1, 4)]:
        put(wb, "Colleges", c, 6, [rnd.randint(0, 65000), rnd.randint(1, 22000), rnd.randint(0, 2000), rnd.randint(0, 5000)])
        put(wb, "Colleges", c, 11, [rnd.choice([0, 9000, 40000]), rnd.choice([0, 7000, 60000]), rnd.choice([0, 0.5, 1])])
        put(wb, "Colleges", c, 15, [rnd.choice([0, 4000, 30000]), rnd.randint(0, 4000)])
        put(wb, "Colleges", c, 18, [rnd.randint(1, 6), rnd.choice([0, 0.03, 0.08]), rnd.choice([None, 35000, 90000]), rnd.choice([None, 0.6])])
    put(wb, "Colleges", "C", 25, rnd.choice([[5500, 6500, 7500, 31000], [9500, 10500, 12500, 57500], [0, 0, 0, 0]]))
    if case == 1:
        put(wb, "Colleges", "C", 29, [0, 0, 0, 0])
    wb["Colleges"]["C35"] = rnd.choice([None, 41000])


def savings(wb, rnd, case):
    """The last case has a goal that interest alone reaches."""
    rate = lambda hi: rnd.choice([0, round(rnd.uniform(0.001, hi), 4), round(rnd.uniform(0.001, hi), 4)])
    start = rnd.choice([D(2027, 1, 31), D(2027, rnd.randint(1, 12), rnd.randint(1, 28))])
    put(wb, "Savings goal", "F", 5, [rnd.randint(200, 60000), rnd.choice([0, 500, 70000]), start, start + dt.timedelta(rnd.choice([1, 29, 200, 900, 5000])),
                                     rate(0.07), rnd.choice([None, 40, 900])])
    if case == 17:
        put(wb, "Savings goal", "F", 5, [1100, 1000, D(2027, 1, 31), D(2029, 1, 31), 0.1, None])
    put(wb, "Savings account", "F", 4, [rnd.randint(0, 50000), rnd.randint(1, 900), rate(0.06), rnd.choice([None, 0.05]), rnd.choice([0.5, 1, 7, 30])])
    put(wb, "529 plan", "F", 4, [rnd.choice([0, 0, 9, 17, 18, 20]), 18, rnd.randint(1, 6), rnd.randint(0, 40000), rnd.choice([0, 100, 1500]), rate(0.1),
                                 rnd.randint(3000, 95000), rate(0.07), rnd.choice([None, 0.3, 1])])
    age = rnd.choice([16, 34, 49, 58, 62])
    put(wb, "Retirement", "F", 4, [age, age + rnd.choice([1, 6, 20, 54]), rnd.randint(0, 900000), rnd.choice([0, 45000, 400000]), rnd.choice([0, 0.03, 0.15, 1]),
                                   rnd.choice([0, 0.5, 1, 2]), rnd.choice([0, 0.04, 0.06]), rnd.choice([0, 1800, 3000]), rnd.choice([0, 2000, 20000]), rate(0.06),
                                   rate(0.1), rate(0.06), 0.04])
    for r in range(7, 7 + rnd.randint(1, 12)):
        for c, v in zip("BEGHJ", (f"Bill {r}", rnd.randint(20, 5000), rnd.choice([None, 1, 2, 4]), D(2027, 1, 1) + dt.timedelta(rnd.randint(-60, 700)), rnd.choice([None, 50, 6000]))):
            wb["Yearly bills"][f"{c}{r}"] = v
    wb["Yearly bills"]["F4"] = D(2027, 1, 31)


PLANS = [("household-money-plan", household, 6), ("monthly-budget", budget, 4), ("renter-budget", budget, 2), ("first-job-budget", budget, 2),
         ("my-first-budget", budget, 2), ("loan-and-home-calculators", loans, 12), ("renting-and-car-calculators", renting, 16),
         ("college-comparison", college, 14), ("savings-and-retirement-calculators", savings, 18)]


def main():
    with tempfile.TemporaryDirectory() as tmp:
        jobs = []
        for name, fill, cases in PLANS:
            for case in range(cases):
                wb = load_workbook(ROOT / f"{name}.xlsx")
                fill(wb, random.Random(f"{name} {case}"), case)
                jobs.append(Path(tmp, f"{name}-{case}.xlsx"))
                wb.save(jobs[-1])

        def run(path):
            build_all.recalc(path)
            return check(path)

        with ThreadPoolExecutor(4) as pool:
            results = list(pool.map(run, jobs))
    bad = 0
    for path, t in zip(jobs, results):
        for p in t.problems[:6]:
            print("FAIL", path.stem, p)
        bad += len(t.problems)
    print(f"{len(jobs)} filled workbooks, {sum(t.count for t in results)} checks, {bad} wrong")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())

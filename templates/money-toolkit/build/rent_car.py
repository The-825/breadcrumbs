"""Renting and car calculators: what rent fits, places side by side, rent or buy, cars side by side.

Every calculator works on its own. The Report tab repeats each one's answer in a sentence.
"""
from style import *

W = [3] + [9.3] * 12
PLACES, CARS = "CDEF", "CDE"
YEARS = 30


def best(cols, row, names, pick="MIN"):
    """The name at the top of the column with the lowest (or highest) number in a row."""
    a, z = cols[0], cols[-1]
    return f"INDEX(${a}${names}:${z}${names},MATCH({pick}(${a}${row}:${z}${row}),${a}${row}:${z}${row},0))"


def build(sample, out):
    wb = new_book()
    X = lambda v: v if sample else None
    XS = lambda *v: v if sample else [None] * len(v)
    e = wb.create_sheet("Engine")
    start_here(
        wb, "Renting and car calculators", "What a place or a car really costs each month, before you sign.",
        [
            "Pick the tab for your question. Each one works by itself, so you can skip the rest.",
            '"Rent that fits": a rent you can carry after your other bills, not just the most a landlord allows.',
            '"Compare places": up to four apartments side by side, with the fees and the cash to move in.',
            '"Rent or buy": when buying starts to cost less, if it does.',
            '"Compare cars": up to three cars, with gas, insurance and repairs counted, and what each costs a mile.',
            '"Report" puts every answer on one page you can print.',
        ],
        ([SAMPLE_NOTE] if sample else []) + [
            "Yellow boxes are yours to fill in. Everything else fills itself in, so leave it alone.",
            "Type rates with the percent sign, like 6.5%.",
            "Going to see places or cars? Print the blank tab and fill it in by hand while you are there.",
        ] + COMMON_NOTES)

    # ---- Rent that fits
    s = sheet(wb, "Rent that fits", W)
    title(s, "Rent that fits", "A rent you can carry after your other bills.", 13)
    fields(s, 4, [
        ("Pay a month, before taxes", X(4600), MONEY, "Everyone who will help pay the rent."),
        ("Pay that reaches your bank", X(3720), MONEY, "Take-home pay, for the same people."),
        ("Share of pay for housing", 0.3, PCT, "30% is HUD's line, with utilities counted."),
        ("Utilities a month", X(150), MONEY, "Only what the rent doesn't cover."),
        ("Renters insurance a month", X(18), MONEY, None),
        ("Debt payments a month", X(385), MONEY, "Car, cards, student loans."),
        ("Food, gas, phone, all the rest", X(1520), MONEY, "Look at last month to get this right."),
        ("Savings a month", X(250), MONEY, "Keep it in. It is what covers a bad month."),
        ("Landlord wants pay of", 3, "0.0", "times the rent. Ask, and change it."),
    ], vc="F")
    e["A1"], e["B1"] = "What limits the rent", "Rent"
    for i, (name, v) in enumerate([
        ("Your share of pay", "=IF(N('Rent that fits'!F4)>0,MAX(0,'Rent that fits'!F4*'Rent that fits'!F6-'Rent that fits'!F7),\"\")"),
        ("What your other bills leave", "=IF(N('Rent that fits'!F5)>0,MAX(0,'Rent that fits'!F5-SUM('Rent that fits'!F7:F11)),\"\")"),
        ("The landlord's rule", "=IF(AND(N('Rent that fits'!F4)>0,N('Rent that fits'!F12)>0),'Rent that fits'!F4/'Rent that fits'!F12,\"\")"),
    ]):
        e[f"A{2 + i}"], e[f"B{2 + i}"], e[f"C{2 + i}"] = name, v, f"=N(B{2 + i})"
        e[f"C{2 + i}"].number_format = MONEY
    fits = "MIN(Engine!$B$2:$B$4)"
    banner(s, 14, f'=IF(COUNT(Engine!$B$2:$B$4)=0,"Fill in the yellow boxes to see a rent that fits.","Rent up to about "&{dollars(fits)}&" a month fits. "'
           f'&IF({fits}=Engine!$B$3,"Your other bills are what hold it there.",IF({fits}=Engine!$B$2,"Your share of pay is what holds it there.","The landlord\'s rule is what holds it there.")))', 13)
    tiles(s, 16, [("Rent that fits", f'=IF(COUNT(Engine!$B$2:$B$4)=0,"",{fits})', MONEY), ("By your share of pay", "=Engine!B2", MONEY),
                  ("By your other bills", "=Engine!B3", MONEY), ("By the landlord's rule", "=Engine!B4", MONEY)])
    sec(s, "B19", "Three ways to set the limit. The lowest one wins.")
    hbar(s, "B20", e, (1, 2, 4), [(3, 2, 4)], 21, 4.4, [BAR])
    s.merge_cells("B30:M32")
    put(s, "B30", "HUD calls housing affordable when rent and utilities take no more than 30% of pay before taxes. It is a policy line, not a promise that you can carry it. "
        "If your other bills are high, trust the second bar.", f(11, c=MID), al=Alignment(wrap_text=True, vertical="top"))

    # ---- Compare places
    wide = [3, 44] + [16.6] * 4
    s = sheet(wb, "Compare places", wide)
    title(s, "Compare places", "The listed rent is only part of it. Put the rest next to it.", 6)
    compare(s, 4, [
        ("Name or address", XS("Maple St", "Oak Ave", "Park Tower", None) if sample else [f"Place {i}" for i in range(1, 5)], None),
        "Each month",
        ("Rent", XS(1395, 1250, 1495, None), MONEY), ("Utilities the rent doesn't cover", XS(95, 165, 60, None), MONEY),
        ("Parking", XS(0, 75, 110, None), MONEY), ("Pet rent, trash and other fees", XS(25, 15, 85, None), MONEY),
        ("Renters insurance", XS(16, 16, 16, None), MONEY), ("Getting to work or school", XS(90, 210, 60, None), MONEY),
        "Once",
        ("Deposit you can get back", XS(1395, 1250, 500, None), MONEY), ("Application and move-in fees", XS(90, 50, 425, None), MONEY),
        ("Months of rent due up front", XS(1, 2, 1, None), "0.0"), ("Truck, hookups and first furniture", XS(450, 450, 450, None), MONEY),
        "The lease",
        ("Months on the lease", XS(12, 12, 13, None), "0"), ("Months free", XS(0, 0, 1, None), "0.0"),
    ], PLACES)
    if sample:
        s["F4"] = "Place 4"
    ok = lambda c: f"AND(N({c}$6)>0,N({c}$18)>0)"
    each, cash = (lambda c: f"SUM({c}$6:{c}$11)"), (lambda c: f"({c}$13+{c}$14+{c}$6*{c}$15+{c}$16)")
    lease = lambda c: f"({c}$6*({c}$18-{c}$19)+SUM({c}$7:{c}$11)*{c}$18+{c}$14+{c}$16)"
    when = lambda c, x: f'=IF({ok(c)},{x},"")'
    answers(s, 23, lambda c: f"={c}4", [
        ("Each month, everything in", lambda c: when(c, each(c)), MONEY, False),
        ("Cash you need to move in", lambda c: when(c, cash(c)), MONEY, True),
        ("Cost over the whole lease, deposit left out", lambda c: when(c, lease(c)), MONEY, False),
        ("What that comes to a month", lambda c: when(c, f"{lease(c)}/{c}$18"), MONEY, True),
    ], PLACES)
    banner(s, 21, f'=IF(COUNT($C$27:$F$27)=0,"Fill in at least one place to see what it really costs.",{best(PLACES, 27, 4)}&" costs the least over the lease, about "&{dollars("MIN($C$27:$F$27)")}'
           f'&" a month with everything in. "&{best(PLACES, 25, 4)}&" takes the least cash to move in, "&{dollars("MIN($C$25:$F$25)")}&".")', 6)
    e["E1"], e["F1"], e["G1"] = "Place", "Real cost a month", "Cash to move in"
    for i, c in enumerate(PLACES):
        e[f"E{2 + i}"], e[f"F{2 + i}"], e[f"G{2 + i}"] = f"='Compare places'!{c}4", f"=N('Compare places'!{c}27)", f"=N('Compare places'!{c}25)"
        e[f"F{2 + i}"].number_format = e[f"G{2 + i}"].number_format = HIDE_ZERO
    hbar(s, "B29", e, (5, 2, 5), [(6, 2, 5), (7, 2, 5)], 21, 7.2, [BAR, GOLD], titled=True)
    sec(s, "B45", "Ask before you sign")
    for i, t in enumerate(["What can go up during the lease, and how much notice do I get before the rent does?",
                           "What gets taken out of the deposit, and when does the rest come back?",
                           "Which fees are not in the listed rent? Ask for all of them in writing."]):
        put(s, f"B{46 + i}", "•  " + t)

    # ---- Rent or buy
    s = sheet(wb, "Rent or buy", W, GOLD)
    title(s, "Rent or buy", "What each one costs over the years you plan to stay.", 13)
    fields(s, 4, [
        ("Rent a month", X(2100), MONEY, "For a place you would be as happy in."),
        ("Renters insurance a month", X(18), MONEY, None),
        ("Rent and fees go up a year", X(0.03), PCT, "A guess. Also used for home insurance and HOA."),
        ("Home price", X(380000), MONEY, None),
        ("Down payment", X(0.1), PCT, "Share of the price."),
        ("Closing costs", X(0.03), PCT, "Share of the price."),
        ("Yearly rate", X(0.065), "0.00%", "Ask two or three lenders."),
        ("Years to pay", X(30), "0", "Most are 30 or 15."),
        ("Property tax a year", X(0.0115), "0.00%", "Share of the home's value."),
        ("Home insurance a year", X(2000), MONEY, None),
        ("HOA each month", X(0), MONEY, "Zero if none."),
        ("Mortgage insurance a year", X(0.006), "0.00%", "Share of the loan, until you owe 80% of the price."),
        ("Repairs and upkeep a year", X(0.01), "0.00%", "A guess. Share of the home's value."),
        ("Home value growth a year", X(0.03), PCT, "A guess. Try zero to be careful."),
        ("Cost to sell", X(0.07), PCT, "A guess. Agents, taxes and fixes, as a share of the price."),
        ("What your cash could earn", X(0.04), PCT, "A year, if you rent and keep the down payment."),
        ("Years you plan to stay", X(7), "0", "From 1 to 30."),
    ], vc="F")
    for a in ("F11", "F20"):
        dv(s, a, type="whole", operator="between", formula1="1", formula2="30", error="Type years, from 1 to 30.")
    k = {n: f"'Rent or buy'!$F${4 + i}" for i, n in enumerate(
        "rent rins up price down close rate years tax ins hoa pmi fix grow sell earn stay".split())}
    e["I1"] = "Loan"
    e["I2"] = f"={k['price']}*(1-{k['down']})"
    e["I3"] = f"=IF(N({k['years']})=0,0,IF(N({k['rate']})=0,I2/({k['years']}*12),-PMT({k['rate']}/12,{k['years']}*12,I2)))"
    e["I4"] = f"={k['price']}*({k['down']}+{k['close']})"
    for c, n in zip("KLMNOP", ("Year", "Owed", "Spent renting", "Spent owning", "Renting", "Buying")):
        e[f"{c}1"] = n
    e["K2"], e["L2"], e["M2"], e["N2"], e["O2"], e["P2"] = 0, "=I2", 0, 0, "Renting", "Buying"
    for y in range(1, YEARS + 1):
        r = 2 + y
        up = f"(1+{k['up']})^(K{r}-1)"
        e[f"K{r}"] = y
        e[f"L{r}"] = (f"=IF(K{r}>=N({k['years']}),0,MAX(0,IF(N({k['rate']})=0,$I$2*(1-K{r}/{k['years']}),-FV({k['rate']}/12,K{r}*12,-$I$3,$I$2))))")
        e[f"M{r}"] = f"=M{r - 1}+12*({k['rent']}+{k['rins']})*{up}"
        e[f"N{r}"] = (f"=N{r - 1}+IF(K{r}<=N({k['years']}),12*$I$3,0)+{k['price']}*(1+{k['grow']})^(K{r}-1)*({k['tax']}+{k['fix']})"
                      f"+({k['ins']}+12*{k['hoa']})*{up}+IF(L{r - 1}>0.8*{k['price']}+0.005,{k['pmi']}*L{r - 1},0)")
        e[f"O{r}"] = f"=M{r}-$I$4*((1+{k['earn']})^K{r}-1)"
        e[f"P{r}"] = f"=$I$4+N{r}-({k['price']}*(1+{k['grow']})^K{r}*(1-{k['sell']})-L{r})"
        e[f"Q{r}"] = f"=IF(P{r}<=O{r},K{r},\"\")"
        e[f"O{r}"].number_format = e[f"P{r}"].number_format = MONEY
    ok = "AND(N($F$4)>0,N($F$7)>0,N($F$11)>0,N($F$20)>0)"
    at = lambda c: f"INDEX(Engine!${c}$3:${c}$32,$F$20)"
    gap = f"({at('O')}-{at('P')})"
    first = "IF(COUNT(Engine!$Q$3:$Q$32)=0,0,MIN(Engine!$Q$3:$Q$32))"
    banner(s, 22, f'=IF({ok},"If you stay "&$F$20&IF($F$20=1," year, "," years, ")&IF({gap}>0,"buying","renting")&" costs about "&{dollars(f"ABS({gap})")}&" less. "'
           f'&IF({first}=0,"Buying never catches up within 30 years with these numbers.","Buying starts to cost less in year "&{first}&"."),"Fill in the yellow boxes to see which costs less.")', 13)
    tiles(s, 24, [("Renting costs", f'=IF({ok},{at("O")},"")', MONEY), ("Buying costs", f'=IF({ok},{at("P")},"")', MONEY),
                  ("Buying wins from year", f'=IF({ok},IF({first}=0,"Never",{first}),"")', "0"), ("Cash to get in", f'=IF({ok},Engine!$I$4,"")', MONEY)])
    sec(s, "B27", "What each one has cost you, year by year")
    lines(s, "B28", e, (11, 3, 32), [(15, 3, 32), (16, 3, 32)], 21, 7.5, [GOLD, GREEN], 5)
    s.merge_cells("B43:M47")
    put(s, "B43", "Buying counts everything you pay in, minus what you would walk away with if you sold that year. Renting counts everything you pay, minus what the down payment "
        "and closing cash would have earned. It leaves out income taxes, and it doesn't count interest on any gap between the two monthly costs. Home values can fall. "
        "Change the guesses and see whether the answer changes with them.", f(11, c=MID), al=Alignment(wrap_text=True, vertical="top"))

    # ---- Compare cars
    s = sheet(wb, "Compare cars", [3, 44] + [22.1] * 3)
    title(s, "Compare cars", "The payment is only part of it. See what each one costs to own.", 5)
    compare(s, 4, [
        ("Car", XS("Used sedan", "New sedan", "New electric") if sample else [f"Car {i}" for i in range(1, 4)], None),
        "To buy it",
        ("Price", XS(16500, 27500, 33000), MONEY), ("Sales tax, title and fees", XS(1600, 2600, 3100), MONEY),
        ("Down payment and trade-in", XS(3000, 3000, 3000), MONEY), ("Yearly rate on the loan", XS(0.089, 0.062, 0.057), "0.00%"),
        ("Years to pay", XS(3, 6, 7), "0.0"),
        "To run it",
        ("Insurance a month", XS(135, 180, 195), MONEY), ("Miles you drive a month", XS(950, 950, 950), "#,##0"),
        ("Miles per gallon", XS(29, 34, None), "0.0"), ("Price of a gallon of gas", XS(3.9, 3.9, None), CENTS),
        ("Charging a month, if it plugs in", XS(None, None, 48), MONEY), ("Repairs, tires and oil a month", XS(95, 45, 35), MONEY),
        ("Registration a year", XS(190, 320, 450), MONEY), ("Parking and tolls a month", XS(0, 0, 0), MONEY),
        "Later",
        ("Years you plan to keep it", XS(6, 6, 6), "0.0"), ("What you could sell it for then", XS(6500, 13000, 13500), MONEY),
    ], CARS)
    loan = lambda c: f"MAX(0,{c}$6+{c}$7-{c}$8)"
    n, keep = (lambda c: f"ROUND({c}$10*12,0)"), (lambda c: f"ROUND({c}$21*12,0)")
    ok = lambda c: f"AND(N({c}$6)>0,{keep(c)}>0,OR({loan(c)}=0,{n(c)}>0))"
    when = lambda c, x: f'=IF({ok(c)},{x},"")'
    pay = lambda c: f"IF({loan(c)}=0,0,IF(N({c}$9)=0,{loan(c)}/{n(c)},-PMT({c}$9/12,{n(c)},{loan(c)})))"
    fuel = lambda c: f"IF(N({c}$14)>0,{c}$13/{c}$14*{c}$15,0)+{c}$16"
    run = lambda c: f"({c}$12+{c}28+{c}$17+{c}$18/12+{c}$19)"
    owed = lambda c: (f"IF(OR({loan(c)}=0,{keep(c)}>={n(c)}),0,IF(N({c}$9)=0,{loan(c)}*(1-{keep(c)}/{n(c)}),"
                      f"-FV({c}$9/12,{keep(c)},-{c}27,{loan(c)})))")
    answers(s, 26, lambda c: f"={c}4", [
        ("Loan payment a month", lambda c: when(c, pay(c)), MONEY, False),
        ("Gas or charging a month", lambda c: when(c, fuel(c)), MONEY, False),
        ("Each month while the loan runs, all in", lambda c: when(c, f"{c}27+{run(c)}"), MONEY, True),
        ("Interest over the whole loan", lambda c: when(c, f"IF({loan(c)}=0,0,{c}27*{n(c)}-{loan(c)})"), MONEY, False),
        ("Still owed on the day you sell", lambda c: when(c, owed(c)), MONEY, False),
        ("Whole cost of owning it", lambda c: when(c, f"MIN({c}$8,{c}$6+{c}$7)+{c}27*MIN({n(c)},{keep(c)})+{c}31+{run(c)}*{keep(c)}-{c}$22"), MONEY, False),
        ("What that comes to a month", lambda c: when(c, f"{c}32/{keep(c)}"), MONEY, True),
        ("What that comes to a mile", lambda c: f'=IF(AND({ok(c)},N({c}$13)>0),{c}33/{c}$13,"")', CENTS, False),
    ], CARS)
    low, cheap = best(CARS, 27, 4), best(CARS, 33, 4)
    banner(s, 24, f'=IF(COUNT($C$33:$E$33)=0,"Fill in at least one car to see what it costs to own.",{cheap}&" costs the least to own, about "&{dollars("MIN($C$33:$E$33)")}&" a month with everything in."'
           f'&IF(OR(COUNT($C$33:$E$33)=1,{low}={cheap}),""," "&{low}&" has the lowest payment, but costs "&{dollars("INDEX($C$33:$E$33,MATCH(MIN($C$27:$E$27),$C$27:$E$27,0))-MIN($C$33:$E$33)")}&" a month more to own."))', 5)
    e["S1"], e["T1"], e["U1"] = "Car", "Loan payment", "Real cost a month"
    for i, c in enumerate(CARS):
        e[f"S{2 + i}"], e[f"T{2 + i}"], e[f"U{2 + i}"] = f"='Compare cars'!{c}4", f"=N('Compare cars'!{c}27)", f"=N('Compare cars'!{c}33)"
        e[f"T{2 + i}"].number_format = e[f"U{2 + i}"].number_format = HIDE_ZERO
    hbar(s, "B36", e, (19, 2, 4), [(20, 2, 4), (21, 2, 4)], 21, 6.4, [PALE, BAR], titled=True)
    s.merge_cells("B50:E52")
    put(s, "B50", "The real cost a month spreads out everything you pay, minus what the car sells for, over the years you keep it. If you still owe more than it sells for, "
        "you pay the difference to get out. Get the insurance quote before you buy, not after.", f(11, c=MID), al=Alignment(wrap_text=True, vertical="top"))

    # ---- Report
    report(wb, (("Rent that fits", "B14"), ("Compare places", "B21"), ("Rent or buy", "B22"), ("Compare cars", "B24")),
           ["These are estimates from the numbers you typed. Change one and every page updates.",
            "Look at the whole cost, not just the monthly number someone quotes you. A longer loan shrinks the payment and raises what the car costs.",
            "Get every fee in writing before you hand over a deposit."])
    for name in ("Rent that fits", "Compare places", "Rent or buy", "Compare cars"):
        print_pages(wb[name], [], 61 if name == "Compare cars" else 68)
    finish(wb, ["Start here", "Report", "Rent that fits", "Compare places", "Rent or buy", "Compare cars", "Engine"],
           ["Engine"], "Report" if sample else "Start here", out)

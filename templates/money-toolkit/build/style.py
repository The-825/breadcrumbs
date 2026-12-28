"""Shared look and helpers for the money toolkit workbooks.

Assumes openpyxl. Only the people who rebuild the workbooks need it; opening a
finished workbook needs nothing but a spreadsheet app.
"""
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.chart.text import RichText
from openpyxl.drawing.line import LineProperties
from openpyxl.drawing.text import CharacterProperties, Paragraph, ParagraphProperties
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.pagebreak import Break

GREEN, DEEP, GOLD, MID, INK, RED = "157347", "1B4332", "B5832A", "6B6B6B", "222222", "B3261E"
BAR, PALE = "5FA67F", "DDE5DF"
PAPER, INPUT, LINE, SOFT, PINK = "FAF7EF", "FFF6D6", "D9D9D0", "EAF1EC", "F9DEDC"
HIDE_ZERO = "$#,##0;-$#,##0;"  # for chart tables, so an empty column has no label
MONEY, CENTS, DATE, PCT = "$#,##0;-$#,##0;$0", "$#,##0.00", "mmm d, yyyy", "0.0%"
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]
SAMPLE_NOTE = ("This copy is filled in with made-up numbers so you can see how it works. "
               "It is not based on a real person.")
COMMON_NOTES = [
    "Don't type account numbers, passwords or Social Security numbers in here. It never needs them.",
    "Your numbers stay in your own copy of this file. Nothing is sent anywhere.",
    "This is a planning tool, not financial, tax or legal advice.",
    "Free and open source from The 825 (MIT license). How this was built, and the prompts to make your own with AI: github.com/The-825/breadcrumbs/tree/main/templates/money-toolkit",
]
thin = Side(style="thin", color=LINE)
BOX = Border(bottom=thin, top=thin, left=thin, right=thin)


def f(sz=12, b=False, c=INK, i=False):
    return Font(name="Arial", size=sz, bold=b, color=c, italic=i)


def fill(c):
    return PatternFill("solid", fgColor=c)


def new_book():
    wb = Workbook()
    wb.remove(wb.active)
    wb.properties.creator = wb.properties.lastModifiedBy = "The 825"
    return wb


def sheet(wb, name, widths, tab=GREEN):
    ws = wb.create_sheet(name)
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = tab
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[L(i)].width = w
    ws.page_setup.orientation = "portrait"
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    return ws


def put(ws, a, v, font=None, fl=None, nf=None, al=None, bd=False):
    c = ws[a]
    c.value = v
    c.font = font or f()
    if fl:
        c.fill = fill(fl)
    if nf:
        c.number_format = nf
    boxed = bool(nf) or bd
    c.alignment = al or Alignment(vertical="center", horizontal="right" if nf else "left", indent=1 if boxed else 0)
    if bd:
        c.border = BOX
    return c


def inp(ws, a, v=None, nf=None):
    return put(ws, a, v, f(), INPUT, nf, bd=True)


def title(ws, text, sub, last):
    for r in (1, 2):
        for c in range(1, last + 1):
            ws.cell(r, c).fill = fill(DEEP)
    put(ws, "B1", text, f(20, True, "FFFFFF"), DEEP)
    put(ws, "B2", sub, f(12, c="FFFFFF"), DEEP)
    ws.row_dimensions[1].height = 36
    ws.row_dimensions[2].height = 24


def head(ws, r, c0, names, right=()):
    for i, n in enumerate(names):
        put(ws, f"{L(c0 + i)}{r}", n, f(12, True, "FFFFFF"), GREEN,
            al=Alignment(vertical="center", wrap_text=True, horizontal="right" if n in right else "left", indent=1))
    ws.row_dimensions[r].height = 26


def sec(ws, a, v):
    put(ws, a, v, f(15, True, GREEN))
    ws.row_dimensions[ws[a].row].height = 24


def small(ws, a, v):
    put(ws, a, v, f(11, c=MID))


def banner(ws, r, formula, last, height=48, first="B"):
    """The one plain sentence that answers the page's question."""
    ws.merge_cells(f"{first}{r}:{L(last)}{r}")
    for x in range(ws[f"{first}{r}"].column, last + 1):
        ws.cell(r, x).fill = fill(PAPER)
    put(ws, f"{first}{r}", formula, f(14, True, DEEP), PAPER,
        al=Alignment(wrap_text=True, vertical="center", horizontal="left", indent=1))
    ws[f"{first}{r}"].border = Border(left=Side(style="thick", color=GOLD))
    ws.row_dimensions[r].height = height


def tiles(ws, r, items, c0=2, span=3):
    for i, (label, formula, nf) in enumerate(items):
        c = c0 + span * i
        for q in (r, r + 1):
            ws.merge_cells(start_row=q, end_row=q, start_column=c, end_column=c + span - 1)
            for x in range(c, c + span):
                ws.cell(q, x).fill = fill(SOFT)
        put(ws, f"{L(c)}{r}", label, f(12, c=MID), SOFT, al=Alignment(horizontal="center", vertical="bottom"))
        put(ws, f"{L(c)}{r + 1}", formula, f(20, True, DEEP), SOFT, nf, Alignment(horizontal="center", vertical="center"))
    ws.row_dimensions[r].height = 26
    ws.row_dimensions[r + 1].height = 38


def dv(ws, rng, **k):
    v = DataValidation(allow_blank=True, showErrorMessage=True, **k)
    ws.add_data_validation(v)
    v.add(rng)


def dv_list(ws, rng, source):
    dv(ws, rng, type="list", formula1=source, error="Pick one from the list.")


def dv_num(ws, rng, low=0, high=100_000_000, error="Type an amount, like 45."):
    dv(ws, rng, type="decimal", operator="between", formula1=str(low), formula2=str(high), error=error)


def dv_rate(ws, rng):
    dv(ws, rng, type="decimal", operator="between", formula1="0", formula2="1", error="Type a rate with the percent sign, like 6.5%.")


def dv_date(ws, rng):
    dv(ws, rng, type="date", operator="greaterThan", formula1="36526", error="Type a date, like 1/15/2027.")


def start_here(wb, name, sub, steps, notes):
    s = sheet(wb, "Start here", [3, 6, 88])
    title(s, name, sub, 3)
    sec(s, "B4", "How to use it")
    r = 5
    top = Alignment(wrap_text=True, vertical="top")
    mark = Alignment(vertical="top", horizontal="center")

    def row(sign, t):
        nonlocal r
        put(s, f"B{r}", sign, f(14, True, GOLD), al=mark)
        put(s, f"C{r}", t, al=top)
        s.row_dimensions[r].height = 6 + 16 * (1 + len(t) // 88)
        r += 1

    for i, t in enumerate(steps, 1):
        row(i, t)
    r += 1
    sec(s, f"B{r}", "Good to know")
    r += 1
    for t in notes:
        row("•", t)
    return s


def txt(sz=1100, c=MID, b=False):
    props = CharacterProperties(sz=sz, solidFill=c, b=b)
    return RichText(p=[Paragraph(pPr=ParagraphProperties(defRPr=props), endParaRPr=CharacterProperties(sz=sz))])


def base(ch, w, h, legend, nf="$#,##0"):
    ch.width, ch.height, ch.roundedCorners, ch.style = w, h, False, 2
    ch.graphical_properties = GraphicalProperties(noFill=True, ln=LineProperties(noFill=True))
    if legend:
        ch.legend.position, ch.legend.overlay, ch.legend.txPr = "t", False, txt()
    else:
        ch.legend = None
    for ax in (ch.x_axis, ch.y_axis):
        ax.delete, ax.txPr, ax.majorTickMark = False, txt(), "none"
        ax.graphicalProperties = GraphicalProperties(ln=LineProperties(solidFill=LINE))
    ch.y_axis.majorGridlines.spPr = GraphicalProperties(ln=LineProperties(solidFill="E8E8E2", w=6350))
    ch.y_axis.graphicalProperties.line.noFill = True
    ch.y_axis.graphicalProperties.line.solidFill = None
    ch.y_axis.number_format = nf
    ch.y_axis.numFmt.sourceLinked = False


def bars(ch, cols, gap=60):
    ch.gapWidth = gap
    for se, c in zip(ch.series, cols):
        se.graphicalProperties = GraphicalProperties(solidFill=c)
        se.graphicalProperties.line.noFill = True
        se.invertIfNegative = False


def lab(se, nf="$#,##0;-$#,##0;"):
    d = se.dLbls = DataLabelList()
    d.showVal = True
    d.showSerName = d.showCatName = d.showLegendKey = d.showPercent = False
    d.numFmt, d.position, d.txPr = nf, "outEnd", txt(1100, INK)


def hbar(ws, anchor, src, cats, vals, w, h, colors, nf="$#,##0;-$#,##0;", titled=False, gap=50):
    """Horizontal bars, one or more series. cats and vals are (col, first_row, last_row)."""
    c = BarChart()
    c.type = "bar"
    for col, a, b in vals:
        c.add_data(Reference(src, min_col=col, min_row=a - (1 if titled else 0), max_row=b), titles_from_data=titled)
    c.set_categories(Reference(src, min_col=cats[0], min_row=cats[1], max_row=cats[2]))
    base(c, w, h, titled and len(vals) > 1)
    bars(c, colors, gap)
    c.x_axis.scaling.orientation = "maxMin"
    c.y_axis.delete, c.y_axis.majorGridlines = True, None
    for se in c.series:
        lab(se, nf)
    ws.add_chart(c, anchor)
    return c


def lines(ws, anchor, src, cats, vals, w, h, colors, skip=4, nf="$#,##0"):
    """Lines with the series name in the row above the first value."""
    c = LineChart()
    for col, a, b in vals:
        c.add_data(Reference(src, min_col=col, min_row=a - 1, max_row=b), titles_from_data=True)
    c.set_categories(Reference(src, min_col=cats[0], min_row=cats[1], max_row=cats[2]))
    base(c, w, h, len(vals) > 1, nf)
    for i, (se, col) in enumerate(zip(c.series, colors)):
        se.smooth, se.marker.symbol = False, "none"
        se.graphicalProperties = GraphicalProperties(
            ln=LineProperties(solidFill=col, w=28575 if i == 0 else 22225, prstDash=None if i == 0 else "dash"))
    c.x_axis.tickLblPos, c.x_axis.tickLblSkip = "low", skip
    ws.add_chart(c, anchor)
    return c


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
        elif nf:
            dv_num(s, a)


def compare(s, r, rows, cols):
    """Yellow boxes side by side: (label, [one value per column], format), or a plain string for a section title."""
    for i, row in enumerate(rows):
        q = r + i
        s.row_dimensions[q].height = 21
        if isinstance(row, str):
            sec(s, f"B{q}", row)
            continue
        label, values, nf = row
        put(s, f"B{q}", label)
        for c, v in zip(cols, values):
            inp(s, f"{c}{q}", v, nf)
        rng = f"{cols[0]}{q}:{cols[-1]}{q}"
        if nf in (PCT, "0.00%"):
            dv_rate(s, rng)
        elif nf:
            dv_num(s, rng)


def answers(s, r, names, rows, cols):
    """A results table: names across the top, one worked-out row per (label, {col: formula}, format, bold)."""
    head(s, r, 2, [""] + ["x"] * len(cols), {"x"})
    s.row_dimensions[r].height = 36  # room for a name on two lines
    for c in cols:
        s[f"{c}{r}"] = names(c)
    for i, (label, formula, nf, bold) in enumerate(rows):
        q = r + 1 + i
        s.row_dimensions[q].height = 21
        tint = SOFT if bold else None
        put(s, f"B{q}", label, f(12, bold), tint, bd=True)
        for c in cols:
            put(s, f"{c}{q}", formula(c), f(12, bold), tint, nf, Alignment(vertical="center", horizontal="right", indent=1), bd=True)


def report(wb, items, notes):
    s = sheet(wb, "Report", [3, 26, 82])
    title(s, "Report", "Every answer on one page. Print it, or save it as a PDF.", 3)
    r = 4
    for tab, cell in items:
        put(s, f"B{r}", tab, f(13, True, GREEN), al=Alignment(vertical="center", horizontal="left", indent=1), bd=True)
        put(s, f"C{r}", f"='{tab}'!{cell}", f(12), al=Alignment(wrap_text=True, vertical="center", horizontal="left", indent=1), bd=True)
        s.row_dimensions[r].height = 58
        r += 1
    sec(s, f"B{r + 1}", "Before you decide")
    for i, t in enumerate(notes):
        put(s, f"B{r + 2 + i}", "•", f(14, True, GOLD), al=Alignment(horizontal="right", vertical="top"))
        put(s, f"C{r + 2 + i}", t, al=Alignment(wrap_text=True, vertical="top"))
        s.row_dimensions[r + 2 + i].height = 34


def print_pages(ws, before, scale=78):
    """Print at a fixed size with a new page before each row given. Fit-to-page would ignore the breaks."""
    ws.sheet_properties.pageSetUpPr.fitToPage = False
    ws.page_setup.scale = scale
    ws.page_margins.left = ws.page_margins.right = 0.5
    for r in before:
        ws.row_breaks.append(Break(id=r - 1))


def finish(wb, order, hidden, active, out):
    wb._sheets = [wb[n] for n in order]
    for n in hidden:
        wb[n].sheet_state = "hidden"
    wb.active = order.index(active)
    for ws in wb:
        ws.sheet_view.tabSelected = ws.title == active
    wb.save(out)

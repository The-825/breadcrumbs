#!/usr/bin/env python3
"""Rebuild every workbook in ../workbooks, then check them.

Assumes openpyxl and LibreOffice (soffice). Only maintainers need this: the
finished workbooks open in Excel, Google Sheets, LibreOffice or Numbers.

    python3 templates/money-toolkit/build/build_all.py
"""
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]

import check_workbooks  # noqa: E402
import college_compare  # noqa: E402
import household_plan  # noqa: E402
import loan_home  # noqa: E402
import monthly_budget as mb  # noqa: E402
import rent_car  # noqa: E402
import savings_retirement  # noqa: E402

OUT = HERE.parent / "workbooks"
BUILDS = {
    "household-money-plan": household_plan.build,
    "monthly-budget": lambda sample, out: mb.build(mb.HOUSEHOLD, sample, out),
    "renter-budget": lambda sample, out: mb.build(mb.RENTER, sample, out),
    "first-job-budget": lambda sample, out: mb.build(mb.FIRST_JOB, sample, out),
    "my-first-budget": lambda sample, out: mb.build(mb.TEEN, sample, out),
    "loan-and-home-calculators": loan_home.build,
    "renting-and-car-calculators": rent_car.build,
    "college-comparison": college_compare.build,
    "savings-and-retirement-calculators": savings_retirement.build,
}
CELL = re.compile(r'<c r="([A-Z]+\d+)"([^>]*)><f>(.*?)</f><v\s*/?>(?:[^<]*</v>)?</c>', re.S)


def recalc(path):
    """Store calculated values in the file, so previews and the checker see numbers.

    openpyxl writes formulas with no results. LibreOffice works them out on a copy,
    and only the results are copied back, which keeps the charts as they were built.
    """
    path = Path(path)
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["soffice", f"-env:UserInstallation=file://{tmp}/profile", "--headless", "--convert-to",
                        "xlsx:Calc MS Excel 2007 XML", "--outdir", f"{tmp}/out", str(path)],
                       check=True, capture_output=True, timeout=300)
        values = check_workbooks.Book(Path(tmp, "out", path.name))
        done = Path(tmp, "done.xlsx")
        names = check_workbooks.sheet_parts(path)
        with zipfile.ZipFile(path) as src, zipfile.ZipFile(done, "w", zipfile.ZIP_DEFLATED) as dst:
            for item in src.infolist():
                data = src.read(item)
                if item.filename in names:
                    sheet, count = names[item.filename], 0

                    def fix(m):
                        nonlocal count
                        count += 1
                        v = values.get(sheet, m[1])
                        attrs = re.sub(r'\s+t="[^"]*"', "", m[2])
                        if isinstance(v, str):
                            kind = "e" if v.startswith("#") else "str"
                            v = v.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                            return f'<c r="{m[1]}"{attrs} t="{kind}"><f>{m[3]}</f><v>{v}</v></c>'
                        return f'<c r="{m[1]}"{attrs}><f>{m[3]}</f><v>{"" if v is None else repr(v)}</v></c>'

                    text = data.decode("utf-8")
                    data = CELL.sub(fix, text).encode("utf-8")
                    if count != text.count("<f>"):
                        raise RuntimeError(f"{path.name} {sheet}: filled {count} of {text.count('<f>')} formulas")
                dst.writestr(item, data)
        shutil.copyfile(done, path)


def main():
    OUT.mkdir(exist_ok=True)
    made = []
    for name, build in BUILDS.items():
        for sample, suffix in ((False, ""), (True, "-example")):
            made.append(OUT / f"{name}{suffix}.xlsx")
            build(sample, made[-1])
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(recalc, made))
    return check_workbooks.main()


if __name__ == "__main__":
    sys.exit(main())

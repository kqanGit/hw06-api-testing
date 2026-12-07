"""Build testcases/HW06_TestCases.xlsx from apis/*/test-cases.csv.

One sheet per API (all columns) + a Summary sheet computed from the CSVs.
Usage: python testcases/build_excel.py
"""
import csv
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "testcases" / "HW06_TestCases.xlsx"
APIS = [
    ("API1", "GET /api/products", ROOT / "apis" / "API1-GET-products" / "test-cases.csv"),
    ("API2", "POST /api/cart", ROOT / "apis" / "API2-POST-cart" / "test-cases.csv"),
    ("API3", "DELETE /api/admin/users/:id", ROOT / "apis" / "API3-DELETE-admin-users" / "test-cases.csv"),
]
HEAD_FILL = PatternFill("solid", fgColor="1F4E78")
HEAD_FONT = Font(bold=True, color="FFFFFF")
STATUS_FILL = {
    "pass": PatternFill("solid", fgColor="C6EFCE"),
    "fail": PatternFill("solid", fgColor="FFC7CE"),
    "blocked": PatternFill("solid", fgColor="FFEB9C"),
}


def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames or [], [r for r in reader if (r.get("ID") or "").strip()]


def norm(value):
    # "Fail (proposed)" -> "fail"
    return (value or "").strip().split(" ")[0].lower()


def write_sheet(ws, header, rows):
    ws.append(header)
    for cell in ws[1]:
        cell.fill, cell.font = HEAD_FILL, HEAD_FONT
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    for r in rows:
        ws.append([r.get(h, "") for h in header])
    if "Status" in header:
        col = header.index("Status") + 1
        for row in ws.iter_rows(min_row=2, min_col=col, max_col=col):
            fill = STATUS_FILL.get(norm(row[0].value))
            if fill:
                row[0].fill = fill
    for i, h in enumerate(header, start=1):
        width = 45 if h in ("Title", "Body", "Expected_Result", "Audit_Reason", "Correction", "Actual") else 16
        ws.column_dimensions[get_column_letter(i)].width = width
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions


def summarize(rows):
    ai = [r for r in rows if norm(r.get("Source")) == "ai"]
    fixes = [r for r in rows if norm(r.get("Source")) == "audit-fix"]
    human = [r for r in rows if norm(r.get("Source")) == "human"]
    # Rows replaced by split rows or excluded as INVALID are not part of the executable set
    executable = [r for r in rows if norm(r.get("Status")) not in ("replaced", "excluded")]
    status = [norm(r.get("Status")) for r in executable]
    label = [(r.get("Audit_Label") or "").strip().upper() for r in ai]
    bugs = set()
    for r in rows:
        for b in (r.get("Bug_ID") or "").replace(";", ",").split(","):
            if b.strip():
                bugs.add(b.strip())
    passed, failed = status.count("pass"), status.count("fail")
    return [
        len(ai),
        label.count("VALID"),
        label.count("INVALID"),
        label.count("INCOMPLETE"),
        len(fixes),
        len(human),
        len(executable),
        passed + failed,
        passed,
        failed,
        len(executable) - passed - failed,
        len(bugs),
    ]


def main():
    wb = Workbook()
    summary = wb.active
    summary.title = "Summary"
    sum_header = ["API", "Endpoint", "Generated (AI)", "VALID", "INVALID", "INCOMPLETE",
                  "Audit-fix rows", "Added (human)", "Executable", "Executed", "Passed", "Failed",
                  "Not executed / Blocked", "Bugs"]
    totals = [0] * 12
    sum_rows = []
    for code, endpoint, path in APIS:
        if not path.exists():
            print(f"missing {path}", file=sys.stderr)
            continue
        header, rows = read_rows(path)
        write_sheet(wb.create_sheet(code), header, rows)
        s = summarize(rows)
        totals = [a + b for a, b in zip(totals, s)]
        sum_rows.append({h: v for h, v in zip(sum_header, [code, endpoint, *s])})
    sum_rows.append({h: v for h, v in zip(sum_header, ["Total", "", *totals])})
    write_sheet(summary, sum_header, sum_rows)
    summary.column_dimensions["B"].width = 30
    for cell in summary[summary.max_row]:
        cell.font = Font(bold=True)
    wb.save(OUT)
    print(f"wrote {OUT}")
    for r in sum_rows:
        print(r)


if __name__ == "__main__":
    main()

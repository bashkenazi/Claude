#!/usr/bin/env python3
"""Compact map of a supply/demand Excel model.

Usage:
  python extract_workbook.py <model.xlsx> [--out map.md] [--sheet NAME ...] [--rows 400] [--cols 80]

Why: the models are 1-6 MB with dozens of tabs, monthly stock-price dumps and
disclaimers. Reading them cell by cell wastes tokens. This prints, per sheet,
only rows that carry a text label plus numbers, aligned to the sheet's period
header (years like 2024 / 2026E / 1Q26), so the drivers are easy to spot.

Output per sheet:
  ## <sheet>  (rows x cols)  periods: 2019 .. 2030E
  r12 | Total ABF Substrate demand (M mm2) | 2024=13.1e6 | 2025=... | yoy 26E=+18%
Values are cached results (data_only=True); formulas are not evaluated here.
"""
import argparse, re, sys
import openpyxl

PERIOD = re.compile(r"^(?:(?:19|20)\d{2}[EFA]?|[1-4]Q\d{2}[EFA]?|\d{1}H\d{2}[EF]?|CY\d{2}[EF]?|FY\d{2}[EF]?)$", re.I)
SKIP_SHEETS = re.compile(r"disclaim|disclosure|stock price|cover", re.I)


def fmt(v):
    if isinstance(v, float):
        a = abs(v)
        if a == 0:
            return "0"
        if a < 1:
            return f"{v:.3g}"
        if a < 1000:
            return f"{v:.4g}"
        return f"{v:,.0f}"
    return str(v)


def norm_period(v):
    if isinstance(v, (int, float)) and 1990 <= v <= 2040 and float(v).is_integer():
        return str(int(v))
    if isinstance(v, str):
        s = v.strip().replace("'", "")
        if PERIOD.match(s):
            return s.upper()
    if hasattr(v, "year") and hasattr(v, "month"):
        return f"{v.year}-{v.month:02d}"
    return None


def find_header(rows):
    """Return (row_idx, {col: period}) of the row with the most period labels."""
    best = (None, {})
    for i, row in enumerate(rows[:80]):
        cols = {}
        for j, v in enumerate(row):
            p = norm_period(v)
            if p:
                cols[j] = p
        if len(cols) > len(best[1]):
            best = (i, cols)
    return best


def label_of(row, first_num_col):
    parts = [str(v).strip() for v in row[:max(first_num_col, 1)] if isinstance(v, str) and v.strip()]
    return " / ".join(parts)[:90]


def dump_sheet(ws, max_rows, max_cols, out):
    rows = [list(r) for r in ws.iter_rows(max_row=max_rows, max_col=max_cols, values_only=True)]
    hdr_i, hdr = find_header(rows)
    periods = list(hdr.values())
    span = f"{periods[0]} .. {periods[-1]}" if periods else "none found"
    out.append(f"\n## {ws.title}  ({ws.max_row}x{ws.max_column})  periods: {span}  header row r{(hdr_i or 0)+1}")
    current_hdr = hdr
    for i, row in enumerate(rows):
        # sub-tables often restate their own header row; switch to it
        local = {j: norm_period(v) for j, v in enumerate(row) if norm_period(v)}
        if len(local) >= 4:
            current_hdr = local
            lbl = label_of(row, min(local))
            if lbl:
                out.append(f"### r{i+1} {lbl}")
            continue
        nums = [(j, v) for j, v in enumerate(row) if isinstance(v, (int, float)) and not isinstance(v, bool)]
        if not nums:
            t = label_of(row, len(row))
            if t and len(t) > 2:
                out.append(f"   r{i+1} § {t}")
            continue
        first = nums[0][0]
        lbl = label_of(row, first) or "(no label)"
        cells = []
        for j, v in nums:
            p = current_hdr.get(j)
            if p:
                cells.append(f"{p}={fmt(v)}")
        if not cells:
            cells = [fmt(v) for _, v in nums[:12]]
        if len(cells) > 24:  # long monthly series: keep head and tail
            cells = cells[:4] + ["…"] + cells[-14:]
        out.append(f"r{i+1} | {lbl} | " + " | ".join(cells))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--out")
    ap.add_argument("--sheet", nargs="*")
    ap.add_argument("--rows", type=int, default=400)
    ap.add_argument("--cols", type=int, default=80)
    ap.add_argument("--list", action="store_true", help="only list sheets")
    a = ap.parse_args()
    wb = openpyxl.load_workbook(a.path, read_only=True, data_only=True)
    out = [f"# {a.path}"]
    for ws in wb.worksheets:
        dims = f"{ws.max_row}x{ws.max_column}"
        if a.list:
            out.append(f"- {ws.title} ({dims}){'  [skip]' if SKIP_SHEETS.search(ws.title) else ''}")
            continue
        if a.sheet and ws.title not in a.sheet:
            continue
        if not a.sheet and SKIP_SHEETS.search(ws.title):
            out.append(f"\n## {ws.title}  [skipped: boilerplate/price dump]")
            continue
        dump_sheet(ws, a.rows, a.cols, out)
    text = "\n".join(out)
    if a.out:
        open(a.out, "w").write(text)
        print(f"wrote {a.out} ({len(text):,} chars, ~{len(text)//3:,} tokens est.)")
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Parse the Potential Universe 'Template (2)' sheet into clean per-ticker rows.

Accepts one or more Microsoft 365 read_resource outputs (raw text or the JSON list that
wraps it), in either form:
  * the values CSV export of Template (2)   (preferred; pages cleanly, pass every page)
  * the .xlsx read of the Template (2) sheet (tab-separated; truncates after ~45 rows)
Columns are located from the header rows (Bloomberg field + period override + label),
so added or moved columns are picked up without code changes.

Units in the output: every *_PCT_CHG field and every perf_* field is in PERCENT POINTS
(1.78 = +1.78%). Multiples are raw. Error cells (#N/A, #NAME?, ...) become null and are
counted in error_share_by_column.

Usage: python parse_workbook.py <page1> [<page2> ...] --out wb.json
"""
import csv, io, json, re, sys

PERF_LABELS = {"YTD": "perf_ytd", "7D": "perf_7d", "30D": "perf_30d", "90D": "perf_90d",
               "week high": "pct_of_52wk_high"}
TEXT_FIELDS = {"SHORT_NAME", "GICS_SUB_INDUSTRY_NAME", "CRNCY"}
ERR = re.compile(r"^(#N/A.*|#NAME\?|#VALUE!|#REF!|#DIV/0!|#NUM!|NA|N\.A\.)$")


def load_text(path):
    raw = open(path, encoding="utf-8-sig").read()
    try:
        obj = json.loads(raw)
        if isinstance(obj, list):
            return "\n".join(x.get("text", "") for x in obj if isinstance(x, dict))
        if isinstance(obj, dict):
            return obj.get("text", raw)
    except json.JSONDecodeError:
        pass
    return raw


def to_rows(text):
    if "## Sheet: Template (2)" in text:                        # xlsx read
        body = text.split("## Sheet: Template (2)", 1)[1].split("\nFormulas", 1)[0]
        return [l.split("\t") for l in body.split("\n")[1:]], "xlsx"
    if "## Sheet:" in text:
        sys.exit("This read is a different sheet; read the sheet named 'Template (2)'.")
    text = re.sub(r"\n\[page \d+[^\]]*\]\s*$", "", text.strip())  # connector footer
    return list(csv.reader(io.StringIO(text.lstrip("\ufeff")))), "csv"


def num(s):
    s = s.strip().replace(",", "")
    if not s:
        return None, False
    if ERR.match(s):
        return None, True
    neg = s.startswith("(") and s.endswith(")")
    s = s.strip("()").strip()
    if s.startswith("-"):
        neg, s = True, s[1:]
    pct = s.endswith("%")
    s = s.rstrip("%")
    try:
        v = float(s)
    except ValueError:
        return None, False
    return (-v if neg else v), pct


def header_map(rows):
    fi = next(i for i, r in enumerate(rows) if any(c.strip() == "SHORT_NAME" for c in r))
    period_row, field_row = rows[fi - 1], rows[fi]
    label_row = next(r for r in rows[fi + 1: fi + 6] if any(c.strip() == "Ticker" for c in r))
    cols = {}
    for c in range(max(len(field_row), len(label_row))):
        f = field_row[c].strip() if c < len(field_row) else ""
        p = period_row[c].strip() if c < len(period_row) else ""
        lab = label_row[c].strip() if c < len(label_row) else ""
        if lab in PERF_LABELS:
            key = PERF_LABELS[lab]
        elif lab == "Ticker":
            key = "bbg_ticker"
        elif f and re.match(r"^[A-Z][A-Z0-9_ ]*$", f):
            key = f.replace(" ", "_") + (f"@{p}" if p else "")
        else:
            continue
        cols.setdefault(key, c)        # first occurrence wins (sheet repeats the revision block)
    return cols


def main(paths, dst):
    cols, recs, errs, kind = None, [], {}, None
    for path in paths:
        rows, kind = to_rows(load_text(path))
        if cols is None:
            cols = header_map(rows)
        tcol = cols["bbg_ticker"]
        for r in rows:
            tk = r[tcol].strip() if len(r) > tcol else ""
            if not tk.endswith("Equity"):
                continue
            rec = {"bbg_ticker": re.sub(r"\s+", " ", tk)}
            for k, c in cols.items():
                if k == "bbg_ticker":
                    continue
                cell = r[c].strip() if c < len(r) else ""
                if k in TEXT_FIELDS:
                    rec[k] = cell
                    continue
                v, flag = num(cell)
                if flag is True and v is None:       # error cell
                    errs[k] = errs.get(k, 0) + 1
                    rec[k] = None
                    continue
                rec[k] = v
            recs.append(rec)

    seen, rows_out = set(), []
    for rec in recs:                                  # sheet has duplicate rows for some names
        if rec["bbg_ticker"] not in seen:
            seen.add(rec["bbg_ticker"]); rows_out.append(rec)
    n = len(rows_out)
    health = {k: round(v / n, 3) for k, v in sorted(errs.items(), key=lambda x: -x[1])} if n else {}
    rev = sorted(k for k in cols if "_PCT_CHG@" in k)
    json.dump({"source_kind": kind, "n_rows": n, "columns": sorted(cols), "revision_fields": rev,
               "error_share_by_column": health, "rows": rows_out}, open(dst, "w"), indent=1)
    print(f"source={kind} rows={n}")
    print("revision fields:", ", ".join(rev))
    bad = {k: v for k, v in health.items() if v > 0.25}
    if bad:
        print("WARNING columns with >25% error values:", bad)
    if kind == "xlsx" and n < 100:
        print("WARNING xlsx read returned only", n, "rows (connector truncation). Use the CSV export.")


if __name__ == "__main__":
    a = sys.argv[1:]
    out = a[a.index("--out") + 1]
    main([x for i, x in enumerate(a) if x != "--out" and (i == 0 or a[i - 1] != "--out")], out)

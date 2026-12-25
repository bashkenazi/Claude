#!/usr/bin/env python3
"""Parse the Master comps values CSV (sheet 'Template (2)') into per-ticker rows.

Forked from consensus-revisions/scripts/parse_workbook.py, with three additions:
  * group     - Bobby's subsector bucket (the bold header rows in column A, e.g.
                "DataCenter Power and HVAC"). A name listed under several groups keeps all of them.
  * rev_gr@CY27 / rev_gr@CY28 - the sheet's own "Rev Gr" columns (label-located). If absent,
                computed from BEST_SALES@26BC/27BC/28BC.
  * page files may be the raw connector text or the JSON list that wraps it.

Units: *_PCT_CHG, perf_*, rev_gr and pct_off_52wk_high are PERCENT POINTS (1.8 = +1.8%).
Multiples are raw. ADV is as the sheet has it ($mm). Market cap is $bn.
Error cells (#N/A..., #VALUE!, NA) become null and are counted per column.

Usage: python parse_comps.py <page1> [<page2> ...] --out wb.json
"""
import csv, io, json, re, sys

LABEL_KEYS = {"YTD": "perf_ytd", "7D": "perf_7d", "30D": "perf_30d", "90D": "perf_90d",
              "week high": "pct_off_52wk_high", "ADV": "adv", "Cap": "mkt_cap"}
TEXT_FIELDS = {"SHORT_NAME", "GICS_SUB_INDUSTRY_NAME", "CRNCY"}
ERR = re.compile(r"^(#N/A.*|#NAME\?|#VALUE!|#REF!|#DIV/0!|#NUM!|NA|N\.A\.)$")
KEY_COLS = ["perf_7d", "perf_30d", "BEST_PE_RATIO@27BC", "BEST_PE_RATIO@28BC", "rev_gr@CY27",
            "BEST_EPS_1WK_PCT_CHG@27BC", "BEST_EPS_4WK_PCT_CHG@27BC", "adv"]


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
    text = re.sub(r"\n\[page \d+[^\]]*\]\s*$", "", text.strip())
    return list(csv.reader(io.StringIO(text.lstrip("\ufeff"))))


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
    s = s.rstrip("%")
    try:
        v = float(s)
    except ValueError:
        return None, False
    return (-v if neg else v), False


def header_map(rows):
    fi = next(i for i, r in enumerate(rows) if any(c.strip() == "SHORT_NAME" for c in r))
    period_row, field_row = rows[fi - 1], rows[fi]
    li = next(i for i in range(fi + 1, fi + 6) if any(c.strip() == "Ticker" for c in rows[i]))
    label_row, top_label = rows[li], rows[li - 1]
    cell = lambda r, c: r[c].strip() if c < len(r) else ""
    cols = {}
    width = max(len(field_row), len(label_row))
    for c in range(width):
        f, p, lab = cell(field_row, c), cell(period_row, c), cell(label_row, c)
        if lab in LABEL_KEYS:
            key = LABEL_KEYS[lab]
        elif lab == "Ticker":
            key = "bbg_ticker"
        elif f and re.match(r"^[A-Z][A-Z0-9_ ]*$", f):
            key = f.replace(" ", "_") + (f"@{p}" if p else "")
        else:
            continue
        cols.setdefault(key, c)
    for c in range(width):                      # "Rev Gr" block: CY27 / CY28 under it
        if cell(top_label, c) == "Rev Gr":
            for cc in (c, c + 1, c + 2):
                yr = cell(label_row, cc)
                if re.match(r"^CY\d\d$", yr):
                    cols.setdefault(f"rev_gr@{yr}", cc)
    return cols


def main(paths, dst):
    cols, recs, errs = None, {}, {}
    order = []
    for path in paths:
        rows = to_rows(load_text(path))
        if cols is None:
            cols = header_map(rows)
        tcol, group = cols["bbg_ticker"], None
        for r in rows:
            a = r[0].strip() if r else ""
            tk = r[tcol].strip() if len(r) > tcol else ""
            if a and not tk:
                group = re.sub(r"\s+", " ", a).strip()
                continue
            if not tk.endswith("Equity"):
                continue
            tk = re.sub(r"\s+", " ", tk)
            if tk in recs:                       # duplicate listing: keep first values, add group
                if group and group not in recs[tk]["groups"]:
                    recs[tk]["groups"].append(group)
                continue
            rec = {"bbg_ticker": tk, "groups": [group] if group else []}
            for k, c in cols.items():
                if k == "bbg_ticker":
                    continue
                cl = r[c].strip() if c < len(r) else ""
                if k in TEXT_FIELDS:
                    rec[k] = None if ERR.match(cl or "x") and cl else cl
                    if cl and ERR.match(cl):
                        errs[k] = errs.get(k, 0) + 1
                    continue
                v, is_err = num(cl)
                if is_err:
                    errs[k] = errs.get(k, 0) + 1
                    if "Requesting Data" in cl:
                        rec["_requesting"] = True
                rec[k] = v
            # computed revenue growth fallback
            for yr, a_, b_ in (("CY27", "26BC", "27BC"), ("CY28", "27BC", "28BC")):
                if rec.get(f"rev_gr@{yr}") is None:
                    s0, s1 = rec.get(f"BEST_SALES@{a_}"), rec.get(f"BEST_SALES@{b_}")
                    if s0 and s1 and s0 > 0:
                        rec[f"rev_gr@{yr}"] = round((s1 / s0 - 1) * 100, 1)
            recs[tk] = rec
            order.append(tk)
    rows_out = [recs[t] for t in order]
    n = len(rows_out)
    health = {k: round(v / n, 3) for k, v in sorted(errs.items(), key=lambda x: -x[1])} if n else {}
    json.dump({"n_rows": n, "n_requesting": sum(1 for r in rows_out if r.get("_requesting")), "columns": sorted(cols), "error_share_by_column": health,
               "rows": rows_out}, open(dst, "w"), indent=1)
    req = sum(1 for r in rows_out if r.get("_requesting"))
    print(f"rows still showing '#N/A Requesting Data': {req} ({req / max(n, 1):.0%})")
    print(f"rows={n}  groups={len({g for r in rows_out for g in r['groups']})}")
    key_bad = {k: health.get(k, 0) for k in KEY_COLS if health.get(k, 0) > 0.25}
    missing = [k for k in KEY_COLS if k not in cols]
    if missing:
        print("MISSING key columns:", missing)
    if key_bad:
        print("HEALTH key columns >25% errors:", key_bad)
    other = {k: v for k, v in health.items() if v > 0.25 and k not in KEY_COLS}
    if other:
        print("note: other columns >25% errors:", other)


if __name__ == "__main__":
    a = sys.argv[1:]
    out = a[a.index("--out") + 1]
    main([x for i, x in enumerate(a) if x != "--out" and (i == 0 or a[i - 1] != "--out")], out)

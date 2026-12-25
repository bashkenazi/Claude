#!/usr/bin/env python3
"""Catalyst calendar helper: expands lock-up schedules into tranches and sizes
every event's share overhang the same way on every run.

Input (JSON on stdin or a file path argument):
{
  "ticker": "LSCC",
  "as_of": "2026-12-24",
  "price": 138.87,                 # last close, USD
  "shares_out": 142.7e6,           # basic shares outstanding
  "adv_3m": 2.1e6,                 # 3-month average daily volume, shares
  "events": [
    {"date": "2027-02-10", "type": "earnings", "event": "4Q26 print", "status": "projected"},
    {"type": "lockup", "event": "THL (AMI sellers) lock-up", "holder": "THL",
     "shares": 4.71e6, "start": "2026-07-27", "pct_per_tranche": 25, "every_days": 90,
     "status": "derived", "source": "1Q26 call QR.6; 10-Q 3Q26"},
    {"date": "2027-03-20", "type": "index", "event": "S&P quarterly rebalance",
     "shares": 3.0e6, "status": "projected"}
  ]
}
Lock-up rows with start/pct_per_tranche/every_days are expanded into one row per
tranche (shares split evenly, the last tranche takes any remainder). Pass
"final_date" when the agreement names the full-release date (e.g. the one-year
anniversary), so the last tranche lands there rather than on day n x every_days. A lock-up row
with an explicit date is kept as one tranche.

Dates may be exact (2027-02-10) or fuzzy (~2027-02, 3Q27, 2H27, 2027); fuzzy dates
sort at mid-period and come back with exact=false so the table shows the label, not
a made-up day. Output: JSON list of rows sorted by date, each with days_out, shares, pct_so,
adv_days, usd_mm, plus the input fields. Lock-up tranches also carry cum_shares
(and cum_pct_so, cum_adv_days, cum_usd_mm): everything unlocked by that date, which
is what a holder with block-trade rights can sell in one go. Rows before as_of are dropped unless
--keep-past is passed.
"""
import json, sys, datetime as dt

import re

def d(s): return dt.date.fromisoformat(s)

def approx(s):
    """Sort date for a fuzzy label: 2027-02-10, ~2027-02, 3Q27, 2H27, 2027."""
    s = s.strip().lstrip("~")
    try: return d(s)
    except ValueError: pass
    m = re.fullmatch(r"(\d{4})-(\d{2})", s)
    if m: return dt.date(int(m[1]), int(m[2]), 15)
    m = re.fullmatch(r"([1-4])Q(\d{2}|\d{4})", s, re.I)
    if m: y = int(m[2]) % 100 + 2000; return dt.date(y, 3 * int(m[1]) - 1, 15)
    m = re.fullmatch(r"([12])H(\d{2}|\d{4})", s, re.I)
    if m: y = int(m[2]) % 100 + 2000; return dt.date(y, 6 * int(m[1]) - 2, 1)
    m = re.fullmatch(r"(\d{4})", s)
    if m: return dt.date(int(m[1]), 7, 1)
    raise ValueError(f"unreadable date: {s}")

def expand(ev):
    if ev.get("type") != "lockup" or ev.get("date") or not ev.get("start"):
        return [ev]
    pct = float(ev["pct_per_tranche"]); every = int(ev["every_days"])
    n = round(100 / pct); total = float(ev["shares"]); each = total * pct / 100
    out, start = [], d(ev["start"])
    for i in range(1, n + 1):
        row = dict(ev)
        for k in ("start", "pct_per_tranche", "every_days", "final_date"): row.pop(k, None)
        row["date"] = (start + dt.timedelta(days=every * i)).isoformat()
        if i == n and ev.get("final_date"):
            row["date"] = ev["final_date"]  # agreement states the full-release date
        row["shares"] = each if i < n else total - each * (n - 1)
        row["tranche"] = f"{i}/{n}"
        row["cum_shares"] = min(total, each * i)  # unlocked to date: what one block trade could sell
        row.setdefault("status", "derived")
        out.append(row)
    return out

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    keep_past = "--keep-past" in sys.argv
    data = json.load(open(args[0]) if args else sys.stdin)
    as_of = d(data["as_of"]); px = data.get("price"); so = data.get("shares_out"); adv = data.get("adv_3m")
    rows = []
    for ev in data["events"]:
        for r in expand(ev):
            if not r.get("date"):
                r["date"] = None
            else:
                r["sort_date"] = approx(r["date"]).isoformat()
                r["exact"] = bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["date"]))
                if d(r["sort_date"]) < as_of and not keep_past:
                    continue
            sh = r.get("shares")
            r["days_out"] = (d(r["sort_date"]) - as_of).days if r["date"] else None
            r["pct_so"] = round(100 * sh / so, 2) if sh and so else None
            r["adv_days"] = round(sh / adv, 1) if sh and adv else None
            r["usd_mm"] = round(sh * px / 1e6, 1) if sh and px else None
            cs = r.get("cum_shares")
            if cs:
                r["cum_pct_so"] = round(100 * cs / so, 2) if so else None
                r["cum_adv_days"] = round(cs / adv, 1) if adv else None
                r["cum_usd_mm"] = round(cs * px / 1e6, 1) if px else None
            rows.append(r)
    rows.sort(key=lambda r: (r["date"] is None, r.get("sort_date") or ""))
    json.dump(rows, sys.stdout, indent=1)

if __name__ == "__main__":
    main()

"""Turn stored FactSet_Fundamentals results into one tidy, calendarized JSON.

usage: python factset_tidy.py --out tidy.json --idmap idmap.json result1.json [result2.json ...]

idmap.json maps the FactSet id you passed (requestId) to the vendor key used in config,
e.g. {"STX-US": "STX", "80004C101": "SNDK_OLD"}.

Calendarization (same rule as the Notes tab):
  * a period end on day 1-7 of a month is treated as the prior month (52/53-week calendars:
    Seagate's FYE can fall on Jul 1-3, which is economically June);
  * annual: FYE month Jan-May -> label = year-1, Jun-Dec -> label = year;
  * quarterly: label = calendar quarter containing the (adjusted) end month, e.g. "3Q26".
Output: {"A": {metric: {vendor: {"2024": v}}}, "Q": {metric: {vendor: {"3Q26": v}}}}
"""
import argparse, json, datetime as dt
from collections import defaultdict

def load_rows(path):
    raw = json.load(open(path))
    if isinstance(raw, list):
        raw = raw[0].get("text", raw[0])
    d = json.loads(raw) if isinstance(raw, str) else raw
    return d.get("data", [])

def adj_end(s):
    d = dt.date.fromisoformat(s[:10])
    if d.day <= 7:
        d = d.replace(day=1) - dt.timedelta(days=1)
    return d

def label(end, per):
    d = adj_end(end)
    if per.startswith("ANN"):
        return str(d.year - 1 if d.month <= 5 else d.year)
    return f"{(d.month - 1)//3 + 1}Q{str(d.year)[2:]}"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--idmap", required=True)
    ap.add_argument("--merge", help="existing tidy.json to merge into")
    a = ap.parse_args()
    idmap = json.load(open(a.idmap))
    out = json.load(open(a.merge)) if a.merge else {"A": {}, "Q": {}}
    n = 0
    for f in a.files:
        for r in load_rows(f):
            if r.get("value") is None or not r.get("fiscalEndDate"):
                continue
            v = idmap.get(r["requestId"], r["requestId"])
            per = r.get("periodicity") or "ANN"
            freq = "A" if per.startswith("ANN") else "Q"
            lab = label(r["fiscalEndDate"], per)
            out[freq].setdefault(r["metric"], {}).setdefault(v, {})[lab] = r["value"]
            n += 1
    json.dump(out, open(a.out, "w"))
    print(f"{n} values ->", a.out)
    for fq in "AQ":
        for m, byv in sorted(out[fq].items()):
            print(fq, m, {k: len(x) for k, x in byv.items()})

if __name__ == "__main__":
    main()

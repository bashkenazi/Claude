#!/usr/bin/env python3
"""Earnings-transcript-digest helper.

Commands
  map <universe.json>                      -> ticker_map.json on stdout
      universe.json: list of {Company, Ticker, BBG Ticker, Sector, Tier}
      Each row gets: key (TICKER_NORM), factset id, quartr {tickers, country}, or skip reason.
  due <ticker_map.json> <calendar*.json> <window_start_utc> <window_end_utc> [--done done.json]
      Joins FactSet CalendarEvents (eventType Earnings) results to the universe and prints the
      list of calls in the window: key, ticker, company, sector, tier, event datetime, fiscal
      period, description, factset event id. Calls listed in done.json (list of
      "<key>|<fiscalYear>|<fiscalPeriod>") are dropped. Events match on identifier or requestId
      (FactSet may return a primary listing, e.g. 9988-HK for BABA-US).
  batches <due.json> --size N             -> splits due calls into worker batches of about N calls
      (one ticker never spans two batches).
  fsbatches <ticker_map.json> --size N    -> FactSet symbol lists of N for CalendarEvents calls.
"""
import json
import re
import sys

# BBG exchange code -> (FactSet region suffix, Quartr country)
EXCH = {
    "US": ("US", "US"), "UW": ("US", "US"), "UN": ("US", "US"), "UQ": ("US", "US"),
    "KS": ("KR", "KR"), "KQ": ("KR", "KR"),
    "TT": ("TW", "TW"), "TW": ("TW", "TW"),
    "JT": ("JP", "JP"), "JP": ("JP", "JP"),
    "HK": ("HK", "HK"),
    "CH": ("CN", "CN"), "C1": ("CN", "CN"), "C2": ("CN", "CN"),
    "NA": ("NL", "NL"),
    "GR": ("DE", "DE"), "GY": ("DE", "DE"),
    "FP": ("FR", "FR"),
    "IM": ("IT", "IT"),
    "IN": ("IN", "IN"),
    "LN": ("GB", "GB"),
    "SS": ("SE", "SE"),
    "SW": ("CH", "CH"),
}


def norm(t):
    t = re.sub(r"\s+(US|EQUITY)$", "", (t or "").strip().upper())
    return re.sub(r"[^A-Z0-9]+", "_", t).strip("_")


def map_row(r):
    bbg = (r.get("BBG Ticker") or "").strip()
    out = {
        "key": norm(bbg or r.get("Ticker")),
        "ticker": r.get("Ticker"),
        "bbg": bbg or None,
        "company": r.get("Company"),
        "sector": r.get("Sector") or "Unassigned",
        "tier": r.get("Tier"),
    }
    if not bbg:
        out["skip"] = "private / no listed ticker"
        return out
    parts = bbg.split()
    if len(parts) != 2 or parts[1] not in EXCH:
        out["skip"] = f"unmapped exchange code in BBG ticker '{bbg}'"
        return out
    sym, ex = parts
    fs_region, q_country = EXCH[ex]
    if ex == "HK":
        sym_q = sym.lstrip("0") or sym
    else:
        sym_q = sym
    out["factset"] = f"{sym}-{fs_region}"
    out["quartr"] = {"tickers": [sym_q], "country": q_country}
    return out


def cmd_map(path):
    rows = json.load(open(path))
    print(json.dumps([map_row(r) for r in rows], indent=1))


def cmd_fsbatches(path, size):
    m = [r for r in json.load(open(path)) if r.get("factset")]
    ids = [r["factset"] for r in m]
    print(json.dumps([ids[i:i + size] for i in range(0, len(ids), size)]))


def load_calendar(paths):
    ev = []
    for p in paths:
        d = json.load(open(p))
        ev.extend(d.get("data", d if isinstance(d, list) else []))
    return ev


def cmd_due(map_path, cal_paths, start, end, done_path=None):
    m = {r["factset"]: r for r in json.load(open(map_path)) if r.get("factset")}
    done = set(json.load(open(done_path))) if done_path else set()
    seen, due = set(), []
    for e in load_calendar(cal_paths):
        if e.get("eventType") != "Earnings":
            continue
        dt = e.get("eventDateTime", "")
        if not (start <= dt < end):
            continue
        r = m.get(e.get("identifier")) or m.get(e.get("requestId"))
        if not r:
            continue
        fy, fp = str(e.get("fiscalYear") or ""), str(e.get("fiscalPeriod") or "")
        k = f"{r['key']}|{fy}|{fp}"
        if k in done or k in seen:
            continue
        seen.add(k)
        due.append({**{x: r[x] for x in ("key", "ticker", "bbg", "company", "sector", "tier", "quartr")},
                    "event_utc": dt, "fiscalYear": fy, "fiscalPeriod": fp,
                    "description": e.get("description"), "event_id": e.get("eventId"), "done_key": k})
    due.sort(key=lambda x: (x["tier"] or 9, x["event_utc"]))
    print(json.dumps(due, indent=1))


def cmd_batches(due_path, size):
    due = json.load(open(due_path))
    batches, cur = [], []
    for d in due:
        if len(cur) >= size and cur[-1]["key"] != d["key"]:
            batches.append(cur)
            cur = []
        cur.append(d)
    if cur:
        batches.append(cur)
    print(json.dumps(batches, indent=1))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    size = int(a[a.index("--size") + 1]) if "--size" in a else 10
    if a[0] == "map":
        cmd_map(a[1])
    elif a[0] == "fsbatches":
        cmd_fsbatches(a[1], size)
    elif a[0] == "due":
        done = a[a.index("--done") + 1] if "--done" in a else None
        args = [x for x in a[1:] if x not in ("--done", done)]
        cmd_due(args[0], args[1:-2], args[-2], args[-1], done)
    elif a[0] == "batches":
        cmd_batches(a[1], size)
    else:
        sys.exit(__doc__)

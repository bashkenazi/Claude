#!/usr/bin/env python3
"""Turn per-fund InsiderScore 13F extracts into conviction moves + cross-fund stats.

Usage: python analyze.py <run_dir> <skill_dir>
  <run_dir>/raw/<cik>.csv  rows: quarter,ticker,instrument_type,shares,value,
                                  shares_pctchange,value_pctchange,pctportfolio
                           a fund-quarter with no 13F is one row: <quarter>,__NOFILING__,,,,,,
  <run_dir>/coverage.json  optional {ticker: tier}
Writes <run_dir>/data.json and prints a compact digest for writing the summary.

Conviction ("flow", pp) = shares bought or sold x quarter-end price, as % of the larger of the
fund's prior and current 13F book (price-neutral, and bounded when a book shrinks or grows a lot).
Exits use the prior position's value. New positions in names confirmed in references/listings.csv
for that quarter are flagged listing=True (IPO / pre-IPO stake now public). Also builds the
out-of-consensus screen: few holders, one holding it big.
"""
import csv, json, sys, os
from collections import defaultdict

FLOW_FLOOR = 0.5      # keep moves >= 0.5pp in the data; the page filters higher
BUY_SELL_PP = 1.0     # a fund counts as a buyer/seller of a name at >= 1pp
ETFS = {"SPY", "QQQ", "SMH", "SOXX", "IWM", "DIA", "XLK", "XLF", "ARKK", "KWEB", "FXI", "EEM", "GLD", "IBIT", "TLT", "EWZ", "EWY", "EWJ"}

def qkey(q):          # "Q3'26" -> (2026, 3)
    return (2000 + int(q[3:5]), int(q[1]))

def qlabel(q):        # "Q3'26" -> "3Q26"
    return f"{q[1]}Q{q[3:5]}"

def cls(inst):
    s = (inst or "").lower()
    if "put" in s: return "put"
    if "call" in s: return "call"
    if any(k in s for k in ("warrant", "note", "debt", "bond", "pref", "right", "unit")): return "other"
    return "equity"

def f(x):
    try: return float(x)
    except (TypeError, ValueError): return None

def book_size(rows):
    """13F book in $ implied by the largest position (value / weight)."""
    big = max((r for r in rows.values() if r["shares"] > 0 and r["w"] > 0), key=lambda r: r["w"], default=None)
    return big["value"] / big["w"] * 100 if big else None

def main(run_dir, skill_dir):
    funds = list(csv.DictReader(open(os.path.join(skill_dir, "references", "funds.csv"))))
    cov_path = os.path.join(run_dir, "coverage.json")
    coverage = json.load(open(cov_path)) if os.path.exists(cov_path) else {}

    # holdings[cik][quarter][(ticker, class)] = row ; filed[cik] = set of quarters
    holdings, filed, missing_raw = {}, defaultdict(set), []
    all_q = set()
    for fd in funds:
        p = os.path.join(run_dir, "raw", f"{fd['cik']}.csv")
        if not os.path.exists(p):
            missing_raw.append(fd["name"]); continue
        h = defaultdict(dict)
        for r in csv.DictReader(open(p)):
            q = r["quarter"].strip(); all_q.add(q)
            if r["ticker"] == "__NOFILING__": continue
            filed[fd["cik"]].add(q)
            c = cls(r["instrument_type"])
            if c == "other" or not r["ticker"]: continue
            key = (r["ticker"].strip().strip("[]").strip().upper(), c)   # InsiderScore brackets some tickers
            w = f(r["pctportfolio"]) or 0.0
            if key in h[q]:                       # two share classes of one ticker: merge
                o = h[q][key]; o["w"] += w; o["value"] += f(r["value"]) or 0
                continue
            h[q][key] = dict(ticker=key[0], cls=c, shares=f(r["shares"]) or 0.0,
                             value=f(r["value"]) or 0.0, spc=f(r["shares_pctchange"]),
                             vpc=f(r["value_pctchange"]), w=w)
        holdings[fd["cik"]] = h

    quarters = sorted(all_q, key=qkey)
    # first quarter any tracked fund held each ticker: a "new" position in a name nobody held before is
    # usually a new listing (IPO / pre-IPO stake converting), so it is flagged rather than read as a buy
    first_seen = {}
    for h in holdings.values():
        for q, rows in h.items():
            for (t, c), r in rows.items():
                if c == "equity" and r["shares"] > 0 and (t not in first_seen or qkey(q) < qkey(first_seen[t])):
                    first_seen[t] = q
    # Listings are confirmed by hand in references/listings.csv (ticker, listing quarter). The 13F data alone
    # can't tell an IPO from several funds discovering an old stock nobody held above the 0.25% fetch floor,
    # so names that 3+ funds opened in the same quarter are printed as candidates to verify, never guessed.
    lpath = os.path.join(skill_dir, "references", "listings.csv")
    listings = {r["ticker"]: r["listing_quarter"] for r in csv.DictReader(open(lpath))} if os.path.exists(lpath) else {}
    openers = defaultdict(int)
    for h in holdings.values():
        for q, rows in h.items():
            for (t, c), r in rows.items():
                if c == "equity" and r["shares"] > 0 and first_seen.get(t) == q: openers[(t, q)] += 1
    window = quarters[-4:]                        # the 4 analysed quarters; the one before is the base
    out = dict(quarters=[qlabel(q) for q in window], funds=[], moves=[], names={},
               options=[], warnings=[], coverage=coverage,
               listing_candidates=sorted({f"{t} {qlabel(q)} ({n} funds opened)" for (t, q), n in openers.items()
                                          if n >= 3 and q in window and t not in listings and t not in ETFS}))
    if missing_raw: out["warnings"].append("No data file for: " + ", ".join(missing_raw))

    name_stats = {qlabel(q): defaultdict(lambda: dict(holders=0, top10=0, sum_w=0.0, max_w=0.0,
                  buyers=[], sellers=[], new=[], exits=[], net_flow=0.0, holders_list=[]))
                  for q in window}

    positions = {}                                # (quarter, ticker, cik) -> position detail, for the contrarian screen
    for fd in funds:
        cik = fd["cik"]; h = holdings.get(cik)
        fund = dict(name=fd["name"], cik=cik, group=fd["group"], note=fd["manager_note"],
                    flags=[x for x in fd["flags"].split(";") if x], quarters={})
        if h is None:
            out["funds"].append(fund); continue
        for qi, q in enumerate(window):
            ql = qlabel(q)
            if q not in filed[cik]:
                fund["quarters"][ql] = dict(filed=False); continue
            # compare with the fund's last filed quarter (a skipped filing must not turn every position "new")
            prev_q = next((pq for pq in reversed(quarters[:quarters.index(q)]) if pq in filed[cik]), None)
            prev = h.get(prev_q, {}) if prev_q else None
            cur = h.get(q, {})
            eq = [r for r in cur.values() if r["cls"] == "equity" and r["shares"] > 0]
            eq.sort(key=lambda r: -r["w"])
            aum = book_size(cur)
            ranks = {r["ticker"]: i + 1 for i, r in enumerate(eq)}
            wsum = sum(r["w"] for r in cur.values())
            if wsum < 70 and len(cur) > 3:
                out["warnings"].append(f"{fd['name']} {ql}: extracted weights sum to {wsum:.0f}% - rows may be missing")
            # A move is shares bought/sold x quarter-end price, as % of the LARGER of the prior and current
            # book. Using the larger book keeps a fund that shrank (or grew) 10x from showing 150pp moves.
            aum_prior = book_size(prev) if prev else None
            denom = max(x for x in (aum, aum_prior, 1.0) if x)
            moves = []
            for key, r in cur.items():
                p = (prev or {}).get(key)
                pw = p["w"] if p and p["shares"] > 0 else None
                if r["shares"] == 0:
                    if not pw: continue
                    status, flow = "exit", -p["value"] / denom * 100
                elif pw is None and (prev is None or (r["spc"] in (0, None) and r["vpc"] in (0, None))):
                    status, flow = "new", r["value"] / denom * 100
                else:
                    c = (r["spc"] or 0) / 100
                    if c <= -1: continue
                    prior_shares = r["shares"] / (1 + c)
                    flow = (r["shares"] - prior_shares) * (r["value"] / r["shares"]) / denom * 100
                    status = "add" if flow > 0 else "trim"
                if abs(flow) < 0.05: status = "hold"
                listing = status == "new" and listings.get(r["ticker"]) == q
                held_q = sum(1 for wq in window[:qi + 1]
                             if h.get(wq, {}).get(key, {}).get("shares", 0) > 0)   # quarters held, window to date
                if r["shares"] > 0 and r["cls"] == "equity":
                    positions[(ql, r["ticker"], cik)] = dict(fund=fd["name"], cik=cik, w=round(r["w"], 2),
                        rank=ranks.get(r["ticker"]), status=status, flow=round(flow, 2), held=held_q, listing=listing)
                rec = dict(q=ql, fund=fd["name"], cik=cik, ticker=r["ticker"], cls=r["cls"],
                           status=status, flow=round(flow, 2), w=round(r["w"], 2),
                           w_prior=round(pw, 2) if pw else 0.0,
                           spc=None if r["spc"] is None else round(r["spc"], 1),
                           value=r["value"], rank=ranks.get(r["ticker"]), listing=listing,
                           tier=coverage.get(r["ticker"]), high_turnover="high_turnover" in fund["flags"])
                if r["cls"] != "equity":
                    if abs(flow) >= FLOW_FLOOR or r["w"] >= 2: out["options"].append(rec)
                    continue
                if status != "hold" and abs(flow) >= FLOW_FLOOR:
                    moves.append(rec)
                ns = name_stats[ql][r["ticker"]]
                if r["shares"] > 0:
                    ns["holders"] += 1; ns["sum_w"] += r["w"]; ns["max_w"] = max(ns["max_w"], r["w"])
                    ns["holders_list"].append([fd["name"], round(r["w"], 2)])
                    if ranks.get(r["ticker"], 99) <= 10: ns["top10"] += 1
                if status != "hold":
                    ns["net_flow"] += flow
                    if flow >= BUY_SELL_PP: ns["buyers"].append([fd["name"], round(flow, 2), "listing" if listing else status])
                    if flow <= -BUY_SELL_PP: ns["sellers"].append([fd["name"], round(flow, 2), status])
                    if status == "new" and r["w"] >= BUY_SELL_PP: ns["new"].append(fd["name"])
                    if status == "exit" and pw and pw >= BUY_SELL_PP: ns["exits"].append(fd["name"])
            moves.sort(key=lambda m: -abs(m["flow"]))
            out["moves"].extend(moves)
            n = len(eq)
            fund["quarters"][ql] = dict(
                filed=True, aum=aum, positions=n,
                top10=round(sum(r["w"] for r in eq[:10]), 1),
                cov_w=round(sum(r["w"] for r in eq if coverage.get(r["ticker"], 9) <= 2), 1),
                new=sum(1 for m in moves if m["status"] == "new"),
                exits=sum(1 for m in moves if m["status"] == "exit"),
                gross_flow=round(sum(abs(m["flow"]) for m in moves), 1),
                top=[dict(ticker=r["ticker"], w=round(r["w"], 2),
                          spc=None if r["spc"] is None else round(r["spc"], 1),
                          tier=coverage.get(r["ticker"])) for r in eq[:20]],
                options=[dict(ticker=r["ticker"], cls=r["cls"], w=round(r["w"], 2))
                         for r in cur.values() if r["cls"] != "equity" and r["shares"] > 0 and r["w"] >= 0.5])
        # weight history of the fund's latest top positions, for the fund page
        last = next((ql for ql in reversed(out["quarters"]) if fund["quarters"].get(ql, {}).get("filed")), None)
        if last:
            hist = {}
            for t in [x["ticker"] for x in fund["quarters"][last]["top"][:12]]:
                hist[t] = [round(h.get(q, {}).get((t, "equity"), {}).get("w", 0.0), 2)
                           if q in filed[cik] else None for q in window]
            fund["history"] = hist
        out["funds"].append(fund)

    for ql, d in name_stats.items():
        rows = []
        for t, s in d.items():
            if s["holders"] == 0 and not s["exits"]: continue
            s["holders_list"].sort(key=lambda x: -x[1])
            rows.append(dict(ticker=t, holders=s["holders"], top10=s["top10"], sum_w=round(s["sum_w"], 1),
                             max_w=round(s["max_w"], 1), net_flow=round(s["net_flow"], 1),
                             buyers=sorted(s["buyers"], key=lambda x: -x[1]),
                             sellers=sorted(s["sellers"], key=lambda x: x[1]),
                             new=s["new"], exits=s["exits"], holders_list=s["holders_list"],
                             tier=coverage.get(t)))
        out["names"][ql] = rows

    # persistence: quarters (of 4) in which a name had more conviction buyers than sellers
    persist = defaultdict(int)
    for ql in out["quarters"]:
        for r in out["names"][ql]:
            if len(r["buyers"]) > len(r["sellers"]): persist[r["ticker"]] += 1
            elif len(r["sellers"]) > len(r["buyers"]): persist[r["ticker"]] -= 1
    for ql in out["quarters"]:
        for r in out["names"][ql]: r["persist"] = persist[r["ticker"]]

    # Out-of-consensus conviction: few tracked funds own it, but one holds it big. Stored loosely
    # (<=5 holders, top weight >=3%) so the page sliders can tighten to the default 3 holders / 5%.
    out["contrarian"] = {}
    for qi, ql in enumerate(out["quarters"]):
        prev_holders = {r["ticker"]: r["holders"] for r in out["names"].get(out["quarters"][qi - 1], [])} if qi else {}
        rows = []
        for r in out["names"][ql]:
            if r["ticker"] in ETFS or not 1 <= r["holders"] <= 5: continue
            hs = sorted([p for (q2, t, _), p in positions.items() if q2 == ql and t == r["ticker"]], key=lambda p: -p["w"])
            if not hs or hs[0]["w"] < 3: continue
            top = hs[0]; ph = prev_holders.get(r["ticker"]) if qi else None
            tags = []
            if top["status"] in ("new", "add") and top["flow"] >= 1: tags.append("building")
            if top["held"] == qi + 1 and qi >= 3: tags.append("long-held")
            if ph is not None and r["holders"] > ph: tags.append("discovered")
            if ph is not None and r["holders"] < ph: tags.append("abandoned")
            if top["listing"]: tags.append("listing")
            rows.append(dict(ticker=r["ticker"], holders=r["holders"], prev_holders=ph, tier=r["tier"],
                             top_fund=top["fund"], top_cik=top["cik"], top_w=top["w"], top_rank=top["rank"],
                             top_status=top["status"], top_flow=top["flow"], held=top["held"], of=qi + 1,
                             others=[[p["fund"], p["w"]] for p in hs[1:]], tags=tags))
        out["contrarian"][ql] = sorted(rows, key=lambda x: -x["top_w"])

    json.dump(out, open(os.path.join(run_dir, "data.json"), "w"), separators=(",", ":"))
    digest(out)

def digest(out):
    """Compact read-out for Claude to write the recommendation summary from."""
    for ql in reversed(out["quarters"]):
        rows = out["names"][ql]
        print(f"\n===== {ql} =====")
        print("CONSENSUS (top-10 holders, holders, sum weight):")
        for r in sorted(rows, key=lambda r: (-r["top10"], -r["sum_w"]))[:12]:
            print(f"  {r['ticker']:<6} top10={r['top10']:>2} holders={r['holders']:>2} sumW={r['sum_w']:>6} net={r['net_flow']:+.1f} tier={r['tier']}")
        print("MOST BOUGHT (conviction buyers, net flow pp):")
        for r in sorted(rows, key=lambda r: (-len(r["buyers"]), -r["net_flow"]))[:12]:
            if not r["buyers"]: break
            print(f"  {r['ticker']:<6} buyers={len(r['buyers'])} sellers={len(r['sellers'])} net={r['net_flow']:+.1f} new={len(r['new'])} persist={r['persist']} tier={r['tier']} :: " +
                  "; ".join(f"{b[0]} {b[1]:+.1f} {b[2]}" for b in r["buyers"][:5]))
        print("MOST SOLD:")
        for r in sorted(rows, key=lambda r: (-len(r["sellers"]), r["net_flow"]))[:12]:
            if not r["sellers"]: break
            print(f"  {r['ticker']:<6} sellers={len(r['sellers'])} buyers={len(r['buyers'])} net={r['net_flow']:+.1f} exits={len(r['exits'])} persist={r['persist']} tier={r['tier']} :: " +
                  "; ".join(f"{s[0]} {s[1]:+.1f} {s[2]}" for s in r["sellers"][:5]))
        print("OUT OF CONSENSUS (<=3 holders, top holder >=5%):")
        for c in [c for c in out["contrarian"][ql] if c["holders"] <= 3 and c["top_w"] >= 5][:15]:
            print(f"  {c['ticker']:<6} {c['top_w']:5.1f}% {c['top_fund']:<30} holders={c['holders']} (prev {c['prev_holders']}) "
                  f"{c['top_status']} {c['top_flow']:+.1f} held {c['held']}/{c['of']} tier={c['tier']} {','.join(c['tags'])}")
        print("BIGGEST SINGLE-FUND BETS (|flow| >= 5pp):")
        for m in sorted([m for m in out["moves"] if m["q"] == ql and abs(m["flow"]) >= 5], key=lambda m: -abs(m["flow"]))[:15]:
            print(f"  {m['fund']:<32} {m['ticker']:<6} {m['status']:<5} {m['flow']:+.1f}pp now {m['w']}%")
    if out["listing_candidates"]:
        print("\nLISTING CANDIDATES (check listing date; add real IPOs/spin-offs to references/listings.csv and re-run):")
        [print("  " + c) for c in out["listing_candidates"]]
    if out["warnings"]:
        print("\nWARNINGS:"); [print("  " + w) for w in out["warnings"]]

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

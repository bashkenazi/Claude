#!/usr/bin/env python3
"""Insider selling metrics for one company.

Usage:  python3 insider_metrics.py input.json > metrics.json

INPUT (JSON object). Dates are YYYY-MM-DD strings.
{
  "ticker": "CRDO",
  "asof": "2026-11-25",
  "data_start": "2023-11-25",                  # first date the trade pull covers (default: earliest trade)
  "shares_outstanding": 171000000,            # latest 10-K/10-Q cover; null if unknown
  "shares_out_date": "2026-09-01",
  "proxy": {                                   # latest DEF 14A beneficial-ownership table; null if unread
    "filed": "2026-08-20", "record_date": "2026-08-01",
    "group_beneficial": 25000000,              # "all directors and executive officers as a group"
    "awards_date": "2025-12-31",               # date of the Outstanding Equity Awards at FY-End table
    "holders": [{"name": "William Joseph Brennan", "role": "CEO",
                 "shares": 2400000,                   # beneficial ownership in the proxy table, INCLUDING RSUs/options
                                                      # vesting or exercisable within 60 days = VESTED STAKE
                 "unvested_rsu": 150000,              # RSUs vesting AFTER the 60 days, on the record-date basis
                                                      # (awards table less vests between FY-end and the record date)
                 "unvested_psu": 120000}],            # unvested PSUs at target (incl. over-performance shares held back)
  },
  "vests": [{"insider": "William Joseph Brennan", "date": "2026-02-01", "shares": 13258, "kind": "RSU vest"}],
                                               # gross RSU vests / PRSU certifications from the vesting schedules
  "source_reports": [{"src": "InsiderScore", "date": "2026-11-02", "type": "Selling", "title": "...",
                      "summary": "...", "url": "..."}],   # research notes / reports the sources published (shown first)
  "transactions": [                            # reconciled ledger, 3 years (InsiderScore primary, Canary fills gaps)
    {"insider": "Chi Fung Cheng", "insider_id": "1896170", "role": "Officer",   # role: CEO|CFO|Officer|Director|Owner|Entity
     "date": "2026-10-27", "type": "sale",     # sale|exercise_sell|buy|exercise|vest|proposed_sale|gift|grant
     "shares": 27500, "value": 4513368.99,     # vest = RSU/PSU settled into stock (Form 4 code M on an RSU)
     "pct_of_holdings": 0.48,                  # % of holdings this trade moved (InsiderScore pctchange, sign dropped); null if unknown
     "is_10b5": true, "plan_id": "80789", "source": "insiderscore"}   # source: insiderscore|canary_only
  ],
  "plans": [                                   # InsiderScore tenb5_plans rows, 3 years
    {"plan_id": "80789", "insider": "Chi Fung Cheng", "insider_id": "1896170", "plan_type": "Sell",
     "adoption_date": "2025-09-05", "start_date": "2026-01-02", "end_date": "2026-12-31",
     "status": "", "terminated_type": "", "terminated_date": null,
     "max_shares": 1000000, "shares_transacted": 893763, "shares_remaining": 106237}
  ],
  "prices": [["2023-11-27", 30.12], ...],      # stock daily closes, split-adjusted, oldest first
  "bench_prices": [["2023-11-27", 3900.1], ...],   # benchmark ETF daily closes; [] if unavailable
  "bench_name": "SOXX",
  "top_insiders": [],                          # optional names to force into the top 10
  "departed": [{"name": "Michael Tate", "date": "2026-03-31"}],   # insiders who left; shown on their own line, not in totals
  "fx_to_usd": 1.0,                            # multiply local-currency trade values by this (non-US listings)
  "source_patterns": [                         # Canary flags + InsiderScore notable events/research, already deduped
    {"tag": "cessation", "sev": "high", "insider": "Chi Fung Cheng", "text": "...", "date": "2026-10-27", "src": "Canary"}
  ]
}
Transactions may carry "entity" (e.g. "Cheng Huang Family Trust") when the insider holds through several
lines; pct_of_holdings then refers to that entity's line, and baselines are summed across the insider's entities.
"gift" rows reduce holdings but are not sales.

TOP 10: CEO, then CFO, then everyone else by $ traded in 2 years + holdings value. Ownership totals use everyone.
RATING (per insider, 2 years): each sale episode (discretionary sales within 30 days), each month of 10b5-1
sales and each 10b5-1 plan adoption is a sell event; each buy episode is a buy event. Smart = the stock's own
6M (126 trading days) return went the insider's way (fell after a sell, rose after a buy). Score 1-10 per side:
half hit rate, half tanh(avg 6M return / 25%), shrunk toward 5.5 by n/(n+3); <2 scored events -> no score.
Overall = n-weighted mean of the two sides. Return vs the benchmark is reported beside it, not scored.

STAKE (per proxy holder, fixed at the proxy record date; agreed with Bobby 2026-12-24):
  vested stake = proxy beneficial shares incl. RSUs vesting within 60 days
  total stake  = vested stake + unvested RSUs after 60 days + unvested PSUs at target
  % of vested stake sold (bought) = shares sold (bought) in the window / vested stake
  % of total stake sold = shares sold in the window / total stake
  vested in window = gross vests in the window; above 100% of vested stake means the person sells as they vest.
TREND (per insider): monthly shares sold over 24M; last 3M monthly average vs the prior 12M monthly average:
  >= 2x accelerating, <= 0.5x slowing, no sale in 90 days after 3+ selling months = stopped, else routine.

OUTPUT: JSON with keys windows, insiders, trades, vests, reports, patterns, plans, ratings, notes, artifact_doc.
All percentages are in percent units (6.1 means 6.1%).
"""
import bisect
import json
import math
import statistics
import sys
from collections import defaultdict
from datetime import date, timedelta

WINDOWS = {"1M": 30, "3M": 91, "6M": 182, "9M": 273, "12M": 365}
SELL = {"sale", "exercise_sell"}
H6 = 126                  # trading days in 6M
EPISODE_GAP = 30          # days between trades that start a new episode
RATING_DAYS = 730         # rating history: 2 years
TOP_N = 10                # insiders shown individually


def d(s):
    return date.fromisoformat(str(s)[:10]) if s else None


def norm_name(n):
    return " ".join(sorted(str(n or "").lower().replace(",", " ").replace(".", " ").split()))


def role_group(role):
    r = str(role or "").lower()
    if r in ("ceo", "cfo", "officer", "off") or "officer" in r or "chief" in r or "president" in r:
        return "officer"
    if "dir" in r or "board" in r:
        return "director"
    return "owner"


def pct(a, b, nd=2):
    return round(100.0 * a / b, nd) if b else None


class Series:
    """Daily close series with as-of lookup."""

    def __init__(self, rows):
        rows = sorted((d(r[0]), float(r[1])) for r in rows if r and r[1] not in (None, ""))
        self.dates = [r[0] for r in rows]
        self.vals = [r[1] for r in rows]

    def idx_on_or_after(self, day):
        i = bisect.bisect_left(self.dates, day)
        return i if i < len(self.dates) else None

    def val_on_or_before(self, day):
        i = bisect.bisect_right(self.dates, day) - 1
        return self.vals[i] if i >= 0 else None


def main(path):
    inp = json.load(open(path))
    asof = d(inp["asof"])
    so = inp.get("shares_outstanding")
    proxy = inp.get("proxy") or {}
    txns = sorted(inp.get("transactions", []), key=lambda t: t["date"])
    plans = inp.get("plans", [])
    px = Series(inp.get("prices", []))
    bx = Series(inp.get("bench_prices", []))
    notes = []

    # ---------- people ----------
    people = {}

    def person(t):
        key = str(t.get("insider_id") or norm_name(t.get("insider")))
        p = people.setdefault(key, {"key": key, "name": t.get("insider"), "role": t.get("role"),
                                    "group": role_group(t.get("role")), "txns": []})
        return p

    fx = float(inp.get("fx_to_usd") or 1.0)
    fixed = 0
    for t in txns:
        t["_d"] = d(t["date"])
        if t.get("value") is not None:
            t["value"] = float(t["value"]) * fx
        close = px.val_on_or_before(t["_d"]) if px.dates else None
        if close and t.get("shares") and t.get("value") and t["type"] in SELL | {"buy"}:
            implied = t["value"] / t["shares"]
            fair = close * fx
            if implied > 5 * fair or implied < fair / 5:      # mislabelled currency or units
                t["value"] = t["shares"] * fair
                fixed += 1
        person(t)["txns"].append(t)
    if fixed:
        notes.append(f"{fixed} trade value(s) did not match shares x price (likely currency or units mislabelled) and were recomputed at the day's close.")
    gone = {norm_name(x.get("name")): d(x.get("date")) for x in (inp.get("departed") or [])}

    proxy_by_name = {norm_name(h["name"]): h for h in proxy.get("holders", [])}
    rec = d(proxy.get("record_date") or proxy.get("filed"))
    OUT = SELL | {"gift"}

    def roll(start, later):
        for u in later:
            if u["type"] in OUT:
                start -= u["shares"]
            elif u["type"] in ("buy", "exercise", "vest"):
                start += u["shares"]
        return start

    for p in people.values():
        p["proxy"] = proxy_by_name.get(norm_name(p["name"]))
        p["departed"] = gone.get(norm_name(p["name"]))
        p["hold_now"], p["hold_src"] = None, None
        # per entity line: holdings after the latest trade with a known % change, rolled forward
        ents = defaultdict(list)
        for t in p["txns"]:
            ents[t.get("entity") or "direct"].append(t)
        total, latest_anchor = 0.0, None
        for trs in ents.values():
            for i in range(len(trs) - 1, -1, -1):
                t = trs[i]
                q = t.get("pct_of_holdings")
                if q and t["type"] in SELL | {"buy"} and t["shares"]:
                    before = t["shares"] / (abs(q) / 100.0)
                    after = before - t["shares"] if t["type"] in SELL else before + t["shares"]
                    total += max(roll(after, trs[i + 1:]), 0)
                    latest_anchor = max(latest_anchor or t["_d"], t["_d"])
                    break
        if latest_anchor is not None:
            p["hold_now"], p["hold_src"] = total, "form4"
        # a proxy newer than the last Form 4 anchor wins (rolled forward through later trades)
        if p["proxy"] and p["proxy"].get("shares") is not None and rec and (latest_anchor is None or rec > latest_anchor):
            later = [t for t in p["txns"] if t["_d"] > rec]
            p["hold_now"], p["hold_src"] = max(roll(float(p["proxy"]["shares"]), later), 0), "proxy"

    # proxy-only insiders (no trades) still count toward total insider ownership
    for nm, h in proxy_by_name.items():
        if not any(norm_name(p["name"]) == nm for p in people.values()):
            people["proxy:" + nm] = {"key": "proxy:" + nm, "name": h["name"], "role": h.get("role", "Director/Officer"),
                                     "group": role_group(h.get("role", "officer")), "txns": [], "proxy": h,
                                     "hold_now": h.get("shares"), "hold_src": "proxy", "departed": gone.get(nm)}

    # ---------- windows ----------
    def window_stats(p, days):
        start = asof - timedelta(days=days)
        sells = [t for t in p["txns"] if t["type"] in SELL and start < t["_d"] <= asof]
        buys = [t for t in p["txns"] if t["type"] == "buy" and start < t["_d"] <= asof]
        bsh = sum(t["shares"] for t in buys)
        b10 = sum(t.get("value") or 0 for t in buys if t.get("is_10b5"))
        sh = sum(t["shares"] for t in sells)
        val = sum(t.get("value") or 0 for t in sells)
        v10 = sum(t.get("value") or 0 for t in sells if t.get("is_10b5"))
        base, base_src = None, None
        if sells:
            by_ent = defaultdict(list)
            for t in sells:
                by_ent[t.get("entity") or "direct"].append(t)
            parts, ok = 0.0, True
            for trs in by_ent.values():
                q = trs[0].get("pct_of_holdings")
                if q:
                    parts += trs[0]["shares"] / (abs(q) / 100.0)
                else:
                    ok = False
            if parts and ok:
                base, base_src = parts, "form4"
        if base is None and p.get("hold_now") is not None:
            base, base_src = p["hold_now"] + sh, p["hold_src"]  # holdings now + what was sold
        if base is not None and sh > base:                     # can't sell more than was held: baseline incomplete
            base, base_src = (p.get("hold_now") or 0) + sh, "hold_now+sold"
        return {"shares": sh, "value": round(val), "value_10b5": round(v10), "n_trades": len(sells),
                "buy_value": round(sum(t.get("value") or 0 for t in buys)), "buy_value_10b5": round(b10),
                "buy_shares": bsh, "n_buys": len(buys),
                "pct_bought": pct(bsh, (p.get("hold_now") or 0) - bsh) if (p.get("hold_now") or 0) > bsh else None,
                "baseline": round(base) if base is not None else None, "baseline_src": base_src,
                "pct_holdings": pct(sh, base) if base else None}

    for p in people.values():
        p["w"] = {k: window_stats(p, v) for k, v in WINDOWS.items()}

    current = [p for p in people.values() if not p.get("departed")]
    former = [p for p in people.values() if p.get("departed")]
    windows = {}
    for k in WINDOWS:
        rows = [p["w"][k] for p in current]
        sold = sum(r["shares"] for r in rows)
        val = sum(r["value"] for r in rows)
        base_all = sum(r["baseline"] for r in rows if r["baseline"])
        sellers = [p for p in current if p["w"][k]["shares"] > 0]
        base_sellers = sum(p["w"][k]["baseline"] or 0 for p in sellers)
        by_group = defaultdict(lambda: {"shares": 0, "value": 0})
        for p in current:
            by_group[p["group"]]["shares"] += p["w"][k]["shares"]
            by_group[p["group"]]["value"] += p["w"][k]["value"]
        v10 = sum(r["value_10b5"] for r in rows)
        windows[k] = {
            "sellers": len(sellers), "shares_sold": sold, "value_sold": val,
            "pct_total_insider_holdings": pct(sold, base_all),
            "pct_sellers_holdings": pct(sold, base_sellers),
            "pct_proxy_beneficial": pct(sold, proxy.get("group_beneficial")),
            "pct_shares_out": pct(sold, so, 3),
            "pct_10b5": pct(v10, val),
            "discretionary_value": val - v10,
            "buy_value": sum(r["buy_value"] for r in rows),
            "buy_value_10b5": sum(r["buy_value_10b5"] for r in rows),
            "buy_value_discretionary": sum(r["buy_value"] - r["buy_value_10b5"] for r in rows),
            "buyers": sum(1 for r in rows if r["n_buys"]),
            "buy_shares": sum(r["buy_shares"] for r in rows),
            "by_group": dict(by_group),
            "former_insiders_value": sum(p["w"][k]["value"] for p in former),
            "former_insiders_shares": sum(p["w"][k]["shares"] for p in former),
        }
    # ---------- stake at the proxy, vests, trend ----------
    vests = inp.get("vests") or []
    group_vested = sum(float(h.get("shares") or 0) for h in proxy.get("holders", []))
    group_total = sum(float(h.get("shares") or 0) + float(h.get("unvested_rsu") or 0) + float(h.get("unvested_psu") or 0)
                      for h in proxy.get("holders", []))
    for p in people.values():
        h = p.get("proxy") or {}
        v = float(h.get("shares") or 0)
        tot = v + float(h.get("unvested_rsu") or 0) + float(h.get("unvested_psu") or 0)
        p["stake"] = {"vested": round(v), "unvested_rsu": round(float(h.get("unvested_rsu") or 0)),
                      "unvested_psu": round(float(h.get("unvested_psu") or 0)), "total": round(tot)}
        p["vw"] = {}
        for k, days in WINDOWS.items():
            start = asof - timedelta(days=days)
            vs = sum(float(x["shares"]) for x in vests if norm_name(x.get("insider")) == norm_name(p["name"]) and start < d(x["date"]) <= asof)
            w = p["w"][k]
            p["vw"][k] = {"vested_in_window": round(vs),
                          "pct_vested_sold": pct(w["shares"], v) if v else None,
                          "pct_vested_bought": pct(w["buy_shares"], v) if v else None,
                          "pct_total_sold": pct(w["shares"], tot) if tot else None}
        # trend: monthly shares sold, 24M
        months = defaultdict(float)
        for t in p["txns"]:
            if t["type"] in SELL and t["_d"] > asof - timedelta(days=730):
                months[(t["_d"].year, t["_d"].month)] += t["shares"]
        def mon_back(n):
            y, m = asof.year, asof.month - n
            while m <= 0:
                y, m = y - 1, m + 12
            return (y, m)
        last3 = [months.get(mon_back(i), 0) for i in range(0, 3)]
        prior12 = [months.get(mon_back(i), 0) for i in range(3, 15)]
        a3, a12 = sum(last3) / 3, sum(prior12) / 12
        sold_days = [t["_d"] for t in p["txns"] if t["type"] in SELL]
        if not any(prior12) and not any(last3):
            tr = "none"
        elif sum(1 for x in prior12 if x) >= 3 and sold_days and (asof - max(sold_days)).days > 90:
            tr = "stopped"
        elif a12 and a3 >= 2 * a12 or (not a12 and a3):
            tr = "accelerating"
        elif a12 and a3 <= 0.5 * a12:
            tr = "slowing"
        else:
            tr = "routine"
        p["trend"] = {"tag": tr, "last3m_monthly": round(a3), "prior12m_monthly": round(a12),
                      "monthly": {f"{y}-{m:02d}": round(months[(y, m)]) for (y, m) in sorted(months)}}
    for k in WINDOWS:
        start = asof - timedelta(days=WINDOWS[k])
        sold = windows[k]["shares_sold"]
        windows[k]["vested_in_window"] = round(sum(float(x["shares"]) for x in vests if start < d(x["date"]) <= asof))
        windows[k]["pct_vested_stake"] = pct(sold, group_vested)
        windows[k]["pct_total_stake"] = pct(sold, group_total)
    if not proxy.get("holders"):
        notes.append("Proxy holders missing: stake columns are blank.")

    # ---------- top insiders ----------
    def importance(p):
        r = str(p.get("role") or "").lower()
        tier = 0 if (r == "ceo" or "chief executive" in r) else 1 if (r == "cfo" or "chief financial" in r) else 2
        traded = sum(t.get("value") or 0 for t in p["txns"]
                     if t["type"] in SELL | {"buy"} and t["_d"] >= asof - timedelta(days=RATING_DAYS))
        last_px = px.vals[-1] if px.vals else 0
        return (tier, -(traded + (p.get("hold_now") or 0) * last_px))
    forced = [norm_name(n) for n in inp.get("top_insiders") or []]
    pool = sorted(current, key=importance)
    top = [p for f in forced for p in pool if norm_name(p["name"]) == f]
    top += [p for p in pool if p not in top][:max(0, TOP_N - len(top))]

    if not proxy:
        notes.append("Proxy not read: the % of beneficial ownership column is blank and non-trading insiders are missing from total insider holdings.")

    # ---------- patterns ----------
    patterns = []

    def add(tag, sev, who, text, when=None):
        patterns.append({"tag": tag, "sev": sev, "insider": who, "text": text,
                         "date": str(when) if when else None, "src": "Computed"})

    y1 = asof - timedelta(days=365)
    data_start = d(inp.get("data_start")) or (txns[0]["_d"] if txns else None)
    for p in people.values():
        name = p["name"]
        sales12 = [t for t in p["txns"] if t["type"] in SELL and y1 < t["_d"] <= asof]
        w3, w12 = p["w"]["3M"], p["w"]["12M"]
        # cessation (trade cadence)
        sale_days = sorted({t["_d"] for t in sales12})
        if len(sale_days) >= 4 and (p.get("hold_now") or 0) > 0:
            gaps = [(b - a).days for a, b in zip(sale_days, sale_days[1:])]
            usual = statistics.median(gaps)
            since = (asof - sale_days[-1]).days
            done_plan = any((norm_name(pl.get("insider")) == norm_name(name) or str(pl.get("insider_id")) == p["key"])
                            and float(pl.get("shares_transacted") or 0) > 0 and float(pl.get("shares_remaining") or 0) <= 0
                            and d(pl.get("terminated_date") or pl.get("end_date")) and d(pl.get("terminated_date") or pl.get("end_date")) >= sale_days[-1] - timedelta(days=7)
                            for pl in plans)
            if since > max(60, 2 * usual) and not done_plan:     # a plan that simply ran out is not a cessation
                add("cessation", "high", name, f"{name} sold on {len(sale_days)} days in the prior 12M (usual gap {usual:.0f}d) but has not sold for {since} days.", sale_days[-1])
        # acceleration / deceleration on shares
        prior9 = (w12["shares"] - w3["shares"]) / 9.0
        run3 = w3["shares"] / 3.0
        ceased = any(x["tag"] == "cessation" and x["insider"] == name for x in patterns)
        if prior9 > 0 and run3 >= 2 * prior9 and (w3["pct_holdings"] or 0) >= 1:
            add("acceleration", "high", name, f"{name}'s 3M selling ran {run3 / prior9:.1f}x the prior 9M monthly pace.")
        elif (prior9 > 0 and w12["shares"] and run3 <= 0.5 * prior9 and not ceased
              and len({t["_d"] for t in sales12 if t["_d"] <= asof - timedelta(days=91)}) >= 3):
            add("deceleration", "medium", name, f"{name}'s 3M selling ran {run3 / prior9:.1f}x the prior 9M monthly pace.")
        # large % sales
        if (w3["pct_holdings"] or 0) >= 10:
            add("large_pct_3m", "high", name, f"{name} sold {w3['pct_holdings']:.1f}% of holdings in 3M.")
        elif (w12["pct_holdings"] or 0) >= 20:
            add("large_pct_12m", "medium", name, f"{name} sold {w12['pct_holdings']:.1f}% of holdings in 12M.")
        # option skimming vs core stake selling (12M)
        if sales12:
            ex_days = defaultdict(float)
            for t in p["txns"]:
                if t["type"] == "exercise" and y1 < t["_d"] <= asof:
                    ex_days[t["_d"]] += t["shares"]
            skim = 0.0
            for t in sales12:
                if t["type"] == "exercise_sell":
                    skim += t["shares"]
                elif ex_days.get(t["_d"]):
                    take = min(ex_days[t["_d"]], t["shares"])
                    skim += take
                    ex_days[t["_d"]] -= take
            sold = sum(t["shares"] for t in sales12)
            core = sold - skim
            base = w12["baseline"]
            p["skim_share"] = pct(skim, sold)
            if sold and skim / sold >= 0.8 and (not base or core / base < 0.05):
                add("option_skimming", "low", name, f"{name}: {skim / sold:.0%} of 12M sales were exercised options sold the same day; the underlying stake is roughly unchanged.")
            elif base and core / base >= 0.05 and not any(x["tag"].startswith("large_pct") and x["insider"] == name for x in patterns):
                add("core_stake_selling", "medium", name, f"{name} cut the pre-existing stake by {100 * core / base:.1f}% in 12M (sales beyond option exercises).")
        # first sale in 2+ years
        if sales12 and data_start:
            first12 = sales12[0]["_d"]
            lookback = first12 - timedelta(days=730)
            prior = [t for t in p["txns"] if t["type"] in SELL and lookback <= t["_d"] < first12]
            if not prior and data_start <= lookback:     # only claim it when the data covers the 2 years
                add("first_sale_2y", "medium", name, f"{name} sold on {first12}, the first sale in 2+ years.", first12)
        # discretionary officer sales, last 90 days
        if p["group"] == "officer":
            disc90 = [t for t in p["txns"] if t["type"] in SELL and not t.get("is_10b5") and asof - timedelta(days=90) < t["_d"] <= asof]
            if disc90:
                v = sum(t.get("value") or 0 for t in disc90)
                add("discretionary_officer_sale", "high", name, f"{name} sold ${v / 1e6:.1f}M outside a 10b5-1 plan in the last 90 days.", disc90[-1]["_d"])
        # open-market buys
        buys = [t for t in p["txns"] if t["type"] == "buy" and y1 < t["_d"] <= asof]
        if buys:
            v = sum(t.get("value") or 0 for t in buys)
            v10 = sum(t.get("value") or 0 for t in buys if t.get("is_10b5"))
            how = "under a 10b5-1 plan" if v10 >= v else "outside a 10b5-1 plan" if not v10 else f"(${v10 / 1e6:.2f}M under a 10b5-1 plan)"
            add("open_market_buy", "high" if v10 < v else "medium", name, f"{name} bought ${v / 1e6:.2f}M in the open market in 12M {how}.", buys[-1]["_d"])
        # pending Form 144
        for t in p["txns"]:
            if t["type"] == "proposed_sale" and asof - timedelta(days=90) < t["_d"] <= asof:
                done = any(u["type"] in SELL and t["_d"] <= u["_d"] <= t["_d"] + timedelta(days=21) for u in p["txns"])
                if not done:
                    state = "pending" if (asof - t["_d"]).days <= 21 else "not executed within 3 weeks"
                    add("form144_pending", "medium", name, f"{name} filed a Form 144 for {t['shares']:,.0f} shares on {t['_d']} ({state}).", t["_d"])

    pending144 = 0
    for p in people.values():
        un = [t for t in p["txns"] if t["type"] == "proposed_sale" and y1 < t["_d"] <= asof
              and not any(u["type"] in SELL and t["_d"] <= u["_d"] <= t["_d"] + timedelta(days=21) for u in p["txns"])]
        pending144 += sum(t["shares"] for t in un if (asof - t["_d"]).days <= 90)
        if len(un) >= 2:
            add("form144_recurring_unmatched", "medium", p["name"], f"{p['name']}: {len(un)} Form 144s in 12M with no matching Form 4 (possibly a non-reporting affiliate or trust); treated as pending supply, not counted as sales.", un[-1]["_d"])
    for k in windows:
        windows[k]["pending_144_shares_90d"] = pending144

    # cluster: 3+ insiders selling outside plans within 30 days
    disc = sorted((t["_d"], str(t.get("insider_id") or norm_name(t["insider"])), t["insider"])
                  for t in txns if t["type"] in SELL and not t.get("is_10b5") and y1 < t["_d"] <= asof)
    seen_until = None
    for i, (day, _, _) in enumerate(disc):
        if seen_until and day <= seen_until:
            continue
        inwin = {k: n for dd, k, n in disc[i:] if dd <= day + timedelta(days=30)}
        if len(inwin) >= 3:
            add("cluster", "high", ", ".join(sorted(inwin.values())), f"{len(inwin)} insiders sold outside plans between {day} and {day + timedelta(days=30)}.", day)
            seen_until = day + timedelta(days=30)

    # ---------- plans ----------
    plan_rows = []
    overhang_total = 0
    for pl in plans:
        if str(pl.get("plan_type", "Sell")).lower() != "sell":
            continue
        end = d(pl.get("end_date"))
        term = d(pl.get("terminated_date"))
        status_raw = (pl.get("terminated_type") or pl.get("status") or "").strip()
        traded = float(pl.get("shares_transacted") or 0)
        never = status_raw.lower().startswith("termin") and traded == 0
        active = not status_raw and end and end >= asof
        left = max(float(pl.get("shares_remaining") or 0), 0) if active else 0
        who = pl.get("insider")
        p = people.get(str(pl.get("insider_id"))) or next((x for x in people.values() if norm_name(x["name"]) == norm_name(who)), None)
        hold = (p or {}).get("hold_now")
        if active:
            overhang_total += left
            if p is not None:
                p["plan_left"] = p.get("plan_left", 0) + left
        early = bool(term and end and term < end and status_raw.lower().startswith("termin") and not never)
        row = {"plan_id": str(pl.get("plan_id")), "insider": who, "adopted": pl.get("adoption_date"),
               "start": pl.get("start_date"), "end": pl.get("end_date"), "max_shares": pl.get("max_shares"),
               "sold": traded, "left": left, "status": "active" if active else (status_raw or "ended"),
               "terminated_early": early, "never_activated": never,
               "left_pct_holdings": pct(left, hold) if active and hold else None}
        if (d(pl.get("adoption_date")) and d(pl.get("adoption_date")) > asof - timedelta(days=365)) or active or (term and term > y1) or (end and end > y1):
            plan_rows.append(row)
        adopted = d(pl.get("adoption_date"))
        if adopted and adopted > asof - timedelta(days=182) and not never:
            mx = float(pl.get("max_shares") or 0)
            add("new_plan", "medium", who, f"{who} adopted a 10b5-1 plan on {adopted} for up to {mx:,.0f} shares" + (f" ({pct(mx, hold):.1f}% of holdings)." if hold else "."), adopted)
        if active and left > 0 and p is not None:
            plan_sales = sorted({t["_d"] for t in p["txns"] if t["type"] in SELL and t.get("is_10b5")
                                 and (not t.get("plan_id") or str(t.get("plan_id")) == str(pl.get("plan_id")))})
            if len(plan_sales) >= 3:
                gaps = [(b - a).days for a, b in zip(plan_sales, plan_sales[1:])]
                usual = statistics.median(gaps)
                since = (asof - plan_sales[-1]).days
                if since > max(45, 2 * usual):
                    add("plan_sales_missed", "high", who, f"{who} has {left:,.0f} shares left on an active plan but no plan sale for {since} days (usual gap {usual:.0f}d): likely a price limit not being hit.", plan_sales[-1])
        fin = term or end
        if traded > 0 and float(pl.get("shares_remaining") or 0) <= 0 and fin and asof - timedelta(days=182) < fin <= asof + timedelta(days=366):
            add("plan_fully_used", "low", who, f"{who} sold the full {traded:,.0f} shares allowed under the plan adopted {pl.get('adoption_date')}.", min(fin, asof))
        if early and term > y1:
            add("plan_terminated_early", "high", who, f"{who} terminated a 10b5-1 plan early on {term} (scheduled end {end}).", term)
        ended = term or end
        if not active and not never and ended and asof - timedelta(days=182) < ended <= asof:
            newer = [q for q in plans if norm_name(q.get("insider")) == norm_name(who) and d(q.get("adoption_date")) and d(q.get("adoption_date")) > (adopted or date.min) and str(q.get("plan_id")) != str(pl.get("plan_id"))]
            if not newer:
                add("plan_ended_no_new_plan", "medium", who, f"{who}'s 10b5-1 plan ended {ended} ({status_raw or 'expired'}) and no new plan is disclosed.", ended)
    if overhang_total:
        add("plan_overhang", "medium", "All insiders", f"{overhang_total:,.0f} shares remain unsold under active 10b5-1 plans" + (f" ({pct(overhang_total, so):.2f}% of shares outstanding)." if so else "."))

    # ---------- intelligence rating ----------
    def fwd6(day):
        """Stock return over the next 126 trading days, absolute and vs the benchmark."""
        i = px.idx_on_or_after(day)
        if i is None or i + H6 >= len(px.vals):
            return None, None
        r = px.vals[i + H6] / px.vals[i] - 1
        x = None
        if bx.dates:
            b0, b1 = bx.val_on_or_before(px.dates[i]), bx.val_on_or_before(px.dates[i + H6])
            if b0 and b1:
                x = r - (b1 / b0 - 1)
        return r, x

    def episodes(trs, kind):
        out, last = [], None
        for t in trs:
            if last is None or (t["_d"] - last).days > EPISODE_GAP:
                out.append({"date": t["_d"], "kind": kind, "value": t.get("value") or 0})
            else:
                out[-1]["value"] += t.get("value") or 0
            last = t["_d"]
        return out

    def score_side(evs, sign):
        """sign=-1 for sells (smart if the stock fell), +1 for buys (smart if it rose)."""
        sc = [e for e in evs if e["r6"] is not None]
        n = len(sc)
        if not n:
            return None, None, 0, None, None
        hit = sum(1 for e in sc if sign * e["r6"] > 0) / n
        avg = statistics.mean(e["r6"] for e in sc)
        xs = [e["x6"] for e in sc if e["x6"] is not None]
        if n < 2:
            return None, round(100 * hit), n, round(100 * avg, 1), round(100 * statistics.mean(xs), 1) if xs else None
        signal = 0.5 * (2 * hit - 1) + 0.5 * math.tanh(sign * avg / 0.25)
        score = round(max(1.0, min(10.0, 5.5 + 4.5 * signal * n / (n + 3))), 1)
        return score, round(100 * hit), n, round(100 * avg, 1), round(100 * statistics.mean(xs), 1) if xs else None

    def label(score, side):
        if score is None:
            return "insufficient history"
        good = "smart seller" if side == "sell" else "smart buyer"
        bad = "sells before the stock rises" if side == "sell" else "buys before the stock falls"
        return good if score >= 7.5 else "somewhat " + good if score >= 5.5 else "no edge" if score >= 3.5 else bad

    ratings = []
    hist_start = asof - timedelta(days=RATING_DAYS)
    for p in top:
        hist = [t for t in p["txns"] if t["_d"] >= hist_start]
        sells = episodes([t for t in hist if t["type"] in SELL and not t.get("is_10b5")], "discretionary sale")
        for pl in plans:
            if (str(pl.get("insider_id")) == p["key"] or norm_name(pl.get("insider")) == norm_name(p["name"])) \
                    and str(pl.get("plan_type", "Sell")).lower() == "sell" and d(pl.get("adoption_date")) \
                    and d(pl.get("adoption_date")) >= hist_start \
                    and (float(pl.get("shares_transacted") or 0) > 0 or not (pl.get("terminated_type") or pl.get("status"))):
                sells.append({"date": d(pl["adoption_date"]), "kind": "10b5-1 plan adopted", "value": None})
        months = defaultdict(lambda: {"value": 0, "date": None})
        for t in hist:
            if t["type"] in SELL and t.get("is_10b5"):
                m = months[(t["_d"].year, t["_d"].month)]
                m["value"] += t.get("value") or 0
                m["date"] = m["date"] or t["_d"]
        sells += [{"date": m["date"], "kind": "10b5-1 sales (month)", "value": m["value"]} for m in months.values()]
        buys = episodes([t for t in hist if t["type"] == "buy"], "open-market buy")
        last_px = px.vals[-1] if px.vals else None
        for e in sells + buys:
            e["r6"], e["x6"] = fwd6(e["date"])
            e["rtd"] = None
            if e["r6"] is None and last_px:
                i = px.idx_on_or_after(e["date"])
                if i is not None:
                    e["rtd"] = last_px / px.vals[i] - 1
        s_score, s_hit, s_n, s_avg, s_x = score_side(sells, -1)
        b_score, b_hit, b_n, b_avg, b_x = score_side(buys, +1)
        disc = [e for e in sells if e["kind"] == "discretionary sale" and e["r6"] is not None]
        d_hit = round(100 * sum(1 for e in disc if e["r6"] < 0) / len(disc)) if disc else None
        scored = [(v, n) for v, n in ((s_score, s_n), (b_score, b_n)) if v is not None]
        overall = round(sum(v * n for v, n in scored) / sum(n for _, n in scored), 1) if scored else None
        p["rating"], p["rating_n"] = overall, s_n + b_n
        p["rating_label"] = label(s_score, "sell") if s_n >= b_n else label(b_score, "buy")
        ratings.append({"insider": p["name"], "role": p["role"], "rating": overall,
                        "sell": {"rating": s_score, "label": label(s_score, "sell"), "n": s_n, "hit_rate": s_hit,
                                 "avg_6m": s_avg, "avg_6m_vs_bench": s_x, "pending": sum(1 for e in sells if e["r6"] is None),
                                 "discretionary_n": len(disc), "discretionary_hit_rate": d_hit,
                                 "pending_avg_to_date": round(100 * statistics.mean(e["rtd"] for e in sells if e["rtd"] is not None), 1) if any(e["rtd"] is not None for e in sells) else None},
                        "buy": {"rating": b_score, "label": label(b_score, "buy"), "n": b_n, "hit_rate": b_hit,
                                "avg_6m": b_avg, "avg_6m_vs_bench": b_x, "pending": sum(1 for e in buys if e["r6"] is None)},
                        "bench": inp.get("bench_name") if bx.dates else None,
                        "events": [{"date": str(e["date"]), "kind": e["kind"],
                                    "value": round(e["value"]) if e["value"] else None,
                                    "r6": round(100 * e["r6"], 1) if e["r6"] is not None else None,
                                    "x6": round(100 * e["x6"], 1) if e["x6"] is not None else None,
                                    "to_date": round(100 * e["rtd"], 1) if e.get("rtd") is not None else None}
                                   for e in sorted(sells + buys, key=lambda e: e["date"], reverse=True)]})
    ratings.sort(key=lambda r: (r["rating"] is None, -(r["rating"] or 0)))
    if not bx.dates:
        notes.append("No benchmark prices: the vs-benchmark column is blank (ratings use the stock's own 6M return either way).")

    # ---------- per-insider table ----------
    tags = defaultdict(list)
    for pt in patterns:
        for nm in str(pt["insider"]).split(", "):
            tags[norm_name(nm)].append(pt["tag"])
    ins_rows = []
    for p in top:
        w = p["w"]
        ins_rows.append({"name": p["name"], "role": p["role"], "group": p["group"],
                         "hold_now": round(p["hold_now"]) if p.get("hold_now") is not None else None, "hold_src": p.get("hold_src"),
                         "pct": {k: w[k]["pct_holdings"] for k in WINDOWS},
                         "shares": {k: w[k]["shares"] for k in WINDOWS},
                         "value": {k: w[k]["value"] for k in WINDOWS},
                         "pct_10b5_12m": pct(w["12M"]["value_10b5"], w["12M"]["value"]),
                         "buy_value": {k: w[k]["buy_value"] for k in WINDOWS},
                         "buy_value_10b5": {k: w[k]["buy_value_10b5"] for k in WINDOWS},
                         "stake": p.get("stake"), "vw": p.get("vw"), "trend": p.get("trend"),
                         "buy_shares": {k: w[k]["buy_shares"] for k in WINDOWS},
                         "plan_left": round(p.get("plan_left", 0)),
                         "skim_share": p.get("skim_share"),
                         "tags": sorted(set(tags.get(norm_name(p["name"]), []))),
                         "rating": p.get("rating"), "rating_n": p.get("rating_n"), "rating_label": p.get("rating_label")})
    rest = [p for p in current if p not in top and (p["w"]["12M"]["shares"] or p["w"]["12M"]["buy_value"])]
    if rest:
        ins_rows.append({"name": f"Other insiders ({len(rest)})", "role": "", "group": "other", "hold_now": None, "hold_src": None,
                         "pct": {k: pct(sum(p["w"][k]["shares"] for p in rest), sum(p["w"][k]["baseline"] or 0 for p in rest)) for k in WINDOWS},
                         "shares": {k: sum(p["w"][k]["shares"] for p in rest) for k in WINDOWS},
                         "value": {k: sum(p["w"][k]["value"] for p in rest) for k in WINDOWS},
                         "pct_10b5_12m": pct(sum(p["w"]["12M"]["value_10b5"] for p in rest), sum(p["w"]["12M"]["value"] for p in rest)),
                         "plan_left": round(sum(p.get("plan_left", 0) for p in rest)), "skim_share": None, "tags": [],
                         "rating": None, "rating_n": None, "rating_label": None})
    fsold = [p for p in former if p["w"]["12M"]["shares"] or any(t["type"] == "proposed_sale" for t in p["txns"])]
    if fsold:
        ins_rows.append({"name": f"Former insiders ({len(fsold)})", "role": "; ".join(f"{p['name']} left {p['departed']}" for p in fsold),
                         "group": "former", "hold_now": None, "hold_src": None,
                         "pct": {k: None for k in WINDOWS},
                         "shares": {k: sum(p["w"][k]["shares"] for p in fsold) for k in WINDOWS},
                         "value": {k: sum(p["w"][k]["value"] for p in fsold) for k in WINDOWS},
                         "pct_10b5_12m": None, "plan_left": 0, "skim_share": None, "tags": ["not in totals"],
                         "rating": None, "rating_n": None, "rating_label": None})
    for sp in inp.get("source_patterns") or []:
        if any(x["tag"] == sp.get("tag") and norm_name(x["insider"]) == norm_name(sp.get("insider")) and x.get("date") == sp.get("date") and x.get("src") == sp.get("src") for x in patterns):
            continue
        same = next((x for x in patterns if x["src"].startswith("Computed") and x["tag"] == sp.get("tag")
                     and norm_name(x["insider"]) == norm_name(sp.get("insider"))), None)
        if same:                                   # the source confirms a computed flag: one line, both labels
            lab = sp.get("src") or "Source"
            if lab not in same["src"].split(" + "):
                same["src"] = same["src"] + " + " + lab
            continue
        patterns.append({"tag": sp.get("tag") or "source_flag", "sev": sp.get("sev") or "medium", "insider": sp.get("insider") or "Company",
                         "text": sp.get("text") or "", "date": sp.get("date"), "src": sp.get("src") or "Source"})
    keep = {norm_name(p["name"]) for p in top} | {norm_name(p["name"]) for p in fsold} | {norm_name("Company"), norm_name("All insiders")}
    patterns = [pt for pt in patterns if pt["tag"] == "cluster" or norm_name(pt["insider"]) in keep]
    for r in ins_rows:
        if r["group"] not in ("other", "former"):
            r["tags"] = sorted(set(r["tags"]) | {pt["tag"] for pt in patterns if norm_name(pt["insider"]) == norm_name(r["name"])})

    canary_only = [t for t in txns if t.get("source") == "canary_only" and t["type"] in SELL and t["_d"] > y1]
    if canary_only:
        notes.append(f"{len(canary_only)} sale(s) worth ${sum(t.get('value') or 0 for t in canary_only) / 1e6:.1f}M came only from Canary (not in InsiderScore).")

    sev_rank = {"high": 0, "medium": 1, "low": 2}
    patterns.sort(key=lambda x: x["date"] or "", reverse=True)             # newest first within severity
    patterns.sort(key=lambda x: sev_rank.get(x["sev"], 3))

    reports = sorted(inp.get("source_reports") or [], key=lambda r: r.get("date") or "", reverse=True)
    lab = {"sale": "Sell", "exercise_sell": "Exercise & sell", "buy": "Buy", "proposed_sale": "Form 144", "gift": "Gift"}
    topn = {norm_name(p["name"]) for p in top}
    trade_rows = [{"insider": t["insider"], "date": str(t["_d"]), "kind": lab[t["type"]], "shares": round(t["shares"]),
                   "price": round(t["value"] / t["shares"], 2) if t.get("value") and t["shares"] else None,
                   "value": round(t.get("value") or 0), "plan": "10b5-1" if t.get("is_10b5") else "Open market",
                   "src": t.get("source")}
                  for t in sorted(txns, key=lambda t: t["_d"], reverse=True)
                  if t["type"] in lab and t["_d"] > asof - timedelta(days=366) and norm_name(t["insider"]) in topn]
    vest_rows = [{"insider": x["insider"], "date": x["date"], "kind": x.get("kind", "vest"), "shares": round(float(x["shares"]))}
                 for x in vests if d(x["date"]) > asof - timedelta(days=366)]
    out = {"ticker": inp["ticker"], "asof": inp["asof"], "proxy_filed": proxy.get("filed"), "proxy_record_date": proxy.get("record_date"),
           "reports": reports, "windows": windows, "insiders": ins_rows, "trades": trade_rows, "vests": vest_rows,
           "patterns": patterns, "plans": plan_rows, "ratings": ratings, "notes": notes}
    out["artifact_doc"] = {k: out[k] for k in out}
    json.dump(out, sys.stdout, indent=1, default=str)


if __name__ == "__main__":
    main(sys.argv[1])

#!/usr/bin/env python3
"""Compute chart signals from FactSet_GlobalPrices daily price files (fields price, volume; USD).

Mirrors what Bobby's Bloomberg chart packs show: last price vs the 20/50/150-day simple moving
averages, the 52-week high and low, and volume. Charts never create an idea; these signals are an
overlay and a tiebreaker (see SKILL.md Step 4b).

Input: one or more saved FactSet result files ({"data":[{requestId,date,price,volume},...]}).
Optional --charts charts.json (from chart_tickers.py) to attach each name's chart pack(s) and to rank
it against the median of its pack (relative strength; n/a unless 5+ names from that pack were priced).
Optional --themes chart_prescreen.json (from comps_lookup.py) to label packs by subsector theme.
Prices are FactSet USD closes, so % off the 52w high can differ from the comps sheet (Bloomberg, local
listing); the Technicals line uses this script's figure, the Numbers line the sheet's.

Output JSON per requestId:
  last, date, sma20, sma50, sma150, pct_vs_sma20/50/150, stack, pct_off_52w_high, pct_above_52w_low,
  ret_1m, ret_3m, vol_ratio (20d avg / 90d avg volume), rs_vs_pack_3m, setup, setup_dir (+1/0/-1), line
Units: percent points. Nulls where history is too short (<150 sessions -> no sma150, setup "Short history").

Usage: python technicals.py <factset_file> [...] [--charts charts.json] --out tech.json
"""
import json, statistics as st, sys


def load(paths):
    series = {}
    for p in paths:
        raw = open(p, encoding="utf-8").read()
        try:
            obj = json.loads(raw)
        except json.JSONDecodeError:
            obj = json.loads(raw[raw.index("{"):raw.rindex("}") + 1])
        for r in obj.get("data", []):
            if r.get("price") is None:
                continue
            series.setdefault(r["requestId"], []).append((r["date"], float(r["price"]), r.get("volume") or 0))
    for k in series:
        series[k].sort()
        dedup = {}
        for d, p, v in series[k]:
            dedup[d] = (d, p, v)
        series[k] = list(dedup.values())
    return series


def sma(xs, n):
    return sum(xs[-n:]) / n if len(xs) >= n else None


def pct(a, b):
    return None if a is None or b in (None, 0) else round((a / b - 1) * 100, 1)


def ret(px, n):
    return pct(px[-1], px[-1 - n]) if len(px) > n else None


def classify(t):
    p, s20, s50, s150 = t["last"], t["sma20"], t["sma50"], t["sma150"]
    off_hi, v = t["pct_off_52w_high"], t["vol_ratio"] or 0
    if s150 is None:
        return "Short history", 0
    if off_hi is not None and off_hi >= -2 and p > s50 > s150 and v >= 1.3:
        return "Breakout to 52w high on volume", 1
    if p > s20 > s50 > s150:
        if t["pct_vs_sma50"] is not None and t["pct_vs_sma50"] > 25:
            return "Uptrend, extended (>25% above 50d)", 1
        if off_hi is not None and off_hi < -30:
            return f"Recovery uptrend (P>20>50>150, still {off_hi:.0f}% off high)", 1
        return "Uptrend (P>20>50>150)", 1
    if s50 > s150 and p < s50 and p > s150:
        return "Pullback in uptrend (below 50d, above 150d)", 0
    if p < s20 < s50 < s150:
        if off_hi is not None and off_hi < -40 and p > s20 * 0.97 and t["ret_1m"] and t["ret_1m"] > 0:
            return "Downtrend, possibly basing (>40% off high, 1m up)", 0
        return "Downtrend (P<20<50<150)", -1
    if s50 < s150 and p > s50 and p > s20 and off_hi is not None and off_hi < -30:
        return "Turning up: reclaimed 50d after >30% drawdown", 1
    if s50 > s150 and p < s150:
        return "Broken: lost 150d in a former uptrend", -1
    return "Range / no clear trend", 0


def main():
    a = sys.argv[1:]
    def opt(name):
        nonlocal a
        if name in a:
            i = a.index(name); v = a[i + 1]; a = a[:i] + a[i + 2:]; return v
    out, charts, themes = opt("--out"), opt("--charts"), opt("--themes")
    series = load(a)
    res = {}
    for k, rows in series.items():
        px = [r[1] for r in rows]; vol = [r[2] for r in rows]
        last252 = px[-252:]
        t = {"date": rows[-1][0], "last": round(px[-1], 4), "sessions": len(px),
             "sma20": sma(px, 20), "sma50": sma(px, 50), "sma150": sma(px, 150)}
        for n in (20, 50, 150):
            t[f"pct_vs_sma{n}"] = pct(px[-1], t[f"sma{n}"])
        hi, lo = max(last252), min(last252)
        t["pct_off_52w_high"], t["pct_above_52w_low"] = pct(px[-1], hi), pct(px[-1], lo)
        t["ret_1m"], t["ret_3m"] = ret(px, 21), ret(px, 63)
        v20, v90 = sma(vol, 20), sma(vol, 90)
        t["vol_ratio"] = round(v20 / v90, 2) if v20 and v90 else None
        if t["sma150"]:
            order = sorted([("P", px[-1]), ("20", t["sma20"]), ("50", t["sma50"]), ("150", t["sma150"])],
                           key=lambda x: -x[1])
            t["stack"] = ">".join(x[0] for x in order)
        else:
            t["stack"] = None
        t["setup"], t["setup_dir"] = classify(t)
        res[k] = t
    if charts:
        cj = json.load(open(charts))
        theme = {}
        if themes:
            tj = json.load(open(themes))
            theme = tj.get("chart_prescreen", tj).get("pack_themes", {})
        pack_of = {}
        for p in cj["packs"]:
            label = theme.get(p["file"]) or " / ".join(x["bbg"].split()[0] for x in p["tickers"][:2])
            for x in p["tickers"]:
                if x["factset"]:
                    pack_of.setdefault(x["factset"], []).append(label)
        by_pack = {}
        for k, t in res.items():
            t["packs"] = pack_of.get(k, [])
            for lab in t["packs"]:
                if t["ret_3m"] is not None:
                    by_pack.setdefault(lab, []).append(t["ret_3m"])
        for k, t in res.items():
            meds = [st.median(by_pack[l]) for l in t.get("packs", []) if len(by_pack.get(l, [])) >= 5]
            t["rs_vs_pack_3m"] = round(t["ret_3m"] - meds[0], 1) if meds and t["ret_3m"] is not None else None
    for k, t in res.items():
        f = lambda x: "n/a" if x is None else f"{x:+.0f}%"
        rs = f" · 3m vs pack {f(t.get('rs_vs_pack_3m'))}" if t.get("rs_vs_pack_3m") is not None else ""
        if t.get("packs"):
            rs += f" · pack: {t['packs'][0]}"
        t["line"] = (f"{t['setup']} · vs 50d {f(t['pct_vs_sma50'])}, vs 150d {f(t['pct_vs_sma150'])} · "
                     f"{f(t['pct_off_52w_high'])} from 52w high · 3m {f(t['ret_3m'])}{rs} · "
                     f"vol {t['vol_ratio'] or 'n/a'}x 90d avg ({t['date']})")
        for n in (20, 50, 150):
            if t[f"sma{n}"] is not None:
                t[f"sma{n}"] = round(t[f"sma{n}"], 4)
    json.dump(res, open(out, "w") if out else sys.stdout, indent=1)
    print(f"names={len(res)}", file=sys.stderr)


if __name__ == "__main__":
    main()

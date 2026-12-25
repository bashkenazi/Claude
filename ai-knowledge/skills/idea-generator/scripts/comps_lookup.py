#!/usr/bin/env python3
"""Look up idea-generator names in the parsed Master Comps workbook (output of parse_comps.py).

Two jobs:
  1. Liquidity gate: 3-month ADV ($mm) straight from the sheet, for every name found.
  2. Numbers check: valuation, revisions, price and balance-sheet fields for the tiered names, plus the
     median of Bobby's own subsector group (the sheet's bold group rows) as the peer comparison.

Tickers can be plain ("NVDA"), Bloomberg ("5803 JT", "AIXA GY Equity") or FactSet ("5803-JP").
Names not found are listed under "missing"; get those from FactSet / Visible Alpha as before.

Also: --chart-prescreen charts.json [--focus T1,T2]  ->  chart-pack names in the sheet that look like a
setup worth confirming with prices. Long rules: near a 52w high with 30D up and EPS revisions not falling;
>40% off the high with 30D >= +10%. Short rules: within 10% of the high with CY27 EPS 4wk revisions <= -2%;
30D <= -15%, >25% off the high, revisions negative. Names in the same pack as a --focus ticker (this run's
ideas) rank first. Half the --cap (default 20) goes to each side. Packs are named by their most common comps
subsector group (pack_themes). Pack names not in the comps file are listed in not_in_comps.

Units follow parse_comps.py: percent points for *_PCT_CHG, perf_*, rev_gr, pct_off_52wk_high;
ADV in $mm; market cap in $bn; multiples raw.

Usage:
  python comps_lookup.py --wb wb.json --tickers NVDA,5803-JP,AIXA_GY --out comps_hits.json
  python comps_lookup.py --wb wb.json --chart-prescreen charts.json --out chart_prescreen.json
"""
import argparse, json, re, statistics as st

FDS_TO_BBG = {"US": "US", "CA": "CN", "DE": "GY", "FR": "FP", "NL": "NA", "JP": "JT", "KR": "KS",
              "TW": "TT", "HK": "HK", "CN": "CH", "IN": "IN", "GB": "LN", "CH": "SW", "SE": "SS",
              "FI": "FH", "IL": "IT", "IT": "IM", "ES": "SM", "DK": "DC", "NO": "NO", "SG": "SP", "AU": "AU"}
FIELDS = {
    "gics_sub_industry": "GICS_SUB_INDUSTRY_NAME", "px": "PX_LAST", "mkt_cap_bn": "mkt_cap", "adv_mm": "adv",
    "pe_cy27": "BEST_PE_RATIO@27BC", "pe_cy28": "BEST_PE_RATIO@28BC",
    "ev_sales_cy27": "BEST_CURRENT_EV_BEST_SALES@27BC", "ev_ebitda_cy27": "BEST_CUR_EV_TO_EBITDA@27BC",
    "rev_gr_cy27": "rev_gr@CY27", "rev_gr_cy28": "rev_gr@CY28",
    "eps_rev_1wk_cy27": "BEST_EPS_1WK_PCT_CHG@27BC", "eps_rev_4wk_cy27": "BEST_EPS_4WK_PCT_CHG@27BC",
    "eps_rev_3mo_cy26": "BEST_EPS_3MO_PCT_CHG@26BC",
    "sales_rev_4wk_cy27": "BEST_SALES_4WK_PCT_CHG@27BC", "sales_rev_3mo_cy26": "BEST_SALES_3MO_PCT_CHG@26BC",
    "perf_7d": "perf_7d", "perf_30d": "perf_30d", "perf_90d": "perf_90d", "perf_ytd": "perf_ytd",
    "pct_off_52w_high": "pct_off_52wk_high", "fcf_yield_t12": "T12_FCF_YIELD@Jul-05",
    "net_debt_ebitda": "NET_DEBT_EBITDA_ADJUSTED", "gross_margin": "GROSS_MARGIN_ADJUSTED",
    "ebit_margin": "EBIT_MARGIN_ADJUSTED",
}
PEER_FIELDS = ["pe_cy27", "ev_ebitda_cy27", "rev_gr_cy27", "eps_rev_4wk_cy27"]


EXCH_ALIAS = {"GR": "GY", "GF": "GY", "UN": "US", "UW": "US", "UQ": "US", "UR": "US", "UA": "US",
              "UP": "US", "CT": "CN", "KQ": "KS", "TO": "TT", "C1": "CH", "C2": "CH", "SE": "SW",
              "VX": "SW", "JP": "JT", "IB": "IN", "IS": "IN", "AT": "AU", "KP": "KS"}


def norm(t):
    t = norm_raw(t)
    parts = t.split()
    if len(parts) == 2 and parts[1] in EXCH_ALIAS:
        t = f"{parts[0]} {EXCH_ALIAS[parts[1]]}"
    return t


def norm_raw(t):
    t = t.strip().replace("_", " ")
    t = re.sub(r"\s+Equity$", "", t, flags=re.I)
    m = re.match(r"^([A-Z0-9.]+)-([A-Z]{2})$", t)
    if m:
        return f"{m.group(1)} {FDS_TO_BBG.get(m.group(2), m.group(2))}"
    return t.upper()


def build_index(rows):
    idx, by_root = {}, {}
    for r in rows:
        b = norm(r["bbg_ticker"])
        idx[b] = r
        root = b.split()[0]
        by_root.setdefault(root, []).append(r)
    return idx, by_root


def find(t, idx, by_root):
    n = norm(t)
    if n in idx:
        return idx[n]
    if " " not in n and n in by_root:
        cands = by_root[n]
        us = [r for r in cands if norm(r["bbg_ticker"]).endswith(" US")]
        return (us or cands)[0]
    return None


def extract(r):
    return {k: r.get(v) for k, v in FIELDS.items()}


def group_medians(rows):
    out = {}
    for r in rows:
        for g in r.get("groups", []):
            out.setdefault(g, []).append(extract(r))
    med = {}
    for g, xs in out.items():
        med[g] = {"n": len(xs)}
        for f in PEER_FIELDS:
            vals = [x[f] for x in xs if isinstance(x[f], (int, float))]  # numeric only
            med[g][f] = round(st.median(vals), 1) if len(vals) >= 3 else None
    return med


def pack_themes(cj, idx):
    """Name each chart pack by the most common comps subsector group among its names."""
    out = {}
    for p in cj["packs"]:
        counts = {}
        for x in p["tickers"]:
            r = idx.get(norm(x["bbg"]))
            for g in (r or {}).get("groups", []):
                counts[g] = counts.get(g, 0) + 1
        top = sorted(counts.items(), key=lambda kv: -kv[1])[:2]
        out[p["file"]] = " + ".join(g for g, _ in top) if top else " / ".join(
            x["bbg"].split()[0] for x in p["tickers"][:2])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wb", required=True)
    ap.add_argument("--tickers")
    ap.add_argument("--chart-prescreen")
    ap.add_argument("--cap", type=int, default=20)
    ap.add_argument("--focus", help="comma-separated tickers on this run's page; their packs rank first")
    ap.add_argument("--out")
    a = ap.parse_args()
    wb = json.load(open(a.wb))
    rows = wb["rows"]
    idx, by_root = build_index(rows)
    med = group_medians(rows)
    res = {}
    if a.tickers:
        hits, missing = {}, []
        for t in [x for x in a.tickers.split(",") if x.strip()]:
            r = find(t, idx, by_root)
            if not r:
                missing.append(t); continue
            d = extract(r)
            d["bbg"] = r["bbg_ticker"]; d["groups"] = r.get("groups", [])
            g = max(d["groups"], key=lambda g: med[g]["n"]) if d["groups"] else None
            d["peer_group"] = g
            d["peer_median"] = med.get(g)
            hits[t] = d
        res = {"hits": hits, "missing": missing}
    if a.chart_prescreen:
        cj = json.load(open(a.chart_prescreen))
        focus = {norm(t) for t in (a.focus or "").split(",") if t.strip()}
        focus_packs = {p["file"] for p in cj["packs"]
                       if any(norm(x["bbg"]) in focus or (x["factset"] and norm(x["factset"]) in focus)
                              for x in p["tickers"])}
        theme = pack_themes(cj, idx)
        picks, not_in_comps = [], []
        for c in cj["unique"]:
            r = idx.get(norm(c["bbg"]))
            if not r:
                not_in_comps.append(c["factset"] or c["bbg"]); continue
            d = extract(r)
            off, p30, rev = d["pct_off_52w_high"], d["perf_30d"], d["eps_rev_4wk_cy27"]
            if off is None or p30 is None:
                continue
            if d["adv_mm"] is not None and d["adv_mm"] < 75:
                continue
            kind = None
            if off >= -5 and p30 > 0 and (rev is None or rev >= 0):
                kind, side, score = "near 52w high, rising, estimates not falling", "long", p30 + (rev or 0) * 2
            elif off <= -40 and p30 >= 10:
                kind, side, score = "deep drawdown, 30D bounce", "long", p30
            elif off >= -10 and rev is not None and rev <= -2:
                kind, side, score = "near 52w high but estimates falling", "short", -rev * 3
            elif p30 <= -15 and off <= -25 and rev is not None and rev < 0:
                kind, side, score = "breaking down, estimates falling", "short", -p30 - rev * 2
            if not kind:
                continue
            in_focus = any(f in focus_packs for f in c["packs"])
            picks.append({"bbg": c["bbg"], "factset": c["factset"], "name": c["name"], "side": side,
                          "kind": kind, "score": round(score + (100 if in_focus else 0), 1),
                          "related_to_run": in_focus,
                          "packs": [theme.get(f, f) for f in c["packs"]],
                          **{k: d[k] for k in ("pct_off_52w_high", "perf_30d", "eps_rev_4wk_cy27", "adv_mm")}})
        picks.sort(key=lambda x: -x["score"])
        half = a.cap // 2
        longs = [x for x in picks if x["side"] == "long"]; shorts = [x for x in picks if x["side"] == "short"]
        sel = longs[:half] + shorts[:half]
        sel += [x for x in picks if x not in sel][: a.cap - len(sel)]
        res["chart_prescreen"] = {"n_candidates": len(picks), "n_long": len(longs), "n_short": len(shorts),
                                  "selected": sel, "not_in_comps": not_in_comps, "pack_themes": theme}
    json.dump(res, open(a.out, "w") if a.out else __import__("sys").stdout, indent=1)
    if "hits" in res:
        print(f"found={len(res['hits'])} missing={len(res['missing'])}")
    if "chart_prescreen" in res:
        cp = res["chart_prescreen"]
        print(f"chart prescreen: {cp['n_candidates']} candidates ({cp['n_long']} long / {cp['n_short']} short), "
              f"{len(cp['selected'])} selected, {len(cp['not_in_comps'])} pack names not in comps")


if __name__ == "__main__":
    main()

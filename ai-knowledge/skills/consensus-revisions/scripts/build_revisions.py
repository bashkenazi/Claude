#!/usr/bin/env python3
"""Join the Companies DB to the parsed workbook, compute callouts, render the Notion page.

Usage:
  python build_revisions.py --wb wb.json --companies companies.json \
      [--map ticker_map.json] [--rank-period CY27] --out-md page.md --out-json result.json

companies.json : [{"ticker":..,"company":..,"sector":..,"tier":..}, ...]  (Companies DB rows)
ticker_map.json: {"<db ticker>": "<BBG ticker e.g. 285A JT Equity>" | "SKIP"}  confirmed overrides

All revision and performance numbers are percent points (1.8 = +1.8%), as parse_workbook emits.
"""
import argparse, json, re, statistics
from datetime import date

REV_T, EARN_T = 5.0, 10.0          # breach thresholds, absolute % points, any period
TOP_N = 10
SMALL_BASE = 100.0                 # |revision| above this = near-zero denominator; flagged, not ranked
DISC_EST, DISC_PX = 5.0, 5.0       # disconnect: earnings rev >= +5 and 30D <= -5 (and the reverse)
INFL_REV, INFL_EARN = 1.0, 2.0     # inflection: revenue and earnings revisions disagree beyond these bands
METRIC_FIELDS = {"rev": "BEST_SALES_4WK_PCT_CHG", "eps": "BEST_EPS_4WK_PCT_CHG", "ebit": "BEST_EBIT_4WK_PCT_CHG"}
FALLBACK = {"ebit": "BEST_EBITDA_4WK_PCT_CHG"}
LABEL = {"rev": "Revenue", "eps": "EPS", "ebit": "EBIT"}
SHORT = {"rev": "Rev", "eps": "EPS", "ebit": "EBIT"}


def period_label(p):
    m = re.match(r"^(\d{2})BC$", p)
    if m: return "CY" + m.group(1)
    if p.upper() in ("1FQ", "1BQ", "1GQ"): return "NQ"
    m = re.match(r"^(\d{2})(FY|Y)$", p.upper())
    if m: return "FY" + m.group(1)
    return p


def bbg_keys(bbg):
    t = bbg.replace(" Equity", "").strip()
    parts = t.split()
    return t.upper(), parts[0].upper(), (parts[1].upper() if len(parts) > 1 else "US")


def auto_match(co, idx_full, idx_base_us, idx_code, names):
    tk = (co.get("ticker") or "").strip()
    nm = (co.get("company") or "").strip()
    if tk.upper() in idx_full:                                   # "4062 JT", "ASM NA"
        return idx_full[tk.upper()], "exact"
    if tk.upper() in idx_base_us:                                # "NVDA" -> "NVDA US Equity"
        return idx_base_us[tk.upper()], "us-ticker"
    for code in re.findall(r"\(([0-9A-Z]{3,6})(?:\s+[A-Z]{2})?\)", nm):   # "Accton (2345 TT)", "Semco (009150)"
        if code.upper() in idx_code:
            return idx_code[code.upper()], "code-in-name"
    words = [w for w in re.findall(r"[A-Za-z]{4,}", nm or tk)]
    if words:
        w = words[0].upper()
        hits = [b for b, n in names.items() if n.upper().startswith(w)]
        if len(hits) == 1:
            return hits[0], "name-guess"                         # must be confirmed by Bobby
    return None, None


def fmt(v, small=False):
    if v is None: return "–"
    s = f"{v:+.1f}%"
    return s + ("†" if small else "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wb", required=True); ap.add_argument("--companies", required=True)
    ap.add_argument("--map"); ap.add_argument("--rank-period")
    ap.add_argument("--out-md", required=True); ap.add_argument("--out-json", required=True)
    ap.add_argument("--asof", default=str(date.today())); ap.add_argument("--source-note", default="")
    a = ap.parse_args()

    wb = json.load(open(a.wb)); rows = {r["bbg_ticker"]: r for r in wb["rows"]}
    cos = [c for c in json.load(open(a.companies)) if (c.get("ticker") or c.get("company"))]
    overrides = json.load(open(a.map)) if a.map else {}

    idx_full, idx_base_us, idx_code, names = {}, {}, {}, {}
    for b, r in rows.items():
        full, base, exch = bbg_keys(b)
        idx_full[full] = b; idx_code.setdefault(base, b); names[b] = r.get("SHORT_NAME", "")
        if exch in ("US", "UW", "UN", "UQ", "UR", "UA"):
            idx_base_us.setdefault(base, b)

    # periods available per metric
    periods = {}
    for m, f in METRIC_FIELDS.items():
        ps = sorted({k.split("@")[1] for k in wb["columns"] if k.startswith(f + "@")})
        if not ps and m in FALLBACK:
            ps = sorted({k.split("@")[1] for k in wb["columns"] if k.startswith(FALLBACK[m] + "@")})
        periods[m] = ps
    used_fallback = {m: not any(k.startswith(METRIC_FIELDS[m] + "@") for k in wb["columns"]) and m in FALLBACK
                     for m in METRIC_FIELDS}
    all_p = sorted({p for ps in periods.values() for p in ps}, key=lambda p: (period_label(p) != "NQ", p))
    rank_p = a.rank_period or next((p for p in all_p if period_label(p) == "CY27"), all_p[-1] if all_p else None)
    rank_p = next((p for p in all_p if period_label(p) == rank_p or p == rank_p), rank_p)

    matched, unmatched, skipped, guesses = [], [], [], []
    for co in cos:
        key = (co.get("ticker") or co.get("company")).strip()
        if key in overrides:
            if overrides[key] == "SKIP":
                skipped.append(co); continue
            b, how = overrides[key], "confirmed"
            if b not in rows:
                unmatched.append({**co, "why": f"mapped to {b}, not in workbook"}); continue
        else:
            b, how = auto_match(co, idx_full, idx_base_us, idx_code, names)
            if not b:
                unmatched.append({**co, "why": "no workbook row"}); continue
            if how == "name-guess":
                guesses.append({"db": key, "bbg": b, "bbg_name": names[b]})
        r = rows[b]
        rec = {"db_ticker": key, "company": co.get("company"), "sector": co.get("sector") or "Unassigned",
               "tier": co.get("tier"), "bbg": b, "match": how, "rev": {}, "eps": {}, "ebit": {}}
        for m, f in METRIC_FIELDS.items():
            src = FALLBACK[m] if used_fallback.get(m) else f
            for p in periods[m]:
                rec[m][p] = r.get(f"{src}@{p}")
        for k in ("perf_7d", "perf_30d", "perf_90d", "perf_ytd", "pct_of_52wk_high"):
            rec[k] = r.get(k)
        rec["pe"] = r.get("BEST_PE_RATIO@27BC"); rec["ev_sales"] = r.get("BEST_CURRENT_EV_BEST_SALES@27BC")
        matched.append(rec)

    def val(rec, m, p): return rec[m].get(p)
    def small(v): return v is not None and abs(v) > SMALL_BASE

    # ---- callouts
    tops = {}
    for m in METRIC_FIELDS:
        cand = [(val(r, m, rank_p), r) for r in matched if val(r, m, rank_p) is not None and not small(val(r, m, rank_p))]
        cand = [c for c in cand if c[0] != 0]
        tops[m] = {"up": [r for v, r in sorted(cand, key=lambda x: -x[0]) if v > 0][:TOP_N],
                   "down": [r for v, r in sorted(cand, key=lambda x: x[0]) if v < 0][:TOP_N]}

    breaches = []
    for r in matched:
        hits = []
        for m in METRIC_FIELDS:
            t = REV_T if m == "rev" else EARN_T
            for p, v in r[m].items():
                if v is not None and abs(v) >= t:
                    hits.append((m, p, v))
        if hits:
            mx = max(hits, key=lambda h: abs(h[2]) if not small(h[2]) else 0)
            breaches.append({"rec": r, "hits": hits, "dir": "up" if mx[2] > 0 else "down",
                             "score": max(abs(h[2]) for h in hits if not small(h[2])) if any(not small(h[2]) for h in hits) else 0})
    breaches.sort(key=lambda b: -b["score"])

    earn_m = "eps"
    inflections, disconnects = [], []
    for r in matched:
        rv, ev = val(r, "rev", rank_p), val(r, earn_m, rank_p)
        if rv is not None and ev is not None and not small(ev):
            if (rv >= INFL_REV and ev <= -INFL_EARN) or (rv <= -INFL_REV and ev >= INFL_EARN):
                inflections.append(r)
        px = r.get("perf_30d")
        if ev is not None and px is not None and not small(ev):
            if ev >= DISC_EST and px <= -DISC_PX: disconnects.append(("Estimates up, stock down", r))
            if ev <= -DISC_EST and px >= DISC_PX: disconnects.append(("Estimates down, stock up", r))

    # ---- render
    PL = {p: period_label(p) for p in all_p}
    rp = PL.get(rank_p, rank_p)
    L = []
    L.append(f"<callout icon=\"🗓️\" color=\"gray_bg\">\nBloomberg BEST consensus, 4-week % change. Workbook: {a.source_note}. "
             f"Universe: {len(matched)} of {len(cos)} Companies DB names matched. Ranking period: {rp}. "
             f"Thresholds: revenue ±{REV_T:.0f}%, EPS/EBIT ±{EARN_T:.0f}% in any period. † = near-zero base (|chg| > {SMALL_BASE:.0f}%), excluded from rankings.\n</callout>")
    missing = [m for m in METRIC_FIELDS if "NQ" not in [PL[p] for p in periods[m]]]
    if missing or any(used_fallback.values()):
        note = []
        if missing: note.append("next-quarter columns missing in workbook for " + ", ".join(LABEL[m] for m in missing))
        if any(used_fallback.values()): note.append("EBIT 4-week fields not in workbook — EBITDA used as stand-in")
        L.append(f"<callout icon=\"⚠️\" color=\"yellow_bg\">\nData gaps: {'; '.join(note)}.\n</callout>")

    L.append("# Callouts")
    def row_line(r, m):
        cells = " · ".join(f"{PL[p]} {fmt(val(r, m, p), small(val(r, m, p)))}" for p in all_p if p in r[m])
        return f"**{r['db_ticker']}** ({r['sector']}) — {cells} · 30D {fmt(r.get('perf_30d'))}"
    for m in METRIC_FIELDS:
        lbl = LABEL[m] + (" (EBITDA proxy)" if used_fallback.get(m) else "")
        L.append(f"## {lbl} — top {TOP_N} by {rp} revision")
        L.append("<columns>\n<column>\n**▲ Up**\n")
        L += [f"{i+1}. {row_line(r, m)}" for i, r in enumerate(tops[m]["up"])] or ["None"]
        L.append("</column>\n<column>\n**▼ Down**\n")
        L += [f"{i+1}. {row_line(r, m)}" for i, r in enumerate(tops[m]["down"])] or ["None"]
        L.append("</column>\n</columns>")

    L.append(f"## Threshold breaches (revenue ≥{REV_T:.0f}%, EPS/EBIT ≥{EARN_T:.0f}%, any period)")
    for d, title in (("up", "▲ Raised"), ("down", "▼ Cut")):
        bs = [b for b in breaches if b["dir"] == d]
        L.append(f"**{title} ({len(bs)})**")
        for b in bs:
            r = b["rec"]
            hits = ", ".join(f"{LABEL[m]} {PL.get(p,p)} {fmt(v, small(v))}" for m, p, v in b["hits"])
            L.append(f"- **{r['db_ticker']}** ({r['sector']}): {hits} · 30D {fmt(r.get('perf_30d'))}")
        if not bs: L.append("- None")

    L.append(f"## Inflections — revenue and EPS revisions disagree ({rp})")
    L += [f"- **{r['db_ticker']}**: revenue {fmt(val(r,'rev',rank_p))} vs EPS {fmt(val(r,'eps',rank_p))}" for r in inflections] or ["- None"]
    L.append(f"## Disconnects — {rp} EPS revision vs 30-day price")
    L += [f"- {k}: **{r['db_ticker']}** EPS {fmt(val(r,'eps',rank_p))}, 30D {fmt(r.get('perf_30d'))}, CY27 P/E {r['pe'] if r['pe'] is not None else '–'}x"
          for k, r in disconnects] or ["- None"]

    L.append("# Sector summary (median 4-week revision)")
    hdr = "| Sector | N | " + " | ".join(f"{LABEL[m]} {PL[p]}" for m in METRIC_FIELDS for p in periods[m]) + " | 30D |"
    L += [hdr, "|" + "---|" * (hdr.count("|") - 1)]
    sectors = sorted({r["sector"] for r in matched})
    def med(xs):
        xs = [x for x in xs if x is not None and not small(x)]
        return statistics.median(xs) if xs else None
    for s in sectors:
        rs = [r for r in matched if r["sector"] == s]
        cells = [fmt(med([val(r, m, p) for r in rs])) for m in METRIC_FIELDS for p in periods[m]]
        L.append(f"| {s} | {len(rs)} | " + " | ".join(cells) + f" | {fmt(med([r.get('perf_30d') for r in rs]))} |")

    L.append("# Full table")
    cols = [(m, p) for m in METRIC_FIELDS for p in periods[m]]
    for s in sectors:
        rs = sorted([r for r in matched if r["sector"] == s], key=lambda r: -(val(r, "eps", rank_p) or -1e9))
        L.append(f"<toggle heading=\"h3\">\n{s} ({len(rs)})\n")
        h = "| Ticker | Tier | " + " | ".join(f"{SHORT[m]} {PL[p]}" for m, p in cols) + " | 7D | 30D | 90D | YTD | % 52w hi | P/E CY27 | EV/S CY27 |"
        L += [h, "|" + "---|" * (h.count("|") - 1)]
        for r in rs:
            c = [fmt(val(r, m, p), small(val(r, m, p))) for m, p in cols]
            perf = [fmt(r.get(k)) for k in ("perf_7d", "perf_30d", "perf_90d", "perf_ytd", "pct_of_52wk_high")]
            mult = [f"{r['pe']:.1f}x" if r["pe"] else "–", f"{r['ev_sales']:.1f}x" if r["ev_sales"] else "–"]
            L.append(f"| {r['db_ticker']} | {r['tier'] if r['tier'] is not None else '–'} | " + " | ".join(c + perf + mult) + " |")
        L.append("</toggle>")

    if unmatched or skipped:
        L.append("<toggle heading=\"h3\">\nNot covered this run\n")
        L += [f"- {u.get('ticker') or u.get('company')} — {u['why']}" for u in unmatched]
        L += [f"- {s.get('ticker') or s.get('company')} — private / no listing (mapped SKIP)" for s in skipped]
        L.append("</toggle>")

    open(a.out_md, "w").write("\n".join(L))
    json.dump({"matched": len(matched), "unmatched": unmatched, "skipped": len(skipped),
               "name_guesses_to_confirm": guesses, "rank_period": rp,
               "periods": {m: [PL[p] for p in ps] for m, ps in periods.items()},
               "used_ebitda_for_ebit": used_fallback.get("ebit", False),
               "n_breaches": len(breaches), "n_inflections": len(inflections), "n_disconnects": len(disconnects)},
              open(a.out_json, "w"), indent=1)
    print(json.dumps({"matched": len(matched), "unmatched": len(unmatched), "guesses": len(guesses),
                      "breaches": len(breaches), "rank_period": rp}, indent=0))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Idea screen over the parsed Master comps file (output of parse_comps.py).

Runs nine screens, scores each name for confluence, and writes a Notion-ready markdown body
plus a JSON result. All thresholds live in CONFIG so they can be tuned without touching logic.

Usage:
  python screen_comps.py --wb wb.json [--prior wb_prior.json] --source-note "<file, saved ...>" \
      --out-md page.md --out-json result.json [--group "DRAM,NAND"]
"""
import argparse, json, statistics as st

CONFIG = {
    "adv_min_mm": 75,            # $75mm daily liquidity gate
    "adv_missing_cap_bn": 5,     # ADV error cell: pass on mkt cap >= $5bn; cap also missing -> keep, tagged
    "movers_n": 10,
    "div7": {"rev": 1.5, "px": 5},     # 1-week EPS revision vs 7D price
    "div30": {"rev": 4.0, "px": 5},    # 4-week EPS revision vs 30D price
    "peg_min_growth": 3.0,             # revenue growth (pp) below this -> PEG n/m
    "peg_decile": 0.10,
    "peg_group_mult": 2.0,             # cheap <= median/2, expensive >= median*2 (group n >= 4)
    "infl": {"wk4": 1.0, "wk1": 0.5, "mo3": 3.0},
    "hi52": {"near": -5, "far": -35, "rev_short": -2.0, "rev_long": 3.0},
    "peer": {"gap": 20, "min_n": 4},
    "nearout": 3.0,
    "small_base": 100.0,               # |revision| above this = near-zero base, ignored
    "idea_score": 1.5,
    "weights": {"div30": 2, "div7": 1.5, "infl": 1.5, "peg": 1, "hi52": 1, "nearout": 1, "peer": 0.5},
}
# Groups where earnings are cyclical: PEG looks cheapest at peak earnings.
CYCLICAL = {"DRAM", "NAND", "HDDs", "WFE Vendors", "WFE Suppliers", "Wafers", "MLCCs",
            "PCB Substrates", "Packaging Equipment", "Testing", "OSAT & Packaging"}
CYCLICAL_KEYWORDS = ("Bitminer", "Coal", "Oil & Gas", "Memory", "Semiconductor Materials")


def g(r, k):
    v = r.get(k)
    if v is None:
        return None
    if "PCT_CHG" in k and abs(v) > CONFIG["small_base"]:
        return None
    return v


def rev(r, horizon):           # EPS revision, CY27 preferred, CY26 fallback; 0.00 = no signal
    for p in ("27BC", "26BC"):
        v = g(r, f"BEST_EPS_{horizon}_PCT_CHG@{p}")
        if v not in (None, 0.0):
            return v, p
    return None, None


def short(r):
    t = r["bbg_ticker"].replace(" Equity", "")
    return t.replace(" US", "")


def name(r):
    return (r.get("SHORT_NAME") or "").title() or short(r)


GROUP_SIZE = {}


def grp(r):            # primary group = the largest bucket the name is listed under
    if r["groups"]:
        return max(r["groups"], key=lambda x: GROUP_SIZE.get(x, 0))
    return r.get("GICS_SUB_INDUSTRY_NAME") or "—"


def grp_label(r):
    return " / ".join(r["groups"]) if r["groups"] else grp(r)


def is_cyclical(r):
    gs = r["groups"] + [r.get("GICS_SUB_INDUSTRY_NAME") or ""]
    return any(x in CYCLICAL for x in gs) or any(k in x for x in gs for k in CYCLICAL_KEYWORDS)


def pct(v, d=0):
    return "–" if v is None else f"{v:+.{d}f}%"


def mult(v):
    return "–" if v is None else f"{v:.1f}x"


def peg(r, yr):
    pe, gr = g(r, f"BEST_PE_RATIO@{yr}BC"), g(r, f"rev_gr@CY{yr}")
    if pe is None or gr is None or pe <= 0 or gr < CONFIG["peg_min_growth"]:
        return None
    return round(pe / gr, 2)


def liquid(r):
    adv, cap = r.get("adv"), r.get("mkt_cap")
    if adv is not None:
        return adv >= CONFIG["adv_min_mm"], None
    if cap is None:
        return True, "liquidity unverified"
    if cap >= CONFIG["adv_missing_cap_bn"]:
        return True, "ADV n/a"
    return False, "ADV n/a"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wb", required=True)
    ap.add_argument("--prior")
    ap.add_argument("--source-note", default="")
    ap.add_argument("--group")
    ap.add_argument("--out-md", required=True)
    ap.add_argument("--out-json", required=True)
    a = ap.parse_args()
    wb = json.load(open(a.wb))
    rows = wb["rows"]
    if a.group:
        keep = {x.strip().lower() for x in a.group.split(",")}
        rows = [r for r in rows if any(x.lower() in keep for x in r["groups"])]
    prior = {}
    if a.prior:
        prior = {r["bbg_ticker"]: r for r in json.load(open(a.prior))["rows"]}

    for r in rows:
        for x in r["groups"]:
            GROUP_SIZE[x] = GROUP_SIZE.get(x, 0) + 1
    uni, illiquid = [], []
    for r in rows:
        ok, tag = liquid(r)
        r["_tag"] = tag
        (uni if ok else illiquid).append(r)

    hits = {r["bbg_ticker"]: [] for r in uni}       # (screen, side, text)
    W = CONFIG["weights"]

    def hit(r, screen, side, text):
        hits[r["bbg_ticker"]].append((screen, side, text))

    # 1 Movers (context only, not scored)
    movers = {}
    for k, lab in (("perf_7d", "7D"), ("perf_30d", "30D")):
        v = [r for r in uni if r.get(k) is not None]
        v.sort(key=lambda r: r[k])
        movers[lab] = {"up": v[::-1][:CONFIG["movers_n"]], "down": v[:CONFIG["movers_n"]]}

    # 2/3 Estimate vs price divergences
    div = {"7D": [], "30D": []}
    for lab, hz, cfg, key, sc in (("7D", "1WK", CONFIG["div7"], "perf_7d", "div7"),
                                  ("30D", "4WK", CONFIG["div30"], "perf_30d", "div30")):
        for r in uni:
            rv, p = rev(r, hz)
            px = r.get(key)
            if rv is None or px is None:
                continue
            side = None
            if rv >= cfg["rev"] and px <= -cfg["px"]:
                side = "L"
            elif rv <= -cfg["rev"] and px >= cfg["px"]:
                side = "S"
            if side:
                rerate = px - rv
                div[lab].append((r, side, rv, px, rerate, p))
                hit(r, sc, side, f"EPS {pct(rv,1)} ({hz.lower()}, CY{p[:2]}) vs stock {pct(px)} {lab} → multiple {pct(rerate)}")
        div[lab].sort(key=lambda x: -abs(x[4]))

    # 4 PEG (P/E ÷ revenue growth), CY27 and CY28
    for r in uni:
        r["_peg27"], r["_peg28"] = peg(r, "27"), peg(r, "28")
    valid = [r for r in uni if r["_peg27"] is not None]
    pegs = sorted(r["_peg27"] for r in valid)
    lo = pegs[int(len(pegs) * CONFIG["peg_decile"])] if pegs else None
    hi = pegs[int(len(pegs) * (1 - CONFIG["peg_decile"])) - 1] if pegs else None
    gmed = {}
    for r in valid:
        gmed.setdefault(grp(r), []).append(r["_peg27"])
    gmed = {k: st.median(v) for k, v in gmed.items() if len(v) >= CONFIG["peer"]["min_n"]}
    peg_cheap, peg_rich = [], []
    for r in valid:
        p27, p28, m = r["_peg27"], r["_peg28"], gmed.get(grp(r))
        cheap = p27 <= lo or (m and p27 <= m / CONFIG["peg_group_mult"])
        rich = p27 >= hi or (m and p27 >= m * CONFIG["peg_group_mult"])
        if cheap and (p28 is None or p28 <= (m or hi)):
            peg_cheap.append(r)
            cyc = is_cyclical(r)
            hit(r, "peg", "L" if not cyc else "L?", f"PEG {p27:.2f} CY27 / {p28 if p28 is not None else '–'} CY28 (group median {m:.2f})" if m else f"PEG {p27:.2f} CY27 / {p28 if p28 is not None else '–'} CY28 (bottom decile)")
        elif rich and (p28 is None or p28 >= (m or lo)):
            peg_rich.append(r)
            hit(r, "peg", "S", f"PEG {p27:.2f} CY27 / {p28 if p28 is not None else '–'} CY28 (group median {m:.2f})" if m else f"PEG {p27:.2f} CY27 / {p28 if p28 is not None else '–'} CY28 (top decile)")
    peg_cheap.sort(key=lambda r: r["_peg27"])
    peg_rich.sort(key=lambda r: -r["_peg27"])

    # 5 Revision inflections
    infl = []
    c = CONFIG["infl"]
    for r in uni:
        w4, w1 = g(r, "BEST_EPS_4WK_PCT_CHG@27BC"), g(r, "BEST_EPS_1WK_PCT_CHG@27BC")
        m3, w4_26 = g(r, "BEST_EPS_3MO_PCT_CHG@26BC"), g(r, "BEST_EPS_4WK_PCT_CHG@26BC")
        why = None
        pr = prior.get(r["bbg_ticker"])
        p4 = g(pr, "BEST_EPS_4WK_PCT_CHG@27BC") if pr else None
        if p4 is not None and w4 is not None and p4 <= -c["wk4"] and w4 >= c["wk4"]:
            why = ("L", f"CY27 EPS 4wk revision flipped {pct(p4,1)} last week → {pct(w4,1)}")
        elif p4 is not None and w4 is not None and p4 >= c["wk4"] and w4 <= -c["wk4"]:
            why = ("S", f"CY27 EPS 4wk revision flipped {pct(p4,1)} last week → {pct(w4,1)}")
        elif w4 is not None and w1 is not None and w4 <= -c["wk4"] and w1 >= c["wk1"]:
            why = ("L", f"CY27 EPS cut {pct(w4,1)} over 4wk but raised {pct(w1,1)} this week")
        elif w4 is not None and w1 is not None and w4 >= c["wk4"] and w1 <= -c["wk1"]:
            why = ("S", f"CY27 EPS raised {pct(w4,1)} over 4wk but cut {pct(w1,1)} this week")
        elif m3 is not None and w4_26 is not None and m3 <= -c["mo3"] and w4_26 >= c["wk4"]:
            why = ("L", f"CY26 EPS cut {pct(m3,1)} over 3mo, now raised {pct(w4_26,1)} over 4wk")
        elif m3 is not None and w4_26 is not None and m3 >= c["mo3"] and w4_26 <= -c["wk4"]:
            why = ("S", f"CY26 EPS raised {pct(m3,1)} over 3mo, now cut {pct(w4_26,1)} over 4wk")
        if why:
            infl.append((r, *why))
            hit(r, "infl", why[0], why[1])

    # 6 52-week position vs revisions
    hi52 = []
    h = CONFIG["hi52"]
    for r in uni:
        off, w4 = r.get("pct_off_52wk_high"), g(r, "BEST_EPS_4WK_PCT_CHG@27BC")
        if off is None or w4 is None:
            continue
        if off >= h["near"] and w4 <= h["rev_short"]:
            hi52.append((r, "S", f"{pct(off)} from 52wk high while CY27 EPS cut {pct(w4,1)}"))
        elif off <= h["far"] and w4 >= h["rev_long"]:
            hi52.append((r, "L", f"{pct(off)} from 52wk high while CY27 EPS raised {pct(w4,1)}"))
    for r, s, t in hi52:
        hit(r, "hi52", s, t)

    # 7 Peer divergence (30D vs group median)
    peer = []
    gp = {}
    for r in uni:
        if r.get("perf_30d") is not None:
            gp.setdefault(grp(r), []).append(r["perf_30d"])
    gp = {k: st.median(v) for k, v in gp.items() if len(v) >= CONFIG["peer"]["min_n"]}
    for r in uni:
        m, px = gp.get(grp(r)), r.get("perf_30d")
        if m is None or px is None:
            continue
        w4 = g(r, "BEST_EPS_4WK_PCT_CHG@27BC") or 0.0
        gap = px - m
        if gap >= CONFIG["peer"]["gap"] and w4 <= 0:
            peer.append((r, "S", gap, f"30D {pct(px)} vs {grp(r)} median {pct(m)} ({gap:+.0f}pp) with no EPS support ({pct(w4,1)})"))
        elif gap <= -CONFIG["peer"]["gap"] and w4 >= 0:
            peer.append((r, "L", gap, f"30D {pct(px)} vs {grp(r)} median {pct(m)} ({gap:+.0f}pp) with EPS flat/up ({pct(w4,1)})"))
    peer.sort(key=lambda x: -abs(x[2]))
    for r, s, _, t in peer:
        hit(r, "peer", s, t)

    # 8 Near-year vs out-year revisions
    nearout = []
    for r in uni:
        a26, a27 = g(r, "BEST_EPS_4WK_PCT_CHG@26BC"), g(r, "BEST_EPS_4WK_PCT_CHG@27BC")
        if a26 is None or a27 is None:
            continue
        t = CONFIG["nearout"]
        if a26 <= -t and a27 >= t:
            nearout.append((r, "L", f"CY26 EPS cut {pct(a26,1)} but CY27 raised {pct(a27,1)} (Street looking through)"))
        elif a26 >= t and a27 <= -t:
            nearout.append((r, "S", f"CY26 EPS raised {pct(a26,1)} but CY27 cut {pct(a27,1)} (pull-forward)"))
    for r, s, tx in nearout:
        hit(r, "nearout", s, tx)

    # Confluence scoring
    by_t = {r["bbg_ticker"]: r for r in uni}
    ideas = []
    for t, hs in hits.items():
        if not hs:
            continue
        score = 0.0
        for screen, side, _ in hs:
            w = W[screen]
            if side == "L":
                score += w
            elif side == "L?":
                score += w * 0.5
            else:
                score -= w
        ideas.append((by_t[t], round(score, 1), hs))
    def qualifies(x):   # needs two independent screens, or a 30D estimate-vs-price divergence on its own
        screens = {h[0] for h in x[2]}
        return len(screens) >= 2 or "div30" in screens
    longs = sorted([x for x in ideas if x[1] >= CONFIG["idea_score"] and qualifies(x)], key=lambda x: -x[1])
    shorts = sorted([x for x in ideas if x[1] <= -CONFIG["idea_score"] and qualifies(x)], key=lambda x: x[1])
    mixed = sorted([x for x in ideas if any(s.startswith("L") for _, s, _ in x[2]) and
                    any(s == "S" for _, s, _ in x[2])], key=lambda x: -len(x[2]))

    # Group themes
    groups = {}
    for r in uni:
        groups.setdefault(grp(r), []).append(r)
    themes = []
    for gname, rs in groups.items():
        rv = [g(r, "BEST_EPS_4WK_PCT_CHG@27BC") for r in rs]
        rv = [x for x in rv if x is not None]
        px = [r["perf_30d"] for r in rs if r.get("perf_30d") is not None]
        if len(rs) < 3 or not rv or not px:
            continue
        themes.append({"group": gname, "n": len(rs), "med_rev": st.median(rv), "med_30d": st.median(px),
                       "up": sum(x > 0.5 for x in rv), "down": sum(x < -0.5 for x in rv),
                       "med_peg27": round(st.median([r["_peg27"] for r in rs if r["_peg27"]] or [0]), 2) or None})
    themes.sort(key=lambda t: -t["med_rev"])

    # ---------- render ----------
    def line(r, extra=""):
        tag = f" ‡{r['_tag']}" if r.get("_tag") else ""
        cyc = " ⟳cyclical" if is_cyclical(r) else ""
        return (f"**{short(r)}** {name(r)} ({grp_label(r)}){tag}{cyc} · 30D {pct(r.get('perf_30d'))} · "
                f"P/E CY27 {mult(g(r,'BEST_PE_RATIO@27BC'))} · PEG {r['_peg27'] if r['_peg27'] is not None else '–'}"
                + (f" — {extra}" if extra else ""))

    def idea_line(x):
        r, s, hs = x
        why = "; ".join(f"[{h[0]}] {h[2]}" for h in hs)
        return f"- {line(r)} · score {s:+.1f}\n\t- {why}"

    md = []
    md.append(f"> Source: {a.source_note}. Universe {len(uni)} names after the $75mm ADV gate "
              f"({len(illiquid)} excluded). Bloomberg BEST consensus, not Visible Alpha. "
              f"PEG = P/E ÷ consensus revenue growth (CY27 and CY28).\n")
    md.append("## Callouts")
    md.append("**Strongest long setups (screen confluence)**")
    md += [idea_line(x) for x in longs[:5]] or ["- none cleared the threshold"]
    md.append("**Strongest short setups**")
    md += [idea_line(x) for x in shorts[:5]] or ["- none cleared the threshold"]
    md.append("**Biggest estimate-vs-price disconnects (30D)**")
    for side, lab in (("L", "Estimates up, stock down"), ("S", "Estimates down, stock up")):
        top = [x for x in div["30D"] if x[1] == side][:3]
        md.append(f"- {lab}: " + ("; ".join(f"**{short(x[0])}** EPS {pct(x[2],1)} / stock {pct(x[3])}" for x in top) or "none"))
    md.append("**Inflections**")
    md += [f"- {line(r, t)}" for r, s, t in infl[:6]] or ["- none"]

    md.append("\n## Key Themes")
    md.append("Read: _(Claude writes 3-5 sentences here from the data below)_")
    for t in themes:
        flag = ""
        if t["med_rev"] >= 2 and t["med_30d"] <= -5:
            flag = " ← revisions up, group down"
        elif t["med_rev"] <= -2 and t["med_30d"] >= 5:
            flag = " ← revisions down, group up"
        md.append(f"- **{t['group']}** ({t['n']}): median CY27 EPS rev {pct(t['med_rev'],1)} "
                  f"({t['up']} up / {t['down']} down), median 30D {pct(t['med_30d'])}, "
                  f"median PEG {t['med_peg27'] if t['med_peg27'] else '–'}{flag}")

    md.append("\n## Ideas")
    md.append(f"<details>\n<summary>Long candidates ({len(longs)})</summary>\n")
    md += [idea_line(x) for x in longs]
    md.append("</details>")
    md.append(f"<details>\n<summary>Short candidates ({len(shorts)})</summary>\n")
    md += [idea_line(x) for x in shorts]
    md.append("</details>")
    if mixed:
        md.append(f"<details>\n<summary>Conflicting signals ({len(mixed)})</summary>\n")
        md += [idea_line(x) for x in mixed[:20]]
        md.append("</details>")

    md.append("\n## Screens")
    def toggle(title, items):
        md.append(f"<details>\n<summary>{title} ({len(items)})</summary>\n")
        md.extend(items or ["- none"])
        md.append("</details>")
    for lab in ("7D", "30D"):
        toggle(f"Movers {lab}",
               ["**Up**"] + [f"- {line(r)} · {lab} {pct(r['perf_'+lab.lower()])}" for r in movers[lab]["up"]] +
               ["**Down**"] + [f"- {line(r)} · {lab} {pct(r['perf_'+lab.lower()])}" for r in movers[lab]["down"]])
    for lab in ("7D", "30D"):
        toggle(f"Estimate vs price, {lab}",
               [f"- {'🟢' if s=='L' else '🔴'} {line(r)} — EPS {pct(rv,1)} (CY{p[:2]}) vs {pct(px)} → implied multiple {pct(rr)}"
                for r, s, rv, px, rr, p in div[lab]])
    toggle("PEG cheap", [f"- {line(r)} · PEG CY28 {r['_peg28'] if r['_peg28'] is not None else '–'} · rev gr CY27 {pct(g(r,'rev_gr@CY27'))}"
                         + (" — cyclical: check EV/Sales " + mult(g(r,'BEST_CURRENT_EV_BEST_SALES@27BC')) if is_cyclical(r) else "")
                         for r in peg_cheap])
    toggle("PEG expensive", [f"- {line(r)} · PEG CY28 {r['_peg28'] if r['_peg28'] is not None else '–'} · rev gr CY27 {pct(g(r,'rev_gr@CY27'))}"
                             for r in peg_rich])
    toggle("Revision inflections", [f"- {'🟢' if s=='L' else '🔴'} {line(r, t)}" for r, s, t in infl])
    toggle("52-week position vs revisions", [f"- {'🟢' if s=='L' else '🔴'} {line(r, t)}" for r, s, t in hi52])
    toggle("Peer divergence (30D vs group)", [f"- {'🟢' if s=='L' else '🔴'} {line(r, t)}" for r, s, _, t in peer])
    toggle("Near-year vs out-year revisions", [f"- {'🟢' if s=='L' else '🔴'} {line(r, t)}" for r, s, t in nearout])

    md.append("\n## Inputs")
    md.append(f"- File: {a.source_note}")
    md.append(f"- Prior export for week-over-week inflections: {a.prior or 'none (used 1wk vs 4wk and 3mo vs 4wk proxies)'}")
    health = wb.get("error_share_by_column", {})
    keys = ["perf_7d", "perf_30d", "BEST_PE_RATIO@27BC", "BEST_PE_RATIO@28BC", "rev_gr@CY27",
            "BEST_EPS_1WK_PCT_CHG@27BC", "BEST_EPS_4WK_PCT_CHG@27BC", "adv"]
    md.append("- Error-cell share in key columns: " + ", ".join(f"{k} {health.get(k,0):.0%}" for k in keys))
    na = [short(r) for r in uni if r.get("_tag")]
    md.append(f"- Rows still showing '#N/A Requesting Data' (export saved before Bloomberg finished): {wb.get('n_requesting', 0)} of {wb.get('n_rows')}")
    md.append(f"- ADV missing, passed on market cap ≥ $5bn or kept unverified ({len(na)}): {', '.join(na) if na else 'none'}")
    md.append(f"- Excluded by liquidity gate ({len(illiquid)}): {', '.join(short(r) for r in illiquid)}")
    md.append("- Legend: 🟢 long-leaning, 🔴 short-leaning, ⟳ cyclical group (PEG flatters at peak earnings), "
              "‡ liquidity not verified from ADV (cap-based or unverified). Revisions and performance in percent points.")

    open(a.out_md, "w").write("\n".join(md) + "\n")
    out = {
        "n_universe": len(uni), "n_illiquid": len(illiquid),
        "longs": [{"ticker": short(r), "score": s, "hits": hs} for r, s, hs in longs],
        "shorts": [{"ticker": short(r), "score": s, "hits": hs} for r, s, hs in shorts],
        "counts": {"div7": len(div["7D"]), "div30": len(div["30D"]), "peg_cheap": len(peg_cheap),
                   "peg_rich": len(peg_rich), "infl": len(infl), "hi52": len(hi52), "peer": len(peer),
                   "nearout": len(nearout)},
        "themes": themes,
    }
    json.dump(out, open(a.out_json, "w"), indent=1, default=str)
    print(json.dumps({k: out[k] for k in ("n_universe", "n_illiquid", "counts")}))
    print("top longs:", [(x["ticker"], x["score"]) for x in out["longs"][:8]])
    print("top shorts:", [(x["ticker"], x["score"]) for x in out["shorts"][:8]])


if __name__ == "__main__":
    main()

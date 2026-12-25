#!/usr/bin/env python3
"""Pay and governance metrics for one company, from the latest proxy (DEF 14A) plus Street numbers.

Usage:  python3 pg_metrics.py input.json > pg.json

INPUT (JSON object). Dates YYYY-MM-DD. Money in USD (convert first). Growth/margin metrics in percent units.
{
  "ticker": "QLYS", "asof": "2026-12-23", "proxy_filed": "2026-04-20", "market_cap": 5.1e9,
  "targets": [                       # every incentive-plan metric the proxy discloses (annual bonus and PSUs)
    {"plan": "AIP", "metric": "Revenue growth", "period": "FY2026", "unit": "%",       # unit: % | $ | x
     "weight_pct": 50, "threshold": 6.0, "target": 8.0, "maximum": 11.0,
     "payout_threshold_pct": 50, "payout_target_pct": 100, "payout_max_pct": 200,
     "higher_is_better": true,
     "prior_year_actual": 9.0,        # the same metric last year
     "guidance_mid": 8.5,             # company guide when the target was set (null if none)
     "consensus_at_set": 8.6,         # FactSet consensus around the grant/approval date (null if not pulled)
     "consensus_now": 9.4,            # FactSet consensus today for the same period
     "actual": null,                  # reported result once the period is over
     "set_date": "2026-02-10", "adjustments": "excludes FX and M&A"}
  ],
  "pay": [{"name": "Sumedh Thakar", "role": "CEO", "year": 2025, "salary": 550000, "bonus": 620000,   # bonus = cash
           "rsu": 4.6e6, "prsu": 4.5e6, "options": 0, "other": 20000, "total": 10.3e6, "cap": 14.2e6}],     # SCT, latest + prior years
  "how_earned": [{"component": "Cash bonus", "driver": "...", "result": "...", "vs_street": "..."}],  # written from the CD&A
  "target_table": [["2025 bonus targets", "Q1", "Q2"], ["Revenue growth: target / actual / Street", "9.1 / 9.7 / 7.8%", "..."]],
  "governance": [{"item": "Say-on-pay", "detail": "..."}],
  "say_on_pay": [{"year": 2026, "for": 41.2e6, "against": 6.1e6, "abstain": 0.1e6, "source": "8-K 5.07 2026-06-05"}],
  "board": {"size": 8, "independent": 7, "classified": true, "chair_ceo_combined": false, "dual_class": false,
            "avg_tenure_yrs": 9.5, "lead_independent": "Name",
            "changes": [{"name": "X", "change": "joined", "date": "2026-03-01", "reason": "", "independent": true,
                         "background": "", "linked_to": "activist settlement / none"}]},
  "tsr": {"company_1y": -12.0, "company_3y": 8.0, "peer_1y": 15.0, "peer_3y": 30.0, "peer_name": "proxy peer group"},
  "items": [{"tag": "related_party", "sev": "medium", "text": "..."}]   # other proxy findings (clawback, pledging,
                                                                         # shareholder proposals, auditor, overboarding)
}

OUTPUT: targets (with vs-Street gaps, status, implied payout), pay_mix (% of total by component, y/y, CAP/SCT),
how_earned, target_table, governance (passed through), say_on_pay (support %, trend), board (changes 12M/24M),
flags (sev-ranked), artifact_doc. Change-in-control payouts are left out of the output (Bobby, 2026-12-24).
"""
import json
import sys
from datetime import date, timedelta


def d(s):
    return date.fromisoformat(str(s)[:10]) if s else None


def fmt(v, unit):
    if v is None:
        return "n/a"
    if unit == "%":
        return f"{v:g}%"
    if unit == "$":
        a = abs(v)
        return ("-" if v < 0 else "") + (f"${a / 1e9:.2f}bn" if a >= 1e9 else f"${a / 1e6:.1f}M" if a >= 1e6 else f"${a:,.0f}" if a >= 100 else f"${a:.2f}")
    return f"{v:g}{unit}"


def gap(a, b, unit):
    """a vs b: percentage points for % metrics, percent difference otherwise."""
    if a is None or b is None:
        return None
    if unit == "%":
        return round(a - b, 2)
    return round(100.0 * (a / b - 1), 1) if b else None


def payout(x, t):
    """Payout % at value x by linear interpolation on the threshold/target/max curve."""
    if x is None or t.get("target") is None:
        return None
    sign = 1 if t.get("higher_is_better", True) else -1
    pts = [(t.get("threshold"), t.get("payout_threshold_pct", 50)), (t["target"], t.get("payout_target_pct", 100)),
           (t.get("maximum"), t.get("payout_max_pct", 200))]
    pts = [(sign * v, p) for v, p in pts if v is not None]
    xv = sign * x
    if xv < pts[0][0]:
        return 0.0
    for (v0, p0), (v1, p1) in zip(pts, pts[1:]):
        if xv <= v1:
            return round(p0 + (p1 - p0) * (xv - v0) / (v1 - v0), 0) if v1 != v0 else p1
    return float(pts[-1][1])


def main(path):
    inp = json.load(open(path))
    asof = d(inp["asof"])
    flags = []

    def flag(tag, sev, text, when=None):
        flags.append({"tag": tag, "sev": sev, "text": text, "date": str(when) if when else None, "src": "Computed"})

    # ---------- incentive targets vs Street ----------
    trows = []
    for t in inp.get("targets") or []:
        u = t.get("unit", "%")
        hib = t.get("higher_is_better", True)
        s = 1 if hib else -1
        street_now = t.get("actual") if t.get("actual") is not None else t.get("consensus_now")
        basis = "actual" if t.get("actual") is not None else "consensus now"
        row = dict(t)
        row.update({
            "target_vs_consensus_at_set": gap(t.get("target"), t.get("consensus_at_set"), u),
            "target_vs_consensus_now": gap(t.get("target"), t.get("consensus_now"), u),
            "target_vs_prior_actual": gap(t.get("target"), t.get("prior_year_actual"), u),
            "target_vs_guide": gap(t.get("target"), t.get("guidance_mid"), u),
            "max_vs_consensus_now": gap(t.get("maximum"), t.get("consensus_now"), u),
            "implied_payout_pct": payout(street_now, t), "payout_basis": basis,
        })
        tgt, cset = t.get("target"), t.get("consensus_at_set")
        status = "n/a"
        if tgt is not None and street_now is not None:
            if t.get("maximum") is not None and s * street_now >= s * t["maximum"]:
                status = "max already in reach"
            elif s * street_now >= s * tgt:
                status = "already beaten" if basis == "actual" else "Street already above target"
            else:
                g = gap(tgt, street_now, u)
                status = "stretch vs Street" if g is not None and s * g >= (2 if u == "%" else 5) else "near Street"
        row["status"] = status
        label = f"{t.get('plan')} {t.get('metric')} {t.get('period')}"
        row["vs_street"] = None if cset is None or tgt is None else ("below Street" if s * tgt < s * cset else "above Street")
        if len(inp.get("targets") or []) > 6:
            pass                                          # many periods: summarised per metric below
        elif cset is not None and tgt is not None and s * tgt < s * cset:
            flag("target_below_street", "high",
                 f"{label}: target {fmt(tgt, u)} was set below Street at the time ({fmt(cset, u)}); gap {gap(tgt, cset, u)}{'pp' if u == '%' else '%'}.",
                 t.get("set_date"))
        if len(inp.get("targets") or []) > 6:
            pass
        elif t.get("prior_year_actual") is not None and tgt is not None and s * tgt < s * t["prior_year_actual"]:
            flag("target_below_prior_year", "high", f"{label}: target {fmt(tgt, u)} is below last year's actual {fmt(t['prior_year_actual'], u)}.", t.get("set_date"))
        if len(inp.get("targets") or []) <= 6 and status in ("already beaten", "Street already above target", "max already in reach"):
            flag("target_easy", "high",
                 f"{label}: {status} ({basis} {fmt(street_now, u)} vs target {fmt(tgt, u)}, max {fmt(t.get('maximum'), u)}); implied payout {row['implied_payout_pct']:.0f}%.")
        if t.get("adjustments"):
            row["adjustments"] = t["adjustments"]
        trows.append(row)

    if len(trows) > 6:                                    # one line per plan + metric
        groups = {}
        for r in trows:
            groups.setdefault((r.get("plan"), r.get("metric")), []).append(r)
        for (pln, met), rs in groups.items():
            u = rs[0].get("unit", "%")
            below = [r for r in rs if r.get("vs_street") == "below Street"]
            beat = [r for r in rs if r["status"] in ("already beaten", "Street already above target", "max already in reach")]
            gaps = [r["target_vs_consensus_at_set"] for r in rs if r.get("target_vs_consensus_at_set") is not None]
            worst = min(rs, key=lambda r: (r.get("target_vs_consensus_at_set") if r.get("target_vs_consensus_at_set") is not None else 9e9))
            txt = (f"{pln} {met}: target met or beaten in {len(beat)}/{len(rs)} periods; set below Street in {len(below)}/{len(rs)}"
                   + (f" (widest {worst['period']}: target {fmt(worst['target'], u)} vs Street {fmt(worst['consensus_at_set'], u)}, {worst['target_vs_consensus_at_set']}{'pp' if u == '%' else '%'})" if below else
                      (f"; targets sat {min(gaps):+.1f} to {max(gaps):+.1f}{'pp' if u == '%' else '%'} above Street" if gaps else "")) + ".")
            flag("target_vs_street", "high" if len(below) * 2 >= len(rs) else "medium" if below else "low", txt)

    # ---------- pay mix ----------
    pay = inp.get("pay") or []
    pay_out = []
    for nm in sorted({p["name"] for p in pay}):
        yrs = sorted([p for p in pay if p["name"] == nm], key=lambda p: p["year"])
        cur = yrs[-1]
        prev = yrs[-2] if len(yrs) > 1 else None
        tot = cur.get("total") or 0
        r = {"name": nm, "role": cur.get("role"), "year": cur["year"], "total": tot,
             "yoy_pct": round(100 * (tot / prev["total"] - 1), 1) if prev and prev.get("total") else None,
             "cap": cur.get("cap"), "cap_to_sct": round(cur["cap"] / tot, 2) if cur.get("cap") and tot else None}
        for k in ("salary", "bonus", "rsu", "prsu", "options", "other"):
            r[k] = cur.get(k) or 0
            r[k + "_pct"] = round(100 * r[k] / tot, 1) if tot else None
        r["pct_at_risk"] = round(100 - (r["salary_pct"] or 0) - (r["other_pct"] or 0), 1) if tot else None
        pay_out.append(r)
        if str(cur.get("role", "")).upper() == "CEO" and r["yoy_pct"] is not None:
            tsr = inp.get("tsr") or {}
            if r["yoy_pct"] >= 20 and (tsr.get("company_1y") or 0) < 0:
                flag("pay_up_tsr_down", "high", f"CEO pay up {r['yoy_pct']}% y/y while 1Y TSR was {tsr.get('company_1y')}%.")
    pay_out.sort(key=lambda r: -(r["total"] or 0))

    # ---------- say on pay ----------
    sop = []
    for v in sorted(inp.get("say_on_pay") or [], key=lambda v: v["year"]):
        tot = (v.get("for") or 0) + (v.get("against") or 0) + (v.get("abstain") or 0)
        sop.append({"year": v["year"], "support_pct": round(100 * v["for"] / tot, 1) if tot else v.get("support_pct"),
                    "source": v.get("source")})
    if sop:
        last = sop[-1]["support_pct"]
        if last is not None and last < 70:
            flag("say_on_pay_low", "high", f"Say-on-pay support {last}% in {sop[-1]['year']} (below the 70% level proxy advisers treat as a failure signal).")
        elif last is not None and last < 80:
            flag("say_on_pay_watch", "medium", f"Say-on-pay support {last}% in {sop[-1]['year']}.")
        if len(sop) > 1 and sop[-2]["support_pct"] and last is not None and sop[-2]["support_pct"] - last >= 10:
            flag("say_on_pay_drop", "high", f"Say-on-pay support fell {sop[-2]['support_pct'] - last:.1f}pp to {last}%.")

    # ---------- board ----------
    b = inp.get("board") or {}
    ch = b.get("changes") or []
    b12 = [c for c in ch if d(c.get("date")) and d(c["date"]) > asof - timedelta(days=365)]
    b24 = [c for c in ch if d(c.get("date")) and d(c["date"]) > asof - timedelta(days=730)]
    board = dict(b)
    board.update({"changes_12m": len(b12), "changes_24m": len(b24),
                  "independent_pct": round(100 * b["independent"] / b["size"]) if b.get("size") and b.get("independent") is not None else None})
    for c in b12:
        sev = "high" if c.get("change") == "left" and c.get("reason") else "medium"
        flag("board_change", sev, f"{c['name']} {c.get('change')} the board on {c.get('date')}" + (f" ({c['reason']})" if c.get("reason") else "") +
             (f"; linked to {c['linked_to']}" if c.get("linked_to") and c["linked_to"] != "none" else "") + ".", c.get("date"))
    if len(b12) >= 3:
        flag("board_turnover", "high", f"{len(b12)} board changes in 12M.")
    if b.get("classified"):
        flag("classified_board", "low", "Classified (staggered) board.")
    if b.get("dual_class"):
        flag("dual_class", "medium", "Dual-class share structure.")
    if b.get("chair_ceo_combined") and not b.get("lead_independent"):
        flag("combined_chair_no_lid", "medium", "Combined chair/CEO with no lead independent director.")

    for it in inp.get("items") or []:
        flags.append({"tag": it.get("tag", "proxy_item"), "sev": it.get("sev", "medium"), "text": it.get("text", ""),
                      "date": it.get("date"), "src": it.get("src", "Proxy")})

    rank = {"high": 0, "medium": 1, "low": 2}
    flags.sort(key=lambda f: f["date"] or "", reverse=True)
    flags.sort(key=lambda f: rank.get(f["sev"], 3))
    out = {"ticker": inp["ticker"], "asof": inp["asof"], "proxy_filed": inp.get("proxy_filed"), "targets": trows,
           "pay_mix": pay_out, "how_earned": inp.get("how_earned") or [], "target_table": inp.get("target_table") or [],
           "governance": inp.get("governance") or [], "say_on_pay": sop, "board": board,
           "tsr": inp.get("tsr"), "flags": flags}
    out["artifact_doc"] = dict(out)
    json.dump(out, sys.stdout, indent=1, default=str)


if __name__ == "__main__":
    main(sys.argv[1])

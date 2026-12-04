"""Build the AI-native ARR outputs from the SRS ARR claims ledger.

Usage: python3 -I build.py <ledger data.json> [valuations.json] --asof YYYY-MM-DD
  ledger:     s3://srsinvest-apps/ai/arr_estimates/data.json (tile arr_claims = the page's "All claims" table)
  valuations: JSON list, one row per company_key (see README), optional

Writes:
  out/sql/01_entities.sql, 02_claims.sql, 03_valuations.sql   idempotent upserts for Supabase
  out/pagedb/arr_native.json                                  page-database doc ai/arr_native for Bobby Tech Daily
"""
import json
import math
import os
import sys
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from entities import classify  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CONF = {"high": 3, "med": 2, "low": 1}
STYPE = {"company": 5, "analyst": 4, "press": 3, "broker": 3, "dataset": 2, "social": 1}
SRS_MODEL = "SRS ARR model"


def q(v):
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        if isinstance(v, float) and not math.isfinite(v):
            return "null"
        return repr(v)
    return "'" + str(v).replace("'", "''") + "'"


def d(s):
    return date.fromisoformat(s[:10]) if s else None


def mid(c):
    lo, hi = c["ANNUAL_LOW_USD_M"], c["ANNUAL_HIGH_USD_M"]
    if lo is None or hi is None:
        return None
    return (lo + hi) / 2


def rank(c):
    return (d(c["AS_OF_DATE"]), CONF.get(c["CONFIDENCE"] or "", 0), STYPE.get(c["SOURCE_TYPE"] or "", 0))


def months(a, b):
    return (b - a).days / 30.4375


def pick_near(pool, target, tol_days):
    """Best claim closest to target date, within tol_days. SRS model rows first, then confidence."""
    near = [c for c in pool if abs((d(c["AS_OF_DATE"]) - target).days) <= tol_days]
    if not near:
        return None
    srs = [c for c in near if c["SOURCE_NAME"] == SRS_MODEL]
    near = srs or near
    return min(near, key=lambda c: (abs((d(c["AS_OF_DATE"]) - target).days), -CONF.get(c["CONFIDENCE"] or "", 0), -STYPE.get(c["SOURCE_TYPE"] or "", 0)))


def company_row(key, name, cat, claims, asof):
    tot = [c for c in claims if c["AS_OF_DATE"] and mid(c) is not None]
    cur = [c for c in tot if c["HORIZON"] == "current" and d(c["AS_OF_DATE"]) <= asof]
    pool = [c for c in cur if c["METRIC"] in ("arr", "run_rate")]
    basis = "ARR / run-rate"
    if not pool:
        pool = [c for c in cur if c["METRIC"] == "recognized_revenue"]
        basis = "Revenue, annualized"
    row = {"company_key": key, "company": name, "category": cat, "n_claims": len(claims),
           "first_claim": min((c["AS_OF_DATE"] for c in claims if c["AS_OF_DATE"]), default=None),
           "last_claim": max((c["AS_OF_DATE"] for c in claims if c["AS_OF_DATE"]), default=None)}
    if not pool:
        row.update(basis=None, arr_usd_m=None)
        return row
    srs = [c for c in pool if c["SOURCE_NAME"] == SRS_MODEL]
    best = max(srs or pool, key=rank)
    bd = d(best["AS_OF_DATE"])
    # other sources within 45 days of the estimate date: the range around it
    near = [mid(c) for c in pool if abs((d(c["AS_OF_DATE"]) - bd).days) <= 45]
    row.update(
        basis=basis,
        arr_usd_m=mid(best),
        arr_low_usd_m=best["ANNUAL_LOW_USD_M"], arr_high_usd_m=best["ANNUAL_HIGH_USD_M"],
        as_of=best["AS_OF_DATE"], source=best["SOURCE_NAME"], source_type=best["SOURCE_TYPE"],
        source_url=best["SOURCE_URL"], confidence=best["CONFIDENCE"], metric=best["METRIC"],
        claim_id=best["CLAIM_ID"], srs_model=bool(srs), note=(best["NOTE"] or "")[:300] or None,
        original=best["ORIGINAL_VALUE"],
        range_low_usd_m=min(near), range_high_usd_m=max(near), range_n=len(near),
    )
    # latest non-SRS claim, so the house number can be read against the street
    oth = [c for c in pool if c["SOURCE_NAME"] != SRS_MODEL]
    if srs and oth:
        o = max(oth, key=rank)
        row.update(latest_3p_usd_m=mid(o), latest_3p_as_of=o["AS_OF_DATE"], latest_3p_source=o["SOURCE_NAME"])
    # YoY: estimate ~12 months before (within 75 days)
    py = pick_near(pool, bd - timedelta(days=365), 75)
    if py and mid(py):
        m = months(d(py["AS_OF_DATE"]), bd)
        row.update(yoy_base_usd_m=mid(py), yoy_base_as_of=py["AS_OF_DATE"], yoy_pct=mid(best) / mid(py) - 1,
                   yoy_months=round(m, 1))
    # vs the previous claim at least 45 days earlier (same preference), and its annualized rate
    prev = [c for c in (srs or pool) if (bd - d(c["AS_OF_DATE"])).days >= 45] or \
           [c for c in pool if (bd - d(c["AS_OF_DATE"])).days >= 45]
    if prev:
        p = max(prev, key=rank)
        m = months(d(p["AS_OF_DATE"]), bd)
        if mid(p):
            g = mid(best) / mid(p)
            row.update(prev_usd_m=mid(p), prev_as_of=p["AS_OF_DATE"], prev_source=p["SOURCE_NAME"],
                       prev_pct=g - 1, prev_months=round(m, 1),
                       prev_cagr=(g ** (12 / m) - 1) if m >= 1 and g > 0 else None)
    # 3-month change (within 30 days of 3 months back)
    p3 = pick_near(pool, bd - timedelta(days=91), 30)
    if p3 and mid(p3) and p3 is not best:
        row.update(m3_pct=mid(best) / mid(p3) - 1, m3_base_as_of=p3["AS_OF_DATE"])
    # forward: nearest forecast after the estimate date, ARR / run-rate first
    fc = [c for c in tot if c["HORIZON"] == "forecast" and d(c["AS_OF_DATE"]) > bd + timedelta(days=45)] or \
         [c for c in tot if c["HORIZON"] == "forecast" and d(c["AS_OF_DATE"]) > bd]
    fca = [c for c in fc if c["METRIC"] in ("arr", "run_rate")] or fc
    if fca:
        first = min(d(c["AS_OF_DATE"]) for c in fca)
        same = [c for c in fca if d(c["AS_OF_DATE"]) == first]
        f = max(same, key=lambda c: (c["SOURCE_NAME"] == SRS_MODEL, CONF.get(c["CONFIDENCE"] or "", 0)))
        row.update(fwd_usd_m=mid(f), fwd_low_usd_m=f["ANNUAL_LOW_USD_M"], fwd_high_usd_m=f["ANNUAL_HIGH_USD_M"],
                   fwd_as_of=f["AS_OF_DATE"], fwd_source=f["SOURCE_NAME"], fwd_metric=f["METRIC"],
                   fwd_pct=mid(f) / mid(best) - 1 if mid(f) else None, fwd_n=len(same))
    # history for the sparkline: one value per month (SRS model first, else best-ranked claim)
    hist = {}
    for c in sorted(pool, key=rank):
        k = c["AS_OF_DATE"][:7]
        if k in hist and hist[k][2] and c["SOURCE_NAME"] != SRS_MODEL:
            continue
        hist[k] = [c["AS_OF_DATE"], mid(c), c["SOURCE_NAME"] == SRS_MODEL]
    row["hist"] = [[h[0], h[1]] for _, h in sorted(hist.items())]
    return row


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    asof = date.fromisoformat(sys.argv[sys.argv.index("--asof") + 1]) if "--asof" in sys.argv else date.today()
    args = [a for a in args if a != str(asof)]
    led = json.load(open(args[0]))
    claims = led["tiles"]["arr_claims"]
    vals = json.load(open(args[1])) if len(args) > 1 and os.path.exists(args[1]) else []
    vmap = {v["company_key"]: v for v in vals}

    ents, unmapped = {}, []
    for c in claims:
        k, n, s, native, cat = classify(c["ENTITY"])
        c["_key"], c["_name"], c["_scope"], c["_native"], c["_cat"] = k, n, s, native, cat
        ents[c["ENTITY"]] = (k, n, s, native, cat)
        if cat == "Unmapped":
            unmapped.append(c["ENTITY"])

    os.makedirs(os.path.join(HERE, "out/sql"), exist_ok=True)
    os.makedirs(os.path.join(HERE, "out/pagedb"), exist_ok=True)

    # ---- SQL ----
    with open(os.path.join(HERE, "out/sql/01_entities.sql"), "w") as f:
        f.write("insert into public.ai_arr_entities (entity, company_key, company_name, scope, is_ai_native, category) values\n")
        f.write(",\n".join(f"({q(e)},{q(k)},{q(n)},{q(s)},{q(a)},{q(cat)})" for e, (k, n, s, a, cat) in sorted(ents.items())))
        f.write("\non conflict (entity) do update set company_key=excluded.company_key, company_name=excluded.company_name, "
                "scope=excluded.scope, is_ai_native=excluded.is_ai_native, category=excluded.category;\n")
    cols = ["CLAIM_ID", "ENTITY", "METRIC", "HORIZON", "PERIOD_MONTHS", "VALUE_LOW_USD_M", "VALUE_HIGH_USD_M",
            "ANNUAL_LOW_USD_M", "ANNUAL_HIGH_USD_M", "AS_OF_DATE", "AS_OF_LABEL", "PUBLISHED_AT", "GROSS_NET",
            "ORIGINAL_VALUE", "SOURCE_NAME", "SOURCE_TYPE", "SOURCE_URL", "QUOTE", "NOTE", "CONFIDENCE", "RECAP_OF"]
    gen = led.get("generated_at")
    # chunks of 70 rows so each execute_sql call stays small
    for i in range(0, len(claims), 70):
        with open(os.path.join(HERE, f"out/sql/02_claims_{i // 70 + 1}.sql"), "w") as f:
            f.write("insert into public.ai_arr_claims (" + ", ".join(c.lower() for c in cols) + ", ledger_generated_at, loaded_at) values\n")
            f.write(",\n".join("(" + ",".join(q(c[k]) for k in cols) + f",{q(gen)},now())" for c in claims[i:i + 70]))
            f.write("\non conflict (claim_id) do update set " + ", ".join(f"{c.lower()}=excluded.{c.lower()}" for c in cols[1:])
                    + ", ledger_generated_at=excluded.ledger_generated_at, loaded_at=now();\n")
    if vals:
        vc = ["company_key", "company_name", "valuation_usd_bn", "valuation_date", "round", "lead_investors",
              "total_raised_usd_bn", "source_name", "source_url", "confidence", "note"]
        with open(os.path.join(HERE, "out/sql/03_valuations.sql"), "w") as f:
            f.write("insert into public.ai_native_valuations (" + ", ".join(vc) + ", updated_at) values\n")
            f.write(",\n".join("(" + ",".join(q(v.get(k)) for k in vc) + ",now())" for v in vals))
            f.write("\non conflict (company_key) do update set " + ", ".join(f"{k}=excluded.{k}" for k in vc[1:]) + ", updated_at=now();\n")

    # ---- page doc ----
    # one row per company (company totals, or the segment rows of an incumbent); product lines and revenue-mix
    # rows get their own row under the parent company and never feed its total
    by = {}
    for c in claims:
        if c["_key"] == "market" or c["_scope"] == "mix":
            continue
        k = c["_key"] if c["_scope"] in ("company_total", "segment") else c["_key"] + ":" + c["ENTITY"]
        by.setdefault(k, []).append(c)
    rows = []
    for k, cs in by.items():
        sub = ":" in k
        r = company_row(k, cs[0]["ENTITY"] if sub else cs[0]["_name"], cs[0]["_cat"], cs, asof)
        r["ai_native"] = cs[0]["_native"]
        r["scope"] = cs[0]["_scope"]
        r["parent"] = cs[0]["_name"] if sub else None
        if cs[0]["_scope"] == "segment":
            r["entities"] = sorted({c["ENTITY"] for c in cs})
        v = None if sub else vmap.get(k)
        if v:
            r.update(val_usd_bn=v.get("valuation_usd_bn"), val_date=v.get("valuation_date"), val_round=v.get("round"),
                     val_source=v.get("source_name"), val_url=v.get("source_url"), val_note=v.get("note"),
                     val_conf=v.get("confidence"))
            rd = (v.get("round") or "").lower()
            r["status"] = ("Public" if "market cap" in rd else "Sale agreed" if "agreed" in rd
                           else "Acquired" if ("acquisition" in rd or "merger" in rd) else "Private")
            if v.get("valuation_usd_bn") and r.get("arr_usd_m"):
                r["ev_arr"] = v["valuation_usd_bn"] * 1000 / r["arr_usd_m"]
            if v.get("valuation_usd_bn") and r.get("fwd_usd_m"):
                r["ev_fwd"] = v["valuation_usd_bn"] * 1000 / r["fwd_usd_m"]
        rows.append(r)
    rows.sort(key=lambda r: -(r.get("arr_usd_m") or 0))

    trim = lambda s, n: (s[:n] + "…") if s and len(s) > n else s
    ledger = [[c["CLAIM_ID"][:10], c["ENTITY"], c["_key"], c["_scope"], c["_native"], c["METRIC"], c["HORIZON"],
               c["PERIOD_MONTHS"], c["ANNUAL_LOW_USD_M"], c["ANNUAL_HIGH_USD_M"], c["AS_OF_DATE"], c["SOURCE_NAME"],
               c["SOURCE_TYPE"], c["SOURCE_URL"], c["CONFIDENCE"], c["GROSS_NET"], trim(c["ORIGINAL_VALUE"], 140),
               trim(c["NOTE"], 260), bool(c["RECAP_OF"])] for c in claims]
    doc = {
        "as_of": asof.isoformat(),
        "updated_at": asof.isoformat(),
        "ledger_generated_at": gen,
        "source_page": "https://apps.srsinvest.com/ai/arr_estimates/",
        "supabase": "hftouzahniiwigcchvje: ai_arr_claims, ai_arr_entities, ai_native_valuations",
        "method": ("ARR estimate = the SRS ARR model's latest current month where it exists (Anthropic, OpenAI); otherwise the latest "
                   "current ARR or run-rate claim in the ledger (ties: higher confidence, then company > analyst > press > dataset > social), "
                   "midpoint of the claim's low-high. Companies with no ARR or run-rate claim fall back to recognized revenue, annualized "
                   "(marked). Source range = every ARR / run-rate claim within 45 days of the estimate date. YoY = estimate vs the claim nearest "
                   "12 months earlier (within 75 days). Vs prior = estimate vs the previous claim at least 45 days earlier, with its annualized "
                   "rate. Forward = the nearest forecast at least 45 days after the estimate date (ARR / run-rate first). EV / ARR = last valuation / ARR estimate. "
                   "Product lines (Claude Code, OpenAI ads), revenue-mix rows and Big Tech segments never feed a company total."),
        "companies": rows,
        "ledger_cols": ["id", "entity", "company_key", "scope", "ai_native", "metric", "horizon", "period_months", "annual_low",
                        "annual_high", "as_of", "source", "source_type", "url", "confidence", "gross_net", "original", "note", "recap"],
        "ledger": ledger,
    }
    s = json.dumps(doc, allow_nan=False, separators=(",", ":"))
    json.loads(s, parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
    assert len(s.encode()) < 250 * 1024, len(s)
    open(os.path.join(HERE, "out/pagedb/arr_native.json"), "w").write(s)
    nat = [r for r in rows if r["ai_native"]]
    print(f"claims {len(claims)} | companies {len(rows)} (AI-native {len(nat)}) | page doc {len(s)/1024:.0f} KiB | unmapped {sorted(set(unmapped))}")
    for r in nat:
        print(f"  {r['company'][:24]:24} {r.get('arr_usd_m') or 0:>9.0f} {r.get('as_of')} yoy={r.get('yoy_pct')} prev={r.get('prev_pct')} fwd={r.get('fwd_usd_m')} val={r.get('val_usd_bn')}")


if __name__ == "__main__":
    main()

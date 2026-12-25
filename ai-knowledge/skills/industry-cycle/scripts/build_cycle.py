"""Industry cycle analysis engine.

usage: python build_cycle.py --config config.json --core core.json --ext ext.json \
         [--cons-dir DIR] --out analysis.json

config.json
  {"title": "HDD vs DRAM vs NAND",
   "industries": {"HDD": ["STX","WDC"], ...},          # members (flags decide inclusion per period)
   "memo": ["SAMSUNG"],                                 # shown, never aggregated
   "names": {"STX": "Seagate", ...},
   "consensus_members": {"HDD": ["STX","WDC"], ...},   # vendors used for consensus-implied aggregate
   "fy_end": {"STX": "2027-06-30", ...}}               # optional, FY1 end date per vendor for labels
core.json  from import_workbook.py (or from factset_tidy.py with SALES/GP/EBIT/CAPEX/CFO/FCF keys)
ext.json   from factset_tidy.py (FF_INVEN, FF_COGS, FF_DEP_EXP_CF, FF_SHLDRS_EQ, FF_DEBT, FF_CASH_ST,
           FF_COM_SHS_OUT, FF_STK_PURCH_CF, FF_DIV_CF, FF_DFD_INC_CURR, FF_DFD_INC)
cons-dir   cons_SALES.json, cons_INC_GROSS.json, cons_EBIT.json, cons_CAPEX.json  (FY1..FY3, USD mm)

Aggregation rules (same as the workbook Notes):
  * an industry aggregate uses only included vendors that report the period (flag = 1);
  * $ rows are sums; ratios are sum(numerator)/sum(denominator) over vendors with both;
  * y/y growth is like-for-like (vendor included and reporting in both periods).
"""
import argparse, json, math, statistics as st
from collections import OrderedDict

# ---------------------------------------------------------------- helpers
def periods(freq, data):
    s = set()
    for byv in data.values():
        for ser in byv.values():
            s.update(ser.keys())
    if freq == "A":
        return sorted(s, key=int)
    return sorted(s, key=lambda p: (int(p[2:]), int(p[0])))

def prev(freq, p, k=1):
    if freq == "A":
        return str(int(p) - k)
    q, y = int(p[0]), int(p[2:])
    idx = y * 4 + (q - 1) - k
    return f"{idx % 4 + 1}Q{idx // 4:02d}"

def g(d, m, v, p):
    x = d.get(m, {}).get(v, {}).get(p)
    return x if isinstance(x, (int, float)) and not (isinstance(x, float) and math.isnan(x)) else None

def div(a, b):
    if a is None or b in (None, 0):
        return None
    return a / b

def pctile(series, x):
    vals = [v for v in series if v is not None]
    if x is None or len(vals) < 4:
        return None
    below = sum(1 for v in vals if v < x)
    eq = sum(1 for v in vals if v == x)
    return (below + 0.5 * eq) / len(vals)

# ---------------------------------------------------------------- per-vendor derived series
def vendor_series(freq, core, ext, v, plist):
    """Return {metric: {period: value}} for one vendor."""
    out = {}
    D = dict(core[freq]); D.update(ext[freq])
    ltm = (lambda m, p: sum_ltm(D, m, v, p)) if freq == "Q" else (lambda m, p: g(D, m, v, p))
    days = 365.0 if freq == "A" else 91.25
    for p in plist:
        s, gp, e = g(D, "SALES", v, p), g(D, "GP", v, p), g(D, "EBIT", v, p)
        cap, fcf, cfo = g(D, "CAPEX", v, p), g(D, "FCF", v, p), g(D, "CFO", v, p)
        inv, cogs = g(D, "FF_INVEN", v, p), g(D, "FF_COGS", v, p)
        da = g(D, "FF_DEP_EXP_CF", v, p)
        eq, debt, cash = g(D, "FF_SHLDRS_EQ", v, p), g(D, "FF_DEBT", v, p), g(D, "FF_CASH_ST", v, p)
        ic = (eq + (debt or 0) - (cash or 0)) if eq is not None else None
        k = 1 if freq == "A" else 4
        eq0, debt0, cash0 = (g(D, "FF_SHLDRS_EQ", v, prev(freq, p, k)), g(D, "FF_DEBT", v, prev(freq, p, k)),
                             g(D, "FF_CASH_ST", v, prev(freq, p, k)))
        ic0 = (eq0 + (debt0 or 0) - (cash0 or 0)) if eq0 is not None else None
        avg_ic = (ic + ic0) / 2 if ic is not None and ic0 is not None else None
        e_ltm = ltm("EBIT", p)
        s_ltm = ltm("SALES", p)
        dfd = (g(D, "FF_DFD_INC_CURR", v, p) or 0) + (g(D, "FF_DFD_INC", v, p) or 0)
        has_dfd = g(D, "FF_DFD_INC_CURR", v, p) is not None or g(D, "FF_DFD_INC", v, p) is not None
        r = {
            "sales": s, "gp": gp, "ebit": e, "capex": cap, "fcf": fcf, "cfo": cfo,
            "inv": inv, "cogs": cogs, "da": da, "ic": ic, "avg_ic": avg_ic, "ebit_ltm": e_ltm, "sales_ltm": s_ltm,
            "cash": cash, "debt": debt, "dfd": dfd if has_dfd else None,
            "gm": div(gp, s), "em": div(e, s), "capint": div(cap, s), "fcfm": div(fcf, s),
            "dio": (inv / cogs * days) if inv is not None and cogs not in (None, 0) and cogs > 0 else None,
            "cap_da": div(cap, da),
            "roic": (e_ltm / avg_ic) if e_ltm is not None and avg_ic not in (None, 0) and avg_ic > 0 else None,
            "netcash": (cash - (debt or 0)) if cash is not None else None,
            "netcash_s": div((cash - (debt or 0)) if cash is not None else None, s_ltm),
            "dfd_s": div(dfd if has_dfd else None, s_ltm),
        }
        ps = g(D, "SALES", v, prev(freq, p, k))
        r["growth"] = div(s, ps) - 1 if div(s, ps) is not None else None
        if freq == "A":
            sh, sh0 = g(D, "FF_COM_SHS_OUT", v, p), g(D, "FF_COM_SHS_OUT", v, prev(freq, p))
            r["sh_chg"] = div(sh, sh0) - 1 if div(sh, sh0) is not None else None
            bb, dv = g(D, "FF_STK_PURCH_CF", v, p), g(D, "FF_DIV_CF", v, p)
            ret = (abs(bb) if bb else 0) + (abs(dv) if dv else 0) if (bb is not None or dv is not None) else None
            r["returns"] = ret
            r["payout"] = div(ret, fcf) if fcf and fcf > 0 else None
        out[p] = r
    return out

def sum_ltm(D, m, v, p):
    tot = 0
    for k in range(4):
        x = g(D, m, v, prev("Q", p, k))
        if x is None:
            return None
        tot += x
    return tot

# ---------------------------------------------------------------- aggregation
RATIOS = {  # key: (numerator, denominator, scale)
    "gm": ("gp", "sales", 1), "em": ("ebit", "sales", 1), "capint": ("capex", "sales", 1),
    "fcfm": ("fcf", "sales", 1), "cap_da": ("capex", "da", 1), "roic": ("ebit_ltm", "avg_ic", 1),
    "netcash_s": ("netcash", "sales_ltm", 1), "dfd_s": ("dfd", "sales_ltm", 1),
}
SUMS = ["sales", "gp", "ebit", "capex", "fcf", "netcash", "returns", "dfd"]

def aggregate(freq, vs, members, flags, plist):
    out = {}
    days = 365.0 if freq == "A" else 91.25
    for p in plist:
        inc = [v for v in members if flags.get(v, {}).get(p, 0) == 1
               and vs.get(v, {}).get(p, {}).get("sales") is not None]
        r = {"n": len(inc), "members": inc, "cov": {}}
        for k in SUMS:
            xs = [vs[v][p].get(k) for v in inc if vs[v][p].get(k) is not None]
            r[k] = sum(xs) if xs else None
        for k, (nu, de, _) in RATIOS.items():
            pairs = [(vs[v][p][nu], vs[v][p][de]) for v in inc
                     if vs[v][p].get(nu) is not None and vs[v][p].get(de) not in (None, 0)
                     and (k != "roic" or vs[v][p][de] > 0)]
            r[k] = sum(a for a, _ in pairs) / sum(b for _, b in pairs) if pairs and sum(b for _, b in pairs) else None
            r["cov"][k] = [v for v in inc if vs[v][p].get(nu) is not None and vs[v][p].get(de) not in (None, 0)
                           and (k != "roic" or vs[v][p][de] > 0)]
        pairs = [(vs[v][p]["inv"], vs[v][p]["cogs"]) for v in inc
                 if vs[v][p].get("inv") is not None and vs[v][p].get("cogs")]
        r["dio"] = sum(a for a, _ in pairs) / sum(b for _, b in pairs) * days if pairs else None
        r["cov"]["dio"] = [v for v in inc if vs[v][p].get("inv") is not None and vs[v][p].get("cogs")]
        # like-for-like growth
        k = 1 if freq == "A" else 4
        p0 = prev(freq, p, k)
        lfl = [v for v in inc if flags.get(v, {}).get(p0, 0) == 1 and vs[v].get(p0, {}).get("sales") is not None
               and vs[v][p].get("sales") is not None]
        if lfl:
            a = sum(vs[v][p]["sales"] for v in lfl); b = sum(vs[v][p0]["sales"] for v in lfl)
            r["growth"] = a / b - 1 if b else None
        else:
            r["growth"] = None
        if freq == "A":
            pp = [(vs[v][p]["returns"], vs[v][p]["fcf"]) for v in inc
                  if vs[v][p].get("returns") is not None and vs[v][p].get("fcf") is not None]
            tf = sum(b for _, b in pp)
            r["payout"] = sum(a for a, _ in pp) / tf if pp and tf > 0 else None
            sc = [vs[v][p]["sh_chg"] for v in inc if vs[v][p].get("sh_chg") is not None]
            r["sh_chg"] = st.median(sc) if sc else None
        out[p] = r
    return out

# ---------------------------------------------------------------- incremental ROIC (annual, industry)
def incremental_roic(agg_v, vs, members, flags, plist, span=3):
    out = {}
    for p in plist:
        p0 = str(int(p) - span)
        inc = [v for v in members if flags.get(v, {}).get(p, 0) == 1 and flags.get(v, {}).get(p0, 0) == 1]
        de = dn = 0; ok = False
        for v in inc:
            a, b = vs[v].get(p, {}), vs[v].get(p0, {})
            ic1, ic0 = vs[v].get(str(int(p) - 1), {}).get("ic"), vs[v].get(str(int(p0) - 1), {}).get("ic")
            if None in (a.get("ebit"), b.get("ebit"), ic1, ic0):
                continue
            de += a["ebit"] - b["ebit"]; dn += ic1 - ic0; ok = True
        out[p] = de / dn if ok and dn > 0 else None
    return out

# ---------------------------------------------------------------- turning points
def zigzag(series, thresh):
    """series: list of (label, value). Returns list of (label, value, 'peak'|'trough')."""
    pts = [(l, x) for l, x in series if x is not None]
    if len(pts) < 3:
        return []
    out = []
    trend = None
    ext = pts[0]
    for l, x in pts[1:]:
        if trend in (None, "up"):
            if x > ext[1]:
                ext = (l, x)
            elif ext[1] - x >= thresh:
                out.append((ext[0], ext[1], "peak")); trend = "down"; ext = (l, x)
                continue
        if trend in (None, "down"):
            if x < ext[1]:
                ext = (l, x)
            elif x - ext[1] >= thresh:
                out.append((ext[0], ext[1], "trough")); trend = "up"; ext = (l, x)
    # the leg still in progress: its extreme so far, flagged open (not a confirmed turn)
    if trend == "up":
        out.append((ext[0], ext[1], "peak (open)"))
    elif trend == "down":
        out.append((ext[0], ext[1], "trough (open)"))
    return out

# ---------------------------------------------------------------- valuation helpers
def val_aggregate(val, members, ind):
    months = val["months"]
    fl = val.get(f"f_{ind}", {})
    res = {"pb": [], "pe": [], "pe2": []}
    for i in range(len(months)):
        inc = [v for v in members if (fl.get(v) or [None] * len(months))[i] == 1]
        mc = {v: val["mcap"].get(v, [None] * len(months))[i] for v in inc}
        def agg(yk):
            num = den = 0; ok = False
            for v in inc:
                m, y = mc[v], (val.get(yk, {}).get(v) or [None] * len(months))[i]
                if m is None or y is None:
                    continue
                num += m; den += m * y; ok = True
            if not ok or den <= 0:
                return None
            return num / den
        res["pb"].append(agg("by")); res["pe"].append(agg("ey")); res["pe2"].append(agg("ey2"))
    return res

def fwd_returns(val, members, ind, horizon=12):
    months = val["months"]; n = len(months)
    fl = val.get(f"f_{ind}", {})
    out = []
    for i in range(n):
        if i + horizon >= n:
            out.append(None); continue
        inc = [v for v in members if (fl.get(v) or [None] * n)[i] == 1]
        num = den = 0
        for v in inc:
            m0 = val["mcap"].get(v, [None] * n)[i]
            p0 = val["px_usd"].get(v, [None] * n)[i]; p1 = val["px_usd"].get(v, [None] * n)[i + horizon]
            if None in (m0, p0, p1) or p0 == 0:
                continue
            num += m0 * (p1 / p0 - 1); den += m0
        out.append(num / den if den else None)
    return out

def quintile_table(x, y):
    pairs = [(a, b) for a, b in zip(x, y) if a is not None and b is not None]
    if len(pairs) < 20:
        return []
    xs = sorted(a for a, _ in pairs)
    cuts = [xs[int(len(xs) * q / 5)] for q in range(1, 5)]
    rows = []
    for qi in range(5):
        lo = cuts[qi - 1] if qi > 0 else -1e18; hi = cuts[qi] if qi < 4 else 1e18
        b = [r for a, r in pairs if lo <= a < hi]
        if not b:
            continue
        rows.append({"q": qi + 1, "lo": None if qi == 0 else lo, "hi": None if qi == 4 else hi,
                     "n": len(b), "avg": sum(b) / len(b), "median": st.median(b),
                     "hit": sum(1 for r in b if r > 0) / len(b)})
    return rows

def month_to_q(m):
    y, mo = int(m[:4]), int(m[5:7])
    return f"{(mo - 1)//3 + 1}Q{str(y)[2:]}" if mo % 3 == 0 else None

# ---------------------------------------------------------------- lead/lag
def lagcorr(a, b, maxlag=8):
    """corr(a_t, b_{t+k}) for k in 0..maxlag on aligned lists."""
    res = []
    for k in range(maxlag + 1):
        xs, ys = [], []
        for i in range(len(a) - k):
            if a[i] is not None and b[i + k] is not None:
                xs.append(a[i]); ys.append(b[i + k])
        if len(xs) < 8:
            res.append(None); continue
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        sx = math.sqrt(sum((x - mx) ** 2 for x in xs)); sy = math.sqrt(sum((y - my) ** 2 for y in ys))
        res.append(sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (sx * sy) if sx and sy else None)
    return res

def diff(series, k):
    return [None if i < k or series[i] is None or series[i - k] is None else series[i] - series[i - k]
            for i in range(len(series))]

# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True); ap.add_argument("--core", required=True)
    ap.add_argument("--ext", required=True); ap.add_argument("--cons-dir"); ap.add_argument("--out", required=True)
    ap.add_argument("--first-annual", default="2006"); ap.add_argument("--first-quarter", default="4Q16")
    a = ap.parse_args()
    cfg = json.load(open(a.config)); core = json.load(open(a.core)); ext = json.load(open(a.ext))
    for f in "AQ":
        ext.setdefault(f, {})
    inds = cfg["industries"]; memo = cfg.get("memo", [])
    vendors = sorted({v for m in inds.values() for v in m} | set(memo))
    res = OrderedDict(title=cfg.get("title"), names=cfg["names"], industries=inds, memo=memo)

    for freq, first in (("A", a.first_annual), ("Q", a.first_quarter)):
        plist_all = periods(freq, core[freq])
        vs = {v: vendor_series(freq, core, ext, v, plist_all) for v in vendors}
        start = plist_all.index(first) if first in plist_all else 0
        plist = plist_all[start:]
        flags = core["flags"][freq]
        aggs = {ind: aggregate(freq, vs, mem, flags.get(ind, {}), plist) for ind, mem in inds.items()}
        res[freq] = {"periods": plist, "vendor": {v: {p: vs[v][p] for p in plist} for v in vendors},
                     "agg": aggs, "flags": {ind: {v: {p: flags.get(ind, {}).get(v, {}).get(p, 0) for p in plist}
                                                  for v in mem} for ind, mem in inds.items()}}
        if freq == "A":
            res["A"]["iroic"] = {ind: incremental_roic(aggs[ind], vs, mem, flags.get(ind, {}), plist)
                                 for ind, mem in inds.items()}

    # ---- valuation
    val = core.get("val")
    if val:
        months = val["months"]
        vagg = {ind: val_aggregate(val, mem, ind) for ind, mem in inds.items()}
        fret = {ind: fwd_returns(val, mem, ind) for ind, mem in inds.items()}
        res["val"] = {"months": months, "agg": vagg, "fwd12": fret,
                      "vendor": {k: val.get(k) for k in ("pb", "pe", "pe2")}}
        res["val"]["quintiles"] = {ind: {"pb": quintile_table(vagg[ind]["pb"], fret[ind]),
                                         "pe": quintile_table([x if x and x > 0 else None for x in vagg[ind]["pe"]],
                                                              fret[ind])}
                                   for ind in inds}
        # quarter-end scatter: GM (calendar quarter) vs P/B
        sc = {}
        for ind in inds:
            pts = []
            for i, m in enumerate(months):
                q = month_to_q(m)
                if not q:
                    continue
                gm = res["Q"]["agg"][ind].get(q, {}).get("gm")
                pb = vagg[ind]["pb"][i]
                if gm is not None and pb is not None:
                    pts.append({"q": q, "gm": gm, "pb": pb, "pe": vagg[ind]["pe"][i]})
            sc[ind] = pts
        res["val"]["scatter"] = sc

    # ---- cycle position (latest value vs history)
    pos = {}
    metrics_q = ["gm", "em", "roic", "capint", "fcfm", "dio", "cap_da", "growth"]
    metrics_a = ["gm", "em", "roic", "capint", "fcfm", "cap_da", "growth"]
    for ind in inds:
        rows = {}
        Qa = res["Q"]["agg"][ind]; Aa = res["A"]["agg"][ind]
        for m in metrics_q:
            P = res["Q"]["periods"]
            ser = [(p, Qa[p].get(m)) for p in P]
            def cov(p):
                return len(Qa[p]["cov"].get(m) or Qa[p]["members"]) if Qa[p].get(m) is not None else 0
            # latest *complete* period: coverage at least the max of the previous 4 quarters
            last = (None, None); partial = None
            for i in range(len(P) - 1, -1, -1):
                if Qa[P[i]].get(m) is None:
                    continue
                prior = [cov(q) for q in P[max(0, i - 4):i]]
                if prior and cov(P[i]) < max(prior):
                    if partial is None:
                        partial = {"period": P[i], "value": Qa[P[i]][m],
                                   "members": Qa[P[i]]["cov"].get(m) or Qa[P[i]]["members"]}
                    continue
                last = (P[i], Qa[P[i]][m]); break
            hist = [x for _, x in ser if x is not None]
            aser = [Aa[p].get(m) for p in res["A"]["periods"] if Aa[p].get(m) is not None] if m in metrics_a else []
            rows[m] = {"last_period": last[0], "last": last[1], "pct_q": pctile(hist, last[1]),
                       "pct_a": pctile(aser, last[1]) if aser else None,
                       "min": min(hist) if hist else None, "med": st.median(hist) if hist else None,
                       "max": max(hist) if hist else None,
                       "a_min": min(aser) if aser else None, "a_max": max(aser) if aser else None,
                       "n_last": Qa[last[0]]["n"] if last[0] else 0,
                       "members_last": (Qa[last[0]]["cov"].get(m) or Qa[last[0]]["members"]) if last[0] else [],
                       "partial": partial}
        if val:
            for m in ("pb", "pe"):
                ser = res["val"]["agg"][ind][m]
                last_i = next((i for i in range(len(ser) - 1, -1, -1) if ser[i] is not None), None)
                hist = [x for x in ser if x is not None]
                if last_i is not None:
                    rows[m] = {"last_period": res["val"]["months"][last_i], "last": ser[last_i],
                               "pct_q": pctile(hist, ser[last_i]), "pct_a": None,
                               "min": min(hist), "med": st.median(hist), "max": max(hist)}
        for m, r in rows.items():
            if r.get("partial") and m in metrics_q:
                hist = [Qa[p].get(m) for p in res["Q"]["periods"] if Qa[p].get(m) is not None]
                r["partial"]["pct"] = pctile(hist, r["partial"]["value"])
        pos[ind] = rows
    res["position"] = pos

    # ---- peaks & troughs (annual GM zigzag, 5pp), with valuation where months exist
    pt = {}
    for ind in inds:
        Aa = res["A"]["agg"][ind]
        ser = [(p, Aa[p].get("gm")) for p in res["A"]["periods"] if Aa[p]["n"] > 0]
        turns = zigzag(ser, cfg.get("turn_threshold", 0.05))
        rows = []
        for i, (p, x, kind) in enumerate(turns):
            r = {"period": p, "kind": kind, "gm": x, "em": Aa[p].get("em"), "roic": Aa[p].get("roic"),
                 "capint": Aa[p].get("capint"), "fcfm": Aa[p].get("fcfm"), "growth": Aa[p].get("growth")}
            if i > 0:
                r["chg_gm"] = x - turns[i - 1][1]; r["years"] = int(p) - int(turns[i - 1][0])
            if val:
                idx = [j for j, m in enumerate(val["months"]) if m[:4] == p]
                for m in ("pb", "pe"):
                    xs = [res["val"]["agg"][ind][m][j] for j in idx if res["val"]["agg"][ind][m][j] is not None]
                    r[m] = sum(xs) / len(xs) if xs else None
            rows.append(r)
        # quarterly turns since 4Q16 for recent detail
        Qa = res["Q"]["agg"][ind]
        qser = [(p, Qa[p].get("gm")) for p in res["Q"]["periods"] if Qa[p]["n"] > 0]
        qturns = [{"period": p, "kind": k, "gm": x} for p, x, k in zigzag(qser, cfg.get("turn_threshold", 0.05))]
        pt[ind] = {"annual": rows, "quarterly": qturns}
    res["turns"] = pt

    # ---- lead/lag (quarterly, industry): DIO change vs future GM change; GM level vs future capex intensity
    ll = {}
    for ind in inds:
        Qa = res["Q"]["agg"][ind]; P = res["Q"]["periods"]
        gm = [Qa[p].get("gm") for p in P]; dio = [Qa[p].get("dio") for p in P]; ci = [Qa[p].get("capint") for p in P]
        c1 = lagcorr([-x if x is not None else None for x in diff(dio, 4)], diff(gm, 4))
        c2 = lagcorr(gm, ci)
        def best(c):
            ok = [(k, x) for k, x in enumerate(c) if x is not None]
            return max(ok, key=lambda t: t[1]) if ok else (None, None)
        ll[ind] = {"dio_leads_gm": c1, "dio_best": best(c1), "gm_leads_capint": c2, "capint_best": best(c2)}
    res["leadlag"] = ll

    # ---- consensus implied
    if a.cons_dir:
        import os
        C = {}
        for m in ("SALES", "INC_GROSS", "EBIT", "CAPEX"):
            f = os.path.join(a.cons_dir, f"cons_{m}.json")
            if os.path.exists(f):
                C[m] = json.load(open(f))
        idmap = cfg.get("consensus_ids", {})
        cons = {}
        for ind, mem in cfg.get("consensus_members", inds).items():
            rows = []
            for k in range(3):
                agg = {"SALES": 0, "INC_GROSS": 0, "EBIT": 0, "CAPEX": 0}; ok = {x: [] for x in agg}
                for v in mem:
                    fid = idmap.get(v)
                    for m in agg:
                        src = C.get(m, {}).get(fid)
                        if not src:
                            continue
                        val_k = src[k][2] if isinstance(src[k], list) else src[k]
                        if val_k is None:
                            continue
                        agg[m] += val_k; ok[m].append(v)
                s = agg["SALES"] or None
                label = None
                src = C.get("SALES", {}).get(idmap.get(mem[0]))
                rows.append({"fy": f"FY{k+1}", "sales": s,
                             "gm": agg["INC_GROSS"] / s if s and ok["INC_GROSS"] == ok["SALES"] else None,
                             "em": agg["EBIT"] / s if s and ok["EBIT"] == ok["SALES"] else None,
                             "capint": agg["CAPEX"] / s if s and ok["CAPEX"] == ok["SALES"] else None,
                             "members": ok["SALES"]})
            Aa = res["A"]["agg"][ind]
            hist_gm = [(p, Aa[p]["gm"]) for p in res["A"]["periods"] if Aa[p].get("gm") is not None]
            hist_em = [(p, Aa[p]["em"]) for p in res["A"]["periods"] if Aa[p].get("em") is not None]
            pk_gm = max(hist_gm, key=lambda t: t[1]) if hist_gm else (None, None)
            pk_em = max(hist_em, key=lambda t: t[1]) if hist_em else (None, None)
            per_v = {}
            for v in mem:
                fid = idmap.get(v); r = []
                for k in range(3):
                    s = (C.get("SALES", {}).get(fid) or [None] * 3)[k]
                    s = s[2] if isinstance(s, list) else s
                    pick = lambda m: (lambda x: x[2] if isinstance(x, list) else x)((C.get(m, {}).get(fid) or [None] * 3)[k])
                    gi, e, c = pick("INC_GROSS"), pick("EBIT"), pick("CAPEX")
                    fy = (C.get("SALES", {}).get(fid) or [[None, None]] * 3)[k]
                    r.append({"fy": fy[0] if isinstance(fy, list) else None, "end": fy[1] if isinstance(fy, list) else None,
                              "sales": s, "gm": div(gi, s), "em": div(e, s), "capint": div(c, s)})
                per_v[v] = r
            cons[ind] = {"agg": rows, "vendor": per_v, "peak_gm": pk_gm, "peak_em": pk_em}
        res["consensus"] = cons
    json.dump(res, open(a.out, "w"), default=lambda o: None)
    print("wrote", a.out)

if __name__ == "__main__":
    main()

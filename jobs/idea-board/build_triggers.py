#!/usr/bin/env python3
"""Idea board: market-data and theme triggers for one as_of date.

Each trigger is computed on its own over the whole universe (Bobby, 2026-12-22: criteria are ORs, not ANDs).
Reads FactSet and Insider Score outputs saved as JSON or CSV files (one file per tool call) and writes SQL that loads
public.idea_universe and public.idea_triggers. Evidence, business-model and numbers-gap triggers are computed in the
database by evidence_triggers.sql; combine.sql builds public.idea_board.

Usage: build_triggers.py inputs.json --as-of 2026-12-22 --out out_dir
inputs.json keys (file paths): universe, themes, exclude_long, weekly_px[], cons_eps{now,w4,w12}, cons_sales{now,w4,w12},
surprise_sales[], guide_qtr[], guide_ann[], ntm_eps_hist[], px_q[], ins_buys (csv), ins_sells_nonplan (csv).
Optional: sales_q_hist[], eps_q_hist[] (growth accelerating / decelerating, beats getting larger / smaller).
"""
import argparse, csv, datetime as dt, json, os, re, statistics as st
from collections import defaultdict

BBG_TO_FS = {'TT': 'TW', 'JT': 'JP', 'JP': 'JP', 'KS': 'KR', 'KR': 'KR', 'HK': 'HK', 'NA': 'NL', 'GR': 'DE',
             'FP': 'FR', 'CH': 'CN', 'US': 'US', 'IN': 'IN', 'IT': 'US', 'LN': 'GB'}


def to_fs(t):
    """Bloomberg-style ticker ('285A JT', 'ADBE US', 'NOW') to FactSet ('285A-JP', 'ADBE-US', 'NOW-US')."""
    p = t.replace('-', ' ').split()
    return f"{p[0]}-{BBG_TO_FS.get(p[1], p[1]) if len(p) > 1 else 'US'}"


def data(path):
    j = json.load(open(path))
    return j['data'] if isinstance(j, dict) else j


def pct_rank(d):
    """value -> percentile in (0, 1] within the dict's own distribution."""
    xs = sorted(v for v in d.values() if v is not None)
    n = len(xs)
    if not n:
        return {}
    out = {}
    for k, v in d.items():
        if v is None:
            continue
        lo = sum(1 for x in xs if x < v)
        eq = sum(1 for x in xs if x == v)
        out[k] = (lo + (eq + 1) / 2) / n
    return out


def coarse_group(s):
    s = (s or '').lower()
    rules = [('software', 'Software'), ('internet', 'Software'), ('cloud', 'Software'), ('it services', 'IT services'),
             ('consulting', 'IT services'), ('distribut', 'IT services'), ('wfe', 'Semicap'), ('equi', 'Semicap'),
             ('testing', 'Semicap'), ('packaging', 'Semicap'), ('dram', 'Memory & storage'), ('nand', 'Memory & storage'),
             ('hdd', 'Memory & storage'), ('storage', 'Memory & storage'), ('semi', 'Semis'), ('foundry', 'Semis'),
             ('compute', 'Semis'), ('analog', 'Semis'), ('optical', 'Optical & networking'), ('network', 'Optical & networking'),
             ('communications', 'Optical & networking'), ('power', 'Power & industrials'), ('utilit', 'Power & industrials'),
             ('electrical', 'Power & industrials'), ('construction', 'Power & industrials'), ('machinery', 'Power & industrials'),
             ('oil', 'Power & industrials'), ('coal', 'Power & industrials'), ('ipp', 'Power & industrials'),
             ('aerospace', 'Power & industrials'), ('gpu rental', 'Neoclouds & miners'), ('bitcoin', 'Neoclouds & miners'),
             ('bitminer', 'Neoclouds & miners'), ('odm', 'Hardware'), ('oem', 'Hardware'), ('pcb', 'Hardware'),
             ('connector', 'Hardware'), ('mlcc', 'Hardware'), ('passive', 'Hardware'), ('wafer', 'Semicap'), ('device', 'Hardware')]
    for k, g in rules:
        if k in s:
            return g
    return 'Other'


def rsi(px, n=14):
    gains = [max(px[i] - px[i - 1], 0) for i in range(len(px) - n, len(px))]
    losses = [max(px[i - 1] - px[i], 0) for i in range(len(px) - n, len(px))]
    g, l = sum(gains) / n, sum(losses) / n
    return 100.0 if l == 0 else 100 - 100 / (1 + g / l)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('inputs')
    ap.add_argument('--as-of', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    I = json.load(open(a.inputs))
    as_of = dt.date.fromisoformat(a.as_of)
    os.makedirs(a.out, exist_ok=True)

    U = json.load(open(I['universe']))
    TH = json.load(open(I['themes']))['themes']
    ex = json.load(open(I['exclude_long'])) if I.get('exclude_long') else {}
    excl = {to_fs(t) for t in (ex.get('names', {}) if isinstance(ex, dict) else ex)}   # {'names': {fs: reason}}
    by_fs = {x['fs']: x for x in U}

    # Theme names outside the universe join as theme-only names (no market data).
    for th in TH:
        if th['status'] not in ('confirmed', 'open'):
            continue
        for side in ('long', 'short'):
            for t in th.get(side, []):
                fs = to_fs(t)
                if fs not in by_fs:
                    by_fs[fs] = {'fs': fs, 't': t, 'name': t, 'tier': None, 'sub': None, 'rids': [], 'src': 'theme'}
    for fs, rids in I.get('extra_rids', {}).items():
        if fs in by_fs:
            by_fs[fs]['rids'] = rids

    # Peer group: Bobby's subsector if it has 4+ names, else a coarse group.
    sub_n = defaultdict(int)
    for x in by_fs.values():
        if x.get('sub'):
            sub_n[x['sub']] += 1
    for x in by_fs.values():
        s = x.get('sub') or x.get('research_subsector')
        x['group'] = x['sub'] if x.get('sub') and sub_n[x['sub']] >= 4 else coarse_group(s)

    trig = []   # (fs, trigger, direction, strength, value, detail)
    flags = defaultdict(list)
    def fire(fs, trigger, direction, strength, value, detail):
        if strength > 0:
            trig.append((fs, trigger, direction, min(int(strength), 3), value, detail))

    # ---------- weekly prices: technical ----------
    W = defaultdict(list)
    for p in I['weekly_px']:
        for r in data(p):
            if r.get('price'):
                W[r['requestId']].append((r['date'], r['price'], r.get('volume') or 0))
    tech, r13 = {}, {}
    for fs, s in W.items():
        s.sort()
        px = [p for _, p, _ in s]
        vol = [v for _, _, v in s]
        if len(px) < 45:
            continue
        ma40 = st.mean(px[-40:])
        ma40_then = st.mean(px[-44:-4])
        vr = st.mean(vol[-3:]) / max(st.mean(vol[-23:-3]), 1)
        tech[fs] = {
            'last': px[-1], 'r13': px[-1] / px[-14] - 1, 'r4': px[-1] / px[-5] - 1,
            'new_high': max(px[-2:]) >= max(px[-52:-2]), 'new_low': min(px[-2:]) <= min(px[-52:-2]),
            'cross_up': px[-5] < ma40_then and px[-1] > ma40 and vr >= 1.3,
            'cross_dn': px[-5] > ma40_then and px[-1] < ma40 and vr >= 1.3,
            'rsi': rsi(px), 'vol_ratio': vr, 'vs_ma40': px[-1] / ma40 - 1, 'date': s[-1][0]}
        r13[fs] = tech[fs]['r13']
    grp_med = defaultdict(list)
    for fs, v in r13.items():
        grp_med[by_fs.get(fs, {}).get('group', 'Other')].append(v)
    uni_med = st.median(r13.values()) if r13 else 0
    rs = {}
    for fs, v in r13.items():
        g = grp_med[by_fs.get(fs, {}).get('group', 'Other')]
        rs[fs] = v - (st.median(g) if len(g) >= 4 else uni_med)
    rs_p = pct_rank(rs)
    for fs, t in tech.items():
        L = [w for w, ok in (('52-week high', t['new_high']), ('crossed above 40-week line on volume', t['cross_up']),
                             ('top-decile 13-week strength vs peers', rs_p.get(fs, .5) >= .9)) if ok]
        S = [w for w, ok in (('52-week low', t['new_low']), ('crossed below 40-week line on volume', t['cross_dn']),
                             ('bottom-decile 13-week strength vs peers', rs_p.get(fs, .5) <= .1)) if ok]
        d = {'r13': round(t['r13'], 3), 'rs_vs_peers': round(rs[fs], 3), 'rsi_w': round(t['rsi']), 'vs_40w': round(t['vs_ma40'], 3)}
        fire(fs, 'technical', 'long', len(L), round(t['r13'], 4), {**d, 'why': '; '.join(L)})
        fire(fs, 'technical', 'short', len(S), round(t['r13'], 4), {**d, 'why': '; '.join(S)})
        if t['rsi'] >= 80:
            flags[fs].append({'flag': 'overbought', 'side': 'long', 'why': f"weekly RSI {t['rsi']:.0f}"})
        if t['rsi'] <= 25:
            flags[fs].append({'flag': 'oversold', 'side': 'short', 'why': f"weekly RSI {t['rsi']:.0f}"})
        if t['r13'] >= .5:
            flags[fs].append({'flag': 'late', 'side': 'long', 'why': f"up {t['r13']:.0%} in 13 weeks"})
        if t['r13'] <= -.4:
            flags[fs].append({'flag': 'late', 'side': 'short', 'why': f"down {-t['r13']:.0%} in 13 weeks"})

    # ---------- consensus: revisions (same fiscal year at each date, so the fiscal roll does not bias it) ----------
    def snap(path):
        d = defaultdict(dict)
        for r in data(path):
            if r.get('mean') is not None:
                d[r['requestId']][r['fiscalYear']] = r['mean']
        return d
    rev = {}
    for m in ('eps', 'sales'):
        now, w4, w12 = (snap(I[f'cons_{m}'][k]) for k in ('now', 'w4', 'w12'))
        for fs in now:
            for lbl, then in (('4', w4), ('12', w12)):
                common = set(now[fs]) & set(then.get(fs, {}))
                if not common:
                    continue
                fy = max(common)
                a0, b0 = now[fs][fy], then[fs][fy]
                if abs(b0) < 1e-9 or (m == 'eps' and abs(b0) < .02):
                    continue
                rev.setdefault(fs, {})[f'{m}{lbl}'] = max(min((a0 - b0) / abs(b0), 1.0), -1.0)
    P = {k: pct_rank({fs: v.get(k) for fs, v in rev.items()}) for k in ('eps4', 'eps12', 'sales4', 'sales12')}
    for fs, v in rev.items():
        ps = [P[k][fs] for k in P if fs in P[k]]
        if len(ps) < 2:
            continue
        comp = st.mean(ps)
        d = {k: round(x, 4) for k, x in v.items()}
        d['pctl'] = round(comp, 3)
        up = max(v.get('eps12', -1), v.get('sales12', -1)) > 0
        dn = min(v.get('eps12', 1), v.get('sales12', 1)) < 0
        sL = 3 if comp >= .98 else 2 if comp >= .95 else 1 if comp >= .9 else 0
        sS = 3 if comp <= .02 else 2 if comp <= .05 else 1 if comp <= .1 else 0
        why_l, why_s = ([f"top {1 - comp:.0%} of revisions"] if sL else []), ([f"bottom {comp:.0%} of revisions"] if sS else [])
        # Divergence is judged against peers: in a broad sell-off most stocks are down while estimates rise.
        r, rv = r13.get(fs), rs.get(fs)
        if rv is not None and v.get('eps12', 0) >= .10 and rv <= -.15:
            sL = max(sL, 1); why_l.append(f"EPS +{v['eps12']:.0%} in 12 weeks while stock {r:.0%} ({rv:+.0%} vs peers)")
        if rv is not None and v.get('eps12', 0) <= -.10 and rv >= .15:
            sS = max(sS, 1); why_s.append(f"EPS {v['eps12']:.0%} in 12 weeks while stock {r:+.0%} ({rv:+.0%} vs peers)")
        if up:
            fire(fs, 'revisions', 'long', sL, v.get('eps12'), {**d, 'why': '; '.join(why_l)})
        if dn:
            fire(fs, 'revisions', 'short', sS, v.get('eps12'), {**d, 'why': '; '.join(why_s)})

    # ---------- earnings change: guide vs consensus, sales surprise ----------
    recent = lambda s, days: s and (as_of - dt.date.fromisoformat(s[:10])).days <= days
    G = defaultdict(list)
    for key in ('guide_qtr', 'guide_ann'):
        for p in I[key]:
            for r in data(p):
                if r.get('meanSurpriseAmtPercent') is None or not recent(r.get('guidanceDate'), 120):
                    continue
                # FactSet returns this field as a fraction (0.187 = 18.7%); check against amount / meanBefore.
                pct = r['meanSurpriseAmtPercent']
                if r.get('meanSurpriseAmt') and r.get('meanBefore'):
                    pct = r['meanSurpriseAmt'] / abs(r['meanBefore'])
                if abs(pct) > 1:      # >100% vs consensus is almost always a data or definition break
                    continue
                G[r['requestId']].append((r['guidanceDate'], key, r['fiscalYear'], r.get('fiscalPeriod'), pct * 100))
    SU = {}
    for p in I['surprise_sales']:
        for r in data(p):
            if r.get('surprisePercent') is None or not recent(r.get('surpriseDate'), 100) or abs(r['surprisePercent']) > 100:
                continue
            k = r['requestId']
            if k not in SU or r['surpriseDate'] > SU[k][0]:
                SU[k] = (r['surpriseDate'], r['surprisePercent'], r.get('fiscalYear'), r.get('fiscalPeriod'))
    for fs in set(G) | set(SU):
        parts = {'long': [], 'short': []}
        for gd, key, fy, fp, g in sorted(G.get(fs, []), reverse=True)[:2]:
            lbl = f"{'Q' + str(fp) if key == 'guide_qtr' else 'FY'}{fy} sales guide {g:+.1f}% vs consensus ({gd})"
            big = abs(g) > 50          # usually M&A or a definition change (e.g. a merger in the guide, not in consensus)
            lbl += ' (check data: >50%)' if big else ''
            if g >= 8:
                parts['long'].append((1 if big else 3 if g >= 25 else 2 if g >= 15 else 1, lbl))
            elif g <= -3:
                parts['short'].append((1 if big else 3 if g <= -12 else 2 if g <= -6 else 1, lbl))
        if fs in SU:
            sd, sp, fy, fp = SU[fs]
            big = abs(sp) > 50
            lbl = f"sales {sp:+.1f}% vs consensus (reported {sd})" + (' (check data: >50%)' if big else '')
            if sp >= 10:
                parts['long'].append((1 if big else 2 if sp >= 20 else 1, lbl))
            elif sp <= -2:
                parts['short'].append((1 if big else 2 if sp <= -5 else 1, lbl))
        for side, ps in parts.items():
            if ps:
                fire(fs, 'earnings_change', side, max(s for s, _ in ps), None, {'why': '; '.join(w for _, w in ps)})

    # ---------- growth and beat trends (Bobby, 2026-12-23: "accelerating growth and decelerating growth ... beats are
    # getting smaller, beats are getting larger"). Reported quarterly sales (FactSet surpriseAfter in local currency, so
    # y/y is not moved by FX) and the sales and EPS surprise vs consensus for the last four quarters. Inputs: sales_q_hist[]
    # (SALES surprise QTR, monthly samples over ~21 months, plus a same-day snapshot) and eps_q_hist[] (EPS, ~16 months). ----
    def qhist(paths):
        H = defaultdict(dict)
        for p in paths or []:
            for r in data(p):
                if r.get('fiscalPeriod') and r.get('surpriseDate'):
                    H[r['requestId']][(r['fiscalYear'], r['fiscalPeriod'])] = r
        return H
    pq = lambda k: (k[0], k[1] - 1) if k[1] > 1 else (k[0] - 1, 4)
    def chain(q, n):
        k0 = max(q, key=lambda k: q[k]['surpriseDate'])
        ks = [k0]
        for _ in range(n):
            ks.append(pq(ks[-1]))
        return k0, ks
    SH, EQ = qhist(I.get('sales_q_hist')), qhist(I.get('eps_q_hist'))
    # size floor as in the numbers gap: LTM sales >= $400m (USD actuals), so tiny or pre-revenue bases do not swing
    LTMU = {}
    for p in I.get('actual_sales_q') or []:
        for r in data(p):
            if r.get('surpriseAfter') is not None and r.get('fiscalPeriod'):
                LTMU.setdefault(r['requestId'], {})[(r['fiscalYear'], r['fiscalPeriod'])] = (r['surpriseDate'], r['surpriseAfter'])
    LTMU = {k: sum(x[1] for x in sorted(v.values(), reverse=True)[:4]) for k, v in LTMU.items() if len(v) >= 4}
    big_enough = lambda fs: LTMU.get(fs, 0) >= 400
    for fs, q in SH.items():
        if fs not in by_fs or not big_enough(fs):
            continue
        k0, ks = chain(q, 7)
        if not recent(q[k0]['surpriseDate'], 120):
            continue
        def yoy(i):
            a, b = q.get(ks[i]), q.get(ks[i + 4])
            va, vb = (a or {}).get('surpriseAfter'), (b or {}).get('surpriseAfter')
            return None if va is None or vb is None or vb <= 0 or va < 0 else (va / vb - 1) * 100
        g = [yoy(i) for i in range(3)]
        if g[0] is None or g[1] is None or any(abs(x) > 300 for x in g if x is not None):
            continue
        d1, d2 = g[0] - g[1], (g[1] - g[2]) if g[2] is not None else None
        thr = max(5.0, 0.25 * abs(g[1]))          # 5pp, or a quarter of the prior rate for fast growers
        if abs(d1) < thr:
            continue
        same = d2 is not None and d2 * d1 > 0 and abs(d2) >= thr / 2
        turn = d2 is not None and d2 * d1 < 0 and abs(d2) >= thr / 2
        # Capped at 2: one earnings report is one input, so it supports an idea but cannot make tier A alone with one weak
        # helper. 2 = second straight quarter, an inflection, or a change of 3x the threshold.
        sg = 2 if same or turn or abs(d1) >= 3 * thr else 1
        why = (('Inflection: ' if turn else '') + f"FQ{k0[1]} {k0[0]} sales {g[0]:+.0f}% y/y {'▲' if d1 > 0 else '▼'} from {g[1]:+.0f}% "
               f"({d1:+.0f}pp {'accel' if d1 > 0 else 'decel'}; " + ('2nd straight quarter' if same else f'prior quarter {d2:+.0f}pp' if d2 is not None else 'one quarter of history')
               + f"), reported {q[k0]['surpriseDate']}, local currency")
        fire(fs, 'growth_accel' if d1 > 0 else 'growth_decel', 'long' if d1 > 0 else 'short', sg, round(d1, 1),
             {'why': why, 'yoy_pct': [None if x is None else round(x, 1) for x in g]})
    def beat_trend(q, cap, eps=False):
        if not q:
            return None
        k0, ks = chain(q, 3)
        if not recent(q[k0]['surpriseDate'], 120):
            return None
        ok = lambda r: r and r.get('surprisePercent') is not None and abs(r['surprisePercent']) <= cap and (not eps or (r.get('surpriseBefore') or 0) > 0)
        v = [q[k]['surprisePercent'] if ok(q.get(k)) else None for k in ks]   # sales beyond +-25% is usually a definition break;
        if any(x is None for x in v[:3]):                                     # EPS only where consensus expected a profit
            return None
        prior = [x for x in v[1:] if x is not None]
        return {'k0': k0, 'date': q[k0]['surpriseDate'], 'v': v, 'd': v[0] - st.mean(prior), 'avg': st.mean(prior),
                'up3': v[0] > v[1] > v[2], 'dn3': v[0] < v[1] < v[2]}
    for fs in set(SH) | set(EQ):
        if fs not in by_fs or not big_enough(fs):
            continue
        bs, be = beat_trend(SH.get(fs), 25), beat_trend(EQ.get(fs), 40, eps=True)
        for side in ('long', 'short'):
            sg, parts = 0, []
            for b, nm, t1, t2 in ((bs, 'Sales', 2.0, 5.0), (be, 'EPS', 7.0, 20.0)):
                if not b:
                    continue
                hit = b['d'] >= t1 and b['v'][0] > 0 if side == 'long' else b['d'] <= -t1
                if not hit:
                    continue
                run = b['up3'] if side == 'long' else b['dn3']
                sg += 1 if not sg else 0                                  # one point for the first metric that fires
                sg += (1 if run else 0) + (1 if abs(b['d']) >= t2 else 0) + (1 if parts else 0)   # both metrics agree: +1
                parts.append(f"{nm} {'beat' if b['v'][0] >= 0 else 'miss'} {b['v'][0]:+.1f}% vs consensus in FQ{b['k0'][1]} {b['k0'][0]} "
                             f"vs {b['avg']:+.1f}% avg of the prior {len(b['v']) - 1 if b['v'][3] is not None else 2} ({b['d']:+.1f}pp"
                             + ('; 3rd straight ' + ('larger' if side == 'long' else 'smaller') if run else '') + f"), reported {b['date']}")
            if parts:
                fire(fs, 'beats_up' if side == 'long' else 'beats_down', side, max(1, min(2, sg)),   # capped at 2, as growth
                     round((bs or be)['d'], 2), {'why': '; '.join(parts)})

    # ---------- valuation: NTM P/E vs own 5-year history and vs peers ----------
    EH = defaultdict(dict)
    for p in I['ntm_eps_hist']:
        for r in data(p):
            if r.get('mean') is not None:
                EH[r['requestId']][r['estimateDate'][:7]] = r['mean']
    PQ = defaultdict(dict)
    for p in I['px_q']:
        for r in data(p):
            if r.get('price'):
                PQ[r['requestId']][r['date'][:7]] = r['price']
    pe_now, pe_own = {}, {}
    for fs, e in EH.items():
        if not e or fs not in tech:
            continue
        last_m = max(e)
        if e[last_m] <= 0:
            continue
        cur = tech[fs]['last'] / e[last_m]
        hist = [PQ[fs][m] / e[m] for m in e if m != last_m and m in PQ.get(fs, {}) and e[m] > 0]
        pe_now[fs] = cur
        if len(hist) >= 12:
            pe_own[fs] = (sum(1 for h in hist if h < cur) / len(hist), st.median(hist), len(hist))
    grp_pe = defaultdict(list)
    for fs, v in pe_now.items():
        grp_pe[by_fs.get(fs, {}).get('group', 'Other')].append(v)
    all_med = st.median(pe_now.values()) if pe_now else 1
    rel = {fs: v / (st.median(grp_pe[by_fs.get(fs, {}).get('group', 'Other')])
                    if len(grp_pe[by_fs.get(fs, {}).get('group', 'Other')]) >= 4 else all_med) for fs, v in pe_now.items()}
    rel_p = pct_rank(rel)
    disc_p = pct_rank({fs: pe_now[fs] / v[1] for fs, v in pe_own.items() if v[1] > 0})
    val_p = pct_rank({fs: (disc_p[fs] + rel_p[fs]) / 2 for fs in disc_p if fs in rel_p})
    for fs, cur in pe_now.items():
        own = pe_own.get(fs)
        rp = rel_p.get(fs)
        d = {'pe_ntm': round(cur, 1), 'vs_peers': round(rel[fs], 2), 'peer_pctl': round(rp, 2) if rp is not None else None,
             'group': by_fs.get(fs, {}).get('group')}
        if own:
            d.update({'own_pctl': round(own[0], 2), 'pe_5y_median': round(own[1], 1), 'n_hist': own[2]})
        o = own[0] if own else None
        # Ranked across the universe, so a market-wide de-rating does not make everything 'cheap'.
        vc = val_p.get(fs)
        if vc is not None:
            d['val_pctl'] = round(vc, 3)
        cheap = 0 if (vc is None or o > .25) else 3 if vc <= .02 else 2 if vc <= .05 else 1 if vc <= .10 else 0
        rich = 0 if (vc is None or o < .75) else 3 if vc >= .98 else 2 if vc >= .95 else 1 if vc >= .90 else 0
        txt = f"{cur:.0f}x NTM P/E" + (f", {o:.0%} percentile of own 5y (median {own[1]:.0f}x)" if own else '') + f", {rel[fs]:.2f}x peers"
        fire(fs, 'cheap', 'long', cheap, round(cur, 2), {**d, 'why': txt})
        fire(fs, 'expensive', 'short', rich, round(cur, 2), {**d, 'why': txt})
        grp = (by_fs.get(fs, {}).get('group') or '').lower()
        if (cheap or rich) and any(k in grp for k in ('dram', 'nand', 'memory', 'hdd', 'storage')):
            flags[fs].append({'flag': 'cyclical P/E', 'side': 'both', 'why': 'P/E looks cheap at peak earnings and rich at the trough'})

    # ---------- numbers gap: Street NTM sales vs a run-rate flex ----------
    # Actual quarterly sales come from FactSet surprise data (surpriseAfter, consensus basis, USD). If growth only
    # slows to 3/4 of today's y/y rate (the guided next quarter when there is a guide; capped at +100%), how far is
    # next-12-month sales from Street? Seasonality-safe: compares against the same quarters a year earlier (LTM).
    if I.get('actual_sales_q') and I.get('ntm_sales'):
        AQS = defaultdict(dict)
        for p in I['actual_sales_q']:
            for r in data(p):
                if r.get('surpriseAfter') is not None and r.get('fiscalPeriod'):
                    AQS[r['requestId']][(r['fiscalYear'], r['fiscalPeriod'])] = (r['surpriseAfter'], r['surpriseDate'])
        NTMS = {r['requestId']: r['mean'] for r in data(I['ntm_sales']) if r.get('mean')}
        GQ = {}
        for p in I['guide_qtr']:
            for r in data(p):
                if r.get('guidanceMidpoint') and r.get('currency') == 'USD' and recent(r.get('guidanceDate'), 120):
                    k = (r['requestId'], r['fiscalYear'], r['fiscalPeriod'])
                    if k not in GQ or r['guidanceDate'] > GQ[k][1]:
                        GQ[k] = (r['guidanceMidpoint'], r['guidanceDate'])
        prev_q = lambda k: (k[0], k[1] - 1) if k[1] > 1 else (k[0] - 1, 4)
        next_q = lambda k: (k[0], k[1] + 1) if k[1] < 4 else (k[0] + 1, 1)
        for fs, q in AQS.items():
            if fs not in NTMS or fs not in by_fs:
                continue
            k0 = max(q, key=lambda k: q[k][1])
            ks = [k0]
            for _ in range(4):
                ks.append(prev_q(ks[-1]))
            if not all(k in q for k in ks):
                continue
            ltm = sum(q[k][0] for k in ks[:4])
            if ltm < 400 or q[ks[4]][0] <= 0:          # skip sub-$400m revenue bases (USD millions)
                continue
            yoy = q[k0][0] / q[ks[4]][0] - 1
            g, basis = yoy, f"FQ{k0[1]} {k0[0]} sales {yoy:+.0%} y/y"
            gq = GQ.get((fs,) + next_q(k0))
            if gq and q[ks[3]][0] > 0:
                g = gq[0] / q[ks[3]][0] - 1
                basis = f"guide for FQ{next_q(k0)[1]} {next_q(k0)[0]} {g:+.0%} y/y (last quarter {yoy:+.0%})"
            if abs(g) > 3:
                continue
            street = NTMS[fs] / ltm - 1
            flex = 0.75 * min(g, 1.0) if g > 0 else g
            gap_l = (1 + flex) / (1 + street) - 1      # long: Street below even a slowing run-rate
            gap_s = (1 + g) / (1 + street) - 1         # short: Street needs growth above today's full rate
            sL = 3 if gap_l >= .35 else 2 if gap_l >= .20 else 1 if gap_l >= .10 else 0
            sS = 3 if gap_s <= -.40 else 2 if gap_s <= -.25 else 1 if gap_s <= -.15 else 0
            shift = street > 1.0 or g < -.5             # revenue base in transition (new business, divestiture)
            if shift:
                sL, sS = min(sL, 1), min(sS, 1)
            note = ' (revenue base in transition: check)' if shift else ''
            d = {'growth_now': round(g, 3), 'yoy_last_q': round(yoy, 3), 'street_ntm_growth': round(street, 3),
                 'gap_long': round(gap_l, 3), 'gap_short': round(gap_s, 3), 'ltm': round(ltm), 'ntm_cons': round(NTMS[fs])}
            fire(fs, 'numbers_gap', 'long', sL, round(gap_l, 4), {**d, 'why':
                 f"{basis}; Street NTM sales {street:+.0%} vs LTM; if growth slows to {flex:+.0%}, NTM sales {gap_l:+.0%} vs Street{note}"})
            fire(fs, 'numbers_gap', 'short', sS, round(gap_s, 4), {**d, 'why':
                 f"{basis}; Street NTM sales {street:+.0%} vs LTM needs growth above today's; at today's rate NTM sales {gap_s:+.0%} vs Street{note}"})
            grp = (by_fs[fs].get('group') or '').lower()
            if (sL or sS) and any(k in grp for k in ('memory', 'storage')):
                flags[fs].append({'flag': 'cyclical revenue', 'side': 'both',
                                  'why': 'run-rate growth at a cycle peak or trough overstates the gap'})

    # ---------- flags: small-cap shorts (squeeze risk) and the next print ----------
    if I.get('shares_out'):
        for r in data(I['shares_out']):
            fs, sh = r['requestId'], r.get('value')
            if not sh or fs not in tech or not fs.endswith('-US'):
                continue
            mcap = sh * tech[fs]['last'] / 1e3                  # USD bn (shares in millions, US listings in USD)
            if 0.05 <= mcap < 2.5:
                flags[fs].append({'flag': 'small-cap short', 'side': 'short',
                                  'why': f"${mcap:.1f}bn market cap: squeeze risk (SMR lesson)"})
    if I.get('calendar'):
        nxt = {}
        for r in data(I['calendar']):
            d0 = (r.get('eventDateTime') or '')[:10]
            if not d0 or d0 < a.as_of:
                continue
            k = r['requestId']
            conf = r.get('eventType') != 'ProjectedEarningsRelease'
            if k not in nxt or d0 < nxt[k][0]:
                nxt[k] = (d0, conf)
        for fs, (d0, conf) in nxt.items():
            days = (dt.date.fromisoformat(d0) - as_of).days
            if fs in by_fs and days <= 30:
                flags[fs].append({'flag': f'reports in {days}d', 'side': 'both',
                                  'why': f"{'confirmed' if conf else 'projected'} {d0}"})

    # ---------- insiders ----------
    def rows(path):
        seen = {}
        for r in csv.DictReader(open(path)):
            k = (r['ticker'], r['insider'], r['pos_type'])
            seen[k] = seen.get(k, 0) + abs(float(r['value'] or 0))
        return seen
    buys = rows(I['ins_buys'])
    tb = defaultdict(lambda: {'csuite': 0.0, 'total': 0.0, 'n': 0, 'who': []})
    for (t, who, pos), v in buys.items():
        x = tb[t]
        x['total'] += v; x['n'] += 1; x['who'].append(f"{who} ({pos}) ${v / 1e6:.2f}M")
        if pos in ('CEO', 'CFO'):
            x['csuite'] += v
    for t, x in tb.items():
        # C-suite: >= $250k = 1, >= $1m = 2, >= $10m (or >= $1m with 3+ buyers) = 3; breadth: 3+ buyers = 1, 5+ = 2
        cs = 3 if (x['csuite'] >= 1e7 or (x['csuite'] >= 1e6 and x['n'] >= 3)) else 2 if x['csuite'] >= 1e6 else 1 if x['csuite'] >= 2.5e5 else 0
        s = max(cs, 2 if x['n'] >= 5 else 1 if x['n'] >= 3 else 0, 1 if x['total'] >= 1e6 else 0)
        fire(f'{t}-US', 'insider_buy', 'long', s, round(x['total']),
             {'buyers': x['n'], 'csuite_usd': round(x['csuite']), 'why': '; '.join(sorted(x['who'], key=len)[:4]) + ' (open market, 90 days)'})
    sells = rows(I['ins_sells_nonplan'])
    ts = defaultdict(lambda: {'v': 0.0, 'pos': set(), 'who': []})
    for (t, who, pos), v in sells.items():
        ts[t]['v'] += v; ts[t]['pos'].add(pos); ts[t]['who'].append(f"{who} ({pos}) ${v / 1e6:.2f}M")
    for t, x in ts.items():
        s = (2 if x['v'] >= 5e6 else 1 if x['v'] >= 1e6 else 0) + (1 if {'CEO', 'CFO'} <= x['pos'] and x['v'] >= 1e6 else 0)
        fire(f'{t}-US', 'insider_sell', 'short', s, round(x['v']),
             {'why': '; '.join(x['who']) + ' (outside 10b5-1 plans, 90 days)'})

    # ---------- themes: a trigger for confirmed and open themes; proposed themes are labels only ----------
    labels = defaultdict(set)
    for th in TH:
        for side in ('long', 'short'):
            for t in th.get(side, []):
                fs = to_fs(t)
                labels[fs].add(th['key'])
                if th['status'] in ('confirmed', 'open'):
                    fire(fs, 'theme', side, 1, None, {'theme': th['key'], 'why': f"{th['name']} ({th['status']}, {th['stance']})"})
        for t in th.get('exposed_book_longs', []):
            labels[to_fs(t)].add(th['key'])
            flags[to_fs(t)].append({'flag': 'theme risk', 'side': 'long', 'why': th['name']})
    # One theme trigger per name and side: keep the strongest, list all themes.
    merged = {}
    for r in trig:
        if r[1] != 'theme':
            continue
        k = (r[0], r[2])
        if k in merged:
            merged[k][5]['why'] += '; ' + r[5]['why']
        else:
            merged[k] = list(r)
    trig = [r for r in trig if r[1] != 'theme'] + [tuple(v) for v in merged.values()]

    for fs in excl:
        why = ex.get('names', {}).get(fs) if isinstance(ex, dict) else None
        flags[fs].append({'flag': 'stay-away long', 'side': 'long', 'why': why or 'store/ideas/exclude_long.json'})

    # ---------- write SQL ----------
    q = lambda s: 'null' if s is None else "'" + str(s).replace("'", "''") + "'"
    j = lambda o: q(json.dumps(o, separators=(',', ':'), default=float)) + '::jsonb'
    uni_rows = []
    for fs, x in sorted(by_fs.items()):
        rids = 'array[' + ','.join(str(i) for i in x.get('rids') or []) + ']::bigint[]'
        uni_rows.append(f"({q(a.as_of)},{q(fs)},{q(x['t'])},{q(x.get('name'))},{rids},{q(x.get('group'))},"
                        f"{q(x.get('tier'))},{q(x.get('src'))},{q('{' + ','.join(sorted(labels.get(fs, []))) + '}')}::text[],"
                        f"{j(flags.get(fs, []))})")
    with open(os.path.join(a.out, '10_universe.sql'), 'w') as f:
        f.write(f"delete from public.idea_universe where as_of = {q(a.as_of)};\n")
        f.write('insert into public.idea_universe (as_of, fs_id, ticker, company, research_ids, peer_group, tier, src, themes, flags) values\n')
        f.write(',\n'.join(uni_rows) + ';\n')
    tr_rows = []
    for fs, trigger, side, s, val, d in trig:
        x = by_fs.get(fs)
        if not x:
            continue
        rid = (x.get('rids') or [None])[0]
        tr_rows.append(f"({q(a.as_of)},{q(x['t'])},{q(fs)},{rid if rid else 'null'},{q(trigger)},{q(side)},{s},"
                       f"{'null' if val is None else val},{j(d)},'build_triggers.py')")
    with open(os.path.join(a.out, '20_market_triggers.sql'), 'w') as f:
        f.write(f"delete from public.idea_triggers where as_of = {q(a.as_of)} and source = 'build_triggers.py';\n")
        f.write('insert into public.idea_triggers (as_of, ticker, fs_id, research_id, trigger, direction, strength, value, detail, source) values\n')
        f.write(',\n'.join(tr_rows) + ';\n')

    with open(os.path.join(a.out, 'universe_out.json'), 'w') as f:
        json.dump([{'fs': fs, 't': x['t'], 'name': x.get('name'), 'group': x.get('group'), 'tier': x.get('tier'),
                    'src': x.get('src'), 'rids': x.get('rids') or [], 'themes': sorted(labels.get(fs, [])),
                    'flags': flags.get(fs, [])} for fs, x in sorted(by_fs.items())], f, default=float, indent=0)
    with open(os.path.join(a.out, 'triggers.json'), 'w') as f:
        json.dump([{'fs': fs, 'ticker': by_fs[fs]['t'], 'trigger': t, 'direction': sd, 'strength': s, 'value': v, 'detail': d}
                   for fs, t, sd, s, v, d in trig if fs in by_fs], f, default=float, indent=0)

    summ = defaultdict(lambda: defaultdict(int))
    for _, trigger, side, s, _, _ in trig:
        summ[f'{trigger}:{side}'][s] += 1
    print(json.dumps({k: dict(v) for k, v in sorted(summ.items())}, indent=0))
    print('universe', len(uni_rows), 'triggers', len(tr_rows))


if __name__ == '__main__':
    main()

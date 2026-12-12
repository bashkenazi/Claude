"""Stock signals backtest for the Leading indicators tab of Bobby Tech Daily.

Input (downloaded from the Snowflake stage SRS_ANALYSTS.BOBBY_ASHKENAZI.LI_BT_STAGE, see README):
  raw/panel.json.gz  weekly panel from view LI_BT_P (prices, signals, forward returns)
  raw/kpi.json       which Visible Alpha KPI fed the revision signals, per name
  li_data.json       the existing leading-indicator study (li/data.json on the page) for sector, tier and company names
Output:
  out/bt.json        {overview, docs: {<stock key>: doc}} served as li/bt.json beside the page

Usage: python3 -I build_bt.py <workdir>
"""
import gzip, json, math, os, sys
from datetime import date
import numpy as np
import pandas as pd

WD = sys.argv[1] if len(sys.argv) > 1 else '.'
AS_OF = date.today().isoformat()

SIGS = {
    # key: (label, unit text, family, how to show the value)
    'ext40': ('Stretch vs 40-week average', '% above (+) or below (-) the 40-week (about 200-day) average', 'Price', 'pct'),
    'mom13': ('13-week return', '% price return over 13 weeks', 'Price', 'pct'),
    'rel13': ('13-week return vs coverage', 'log pts vs the equal-weight coverage universe', 'Price', 'pct'),
    'mom12_1': ('12-month momentum', '% return over 12 months, skipping the last month', 'Price', 'pct'),
    'dd52': ('Distance from 52-week high', '% below the 52-week high', 'Price', 'pct'),
    'rsi14': ('14-week RSI', 'RSI on weekly closes, 0-100', 'Price', 'num'),
    'trend_age': ('Trend age', 'weeks above (+) or below (-) the 40-week average', 'Price', 'int'),
    'volr': ('Volume surge', '4-week vs 26-week average daily volume, x', 'Positioning', 'x'),
    'crowd': ('UBS crowding', 'UBS crowding factor (software names only)', 'Positioning', 'num'),
    'crowd_chg13': ('Change in UBS crowding', '13-week change in UBS crowding factor', 'Positioning', 'num'),
    'rev_rev13': ('Revenue revisions', '% change in next-12-month revenue consensus over 13 weeks', 'Estimates', 'pct'),
    'eps_rev13': ('EPS revisions', '% change in next-12-month EPS consensus over 13 weeks', 'Estimates', 'pct'),
    'pe_z3y': ('Forward P/E vs own 3 years', 'z-score of P/E on next-12-month EPS vs its trailing 3 years', 'Valuation', 'num'),
}
COLS = {'ext': 'ext40', 'm13': 'mom13', 'r13': 'rel13', 'm121': 'mom12_1', 'dd': 'dd52', 'rsi': 'rsi14', 'ta': 'trend_age', 'vr': 'volr',
        'cr': 'crowd', 'cc': 'crowd_chg13', 'rr': 'rev_rev13', 'er': 'eps_rev13', 'pz': 'pe_z3y'}
START = {'NBIS': '2024-10-25'}  # NBIS_NL prices before the Oct-2024 relisting are Yandex
MIN_N = 52          # weeks of paired history needed to test a signal
OVERLAP = 13        # 13-week forward windows overlap; shrink the sample for t-stats


def r(x, d=4):
    if x is None:
        return None
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return None if (math.isnan(x) or math.isinf(x)) else round(x, d)


def spearman(a, b):
    if len(a) < 10:
        return None
    ra, rb = pd.Series(a).rank().values, pd.Series(b).rank().values
    if np.std(ra) == 0 or np.std(rb) == 0:
        return None
    return float(np.corrcoef(ra, rb)[0, 1])


def tstat(ic, n):
    ne = n / OVERLAP
    if ic is None or ne <= 3 or abs(ic) >= 1:
        return None
    return ic * math.sqrt(ne - 2) / math.sqrt(1 - ic * ic)


def ex(x):  # log excess return -> simple %
    return None if x is None or (isinstance(x, float) and math.isnan(x)) else math.exp(x) - 1


def mean(s):
    s = pd.Series(s).dropna()
    return float(s.mean()) if len(s) else None


def signal_stats(g, sig):
    d = g[['wk', sig, 'fx13', 'fx26', 'fa13', 'fdd', 'fa26']].dropna(subset=[sig])
    cur = d.iloc[-1] if len(d) else None
    t = d.dropna(subset=['fx13'])
    n = len(t)
    if n < MIN_N:
        return None
    v, f = t[sig].values, t['fx13'].values
    ic13 = spearman(v, f)
    t26 = d.dropna(subset=['fx26'])
    ic26 = spearman(t26[sig].values, t26['fx26'].values) if len(t26) >= MIN_N else None
    ts = tstat(ic13, n)
    p20, p80 = float(np.nanpercentile(v, 20)), float(np.nanpercentile(v, 80))
    hi, lo = t[t[sig] >= p80], t[t[sig] <= p20]
    # out of sample: cut points from the first half, applied to the second half
    h = n // 2
    a, b = t.iloc[:h], t.iloc[h:]
    ic_a, ic_b = spearman(a[sig].values, a['fx13'].values), spearman(b[sig].values, b['fx13'].values)
    a20, a80 = float(np.nanpercentile(a[sig], 20)), float(np.nanpercentile(a[sig], 80))
    oos_hi, oos_lo = mean(b.loc[b[sig] >= a80, 'fx13']), mean(b.loc[b[sig] <= a20, 'fx13'])
    oos_spread = None if oos_hi is None or oos_lo is None else ex(oos_hi) - ex(oos_lo)
    stable = ic13 is not None and ic_a is not None and ic_b is not None and np.sign(ic_a) == np.sign(ic_b) == np.sign(ic13)
    at = abs(ts or 0)
    verdict = 'works' if at >= 2 and stable else 'weak' if at >= 1.3 and stable else 'no edge'
    cur_v = float(cur[sig]) if cur is not None else None
    cur_pct = float((d[sig] <= cur_v).mean()) if cur_v is not None else None
    zone = 'top' if cur_v is not None and cur_v >= p80 else 'bottom' if cur_v is not None and cur_v <= p20 else 'middle'
    read = 'neutral'
    if verdict != 'no edge' and zone != 'middle':
        good = (zone == 'top') == (ic13 > 0)
        read = 'bullish' if good else 'bearish'
    dd = lambda x: mean((x['fdd'][x['fa26'].notna()] <= -0.15).astype(float)) if len(x) else None
    return {
        'sig': sig, 'n': n, 'first': str(t['wk'].iloc[0]), 'ic13': r(ic13, 3), 'ic26': r(ic26, 3), 't': r(ts, 2),
        'ic_h1': r(ic_a, 3), 'ic_h2': r(ic_b, 3), 'stable': bool(stable), 'verdict': verdict,
        'style': ('momentum' if ic13 > 0 else 'contrarian') if ic13 is not None else None,
        'hi_x13': r(ex(mean(hi['fx13']))), 'lo_x13': r(ex(mean(lo['fx13']))),
        'spread': r((ex(mean(hi['fx13'])) or 0) - (ex(mean(lo['fx13'])) or 0)),
        'oos_spread': r(oos_spread),
        'hi_hit': r(mean((hi['fx13'] > 0).astype(float)), 3), 'lo_hit': r(mean((lo['fx13'] > 0).astype(float)), 3),
        'hi_a13': r(mean(hi['fa13'])), 'lo_a13': r(mean(lo['fa13'])),
        'hi_dd15': r(dd(hi), 3), 'lo_dd15': r(dd(lo), 3),
        'p20': r(p20), 'p80': r(p80), 'cur': r(cur_v), 'cur_wk': str(cur['wk']) if cur is not None else None,
        'cur_pct': r(cur_pct, 3), 'zone': zone, 'read': read,
        'exp_x13': r(ex(mean(hi['fx13'])) if zone == 'top' else ex(mean(lo['fx13'])) if zone == 'bottom' else None),
    }


def runs(g):
    """Runs above/below the 40-week average. Returns closed runs of 13+ weeks plus the open run (any length)."""
    g = g.dropna(subset=['trend_age']).reset_index(drop=True)
    if not len(g):
        return [], None
    g['rid'] = (g['trend_age'].abs() == 1).cumsum()
    out, last = [], g['rid'].iloc[-1]
    for rid, x in g.groupby('rid'):
        up = x['trend_age'].iloc[0] > 0
        is_open = rid == last
        if len(x) < 13 and not is_open:
            continue
        i = x['px'].idxmax() if up else x['px'].idxmin()
        tw = g.loc[i]
        after = g[(g['wk'] > tw['wk'])].head(26)
        move_after = None
        if len(after) and not is_open:
            move_after = (after['px'].min() if up else after['px'].max()) / tw['px'] - 1
        rsi_i = (x['rsi14'].idxmax() if up else x['rsi14'].idxmin()) if x['rsi14'].notna().any() else None
        rr_i = (x['rev_rev13'].idxmax() if up else x['rev_rev13'].idxmin()) if x['rev_rev13'].notna().any() else None
        out.append({
            'dir': 'up' if up else 'down', 'start': str(x['wk'].iloc[0]), 'end': str(x['wk'].iloc[-1]), 'open': bool(is_open),
            'weeks': int(len(x)), 'turn': str(tw['wk']), 'wk_to_turn': int(i - x.index[0]),
            'px_start': r(x['px'].iloc[0], 2), 'px_turn': r(tw['px'], 2), 'px_now': r(x['px'].iloc[-1], 2),
            'move': r(tw['px'] / x['px'].iloc[0] - 1), 'move_now': r(x['px'].iloc[-1] / x['px'].iloc[0] - 1),
            'ext_turn': r(tw['ext40']), 'ext_max': r(x['ext40'].max() if up else x['ext40'].min()),
            'ext_now': r(x['ext40'].iloc[-1]), 'rsi_turn': r(tw['rsi14'], 1),
            'rsi_ext': r((x['rsi14'].max() if up else x['rsi14'].min()), 1) if rsi_i is not None else None,
            'rsi_lead': int(i - rsi_i) if rsi_i is not None else None,
            'rr_turn': r(tw['rev_rev13']), 'rr_lead': int(i - rr_i) if rr_i is not None else None,
            'er_turn': r(tw['eps_rev13']), 'pz_turn': r(tw['pe_z3y'], 2), 'cr_turn': r(tw['crowd'], 1),
            'after': r(move_after),
        })
    return out, g.iloc[-1]


def mature_markers(g):
    """Inside trends already 26+ weeks old: which signal extremes came before weak (up) or strong (down) next 13 weeks."""
    res = {}
    for d, cond in (('up', g['trend_age'] >= 26), ('down', g['trend_age'] <= -26)):
        m = g[cond & g['fa13'].notna()]
        best = []
        for sig in ['ext40', 'mom13', 'mom12_1', 'rsi14', 'volr', 'rev_rev13', 'eps_rev13', 'pe_z3y', 'crowd', 'dd52']:
            x = m.dropna(subset=[sig])
            if len(x) < 40:
                continue
            p20, p80 = np.nanpercentile(x[sig], 20), np.nanpercentile(x[sig], 80)
            mid = x[(x[sig] > p20) & (x[sig] < p80)]
            base = mean(x['fa13'])
            for zone, sel in (('top', x[x[sig] >= p80]), ('bottom', x[x[sig] <= p20])):
                if len(sel) < 8:
                    continue
                f = mean(sel['fa13'])
                dd = sel['fdd'][sel['fa26'].notna()]
                ddo = x['fdd'][x['fa26'].notna()]
                best.append({'sig': sig, 'zone': zone, 'cut': r(p80 if zone == 'top' else p20), 'n': int(len(x)), 'n_zone': int(len(sel)),
                             'fa13_zone': r(f), 'fa13_all': r(base), 'fa13_mid': r(mean(mid['fa13'])),
                             'dd15_zone': r(mean((dd <= -0.15).astype(float)), 3), 'dd15_all': r(mean((ddo <= -0.15).astype(float)), 3),
                             'edge': r((f - base) if f is not None and base is not None else None)})
        # up: most negative edge = exhaustion marker; down: most positive = bottoming marker
        best = [b for b in best if b['edge'] is not None]
        best.sort(key=lambda b: b['edge'] if d == 'up' else -b['edge'])
        res[d] = best[:4]
    return res


def fmt_val(sig, v):
    if v is None:
        return 'n/a'
    k = SIGS[sig][3]
    return f'{v * 100:+.1f}%' if k == 'pct' else f'{v:.0f} wks' if k == 'int' else f'{v:.2f}x' if k == 'x' else f'{v:.1f}'


def build():
    rows = [json.loads(l) for l in gzip.open(os.path.join(WD, 'raw/panel.json.gz'), 'rt')]
    P = pd.DataFrame(rows).rename(columns=COLS)
    P['wk'] = pd.to_datetime(P['w']).dt.date
    P = P.sort_values(['k', 'wk'])
    kpi = {}
    for l in open(os.path.join(WD, 'raw/kpi.json')):
        o = json.loads(l)
        kpi.setdefault(o['k'], {'vaticker': o.get('vat'), 'bbg': o.get('bbg')})
        if o.get('m'):
            kpi[o['k']][o['m']] = o.get('kpi')
    li = json.load(open(os.path.join(WD, 'li_data.json')))['docs']
    docs = {}
    for k, g in P.groupby('k'):
        if k in START:  # listing history that belongs to a different business
            g = g[g['wk'] >= pd.to_datetime(START[k]).date()]
        g = g.reset_index(drop=True)
        if len(g) < 20:
            continue
        meta = li.get(k, {})
        stats = [s for s in (signal_stats(g, sig) for sig in SIGS) if s]
        for s in stats:
            s['label'], s['unit'], s['family'] = SIGS[s['sig']][:3]
            s['cur_txt'] = fmt_val(s['sig'], s['cur'])
            s['p20_txt'], s['p80_txt'] = fmt_val(s['sig'], s['p20']), fmt_val(s['sig'], s['p80'])
        stats.sort(key=lambda s: (s['verdict'] != 'works', s['verdict'] != 'weak', -abs(s['t'] or 0)))
        rs, last = runs(g)
        closed_up = [x for x in rs if x['dir'] == 'up' and not x['open'] and x['weeks'] >= 26]
        closed_dn = [x for x in rs if x['dir'] == 'down' and not x['open'] and x['weeks'] >= 26]
        cur_run = next((x for x in rs if x['open']), None)
        med = lambda a, f: r(float(np.median([x[f] for x in a if x[f] is not None])) if [x[f] for x in a if x[f] is not None] else None)
        trend = {
            'up_n': len(closed_up), 'dn_n': len(closed_dn),
            'up_med_weeks': med(closed_up, 'weeks'), 'up_med_move': med(closed_up, 'move'), 'up_med_ext': med(closed_up, 'ext_max'),
            'up_med_rsi': med(closed_up, 'rsi_ext'), 'up_med_rsi_lead': med(closed_up, 'rsi_lead'), 'up_med_rr_lead': med(closed_up, 'rr_lead'),
            'up_med_after': med(closed_up, 'after'),
            'dn_med_weeks': med(closed_dn, 'weeks'), 'dn_med_move': med(closed_dn, 'move'), 'dn_med_ext': med(closed_dn, 'ext_max'),
            'dn_med_rsi': med(closed_dn, 'rsi_ext'), 'dn_med_rr_lead': med(closed_dn, 'rr_lead'), 'dn_med_after': med(closed_dn, 'after'),
        }
        mk = mature_markers(g)
        # where the open run stands vs history
        status, notes = 'no trend', []
        if cur_run:
            past = closed_up if cur_run['dir'] == 'up' else closed_dn
            age_rank = sum(1 for x in past if x['weeks'] <= cur_run['weeks'])
            ext_now = cur_run['ext_now']
            ext_rank = sum(1 for x in past if x['ext_max'] is not None and ext_now is not None and (abs(x['ext_max']) <= abs(ext_now)))
            cur_run['age_rank'], cur_run['ext_rank'], cur_run['n_past'] = age_rank, ext_rank, len(past)
            fired = []
            for m in mk.get(cur_run['dir'], [])[:2]:
                v = last.get(m['sig'])
                if v is not None and not (isinstance(v, float) and math.isnan(v)) and cur_run['weeks'] >= 26:
                    if (m['zone'] == 'top' and v >= m['cut']) or (m['zone'] == 'bottom' and v <= m['cut']):
                        fired.append(m['sig'])
            cur_run['markers_fired'] = fired
            if cur_run['dir'] == 'up':
                late = len(past) >= 2 and (age_rank >= math.ceil(len(past) * 0.5) or ext_rank >= math.ceil(len(past) * 0.5))
                status = 'uptrend, exhaustion signs' if (fired or late) and cur_run['weeks'] >= 26 else 'uptrend, early' if cur_run['weeks'] < 13 else 'uptrend'
            else:
                late = len(past) >= 2 and (age_rank >= math.ceil(len(past) * 0.5) or ext_rank >= math.ceil(len(past) * 0.5))
                status = 'downtrend, bottoming signs' if (fired or late) and cur_run['weeks'] >= 26 else 'downtrend, early' if cur_run['weeks'] < 13 else 'downtrend'
        # composite read now: weight each signal that works and sits at an extreme by |t|
        score, wsum, drivers = 0.0, 0.0, []
        for s in stats:
            if s['read'] in ('bullish', 'bearish'):
                w = min(abs(s['t'] or 0), 4)
                score += w * (1 if s['read'] == 'bullish' else -1)
                wsum += w
                drivers.append(s['sig'])
        net = r(score / wsum if wsum else 0, 2)
        n_works = sum(1 for s in stats if s['verdict'] == 'works')
        if not drivers:
            read = 'neutral'
        elif abs(net) < 0.5:
            read = 'mixed'
        elif wsum >= 4 and abs(net) >= 0.75:
            read = 'strong bullish' if net > 0 else 'strong bearish'
        elif wsum >= 2:
            read = 'bullish' if net > 0 else 'bearish'
        else:
            read = 'lean bullish' if net > 0 else 'lean bearish'
        tail = g[g['wk'] >= (g['wk'].iloc[-1] - pd.Timedelta(weeks=156))]
        doc = {
            'key': k, 'company': meta.get('company') or k, 'sector': meta.get('sector') or '', 'tier': meta.get('tier', 2),
            'bbg': (kpi.get(k) or {}).get('bbg'), 'vaticker': (kpi.get(k) or {}).get('vaticker'),
            'rev_kpi': (kpi.get(k) or {}).get('rev'), 'eps_kpi': (kpi.get(k) or {}).get('eps'),
            'price_from': str(g['wk'].iloc[0]), 'price_to': str(g['wk'].iloc[-1]), 'weeks': int(len(g)),
            'px_last': r(g['px'].iloc[-1], 2),
            'signals': stats, 'runs': rs, 'trend': trend, 'markers': mk, 'status': status,
            'read': read, 'net': net, 'drivers': drivers, 'n_works': n_works,
            'chart': {'wk': [str(x) for x in tail['wk']], 'px': [r(x, 2) for x in tail['px']], 'ma': [r(x, 2) for x in tail['ma']],
                      'rr': [r(x, 4) for x in tail['rev_rev13']], 'rsi': [r(x, 1) for x in tail['rsi14']]},
        }
        doc['summary'] = summarize(doc)
        docs[k] = doc
    ov = overview(docs)
    return {'generated': AS_OF, 'overview': ov, 'docs': docs}


def pct(x, d=0):
    return 'n/a' if x is None else f'{x * 100:+.{d}f}%'


def summarize(doc):
    """Three to five plain bullets for the top of the stock page."""
    out = []
    w = [s for s in doc['signals'] if s['verdict'] == 'works'][:3] or [s for s in doc['signals'] if s['verdict'] == 'weak'][:2]
    if w:
        out.append('What has mattered for this stock: ' + '; '.join(
            f"{s['label']} ({s['style']}, t {s['t']:+.1f}, top-fifth vs bottom-fifth next 13 weeks {pct(s['spread'])} vs coverage)" for s in w) + '.')
    else:
        out.append('No signal passed the test on this stock’s own history (|t| below 1.3 or the sign flipped between halves).')
    t = doc['trend']
    if t['up_n']:
        out.append(f"Past uptrends ({t['up_n']} of 26+ weeks): median {t['up_med_weeks']:.0f} weeks, {pct(t['up_med_move'])} to the top, peak stretch {pct(t['up_med_ext'])} over the 40-week average, peak RSI {t['up_med_rsi'] or 0:.0f}; then {pct(t['up_med_after'])} within 26 weeks." +
                   (f" RSI peaked a median {t['up_med_rsi_lead']:.0f} weeks before price." if t.get('up_med_rsi_lead') else '') +
                   (f" Revenue revisions peaked a median {t['up_med_rr_lead']:.0f} weeks before price." if t.get('up_med_rr_lead') is not None else ''))
    cr = next((x for x in doc['runs'] if x['open']), None)
    if cr:
        out.append(f"Now: {doc['status']}: {cr['weeks']} weeks {'above' if cr['dir'] == 'up' else 'below'} the 40-week average, {pct(cr['move_now'])} since it started, stretch {pct(cr['ext_now'])}"
                   + (f"; longer than {cr['age_rank']} of {cr['n_past']} past {'up' if cr['dir'] == 'up' else 'down'}trends" if cr.get('n_past') else '')
                   + (f"; exhaustion markers firing: {', '.join(SIGS[m][0] for m in cr['markers_fired'])}" if cr.get('markers_fired') else '') + '.')
    rd = [s for s in doc['signals'] if s['read'] in ('bullish', 'bearish')]
    if rd:
        out.append('Signals at an extreme now: ' + '; '.join(f"{s['label']} {s['cur_txt']} ({s['read']}, history: {pct(s['exp_x13'])} vs coverage over the next 13 weeks)" for s in rd[:4]) + '.')
    return out


def overview(docs):
    fam = {}
    for sig in SIGS:
        xs = [s for d in docs.values() for s in d['signals'] if s['sig'] == sig]
        if not xs:
            continue
        ics = [s['ic13'] for s in xs if s['ic13'] is not None]
        fam[sig] = {'sig': sig, 'label': SIGS[sig][0], 'family': SIGS[sig][2], 'unit': SIGS[sig][1], 'n_stocks': len(xs),
                    'med_ic13': r(float(np.median(ics)), 3) if ics else None,
                    'works_mom': sum(1 for s in xs if s['verdict'] == 'works' and s['style'] == 'momentum'),
                    'works_con': sum(1 for s in xs if s['verdict'] == 'works' and s['style'] == 'contrarian'),
                    'weak': sum(1 for s in xs if s['verdict'] == 'weak'),
                    'med_spread': r(float(np.median([s['spread'] for s in xs if s['spread'] is not None]))),
                    'med_oos': r(float(np.median([s['oos_spread'] for s in xs if s['oos_spread'] is not None]))) if any(s['oos_spread'] is not None for s in xs) else None}
    sectors = {}
    for d in docs.values():
        for s in d['signals']:
            sectors.setdefault(d['sector'] or 'Other', {}).setdefault(s['sig'], []).append(s['ic13'])
    sec_tbl = [{'sector': k, 'n': len({d['key'] for d in docs.values() if (d['sector'] or 'Other') == k}),
                **{sig: r(float(np.median([x for x in v if x is not None])), 3) for sig, v in m.items() if [x for x in v if x is not None]}} for k, m in sectors.items()]
    board = [{'key': d['key'], 'company': d['company'], 'sector': d['sector'], 'tier': d['tier'], 'read': d['read'], 'net': d['net'],
              'status': d['status'], 'n_works': d['n_works'],
              'top': [{'sig': s['sig'], 'label': s['label'], 't': s['t'], 'style': s['style']} for s in d['signals'] if s['verdict'] == 'works'][:3],
              'drivers': [{'sig': s['sig'], 'label': s['label'], 'read': s['read'], 'cur': s['cur_txt']} for s in d['signals'] if s['read'] in ('bullish', 'bearish')],
              'run': next(({k2: x[k2] for k2 in ('dir', 'weeks', 'move_now', 'ext_now', 'age_rank', 'ext_rank', 'n_past', 'markers_fired') if k2 in x} for x in d['runs'] if x['open']), None)}
             for d in docs.values()]
    return {'signals': list(fam.values()), 'sectors': sec_tbl, 'board': board, 'n_stocks': len(docs)}


if __name__ == '__main__':
    out = build()
    os.makedirs(os.path.join(WD, 'out'), exist_ok=True)
    s = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
    open(os.path.join(WD, 'out/bt.json'), 'w').write(s)
    print('stocks', len(out['docs']), 'bytes', len(s))

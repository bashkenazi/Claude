"""snapshot.py scoring for the latest date only (same W, z-scores, groups and x45 scale); backtest fields omitted."""
import json
from ic import by, dates
from combo import z
from final import W
GROUP = {'sur_sales': 'earn', 'sur_eps': 'earn', 'ins_sellers_np': 'ins', 'ey': 'val', 'ev_sell': 'crowd', 'ev_neg30': 'crowd', 'rev_eps4': 'crowd', 'ev_r': 'crowd', 'vol12': 'risk'}
d = max(dates); rows = by[d]; Z = {s: z(rows, s) for s in W}
raw = [sum(W[s] * Z[s][i] for s in W) for i in range(len(rows))]; srt = sorted(raw); out = []
for i, r in enumerate(rows):
    g = {}
    for s in W: g[GROUP[s]] = g.get(GROUP[s], 0) + W[s] * Z[s][i]
    out.append({'t': r['t'], 'fs': r['fs'], 'score': round(max(-100, min(100, raw[i] * 45)), 1), 'pctl': round(100 * sum(1 for x in srt if x < raw[i]) / (len(srt) - 1)),
                'parts': {k: round(v * 45, 1) for k, v in g.items()}, 'inputs': {k: (None if r.get(k) is None else round(r[k], 4)) for k in W}, 'ev_comp': round(r['ev_comp'], 1)})
json.dump({'as_of': d, 'version': 'signal-score v1 (2026-11-13)', 'weights': W, 'groups': GROUP, 'scores': out}, open('stock_scores_latest.json', 'w'))
top = sorted(out, key=lambda x: -x['score']); print(d, len(out)); print('top', [(x['t'], x['score']) for x in top[:10]]); print('bottom', [(x['t'], x['score']) for x in top[-10:]])

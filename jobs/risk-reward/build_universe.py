"""Build rr/universe (the Risk / reward page's driver document) from Snowflake Visible Alpha pulls.

Inputs (see README):
  data/drv*.json          Snowflake results of drivers.sql, one file per id chunk (rows: BBG, MET, KPI, CCY, Y0, [PE0], VM1, V0..V3)
  data/pe0.txt            "<VA bbg> <YYYY-MM-DD>" fiscal-year end of the last reported year, for chunks run without PE0
  data/va_supplement.txt  bbg|met|kpi|ccy|fy_end|year:value ... for names whose EPS / revenue line has a company-specific name
  data/universe_tiers.txt Companies DB "BBG Ticker|Tier" for Tier 1-3
  data/factset_ids.json   VA bbg -> FactSet ticker
  page_data.json          the Tech Daily embedded data block (for the Stocks list's tickers, names and subsectors), optional
Output: data/rr_universe.json -> ArtifactData set collection "rr", doc "universe".
"""
import json, collections, glob, os, sys
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, 'data')
rows = []
for f in sorted(glob.glob(os.path.join(D, 'drv*.json'))): rows += json.load(open(f))['rows']
pe = {}
if os.path.exists(os.path.join(D, 'pe0.txt')):
    for l in open(os.path.join(D, 'pe0.txt')):
        if l.strip(): b, p = l.rsplit(' ', 1); pe[b] = p.strip()
fs = json.load(open(os.path.join(D, 'factset_ids.json')))
page = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else {'stocks': {'companies': []}}
comp = page['stocks']['companies']
by = collections.defaultdict(dict)
for r in rows:
    v = {str(r['Y0'] + o): float(r[k]) for o, k in [(-1, 'VM1'), (0, 'V0'), (1, 'V1'), (2, 'V2'), (3, 'V3')] if r.get(k) not in (None, '')}
    by[r['BBG']][r['MET']] = {'kpi': r['KPI'], 'v': v, 'ccy': r['CCY'], 'y0': r['Y0']}
    if r.get('PE0') and r['MET'] == 'rev': pe[r['BBG']] = r['PE0']
for l in open(os.path.join(D, 'va_supplement.txt')):
    b, met, kpi, ccy, p, vals = l.rstrip('\n').split('|')
    v = {x.split(':')[0]: float(x.split(':')[1]) for x in vals.split() if 2024 <= int(x.split(':')[0]) <= 2030}
    by[b][met] = {'kpi': kpi, 'v': v, 'ccy': ccy, 'y0': None}
    pe.setdefault(b, p)
VAMAP = {'285A JT': '285A JP', 'TSM US': '2330 TT'}
out = []
for line in open(os.path.join(D, 'universe_tiers.txt')):
    if not line.strip(): continue
    b, tier = line.strip().split('|'); vb = VAMAP.get(b, b.replace(' JT', ' JP')); t = b.split(' ')[0]
    s = next((c for c in comp if c['bbg'] in (b, vb) or c['t'] in (b, t)), {})
    r = by.get(vb, {}); p = pe.get(vb)
    y0 = (r.get('rev') or {}).get('y0') or (int(p[:4]) if p else None)
    out.append({'t': s.get('t') or t, 'bbg': b, 'va': vb, 'fs': fs.get(vb), 'tier': int(tier), 'name': s.get('name') or t, 'sub': s.get('sub', ''),
                'ccy': next(iter(r.values()))['ccy'] if r else None, 'y0': y0, 'fye': p[5:] if p else None,
                'd': {m: {k: (round(x, 6) if abs(x) < 1000 else round(x)) for k, x in r[m]['v'].items()} for m in r}, 'k': {m: r[m]['kpi'] for m in r}})
json.dump({'as_of': os.environ.get('AS_OF', ''), 'source': 'Visible Alpha consensus via Snowflake SRS_VENDORS.FUNDAMENTALS', 'names': out},
          open(os.path.join(D, 'rr_universe.json'), 'w'), separators=(',', ':'))
print(len(out), 'names;', sum(1 for o in out if 'rev' in o['d']), 'with revenue')

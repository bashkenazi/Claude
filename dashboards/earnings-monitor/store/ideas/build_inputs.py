#!/usr/bin/env python3
"""Turn the spilled FactSet / Insider Score outputs into the working-folder inputs the store scripts expect."""
import csv, glob, io, json, os, sys
from collections import defaultdict
T = sys.argv[1].rstrip('/') + '/'  # folder holding the spilled tool outputs
F = lambda k: T + f'mcp-FactSet-FactSet_{k}.txt'
L = lambda p: json.load(open(p))['data']
os.makedirs('bm', exist_ok=True)

prev = json.load(open('/home/claude/claude/dashboards/earnings-monitor/store/ideas/ranking_2026-11-23.json'))
cos = [{'t': r['t'], 'fs': r['fs'], 'name': r['name'], 'tier': r['tier'], 'sector': r['sub'], 'sub': r['sub'], 'subs': [r['sub']], 'rids': []} for r in prev]
json.dump(cos, open('companies.json', 'w'), indent=0)

# weekly prices
P = defaultdict(dict)
for p in glob.glob(T + 'mcp-FactSet-FactSet_GlobalPrices-*.txt'):
    for r in L(p):
        if r.get('price'): P[r['requestId']][r['date']] = [r['price'], r.get('turnover')]
json.dump(P, open('prices_w.json', 'w'))
# month-end closes for the beat-model panel
PM = {}
for fs, m in P.items():
    by = {}
    for d in sorted(m): by[d[:7]] = (d, m[d][0])
    PM[fs] = {d: v for d, v in by.values()}
json.dump(PM, open('bm/prices_m.json', 'w'))

E = {'EPS': defaultdict(dict), 'SALES': defaultdict(dict)}
for k, m in (('EstimatesConsensus-1796038873451-q9oc33', 'EPS'), ('EstimatesConsensus-1796038884313-xe25d2', 'SALES')):
    for r in L(F(k)):
        if r.get('mean') is not None: E[m][r['requestId']][r['estimateDate']] = [r['mean'], r.get('up'), r.get('down'), r.get('estimateCount')]
json.dump(E, open('est_w.json', 'w'))

PT = defaultdict(dict)
for r in L(F('EstimatesConsensus-1796038892789-7d51jr')):
    if r.get('mean') is not None: PT[r['requestId']][r['estimateDate']] = r['mean']
json.dump(PT, open('pt.json', 'w'))

# surprises: monthly history + daily latest; one row per (id, metric, fiscal end), latest snapshot wins
S = {}
files = ['EstimatesConsensus-1796038914827-cpq3el', 'EstimatesConsensus-1796038918156-i7ef1b', 'EstimatesConsensus-1796038921368-zobszo',
         'EstimatesConsensus-1796038924370-8ldpsw', 'EstimatesConsensus-1796038908821-tvt8zx', 'EstimatesConsensus-1796038940651-ijldry', 'EstimatesConsensus-1796038949102-vp6737']
for k in files:
    for r in L(F(k)):
        if not r.get('surpriseDate') or not r.get('fiscalEndDate'): continue
        S[(r['requestId'], r['metric'], r['fiscalEndDate'])] = r
SUR = sorted(S.values(), key=lambda r: (r['requestId'], r['metric'], r['fiscalEndDate']))
json.dump(SUR, open('surprise.json', 'w'))
SS = [r for r in SUR if r['metric'] == 'SALES']
json.dump(SS, open('sales_surprise.json', 'w')); json.dump(SS, open('bm/sales_surprise.json', 'w'))

json.dump(L(F('EstimatesConsensus-1796038957440-ngi247')), open('bm/guidance.json', 'w'))
C = [r for r in L(F('EstimatesConsensus-1796038966127-ee7wog')) + L(F('EstimatesConsensus-1796038983021-o7lt6u')) if r.get('mean')]
json.dump(C, open('bm/cons_fq1.json', 'w'))

INS = []
for p in glob.glob(T + 'mcp-Insider_Score-get_insider_transactions-*.txt'):
    INS += list(csv.DictReader(io.StringIO(json.load(open(p))['result'])))
for r in INS: r['datefiled'] = r['datefiled'][:10]
json.dump(INS, open('insiders.json', 'w'))
json.dump([], open('evidence.json', 'w'))   # evidence features come pre-aggregated from Supabase (ev_feats.txt)
print(len(cos), 'cos', len(P), 'priced', {m: len(v) for m, v in E.items()}, len(PT), 'pt', len(SUR), 'surprises', len(SS), 'sales', len(C), 'cons', len(INS), 'insider rows')
print('latest sales prints after Nov 1:', sorted({(r['requestId'], r['surpriseDate']) for r in SS if r['surpriseDate'] >= '2026-11-01'}, key=lambda x: x[1]))

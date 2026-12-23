#!/usr/bin/env python3
"""Idea board refresh helpers for the scheduled run (REFRESH.md). No network access except `sources`.

  refresh.py plan --as-of D --work W [--universe state/universe.json]
      Writes W/plan.json: every FactSet and Insider Score call the run makes, with the exact arguments and the file
      (under W/raw/) each result must be saved to. Batch sizes are the ones that stayed under FactSet's response limit
      on 2026-12-22/23.
  refresh.py inputs --work W
      Checks every planned file in W/raw/ (a split batch may be saved as <name>a.json, <name>b.json ...) and writes
      W/inputs.json for build_triggers.py. Prints the missing or unreadable files; exits 1 if any are required.
  refresh.py rows RAW OUT
      Pulls the JSON rows out of a saved Supabase execute_sql result (the text between the untrusted-data tags).
  refresh.py sources --out OUT
      Fetches research_evidence sources for every datapoint id in OUT/evidence.json into OUT/sb_sources.json
      (REST, SUPABASE_URL and SUPABASE_KEY = the publishable key, from the environment).
"""
import argparse, datetime as dt, glob, json, os, re, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
PRIVATE = {'ANTH-US'}          # in the universe for evidence only; FactSet has no data


def d(x):
    return x.isoformat()


def batches(ids, n):
    return [ids[i:i + n] for i in range(0, len(ids), n)]


def plan(a):
    D = dt.date.fromisoformat(a.as_of)
    y = D - dt.timedelta(days=1)
    while y.weekday() > 4:                         # last weekday before the run date
        y -= dt.timedelta(days=1)
    uni = json.load(open(a.universe))
    ids = [x['fs'] for x in uni if x['fs'] not in PRIVATE]
    us = sorted({i[:-3] for i in ids if i.endswith('-US')})
    calls = []

    def add(key, tool, args, n=None, name=None):
        groups = batches(ids, n) if n else [ids]
        for k, g in enumerate(groups):
            calls.append({'key': key, 'tool': tool, 'file': f"{name or key.replace('.', '_')}_{k:02d}.json",
                          'args': dict(args, ids=g)})

    fy5 = y.replace(year=y.year - 5)
    GP, EC = 'mcp__FactSet__FactSet_GlobalPrices', 'mcp__FactSet__FactSet_EstimatesConsensus'
    add('weekly_px', GP, {'data_type': 'prices', 'fields': ['price', 'volume'], 'frequency': 'W', 'currency': 'USD',
                          'startDate': d(D - dt.timedelta(days=390)), 'endDate': d(y)}, 25)
    for k, when in (('now', y), ('w4', y - dt.timedelta(days=28)), ('w12', y - dt.timedelta(days=84))):
        for m in ('EPS', 'SALES'):
            add(f"cons_{m.lower()}.{k}", EC, {'estimate_type': 'consensus_rolling', 'metrics': [m], 'periodicity': 'ANN',
                                              'relativeFiscalStart': 1, 'relativeFiscalEnd': 2, 'currency': 'USD',
                                              'startDate': d(when), 'endDate': d(when)})
    sur = {'estimate_type': 'surprise', 'periodicity': 'QTR'}
    add('surprise_sales', EC, dict(sur, metrics=['SALES'], currency='USD', startDate=d(D - dt.timedelta(days=112)), endDate=d(y)), 86)
    add('surprise_sales', EC, dict(sur, metrics=['SALES'], currency='USD', startDate=d(y), endDate=d(y)), name='surprise_sales_snap')
    add('guide_qtr', EC, {'estimate_type': 'guidance', 'metrics': ['SALES'], 'periodicity': 'QTR', 'currency': 'USD',
                          'relativeFiscalStart': 1, 'relativeFiscalEnd': 1})
    add('guide_ann', EC, {'estimate_type': 'guidance', 'metrics': ['SALES'], 'periodicity': 'ANN', 'currency': 'USD',
                          'relativeFiscalStart': 1, 'relativeFiscalEnd': 2})
    add('ntm_eps_hist', EC, {'estimate_type': 'consensus_rolling', 'metrics': ['EPS'], 'periodicity': 'NTMA', 'frequency': 'AQ',
                             'relativeFiscalStart': 1, 'relativeFiscalEnd': 1, 'currency': 'USD', 'startDate': d(fy5), 'endDate': d(y)}, 37)
    add('px_q', GP, {'data_type': 'prices', 'fields': ['price'], 'frequency': 'AQ', 'currency': 'USD',
                     'startDate': d(fy5), 'endDate': d(y)}, 50)
    add('actual_sales_q', EC, dict(sur, metrics=['SALES'], currency='USD', startDate=d(D - dt.timedelta(days=400)), endDate=d(y)), 43)
    add('actual_sales_q', EC, dict(sur, metrics=['SALES'], currency='USD', startDate=d(y), endDate=d(y)), name='actual_sales_q_snap')
    add('ntm_sales', EC, {'estimate_type': 'consensus_rolling', 'metrics': ['SALES'], 'periodicity': 'NTMA', 'currency': 'USD',
                          'relativeFiscalStart': 1, 'relativeFiscalEnd': 1})
    add('shares_out', 'mcp__FactSet__FactSet_Fundamentals', {'data_type': 'fundamentals', 'metrics': ['FF_COM_SHS_OUT'], 'periodicity': 'QTR'}, 130)
    calls.append({'key': 'calendar', 'tool': 'mcp__FactSet__FactSet_CalendarEvents', 'file': 'calendar_00.json',
                  'args': {'symbols': ids, 'universeType': 'Tickers', 'eventTypes': ['Earnings', 'ConfirmedEarningsRelease', 'ProjectedEarningsRelease'],
                           'startDateTime': f"{d(D)}T00:00:00Z", 'endDateTime': f"{d(D + dt.timedelta(days=114))}T00:00:00Z"}})
    add('sales_q_hist', EC, dict(sur, metrics=['SALES'], currency='LOCAL', startDate=d(D - dt.timedelta(days=640)), endDate=d(D)), 33)
    add('sales_q_hist', EC, dict(sur, metrics=['SALES'], currency='LOCAL', startDate=d(y), endDate=d(y)), name='sales_q_hist_snap')
    add('eps_q_hist', EC, dict(sur, metrics=['EPS'], currency='LOCAL', startDate=d(D - dt.timedelta(days=480)), endDate=d(D)), 43)
    add('eps_q_hist', EC, dict(sur, metrics=['EPS'], currency='LOCAL', startDate=d(y), endDate=d(y)), name='eps_q_hist_snap')
    IS = 'mcp__Insider_Score__get_insider_transactions'
    calls.append({'key': 'ins_buys', 'tool': IS, 'file': 'ins_buys.csv',
                  'args': {'tickerlist': us, 'period': 90, 'positions': ['ALL'], 'aggregate_by': 'insiderticker'}})
    calls.append({'key': 'ins_sells_nonplan', 'tool': IS, 'file': 'ins_csuite_sells_nonplan.csv',
                  'args': {'tickerlist': us, 'period': 90, 'positions': ['CEO', 'CFO'], 'tenb5': 'E', 'aggregate_by': 'insiderticker'}})
    os.makedirs(os.path.join(a.work, 'raw'), exist_ok=True)
    out = {'as_of': d(D), 'consensus_date': d(y), 'universe': os.path.abspath(a.universe), 'n_ids': len(ids), 'calls': calls}
    json.dump(out, open(os.path.join(a.work, 'plan.json'), 'w'), indent=1)
    print(f"{len(calls)} calls for {len(ids)} ids, consensus date {d(y)} -> {os.path.join(a.work, 'plan.json')}")


def readable(p):
    try:
        if p.endswith('.csv'):
            head = open(p).readline().lower()
            return 'ticker' in head and ('buy_count' in head or 'sell_count' in head)
        j = json.load(open(p))
        rows = j['data'] if isinstance(j, dict) else j
        return isinstance(rows, list)
    except Exception:
        return False


def inputs(a):
    P = json.load(open(os.path.join(a.work, 'plan.json')))
    raw = os.path.join(a.work, 'raw')
    I = {'universe': P['universe'], 'themes': os.path.join(HERE, 'themes.json'),
         'exclude_long': os.path.normpath(os.path.join(HERE, '..', '..', 'dashboards/earnings-monitor/store/ideas/exclude_long.json')),
         'extra_rids': {'2308-TW': [145], 'NICE-US': [890]}}
    bad, empty = [], 0
    for c in P['calls']:
        stem, ext = os.path.splitext(c['file'])
        found = sorted(f for f in glob.glob(os.path.join(raw, stem + '*' + ext)) if re.fullmatch(re.escape(stem) + r'[a-z]?' + re.escape(ext), os.path.basename(f)))
        ok = [f for f in found if readable(f)]
        if not ok:
            bad.append(c['file'])
            continue
        for f in ok:
            if not f.endswith('.csv'):
                j = json.load(open(f))
                empty += not (j['data'] if isinstance(j, dict) else j)
        k, _, sub = c['key'].partition('.')
        if sub:
            I.setdefault(k, {})[sub] = ok[0]
        elif k in ('ntm_sales', 'calendar', 'ins_buys', 'ins_sells_nonplan'):       # read as one file
            I[k] = ok[0]
        else:
            I.setdefault(k, []).extend(ok)
    if isinstance(I.get('shares_out'), list):          # build_triggers reads one shares file: merge the batches
        rows = []
        for f in I['shares_out']:
            j = json.load(open(f))
            rows += j['data'] if isinstance(j, dict) else j
        p = os.path.join(raw, 'shares_out_all.json')
        json.dump({'data': rows}, open(p, 'w'))
        I['shares_out'] = p
    json.dump(I, open(os.path.join(a.work, 'inputs.json'), 'w'), indent=1)
    need = {'weekly_px', 'cons_eps', 'cons_sales', 'surprise_sales', 'guide_qtr', 'guide_ann', 'ntm_eps_hist', 'px_q', 'ins_buys', 'ins_sells_nonplan'}
    hard = [f for f in bad if any(f.startswith(n.replace('.', '_')) for n in need)]
    print(f"inputs.json written; {len(bad)} planned files missing or unreadable{': ' + ', '.join(bad) if bad else ''}; {empty} empty")
    if hard:
        sys.exit(f"required inputs missing: {', '.join(hard)}")


def rows(a):
    t = open(a.raw, encoding='utf-8', errors='replace').read()
    try:
        j = json.loads(t)
        if isinstance(j, dict) and isinstance(j.get('result'), str):
            t = j['result']
        elif isinstance(j, list) and j and isinstance(j[0], dict) and 'text' in j[0]:
            t = j[0]['text']
        elif isinstance(j, list):
            json.dump(j, open(a.out, 'w'))
            print(f"{len(j)} rows -> {a.out}")
            return
    except ValueError:
        pass
    m = re.search(r'<untrusted-data-[^>]+>\s*(.*?)\s*</untrusted-data-', t, re.S)
    if not m:
        sys.exit('no untrusted-data block found')
    out = json.loads(m.group(1))
    json.dump(out, open(a.out, 'w'))
    print(f"{len(out)} rows -> {a.out}")


def sources(a):
    ev = json.load(open(os.path.join(a.out, 'evidence.json')))
    ids = sorted({it['id'] for e in ev for it in (e.get('detail') or {}).get('items') or [] if isinstance(it.get('id'), int)})
    url, key = os.environ['SUPABASE_URL'].rstrip('/'), os.environ['SUPABASE_KEY']
    got = []
    for g in batches(ids, 150):
        q = f"{url}/rest/v1/research_evidence?select=id,primary_source,secondary_source,event_date,source_url&id=in.({','.join(map(str, g))})"
        req = urllib.request.Request(q, headers={'apikey': key, 'Authorization': f'Bearer {key}'})
        with urllib.request.urlopen(req, timeout=60) as r:
            got += json.load(r)
    json.dump(got, open(os.path.join(a.out, 'sb_sources.json'), 'w'))
    print(f"{len(got)} of {len(ids)} cited datapoints -> sb_sources.json")


ap = argparse.ArgumentParser()
sp = ap.add_subparsers(dest='cmd', required=True)
p = sp.add_parser('plan'); p.add_argument('--as-of', required=True); p.add_argument('--work', required=True)
p.add_argument('--universe', default=os.path.join(HERE, 'state', 'universe.json'))
p = sp.add_parser('inputs'); p.add_argument('--work', required=True)
p = sp.add_parser('rows'); p.add_argument('raw'); p.add_argument('out')
p = sp.add_parser('sources'); p.add_argument('--out', required=True)
a = ap.parse_args()
{'plan': plan, 'inputs': inputs, 'rows': rows, 'sources': sources}[a.cmd](a)

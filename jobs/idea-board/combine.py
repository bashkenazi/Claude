#!/usr/bin/env python3
"""Idea board: merge market triggers (build_triggers.py) and evidence triggers (evidence_triggers.sql) into tiers.

Two steps:

  combine.py evidence-sql --out OUT --as-of 2026-12-22 [--inline]
      Writes OUT/30_evidence_query.sql from evidence_triggers.sql. With --inline the universe mapping is written
      as VALUES from OUT/universe_out.json, so the query runs before idea_universe is loaded.
      Run it (read-only) and save the rows as OUT/evidence.json: [{fs, trigger, direction, strength, value, detail}].

  combine.py board --out OUT --as-of 2026-12-22 --book book.json [--exclude-long exclude_long.json]
      Reads OUT/triggers.json, OUT/evidence.json and OUT/universe_out.json and writes:
        OUT/40_evidence_triggers.sql  evidence triggers into idea_triggers (source 'evidence_triggers.sql')
        OUT/50_board.sql              idea_board for the date
        OUT/board.json, OUT/board.md  for review

Rules (README): each trigger is an OR. Score = strongest agreeing trigger + 0.5 per other agreeing trigger.
Earnings change, growth and beats are one input (the first counts in full, the others add 0.25).
Tier A: score >= 3.5 with 2+ independent non-theme inputs, or >= 3 with 3+; B >= 2; C >= 1. Triggers on the other side are listed as 'against'
with no penalty; a name with triggers on both sides shows on its stronger side only (both when tied).
meta_numbers is netted across sides (META callouts often hit a book name both ways).
A theme on its own puts a name on the board at tier C at most: the data has to say something is changing.
Names in exclude_long are dropped as longs only. book.json lists META thesis tickers ('000660-KS', 'TSM').
"""
import argparse
import json
import os
import re
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
LABEL = {'evidence_change': 'Evidence', 'earnings_change': 'Earnings', 'revisions': 'Revisions',
         'numbers_gap': 'Numbers gap', 'meta_numbers': 'META numbers', 'business_model': 'Business change', 'technical': 'Technical',
         'insider_buy': 'Insider buying', 'insider_sell': 'Insider selling', 'cheap': 'Cheap',
         'expensive': 'Expensive', 'theme': 'Theme', 'growth_accel': 'Growth accelerating', 'growth_decel': 'Growth decelerating',
         'beats_up': 'Beats getting larger', 'beats_down': 'Beats getting smaller'}
FAMILY = {k: 'reported' for k in ('earnings_change', 'growth_accel', 'growth_decel', 'beats_up', 'beats_down')}


def q(s):
    return 'null' if s is None else "'" + str(s).replace("'", "''") + "'"


def j(o):
    return q(json.dumps(o, separators=(',', ':'), default=float)) + '::jsonb'


def evidence_sql(a):
    sql = open(os.path.join(HERE, 'evidence_triggers.sql')).read().replace('{{AS_OF}}', a.as_of)
    if a.inline:
        uni = json.load(open(os.path.join(a.out, 'universe_out.json')))
        vals = []
        for x in uni:
            for r in (x['rids'] or [None]):
                vals.append(f"({q(x['fs'])},{q(x['t'])},{r if r is not None else 'null::bigint'})")
        body = '  select * from (values\n    ' + ',\n    '.join(vals) + '\n  ) v(fs, t, rid)\n'
        sql = re.sub(r'  -- umap:begin\n.*?  -- umap:end\n', body, sql, flags=re.S)
    with open(os.path.join(a.out, '30_evidence_query.sql'), 'w') as f:
        f.write(sql)
    print(os.path.join(a.out, '30_evidence_query.sql'), len(sql), 'chars')


def board(a):
    uni = {x['fs']: x for x in json.load(open(os.path.join(a.out, 'universe_out.json')))}
    mkt = json.load(open(os.path.join(a.out, 'triggers.json')))
    evd = json.load(open(os.path.join(a.out, 'evidence.json')))
    by_t = {x['t']: fs for fs, x in uni.items()}
    book = set()
    for t in json.load(open(a.book)):
        fs = by_t.get(t.replace('-', ' ')) or by_t.get(t)
        if fs:
            book.add(fs)
    excl = set()
    if a.exclude_long:
        ex = json.load(open(a.exclude_long))
        excl = set(ex.get('names', {}) if isinstance(ex, dict) else ex)

    rows = []
    for r in mkt:
        rows.append({'fs': r['fs'], 'trigger': r['trigger'], 'direction': r['direction'], 'strength': int(r['strength']),
                     'value': r['value'], 'detail': r['detail'], 'source': 'build_triggers.py'})
    for r in evd:
        d = r['detail'] if isinstance(r['detail'], dict) else json.loads(r['detail'])
        if r['fs'] not in uni:
            continue
        trig = 'meta_numbers' if r['trigger'] == 'numbers_gap' else r['trigger']   # name before 2026-12-22 v2
        rows.append({'fs': r['fs'], 'trigger': trig, 'direction': r['direction'], 'strength': int(r['strength']),
                     'value': None if r['value'] is None else float(r['value']), 'detail': d,
                     'source': 'evidence_triggers.sql'})

    # meta_numbers: META callouts often hit a book name from both sides; keep only the net side
    ng = {(r['fs'], r['direction']): r for r in rows if r['trigger'] == 'meta_numbers'}
    for (fs, side), r in list(ng.items()):
        other = ng.get((fs, 'short' if side == 'long' else 'long'))
        net = int(r['value'] or 0) - int((other or {}).get('value') or 0)
        r['strength'] = 3 if net >= 4 else 2 if net >= 2 else 1 if net >= 1 else 0
        if other:
            r['detail'] = {**r['detail'], 'net': net, 'why': r['detail'].get('why', '') + f", {net} net of the other side"}
    rows = [r for r in rows if r['strength'] > 0]

    T = defaultdict(list)
    for r in rows:
        T[(r['fs'], r['direction'])].append(r)
    # Board chips carry the reason only; the datapoints behind each evidence trigger stay in idea_triggers.detail.
    chip = lambda r: {'trigger': r['trigger'], 'label': LABEL.get(r['trigger'], r['trigger']), 'strength': r['strength'],
                      'why': r['detail'].get('why', ''),
                      **({'top': (r['detail']['items'][0].get('text') or '')[:160]} if r['detail'].get('items') else {})}
    # Triggers read off the same earnings report (guide or surprise, growth trend, beat trend) are one input (Bobby,
    # 2026-11-30: a name becomes an idea when several independent inputs agree): the first counts in full, the others add
    # 0.25 each instead of 0.5, and the family counts once toward tier A's two non-theme inputs.
    def side_score(ts):
        ts = sorted(ts, key=lambda r: (-r['strength'], r['trigger'] == 'theme'))
        seen, score = {FAMILY.get(ts[0]['trigger'], ts[0]['trigger'])}, ts[0]['strength']
        for r in ts[1:]:
            f = FAMILY.get(r['trigger'], r['trigger'])
            score += 0.25 if f in seen else 0.5
            seen.add(f)
        return ts, (score if any(r['trigger'] != 'theme' for r in ts) else min(score, 1))

    out = []
    for (fs, side), ts in T.items():
        if side == 'long' and fs in excl:
            continue
        other = 'short' if side == 'long' else 'long'
        ts, score = side_score(ts)
        if T.get((fs, other)) and side_score(T[(fs, other)])[1] > score:
            continue                      # a name shows on its stronger side; the weaker side's triggers are 'against'
        n_non_theme = len({FAMILY.get(r['trigger'], r['trigger']) for r in ts if r['trigger'] != 'theme'})
        # A needs agreement: one extreme trigger alone stops at B (it still leads its trigger's list). Since the growth and
        # beat triggers (2026-12-23): score 3.5+ with 2 independent non-theme inputs, or 3+ with 3 of them.
        tier = ('A' if (score >= 3.5 and n_non_theme >= 2) or (score >= 3 and n_non_theme >= 3)
                else 'B' if score >= 2 else 'C' if score >= 1 else None)
        if not tier:
            continue
        x = uni[fs]
        out.append({'fs': fs, 'ticker': x['t'], 'company': x.get('name'), 'direction': side, 'tier': tier,
                    'score': score, 'triggers': [chip(r) for r in ts],
                    'against': [chip(r) for r in sorted(T.get((fs, other), []), key=lambda r: -r['strength'])],
                    'flags': [f for f in x.get('flags', []) if f.get('side') in (side, 'both')],
                    'themes': x.get('themes', []), 'in_book': fs in book, 'group': x.get('group'),
                    'research_id': (x.get('rids') or [None])[0]})
    out.sort(key=lambda r: (r['tier'], -r['score'], r['ticker']))

    with open(os.path.join(a.out, '40_evidence_triggers.sql'), 'w') as f:
        f.write(f"delete from public.idea_triggers where as_of = {q(a.as_of)} and source = 'evidence_triggers.sql';\n")
        ev_rows = [r for r in rows if r['source'] == 'evidence_triggers.sql']
        if ev_rows:
            f.write('insert into public.idea_triggers (as_of, ticker, fs_id, research_id, trigger, direction, strength, value, detail, source) values\n')
            f.write(',\n'.join(
                f"({q(a.as_of)},{q(uni[r['fs']]['t'])},{q(r['fs'])},{(uni[r['fs']].get('rids') or ['null'])[0]},{q(r['trigger'])},"
                f"{q(r['direction'])},{r['strength']},{'null' if r['value'] is None else r['value']},{j(r['detail'])},'evidence_triggers.sql')"
                for r in ev_rows) + ';\n')
    with open(os.path.join(a.out, '50_board.sql'), 'w') as f:
        f.write(f"delete from public.idea_board where as_of = {q(a.as_of)};\n")
        f.write('insert into public.idea_board (as_of, ticker, direction, fs_id, research_id, company, tier, score, triggers, against, flags, themes, in_book) values\n')
        f.write(',\n'.join(
            f"({q(a.as_of)},{q(r['ticker'])},{q(r['direction'])},{q(r['fs'])},{r['research_id'] or 'null'},{q(r['company'])},"
            f"{q(r['tier'])},{r['score']},{j(r['triggers'])},{j(r['against'])},{j(r['flags'])},"
            f"{q('{' + ','.join(r['themes']) + '}')}::text[],{'true' if r['in_book'] else 'false'})" for r in out) + ';\n')
    json.dump(out, open(os.path.join(a.out, 'board.json'), 'w'), default=float, indent=1)

    # Row files for load_rest.py (same content as the SQL files).
    rid = lambda fs: (uni[fs].get('rids') or [None])[0]
    json.dump([{'as_of': a.as_of, 'ticker': uni[r['fs']]['t'], 'fs_id': r['fs'], 'research_id': rid(r['fs']),
                'trigger': r['trigger'], 'direction': r['direction'], 'strength': r['strength'], 'value': r['value'],
                'detail': r['detail'], 'source': r['source']} for r in rows],
              open(os.path.join(a.out, 'rows_idea_triggers.json'), 'w'), default=float)
    json.dump([{'as_of': a.as_of, 'ticker': r['ticker'], 'direction': r['direction'], 'fs_id': r['fs'],
                'research_id': r['research_id'], 'company': r['company'], 'tier': r['tier'], 'score': r['score'],
                'triggers': r['triggers'], 'against': r['against'], 'flags': r['flags'], 'themes': r['themes'],
                'in_book': r['in_book']} for r in out],
              open(os.path.join(a.out, 'rows_idea_board.json'), 'w'), default=float)
    json.dump([{'as_of': a.as_of, 'fs_id': fs, 'ticker': x['t'], 'company': x.get('name'), 'research_ids': x.get('rids') or [],
                'peer_group': x.get('group'), 'tier': None if x.get('tier') is None else str(x['tier']), 'src': x.get('src'),
                'themes': x.get('themes', []), 'flags': x.get('flags', [])} for fs, x in sorted(uni.items())],
              open(os.path.join(a.out, 'rows_idea_universe.json'), 'w'), default=float)

    md = [f"# Idea board {a.as_of}", '']
    for tier in 'AB':
        for side in ('long', 'short'):
            rs = [r for r in out if r['tier'] == tier and r['direction'] == side]
            md.append(f"## Tier {tier} {side}s ({len(rs)})")
            for r in rs:
                tr = ' · '.join(f"{c['label']} {c['strength']}" for c in r['triggers'])
                ag = (' | against: ' + ', '.join(f"{c['label']} {c['strength']}" for c in r['against'])) if r['against'] else ''
                fl = (' | flags: ' + ', '.join(f['flag'] for f in r['flags'])) if r['flags'] else ''
                md.append(f"- **{r['ticker']}** {r['company'] or ''}{' (book)' if r['in_book'] else ''}: {r['score']:g} = {tr}{ag}{fl}")
                for c in r['triggers']:
                    if c['why']:
                        md.append(f"  - {c['label']}: {c['why'][:200]}" + (f" ({c['top']})" if c.get('top') else ''))
            md.append('')
    cnt = defaultdict(int)
    for r in out:
        cnt[(r['tier'], r['direction'])] += 1
    md.append('Tier C: ' + ', '.join(f"{s} {cnt[('C', s)]}" for s in ('long', 'short')))
    open(os.path.join(a.out, 'board.md'), 'w').write('\n'.join(md) + '\n')
    print({f'{t}:{s}': n for (t, s), n in sorted(cnt.items())}, 'evidence triggers', sum(1 for r in rows if r['source'] != 'build_triggers.py'))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)
    e = sub.add_parser('evidence-sql'); e.add_argument('--out', required=True); e.add_argument('--as-of', required=True)
    e.add_argument('--inline', action='store_true')
    b = sub.add_parser('board'); b.add_argument('--out', required=True); b.add_argument('--as-of', required=True)
    b.add_argument('--book', required=True); b.add_argument('--exclude-long')
    a = ap.parse_args()
    evidence_sql(a) if a.cmd == 'evidence-sql' else board(a)

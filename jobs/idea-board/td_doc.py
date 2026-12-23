#!/usr/bin/env python3
"""Build the Tech Daily idea-board document (page db idea_board/latest) from a board run.

  python3 td_doc.py OUT --as-of 2026-12-22 [--sources OUT/sb_sources.json] [--doc page/td/idea_board_latest.json]

OUT is the combine.py output folder (board.json, evidence.json, universe_out.json, rows_idea_triggers.json).
sb_sources.json is research_evidence (id, primary_source, secondary_source, event_date, source_url) for the
datapoints the evidence triggers cite (REST select with the publishable key). Writes one JSON object to --doc;
db_write_files sets it as idea_board/latest in Bobby Tech Daily. Documents are capped at 256 KiB.
"""
import argparse, collections, datetime, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
# market triggers: where the number comes from (computed from these inputs on the as-of date; no single original)
MKT_SRC = {'technical': 'FactSet weekly prices', 'revisions': 'FactSet consensus revisions',
           'earnings_change': 'FactSet guidance and surprises', 'numbers_gap': 'FactSet actuals, guidance, NTM consensus',
           'insider_buy': 'Insider Score Form 4', 'insider_sell': 'Insider Score Form 4',
           'cheap': 'FactSet NTM P/E and 5-year history', 'expensive': 'FactSet NTM P/E and 5-year history',
           'theme': 'themes.json (Bobby, 2026-12-22)', 'evidence_change': 'Supabase research_evidence, scored',
           'business_model': 'Supabase research_evidence, scored', 'meta_numbers': 'META numbers agent (meta_callouts)',
           'growth_accel': 'FactSet reported quarterly sales', 'growth_decel': 'FactSet reported quarterly sales',
           'beats_up': 'FactSet sales and EPS surprise', 'beats_down': 'FactSet sales and EPS surprise'}
SHORT = {'computer_use': 'Computer use', 'space': 'Space', 'pqc': 'Post-quantum crypto',
         'supply_constrained_ai_components': 'Constrained AI parts', 'ai_power_grid': 'AI power and grid',
         'seat_saas_disrupted': 'Seat SaaS disrupted', 'consumer_hw_memory_squeeze': 'Consumer HW memory squeeze',
         'ai_server_oem_margins': 'AI-server OEM margins', 'ai_hw_2028_air_pocket': '2028 AI-hardware air pocket',
         'memory_split': 'Memory split', 'labor_arbitrage_services': 'Labour-arbitrage services',
         'agents_need_cpus': 'Agents need CPUs', 'ai_credit_chain': 'AI credit chain',
         'ai_second_sourcing': 'AI second-sourcing', 'optics_to_siph': 'Optics to silicon photonics',
         'ai_security_flood': 'AI security flood'}
URL = re.compile(r'https://[^\s,;)"]+')
TONE = re.compile(r'tone ([+-]?\d+(?:\.\d+)?) over 30 days vs ([+-]?\d+(?:\.\d+)?)')


def firm(sec):
    """Short label for how a datapoint reached us: 'Jefferies', 'Cleveland Research', 'Quartr transcript'."""
    if not sec:
        return ''
    s = URL.sub('', sec)
    m = re.match(r"^\s*([A-Z][a-z]+(?: [A-Z][A-Za-z'.-]+){1,2}(?: / [A-Z][a-z]+(?: [A-Z][A-Za-z'.-]+){1,2})?) \(([^)]{2,40})\)", s)
    if m:                                   # "Ben Bollin (Cleveland Research) email" -> Cleveland Research
        return m.group(2).strip()
    s = re.split(r' email\b| — | - "|, \d{4}-\d\d-\d\d|, "|\("|\s\(|, ', s)[0]
    return s.strip(' ,;—-')[:60]


def next_run(as_of):
    """The next weekday after the run date, at the scheduled 6:23 AM ET."""
    d = datetime.date.fromisoformat(as_of) + datetime.timedelta(days=1)
    while d.weekday() >= 5:
        d += datetime.timedelta(days=1)
    return d.isoformat() + ' 06:23 ET'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--as-of', required=True)
    ap.add_argument('--sources')
    ap.add_argument('--doc', default=os.path.join(HERE, 'page', 'td', 'idea_board_latest.json'))
    a = ap.parse_args()
    J = lambda n: json.load(open(os.path.join(a.out, n)))
    board, ev = J('board.json'), J('evidence.json')
    names, ntrig = len(J('universe_out.json')), len(J('rows_idea_triggers.json'))
    srcp = a.sources or os.path.join(a.out, 'sb_sources.json')
    SB = {r['id']: r for r in json.load(open(srcp))} if os.path.exists(srcp) else {}
    themes = {t['key']: [SHORT.get(t['key'], t['name']), t['stance'], t['status'], t['name']]
              for t in json.load(open(os.path.join(HERE, 'themes.json')))['themes']}
    # evidence items by (fs, trigger, direction); the evidence query still calls META callouts 'numbers_gap'
    EV = {}
    for r in ev:
        k = 'meta_numbers' if r['trigger'] == 'numbers_gap' else r['trigger']
        EV[(r['fs'], k, r['direction'])] = r['detail'].get('items') or []

    def items(fs, k, d):
        out = []
        for i in EV.get((fs, k, d), []):
            if k == 'meta_numbers':
                out.append({'mc': i['id'], 'p': 'META numbers agent', 'f': '', 'dt': i.get('date', ''), 'u': '',
                            'x': (i.get('text') or '')[:260], 'sc': 0})
                continue
            s = SB.get(i['id'], {})
            p = s.get('primary_source') or i.get('src') or ''
            m = URL.search(' '.join(filter(None, [s.get('source_url'), p, s.get('secondary_source')])))
            out.append({'id': i['id'], 'p': URL.sub('', p).strip(' ,')[:110], 'f': firm(s.get('secondary_source')),
                        'dt': s.get('event_date') or i.get('date', ''), 'u': m.group(0) if m else '',
                        'x': (i.get('text') or '')[:260], 'sc': i.get('score') or 0})
        return sorted(out, key=lambda x: x['dt'], reverse=True)

    rows = []
    for r in board:
        d, opp = r['direction'], 'short' if r['direction'] == 'long' else 'long'
        tr = []
        for c in r['triggers']:
            o = {'k': c['trigger'], 'l': c['label'], 's': c['strength'], 'w': c['why'], 'src': MKT_SRC.get(c['trigger'], '')}
            it = items(r['fs'], c['trigger'], d)
            if it:
                o['it'] = it[:3]
            m = TONE.search(c['why']) if c['trigger'] == 'evidence_change' else None
            if m and float(m.group(1)) * float(m.group(2)) < 0:
                o['inf'] = 1        # tone flipped sign: an inflection
            if o['w'].startswith('Inflection: '):
                o['inf'], o['w'] = 1, o['w'][len('Inflection: '):]   # growth turned (decel to accel or back)
            tr.append(o)
        ag = []
        for c in r['against']:
            o = {'k': c['trigger'], 'l': c['label'], 's': c['strength'], 'w': c['why'], 'src': MKT_SRC.get(c['trigger'], '')}
            it = items(r['fs'], c['trigger'], opp)
            if it:
                o['it'] = it[:2]
            ag.append(o)
        rows.append({'t': r['ticker'], 'fs': r['fs'], 'n': r['company'] if r['company'] != r['ticker'] else '',
                     'g': r['group'] or '', 'd': d, 'tier': r['tier'], 'sc': r['score'], 'b': 1 if r['in_book'] else 0,
                     'rid': r.get('research_id'), 'tr': tr, 'ag': ag,
                     'fl': [[f['flag'], f['why']] for f in r['flags'] if f['side'] in (d, 'both')],
                     'th': r['themes']})
    cnt = collections.Counter((r['tier'], r['d']) for r in rows)
    last_ev = max((i['dt'] for r in rows for t in r['tr'] for i in t.get('it', []) if i.get('id')), default='')
    doc = {'v': 1, 'as_of': a.as_of, 'built_at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'),
           'names': names, 'n_trig': ntrig, 'n_rows': len(rows),
           'counts': {t: {'long': cnt[(t, 'long')], 'short': cnt[(t, 'short')]} for t in 'ABC'},
           'run': {'task': 'Idea board refresh (Tech Daily, weekdays 6:23 AM ET)', 'how': 'scheduled task following jobs/idea-board/REFRESH.md',
                   'next': next_run(a.as_of)},
           'themes': themes,
           # [source, what it captures, cadence, lag, last published, next expected]
           'src': [['Supabase research_evidence (scored with the idea-board rubric)', 'datapoints from every digest, with magnitude, tier and change type', 'daily (digests)', 'same day', last_ev, 'with each digest'],
                   ['META callouts (meta_callouts, kind numbers)', 'numbers callouts from the META agents', 'daily (META runs)', '0-1 day', a.as_of, 'next META run'],
                   ['FactSet consensus and guidance', 'EPS and sales consensus, revisions, company guidance, surprises, NTM sales', 'daily', '1 day', a.as_of, 'next board run'],
                   ['FactSet prices and fundamentals', 'weekly prices, 5-year NTM P/E, shares outstanding, earnings calendar', 'daily', '1 day', a.as_of, 'next board run'],
                   ['Insider Score', 'Form 4 open-market buys and sells (90 days)', 'daily', '2 business days (Form 4)', a.as_of, 'next board run'],
                   ['themes.json', "Bobby's themes and stances", 'when Bobby changes them', 'none', '2026-12-22', 'on change']],
           'rows': rows}
    os.makedirs(os.path.dirname(a.doc), exist_ok=True)
    s = json.dumps(doc, separators=(',', ':'), ensure_ascii=False)
    open(a.doc, 'w').write(s)
    kib = len(s.encode()) / 1024
    print(f'{len(rows)} rows, {kib:.0f} KiB', 'OVER 256 KiB' if kib > 255 else 'ok')


if __name__ == '__main__':
    main()

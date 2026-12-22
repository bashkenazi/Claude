#!/usr/bin/env python3
"""Build the idea-board page: page/index.html (static, numbers baked in) and page/board.json.

  python3 page.py OUT_DIR --as-of 2026-12-22 [--page-dir page]

OUT_DIR is the combine.py output folder (board.json, universe_out.json, rows_idea_triggers.json).
The page fetches board.json beside it, so a daily run rewrites both files and republishes them.
"""
import argparse, collections, datetime, html, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
SHORT = {'computer_use': 'Computer use', 'space': 'Space', 'pqc': 'Post-quantum crypto',
         'supply_constrained_ai_components': 'Constrained AI parts', 'ai_power_grid': 'AI power and grid',
         'seat_saas_disrupted': 'Seat SaaS disrupted', 'consumer_hw_memory_squeeze': 'Consumer HW memory squeeze',
         'ai_server_oem_margins': 'AI-server OEM margins', 'ai_hw_2028_air_pocket': '2028 AI-hardware air pocket',
         'memory_split': 'Memory split', 'labor_arbitrage_services': 'Labour-arbitrage services',
         'agents_need_cpus': 'Agents need CPUs', 'ai_credit_chain': 'AI credit chain',
         'ai_second_sourcing': 'AI second-sourcing', 'optics_to_siph': 'Optics to silicon photonics',
         'ai_security_flood': 'AI security flood'}
KEEP = ['ticker', 'company', 'direction', 'tier', 'score', 'triggers', 'against', 'flags', 'themes', 'in_book', 'group']


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--as-of', required=True)
    ap.add_argument('--page-dir', default=os.path.join(HERE, 'page'))
    a = ap.parse_args()
    board = json.load(open(os.path.join(a.out, 'board.json')))
    names = len(json.load(open(os.path.join(a.out, 'universe_out.json'))))
    trig = len(json.load(open(os.path.join(a.out, 'rows_idea_triggers.json'))))
    themes = {t['key']: {'label': SHORT.get(t['key'], t['name']), 'name': t['name'], 'stance': t['stance'],
                         'status': t['status']} for t in json.load(open(os.path.join(HERE, 'themes.json')))['themes']}
    rows = [{k: r.get(k) for k in KEEP} for r in board]
    os.makedirs(a.page_dir, exist_ok=True)
    data = {'as_of': a.as_of, 'names': names, 'triggers': trig, 'themes': themes, 'rows': rows}
    with open(os.path.join(a.page_dir, 'board.json'), 'w') as f:
        json.dump(data, f, separators=(',', ':'))
    n = collections.Counter((r['tier'], r['direction']) for r in rows)
    d = datetime.date.fromisoformat(a.as_of)
    day = f'{d.day} {d:%b %Y}'
    head = f"{n[('A', 'long')]} longs and {n[('A', 'short')]} shorts reach tier A"
    sub = (f'{names} names screened, {trig} triggers fired, {len(rows)} names on the board. '
           'Any one trigger can put a name on the board; a theme on its own caps at C.')
    opt = lambda v, t: f'      <option value="{html.escape(v)}">{html.escape(t)}</option>'
    used = collections.Counter(k for r in rows for k in r['themes'])
    theme_opts = '\n'.join(opt(k, f"{themes[k]['label']} ({themes[k]['stance']})") for k in
                           sorted(used, key=lambda k: themes.get(k, {}).get('label', k)) if k in themes)
    group_opts = '\n'.join(opt(g, g) for g in sorted({r['group'] for r in rows if r['group']}, key=str.lower))
    tpl = open(os.path.join(HERE, 'page_template.html')).read()
    out = (tpl.replace('{{DAY}}', html.escape(day)).replace('{{HEAD}}', html.escape(head))
              .replace('{{SUB}}', html.escape(sub)).replace('{{THEME_OPTS}}', theme_opts)
              .replace('{{GROUP_OPTS}}', group_opts))
    with open(os.path.join(a.page_dir, 'index.html'), 'w') as f:
        f.write(out)
    print(head, '|', sub)


if __name__ == '__main__':
    main()

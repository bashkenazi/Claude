#!/usr/bin/env python3
"""Idea board feedback sync: turns Bobby's "Your take" verdicts into the two Notion toggles and the calibration counts.

Usage: python3 -I fb_sync.py ROWS.json [--px PRICES.json] [--asof YYYY-MM-DD] [--out OUTDIR]

ROWS.json  rows from Supabase (project hftouzahniiwigcchvje), as a JSON list:
           select key, ticker, fs_id, direction, headline, verdict, why, triaged_at, px0, px0_date, context
           from public.idea_feedback where source = 'idea-board' and (verdict is not null or coalesce(why, '') <> '')
           order by coalesce(triaged_at, updated_at) desc
           (add updated_at to the select). Keys ib-board-<time> are Bobby's free-text feedback on the board itself (no ticker).
PRICES.json optional {fs_id: latest price} (FactSet GlobalPrices) to grade the move since triage.

Writes OUTDIR/board_notes.md (dated lines for the toggle "Idea Board — feedback": Bobby's own words from the box at the top
of Pipeline › Idea board), OUTDIR/verdicts.md (body of the toggle "Bobby's verdicts from Tech Daily", notes without a
verdict included), OUTDIR/calibration.md (first lines of
"Calibration from Bobby's verdicts"; keep the standing bullets under them) and OUTDIR/calibration.json (counts per trigger,
per reason word and the triage hit rate). Counts only: the proposed weight changes in SCORING.md apply once Bobby approves.
"""
import json, sys, argparse, collections

LABEL = {'evidence_change': 'Evidence', 'business_model': 'Business change', 'meta_numbers': 'META numbers', 'numbers_gap': 'Numbers gap',
         'earnings_change': 'Earnings', 'revisions': 'Revisions', 'technical': 'Technical', 'insider_buy': 'Insider buying',
         'insider_sell': 'Insider selling', 'cheap': 'Cheap', 'expensive': 'Expensive', 'theme': 'Theme',
         'growth_accel': 'Growth accelerating', 'growth_decel': 'Growth decelerating', 'beats_up': 'Beats getting larger', 'beats_down': 'Beats getting smaller'}
VL = {'pursue': '✓ Pursue', 'watch': '👀 Watch', 'pass': '✕ Pass', 'flip': '⇄ Wrong direction'}
GOOD, BAD = {'pursue', 'watch'}, {'pass', 'flip'}
REASONS = [('already known', ('known', 'consensus', 'priced', 'obvious', 'everyone')), ('no gap to the Street', ('no gap', 'in line', 'street has')),
           ('too small or illiquid', ('small', 'illiquid', 'liquidity', 'adv')), ('too levered', ('lever', 'debt', 'balance sheet')),
           ('overlaps the book', ('overlap', 'already own', 'in the book', 'already long', 'already short')), ('no catalyst', ('catalyst',)),
           ('late', ('late', 'already moved', 'ran', 'too far')), ('valuation', ('valuation', 'expensive', 'multiple', 'cheap')),
           ('wrong read of the data', ('wrong', 'misread', 'not what', 'stale', 'old news'))]


def esc(s):
    return str(s or '').replace('\\', '\\\\').replace('$', '\\$').replace('<', '&lt;').replace('[', '\\[').replace(']', '\\]')


def move(r, px):
    p0, p1 = r.get('px0'), px.get(r.get('fs_id') or '')
    try:
        m = float(p1) / float(p0) - 1
    except (TypeError, ValueError, ZeroDivisionError):
        return None
    return -m if r.get('direction') == 'short' else m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('rows'); ap.add_argument('--px'); ap.add_argument('--asof', default=''); ap.add_argument('--out', default='.')
    a = ap.parse_args()
    allrows = json.load(open(a.rows))
    px = json.load(open(a.px)) if a.px else {}
    board = [r for r in allrows if str(r.get('key') or '').startswith('ib-board-') and r.get('why')]
    notes = [r for r in allrows if r not in board]
    bl = [f"- <b>{esc(str(r.get('updated_at') or r.get('triaged_at') or r.get('key', '')[9:17])[:10])}</b> (Tech Daily box) {esc(r.get('why'))}" for r in board]
    open(f'{a.out}/board_notes.md', 'w').write('\n'.join(bl) if bl else '')
    rows = [r for r in notes if r.get('verdict')]
    lines = []
    for r in notes:
        if not r.get('verdict'):
            d = str(r.get('updated_at') or r.get('triaged_at') or '')[:10]
            lines.append(f"- <b>{esc(d)}</b> · <b>{esc(r.get('ticker'))}</b> {esc(r.get('direction'))} · <b>💬 note</b> — \"{esc(r.get('why'))}\"")
            continue
        m = move(r, px)
        d = str(r.get('triaged_at') or '')[:10]
        mv = f" · {r.get('px0')} → {'+' if m >= 0 else ''}{m * 100:.1f}% since" if m is not None else (f" · triaged at {r.get('px0')}" if r.get('px0') else '')
        ctx = r.get('context') or {}
        tr = ', '.join(LABEL.get(t[0], t[0]) + ' ' + str(t[1]) for t in ctx.get('tr', []))
        lines.append(f"- <b>{esc(d)}</b> · <b>{esc(r.get('ticker'))}</b> {esc(r.get('direction'))} · <b>{VL.get(r.get('verdict'), esc(r.get('verdict')))}</b>"
                     f"{' — ' + chr(34) + esc(r.get('why')) + chr(34) if r.get('why') else ' (no reason given)'}{mv}"
                     + (f" · tier {esc(ctx.get('tier'))}, triggers: {esc(tr)}" if tr else ''))
    open(f'{a.out}/verdicts.md', 'w').write('\n'.join(lines) if lines else f'- None yet ({a.asof}).')

    by = collections.defaultdict(lambda: collections.Counter())
    for r in rows:
        for t in (r.get('context') or {}).get('tr', []):
            by[t[0]][r.get('verdict')] += 1
    reasons = collections.Counter()
    for r in rows:
        w = str(r.get('why') or '').lower()
        if r.get('verdict') in BAD and w:
            for name, keys in REASONS:
                if any(k in w for k in keys):
                    reasons[name] += 1
    graded = []
    for r in rows:
        m = move(r, px)
        if m is None or r.get('verdict') == 'watch':
            continue
        graded.append((m > 0) if r['verdict'] == 'pursue' else (m <= 0.05) if r['verdict'] == 'pass' else (m < 0))
    trig = []
    for k, c in sorted(by.items(), key=lambda kv: -sum(kv[1].values())):
        g, b = sum(c[v] for v in GOOD), sum(c[v] for v in BAD)
        flag = 'candidate to drop one step' if b >= 2 * max(g, 1) and g + b >= 8 else 'candidate to gain one step' if g >= 2 * max(b, 1) and g + b >= 8 else ''
        trig.append({'trigger': k, 'label': LABEL.get(k, k), 'pursue': c['pursue'], 'watch': c['watch'], 'pass': c['pass'], 'flip': c['flip'], 'flag': flag})
    cal = {'asof': a.asof, 'n': len(rows), 'by_verdict': dict(collections.Counter(r.get('verdict') for r in rows)), 'by_trigger': trig,
           'reasons': dict(reasons.most_common()), 'hit_rate': (sum(graded) / len(graded)) if graded else None, 'graded': len(graded)}
    json.dump(cal, open(f'{a.out}/calibration.json', 'w'), indent=1, ensure_ascii=False)
    bv = cal['by_verdict']
    md = [f"<i>Replaced each sync. Last run {esc(a.asof)}: {len(rows)} verdicts (✓ {bv.get('pursue', 0)} · 👀 {bv.get('watch', 0)} · ✕ {bv.get('pass', 0)} · ⇄ {bv.get('flip', 0)})"
          + (f"; triage hit rate {cal['hit_rate'] * 100:.0f}% of {len(graded)} graded" if graded else '') + ".</i>", '']
    if trig:
        md.append('- <b>By trigger</b> (ideas the trigger was on: ✓ / 👀 / ✕ / ⇄):')
        md += [f"\t- {esc(t['label'])}: {t['pursue']} / {t['watch']} / {t['pass']} / {t['flip']}{' · <b>' + t['flag'] + '</b>' if t['flag'] else ''}" for t in trig]
    if reasons:
        md.append('- <b>Pass and wrong-direction reasons:</b> ' + '; '.join(f'{esc(k)} {v}' for k, v in reasons.most_common()))
    open(f'{a.out}/calibration.md', 'w').write('\n'.join(md))
    print(json.dumps({'verdicts': len(rows), 'triggers': len(trig), 'graded': len(graded)}))


if __name__ == '__main__':
    main()

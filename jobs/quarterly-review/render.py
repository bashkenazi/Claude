"""Quarterly review PDF renderer (company-agnostic).

Input: a JSON config produced by a company builder (see build_snow.py):
{
  "title": "...", "subtitle": "...", "source": "...", "generated": "YYYY-MM-DD HH:MM ET",
  "columns": [{"label": "3QF27A", "sub": "Oct-26", "est": false, "fy": false, "year_start": false}, ...],
  "sections": [{"title": "...", "page_break": false, "rows": [
      {"label": "...", "values": [...], "fmt": "m|pct|pts|eps|int|x|text", "style": "main|sub|cons|gd|disc|calc",
       "indent": 0, "cons_est": false, "note": "..."},
      {"label": "...", "text": "...", "style": "comment"}          # one text cell spanning every column
  ]}]
}
Usage: python3 render.py <config.json> <out.pdf> [--html out.html]
"""
import html, json, sys
from pathlib import Path

def fmt(v, kind):
    if v is None or v == '':
        return ''
    if kind == 'text' or isinstance(v, str):
        return html.escape(str(v))
    neg = v < 0
    a = abs(v)
    if kind == 'm':
        s = f'{a:,.0f}' if a >= 100 else f'{a:,.1f}'
    elif kind == 'int':
        s = f'{a:,.0f}'
    elif kind == 'pct':
        s = f'{a * 100:.1f}%'
    elif kind == 'pts':
        s = f'{a * 100:.1f}pts'
        return f'({s})' if neg else f'+{s}'
    elif kind == 'eps':
        s = f'${a:.2f}'
    elif kind == 'x':
        s = f'{a:.1f}x'
    elif kind == 'sh':
        s = f'{a:,.1f}'
    else:
        s = f'{a:,.2f}'
    return f'({s})' if neg else s

CSS = """
@page { size: letter landscape; margin: 0.32in 0.28in 0.42in 0.28in; }
* { box-sizing: border-box; }
body { font-family: Arial, Helvetica, sans-serif; font-size: 6.6pt; color: #111; margin: 0; }
.title { font-size: 9.5pt; font-weight: bold; margin: 0 0 1px 0; }
.subtitle { font-size: 7pt; color: #444; margin: 0 0 4px 0; }
table { border-collapse: collapse; width: 100%; table-layout: fixed; }
th, td { padding: 1px 2px; vertical-align: top; }
td.v, th.v { text-align: right; white-space: nowrap; overflow: hidden; }
thead th { font-weight: bold; border-bottom: 1px solid #333; background: #fff; }
thead tr.sub th { font-weight: normal; color: #555; font-size: 6pt; border-bottom: 1px solid #333; }
.est { background: #f1f3f5; }
.ys { border-left: 0.6px solid #b8bec6; }
.estart { border-left: 1.6px solid #333; }
.fystart { border-left: 1.6px solid #333; }
tr.section td { font-weight: bold; font-size: 7.2pt; background: #dfe6ee; border-top: 1px solid #8a99ab; padding-top: 2px; }
tr.main td { font-weight: bold; border-top: 0.5px solid #d5d9de; }
tr.cons td { color: #6b7280; font-style: italic; }
tr.gd td { color: #1f4e9c; }
tr.calc td { color: #111; }
tr.disc td { color: #1f4e9c; font-size: 5.9pt; }
tr.disc td.v { white-space: normal; text-align: left; word-break: normal; overflow-wrap: anywhere; line-height: 1.12; }
tr.comment td { font-size: 6.1pt; color: #1f2937; border-top: 0.5px dotted #c9ced4; }
tr.comment td.txt { white-space: normal; line-height: 1.2; }
td.lab { white-space: normal; overflow-wrap: anywhere; }
td.lab.i1 { padding-left: 9px; } td.lab.i2 { padding-left: 17px; }
td.cest { color: #6b7280; font-style: italic; }
tr { page-break-inside: avoid; }
tr.pb { page-break-before: always; }
.key { font-size: 6pt; color: #555; margin-top: 4px; }
"""

def render(cfg):
    cols = cfg['columns']
    nq = sum(1 for c in cols if not c.get('fy'))
    label_w = cfg.get('label_width_in', 2.05)
    cls = []
    seen_est = False
    for i, c in enumerate(cols):
        k = []
        if c.get('est'):
            k.append('est')
            if not seen_est:
                k.append('estart'); seen_est = True
        if c.get('fy') and (i == 0 or not cols[i - 1].get('fy')):
            k.append('fystart'); seen_est = c.get('est', False) or seen_est
            if c.get('est') and 'estart' in k:
                k.remove('estart')
        elif c.get('year_start') and 'estart' not in k:
            k.append('ys')
        if c.get('fy') and c.get('est') and i > 0 and cols[i - 1].get('fy') and not cols[i - 1].get('est'):
            k.append('estart')
        cls.append(' '.join(k))
    out = ['<!DOCTYPE html><html><head><meta charset="utf-8"><style>', CSS, '</style></head><body>']
    out.append(f'<div class="title">{html.escape(cfg["title"])}</div>')
    if cfg.get('subtitle'):
        out.append(f'<div class="subtitle">{html.escape(cfg["subtitle"])}</div>')
    out.append('<table><colgroup>')
    out.append(f'<col style="width:{label_w}in">')
    for _ in cols:
        out.append('<col>')
    out.append('</colgroup><thead><tr>')
    out.append(f'<th style="text-align:left">{html.escape(cfg.get("unit_label", "US$ m"))}</th>')
    for c, k in zip(cols, cls):
        out.append(f'<th class="v {k}">{html.escape(c["label"])}</th>')
    out.append('</tr><tr class="sub"><th></th>')
    for c, k in zip(cols, cls):
        out.append(f'<th class="v {k}">{html.escape(c.get("sub", ""))}</th>')
    out.append('</tr></thead><tbody>')
    ncol = len(cols) + 1
    for si, sec in enumerate(cfg['sections']):
        pb = ' pb' if sec.get('page_break') else ''
        out.append(f'<tr class="section{pb}"><td colspan="{ncol}">{html.escape(sec["title"])}</td></tr>')
        for r in sec['rows']:
            st = r.get('style', 'sub')
            ind = r.get('indent', 0 if st == 'main' else 1)
            lab = html.escape(r['label'])
            title = f' title="{html.escape(r["note"])}"' if r.get('note') else ''
            if st == 'comment':
                out.append(f'<tr class="comment"><td class="lab i{ind}"{title}>{lab}</td>'
                           f'<td class="txt" colspan="{len(cols)}">{html.escape(r.get("text", ""))}</td></tr>')
                continue
            vals = r.get('values', [None] * len(cols))
            out.append(f'<tr class="{st}"><td class="lab i{ind}"{title}>{lab}</td>')
            for j, (v, k) in enumerate(zip(vals, cls)):
                extra = ''
                if r.get('cons_est') and cols[j].get('est'):
                    extra = ' cest'
                out.append(f'<td class="v {k}{extra}">{fmt(v, r.get("fmt", "m"))}</td>')
            out.append('</tr>')
    out.append('</tbody></table>')
    if cfg.get('key'):
        out.append(f'<div class="key">{html.escape(cfg["key"])}</div>')
    out.append('</body></html>')
    return ''.join(out)

def to_pdf(html_text, pdf_path, footer):
    """Print through Node Playwright (render_pdf.js): the Python package is not installed in every environment."""
    import subprocess, tempfile
    with tempfile.NamedTemporaryFile('w', suffix='.html', delete=False, encoding='utf-8') as f:
        f.write(html_text)
    subprocess.run(['node', str(Path(__file__).with_name('render_pdf.js')), f.name, str(pdf_path), footer], check=True)

if __name__ == '__main__':
    cfg = json.load(open(sys.argv[1]))
    h = render(cfg)
    if '--html' in sys.argv:
        Path(sys.argv[sys.argv.index('--html') + 1]).write_text(h, encoding='utf-8')
    to_pdf(h, sys.argv[2], f'{cfg.get("source", "")} · Generated {cfg.get("generated", "")}')
    print('wrote', sys.argv[2])

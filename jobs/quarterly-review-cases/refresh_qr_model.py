"""Refresh a saved qr_model doc (srs-qr/2) from a newer version of the same analyst workbook's QR sheet.
Each saved row is matched to the sheet row whose values agree with it on the reported quarters both versions share;
the matched row is then re-read for the new period window. Rows with no match keep their old values by period label.
Usage: python3 -I refresh_qr_model.py <old.json> <model.xlsx> <sheet> <period_row> <last_actual e.g. 3Q27> <nq_back> <nq_fwd> <fy_from> <fy_to> <out.json> [extra.json]"""
import json, sys, re, datetime, openpyxl
from openpyxl.utils import get_column_letter as gl
old = json.load(open(sys.argv[1])); wb = openpyxl.load_workbook(sys.argv[2], data_only=True); Q = wb[sys.argv[3]]; PR = int(sys.argv[4])
last, nb, nf_, fy0, fy1, outp = sys.argv[5], int(sys.argv[6]), int(sys.argv[7]), int(sys.argv[8]), int(sys.argv[9]), sys.argv[10]
extra = json.load(open(sys.argv[11])) if len(sys.argv) > 11 else {}
col = {}
for c in range(1, Q.max_column + 1):
    v = Q.cell(PR, c).value
    if isinstance(v, str) and re.fullmatch(r'20\d\d Q[1-4]', v.strip()): col[f'{v[-1]}Q{v[2:4]}'] = gl(c)
    elif isinstance(v, str) and re.fullmatch(r'20\d\d [AE]', v.strip()): col[f'FY{v[2:4]}'] = gl(c)
qs = [k for k in col if 'Q' in k and not k.startswith('FY')]
i = qs.index(last); newq = qs[i - nb + 1:i + nf_ + 1]; newf = [f'FY{y:02d}' for y in range(fy0, fy1 + 1)]
MON = ['Apr', 'Jul', 'Oct', 'Jan']
def end(lab):
    if lab.startswith('FY'): return f"Jan-{lab[2:]}"
    q, y = int(lab[0]), int(lab[2:4]); return f"{MON[q-1]}-{y - 1 if q < 4 else y:02d}"
periods = [{'end': end(l), 'est': qs.index(l) > i, 'label': l, 'type': 'q'} for l in newq] + [{'end': end(l), 'est': int(l[2:]) > int(last[2:]) or (int(l[2:]) == int(last[2:]) and last[0] != '4'), 'label': l, 'type': 'fy'} for l in newf]
oldP = [p['label'] for p in old['periods']]
def numparse(s):
    s = str(s).strip().replace('$', '').replace(',', '').replace('pts', '').replace('+', '')
    neg = s.startswith('(') and s.endswith(')'); s = s.strip('()')
    pc = s.endswith('%'); s = s.rstrip('%')
    try: v = float(s)
    except ValueError: return None
    v = -v if neg else v; return v / 100 if pc else v
def style(vals):
    ss = [str(v) for v in vals if str(v).strip()]
    pc = any(s.endswith('%') for s in ss); dol = any(s.startswith('$') or s.startswith('($') for s in ss)
    dec = 0; decs = 0
    for s in ss:
        m = re.search(r'\.(\d+)', s)
        if m:
            n = numparse(s)
            if n is not None and abs(n) < (10 if pc else 1000): dec = max(dec, len(m.group(1)))
    return pc, dol, dec
def fmt(v, st):
    if v is None or v == '': return ''
    if isinstance(v, str): return v.strip()
    if not isinstance(v, (int, float)): return str(v)
    pc, dol, dec = st
    if pc: s = f"{abs(v) * 100:.{dec or 1}f}%"
    elif abs(v) >= 1000: s = f"{abs(v):,.0f}"
    else: s = f"{abs(v):,.{dec}f}"
    if dol: s = '$' + s
    return f"({s})" if v < 0 else s
cand = [r for r in range(PR + 1, Q.max_row + 1)]
cmpP = [p for p in oldP if p in col and not next(x for x in old['periods'] if x['label'] == p)['est']]
hidden = set(old.get('hidden') or []); stats = {'matched': 0, 'kept': 0, 'hidden_calc': 0}
for sec in old['sections']:
    for r in sec['rows']:
        ov = dict(zip(oldP, r.get('v') or []))
        if '(calc)' in r['label'] or '(filed)' in r['label']:
            if '(calc)' in r['label']: hidden.add(r['rid']); stats['hidden_calc'] += 1
            r['v'] = [ov.get(p, '') for p in newq + newf]; stats['kept'] += 1; continue
        st = style(r.get('v') or []); best, bs = None, 0
        nl = lambda x: re.sub(r'[^a-z0-9%/]+', ' ', str(x or '').lower()).strip()
        same = [rr for rr in cand if any(nl(Q.cell(rr, c).value) == nl(r['label'].split(' · ')[-1]) for c in range(1, 4))]
        for rr in (same or cand):
            sc = 0; nz = 0
            for p in cmpP:
                o = str(ov.get(p, '')).strip()
                if not o: continue
                nz += 1; v = Q[f'{col[p]}{rr}'].value
                if fmt(v, st) == o: sc += 1
            if nz and sc > bs and sc >= max(2, int(0.6 * nz)): best, bs = rr, sc
        if best:
            r['v'] = [fmt(Q[f'{col[p]}{best}'].value, st) if p in col else '' for p in newq + newf]; r['row'] = best; stats['matched'] += 1
        else:
            r['v'] = [ov.get(p, '') for p in newq + newf]; stats['kept'] += 1
for rid, vals in (extra.get('set') or {}).items():
    for sec in old['sections']:
        for r in sec['rows']:
            if r['rid'] == rid:
                for p, v in vals.items():
                    if p in newq + newf: r['v'][(newq + newf).index(p)] = v
old['periods'] = periods; old['hidden'] = sorted(hidden); old['last_reported'] = last
old['built_at'] = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ')
old['source'] = dict(old.get('source') or {}, **(extra.get('source') or {}))
if extra.get('notes'): old['notes'] = extra['notes']
json.dump(old, open(outp, 'w'), separators=(',', ':'))
print(stats, newq[0], '..', newq[-1], newf)

"""Build qr/cases/DDOG.json for Tech Daily from Poojan's Datadog model (Summary, Model, Rev and VA Consensus sheets).
Usage: python3 -I build_cases_ddog.py <model.xlsx> <out.json> '<meta-json>'
  meta: analyst, file, url, modified, price, price_date, val_default (optional), check, notes.
Read-only on the model. The page re-runs every case with page/ddog-engine.js; run check_engine_ddog.js after a rebuild.

How the model works (and what the engine copies), quarterly from the first estimate quarter (calendar fiscal year):
  Revenue (Rev sheet) = expansion revenue + new-account revenue.
    Expansion = dollar-based net retention (NRR, by case) x total revenue in the same quarter a year earlier.
    New = net customer adds x revenue per new customer / 1000. Net adds and revenue per new customer grow y/y on the
    same quarter a year earlier (rates by case). Customers = last quarter + net adds.
  Deferred revenue: current = a multiple of quarterly revenue (by case); long-term = 2.3% of revenue. Billings = revenue + change in deferred.
  Non-GAAP gross margin by case; R&D, S&M and G&A grow y/y on the same quarter a year earlier (rates by case).
  SBC by line held at the last reported quarter; GAAP = non-GAAP less SBC and amortization of intangibles (FY26 figure / 4).
  Interest income = 3% a year on last quarter's cash + marketable securities; interest expense = 4% on the convertible notes.
  Tax: 21% of non-GAAP pre-tax profit, 15% of GAAP (none when pre-tax is negative).
  CFO margin: upside and base = this quarter's non-GAAP operating margin + last year's (CFO margin - operating margin) - 2% (4Q26),
    - 1% (1Q27-4Q28); 2029 quarters are typed values. Downside = typed values (a chain from row 420 history; see flags).
  Capex % of revenue by case; capitalized software = last year's % of revenue - 0.2%. FCF = CFO - capex - capitalized software.
  Depreciation by PP&E class (gross / useful life); buybacks are switched off in the model (0); +0.5m shares a quarter from awards.
  AR = DSO days of revenue, AP = payable days of GAAP COGS; other liabilities absorb the rest of CFO.
The Summary sheet's case = Summary!R5 (1 upside, 2 base, 3 downside). The workbook is read as last saved."""
import openpyxl, json, sys, datetime, re
from openpyxl.utils import column_index_from_string as ci, get_column_letter as gl
p = sys.argv[1]
wb = openpyxl.load_workbook(p, data_only=True)
M, R, V, S = wb['Model'], wb['Rev'], wb['VA Consensus'], wb['Summary']
num = lambda v: v if isinstance(v, (int, float)) and not isinstance(v, bool) else None
ser = lambda ws, row, cols: [num(ws[f'{c}{row}'].value) for c in cols]
one = lambda ws, row, c: num(ws[f'{c}{row}'].value)

# ---- columns: Model row 9 holds '3Q26A' / '4Q26E' (calendar fiscal year), FY columns 'FY26E'
per = {gl(c): str(M.cell(9, c).value or '').strip() for c in range(2, M.max_column + 1)}
qcols = [c for c, v in per.items() if re.fullmatch(r'[1-4]Q\d\d[AE]', v)]
i0 = next(i for i, c in enumerate(qcols) if per[c].endswith('E'))
QC = qcols[i0:i0 + 13]                                         # 13 forecast quarters
yy0 = int(per[QC[0]][2:4])
HC = [c for c in qcols[:i0] if int(per[c][2:4]) >= yy0 - 3][-15:]   # 15 reported quarters
LAST = HC[-1]
FYC = [c for c, v in per.items() if re.fullmatch(r'FY\d\d[AE]', v)]
FY = [c for c in FYC if int(per[c][2:4]) >= int(per[HC[0]][2:4])]
sw = S['R5'].value
out = {'id': 'DDOG', 'file': 'DDOG model', 'unit': 'US$ m', 'q': [per[c] for c in QC], 'hq': [per[c] for c in HC], 'switch': sw}

# ---- case drivers (sheet, upside, base, downside rows); each row is stored values or a chain on its own row / the base row
CASED = {'nrr': (R, 56, 57, 58), 'rpn_g': (R, 72, 73, 74), 'adds_g': (R, 83, 84, 85), 'def_mult': (R, 101, 102, 103),
         'gm': (M, 97, 98, 99), 'rd_g': (M, 106, 107, 108), 'ga_g': (M, 115, 116, 117), 'sm_g': (M, 124, 125, 126), 'capex_pct': (M, 522, 523, 524)}
cases = {'up': {}, 'base': {}, 'down': {}}
for k, (ws, u, b, d) in CASED.items():
    for nm, row in (('up', u), ('base', b), ('down', d)):
        cases[nm][k] = [x or 0 for x in ser(ws, row, QC)]
# CFO margin: upside and base rows (418 = 419) are a formula on this quarter's operating margin until the typed 2029 values; the engine
# runs the formula where the driver is null. Downside (row 420) is typed values throughout.
wf = openpyxl.load_workbook(p, data_only=False)['Model']
isf = lambda c, r: isinstance(wf[f'{c}{r}'].value, str) and wf[f'{c}{r}'].value.startswith('=')
cfo_base = [None if isf(c, 419) else num(M[f'{c}419'].value) for c in QC]
cases['up']['cfo_m'] = list(cfo_base); cases['base']['cfo_m'] = list(cfo_base)
cases['down']['cfo_m'] = ser(M, 420, QC)
out['cases'] = cases
# the step in the formula (-2% / -1%), read from the base row's formulas
adj = []
for c in QC:
    f = wf[f'{c}419'].value
    m = re.search(r'([+-]\d+(?:\.\d+)?)%\s*$', f) if isinstance(f, str) else None
    adj.append(float(m.group(1)) / 100 if m else 0)

# ---- fixed inputs (same in every case)
FIXED = {'sbc_cogs': 306, 'sbc_rd': 307, 'sbc_sm': 308, 'sbc_ga': 309, 'tax': 234, 'pf_tax': 239, 'dso': 474, 'dpo': 476, 'amort': 518,
         'inc_rate': 663, 'exp_rate': 592, 'capsw_pct': 530, 'eso': 572, 'bb_px': 577, 'dps': 581}
fixed = {k: [x or 0 for x in ser(M, r, QC)] for k, r in FIXED.items()}
fixed['sbc_oth'] = [sum(one(M, r, c) or 0 for r in (324, 325, 326)) for c in QC]
fixed['oth'] = [sum(one(M, r, c) or 0 for r in (221, 222, 223, 224)) for c in QC]
fixed['draw'] = [(one(M, 590, c) or 0) + (one(M, 597, c) or 0) for c in QC]
fixed['bb_amt'] = [x or 0 for x in ser(M, 575, QC)]
fixed['lt_mult'] = [x or 0 for x in ser(R, 106, QC)]
fixed['cfo_adj'] = adj
fixed['life'] = {k: one(M, r, LAST) for k, r in (('lease', 507), ('comp', 508), ('furn', 509), ('sw', 510))}
out['fixed'] = fixed

# ---- starting point: the last reported quarter, and the four quarters before the first estimate for the y/y rules
st = lambda ws, r: one(ws, r, LAST)
L4 = HC[-4:]
out['start'] = {'cust': st(R, 79), 'st_def': st(M, 373), 'lt_def': st(M, 380), 'cash0': st(M, 354), 'sec': st(M, 355), 'ar': st(M, 356), 'ap': st(M, 371),
                'ppe': st(M, 363), 'intang': st(M, 365), 'gw': st(M, 364), 'gross': {k: st(M, r) for k, r in (('lease', 485), ('comp', 486), ('furn', 487), ('sw', 488))},
                'debt': st(M, 591), 'equity': st(M, 387), 'sh': st(M, 579), 'pf': st(M, 260), 'oth_liab': st(M, 383)}
out['lag'] = {'rev': ser(M, 24, L4), 'rpn': ser(R, 70, L4), 'adds': ser(R, 81, L4), 'rd': ser(M, 103, L4), 'ga': ser(M, 112, L4), 'sm': ser(M, 121, L4), 'sp': ser(M, 423, L4)}
csum = lambda rows: sum(one(M, r, LAST) or 0 for r in rows)
out['const'] = {'oca': csum([358, 359]), 'olta': csum([366, 367]), 'ocl': csum([374, 375]), 'oltl': csum([381, 382]), 'cur_debt': csum([372])}

# ---- history (model columns; every one reported)
H = {'rev': (M, 24), 'expansion': (R, 50), 'new_rev': (R, 62), 'nrr': (R, 55), 'rpn': (R, 70), 'cust': (R, 79), 'adds': (R, 81), 'arpc': (R, 90),
     'st_def': (M, 373), 'lt_def': (M, 380), 'billings': (R, 112), 'st_bill': (R, 108),
     'gp': (M, 95), 'gp_rep': (M, 90), 'cogs': (M, 88), 'rd': (M, 103), 'ga': (M, 112), 'sm': (M, 121), 'opex_ng': (M, 136), 'op': (M, 176), 'op_rep': (M, 133),
     'sbc': (M, 407), 'da': (M, 406), 'ebitda': (M, 217), 'int_exp': (M, 226), 'ebt': (M, 228), 'tax_amt': (M, 233), 'pre_ng': (M, 236), 'pf_tax_amt': (M, 238),
     'ni_rep': (M, 246), 'ni': (M, 249), 'shares': (M, 260), 'eps': (M, 272), 'cfo': (M, 416), 'fcf': (M, 454),
     'cash0': (M, 354), 'sec': (M, 355), 'ar': (M, 356), 'ap': (M, 371), 'ppe': (M, 363), 'gw': (M, 364), 'intang': (M, 365),
     'cur_debt': (M, 372), 'lt_debt': (M, 379), 'equity': (M, 387), 'eso': (M, 572), 'sh_eop': (M, 579),
     # reported only (no forecast in the model): KPIs and disclosures
     'cust_100k': (R, 139), 'arr_100k_pct': (R, 144), 'cust_1m': (R, 135), 'cust_10m': (R, 132), 'ai_arr_pct': (R, 167), 'ai_arr': (R, 168), 'nonai_g': (R, 175),
     'att2': (R, 123), 'att4': (R, 124), 'att6': (R, 125), 'att8': (R, 126), 'att10': (R, 127), 'rpo': (R, 218), 'rpo_bk': (R, 225), 'crpo_g': (R, 221),
     'arr': (R, 235), 'nn_arr': (R, 238), 'rev_na': (R, 262), 'rev_intl': (R, 267)}
hist = {k: ser(ws, r, HC) for k, (ws, r) in H.items()}
hist['int_inc'] = [-x if x is not None else None for x in ser(M, 225, HC)]           # positive = income
hist['capex'] = [-x if x is not None else None for x in ser(M, 428, HC)]
hist['capsw'] = [-x if x is not None else None for x in ser(M, 429, HC)]
hist['buyback'] = [-(x or 0) for x in ser(M, 442, HC)]
hist['cash'] = [(a or 0) + (b or 0) for a, b in zip(hist['cash0'], hist['sec'])]
hist['oth'] = [sum(one(M, r, c) or 0 for r in (221, 222, 223, 224)) for c in HC]
# driver values in reported quarters, so the driver rows read across history and forecast
cols4 = lambda ws, r: ser(ws, r, [gl(ci(c) - 4) for c in HC])
g = lambda a, b: a / b - 1 if a is not None and b else None
hist['rpn_g'] = [g(a, b) for a, b in zip(hist['rpn'], cols4(R, 70))]
hist['adds_g'] = [g(a, b) for a, b in zip(hist['adds'], cols4(R, 81))]
hist['rd_g'] = [g(a, b) for a, b in zip(hist['rd'], cols4(M, 103))]
hist['ga_g'] = [g(a, b) for a, b in zip(hist['ga'], cols4(M, 112))]
hist['sm_g'] = [g(a, b) for a, b in zip(hist['sm'], cols4(M, 121))]
hist['def_mult'] = [a / b if a is not None and b else None for a, b in zip(hist['st_def'], hist['rev'])]
hist['eso'] = [None] * len(HC)
out['hist'] = hist

# ---- consensus (Visible Alpha, as pasted in the model's VA Consensus sheet; row 7 holds '3Q-26' / 'FY-26')
vcol = {str(V.cell(7, c).value).strip(): gl(c) for c in range(3, V.max_column + 1) if V.cell(7, c).value}
vq = lambda L: vcol.get(f'{L[0]}Q-{L[2:4]}')
vf = lambda L: vcol.get(f'FY-{L[2:4]}')
CONS = {'rev': 20, 'expansion': 10, 'new_rev': 13, 'nrr': 16, 'gp': 24, 'op': 27, 'ebitda': 30, 'rd': 33, 'sm': 36, 'ga': 39, 'ni': 44, 'eps': 51, 'shares': 54,
        'capex': 66, 'fcf': 70, 'fcfps': 73, 'cfo': 75, 'st_bill': 83, 'billings': 86}
out['cons_q_labels'] = out['hq'] + out['q']
cv = lambda col, r: num(V[f'{col}{r}'].value) if col else None
out['cons_q'] = {k: [cv(vq(L), r) for L in out['cons_q_labels']] for k, r in CONS.items()}
out['fy'] = [per[c] for c in FY]
out['cons_fy'] = {k: [cv(vf(L), r) for L in out['fy']] for k, r in CONS.items()}
for blk in (out['cons_q'], out['cons_fy']):
    blk['gm'] = [a / b if a is not None and b else None for a, b in zip(blk['gp'], blk['rev'])]
    blk['op_m'] = [a / b if a is not None and b else None for a, b in zip(blk['op'], blk['rev'])]
    blk['capex'] = [abs(x) if x is not None else None for x in blk['capex']]
    blk['nrr'] = [x / 100 if x is not None and x > 3 else x for x in blk['nrr']]

# ---- Summary sheet cases (FY16..FY29 in columns B..O) and the live model columns, for the check
scol = [gl(c) for c in range(2, 16)]
out['summary_years'] = [str(S[f'{c}6'].value) for c in scol]
out['summary'] = {m: {nm: ser(S, r, scol) for nm, r in zip(('up', 'base', 'down', 'cons'), rows) if r} for m, rows in (('rev', (8, 9, 10, 11)), ('eps', (14, 15, 16, 17)), ('fcfps', (20, 21, 22, None)))}
LIVE = {'rev': (M, 24), 'expansion': (R, 50), 'new_rev': (R, 62), 'cust': (R, 79), 'st_def': (M, 373), 'billings': (R, 112), 'gp': (M, 95), 'rd': (M, 103), 'ga': (M, 112), 'sm': (M, 121),
        'op': (M, 176), 'op_rep': (M, 133), 'da': (M, 406), 'int_exp': (M, 226), 'ebt': (M, 228), 'ni': (M, 249), 'ni_rep': (M, 246), 'shares': (M, 260), 'eps': (M, 272),
        'cfo': (M, 416), 'fcf': (M, 454), 'cash0': (M, 354), 'ar': (M, 356), 'ap': (M, 371), 'ppe': (M, 363), 'intang': (M, 365), 'equity': (M, 387), 'oth_liab': (M, 383), 'bs_check': (M, 389)}
live = {k: ser(ws, r, QC) for k, (ws, r) in LIVE.items()}
live['int_inc'] = [-x if x is not None else None for x in ser(M, 225, QC)]
live['capex'] = ser(M, 520, QC)
FYE = [c for c in FY if per[c].endswith('E')]
check = {'live': live, 'live_fy': {k: ser(ws, r, FYE) for k, (ws, r) in LIVE.items()}, 'fy_e': [per[c] for c in FYE],
         'summary': out['summary'], 'summary_years': out['summary_years'], 'q': out['q'], 'switch': sw}
json.dump(check, open(sys.argv[2].replace('.json', '.check.json'), 'w'), default=str)

meta = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
out['file'] = meta.get('file', out['file'])
out['meta'] = {'analyst': meta.get('analyst', 'Poojan'), 'file': out['file'], 'url': meta.get('url', ''), 'modified': meta.get('modified', ''),
               'built_at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'), 'check': meta.get('check', ''), 'notes': meta.get('notes', '')}
out['price'] = {'v': meta.get('price'), 'd': meta.get('price_date', ''), 'src': meta.get('price_src', 'FactSet')}
out['val_default'] = meta.get('val_default') or {'base': {'m': 'evs', 'y': 'FY27', 'x': 14, 'bk': 'total'}, 'down': {'m': 'evs', 'y': 'FY27', 'x': 9, 'bk': 'total'}}
out['flags'] = meta.get('flags', [])
def rnd(o):
    if isinstance(o, float): return float('%.10g' % o)
    if isinstance(o, list): return [rnd(x) for x in o]
    if isinstance(o, dict): return {k: rnd(v) for k, v in o.items()}
    return o
json.dump(rnd(out), open(sys.argv[2], 'w'), default=str, separators=(',', ':'))
print('ok', out['hq'][0], '..', out['hq'][-1], '|', out['q'][0], '..', out['q'][-1], '|', out['fy'], '| switch', sw)

"""Build qr/cases/QLYS.json for Tech Daily from Poojan's Qualys model (Model, Revenue, VA and Summary sheets).
Usage: python3 -I build_cases_qlys.py <model.xlsx> <out.json> '<meta-json>'
  meta: analyst, file, url, modified, price, price_date, val_default (optional).
Read-only on the model. The page re-runs every case with page/qlys-engine.js; run check_engine_qlys.js after a rebuild.

How the model works (and what the engine copies), quarterly from the first estimate quarter (calendar fiscal year):
  Revenue = direct + partner (channel). Each grows y/y on the same quarter a year earlier (by case).
  Current deferred revenue grows y/y on the same quarter a year earlier (by case); long-term deferred = % of current (by case).
  Calculated current billings = revenue + change in current deferred; total billings adds the change in long-term deferred.
  Non-GAAP gross margin, S&M % of revenue, CFO margin and capex % of revenue are set by case; G&A and R&D grow y/y by case.
  SBC by line is held at the last reported quarter. GAAP = non-GAAP less SBC.
  Interest income = the last quarter's yield on average cash + short-term investments; no debt.
  Tax: 20% of non-GAAP pre-tax profit, 21.3% of GAAP pre-tax profit.
  Shares: buybacks repeat the same quarter a year earlier ($), at a price rising 3% a quarter; no award dilution in the model.
  Depreciation by PP&E class (last quarter's gross / life); amortization from the FY figure.
  AR = DSO (same quarter a year earlier) x revenue / 91.25; AP = DPO x GAAP COGS / 91.25; other liabilities absorb the rest of CFO.
The Summary sheet's case = Summary!D6 (1 upside, 2 base, 3 downside). The workbook is read as last saved."""
import openpyxl, json, sys, datetime, re
from openpyxl.utils import column_index_from_string as ci, get_column_letter as gl
p = sys.argv[1]
wb = openpyxl.load_workbook(p, data_only=True)
M, R, V = wb['Model'], wb['Revenue'], wb['VA']
S = wb.worksheets[0]                                           # 'Summary ' (trailing space)
num = lambda v: v if isinstance(v, (int, float)) and not isinstance(v, bool) else None
ser = lambda ws, row, cols: [num(ws[f'{c}{row}'].value) for c in cols]
one = lambda ws, row, c: num(ws[f'{c}{row}'].value)

# ---- columns: Model row 5 holds '2026 Q3' (calendar fiscal year). First estimate quarter = row 3 'Est.'
per = {gl(c): M.cell(5, c).value for c in range(4, M.max_column + 1)}
qcols = [c for c, v in per.items() if isinstance(v, str) and re.fullmatch(r'20\d\d Q[1-4]', v)]
est = lambda c: str(M[f'{c}3'].value or '').strip().lower().startswith('est')
first_est = next(c for c in qcols if est(c))
i0 = qcols.index(first_est)
QC = qcols[i0:i0 + 13]                                         # 13 forecast quarters
HC = [c for c in qcols[:i0] if int(per[c][:4]) >= int(per[QC[0]][:4]) - 3][-15:]   # 15 reported quarters
LAST = HC[-1]
lab = lambda c, e: f"{per[c][-1]}Q{per[c][2:4]}{'E' if e else 'A'}"
FYC = [c for c, v in per.items() if isinstance(v, str) and re.fullmatch(r'20\d\d [AE]', v.strip())]
FY = [c for c in FYC if int(per[c][:4]) >= int(per[HC[0]][:4])]
fylab = lambda c: 'FY' + per[c][2:4] + per[c].strip()[-1]
out = {'id': 'QLYS', 'file': 'QLYS model', 'unit': 'US$ m', 'q': [lab(c, 1) for c in QC], 'hq': [lab(c, 0) for c in HC], 'switch': num(S['D6'].value) or int(S['D6'].value)}

# ---- case drivers (sheet, upside, base, downside rows); up/down are base +/- a fixed step
CASED = {'direct_g': (R, 9, 10, 11), 'partner_g': (R, 22, 23, 24), 'stdef_g': (R, 48, 49, 50), 'ltdef': (R, 54, 55, 56),
         'gm': (M, 40, 41, 42), 'sm_pct': (M, 51, 52, 53), 'ga_g': (M, 61, 62, 63), 'rd_g': (M, 71, 72, 73), 'cfo_m': (M, 300, 301, 302), 'capex_pct': (M, 401, 402, 403)}
cases = {'up': {}, 'base': {}, 'down': {}}
for k, (ws, u, b, d) in CASED.items():
    for nm, row in (('up', u), ('base', b), ('down', d)):
        cases[nm][k] = [x or 0 for x in ser(ws, row, QC)]
out['cases'] = cases

# ---- fixed drivers (same in every case)
FIXED = {'sbc_cogs': 162, 'sbc_sm': 163, 'sbc_rd': 164, 'sbc_ga': 165, 'tax': 113, 'pf_tax': 116, 'dso': 356, 'dpo': 358, 'bb_amt': 421, 'bb_px': 422,
         'debt_new': 450, 'debt_paid': 451, 'amort': 392, 'inc_rate': 461, 'exp_rate': 456, 'dps': 436, 'oth_inc': 102, 'eso': 420}
fixed = {k: [x or 0 for x in ser(M, r, QC)] for k, r in FIXED.items()}
fixed['oth_cf'] = [sum(one(M, r, c) or 0 for r in (307, 308, 309, 314, 315, 318, 322)) for c in QC]   # acquisitions, other investing/financing, FX
fixed['life'] = {k: [x or 0 for x in ser(M, r, QC)] for k, r in (('comp', 379), ('sw', 380), ('furn', 381), ('scan', 382), ('lease', 383))}
out['fixed'] = fixed

# ---- starting point: the last reported quarter, and the four quarters before the first estimate for the y/y rules
st = lambda ws, r: one(ws, r, LAST)
L4 = HC[-4:]
out['start'] = {'rev': st(M, 18), 'st_def': st(R, 46), 'lt_def': st(R, 52), 'cash0': st(M, 249), 'corp_inv': st(M, 250), 'ar': st(M, 251), 'inv': st(M, 253) or 0,
                'ap': st(M, 268), 'ppe': st(M, 259), 'intang': st(M, 260), 'gw': st(M, 261),
                'gross': {k: st(M, r) for k, r in (('comp', 362), ('sw', 363), ('furn', 364), ('scan', 365), ('lease', 366))},
                'debt': st(M, 453) or 0, 'equity': st(M, 282), 'basic': st(M, 424), 'dil': st(M, 428), 'pf_dil': st(M, 432), 'oth_liab': st(M, 278)}
out['lag'] = {'direct': ser(R, 7, L4), 'partner': ser(R, 20, L4), 'st_def': ser(R, 46, L4), 'ga': ser(M, 59, L4), 'rd': ser(M, 69, L4)}
csum = lambda rows: sum(one(M, r, LAST) or 0 for r in rows)
out['const'] = {'oca': csum([252, 254, 255]), 'olta': csum([262, 263, 264]), 'ocl_c': csum([269, 271, 272])}

# ---- history (model columns; every one reported)
H = {'direct': (R, 7), 'partner': (R, 20), 'rev': (M, 18), 'st_def': (R, 46), 'lt_def': (R, 52), 'ccb': (M, 8), 'billings': (M, 13),
     'gp': (M, 38), 'gp_rep': (M, 35), 'cogs': (M, 33), 'sm': (M, 47), 'ga': (M, 59), 'rd': (M, 69), 'opex_ng': (M, 80), 'op': (M, 87), 'op_rep': (M, 84),
     'ebitda': (M, 94), 'sbc': (M, 161), 'da': (M, 288), 'int_inc': (M, 103), 'int_exp': (M, 104), 'pre_ng': (M, 109), 'pf_tax_amt': (M, 115), 'ni': (M, 122),
     'ni_rep': (M, 118), 'shares': (M, 128), 'eps': (M, 133), 'eps_rep': (M, 129), 'cfo': (M, 298), 'capex': (M, 399), 'fcf': (M, 330),
     'cash0': (M, 249), 'corp_inv': (M, 250), 'ar': (M, 251), 'ap': (M, 268), 'ppe': (M, 259), 'intang': (M, 260), 'gw': (M, 261), 'equity': (M, 282),
     'basic': (M, 424), 'buyback': (M, 421), 'bb_px': (M, 422), 'sh_bb': (M, 423),
     # reported only (no forecast in the model): KPIs, revenue by geography, RPO, headcount, LTM bookings mix
     'nrr': (R, 77), 'nrr_etm': (R, 78), 'cust_500k': (R, 110), 'rpo': (R, 90), 'rpo_bk': (R, 96), 'hc': (R, 116), 'rev_us': (R, 155), 'rev_intl': (R, 160),
     'bk_etm': (R, 141), 'bk_patch': (R, 142), 'bk_tc': (R, 143)}
hist = {k: ser(ws, r, HC) for k, (ws, r) in H.items()}
hist['cash'] = [(a or 0) + (b or 0) for a, b in zip(hist['cash0'], hist['corp_inv'])]
hist['cur_debt'] = [0] * len(HC); hist['lt_debt'] = [0] * len(HC)
hist['sh_eop'] = list(hist['shares'])
hist['eso'] = [None] * len(HC)
# driver values in reported quarters, so the driver rows read across history and forecast
cols4 = lambda ws, r: ser(ws, r, [gl(ci(c) - 4) for c in HC])
g = lambda a, b: a / b - 1 if a is not None and b else None
for k, (ws, r) in (('direct_g', (R, 7)), ('partner_g', (R, 20)), ('stdef_g', (R, 46)), ('ga_g', (M, 59)), ('rd_g', (M, 69))):
    hist[k] = [g(a, b) for a, b in zip(ser(ws, r, HC), cols4(ws, r))]
hist['ltdef'] = [a / b if a is not None and b else None for a, b in zip(hist['lt_def'], hist['st_def'])]
# ARR is only in the VA sheet (reported actuals); add it to history where VA has a figure
vcol = {str(V.cell(7, c).value): gl(c) for c in range(4, V.max_column + 1) if V.cell(7, c).value}
vq = lambda L: vcol.get(f'{L[0]}Q-{L[2:4]}')
vf = lambda L: vcol.get(f'FY-{L[2:4]}')
cv = lambda col, r: num(V[f'{col}{r}'].value) if col else None
hist['arr'] = [cv(vq(L), 99) for L in out['hq']]
out['hist'] = hist

# ---- consensus (Visible Alpha, as pasted in the model's VA sheet; VA row 7 holds '3Q-26' / 'FY-26')
CONS = {'direct': 11, 'partner': 14, 'rev_us': 20, 'rev_intl': 23, 'rev': 43, 'gp': 46, 'op': 49, 'rd': 52, 'sm': 55, 'ga': 58, 'ni': 61, 'eps': 68, 'shares': 71,
        'capex': 76, 'fcf': 79, 'cfo': 83, 'billings': 95, 'cust_500k': 96, 'nrr': 97, 'ccb': 98, 'arr': 99}
out['cons_q_labels'] = out['hq'] + out['q']
out['cons_q'] = {k: [cv(vq(L), r) for L in out['cons_q_labels']] for k, r in CONS.items()}
out['fy'] = [fylab(c) for c in FY]
out['cons_fy'] = {k: [cv(vf(L), r) for L in out['fy']] for k, r in CONS.items()}
for blk in (out['cons_q'], out['cons_fy']):
    blk['gm'] = [a / b if a is not None and b else None for a, b in zip(blk['gp'], blk['rev'])]
    blk['fcfps'] = [a / b if a is not None and b else None for a, b in zip(blk['fcf'], blk['shares'])]
    blk['capex'] = [abs(x) if x is not None else None for x in blk['capex']]
    blk['nrr'] = [x / 100 if x is not None and x > 3 else x for x in blk['nrr']]
    blk['partner_sh'] = [a / b if a is not None and b else None for a, b in zip(blk['partner'], blk['rev'])]

# ---- Summary sheet cases (FY23..FY27 in columns B..F) and the live model columns, for the check
scol = [gl(c) for c in range(2, 7)]
out['summary_years'] = [str(S[f'{c}53'].value) for c in scol]
out['summary'] = {m: {nm: ser(S, r, scol) for nm, r in zip(('up', 'base', 'down', 'cons'), rows)} for m, rows in (('rev', (54, 55, 56, 57)), ('eps', (60, 61, 62, 63)), ('fcfps', (66, 67, 68, 69)))}
LIVE = {'direct': (R, 7), 'partner': (R, 20), 'rev': (M, 18), 'st_def': (R, 46), 'lt_def': (R, 52), 'ccb': (M, 8), 'billings': (M, 13), 'gp': (M, 38), 'gp_rep': (M, 35),
        'sm': (M, 47), 'ga': (M, 59), 'rd': (M, 69), 'op': (M, 87), 'op_rep': (M, 84), 'ebitda': (M, 94), 'da': (M, 288), 'int_inc': (M, 103), 'ni': (M, 122), 'ni_rep': (M, 118),
        'shares': (M, 128), 'eps': (M, 133), 'eps_rep': (M, 129), 'cfo': (M, 298), 'capex': (M, 399), 'fcf': (M, 330), 'cash0': (M, 249), 'ar': (M, 251), 'ap': (M, 268),
        'ppe': (M, 259), 'intang': (M, 260), 'oth_liab': (M, 278), 'equity': (M, 282), 'sh_bb': (M, 423), 'bs_check': (M, 284)}
FYE = [c for c in FY if per[c].strip().endswith('E')]
check = {'live': {k: ser(ws, r, QC) for k, (ws, r) in LIVE.items()}, 'live_fy': {k: ser(ws, r, FYE) for k, (ws, r) in LIVE.items()},
         'fy_e': [fylab(c) for c in FYE], 'summary': out['summary'], 'summary_years': out['summary_years'], 'q': out['q'], 'switch': out['switch']}
json.dump(check, open(sys.argv[2].replace('.json', '.check.json'), 'w'), default=str)

meta = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
out['file'] = meta.get('file', out['file'])
out['meta'] = {'analyst': meta.get('analyst', 'Poojan'), 'file': out['file'], 'url': meta.get('url', ''), 'modified': meta.get('modified', ''),
               'built_at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'), 'check': meta.get('check', ''), 'notes': meta.get('notes', '')}
out['price'] = {'v': meta.get('price', num(S['B12'].value)), 'd': meta.get('price_date', ''), 'src': meta.get('price_src', 'model Summary sheet')}
out['val_default'] = meta.get('val_default') or {'base': {'m': 'pfcf', 'y': 'FY27', 'x': 22, 'bk': 'total'}, 'down': {'m': 'pfcf', 'y': 'FY27', 'x': 16, 'bk': 'total'}}
out['flags'] = meta.get('flags', [])
def rnd(o):
    if isinstance(o, float): return float('%.10g' % o)
    if isinstance(o, list): return [rnd(x) for x in o]
    if isinstance(o, dict): return {k: rnd(v) for k, v in o.items()}
    return o
json.dump(rnd(out), open(sys.argv[2], 'w'), default=str, separators=(',', ':'))
print('ok', out['hq'][0], '..', out['hq'][-1], '|', out['q'][0], '..', out['q'][-1], '|', out['fy'], '| switch', out['switch'])

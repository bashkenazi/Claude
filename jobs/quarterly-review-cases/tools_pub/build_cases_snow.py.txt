"""Build qr/cases/SNOW.json for Tech Daily from Poojan's Snowflake model (Model, Revenue, VA and Summary sheets).
Usage: python3 -I build_cases_snow.py <model.xlsx> <out.json> '<meta-json>'
  meta: analyst, file, url, modified, price, price_date, val_default (optional).
Read-only on the model. The page re-runs every case with page/snow-engine.js; run check_engine_snow.js after a rebuild.

How the model works (and what the engine copies), quarterly from the first estimate quarter:
  Product revenue = retained revenue + new-customer revenue.
    Retained = net revenue retention (NRR, by case) x product revenue in the same quarter a year earlier.
    New = net customer adds (by case) x average product revenue per new customer, which grows q/q (by case).
  Professional services grow y/y on the same quarter a year earlier (by case). Total revenue = product + PS.
  Non-GAAP gross margin, S&M % of revenue, R&D % of revenue and CFO margin are set by case; G&A grows y/y by case.
  SBC by line is held at the last reported quarter. GAAP = non-GAAP less SBC.
  Interest income = the last quarter's yield on average cash + corporate investments; interest expense on average debt.
  Tax: 26% of non-GAAP pre-tax profit, 21% of GAAP (none when pre-tax is negative).
  Shares: basic +2m a quarter from awards, less $400m a quarter of buybacks at a price rising 3% a quarter.
  Capex % of revenue by case; depreciation by PP&E class (gross / useful life); amortization = the FY figure / 4.
  Deferred revenue grows with total revenue q/q; long-term deferred = % of current (by case). Billings = revenue + change in deferred.
  AR = 100 days of revenue, AP = 15 days of GAAP cost of revenue; other liabilities absorb the rest of CFO.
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

# ---- columns: Model row 8 holds '2027 Q3' (fiscal; FY ends January). First estimate quarter = row 6 'Est.'
per = {gl(c): M.cell(8, c).value for c in range(4, M.max_column + 1)}
qcols = [c for c, v in per.items() if isinstance(v, str) and re.fullmatch(r'20\d\d Q[1-4]', v)]
est = lambda c: str(M[f'{c}6'].value or '').strip().lower().startswith('est')
first_est = next(c for c in qcols if est(c))
i0 = qcols.index(first_est)
QC = qcols[i0:i0 + 13]                                         # 13 forecast quarters
HC = [c for c in qcols[:i0] if int(per[c][:4]) >= int(per[QC[0]][:4]) - 3][-15:]   # 15 reported quarters
LAST = HC[-1]
lab = lambda c, e: f"{per[c][-1]}Q{per[c][2:4]}{'E' if e else 'A'}"
FYC = [c for c, v in per.items() if isinstance(v, str) and re.fullmatch(r'20\d\d [AE]', v.strip())]
FY = [c for c in FYC if int(per[c][:4]) >= int(per[HC[0]][:4])]
fylab = lambda c: 'FY' + per[c][2:4] + per[c].strip()[-1]
out = {'id': 'SNOW', 'file': 'SNOW model', 'unit': 'US$ m', 'q': [lab(c, 1) for c in QC], 'hq': [lab(c, 0) for c in HC], 'switch': S['D6'].value}

# ---- case drivers (sheet, upside, base, downside rows); all three are stored values or base +/- a fixed step
CASED = {'nrr': (R, 121, 122, 123), 'adds': (R, 142, 143, 144), 'avg_g': (R, 149, 150, 151), 'ps_g': (R, 77, 78, 79), 'ltdef': (R, 100, 101, 102),
         'gm': (M, 69, 70, 71), 'sm_pct': (M, 79, 80, 81), 'ga_g': (M, 87, 88, 89), 'rd_pct': (M, 98, 99, 100), 'cfo_m': (M, 384, 385, 386), 'capex_pct': (M, 494, 495, 496)}
cases = {'up': {}, 'base': {}, 'down': {}}
for k, (ws, u, b, d) in CASED.items():
    for nm, row in (('up', u), ('base', b), ('down', d)):
        cases[nm][k] = [x or 0 for x in ser(ws, row, QC)]
out['cases'] = cases

# ---- fixed drivers (same in every case)
FIXED = {'sbc_cogs': 244, 'sbc_sm': 245, 'sbc_rd': 246, 'sbc_ga': 247, 'tax': 185, 'pf_tax': 189, 'dso': 447, 'dpo': 449, 'eso': 508, 'bb_px': 510,
         'debt_new': 534, 'debt_paid': 535, 'fx': 413, 'payroll': 424, 'amort': 485, 'inc_rate': 544, 'exp_rate': 540, 'dps': 520, 'oth_inc': 174, 'ipo': 405}
fixed = {k: [x or 0 for x in ser(M, r, QC)] for k, r in FIXED.items()}
fixed['bb_amt'] = [-(x or 0) for x in ser(M, 406, QC)]       # repurchases, positive $m
fixed['life'] = {k: one(M, r, QC[0]) for k, r in (('comp', 472), ('furn', 473), ('lease', 474), ('sw', 475), ('cip', 476))}
out['fixed'] = fixed

# ---- starting point: the last reported quarter, and the four quarters before the first estimate for the y/y rules
st = lambda ws, r: one(ws, r, LAST)
L4 = HC[-4:]
out['start'] = {'rev': st(M, 21), 'cust': st(R, 138), 'avg_new': st(R, 146), 'st_def': st(R, 92), 'lt_def': st(R, 98),
                'cash0': st(M, 330), 'corp_inv': st(M, 331), 'lt_inv': st(M, 345), 'ar': st(M, 332), 'ap': st(M, 350), 'ppe': st(M, 340), 'intang': st(M, 341), 'gw': st(M, 342),
                'acc_dep': st(M, 460), 'gross': {k: st(M, r) for k, r in (('comp', 453), ('furn', 454), ('lease', 455), ('sw', 456), ('cip', 457))},
                'debt': st(M, 537), 'cur_debt': st(M, 354), 'equity': st(M, 366), 'basic': st(M, 200), 'pf_dil': st(M, 202), 'oth_liab': st(M, 362)}
out['lag'] = {'prod': ser(R, 10, L4), 'ps': ser(R, 75, L4), 'ga': ser(M, 85, L4)}
csum = lambda rows: sum(one(M, r, LAST) or 0 for r in rows)
out['const'] = {'oca': csum([333, 335, 336]), 'olta': csum([343, 344, 346]), 'ocl_c': csum([351, 352, 355]), 'oltl': csum([360])}

# ---- history (model columns; every one reported)
H = {'prod': (R, 10), 'ps': (R, 75), 'rev': (M, 21), 'nrr': (R, 120), 'nrr_q': (R, 125), 'retained': (R, 128), 'new_rev': (R, 133), 'cust': (R, 138), 'adds': (R, 140),
     'avg_new': (R, 146), 'cust_1m': (R, 174), 'rpo': (R, 155), 'crpo': (R, 159), 'st_def': (M, 353), 'lt_def': (M, 361), 'billings': (M, 16), 'g2k': (R, 190),
     'gp': (M, 67), 'gp_rep': (M, 64), 'sm': (M, 75), 'ga': (M, 85), 'rd': (M, 94), 'opex_ng': (M, 105), 'op': (M, 138), 'op_rep': (M, 134), 'sbc': (M, 243),
     'da': (M, 372), 'ebitda': (M, 171), 'int_inc': (M, 175), 'int_exp': (M, 176), 'oth_inc': (M, 174), 'pre_ng': (M, 181), 'pf_tax_amt': (M, 188), 'ni': (M, 196),
     'ni_rep': (M, 191), 'shares': (M, 202), 'eps': (M, 214), 'eps_rep': (M, 210), 'cfo': (M, 382), 'capex': (M, 492), 'fcf_raw': (M, 419), 'fcf': (M, 425),
     'cash0': (M, 330), 'corp_inv': (M, 331), 'lt_inv': (M, 345), 'ar': (M, 332), 'ap': (M, 350), 'ppe': (M, 340), 'intang': (M, 341), 'gw': (M, 342),
     'cur_debt': (M, 354), 'lt_debt': (M, 359), 'equity': (M, 366), 'basic': (M, 200),
     # reported only (no forecast in the model): revenue by region, RPO and cRPO bookings, headcount, non-GAAP product gross profit
     'rev_am': (R, 290), 'rev_emea': (R, 295), 'rev_apj': (R, 301), 'rpo_bk': (R, 164), 'crpo_bk': (R, 170), 'hc': (R, 201), 'gp_prod': (M, 267)}
hist = {k: ser(ws, r, HC) for k, (ws, r) in H.items()}
hist['cash'] = [(a or 0) + (b or 0) + (c or 0) for a, b, c in zip(hist['cash0'], hist['corp_inv'], hist['lt_inv'])]
hist['buyback'] = [-(x or 0) for x in ser(M, 406, HC)]
hist['sh_eop'] = list(hist['shares'])
for k, rows in (('oca', (333, 335, 336)), ('olta', (343, 344, 346)), ('ocl_c', (351, 352, 355)), ('oltl', (360, 362))):
    hist[k] = [sum(one(M, r, c) or 0 for r in rows) for c in HC]
# driver values in reported quarters, so the driver rows read across history and forecast
cols4 = lambda ws, r: ser(ws, r, [gl(ci(c) - 4) for c in HC])
cols1 = lambda ws, r: ser(ws, r, [gl(ci(c) - 1) for c in HC])
g = lambda a, b: a / b - 1 if a is not None and b else None
hist['avg_g'] = [g(a, b) for a, b in zip(hist['avg_new'], cols1(R, 146))]
hist['ps_g'] = [g(a, b) for a, b in zip(hist['ps'], cols4(R, 75))]
hist['ga_g'] = [g(a, b) for a, b in zip(hist['ga'], cols4(M, 85))]
hist['ltdef'] = [a / b if a is not None and b else None for a, b in zip(hist['lt_def'], hist['st_def'])]
hist['eso'] = [None] * len(HC)
out['hist'] = hist

# ---- consensus (Visible Alpha, as pasted in the model's VA sheet; VA row 7 holds '3Q-27' / 'FY-27')
vcol = {str(V.cell(7, c).value): gl(c) for c in range(4, V.max_column + 1) if V.cell(7, c).value}
vq = lambda L: vcol.get(f'{L[0]}Q-{L[2:4]}')
vf = lambda L: vcol.get(f'FY-{L[2:4]}')
CONS = {'rev': 38, 'ps': 41, 'prod': 43, 'gp': 46, 'op': 49, 'sm': 52, 'rd': 54, 'ga': 57, 'eps': 60, 'shares': 63, 'capex': 68, 'cfo': 71, 'fcf': 78,
        'billings': 23, 'nrr': 11, 'cust': 17, 'cust_1m': 20, 'rpo': 14, 'hc': 29}
out['cons_q_labels'] = out['hq'] + out['q']
cv = lambda col, r: num(V[f'{col}{r}'].value) if col else None
out['cons_q'] = {k: [cv(vq(L), r) for L in out['cons_q_labels']] for k, r in CONS.items()}
out['fy'] = [fylab(c) for c in FY]
out['cons_fy'] = {k: [cv(vf(L), r) for L in out['fy']] for k, r in CONS.items()}
for blk in (out['cons_q'], out['cons_fy']):
    blk['gm'] = [a / b if a is not None and b else None for a, b in zip(blk['gp'], blk['rev'])]
    blk['fcfps'] = [a / b if a is not None and b else None for a, b in zip(blk['fcf'], blk['shares'])]
    blk['capex'] = [abs(x) if x is not None else None for x in blk['capex']]
    blk['nrr'] = [x / 100 if x is not None and x > 3 else x for x in blk['nrr']]
# VA FY columns are sparse in this model; fill FY revenue/EPS/FCF from the Summary sheet's consensus rows (FY21..FY27) where VA is blank
sy = {f"FY{str(S.cell(39, c).value)[2:4]}": gl(c) for c in range(2, 9) if isinstance(S.cell(39, c).value, str)}
for k, r in (('rev', 43), ('eps', 49)):
    for j, L in enumerate(out['fy']):
        c = sy.get(L[:4])
        if out['cons_fy'][k][j] is None and c: out['cons_fy'][k][j] = num(S[f'{c}{r}'].value)

# ---- Summary sheet cases (FY21..FY27 in columns B..H) and the live model columns, for the check
scol = [gl(c) for c in range(2, 9)]
out['summary_years'] = [str(S[f'{c}39'].value) for c in scol]
out['summary'] = {m: {nm: ser(S, r, scol) for nm, r in zip(('up', 'base', 'down', 'cons'), rows)} for m, rows in (('rev', (40, 41, 42, 43)), ('eps', (46, 47, 48, 49)), ('fcfps', (52, 53, 54, 55)))}
LIVE = {'prod': (R, 10), 'ps': (R, 75), 'rev': (M, 21), 'cust': (R, 138), 'st_def': (M, 353), 'billings': (M, 16), 'gp': (M, 67), 'sm': (M, 75), 'ga': (M, 85), 'rd': (M, 94),
        'op': (M, 138), 'op_rep': (M, 134), 'da': (M, 372), 'int_inc': (M, 175), 'int_exp': (M, 176), 'ni': (M, 196), 'ni_rep': (M, 191), 'shares': (M, 202), 'eps': (M, 214),
        'cfo': (M, 382), 'capex': (M, 492), 'fcf': (M, 425), 'cash0': (M, 330), 'ar': (M, 332), 'ap': (M, 350), 'ppe': (M, 340), 'equity': (M, 366), 'bs_check': (M, 368)}
check = {'live': {k: ser(ws, r, QC) for k, (ws, r) in LIVE.items()}, 'live_fy': {k: ser(ws, r, [c for c in FY if per[c].strip().endswith('E')]) for k, (ws, r) in LIVE.items()},
         'fy_e': [fylab(c) for c in FY if per[c].strip().endswith('E')], 'summary': out['summary'], 'summary_years': out['summary_years'], 'q': out['q'], 'switch': out['switch']}
json.dump(check, open(sys.argv[2].replace('.json', '.check.json'), 'w'), default=str)

meta = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
out['file'] = meta.get('file', out['file'])
out['meta'] = {'analyst': meta.get('analyst', 'Poojan'), 'file': out['file'], 'url': meta.get('url', ''), 'modified': meta.get('modified', ''),
               'built_at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'), 'check': meta.get('check', ''), 'notes': meta.get('notes', '')}
out['price'] = {'v': meta.get('price'), 'd': meta.get('price_date', ''), 'src': meta.get('price_src', 'FactSet')}
out['val_default'] = meta.get('val_default') or {'base': {'m': 'evs', 'y': 'FY28', 'x': 12, 'bk': 'total'}, 'down': {'m': 'evs', 'y': 'FY28', 'x': 8, 'bk': 'total'}}
out['flags'] = meta.get('flags', [])
def rnd(o):
    if isinstance(o, float): return float('%.10g' % o)
    if isinstance(o, list): return [rnd(x) for x in o]
    if isinstance(o, dict): return {k: rnd(v) for k, v in o.items()}
    return o
json.dump(rnd(out), open(sys.argv[2], 'w'), default=str, separators=(',', ':'))
print('ok', out['hq'][0], '..', out['hq'][-1], '|', out['q'][0], '..', out['q'][-1], '|', out['fy'], '| switch', out['switch'])

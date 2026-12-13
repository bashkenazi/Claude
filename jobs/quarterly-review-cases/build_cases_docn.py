"""Build qr/cases/DOCN.json for Tech Daily from Poojan's DigitalOcean model (Model, Revenue, VA and Summary sheets).
Usage: python3 -I build_cases_docn.py <model.xlsx> <out.json> '<meta-json>'
  meta: analyst, file, url, modified, price, price_date, val_default (optional), check (text).
Read-only on the model. The page re-runs every case with page/docn-engine.js; run check_engine_docn.js after a rebuild.

How the model works (and what the engine copies), quarterly from the first estimate quarter (calendar fiscal year):
  Total revenue grows y/y on the same quarter a year earlier (by case). No segment build in the model.
  Non-GAAP gross margin and S&M % of revenue are set by case; G&A and R&D grow y/y on the same quarter a year earlier (by case).
  SBC by line is held at the last reported quarter. GAAP lines = non-GAAP + SBC.
  The model's non-GAAP EBIT = GAAP gross profit (after SBC in cost of revenue) less non-GAAP opex, so it keeps COGS SBC (~$1m a quarter) as a cost.
  Adjusted EBITDA = non-GAAP EBIT + D&A. Interest expense = 9.5% on average debt; interest income rate is 0. Tax 16% of pre-tax (none if negative).
  Shares: no award dilution or buybacks in the forecast; non-GAAP diluted shares (incl. the convertible notes) held at 123.4m.
  CFO margin and capex % of revenue by case. Adj. FCF = CFO - capex (finance-lease equipment is not in the model's capex).
  ST deferred revenue grows y/y on a year earlier (by case); LT deferred = % of ST (by case). Billings = revenue + change in deferred revenue.
  Depreciation = last quarter's gross PP&E by class / life (leasehold improvements carry no life); amortization = the FY figure / 4.
  AR = DSO/91.25 x revenue, AP = DPO/91.25 x GAAP cost of revenue; other liabilities absorb the rest of CFO.
  Customers (000s) = prior + net adds (net adds = a year earlier + 2k); ARPU grows 15% y/y. Neither feeds revenue.
The Summary sheet's case = Summary!D6 (1 upside, 2 base, 3 downside). The workbook is read as last saved."""
import openpyxl, json, sys, datetime, re
from openpyxl.utils import column_index_from_string as ci, get_column_letter as gl
p = sys.argv[1]
wb = openpyxl.load_workbook(p, data_only=True)
M, R, V = wb['Model'], wb['Revenue'], wb['VA']
S = wb.worksheets[0]                                           # 'Summary ' (trailing space)
def num(v):
    if isinstance(v, bool): return None
    if isinstance(v, (int, float)): return v
    if isinstance(v, str):
        t = v.strip().replace(',', '').rstrip('x')
        try: return float(t)
        except ValueError: return None
    return None
ser = lambda ws, row, cols: [num(ws[f'{c}{row}'].value) for c in cols]
one = lambda ws, row, c: num(ws[f'{c}{row}'].value)

# ---- columns: Model row 5 holds '2026 Q3' (calendar fiscal). First estimate quarter = row 3 'Est.'
per = {gl(c): M.cell(5, c).value for c in range(4, 70)}        # left block only (a second period block sits further right)
qcols = [c for c, v in per.items() if isinstance(v, str) and re.fullmatch(r'20\d\d Q[1-4]', v.strip())]
est = lambda c: str(M[f'{c}3'].value or '').strip().lower().startswith('est')
first_est = next(c for c in qcols if est(c))
i0 = qcols.index(first_est)
QC = qcols[i0:i0 + 13]                                         # 13 forecast quarters
HC = [c for c in qcols[:i0] if int(per[c][:4]) >= int(per[QC[0]][:4]) - 3][-15:]   # 15 reported quarters
LAST = HC[-1]
lab = lambda c, e: f"{per[c].strip()[-1]}Q{per[c][2:4]}{'E' if e else 'A'}"
FYC = [c for c, v in per.items() if isinstance(v, str) and re.fullmatch(r'20\d\d [AE]', v.strip())]
FY = [c for c in FYC if int(per[c][:4]) >= int(per[HC[0]][:4])]
fylab = lambda c: 'FY' + per[c][2:4] + per[c].strip()[-1]
out = {'id': 'DOCN', 'file': 'DOCN model', 'unit': 'US$ m', 'q': [lab(c, 1) for c in QC], 'hq': [lab(c, 0) for c in HC], 'switch': num(S['D6'].value)}

# ---- case drivers (sheet, upside, base, downside rows); up/down are base +/- a fixed step
CASED = {'rev_g': (R, 10, 11, 12), 'def_g': (R, 20, 21, 22), 'ltdef': (R, 26, 27, 28), 'gm': (M, 56, 57, 58), 'sm_pct': (M, 66, 67, 68),
         'ga_g': (M, 77, 78, 79), 'rd_g': (M, 86, 87, 88), 'cfo_m': (M, 341, 342, 343), 'capex_pct': (M, 460, 461, 462)}
cases = {'up': {}, 'base': {}, 'down': {}}
for k, (ws, u, b, d) in CASED.items():
    for nm, row in (('up', u), ('base', b), ('down', d)):
        cases[nm][k] = [x or 0 for x in ser(ws, row, QC)]
out['cases'] = cases

# ---- fixed drivers (same in every case)
FIXED = {'sbc_cogs': 170, 'sbc_sm': 171, 'sbc_rd': 172, 'sbc_ga': 173, 'sbc_rs': 174, 'tax': 130, 'dso': 411, 'dpo': 413, 'eso': 474, 'bb_px': 476,
         'debt_new': 503, 'debt_paid': 504, 'amort': 451, 'inc_rate': 516, 'exp_rate': 511, 'oth_inc': 116, 'acq': 348, 'div': 489, 'fx': 363}
fixed = {k: [x or 0 for x in ser(M, r, QC)] for k, r in FIXED.items()}
fixed['bb_amt'] = [-(x or 0) for x in ser(M, 357, QC)]       # repurchases, positive $m
fixed['adds'] = [x or 0 for x in ser(R, 44, QC)]               # net customer adds (000s)
fixed['arpu_g'] = [x or 0 for x in ser(R, 246, QC)]            # ARPU y/y
CLS = (('office', 417, 436), ('comp', 418, 437), ('furn', 419, 438), ('sw', 420, 439), ('lease', 421, 440), ('other', 422, 441))
fixed['life'] = {k: one(M, lr, QC[0]) for k, _, lr in CLS}
out['fixed'] = fixed

# ---- starting point: the last reported quarter, and the four quarters before the first estimate for the y/y rules
st = lambda ws, r: one(ws, r, LAST)
L4 = HC[-4:]
out['start'] = {'rev': st(M, 17), 'cust': st(R, 43), 'arpu': st(R, 245), 'st_def': st(M, 311), 'lt_def': st(M, 318), 'cash0': st(M, 290), 'corp_inv': st(M, 291),
                'ar': st(M, 292), 'ap': st(M, 309), 'ppe': st(M, 300), 'intang': st(M, 301), 'gw': st(M, 302),
                'gross': {k: st(M, r) or 0 for k, r, _ in CLS}, 'debt': st(M, 506), 'cur_debt': st(M, 312), 'equity': st(M, 323),
                'basic': st(M, 478), 'dil': st(M, 482), 'pf_dil': st(M, 486), 'oth_liab': st(M, 319)}
out['lag'] = {'rev': ser(M, 17, L4), 'def': ser(M, 311, L4), 'ga': ser(M, 75, L4), 'rd': ser(M, 84, L4), 'arpu': ser(R, 245, L4)}
csum = lambda rows: sum(one(M, r, LAST) or 0 for r in rows)
out['const'] = {'oca': csum([293, 294, 295, 296]), 'olta': csum([303, 305]), 'ocl_c': csum([310, 313])}

# ---- history (model columns; every one reported)
H = {'rev': (M, 17), 'billings': (M, 12), 'gp': (M, 54), 'gp_rep': (M, 51), 'cogs': (M, 49), 'sm': (M, 62), 'ga': (M, 75), 'rd': (M, 84), 'opex_ng': (M, 95),
     'op': (M, 102), 'op_rep': (M, 99), 'sbc': (M, 169), 'da': (M, 329), 'ebitda': (M, 112), 'int_exp': (M, 118), 'oth_inc': (M, 116), 'pre_ng': (M, 123),
     'pf_tax_amt': (M, 129), 'ni': (M, 138), 'ni_rep': (M, 134), 'shares': (M, 144), 'dil': (M, 143), 'basic': (M, 142), 'eps': (M, 156), 'eps_rep': (M, 152),
     'cfo': (M, 339), 'fcf': (M, 395), 'cash0': (M, 290), 'corp_inv': (M, 291), 'ar': (M, 292), 'ap': (M, 309), 'ppe': (M, 300), 'intang': (M, 301), 'gw': (M, 302),
     'st_def': (M, 311), 'lt_def': (M, 318), 'cur_debt': (M, 312), 'lt_debt': (M, 317), 'equity': (M, 323), 'oth_liab': (M, 319),
     'cust': (R, 43), 'adds': (R, 44), 'arpu': (R, 245), 'arpu_g': (R, 246),
     # reported only (no forecast in the model)
     'arr': (R, 284), 'nn_arr': (R, 286), 'arr_1m': (R, 297), 'arr_100k': (R, 303), 'ai_arr': (R, 122), 'ai_arr_pct': (R, 132), 'ndr': (R, 235),
     'rev_100k': (R, 210), 'rev_1m': (R, 220), 'rpo': (R, 225), 'crpo': (R, 229), 'hs_cust': (R, 91), 'builders': (R, 88), 'scalers': (R, 89), 'scalers_p': (R, 90),
     'sp_rev': (R, 144), 'dne': (R, 95), 'net_lev_rep': (M, 508), 'conv_dil': (M, 137)}
hist = {k: ser(ws, r, HC) for k, (ws, r) in H.items()}
hist['int_inc'] = [-(x or 0) for x in ser(M, 117, HC)]
hist['capex'] = [-(x or 0) for x in ser(M, 346, HC)]
hist['cash'] = [(a or 0) + (b or 0) for a, b in zip(hist['cash0'], hist['corp_inv'])]
hist['buyback'] = [-(x or 0) for x in ser(M, 357, HC)]
hist['sh_eop'] = list(hist['shares'])
hist['ai_arr_pct'] = [x if x is None or x < 1.5 else x / 100 for x in hist['ai_arr_pct']]
hist['ndr'] = [x if x is None or x < 3 else x / 100 for x in hist['ndr']]
for k, rows in (('oca', (293, 294, 295, 296)), ('olta', (303, 305)), ('ocl_c', (310, 313))):
    hist[k] = [sum(one(M, r, c) or 0 for r in rows) for c in HC]
# driver values in reported quarters, so the driver rows read across history and forecast
cols4 = lambda ws, r: ser(ws, r, [gl(ci(c) - 4) for c in HC])
g = lambda a, b: a / b - 1 if a is not None and b else None
hist['rev_g'] = [g(a, b) for a, b in zip(hist['rev'], cols4(M, 17))]
hist['def_g'] = [g(a, b) for a, b in zip(hist['st_def'], cols4(M, 311))]
hist['ga_g'] = [g(a, b) for a, b in zip(hist['ga'], cols4(M, 75))]
hist['rd_g'] = [g(a, b) for a, b in zip(hist['rd'], cols4(M, 84))]
hist['ltdef'] = [a / b if a is not None and b else None for a, b in zip(hist['lt_def'], hist['st_def'])]
hist['tax'] = [None] * len(HC); hist['eso'] = [None] * len(HC)
out['hist'] = hist

# ---- consensus (Visible Alpha, as pulled in the model's VA sheet; VA row 7 holds '3Q-26' / 'FY-26')
vcol = {str(V.cell(7, c).value): gl(c) for c in range(4, V.max_column + 1) if V.cell(7, c).value}
vq = lambda L: vcol.get(f'{L[0]}Q-{L[2:4]}')
vf = lambda L: vcol.get(f'FY-{L[2:4]}')
CONS = {'rev': 45, 'gp': 49, 'op': 52, 'rd': 55, 'sm': 58, 'ga': 61, 'eps': 71, 'shares': 74, 'st_def': 78, 'billings': 79, 'capex': 81, 'fcf': 84, 'cfo': 88,
        'ebitda': 100, 'ndr': 11, 'cust': 17, 'arr': 26, 'nn_arr': 29, 'arpu': 20}
out['cons_q_labels'] = out['hq'] + out['q']
cv = lambda col, r: num(V[f'{col}{r}'].value) if col else None
out['cons_q'] = {k: [cv(vq(L), r) for L in out['cons_q_labels']] for k, r in CONS.items()}
out['fy'] = [fylab(c) for c in FY]
out['cons_fy'] = {k: [cv(vf(L), r) for L in out['fy']] for k, r in CONS.items()}
for blk in (out['cons_q'], out['cons_fy']):
    blk['gm'] = [a / b if a is not None and b else None for a, b in zip(blk['gp'], blk['rev'])]
    blk['op_m'] = [a / b if a is not None and b else None for a, b in zip(blk['op'], blk['rev'])]
    blk['ebitda_m'] = [a / b if a is not None and b else None for a, b in zip(blk['ebitda'], blk['rev'])]
    blk['fcf_m'] = [a / b if a is not None and b else None for a, b in zip(blk['fcf'], blk['rev'])]
    blk['capex'] = [abs(x) if x is not None else None for x in blk['capex']]
    blk['ndr'] = [x / 100 if x is not None and x > 3 else x for x in blk['ndr']]
    blk['arr'] = [x / 1000 if x is not None and x > 50000 else x for x in blk['arr']]          # VA ARR in $000
    blk['nn_arr'] = [x / 1000 if x is not None and abs(x) > 5000 else x for x in blk['nn_arr']]

# ---- Summary sheet cases (FY23..FY27 in columns B..F) and the live model columns, for the check
scol = [gl(c) for c in range(2, 7)]
out['summary_years'] = [str(S[f'{c}37'].value) for c in scol]
out['summary'] = {m: {nm: ser(S, r, scol) for nm, r in zip(('up', 'base', 'down', 'cons'), rows)} for m, rows in (('rev', (38, 39, 40, 41)), ('eps', (44, 45, 46, 47)), ('fcfps', (50, 51, 52, 53)))}
LIVE = {'rev': (M, 17), 'billings': (M, 12), 'st_def': (M, 311), 'gp': (M, 54), 'gp_rep': (M, 51), 'sm': (M, 62), 'ga': (M, 75), 'rd': (M, 84), 'op': (M, 102), 'op_rep': (M, 99),
        'da': (M, 329), 'ebitda': (M, 112), 'int_exp': (M, 118), 'ni': (M, 138), 'ni_rep': (M, 134), 'shares': (M, 144), 'dil': (M, 143), 'eps': (M, 156), 'eps_rep': (M, 152),
        'cfo': (M, 339), 'fcf': (M, 395), 'fcfps_m': (M, 398), 'cash0': (M, 290), 'ar': (M, 292), 'ap': (M, 309), 'ppe': (M, 300), 'intang': (M, 301), 'equity': (M, 323),
        'oth_liab': (M, 319), 'bs_check': (M, 325), 'cust': (R, 43), 'arpu': (R, 245)}
FYE = [c for c in FY if per[c].strip().endswith('E')]
check = {'live': {k: ser(ws, r, QC) for k, (ws, r) in LIVE.items()}, 'live_fy': {k: ser(ws, r, FYE) for k, (ws, r) in LIVE.items()},
         'fy_e': [fylab(c) for c in FYE], 'summary': out['summary'], 'summary_years': out['summary_years'], 'q': out['q'], 'switch': out['switch']}
chk_path = sys.argv[4] if len(sys.argv) > 4 else sys.argv[2].replace('.json', '.check.json')
json.dump(check, open(chk_path, 'w'), default=str)

meta = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
out['file'] = meta.get('file', out['file'])
out['meta'] = {'analyst': meta.get('analyst', 'Poojan'), 'file': out['file'], 'url': meta.get('url', ''), 'modified': meta.get('modified', ''),
               'built_at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'), 'check': meta.get('check', ''), 'notes': meta.get('notes', '')}
out['price'] = {'v': meta.get('price'), 'd': meta.get('price_date', ''), 'src': meta.get('price_src', 'FactSet')}
out['val_default'] = meta.get('val_default') or {'base': {'m': 'pfcf', 'y': 'FY28', 'x': 20, 'bk': 'total'}, 'down': {'m': 'evs', 'y': 'FY28', 'x': 2.5, 'bk': 'total'}}
out['flags'] = meta.get('flags', [])
def rnd(o):
    if isinstance(o, float): return float('%.10g' % o)
    if isinstance(o, list): return [rnd(x) for x in o]
    if isinstance(o, dict): return {k: rnd(v) for k, v in o.items()}
    return o
json.dump(rnd(out), open(sys.argv[2], 'w'), default=str, separators=(',', ':'))
print('ok', out['hq'][0], '..', out['hq'][-1], '|', out['q'][0], '..', out['q'][-1], '|', out['fy'], '| switch', out['switch'])

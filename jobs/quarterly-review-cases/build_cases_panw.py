"""Build qr/cases/PANW.json for Tech Daily from Poojan's Palo Alto Networks model (Model, Revenue, VA Current and Summary sheets).
Usage: python3 -I build_cases_panw.py <model.xlsx> <out.json> '<meta-json>'
  meta: analyst, file, url, modified, price, price_date, val_default (optional).
Read-only on the model. The page re-runs every case with page/panw-engine.js; run check_engine_panw.js after a rebuild.

How the model works (and what the engine copies), quarterly from the first estimate quarter (fiscal year ends July; 2Q27 = Jan-2027 quarter):
  Product, subscription and support revenue each grow y/y on the same quarter a year earlier (by case). Total = the three.
  ST deferred revenue grows y/y on the same quarter a year earlier (by case). In FY27 the upside/downside rate is the case's own
    subscription and support growth weighted by the subscription share of service revenue (computed here per case). LT deferred revenue
    adds the change of the same quarter a year earlier. Billings = revenue + change in ST and LT deferred revenue.
  Non-GAAP gross margin, S&M % of revenue and CFO margin are set by case; G&A and R&D grow y/y by case.
  GAAP gross profit comes from a segment build: product GP (product GM by case), subscription GP (92%) and support GP (support GM by case),
    less SBC, payroll tax, litigation and amortization in COGS; GAAP opex = non-GAAP + SBC, amortization and other items. Those
    adjustment lines do not depend on the case (held flat or rolled by fixed steps in the model), so they are read as fixed series.
  Other (income) expense = minus the last quarter's yield (negative in this model) on average cash + ST investments; interest expense on average debt.
  Tax: 22% of non-GAAP pre-tax profit; the same rate on GAAP pre-tax (none when negative).
  Shares: period-end diluted +1m a quarter from awards, less buybacks (none in the model) at a price rising 3% a quarter. EPS on period-end shares.
  Capex % of revenue by case; depreciation by PP&E class (gross / 30-year life); amortization = the FY figure / 4.
  AR = DSO (same quarter a year earlier) on billings, AP = payable days on non-GAAP segment COGS; other liabilities absorb the rest of CFO.
The Summary sheet's case = Summary!D6 (1 upside, 2 base, 3 downside). The workbook is read as last saved."""
import openpyxl, json, sys, datetime, re
from openpyxl.utils import column_index_from_string as ci, get_column_letter as gl
p = sys.argv[1]
wb = openpyxl.load_workbook(p, data_only=True)
M, R, V = wb['Model'], wb['Revenue'], wb['VA Current']
S = wb.worksheets[0]                                           # 'Summary ' (trailing space)
def num(v):
    if isinstance(v, bool): return None
    if isinstance(v, (int, float)): return v
    if isinstance(v, str):                                     # disclosed KPIs typed as text, e.g. '~1450'
        t = v.strip().lstrip('~').replace(',', '')
        try: return float(t)
        except ValueError: return None
    return None
ser = lambda ws, row, cols: [num(ws[f'{c}{row}'].value) for c in cols]
one = lambda ws, row, c: num(ws[f'{c}{row}'].value)

# ---- columns: Model row 8 holds '2027 Q2' (fiscal; FY ends July). First estimate quarter = row 6 'Est.'
per = {gl(c): M.cell(8, c).value for c in range(4, M.max_column + 1)}
qcols = [c for c, v in per.items() if isinstance(v, str) and re.fullmatch(r'20\d\d Q[1-4]', v)]
est = lambda c: str(M[f'{c}6'].value or '').strip().lower().startswith('est')
first_est = next(c for c in qcols if est(c))
i0 = qcols.index(first_est)
QC = [c for j, c in enumerate(qcols[i0:i0 + 13]) if ci(c) == ci(first_est) + j]   # contiguous block only: 11 forecast quarters (2Q27..4Q29)
HC = [c for c in qcols[:i0] if int(per[c][:4]) >= int(per[QC[0]][:4]) - 3][-15:]   # reported quarters from FY24
LAST = HC[-1]
assert all(str(R[f'{c}5'].value).strip() == per[c].strip() for c in QC + HC), 'Revenue and Model columns differ'
lab = lambda c, e: f"{per[c][-1]}Q{per[c][2:4]}{'E' if e else 'A'}"
FYC = [c for c, v in per.items() if isinstance(v, str) and re.fullmatch(r'20\d\d [AE]', v.strip())]
FY = [c for c in FYC if int(per[c][:4]) >= int(per[HC[0]][:4])]
fylab = lambda c: 'FY' + per[c][2:4] + per[c].strip()[-1]
out = {'id': 'PANW', 'file': 'PANW model', 'unit': 'US$ m', 'q': [lab(c, 1) for c in QC], 'hq': [lab(c, 0) for c in HC], 'switch': S['D6'].value}
c4 = lambda c: gl(ci(c) - 4)

# ---- case drivers (sheet, upside, base, downside rows); up/down are base +/- a fixed step, except ST deferred revenue in FY27 (below)
CASED = {'prod_g': (R, 9, 10, 11), 'subs_g': (R, 27, 28, 29), 'sup_g': (R, 42, 43, 44), 'def_g': (R, 175, 176, 177),
         'gm': (M, 150, 151, 152), 'prod_gm': (M, 354, 355, 356), 'sup_gm': (M, 366, 367, 368), 'sm_pct': (M, 168, 169, 170),
         'ga_g': (M, 175, 176, 177), 'rd_g': (M, 184, 185, 186), 'cfo_m': (M, 538, 539, 540), 'capex_pct': (M, 656, 657, 658)}
cases = {'up': {}, 'base': {}, 'down': {}}
for k, (ws, u, b, d) in CASED.items():
    for nm, row in (('up', u), ('base', b), ('down', d)):
        cases[nm][k] = [x or 0 for x in ser(ws, row, QC)]
# Revenue!175/177 in FY27 = the upside (downside) subscription and support growth, weighted by the running case's subscription share of
# service revenue (Revenue!33). The cached cells hold the saved case's share, so recompute each case's own share where the cell has that formula.
RF = openpyxl.load_workbook(p, data_only=False)['Revenue']
wt = {c: '*' in str(RF[f'{c}175'].value) for c in QC}
for nm, (rs, rp) in (('up', (27, 42)), ('down', (29, 44))):
    sub = ser(R, 25, HC[-4:]); sup = ser(R, 40, HC[-4:])
    for i, c in enumerate(QC):
        s1 = sub[-4] * (1 + cases[nm]['subs_g'][i]); s2 = sup[-4] * (1 + cases[nm]['sup_g'][i]); sub.append(s1); sup.append(s2)
        if wt[c]:
            sh = s1 / (s1 + s2)
            cases[nm]['def_g'][i] = one(R, rs, c) * sh + one(R, rp, c) * (1 - sh)
out['cases'] = cases
out['def_weighted'] = [lab(c, 1) for c in QC if wt[c]]

# ---- fixed drivers and case-independent series (same in every case)
FIXED = {'pf_tax': 268, 'eso': 678, 'bb_px': 681, 'debt_new': 702, 'debt_paid': 703, 'fx': 563, 'amort': 647, 'inc_rate': 712, 'exp_rate': 708,
         'dso': 616, 'dpo': 617, 'subs_gm': 359, 'dps': 689}
fixed = {k: [x or 0 for x in ser(M, r, QC)] for k, r in FIXED.items()}
fixed['bb_amt'] = [x or 0 for x in ser(M, 679, QC)]           # repurchases, positive $m (none in the model)
rsum = lambda rows: [sum(one(M, r, c) or 0 for r in rows) for c in QC]
fixed['adj_prod'] = rsum([348, 349, 350, 351])                 # GAAP product COGS items: SBC, payroll tax, amortization, litigation
fixed['adj_svc'] = rsum([371, 372, 373, 374])                  # service COGS items: SBC, payroll tax, acquisition, amortization
fixed['adj_rd'] = rsum([389, 390, 391, 392]); fixed['adj_sm'] = rsum([396, 397, 398, 399]); fixed['adj_ga'] = rsum([403, 404, 405, 406, 407, 408])
fixed['sbc'] = [x or 0 for x in ser(M, 454, QC)]
fixed['life'] = {k: one(M, r, QC[0]) for k, r in (('off', 636), ('comp', 637), ('furn', 638), ('sw', 639))}
out['fixed'] = fixed

# ---- starting point: the last reported quarter, and the four quarters before the first estimate for the y/y rules
st = lambda ws, r: one(ws, r, LAST)
L4 = HC[-4:]
out['start'] = {'st_def': st(M, 497), 'lt_def': st(M, 505), 'cash0': st(M, 471), 'st_inv': st(M, 472), 'lt_inv': st(M, 486), 'ar': st(M, 473), 'ap': st(M, 495),
                'ppe': st(M, 483), 'intang': st(M, 484), 'gw': st(M, 485), 'gross': {k: st(M, r) for k, r in (('off', 621), ('comp', 622), ('furn', 623), ('sw', 624))},
                'debt': st(M, 705), 'cur_debt': st(M, 498), 'equity': st(M, 515), 'sh': st(M, 685), 'oth_liab': st(M, 510)}
out['lag'] = {'prod': ser(R, 7, L4), 'subs': ser(R, 25, L4), 'sup': ser(R, 40, L4), 'st_def': ser(R, 173, L4), 'lt_chg': ser(R, 181, L4),
              'ga': ser(M, 173, L4), 'rd': ser(M, 182, L4)}
csum = lambda rows: sum(one(M, r, LAST) or 0 for r in rows)
out['const'] = {'oca': csum([474, 475, 476]), 'olta': csum([487, 488, 489, 490, 491]), 'ocl_c': csum([496, 499, 500]), 'oltl': csum([506, 507, 508, 509, 511])}

# ---- history (model columns; every one reported)
H = {'prod': (R, 7), 'subs': (R, 25), 'sup': (R, 40), 'rev': (M, 48), 'st_def': (M, 497), 'lt_def': (M, 505), 'st_bill': (M, 11), 'billings': (M, 16),
     'gp': (M, 148), 'gp_rep': (M, 138), 'gp_prod': (M, 142), 'gp_svc': (M, 145), 'sm': (M, 163), 'ga': (M, 173), 'rd': (M, 182), 'opex_ng': (M, 193),
     'op': (M, 208), 'op_rep': (M, 205), 'sbc': (M, 454), 'da': (M, 521), 'ebitda': (M, 251), 'oth_exp': (M, 254), 'int_exp': (M, 256), 'pre_ng': (M, 261),
     'pf_tax_amt': (M, 267), 'ni': (M, 274), 'ni_rep': (M, 270), 'shares': (M, 282), 'eps': (M, 292), 'eps_rep': (M, 283), 'cfo': (M, 536), 'fcf_raw': (M, 569), 'fcf': (M, 583),
     'cash0': (M, 471), 'st_inv': (M, 472), 'lt_inv': (M, 486), 'ar': (M, 473), 'ap': (M, 495), 'ppe': (M, 483), 'intang': (M, 484), 'gw': (M, 485),
     'cur_debt': (M, 498), 'lt_debt': (M, 504), 'equity': (M, 515), 'sh_eop': (M, 685), 'eso': (M, 678), 'bb_px': (M, 681),
     # reported only (no forecast in the model): NGS ARR, RPO, cRPO and bookings, revenue by platform, platformizations
     'ngs_arr': (R, 253), 'ngs_nn': (R, 256), 'rpo': (R, 287), 'crpo': (R, 302), 'rpo_bk': (R, 311), 'crpo_bk': (R, 314),
     'pl_net': (R, 319), 'pl_cortex': (R, 326), 'pl_idira': (R, 335), 'pl_other': (R, 343), 'plat': (R, 567)}
hist = {k: ser(ws, r, HC) for k, (ws, r) in H.items()}
for k in ('rpo', 'crpo', 'rpo_bk', 'crpo_bk'): hist[k] = [x * 1000 if x is not None else None for x in hist[k]]   # $bn in the sheet
hist['capex'] = [-(x or 0) for x in ser(M, 544, HC)]
hist['buyback'] = [-(x or 0) for x in ser(M, 557, HC)]
hist['cash'] = [(a or 0) + (b or 0) + (c or 0) for a, b, c in zip(hist['cash0'], hist['st_inv'], hist['lt_inv'])]
for k, rows in (('oca', (474, 475, 476)), ('olta', (487, 488, 489, 490, 491)), ('ocl_c', (496, 499, 500)), ('oltl', (506, 507, 508, 509, 510, 511))):
    hist[k] = [sum(one(M, r, c) or 0 for r in rows) for c in HC]
# driver values in reported quarters, so the driver rows read across history and forecast
cols4 = lambda ws, r: ser(ws, r, [c4(c) for c in HC])
g = lambda a, b: a / b - 1 if a is not None and b else None
for k, (ws, r) in (('prod_g', (R, 7)), ('subs_g', (R, 25)), ('sup_g', (R, 40)), ('def_g', (R, 173)), ('ga_g', (M, 173)), ('rd_g', (M, 182))):
    hist[k] = [g(a, b) for a, b in zip(ser(ws, r, HC), cols4(ws, r))]
dvl = lambda a, b: [x / y if x is not None and y else None for x, y in zip(a, b)]
hist['prod_gm'] = dvl(hist['gp_prod'], hist['prod'])
hist['sup_gm'] = ser(M, 365, HC); hist['subs_gm'] = ser(M, 359, HC)
hist['dso'] = ser(M, 616, HC); hist['dpo'] = ser(M, 617, HC)
out['hist'] = hist

# ---- consensus (Visible Alpha, as pasted in the model's 'VA Current' sheet; row 7 holds '2Q-27' / 'FY-27')
vcol = {}
for c in range(4, V.max_column + 1):
    L = V.cell(7, c).value
    if L and str(L) not in vcol: vcol[str(L)] = gl(c)
vq = lambda L: vcol.get(f'{L[0]}Q-{L[2:4]}')
vf = lambda L: vcol.get(f'FY-{L[2:4]}')
CONS = {'rev': 30, 'prod': 10, 'sup': 13, 'subs': 16, 'st_bill': 24, 'billings': 27, 'gp': 33, 'op': 36, 'eps': 39, 'shares': 42, 'cfo': 46, 'fcf': 49,
        'fcfps': 51, 'st_def': 53, 'lt_def': 54}
out['cons_q_labels'] = out['hq'] + out['q']
cv = lambda col, r: num(V[f'{col}{r}'].value) if col else None
out['cons_q'] = {k: [cv(vq(L), r) for L in out['cons_q_labels']] for k, r in CONS.items()}
out['fy'] = [fylab(c) for c in FY]
out['cons_fy'] = {k: [cv(vf(L), r) for L in out['fy']] for k, r in CONS.items()}
for blk in (out['cons_q'], out['cons_fy']):
    blk['gm'] = [a / b if a is not None and b else None for a, b in zip(blk['gp'], blk['rev'])]
    blk['op_m'] = [a / b if a is not None and b else None for a, b in zip(blk['op'], blk['rev'])]
    blk['cfo_m'] = [a / b if a is not None and b else None for a, b in zip(blk['cfo'], blk['rev'])]

# ---- Summary sheet cases (FY23..FY27 in columns B..F) and the live model columns, for the check
scol = [gl(c) for c in range(2, 7)]
out['summary_years'] = [str(S[f'{c}26'].value) for c in scol]
out['summary'] = {m: {nm: ser(S, r, scol) for nm, r in zip(('up', 'base', 'down', 'cons'), rows)} for m, rows in (('rev', (27, 28, 29, 30)), ('eps', (33, 34, 35, 36)), ('fcfps', (39, 40, 41)))}
LIVE = {'prod': (R, 7), 'subs': (R, 25), 'sup': (R, 40), 'rev': (M, 48), 'st_def': (M, 497), 'lt_def': (M, 505), 'billings': (M, 16), 'st_bill': (M, 11),
        'gp': (M, 148), 'gp_rep': (M, 138), 'sm': (M, 163), 'ga': (M, 173), 'rd': (M, 182), 'op': (M, 208), 'op_rep': (M, 205), 'da': (M, 521), 'ebitda': (M, 251),
        'oth_exp': (M, 254), 'int_exp': (M, 256), 'ni': (M, 274), 'ni_rep': (M, 270), 'shares': (M, 282), 'eps': (M, 292), 'eps_rep': (M, 283), 'cfo': (M, 536),
        'fcf': (M, 583), 'cash0': (M, 471), 'ar': (M, 473), 'ap': (M, 495), 'ppe': (M, 483), 'intang': (M, 484), 'equity': (M, 515), 'oth_liab': (M, 510), 'bs_check': (M, 517)}
FYE = [c for c in FY if per[c].strip().endswith('E')]
check = {'live': {k: ser(ws, r, QC) for k, (ws, r) in LIVE.items()}, 'live_fy': {k: ser(ws, r, FYE) for k, (ws, r) in LIVE.items()},
         'fy_e': [fylab(c) for c in FYE], 'summary': out['summary'], 'summary_years': out['summary_years'], 'q': out['q'], 'switch': out['switch']}
check['live']['capex'] = [-(x or 0) for x in ser(M, 544, QC)]; check['live_fy']['capex'] = [-(x or 0) for x in ser(M, 544, FYE)]
json.dump(check, open(sys.argv[2].replace('.json', '.check.json'), 'w'), default=str)

meta = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
out['file'] = meta.get('file', out['file'])
out['meta'] = {'analyst': meta.get('analyst', 'Poojan'), 'file': out['file'], 'url': meta.get('url', ''), 'modified': meta.get('modified', ''),
               'built_at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'), 'check': meta.get('check', ''), 'notes': meta.get('notes', '')}
out['price'] = {'v': meta.get('price', num(S['B12'].value)), 'd': meta.get('price_date', ''), 'src': meta.get('price_src', 'FactSet')}
out['val_default'] = meta.get('val_default') or {'base': {'m': 'pfcf', 'y': 'FY28', 'x': 55, 'bk': 'total'}, 'down': {'m': 'pfcf', 'y': 'FY28', 'x': 40, 'bk': 'total'}}
out['flags'] = meta.get('flags', [])
def rnd(o):
    if isinstance(o, float): return float('%.10g' % o)
    if isinstance(o, list): return [rnd(x) for x in o]
    if isinstance(o, dict): return {k: rnd(v) for k, v in o.items()}
    return o
json.dump(rnd(out), open(sys.argv[2], 'w'), default=str, separators=(',', ':'))
print('ok', out['hq'][0], '..', out['hq'][-1], '|', out['q'][0], '..', out['q'][-1], '|', out['fy'], '| switch', out['switch'], '| def weighted', out['def_weighted'])

"""Build qr/cases/AMD.json for Tech Daily from Poojan's AMD model (Rev, Model and Summary sheets).
Usage: python3 -I build_cases_amd.py <model.xlsx> <out.json> '<meta-json>' <factset.json> <reported.json>
  meta: analyst, file, url, modified, price, price_date.  factset.json: {per:[...], T:{FF_x:{q:v}}} (quarterly AMD-US).
  reported.json: the latest reported quarter's figures the model has not rolled in yet (non-GAAP lines from the analyst's QR sheet).
Read-only on the model. The page recalculates every case with page/amd-engine.js; run check_engine_amd.js after a rebuild.

How the model works (and what the engine copies):
  Revenue: five lines grown q/q by case (MI GPU, server CPU = data center ex GPU, Client, Gaming, Embedded).
  Gross margin: each line's GM (same in every case) x its revenue gives the mix margin; the downside takes 1pt off it.
  Opex: SG&A and R&D grow y/y by case (downside +1pt). SBC = % of SG&A + R&D. Adj. op. profit = PF GP - non-GAAP opex.
  Adj. net income = adj. op. profit - interest income - interest expense - 13% tax (the model subtracts interest income; kept as is).
  CFO margin = adj. op. margin less a gap that repeats the same quarter a year earlier (downside: gap widens 1pt a year).
  Capex = % of revenue by case. Shares +10m a quarter, no buybacks. Balance sheet rolls from the model's own 3Q26 column.
The model has 3Q26 revenue and gross profit as reported but opex, cash flow and balance sheet still estimated (the analyst has not
rolled it). The engine therefore re-runs 3Q26 as the model does ("stub" quarter) to get the starting point for 4Q26, while the page
shows 3Q26 as reported."""
import openpyxl, json, sys, datetime
from openpyxl.utils import column_index_from_string as ci, get_column_letter as gl
p = sys.argv[1]
wb = openpyxl.load_workbook(p, data_only=True)
R, M, S = wb['Rev'], wb['Model'], wb['Summary']
STUB = 'CF'                                         # 3Q26: revenue/GP reported, rest estimated
QC = [gl(ci('CG') + i) for i in range(13)]          # 4Q26..4Q29
HC = [gl(ci('BU') + i) for i in range(12)]          # 4Q23..3Q26
LAG = ['CB', 'CC', 'CD', 'CE']                      # 3Q25..2Q26, the four quarters before the stub
FY = ['DM', 'DN', 'DO', 'DP', 'DQ', 'DR']           # FY24..FY29
num = lambda v: v if isinstance(v, (int, float)) else None
ser = lambda ws, row, cols: [num(ws[f'{c}{row}'].value) for c in cols]
one = lambda ws, row, c: num(ws[f'{c}{row}'].value)
lab = lambda c: M[f'{c}10'].value
sw = S['W5'].value
out = {'id': 'AMD', 'file': 'AMD v85.xlsx', 'unit': 'US$ m', 'q': [lab(c) for c in QC], 'hq': [lab(c) for c in HC], 'stub_q': lab(STUB), 'switch': sw}

# ---- case drivers: (sheet, up, base, down) rows; values for 4Q26..4Q29 and the stub quarter
CASED = {'gpu_g': (R, 34, 35, 36), 'srv_g': (R, 69, 70, 71), 'client_g': (R, 84, 85, 86), 'gaming_g': (R, 120, 121, 122), 'emb_g': (R, 158, 159, 160),
         'sga_g': (M, 472, 473, 474), 'rd_g': (M, 480, 481, 482), 'capex_pct': (M, 551, 552, 553)}
cases = {'up': {}, 'base': {}, 'down': {}}
for k, (ws, u, b, d) in CASED.items():
    for nm, row in (('up', u), ('base', b), ('down', d)):
        cases[nm][k] = ser(ws, row, QC)
        cases[nm].setdefault('_stub', {})[k] = one(ws, row, STUB)
# gross-margin adjustment to the division mix: 0 up and base, -1pt down (Model rows 466-468)
for nm, adj in (('up', 0.0), ('base', 0.0), ('down', -0.01)):
    cases[nm]['gm_adj'] = [adj] * len(QC)
# CFO gap = adj. op. margin less CFO margin. Model: gap_t = gap_{t-4} (up, base) or gap_{t-4} + 1pt (down), from the reported gaps 3Q25..2Q26
gap0 = ser(M, 413, LAG)
for nm, step in (('up', 0.0), ('base', 0.0), ('down', 0.01)):
    g = list(gap0); path = []
    for i in range(1 + len(QC)):                  # stub first, then 4Q26..
        g.append(g[-4] + step); path.append(g[-1])
    cases[nm]['_stub']['cfo_gap'] = path[0]; cases[nm]['cfo_gap'] = path[1:]
out['cases'] = cases

# ---- fixed drivers (same in every case; editable in my cases)
FIXED = {'gpu_gm': (R, 216), 'cpu_gm': (R, 222), 'client_gm': (R, 228), 'gaming_gm': (R, 234), 'emb_gm': (R, 240),
         'sbc_pct': (M, 458), 'pf_tax': (M, 230), 'tax': (M, 218), 'dil': (M, 580), 'bb_pct': (M, 572), 'price': (M, 584), 'dps': (M, 588),
         'da_rate': (M, 368), 'cash_rate': (M, 647), 'int_exp': (M, 206), 'amort_opex': (M, 143), 'amort_adj': (M, 288), 'legal': (M, 287),
         'sbc_cogs': (M, 278), 'acq': (M, 279), 'amort_cogs': (M, 280)}
fixed = {k: ser(ws, r, QC) for k, (ws, r) in FIXED.items()}
fixed['_stub'] = {k: one(ws, r, STUB) for k, (ws, r) in FIXED.items()}
for k in ('dps', 'bb_pct', 'legal', 'acq'):
    fixed[k] = [x or 0 for x in fixed[k]]; fixed['_stub'][k] = fixed['_stub'][k] or 0
out['fixed'] = fixed

# ---- starting point: the model's 2Q26 column (CE) for stocks, and the four lagged quarters for the y/y and days rules
st = lambda ws, r: one(ws, r, 'CE')
out['start'] = {'gpu': st(R, 31), 'srv': st(R, 66), 'client': st(R, 81), 'gaming': st(R, 117), 'emb': st(R, 155),
                'cash': st(M, 325), 'ar': st(M, 326), 'inv': st(M, 327), 'ap': st(M, 347), 'ocl': st(M, 353), 'ppe': st(M, 336), 'equity': st(M, 363), 'shares': st(M, 586) or st(M, 249)}
out['lag'] = {'sga': ser(M, 470, LAG), 'rd': ser(M, 478, LAG), 'dso': ser(M, 502, LAG), 'dio': ser(M, 503, LAG), 'dpo': ser(M, 504, LAG)}
# balance-sheet lines the model holds flat
csum = lambda rows: sum(one(M, r, 'CE') or 0 for r in rows)
out['const'] = {'oca': csum([328, 329, 330, 331, 332]), 'intang': st(M, 340), 'gw': st(M, 341), 'olta': csum([337, 338, 339, 342]),
                'cur_debt': st(M, 346), 'ocl_c': csum([348, 349, 350, 351, 352]), 'lt_debt': st(M, 357), 'oltl': csum([358, 359, 360])}
# the stub quarter's reported revenue and gross profit (pinned in the model)
out['stub'] = {'dc': one(R, 9, STUB), 'client': one(R, 81, STUB), 'gaming': one(R, 117, STUB), 'emb': one(R, 155, STUB), 'gp': one(M, 92, STUB)}

# ---- history 4Q23..3Q26 (model columns; 3Q26 replaced with reported below)
H = {'gpu': (R, 31), 'srv': (R, 66), 'dc': (R, 9), 'client': (R, 81), 'gaming': (R, 117), 'emb': (R, 155), 'rev': (M, 19),
     'gpu_gm': (R, 216), 'cpu_gm': (R, 222), 'client_gm': (R, 228), 'gaming_gm': (R, 234), 'emb_gm': (R, 240), 'gm_mix': (R, 246),
     'gp': (M, 92), 'gp_rep': (M, 84), 'sga': (M, 133), 'rd': (M, 138), 'sbc': (M, 382), 'opex_ng': (M, 151), 'op': (M, 168), 'op_rep': (M, 163),
     'da': (M, 381), 'ebitda': (M, 199), 'int_exp': (M, 206), 'ebt': (M, 209), 'tax_amt': (M, 217), 'ni_rep': (M, 240), 'ni': (M, 243), 'shares': (M, 249), 'eps': (M, 260),
     'cfo': (M, 405), 'capex': (M, 549), 'fcf': (M, 450), 'fcfps': (M, 320), 'cash': (M, 325), 'ar': (M, 326), 'inv': (M, 327), 'ppe': (M, 336), 'intang': (M, 340), 'gw': (M, 341),
     'cur_debt': (M, 346), 'ap': (M, 347), 'ocl': (M, 353), 'lt_debt': (M, 357), 'equity': (M, 363)}
hist = {k: ser(ws, r, HC) for k, (ws, r) in H.items()}
hist['oca'] = [sum(one(M, r, c) or 0 for r in (328, 329, 330, 331, 332)) for c in HC]
hist['olta'] = [sum(one(M, r, c) or 0 for r in (337, 338, 339, 342)) for c in HC]
hist['ocl_c'] = [sum(one(M, r, c) or 0 for r in (348, 349, 350, 351, 352)) for c in HC]
hist['oltl'] = [sum(one(M, r, c) or 0 for r in (358, 359, 360)) for c in HC]
hist['buyback'] = [-(x or 0) for x in ser(M, 436, HC)]
hist['div'] = ser(M, 437, HC)
hist['sh_eop'] = list(hist['shares'])
model_stub = {k: v[-1] for k, v in hist.items()}            # the model's own (unrolled) 3Q26, kept for the gap note
# reported 3Q26: FactSet for the statements, the analyst's QR sheet for non-GAAP lines
fs = json.load(open(sys.argv[4])); rep = json.load(open(sys.argv[5]))
T, q3 = fs['T'], out['hq'][-1][:4]
f = lambda k: T.get(k, {}).get(q3)
j = len(HC) - 1
def put(k, v):
    if v is not None: hist[k][j] = v
put('rev', f('FF_SALES')); put('cash', f('FF_CASH_ST')); put('equity', f('FF_SHLDRS_EQ')); put('ppe', f('FF_PPE_NET')); put('inv', f('FF_INVEN'))
put('ap', f('FF_PAY_ACCT')); put('shares', f('FF_COM_SHS_OUT_EPS_DIL')); put('sh_eop', f('FF_COM_SHS_OUT_EPS_DIL')); put('gw', f('FF_GW')); put('intang', f('FF_INTANG_OTH'))
put('rd', f('FF_RD_EXP')); put('sga', (f('FF_SGA') or 0) - (f('FF_RD_EXP') or 0) if f('FF_SGA') else None)
put('cfo', f('FF_OPER_CF')); put('capex', f('FF_CAPEX_FIX')); put('buyback', f('FF_STK_PURCH_CF'))
hist['cur_debt'][j] = 0; put('lt_debt', f('FF_DEBT'))
for k, v in rep.items():
    if k in hist: hist[k][j] = v
for k in ('ar', 'oca', 'olta', 'ocl', 'ocl_c', 'oltl', 'gp_rep', 'op_rep', 'ebt', 'tax_amt', 'ebitda'):   # not reported in the sources above
    if k not in rep: hist[k][j] = None
if hist['cfo'][j] is not None and hist['capex'][j] is not None: hist['fcf'][j] = hist['cfo'][j] - hist['capex'][j]
if hist['fcf'][j] is not None: hist['fcfps'][j] = hist['fcf'][j] / hist['shares'][j]
if rep.get('eps') is not None and 'ni' not in rep: hist['ni'][j] = rep['eps'] * hist['shares'][j]
hist['div'][j] = 0
out['hist'] = hist
out['model_stub'] = model_stub
out['hq'] = [h[:-1] + 'A' if h.endswith('E') else h for h in out['hq']]

# ---- consensus (Visible Alpha, as pasted in the model)
CONS = {'rev': (M, 21), 'gm': (M, 96), 'op_m': (M, 170), 'eps': (M, 262), 'fcfps': (M, 321), 'fcf': (M, 454),
        'dc': (R, 19), 'gpu': (R, 38), 'srv': (R, 75), 'client': (R, 90), 'gaming': (R, 126), 'emb': (R, 164)}
out['cons_q_labels'] = out['hq'] + out['q']
out['cons_q'] = {k: ser(ws, r, HC + QC) for k, (ws, r) in CONS.items()}
out['fy'] = [lab(c) for c in FY]
out['cons_fy'] = {k: ser(ws, r, FY) for k, (ws, r) in CONS.items()}
cq = out['cons_q']; cq['op'] = [a * b if a is not None and b is not None else None for a, b in zip(cq['op_m'], cq['rev'])]
cf = out['cons_fy']; cf['op'] = [a * b if a is not None and b is not None else None for a, b in zip(cf['op_m'], cf['rev'])]

# ---- Summary sheet (up, base, down, consensus) for the check; columns M..R = FY24..FY29
cols = ['M', 'N', 'O', 'P', 'Q', 'R']
out['summary'] = {m: {c: ser(S, r, cols) for c, r in zip(('up', 'base', 'down', 'cons'), rows) if r} for m, rows in
                  (('rev', (8, 9, 10, 11)), ('eps', (14, 15, 16, 17)), ('fcfps', (20, 21, 22, None)))}
out['summary_years'] = [S[f'{c}6'].value for c in cols]
LIVE = {'rev': (M, 19), 'gp': (M, 92), 'sga': (M, 133), 'rd': (M, 138), 'op': (M, 168), 'ni': (M, 243), 'ni_rep': (M, 240), 'shares': (M, 249), 'eps': (M, 260),
        'cfo': (M, 405), 'capex': (M, 549), 'fcf': (M, 450), 'cash': (M, 325), 'equity': (M, 363), 'ppe': (M, 336), 'ocl': (M, 353), 'ar': (M, 326), 'inv': (M, 327), 'ap': (M, 347),
        'gpu': (R, 31), 'srv': (R, 66), 'da': (M, 381), 'tax_amt': (M, 217), 'check': (M, 365)}
check = {'live': {k: ser(ws, r, [STUB] + QC) for k, (ws, r) in LIVE.items()}, 'live_fy': {k: ser(ws, r, FY) for k, (ws, r) in LIVE.items()},
         'summary': out['summary'], 'q': [lab(STUB)] + out['q'], 'switch': sw}
json.dump(check, open(sys.argv[2].replace('.json', '.check.json'), 'w'), default=str)

meta = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
out['meta'] = {'analyst': meta.get('analyst', 'Poojan'), 'file': meta.get('file', out['file']), 'url': meta.get('url', ''), 'modified': meta.get('modified', ''),
               'built_at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'), 'check': meta.get('check', ''), 'notes': meta.get('notes', '')}
out['price'] = {'v': meta.get('price'), 'd': meta.get('price_date', ''), 'src': meta.get('price_src', 'model')}
out['val_default'] = meta.get('val_default') or {'base': {'m': 'pe', 'y': 'FY28', 'x': 25, 'bk': 'total'}, 'down': {'m': 'pe', 'y': 'FY28', 'x': 18, 'bk': 'total'}}
out['flags'] = meta.get('flags', [])
out['ext'] = {'src': 'FactSet (AMD-US) and the analyst\'s Quarterly Review sheet'}
def rnd(o):
    if isinstance(o, float): return float('%.10g' % o)
    if isinstance(o, list): return [rnd(x) for x in o]
    if isinstance(o, dict): return {k: rnd(v) for k, v in o.items()}
    return o
json.dump(rnd(out), open(sys.argv[2], 'w'), default=str, separators=(',', ':'))
print('ok', out['stub_q'], out['q'][0], '..', out['q'][-1], out['hq'][0], '..', out['hq'][-1], out['fy'], 'switch', sw)

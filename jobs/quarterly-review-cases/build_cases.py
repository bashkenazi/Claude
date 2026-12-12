"""Build qr/cases/000660_KS.json for Tech Daily from Poojan's SK Hynix model (Rev, Model and Summary sheets).
Usage: python3 -I build_cases.py <model.xlsx> <out.json> '<meta-json>'   meta: analyst, file, url, modified, price, price_date
Read-only on the model. The page recalculates every case with page/hynix-engine.js; run check_engine.js after a rebuild."""
import openpyxl, json, sys, datetime
from openpyxl.utils import column_index_from_string as ci, get_column_letter as gl
p = sys.argv[1]
wb = openpyxl.load_workbook(p, data_only=True)
R, M, S = wb['Rev'], wb['Model'], wb['Summary']
Q0 = ci('CG')  # 4Q26
QC = [gl(Q0 + i) for i in range(13)]          # 4Q26..4Q29
HC = [gl(ci('BW') + i) for i in range(11)]    # 4Q23..2Q26? we take 4Q23..3Q26 history
HC = [gl(ci('BU') + i) for i in range(12)]    # BU=4Q23 .. CF=3Q26
lab = lambda ws, c: [ws[f'{c}7'].value if ws is M else None]
def ser(ws, row, cols): return [ws[f'{c}{row}'].value for c in cols]
def qlabel(c): return M[f'{c}7'].value
out = {'id': '000660_KS', 'file': 'SK HYNIX v107.xlsx', 'unit': 'KRW bn', 'q': [qlabel(c) for c in QC], 'hq': [qlabel(c) for c in HC]}
# case driver rows: name -> (sheet, chosen row, up,base,down rows)
CASED = {'hbm_px_g': (R, 95, 96, 97, 98), 'ddr_bits_g': (R, 111, 112, 113, 114), 'ddr_px_g': (R, 121, 122, 123, 124),
         'hbm_margin': (R, 145, 146, 147, 148), 'nand_bits_g': (R, 179, 180, 181, 182), 'nand_px_g': (R, 203, 204, 205, 206),
         'sga_g': (M, 43, 44, 45, 46), 'cfo_margin': (M, 211, 212, 213, 214), 'capex_pct': (M, 368, 369, 370, 371)}
FIXED = {'hbm_bits_g': (R, 87), 'ddr_cost_g': (R, 157), 'nand_cost_g': (R, 216), 'other_rev_yy': (R, 227), 'fx': (R, 34),
         'tax': (M, 85), 'bb_pct': (M, 409), 'cash_rate': (M, 491), 'int_exp': (M, 78), 'price_g': None}
cases = {'up': {}, 'base': {}, 'down': {}}
for k, (ws, ch, u, b, d) in CASED.items():
    for nm, row in (('up', u), ('base', b), ('down', d)):
        cases[nm][k] = ser(ws, row, QC)
    out.setdefault('chosen', {})[k] = ser(ws, ch, QC)
fixed = {}
for k, v in FIXED.items():
    if v: fixed[k] = ser(v[0], v[1], QC)
fixed['price'] = ser(M, 421, QC)
fixed['dps'] = ser(M, 425, QC)
fixed['other_op'] = ser(R, 231, QC)
fixed['dso'] = ser(M, 305, QC); fixed['inv_days'] = ser(M, 306, QC); fixed['ap_days'] = ser(M, 307, QC)
fixed['amort'] = ser(M, 364, QC)
fixed['life'] = {k: ser(M, r, QC) for k, r in (('bld', 348), ('str', 349), ('mach', 350), ('veh', 351), ('oth', 352))}
out['cases'] = cases; out['fixed'] = fixed
# history + start values (3Q26 = CF) and 4-quarter lags
H = {'hbm_bits': (R, 84), 'hbm_px': (R, 93), 'ddr_bits': (R, 108), 'ddr_px': (R, 119), 'nand_bits': (R, 177), 'nand_px': (R, 201),
     'hbm_rev': (R, 73), 'ddr_rev': (R, 103), 'dram_rev': (R, 37), 'nand_rev': (R, 167), 'other_rev': (R, 226), 'rev': (M, 24),
     'ddr_cpb': (R, 156), 'nand_cpb': (R, 215), 'hbm_op': (R, 144), 'dram_op': (R, 128), 'nand_op': (R, 218), 'other_op': (R, 231),
     'op': (M, 63), 'sga': (M, 40), 'gp': (M, 34), 'cogs': (M, 32), 'dep': (M, 184), 'amort': (M, 185), 'ebitda': (M, 69),
     'net_int': (M, 79), 'other_inc': (M, 73), 'fx_inc': (M, 76), 'jv': (M, 74), 'other_exp': (M, 75), 'ebt': (M, 80), 'tax_amt': (M, 84), 'ni': (M, 91), 'minority': (M, 89),
     'shares': (M, 109), 'eps': (M, 112), 'cfo': (M, 210), 'capex': (M, 366), 'fcf': (M, 276), 'fcfps': (M, 282), 'buyback': (M, 419), 'div': (M, 390),
     'cash': (M, 125), 'ar': (M, 127), 'inv': (M, 128), 'oca': (M, 134), 'ppe': (M, 138), 'intang': (M, 142), 'olta': (M, 147),
     'ap': (M, 151), 'accr': (M, 152), 'cur_debt': (M, 153), 'lt_debt': (M, 161), 'misc_liab': (M, 169), 'equity': (M, 172), 'tbv_model': (M, 176), 'bvps_model': (M, 177),
     'eop_sh': (M, 423), 'price': (M, 421),
     'pp_land': (M, 316), 'pp_bld': (M, 317), 'pp_str': (M, 318), 'pp_mach': (M, 319), 'pp_veh': (M, 320), 'pp_oth': (M, 321), 'pp_cip': (M, 322), 'accdep': (M, 324)}
out['hist'] = {k: ser(ws, r, HC) for k, (ws, r) in H.items()}
out['live'] = {k: ser(ws, r, QC) for k, (ws, r) in H.items()}   # model as saved (downside case)
# consensus (quarterly + FY)
CONS = {'rev': (M, 28), 'dram_rev': (M, 12), 'nand_rev': (M, 17), 'op': (M, 66), 'gm': (M, 38), 'eps': (M, 115), 'fcf': (M, 279), 'fcfps': (M, 283),
        'capex': (M, 372), 'cfo': (M, 219), 'bvps': (M, 178), 'dram_bits': (R, 48), 'dram_px': (R, 69), 'hbm_rev': (R, 81), 'hbm_bits': (R, 87 - 0) }
FY = ['DR', 'DS', 'DT', 'DU', 'DV']
out['fy'] = [M[f'{c}7'].value for c in FY]
out['cons_q'] = {k: ser(ws, r, HC + QC) for k, (ws, r) in CONS.items() if k != 'hbm_bits'}
out['cons_fy'] = {k: ser(ws, r, FY) for k, (ws, r) in CONS.items() if k != 'hbm_bits'}
out['live_fy'] = {k: ser(ws, r, FY) for k, (ws, r) in H.items()}
# Summary base/down/up annual
cols = ['M', 'N', 'O', 'P', 'Q']
out['summary'] = {m: {c: ser(S, r, cols) for c, r in zip(('up', 'base', 'down', 'cons'), rows)} for m, rows in
                  (('rev', (8, 9, 10, 11)), ('eps', (14, 15, 16, 17)), ('fcfps', (20, 21, 22, 23)), ('ebitda', (25, 26, 27, 28)))}
out['summary_years'] = [S[f'{c}6'].value for c in cols]
out['switch'] = S['U5'].value
meta = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
out['meta'] = {'analyst': meta.get('analyst', 'Poojan'), 'file': meta.get('file', out['file']), 'url': meta.get('url', ''), 'modified': meta.get('modified', ''),
               'built_at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'), 'base_check': meta.get('base_check', ''), 'notes': meta.get('notes', '')}

out['price'] = {'v': meta.get('price'), 'd': meta.get('price_date', ''), 'src': meta.get('price_src', 'model')}
out['val_default'] = meta.get('val_default') or {'base': {'m': 'pe', 'y': 'FY27', 'x': 7, 'bk': 'total'}, 'down': {'m': 'pb', 'y': 'FY27', 'x': 1.2, 'bk': 'total'}}
out['flags'] = meta.get('flags', [])
# optional 4th argument: a JSON file of company data the model lacks (e.g. FactSet buybacks), stored as out['ext']
out['ext'] = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else {}
json.dump({'live': out['live'], 'summary': out['summary'], 'summary_years': out['summary_years'], 'q': out['q']}, open(sys.argv[2].replace('.json', '.check.json'), 'w'), default=str)
for k in ('chosen', 'live', 'live_fy'): out.pop(k, None)   # page does not need the saved-case copies
# reported quarters: the model still tags the latest reported quarter E; history columns are reported, so label them A
out['hq'] = [h[:-1] + 'A' if h.endswith('E') else h for h in out['hq']]
def rnd(o):
    if isinstance(o, float): return float('%.10g' % o)
    if isinstance(o, list): return [rnd(x) for x in o]
    if isinstance(o, dict): return {k: rnd(v) for k, v in o.items()}
    return o
out['cons_q_labels'] = out['hq'] + out['q']
json.dump(rnd(out), open(sys.argv[2], 'w'), default=str, separators=(',', ':'))
print('ok', out['q'], out['hq'], out['fy'], out['summary_years'], 'switch', out['switch'])

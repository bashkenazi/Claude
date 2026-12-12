"""Snowflake (SNOW) quarterly review builder.
Inputs (in DATA dir): qtr_review.json + model.json (parse_sheet.py output of Poojan's SNOW n55.xlsx,
'Qtr review' and 'Model' tabs), va.json (Visible Alpha pulls), transcript.json (call guidance and
disclosures), meta.json (price line). Writes config.json for render.py.
Usage: python3 build_snow.py <data dir> <out config.json>"""
import json, sys
from datetime import datetime, timezone, timedelta
from pathlib import Path
from qr_lib import (Sheet, Layout, va_series, yoy, qoq, diff, ratio, merge, chg, scale, prior, row, comment)

D = Path(sys.argv[1])
QR = Sheet(D / 'qtr_review.json', period_row=5)
MD = Sheet(D / 'model.json', period_row=8)
va = json.load(open(D / 'va.json')) if (D / 'va.json').exists() else {}
tx = json.load(open(D / 'transcript.json')) if (D / 'transcript.json').exists() else {}
meta = json.load(open(D / 'meta.json')) if (D / 'meta.json').exists() else {}

def va_key(kind, per):
    # VA labels Snowflake periods by fiscal year (FY ends Jan): '2027 Q3' = quarter ended Oct-2026.
    try:
        if kind == 'QTR':
            y, q = per.split(' Q')
            return ('Q', int(y), int(q))
        return ('FY', int(str(per)[:4]))
    except ValueError:
        return None

def V(name, which='a', div=1e6):
    s = va_series(va, name, which, va_key)
    unit = (va.get(name) or {}).get('unit', '')
    if div and unit not in ('%', 'x') and name not in VA_NO_SCALE:
        s = {k: v / div for k, v in s.items()}
    if unit == '%':
        s = {k: v / 100 if abs(v) > 1.5 else v for k, v in s.items()}
    return s

VA_NO_SCALE = {'EPS - Diluted - Operating', 'EPS attributable to common stockholders - Diluted - Operating',
               'Net revenue retention rate', 'Total customers', 'Customers with product revenue > $1M'}

LAST_Q, LAST_FY = ('Q', 2027, 3), 2026
months = QR.text_series(4)
L = Layout([(2025, 4)] + [(y, q) for y in (2026, 2027, 2028) for q in (1, 2, 3, 4)], range(2025, 2031),
           LAST_Q, LAST_FY, lambda y, q: f'{q}QF{y % 100:02d}', lambda k: months.get(k, ''))

def S(pattern, after=0):
    return QR.series(QR.find(pattern, after))

def nxt(r):  # helper: series of the row right below a labelled row
    return QR.series(r + 1)

def pick(name, which, fallback):
    s = V(name, which)
    return s if s else fallback

def cons_or(model_cons, va_name, which='c'):
    """VA consensus where available (fresh after the print), else the model's consensus row."""
    return merge(V(va_name, which), model_cons)

def beat(act_or_est, cons):
    return {k: act_or_est[k] / cons[k] - 1 for k in act_or_est if cons.get(k)}

def pts(a, b):
    return {k: a[k] - b[k] for k in a if k in b}

# ---------- model series ----------
r_prod = QR.find(r'^Product revenue')
prod = QR.series(r_prod)
prod_cons_m = QR.series(QR.find(r'^Consensus', QR.find(r'^4Q Implied', r_prod)))
g_lo, g_hi, g_mid = QR.series(r_prod + 3), QR.series(r_prod + 4), QR.series(r_prod + 5)
g_beat, g_yy = QR.series(r_prod + 6), QR.series(r_prod + 7)
r_fy = QR.find(r'^A - Product Revenue', r_prod)
fy_g, fy_g_yy = QR.series(r_fy), QR.series(r_fy + 1)
fy_g_lab = QR.text_series(QR.find(r'^Annual Guidance', r_prod))
r_ps = QR.find(r'^Prof services rev')
ps, ps_cons_m = QR.series(r_ps), QR.series(r_ps + 3)
r_tot = QR.find(r'^Total Revenue')
tot, tot_cons_m = QR.series(r_tot), QR.series(r_tot + 3)
r_pgp = QR.find(r'^PF Product gross profit')
pgm = QR.series(r_pgp + 1)
pgm_gd = QR.series(r_pgp + 3)
r_gp = QR.find(r'^PF Gross Profit')
gm, gm_cons_m = QR.series(r_gp + 1), QR.series(r_gp + 2)
sm_pct = QR.series(QR.find(r'^PF S&M') + 2)
ga_pct = QR.series(QR.find(r'^PF G&A') + 2)
rd_pct = QR.series(QR.find(r'^PF R&D') + 2)
r_opx = QR.find(r'^PF Total OPEX')
opex, opex_yy = QR.series(r_opx), QR.series(r_opx + 1)
r_ebit = QR.find(r'^PF EBIT')
ebit, om, incr = QR.series(r_ebit), QR.series(r_ebit + 1), QR.series(r_ebit + 2)
om_gd_q = QR.series(QR.find(r'^Q - Implied EBIT', r_ebit) + 1)
om_gd_fy = QR.series(QR.find(r'^A - Implied EBIT', r_ebit) + 1)
om_cons_m = QR.series(QR.find(r'^Consensus', QR.find(r'^4Q Implied', r_ebit)))
r_eps = QR.find(r'^PF Diluted EPS')
eps = QR.series(r_eps)
r_cfo = QR.find(r'^CFO')
cfo, cfo_m = QR.series(r_cfo), QR.series(r_cfo + 1)
r_fcf = QR.find(r'^Adjusted FCF')
fcf, fcf_m = QR.series(r_fcf), QR.series(r_fcf + 1)
r_fps = QR.find(r'^Adj. FCF/share')
fps, fps_cons_m = QR.series(r_fps), QR.series(r_fps + 2)
nrr = QR.series(QR.find(r'^Net revenue retention'))
cust = QR.series(QR.find(r'^Total customers'))
r_rpo = QR.find(r'^Remaining performance')
rpo = QR.series(r_rpo)
rpo_bk = QR.series(QR.find(r'^RPO product bookings'))
r_bill = QR.find(r'^Total Billings')
bill, bill_cons_m = QR.series(r_bill), QR.series(r_bill + 3)
m1 = QR.series(QR.find(r'^Customers with TTM product rev'))
hc = QR.series(QR.find(r'^Headcount'))
gaap_ebit = MD.series(MD.find(r'^RR002 EBIT|^EBIT$|RR002 \| EBIT'))
gaap_om = {k: v / tot[k] for k, v in gaap_ebit.items() if tot.get(k)}

# model shares = PF net income / PF EPS (the share rows sit beyond what the connector returned)
pf_ebt = MD.series(MD.find(r'PF EBT'))
pf_tax = MD.series(MD.find(r'^PF Income tax'))
shares_m = {k: (pf_ebt[k] - pf_tax.get(k, 0)) / eps[k] for k in pf_ebt if eps.get(k)}

# ---------- VA series ----------
prod_c = cons_or(prod_cons_m, 'Total revenue - Product')
tot_c = cons_or(tot_cons_m, 'Total revenue')
ps_c = cons_or(ps_cons_m, 'Total revenue - Professional services and other')
cap_a, cap_c = V('Product revenue - Capacity arrangement'), V('Product revenue - Capacity arrangement', 'c')
od_a, od_c = V('Product revenue - On demand'), V('Product revenue - On demand', 'c')
geo = [(n, V(f'Total revenue - {n}'), V(f'Total revenue - {n}', 'c')) for n in ('Americas', 'EMEA', 'Asia-Pacific and Japan')]
pgp_c = V('Gross profit/(loss) - Product - Operating', 'c')
pgm_c = ratio(pgp_c, prod_c)
gp_c = V('Gross profit/(loss) - Operating', 'c')
gm_c = merge(ratio(gp_c, tot_c), gm_cons_m)
oi_c = V('Operating income/(loss) - Operating', 'c')
om_c = merge(ratio(oi_c, tot_c), om_cons_m)
eps_name = next((n for n in ('EPS attributable to common stockholders - Diluted - Operating', 'EPS - Diluted - Operating')
                 if V(n)), 'EPS - Diluted - Operating')
eps_c = V(eps_name, 'c')
sh_a, sh_c = V('Shares - Diluted - Operating'), V('Shares - Diluted - Operating', 'c')
sbc_a, sbc_c = V('SBC in operating income/(loss)'), V('SBC in operating income/(loss)', 'c')
fcf_c = V('Adjusted free cash flow', 'c')
rpo_c = V('RPO', 'c')
crpo_a, crpo_c = V('RPO - Current'), V('RPO - Current', 'c')
nrr_c = V('Net revenue retention rate', 'c')
cust_c = V('Total customers', 'c')
m1_a, m1_c = V('Customers with product revenue > $1M'), V('Customers with product revenue > $1M', 'c')
bill_c = cons_or(bill_cons_m, 'Billings')

def with_fy(sr, labs=None):
    """Copy the latest FY guide into its FY column (labs: call column -> 'FY27')."""
    labs = labs or fy_g_lab
    out = dict(sr)
    for k in sorted(x for x in sr if x[0] == 'Q'):
        lab = labs.get(k, '')
        if lab.startswith('FY') and lab[2:].isdigit():
            out[('FY', 2000 + int(lab[2:]))] = sr[k]
    return out

def act_est(act, est):
    return L.act_then(act, est)

secs = []
# ===== PAGE 1: product revenue, guidance, mix =====
rows = [
    row('Product revenue', L.vals(prod), 'm', 'main'),
    row('Consensus (VA)', L.vals(prod_c), 'm', 'cons'),
    row('y/y', L.vals(yoy(prod)), 'pct'),
    row('Consensus y/y', L.vals(yoy(prod_c, merge(prod, prod_c))), 'pct', 'cons'),
    row('q/q', L.vals(qoq(prod)), 'pct'),
    row('Actual (est: ours) vs consensus', L.vals(beat(prod, prod_c)), 'pct', 'calc'),
    row('Gd: Q product rev low', L.vals(g_lo), 'm', 'gd'),
    row('Gd: Q product rev high', L.vals(g_hi), 'm', 'gd'),
    row('Gd: midpoint', L.vals(g_mid), 'm', 'gd'),
    row('Gd: midpoint y/y', L.vals(g_yy), 'pct', 'gd'),
    row('Gd: actual (est: ours) vs midpoint', L.vals(g_beat), 'pct', 'gd'),
    row('Gd: actual vs high end', L.vals({k: prod[k] / g_hi[k] - 1 for k in g_hi if k in prod and not L.is_est(k)}), 'pct', 'gd'),
    row('Gd: FY guided on this call', L.vals({k: v for k, v in fy_g_lab.items() if k in fy_g}), 'text', 'gd'),
    row('Gd: FY product rev guide (FY col: latest)', L.vals(with_fy(fy_g)), 'm', 'gd'),
    row('Gd: FY guide y/y', L.vals(with_fy(fy_g_yy)), 'pct', 'gd'),
    row('Gd: FY guide raise vs prior call', L.vals({k: fy_g[k] / fy_g[prior(k, 1)] - 1 for k in fy_g
                                                   if prior(k, 1) in fy_g and fy_g_lab.get(k) == fy_g_lab.get(prior(k, 1))}),
        'pct', 'gd'),
]
secs.append({'title': 'Product revenue and guidance (product revenue is what Snowflake guides)', 'rows': rows})

rows = []
for n, a, c in geo:
    short = {'Asia-Pacific and Japan': 'APJ'}.get(n, n)
    rows += [row(f'{short} revenue (VA)', act_est(a, c), 'm', 'sub', 0, cons_est=True),
             row('y/y', act_est(yoy(a), yoy(c, merge(a, c))), 'pct', cons_est=True)]
rows += [
    row('Professional services & other', L.vals(ps), 'm', 'sub', 0),
    row('y/y', L.vals(yoy(ps)), 'pct'),
    row('Total revenue', L.vals(tot), 'm', 'main'),
    row('Consensus (VA)', L.vals(tot_c), 'm', 'cons'),
    row('y/y', L.vals(yoy(tot)), 'pct'),
]
secs.append({'title': 'Revenue by geography and type (geography from VA; estimate columns are VA consensus, grey)', 'rows': rows})

# ===== demand indicators =====
rows = [
    row('RPO', L.vals(merge(rpo, V('RPO'))), 'm', 'main'),
    row('Consensus (VA)', L.vals(rpo_c), 'm', 'cons'),
    row('y/y', L.vals(yoy(merge(rpo, V('RPO')))), 'pct'),
    row('Current RPO (VA)', act_est(crpo_a, crpo_c), 'm', cons_est=True),
    row('y/y', act_est(yoy(crpo_a), yoy(crpo_c, merge(crpo_a, crpo_c))), 'pct', cons_est=True),
    row('RPO bookings (chg in RPO + product rev)', L.vals(rpo_bk, 'act'), 'm'),
    row('y/y', L.vals(yoy(rpo_bk), 'act'), 'pct'),
    row('Billings', L.vals(bill), 'm', 'sub', 0),
    row('Consensus (VA)', L.vals(bill_c), 'm', 'cons'),
    row('y/y', L.vals(yoy(bill)), 'pct'),
    row('Net revenue retention (TTM)', L.vals(nrr), 'pct', 'sub', 0),
    row('Consensus (VA)', L.vals(nrr_c), 'pct', 'cons'),
    row('Total customers', L.vals(cust), 'int', 'sub', 0),
    row('Net adds', L.vals(chg(cust)), 'int'),
    row('Consensus (VA)', L.vals(cust_c), 'int', 'cons'),
    row('Customers >$1M TTM product rev', act_est(merge(m1, m1_a), m1_c), 'int', 'sub', 0, cons_est=True),
    row('Net adds', act_est(chg(merge(m1, m1_a)), chg(merge(m1_a, m1_c))), 'int', cons_est=True),
]
g2k = (tx.get('g2000') or {})
if g2k:
    rows.append(row('Forbes Global 2000 customers (mgmt)', L.vals({('Q',) + tuple(map(int, k.split('|'))): v
                                                                  for k, v in g2k.get('count', {}).items()}), 'int', 'gd', 0))
rows += [row('Headcount', L.vals(hc), 'int', 'sub', 0), row('y/y', L.vals(yoy(hc)), 'pct')]
secs.append({'title': 'Demand indicators', 'rows': rows})

# ===== PAGE 2: margins, EPS =====
rows = [
    row('Product gross margin', act_est(pgm, pgm_c), 'pct', 'main', cons_est=True,
        note='Model has no product GM forecast; estimate columns show VA consensus'),
    row('Consensus (VA)', L.vals(pgm_c), 'pct', 'cons'),
    row('Gd: FY product GM guide (FY col: latest)', L.vals(with_fy(pgm_gd)), 'pct', 'gd'),
    row('Gross margin (total)', L.vals(gm), 'pct', 'sub', 0),
    row('Consensus (VA)', L.vals(gm_c), 'pct', 'cons'),
    row('S&M % of revenue', L.vals(sm_pct), 'pct', 'sub', 0),
    row('R&D % of revenue', L.vals(rd_pct), 'pct', 'sub', 0),
    row('G&A % of revenue', L.vals(ga_pct), 'pct', 'sub', 0),
    row('Opex (non-GAAP)', L.vals(opex), 'm', 'sub', 0),
    row('y/y', L.vals(opex_yy), 'pct'),
    row('Operating income (non-GAAP)', L.vals(ebit), 'm', 'main'),
    row('Operating margin', L.vals(om), 'pct', 'main'),
    row('Consensus (VA)', L.vals(om_c), 'pct', 'cons'),
    row('Actual (est: ours) vs consensus', L.vals(pts(om, om_c)), 'pts', 'calc'),
    row('Incremental margin (q/q)', L.vals(incr, 'q'), 'pct'),
    row('Gd: Q op margin guide', L.vals(om_gd_q), 'pct', 'gd'),
    row('Gd: actual (est: ours) vs guide', L.vals(pts(om, om_gd_q)), 'pts', 'gd'),
    row('Gd: FY op margin guide (FY col: latest)', L.vals(with_fy(om_gd_fy)), 'pct', 'gd'),
    row('GAAP operating margin', L.vals(gaap_om), 'pct', 'sub', 0),
    row('Non-GAAP minus GAAP margin (SBC, amortization)', L.vals(pts(om, gaap_om)), 'pts'),
    row('Stock-based comp (VA)', act_est(sbc_a, sbc_c), 'm', 'sub', 0, cons_est=True),
    row('% of revenue', act_est(ratio(sbc_a, tot), ratio(sbc_c, tot_c)), 'pct', cons_est=True),
    row('EPS (non-GAAP)', L.vals(eps), 'eps', 'main'),
    row('Consensus (VA)', L.vals(eps_c), 'eps', 'cons'),
    row('y/y', L.vals(yoy(eps)), 'pct'),
    row('Actual (est: ours) vs consensus', L.vals(beat(eps, eps_c)), 'pct', 'calc'),
    row('Diluted shares (m)', act_est(merge(sh_a, shares_m), shares_m), 'sh', 'sub', 0,
        note='Actuals VA; estimates derived from the model (PF net income / PF EPS)'),
    row('Consensus (VA)', L.vals(sh_c), 'sh', 'cons'),
    row('y/y', L.vals(yoy(merge(sh_a, shares_m))), 'pct'),
]
secs.append({'title': 'Margins and EPS (non-GAAP)', 'page_break': True, 'rows': rows})

# ===== PAGE 3: cash, dilution =====
rows = [
    row('Operating cash flow', L.vals(cfo), 'm', 'sub', 0),
    row('% of revenue', L.vals(cfo_m), 'pct'),
    row('Adjusted free cash flow', L.vals(fcf), 'm', 'main'),
    row('Consensus (VA)', L.vals(fcf_c), 'm', 'cons'),
    row('Adj. FCF margin', L.vals(fcf_m), 'pct', 'main'),
    row('Consensus (VA)', L.vals(ratio(fcf_c, tot_c)), 'pct', 'cons'),
    row('Gd: FY adj. FCF margin guide (FY col: latest)', L.vals(with_fy({('Q', 2027, q): (tx['guide'].get(f'{q}Q27_call') or {}).get('FY27_adj_fcf_margin_pct') / 100
                                                           for q in (2, 3) if (tx.get('guide', {}).get(f'{q}Q27_call') or {}).get('FY27_adj_fcf_margin_pct') is not None})),
        'pct', 'gd'),
    row('Adj. FCF per share', L.vals(fps), 'eps', 'sub', 0),
    row('Consensus', L.vals(merge(fps_cons_m)), 'eps', 'cons'),
]
bb = V('Payment for repurchases of equity')
if bb:
    rows += [row('Share repurchases (VA)', L.vals({k: abs(v) for k, v in bb.items()}, 'act'), 'm', 'sub', 0),
             row('% of adj. FCF', L.vals({k: abs(v) / fcf[k] for k, v in bb.items() if fcf.get(k)}, 'act'), 'pct')]
secs.append({'title': 'Cash flow and dilution', 'page_break': False, 'rows': rows})

# ===== comments (transcript) =====
crow = []
for key, lab in (('lt_targets', 'LT targets'),):
    lt = tx.get('lt_targets') or {}
    if lt.get('text'):
        crow.append(comment(lab, f"{lt['text']} ({lt.get('source', '')}, {lt.get('date', '')})"))
g3 = (tx.get('guide') or {}).get('3Q27_call') or {}
if g3:
    ch = g3.get('changes_vs_2Q27_call') or {}
    tx.setdefault('comments', {})['guide_summary'] = (
        f"4Q: product rev ${g3.get('4Q27_product_rev_low_m'):,}-{g3.get('4Q27_product_rev_high_m'):,}m "
        f"(+{g3.get('4Q27_product_rev_yy_low_pct')}-{g3.get('4Q27_product_rev_yy_high_pct')}% y/y), op margin {g3.get('4Q27_nongaap_op_margin_pct')}%. "
        f"FY27: product rev {ch.get('FY27_product_rev', '')}; product GM {ch.get('FY27_nongaap_product_gm', '')}; "
        f"op margin {ch.get('FY27_nongaap_op_margin', '')}; adj. FCF margin {ch.get('FY27_adj_fcf_margin', '')}. "
        f"Assumes: {g3.get('assumptions', '')}.")
for key, lab in (('guide_summary', 'Guidance (3Q FY27 call)'), ('consumption', 'Consumption'), ('ai', 'AI'),
                 ('competition', 'Competition'), ('iceberg_storage', 'Iceberg / storage'),
                 ('efficiency', 'Efficiency headwinds'), ('capital_return', 'Capital return'),
                 ('fy28_framework', 'FY28 framework')):
    t = (tx.get('comments') or {}).get(key)
    if t:
        crow.append(comment(lab, t))
if crow:
    secs.append({'title': 'Management commentary (3Q FY27 call, 2026-12-02, and prior call where noted)', 'rows': crow})

now = datetime.now(timezone(timedelta(hours=-5)))
cfg = {
    'title': f"Snowflake (SNOW) - Quarterly review - estimates: Poojan's base (SNOW n55.xlsx)"
             + (f" - price {meta['price_line']}" if meta.get('price_line') else '') + f" - printed {now:%Y-%m-%d}",
    'subtitle': 'US$ m unless noted. Fiscal years end January (3QF27 = Aug-Oct 2026). Grey shading = estimates (ours); '
                'grey italic = VA consensus; blue "Gd:" = company guidance placed in the quarter it covers (FY guides in the column of the call that gave them).',
    'unit_label': 'SNOW - US$ m',
    'columns': L.cols,
    'sections': secs,
    'source': "Source: Poojan's model SNOW n55.xlsx (saved 2026-12-03); consensus Visible Alpha; guidance and commentary from Snowflake earnings calls (Quartr)",
    'generated': f'{now:%Y-%m-%d %H:%M} ET',
    'label_width_in': 2.15,
}
json.dump(cfg, open(sys.argv[2], 'w'), indent=1)
print('sections', len(secs), 'rows', sum(len(s['rows']) for s in secs))

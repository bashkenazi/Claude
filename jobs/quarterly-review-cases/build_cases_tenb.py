"""Build qr/cases/TENB.json for Tech Daily from Visible Alpha consensus (there is no SRS model for Tenable).
Usage: python3 -I build_cases_tenb.py <va_dir> <out.json> '<meta-json>'
  va_dir holds rev.json (total revenue, 2023Q1 on) and q.txt (one line per series: key|reported 1Q24..3Q26|consensus 1Q24..4Q29, $m;
  pulled with SRS MCP va_company_data, TENB_US / va_company_id 24528). meta: price, price_date, val_default, flags, notes (optional).
The page re-runs every case with page/tenb-engine.js; run check_engine_tenb.js after a rebuild.

A simple driver model, quarterly from 4Q26 (calendar fiscal year), 13 quarters to 4Q29:
  revenue = same quarter a year earlier x (1 + y/y growth); non-GAAP gross margin, S&M, R&D and G&A as % of revenue -> operating profit.
  Non-GAAP pre-tax = operating profit + other income (net interest, $m); net income = pre-tax x (1 - non-GAAP tax rate).
  Diluted shares = prior quarter + issuance (awards, m) - buybacks / buyback price. EPS = net income / diluted shares.
  CFO = CFO margin x revenue; capex = % of revenue; FCF = CFO - capex. Cash rolls forward with FCF less buybacks; debt is held flat.
  SBC is held flat at the last reported quarter.
Base case ("Analyst base" on the page) = Visible Alpha consensus: every base driver is solved from the VA consensus line for that quarter,
so the base reproduces consensus revenue, operating profit, net income, EPS, diluted shares and FCF every forecast quarter.
Upside / downside are mechanical: base +/- 3 pts revenue growth, -/+ 2 pts S&M % of revenue (so +/- 2 pts operating margin) and
+/- 2 pts CFO margin. They are not an analyst's view."""
import json, sys, datetime, os

vd, outp = sys.argv[1], sys.argv[2]
meta = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
R = json.load(open(os.path.join(vd, 'rev.json')))
S = {}
for ln in open(os.path.join(vd, 'q.txt')):
    ln = ln.strip()
    if not ln or ln.startswith('#'): continue
    k, rep, cons = (ln.split('|') + ['', ''])[:3]
    f = lambda s: [float(x) for x in s.split(',')] if s and '=' not in s and not s[0].isalpha() and '$' not in s else []
    S[k] = {'rep': f(rep), 'cons': f(cons)}

lab = lambda y, q, e: f'{q}Q{str(y)[2:]}{"E" if e else "A"}'
QALL = [(y, q) for y in range(2024, 2030) for q in range(1, 5)]          # 1Q24..4Q29 (index of the cons arrays)
NH = 11                                                                  # reported 1Q24..3Q26
hq = [lab(y, q, 0) for y, q in QALL[:NH]]
qq = [lab(y, q, 1) for y, q in QALL[NH:]]
n = len(qq)                                                              # 13
# revenue: rev.json starts 2023Q1, so 2024Q1 is index 4
rev_rep = R['rep'][4:]; rev_cons = R['cons'][4:4 + len(QALL)]
assert len(rev_rep) == NH and len(qq) == 13
C = {k: v['cons'] for k, v in S.items() if v['cons']}
C['rev'] = rev_cons
H = {k: v['rep'] for k, v in S.items()}
H['rev'] = rev_rep
cq = lambda k, i: C[k][NH + i]                                           # consensus, forecast quarter i

# ---- consensus-derived lines
for blk, m in ((C, len(QALL)), (H, NH)):
    blk['ga'] = [blk['gp'][j] - blk['sm'][j] - blk['rd'][j] - blk['op'][j] for j in range(m)]
    blk['ni'] = [blk['eps'][j] * blk['sh'][j] for j in range(m)]
    blk['cfo'] = [blk['fcf'][j] + blk['capex'][j] for j in range(m)]
C['nonop'] = [C['pre'][j] - C['op'][j] for j in range(len(QALL))]
C['tax'] = [1 - C['ni'][j] / C['pre'][j] for j in range(len(QALL))]

# ---- fixed (all cases) and base drivers
BB = meta.get('bb_q', 60.0)                         # buybacks $m a quarter after 4Q26 (4Q26 = VA consensus); editable on the page
PX0 = meta.get('price', 52.83)
bb = [cq('bb', 0) if 'bb' in C and C['bb'] else 79.603] + [BB] * (n - 1)
bbpx = [PX0] * n
sh_prev = H['sh'][-1]
eso = []
for i in range(n):
    eso.append(cq('sh', i) - sh_prev + bb[i] / bbpx[i]); sh_prev = cq('sh', i)
lagrev = rev_rep[-4:] + [cq('rev', i) for i in range(n)]
base = {'rev_g': [cq('rev', i) / lagrev[i] - 1 for i in range(n)],
        'gm': [cq('gp', i) / cq('rev', i) for i in range(n)],
        'sm_pct': [cq('sm', i) / cq('rev', i) for i in range(n)],
        'rd_pct': [cq('rd', i) / cq('rev', i) for i in range(n)],
        'ga_pct': [C['ga'][NH + i] / cq('rev', i) for i in range(n)],
        'cfo_m': [C['cfo'][NH + i] / cq('rev', i) for i in range(n)],
        'capex_pct': [cq('capex', i) / cq('rev', i) for i in range(n)]}
STEP_G, STEP_M, STEP_C = meta.get('step_g', 0.03), meta.get('step_m', 0.02), meta.get('step_c', 0.02)
up = dict(base, rev_g=[x + STEP_G for x in base['rev_g']], sm_pct=[x - STEP_M for x in base['sm_pct']], cfo_m=[x + STEP_C for x in base['cfo_m']])
down = dict(base, rev_g=[x - STEP_G for x in base['rev_g']], sm_pct=[x + STEP_M for x in base['sm_pct']], cfo_m=[x - STEP_C for x in base['cfo_m']])
fixed = {'pf_tax': [C['tax'][NH + i] for i in range(n)], 'nonop': [C['nonop'][NH + i] for i in range(n)],
         'sbc': [H['sbc'][-1]] * n, 'bb_amt': bb, 'bb_px': bbpx, 'eso': eso}

out = {'id': 'TENB', 'file': 'Visible Alpha consensus build', 'unit': 'US$ m', 'q': qq, 'hq': hq, 'switch': 2,
       'cases': {'up': up, 'base': base, 'down': down}, 'fixed': fixed}
out['start'] = {'rev': rev_rep[-1], 'shares': H['sh'][-1], 'cash': H['cash'][-1] + H['sti'][-1], 'debt': H['debt'][-1], 'equity': 0}
out['lag'] = {'rev': rev_rep[-4:]}
out['const'] = {}

# ---- history (VA reported actuals; debt from FactSet)
hist = {'rev': rev_rep, 'gp': H['gp'], 'sm': H['sm'], 'rd': H['rd'], 'ga': H['ga'], 'op': H['op'], 'sbc': H['sbc'], 'pre_ng': H['pre'],
        'ni': H['ni'], 'shares': H['sh'], 'eps': H['eps'], 'cfo': H['cfo'], 'capex': H['capex'], 'fcf': H['fcf'], 'buyback': H['bb'],
        'ccb': H['ccb'], 'st_def': H['cdr'], 'nrr': [x / 100 for x in H['nrr']], 'cust_100k': H['c100k'], 'epc_new': H['epc_na'],
        'cash': [a + b for a, b in zip(H['cash'], H['sti'])], 'debt': H['debt']}
hist['cur_debt'] = [0] * NH; hist['lt_debt'] = list(H['debt'])   # the page sets debt = cur_debt + lt_debt in history
hist['sh_eop'] = list(H['sh']); hist['equity'] = [0] * NH
hist['op_rep'] = [a - b for a, b in zip(H['op'], H['sbc'])]
hist['nonop'] = [a - b for a, b in zip(H['pre'], H['op'])]
hist['pf_tax_amt'] = [a - b for a, b in zip(H['pre'], hist['ni'])]
lag4 = R['rep'][:4] + rev_rep
hist['rev_g'] = [rev_rep[j] / lag4[j] - 1 for j in range(NH)]
for k in ('eso', 'bb_px', 'sh_bb'): hist[k] = [None] * NH
hist['net_100k'] = [None] + [H['c100k'][j] - H['c100k'][j - 1] for j in range(1, NH)]
out['hist'] = hist

# ---- consensus (Visible Alpha), reported + forecast quarters; FY = sum of the four quarters (stocks: Q4)
L = hq + qq
cons_q = {'rev': rev_cons, 'gp': C['gp'], 'sm': C['sm'], 'rd': C['rd'], 'ga': C['ga'], 'op': C['op'], 'ni': C['ni'], 'eps': C['eps'],
          'shares': C['sh'], 'cfo': C['cfo'], 'capex': C['capex'], 'fcf': C['fcf'], 'sbc': C['sbc'], 'pre_ng': C['pre']}
ccb = C.get('ccb', []); cons_q['ccb'] = ccb + [None] * (len(L) - len(ccb))
cons_q['gm'] = [a / b for a, b in zip(C['gp'], rev_cons)]
cons_q['op_m'] = [a / b for a, b in zip(C['op'], rev_cons)]
cons_q['fcfps'] = [a / b for a, b in zip(C['fcf'], C['sh'])]
out['cons_q_labels'] = L; out['cons_q'] = cons_q
FYS = [2024, 2025, 2026, 2027, 2028, 2029]
out['fy'] = [f'FY{str(y)[2:]}{"A" if y < 2026 else "E"}' for y in FYS]
# FY consensus = reported quarters (VA actuals) + consensus for the quarters not yet reported, as VA's FY consensus is after each print
HK = {'rev': 'rev', 'gp': 'gp', 'sm': 'sm', 'rd': 'rd', 'ga': 'ga', 'op': 'op', 'ni': 'ni', 'cfo': 'cfo', 'capex': 'capex', 'fcf': 'fcf', 'sbc': 'sbc', 'pre_ng': 'pre', 'ccb': 'ccb', 'shares': 'sh'}
blend = lambda k: [H[HK[k]][j] if j < NH else cons_q[k][j] for j in range(len(L))]
cf = {}
for k in HK:
    v = blend(k)
    cf[k] = [sum(v[4 * j:4 * j + 4]) if all(x is not None for x in v[4 * j:4 * j + 4]) else None for j in range(len(FYS))]
cf['shares'] = [x / 4 for x in cf['shares']]
cf['eps'] = [a / b for a, b in zip(cf['ni'], cf['shares'])]
cf['gm'] = [a / b for a, b in zip(cf['gp'], cf['rev'])]; cf['op_m'] = [a / b for a, b in zip(cf['op'], cf['rev'])]
cf['fcfps'] = [a / b for a, b in zip(cf['fcf'], cf['shares'])]
out['cons_fy'] = cf
out['cons_fy_rev_fy30'] = sum(R['cons'][28:32])                          # FY30 revenue (2 brokers), for reference only

# ---- check file: the base must reproduce consensus every forecast quarter
check = {'q': qq, 'switch': 2, 'live': {'rev': rev_cons[NH:], 'op': C['op'][NH:], 'ni': C['ni'][NH:], 'eps': C['eps'][NH:], 'shares': C['sh'][NH:],
         'fcf': C['fcf'][NH:], 'gp': C['gp'][NH:], 'cfo': C['cfo'][NH:], 'capex': C['capex'][NH:], 'pre_ng': C['pre'][NH:]},
         'fy_e': out['fy'][2:], 'cons_fy': cf, 'steps': [STEP_G, STEP_M, STEP_C]}
json.dump(check, open(meta.get('check_out', outp.replace('.json', '.check.json')), 'w'))

out['meta'] = {'analyst': 'Visible Alpha', 'file': 'consensus (no SRS model for TENB)', 'url': '', 'modified': meta.get('modified', datetime.date.today().isoformat()),
               'built_at': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC'), 'check': meta.get('check', ''),
               'notes': meta.get('notes', 'No SRS model exists for Tenable: the analyst base is Visible Alpha consensus and the upside/downside are mechanical '
                         f'(base +/-{STEP_G*100:.0f} pts revenue growth, +/-{STEP_M*100:.0f} pts operating margin via S&M, +/-{STEP_C*100:.0f} pts CFO margin), not an analyst view.')}
out['price'] = {'v': PX0, 'd': meta.get('price_date', ''), 'src': meta.get('price_src', 'FactSet close')}
out['val_default'] = meta.get('val_default') or {'base': {'m': 'pfcf', 'y': 'FY27', 'x': 20, 'bk': 'total'}, 'down': {'m': 'pfcf', 'y': 'FY27', 'x': 14, 'bk': 'total'}}
out['flags'] = meta.get('flags', [])
def rnd(o):
    if isinstance(o, float): return float('%.10g' % o)
    if isinstance(o, list): return [rnd(x) for x in o]
    if isinstance(o, dict): return {k: rnd(v) for k, v in o.items()}
    return o
json.dump(rnd(out), open(outp, 'w'), separators=(',', ':'))
print('ok', hq[0], '..', hq[-1], '|', qq[0], '..', qq[-1], '|', out['fy'])

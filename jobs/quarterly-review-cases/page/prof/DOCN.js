// SUP
DOCN: { file: 'qr/cases/DOCN.json', engine: 'qr/docn-engine.js', eng: () => window.__qcEngines && window.__qcEngines.DOCN, fs: 'DOCN-US', name: 'DigitalOcean' },
// PROF
PROF.DOCN = {
  unit: 'US$ m', cur: '$', big: ['$', 'bn'], ps: 1, shM: 1, psd: 2, valYears: ['FY26', 'FY27', 'FY28', 'FY29'],
  yrs: { sb: ['FY26', 'FY27', 'FY28', 'FY29'], vs: ['FY27', 'FY28'], ann: ['FY24', 'FY25', 'FY26', 'FY27', 'FY28', 'FY29'], qm: '4Q25A' },
  growthNote: 'Total revenue, R&D, G&A and current deferred revenue grow y/y on the same quarter a year earlier: type a year there and an even rate is solved for. Gross margin, S&M, CFO margin and capex are % of revenue. Net customer adds, buybacks and award shares are quarterly flows (a year is split evenly). Customers and ARPU are side lines; they do not feed revenue. ARR, AI ARR, NDR, RPO and the customer cohorts are reported history only.',
  DRV: {
    rev_g: { t: 'pct', lv: 'rev', g: 1 }, def_g: { t: 'pct', lv: 'st_def', g: 1 }, ltdef: { t: 'pct', lv: 'ltdef' },
    gm: { t: 'pct', lv: 'gm' }, sm_pct: { t: 'pct', lv: 'sm_pct' }, rd_g: { t: 'pct', lv: 'rd', g: 1 }, ga_g: { t: 'pct', lv: 'ga', g: 1 },
    cfo_m: { t: 'pct', lv: 'cfo_m' }, capex_pct: { t: 'pct', lv: 'capex_pct' }, tax: { t: 'pct', lv: 'tax_r' },
    adds: { t: 'num', lv: 'adds', flow: 1 }, arpu_g: { t: 'pct', lv: 'arpu', g: 1 },
    bb_amt: { t: 'num', lv: 'buyback', flow: 1 }, bb_px: { t: 'num', lv: 'bb_px' }, eso: { t: 'num', lv: 'eso', flow: 1 } },
  FIXED: ['tax', 'adds', 'arpu_g', 'bb_amt', 'bb_px', 'eso'],
  ROWS: [
    { g: 'Revenue and ARR' },
    { l: 'Total revenue', v: F('rev'), u: 'bn', cons: 'rev', c: 'tot' }, { l: 'Total revenue y/y', v: YY('rev'), u: 'p', ed: 'rev_g', c: 'sub' }, { l: 'Total revenue q/q', v: QQ('rev'), u: 'p', c: 'sub' },
    { l: 'Incremental revenue y/y', v: (r, P) => fin(r.rev) && P.ya && fin(P.ya.rev) ? r.rev - P.ya.rev : null, u: 'bn', c: 'sub' },
    { l: 'ARR (reported, period-end)', v: F('arr'), u: 'bn', cons: 'arr' }, { l: 'ARR y/y', v: YY('arr'), u: 'p', c: 'sub' },
    { l: 'Net new ARR (incremental ARR in the quarter)', v: F('nn_arr'), u: 'bn', cons: 'nn_arr' }, { l: 'Net new ARR y/y', v: YY('nn_arr'), u: 'p', c: 'sub' },
    { l: 'AI customer ARR (reported)', v: F('ai_arr'), u: 'bn' }, { l: 'AI customer ARR y/y', v: YY('ai_arr'), u: 'p', c: 'sub' },
    { l: 'AI customer ARR, % of ARR', v: F('ai_arr_pct'), u: 'p', c: 'sub' },
    { l: 'ARR from $1m+ customers', v: F('arr_1m'), u: 'bn' }, { l: '$1m+ customer ARR y/y', v: YY('arr_1m'), u: 'p', c: 'sub' }, { l: '$1m+ customer ARR, % of ARR', v: r => dv(r.arr_1m, r.arr), u: 'p', c: 'sub' },
    { l: 'ARR from $100k+ customers', v: F('arr_100k'), u: 'bn' }, { l: '$100k+ customer ARR y/y', v: YY('arr_100k'), u: 'p', c: 'sub' }, { l: '$100k+ customer ARR, % of ARR', v: r => dv(r.arr_100k, r.arr), u: 'p', c: 'sub' },
    { l: 'Revenue from $1m+ customers', v: F('rev_1m'), u: 'bn' }, SHR('$1m+ customers', 'rev_1m'),
    { g: 'Customers and retention' },
    { l: 'Net dollar retention (all customers, TTM)', v: F('ndr'), u: 'p', cons: 'ndr' },
    { l: 'Total customers (000s)', v: F('cust'), u: 'm1', cons: 'cust' }, { l: 'Net customer adds (000s)', v: F('adds'), u: 'm1', ed: 'adds', c: 'sub' }, { l: 'Total customers y/y', v: YY('cust'), u: 'p', c: 'sub' },
    { l: 'Higher-spend customers: Builders, Scalers, Scalers+ (000s)', v: F('hs_cust'), u: 'm1' }, { l: 'Higher-spend customers y/y', v: YY('hs_cust'), u: 'p', c: 'sub' },
    { l: 'Builders (000s)', v: F('builders'), u: 'm1', c: 'sub' }, { l: 'Scalers (000s)', v: F('scalers'), u: 'm1', c: 'sub' }, { l: 'Scalers+ (000s)', v: F('scalers_p'), u: 'm1', c: 'sub' },
    { l: 'Scalers+ revenue', v: F('sp_rev'), u: 'bn' }, { l: 'Scalers+ revenue y/y', v: YY('sp_rev'), u: 'p', c: 'sub' }, SHR('Scalers+', 'sp_rev'),
    { l: 'Digital-native enterprise customers', v: F('dne'), u: 'n' },
    { l: 'ARPU ($ a month)', v: F('arpu'), u: 'ps', cons: 'arpu' }, { l: 'ARPU y/y', v: YY('arpu'), u: 'p', ed: 'arpu_g', c: 'sub' },
    { g: 'Bookings and billings' },
    { l: 'Remaining performance obligations', v: F('rpo'), u: 'bn' }, { l: 'RPO y/y', v: YY('rpo'), u: 'p', c: 'sub' },
    { l: 'RPO due in the next 12 months', v: F('crpo'), u: 'bn' }, { l: 'Current RPO y/y', v: YY('crpo'), u: 'p', c: 'sub' },
    { l: 'Deferred revenue, current', v: F('st_def'), u: 'bn', cons: 'st_def' }, { l: 'Deferred revenue, current y/y', v: YY('st_def'), u: 'p', ed: 'def_g', c: 'sub' },
    { l: 'Deferred revenue, long-term % of current', v: F('ltdef'), u: 'p', ed: 'ltdef', c: 'sub' },
    { l: 'Total billings (revenue + change in deferred revenue)', v: F('billings'), u: 'bn', cons: 'billings' }, { l: 'Billings y/y', v: YY('billings'), u: 'p', c: 'sub' },
    { g: 'Margins and opex (non-GAAP)' },
    { l: 'Gross profit', v: F('gp'), u: 'bn' }, { l: 'Gross margin', v: F('gm'), u: 'p', ed: 'gm', cons: 'gm', c: 'tot' },
    { l: 'Sales and marketing', v: F('sm'), u: 'bn', cons: 'sm' }, { l: 'S&M, % of revenue', v: F('sm_pct'), u: 'p', ed: 'sm_pct', c: 'sub' },
    { l: 'Research and development', v: F('rd'), u: 'bn', cons: 'rd' }, { l: 'R&D y/y (on the same quarter a year earlier)', v: YY('rd'), u: 'p', ed: 'rd_g', c: 'sub' }, { l: 'R&D, % of revenue', v: F('rd_pct'), u: 'p', c: 'sub' },
    { l: 'General and administrative', v: F('ga'), u: 'bn', cons: 'ga' }, { l: 'G&A y/y (on the same quarter a year earlier)', v: YY('ga'), u: 'p', ed: 'ga_g', c: 'sub' }, { l: 'G&A, % of revenue', v: F('ga_pct'), u: 'p', c: 'sub' },
    { l: 'Opex (non-GAAP)', v: F('opex_ng'), u: 'bn' }, { l: 'Opex, % of revenue', v: F('opex_pct'), u: 'p', c: 'sub' },
    { l: 'Operating profit (non-GAAP)', v: F('op'), u: 'bn', cons: 'op', c: 'tot' }, { l: 'Operating margin', v: F('op_m'), u: 'p', cons: 'op_m', c: 'sub' },
    { l: 'Incremental operating margin y/y', v: (r, P) => P.ya && fin(r.op) && fin(P.ya.op) && fin(r.rev) && fin(P.ya.rev) && r.rev !== P.ya.rev ? (r.op - P.ya.op) / (r.rev - P.ya.rev) : null, u: 'p', c: 'sub' },
    { l: 'D&A', v: F('da'), u: 'bn' },
    { l: 'Adjusted EBITDA', v: F('ebitda'), u: 'bn', cons: 'ebitda', c: 'tot' }, { l: 'Adjusted EBITDA margin', v: F('ebitda_m'), u: 'p', cons: 'ebitda_m', c: 'sub' },
    { l: 'Stock-based compensation (held at the last quarter)', v: F('sbc'), u: 'bn' }, { l: 'SBC, % of revenue', v: F('sbc_pct'), u: 'p', c: 'sub' },
    { l: 'Operating profit (GAAP)', v: F('op_rep'), u: 'bn' }, { l: 'GAAP operating margin', v: F('op_rep_m'), u: 'p', c: 'sub' },
    { l: 'Non-GAAP less GAAP operating margin', v: F('gap_m'), u: 'pt', c: 'sub' },
    { g: 'EPS' },
    { l: 'Interest and other income', v: F('nonop'), u: 'bn' }, { l: 'Tax rate (non-GAAP)', v: F('tax_r'), u: 'p', ed: 'tax', c: 'sub' },
    { l: 'Net income (non-GAAP)', v: F('ni'), u: 'bn' }, { l: 'Diluted shares, non-GAAP incl. convertible notes (m)', v: F('shares'), u: 'm1' },
    { l: 'EPS (non-GAAP, $)', v: F('eps'), u: 'ps', cons: 'eps', c: 'tot' }, { l: 'EPS y/y', v: YY('eps'), u: 'p', c: 'sub' },
    { l: 'Net income (GAAP)', v: F('ni_rep'), u: 'bn' }, { l: 'EPS (GAAP, $; GAAP diluted shares)', v: F('eps_rep'), u: 'ps' },
    { g: 'Cash flow and capital' },
    { l: 'Operating cash flow', v: F('cfo'), u: 'bn', cons: 'cfo' }, { l: 'Operating cash flow margin', v: F('cfo_m'), u: 'p', ed: 'cfo_m', c: 'sub' },
    { l: 'Capex (excl. finance-lease equipment)', v: F('capex'), u: 'bn', cons: 'capex' }, { l: 'Capex, % of revenue', v: F('capex_pct'), u: 'p', ed: 'capex_pct', c: 'sub' },
    { l: 'Adjusted free cash flow', v: F('fcf'), u: 'bn', cons: 'fcf', c: 'tot' }, { l: 'Adjusted FCF margin', v: F('fcf_m'), u: 'p', cons: 'fcf_m', c: 'sub' },
    { l: 'Adjusted FCF per share ($; non-GAAP diluted shares)', v: F('fcfps'), u: 'ps' }, { l: 'Adjusted FCF less SBC', v: F('fcf_sbc'), u: 'bn' }, { l: 'Adjusted FCF less SBC, margin', v: F('fcf_sbc_m'), u: 'p', c: 'sub' },
    { l: 'Share repurchases', v: F('buyback'), u: 'bn', ed: 'bb_amt' }, { l: 'Repurchase price ($)', v: F('bb_px'), u: 'ps', ed: 'bb_px', c: 'sub' },
    { l: 'Shares repurchased (m)', v: F('sh_bb'), u: 'm1', c: 'sub' }, { l: 'Shares added from equity awards (m)', v: F('eso'), u: 'm1', ed: 'eso', c: 'sub' },
    { l: 'Net dilution: period-end diluted shares y/y', v: YY('sh_ye'), u: 'p', c: 'sub' },
    { g: 'Cash, debt and leverage (period-end)' },
    { l: 'Cash and investments', v: F('cash'), u: 'bn' }, { l: 'Debt (convertible notes; current = 2026 notes)', v: r => fin(r.debt) ? -r.debt : null, u: 'bn' },
    { l: 'Net cash (debt)', v: F('net_cash'), u: 'bn', c: 'tot' },
    { l: 'Net debt / adj. EBITDA (x; quarters annualized; negative = net cash)', v: r => fin(r.net_cash) && fin(r.ebitda) && r.ebitda > 0 ? -r.net_cash / (r.ebitda * (r.isFy ? 1 : 4)) : null, u: 'm1', c: 'sub' },
    { l: 'Net leverage, company-reported (x; incl. leases)', v: F('net_lev_rep'), u: 'm1', c: 'sub' },
    { l: 'Period-end diluted shares, non-GAAP (m)', v: F('sh_ye'), u: 'm1' }],
  SB: [['Total revenue ($bn)', r => r.rev / 1000, 'rev', 1e3, 2], ['Gross margin (non-GAAP)', r => r.gm, 'gm', null, 'p'], ['Adjusted EBITDA margin', r => r.ebitda_m, 'ebitda_m', null, 'p'],
    ['Operating margin (non-GAAP)', r => r.op_m, 'op_m', null, 'p'], ['EPS (non-GAAP, $)', r => r.eps, 'eps', 1, 2], ['Adjusted FCF ($bn)', r => r.fcf / 1000, 'fcf', 1e3, 2],
    ['Adjusted FCF margin', r => r.fcf_m, 'fcf_m', null, 'p'], ['Adjusted FCF per share ($)', r => r.fcfps, null, 1, 2], ['Capex, % of revenue', r => r.capex_pct, null, null, 'p'], ['Net cash ($bn)', r => r.net_cash / 1000, null, 1e3, 1]],
  hideDefault: { groups: [], extras: /book value|equity/i }, noPB: true, dropQrCons: /^consensus/i,
  hist(r) { r.stub = false; },
  post: () => ({}),
  derive(r) {
    r.gm = dv(r.gp, r.rev); r.op_m = dv(r.op, r.rev); r.ebitda_m = dv(r.ebitda, r.rev); r.opex_pct = dv(r.opex_ng, r.rev); r.sm_pct = dv(r.sm, r.rev); r.rd_pct = dv(r.rd, r.rev); r.ga_pct = dv(r.ga, r.rev);
    r.capex_pct = dv(r.capex, r.rev); r.cfo_m = dv(r.cfo, r.rev); r.fcf_m = dv(r.fcf, r.rev); r.sbc_pct = dv(r.sbc, r.rev); r.op_rep_m = dv(r.op_rep, r.rev);
    r.fcf_sbc = fin(r.fcf) && fin(r.sbc) ? r.fcf - r.sbc : null; r.fcf_sbc_m = dv(r.fcf_sbc, r.rev);
    r.nonop = fin(r.pre_ng) && fin(r.op) ? r.pre_ng - r.op : null; r.tax_r = dv(r.pf_tax_amt, r.pre_ng);
    r.eps = fin(r.eps) && !r.isFy && !fin(r.ni) ? r.eps : dv(r.ni, r.shares); r.eps_rep = fin(r.eps_rep) && !r.isFy ? r.eps_rep : dv(r.ni_rep, r.dil || r.shares); if (!r.isFy) r.fcfps = dv(r.fcf, r.shares);
    r.ltdef = dv(r.lt_def, r.st_def); r.intang_t = sum(r.gw, r.intang);
    r.gap_m = fin(r.op_m) && fin(r.op_rep_m) ? r.op_m - r.op_rep_m : null;
    if (!fin(r.debt)) r.debt = sum(r.cur_debt, r.lt_debt);
  },
  FLOWS: ['rev', 'nn_arr', 'rev_1m', 'rev_100k', 'sp_rev', 'adds', 'billings', 'gp', 'gp_rep', 'cogs', 'sm', 'ga', 'rd', 'opex_ng', 'op', 'op_rep', 'sbc', 'da', 'ebitda',
    'int_inc', 'int_exp', 'oth_inc', 'pre_ng', 'pf_tax_amt', 'ni', 'ni_rep', 'cfo', 'capex', 'fcf', 'buyback', 'sh_bb', 'eso'],
  STOCKS: ['arr', 'ai_arr', 'ai_arr_pct', 'arr_1m', 'arr_100k', 'ndr', 'cust', 'hs_cust', 'builders', 'scalers', 'scalers_p', 'dne', 'arpu', 'rpo', 'crpo', 'st_def', 'lt_def',
    'net_lev_rep', 'cash', 'cash0', 'corp_inv', 'equity', 'ppe', 'gw', 'intang', 'ar', 'ap', 'oca', 'olta', 'ocl_c', 'oth_liab', 'cur_debt', 'lt_debt', 'debt', 'sh_eop', 'basic'],
  agg(r, qs) {
    r.dil = qs.every(x => fin(x.dil)) ? qs.reduce((a, x) => a + x.dil, 0) / 4 : null;
    r.bb_px = fin(r.sh_bb) && r.sh_bb > 0 ? r.buyback / r.sh_bb : qs.every(x => fin(x.bb_px)) ? qs.reduce((a, x) => a + x.bb_px, 0) / 4 : null;
    if (!qs.every(x => fin(x.eso))) r.eso = null;
    if (!qs.every(x => fin(x.nn_arr))) r.nn_arr = null;
    r.arpu = qs.every(x => fin(x.arpu)) ? qs.reduce((a, x) => a + x.arpu, 0) / 4 : null;   // ARPU: average of the year's months
  },
  place(t) {
    if (/fcf|free cash|cash flow|capex|lease|buyback|repurchas/.test(t)) return 'Cash flow and capital';
    if (/convert|debt|leverage|balance sheet|\batm\b/.test(t)) return 'Cash, debt and leverage (period-end)';
    if (/ebitda|gross|opex|operating|s&m|r&d|g&a|expense|sbc|margin/.test(t)) return 'Margins and opex (non-GAAP)';
    if (/billing|rpo|deferred/.test(t)) return 'Bookings and billings';
    if (/retention|ndr|customer|scaler|builder|arpu|capacity|\bmw\b/.test(t)) return 'Customers and retention';
    if (/eps|net income|share count|diluted/.test(t)) return 'EPS';
    if (/revenue|arr|\bai\b|outlook|results|guide|segment/.test(t)) return 'Revenue and ARR'; return '_end';
  },
  src: I => `Every case is recalculated with the model's own formulas: the saved base case matches the model every quarter, and the upside and downside match the Summary sheet's FY26-FY27 revenue, EPS and FCF per share (${I.meta.check || 'checked at build'}). The model's base case sets revenue, gross margin and opex at Visible Alpha consensus. Its non-GAAP operating profit keeps SBC in cost of revenue (about $1m a quarter) as a cost. Capex excludes equipment funded by finance leases (the $785m lease facility); the model has no lease line. FCF per share here uses non-GAAP diluted shares including the convertible notes (the model's Summary uses GAAP diluted shares, about 7% fewer). ARR, AI ARR, NDR, RPO and customer cohorts are reported history only. Consensus: Visible Alpha, as pulled in the model's VA sheet. Net cash counts cash and corporate investments less all debt (convertible notes).`,
  pdfFoot: 'consensus Visible Alpha (in the model)' };

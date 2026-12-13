// SUP
DDOG: { file: 'qr/cases/DDOG.json', engine: 'qr/ddog-engine.js', eng: () => window.__qcEngines && window.__qcEngines.DDOG, fs: 'DDOG-US', name: 'Datadog' },
// PROF
PROF.DDOG = {
  unit: 'US$ m', cur: '$', big: ['$', 'bn'], ps: 1, shM: 1, psd: 2, valYears: ['FY26', 'FY27', 'FY28', 'FY29'],
  yrs: { sb: ['FY26', 'FY27', 'FY28', 'FY29'], vs: ['FY26', 'FY27', 'FY28'], ann: ['FY24', 'FY25', 'FY26', 'FY27', 'FY28', 'FY29'], qm: '1Q25A' },
  growthNote: 'Revenue = NRR x revenue a year earlier (expansion) + net new customers x revenue per new customer (new accounts). Net adds, revenue per new customer and non-GAAP R&D, S&M and G&A grow y/y on the same quarter a year earlier: type a year on net adds or an opex line and an even rate is solved for. CFO margin: in 4Q26-4Q28 the model sets it to the operating margin plus last year\'s CFO-less-operating-margin gap, less 1-2pts; a typed value overrides that.',
  DRV: {
    nrr: { t: 'pct', lv: 'nrr' }, adds_g: { t: 'pct', lv: 'adds', g: 1 }, rpn_g: { t: 'pct', lv: 'rpn_g' }, def_mult: { t: 'pct', lv: 'def_mult' },
    gm: { t: 'pct', lv: 'gm' }, rd_g: { t: 'pct', lv: 'rd', g: 1 }, sm_g: { t: 'pct', lv: 'sm', g: 1 }, ga_g: { t: 'pct', lv: 'ga', g: 1 },
    cfo_m: { t: 'pct', lv: 'cfo_m' }, capex_pct: { t: 'pct', lv: 'capex_pct' }, capsw_pct: { t: 'pct', lv: 'capsw_pct' }, pf_tax: { t: 'pct', lv: 'pf_tax_r' },
    bb_amt: { t: 'num', lv: 'buyback', flow: 1 }, bb_px: { t: 'num', lv: 'bb_px' }, eso: { t: 'num', lv: 'eso', flow: 1 } },
  FIXED: ['bb_amt', 'bb_px', 'eso', 'pf_tax', 'capsw_pct'],
  ROWS: [
    { g: 'Revenue build' },
    { l: 'Total revenue', v: F('rev'), u: 'bn', cons: 'rev', c: 'tot' }, { l: 'Total revenue y/y', v: YY('rev'), u: 'p', c: 'sub' }, { l: 'Total revenue q/q', v: QQ('rev'), u: 'p', c: 'sub' },
    { l: 'Net revenue retention (model est.; company TTM low 120s)', v: F('nrr'), u: 'p', ed: 'nrr' },
    { l: 'Expansion revenue (NRR x revenue a year earlier)', v: F('expansion'), u: 'bn', cons: 'expansion', c: 'sub' }, { l: 'Expansion revenue y/y', v: YY('expansion'), u: 'p', c: 'sub' },
    { l: 'New-account revenue', v: F('new_rev'), u: 'bn', c: 'sub' },
    { l: 'Net new customers', v: F('adds'), u: 'n' }, { l: 'Net new customers y/y (same quarter a year earlier)', v: YY('adds'), u: 'p', ed: 'adds_g', c: 'sub' },
    { l: 'Total customers', v: F('cust'), u: 'n' }, { l: 'Total customers y/y', v: YY('cust'), u: 'p', c: 'sub' },
    { l: 'Revenue per new customer ($k)', v: F('rpn'), u: 'n' },
    { l: 'Revenue per new customer y/y', v: (r, P) => P.q && fin(r.rpn_g) && Math.abs(r.rpn_g) > 2 ? 'nm' : r.rpn_g, u: 'p', ed: 'rpn_g', c: 'sub' },
    { l: 'Revenue per customer ($k, quarterly, on average customers)', v: F('arpc'), u: 'm1' },
    { g: 'Customers and AI (reported)' },
    { l: 'Customers with $100k+ ARR', v: F('cust_100k'), u: 'n' }, { l: '$100k+ customers y/y', v: YY('cust_100k'), u: 'p', c: 'sub' },
    { l: '$100k+ customers, % of ARR', v: F('arr_100k_pct'), u: 'p', c: 'sub' },
    { l: 'Customers with $1m+ ARR (annual disclosure)', v: F('cust_1m'), u: 'n' }, { l: 'Customers with $10m+ ARR (annual disclosure)', v: F('cust_10m'), u: 'n' },
    { l: 'AI-native customers, % of revenue', v: F('ai_arr_pct'), u: 'p' },
    { l: 'AI-native revenue (annualized, model est.)', v: F('ai_arr'), u: 'bn' }, { l: 'AI-native revenue y/y', v: YY('ai_arr'), u: 'p', c: 'sub' },
    { l: 'Revenue ex AI-native y/y', v: F('nonai_g'), u: 'p' },
    { l: 'ARR (model est.)', v: F('arr'), u: 'bn' }, { l: 'ARR y/y', v: YY('arr'), u: 'p', c: 'sub' }, { l: 'Net new ARR', v: F('nn_arr'), u: 'bn', c: 'sub' },
    { g: 'Platform attach (share of customers)' },
    { l: 'Using 2+ products', v: F('att2'), u: 'p' }, { l: 'Using 4+ products', v: F('att4'), u: 'p' }, { l: 'Using 6+ products', v: F('att6'), u: 'p' },
    { l: 'Using 8+ products', v: F('att8'), u: 'p' }, { l: 'Using 10+ products', v: F('att10'), u: 'p' },
    { g: 'Bookings and billings' },
    { l: 'Remaining performance obligations', v: F('rpo'), u: 'bn' }, { l: 'RPO y/y', v: YY('rpo'), u: 'p', c: 'sub' },
    { l: 'RPO bookings (revenue + change in RPO)', v: F('rpo_bk'), u: 'bn' }, { l: 'RPO bookings y/y', v: YY('rpo_bk'), u: 'p', c: 'sub' },
    { l: 'Current RPO y/y (reported)', v: F('crpo_g'), u: 'p' },
    { l: 'Deferred revenue, current', v: F('st_def'), u: 'bn' }, { l: 'Current deferred revenue, % of quarterly revenue', v: F('def_mult'), u: 'p', ed: 'def_mult', c: 'sub' },
    { l: 'Current billings (revenue + change in current deferred)', v: F('st_bill'), u: 'bn', cons: 'st_bill' }, { l: 'Current billings y/y', v: YY('st_bill'), u: 'p', c: 'sub' },
    { l: 'Total billings', v: F('billings'), u: 'bn', cons: 'billings' }, { l: 'Total billings y/y', v: YY('billings'), u: 'p', c: 'sub' },
    { g: 'Revenue by region (reported)' },
    { l: 'North America', v: F('rev_na'), u: 'bn' }, { l: 'North America y/y', v: YY('rev_na'), u: 'p', c: 'sub' }, SHR('North America', 'rev_na'),
    { l: 'International', v: F('rev_intl'), u: 'bn' }, { l: 'International y/y', v: YY('rev_intl'), u: 'p', c: 'sub' }, SHR('International', 'rev_intl'),
    { g: 'Margins and opex (non-GAAP)' },
    { l: 'Gross profit', v: F('gp'), u: 'bn', cons: 'gp' }, { l: 'Gross margin', v: F('gm'), u: 'p', ed: 'gm', cons: 'gm', c: 'tot' },
    { l: 'Research and development', v: F('rd'), u: 'bn', cons: 'rd' }, { l: 'R&D y/y (same quarter a year earlier)', v: YY('rd'), u: 'p', ed: 'rd_g', c: 'sub' }, { l: 'R&D, % of revenue', v: F('rd_pct'), u: 'p', c: 'sub' },
    { l: 'Sales and marketing', v: F('sm'), u: 'bn', cons: 'sm' }, { l: 'S&M y/y (same quarter a year earlier)', v: YY('sm'), u: 'p', ed: 'sm_g', c: 'sub' }, { l: 'S&M, % of revenue', v: F('sm_pct'), u: 'p', c: 'sub' },
    { l: 'General and administrative', v: F('ga'), u: 'bn', cons: 'ga' }, { l: 'G&A y/y (same quarter a year earlier)', v: YY('ga'), u: 'p', ed: 'ga_g', c: 'sub' }, { l: 'G&A, % of revenue', v: F('ga_pct'), u: 'p', c: 'sub' },
    { l: 'Opex (non-GAAP)', v: F('opex_ng'), u: 'bn' }, { l: 'Opex y/y', v: YY('opex_ng'), u: 'p', c: 'sub' }, { l: 'Opex, % of revenue', v: F('opex_pct'), u: 'p', c: 'sub' },
    { l: 'Operating profit (non-GAAP)', v: F('op'), u: 'bn', cons: 'op', c: 'tot' }, { l: 'Operating margin', v: F('op_m'), u: 'p', cons: 'op_m', c: 'sub' },
    { l: 'Incremental operating margin y/y', v: (r, P) => P.ya && fin(r.op) && fin(P.ya.op) && fin(r.rev) && fin(P.ya.rev) && r.rev !== P.ya.rev ? (r.op - P.ya.op) / (r.rev - P.ya.rev) : null, u: 'p', c: 'sub' },
    { l: 'Stock-based compensation (held at the last quarter)', v: F('sbc'), u: 'bn' }, { l: 'SBC, % of revenue', v: F('sbc_pct'), u: 'p', c: 'sub' },
    { l: 'Operating profit (GAAP)', v: F('op_rep'), u: 'bn' }, { l: 'GAAP operating margin', v: F('op_rep_m'), u: 'p', c: 'sub' },
    { l: 'Non-GAAP less GAAP operating margin', v: F('gap_m'), u: 'pt', c: 'sub' },
    { l: 'D&A', v: F('da'), u: 'bn' }, { l: 'EBITDA (non-GAAP)', v: F('ebitda'), u: 'bn', cons: 'ebitda' },
    { g: 'EPS' },
    { l: 'Interest and other income', v: F('nonop'), u: 'bn' }, { l: 'Tax rate (non-GAAP)', v: F('pf_tax_r'), u: 'p', ed: 'pf_tax', c: 'sub' },
    { l: 'Net income (non-GAAP)', v: F('ni'), u: 'bn', cons: 'ni' }, { l: 'Diluted shares, non-GAAP (m)', v: F('shares'), u: 'm1', cons: 'shares' },
    { l: 'EPS (non-GAAP, $)', v: F('eps'), u: 'ps', cons: 'eps', c: 'tot' }, { l: 'EPS y/y', v: YY('eps'), u: 'p', c: 'sub' },
    { l: 'Net income (GAAP)', v: F('ni_rep'), u: 'bn' }, { l: 'EPS (GAAP, $)', v: F('eps_rep'), u: 'ps' },
    { g: 'Cash flow and capital return' },
    { l: 'Operating cash flow', v: F('cfo'), u: 'bn', cons: 'cfo' }, { l: 'Operating cash flow margin', v: F('cfo_m'), u: 'p', ed: 'cfo_m', c: 'sub' },
    { l: 'CFO margin less non-GAAP operating margin', v: F('sp'), u: 'pt', c: 'sub' },
    { l: 'Capex (PP&E)', v: F('capex'), u: 'bn', cons: 'capex' }, { l: 'Capex, % of revenue', v: F('capex_pct'), u: 'p', ed: 'capex_pct', c: 'sub' },
    { l: 'Capitalized software', v: F('capsw'), u: 'bn' }, { l: 'Capitalized software, % of revenue', v: F('capsw_pct'), u: 'p', ed: 'capsw_pct', c: 'sub' },
    { l: 'Capex + capitalized software, % of revenue (FY26 guide 3-4%)', v: F('capx_all_pct'), u: 'p', c: 'sub' },
    { l: 'Free cash flow', v: F('fcf'), u: 'bn', cons: 'fcf', c: 'tot' }, { l: 'FCF margin', v: F('fcf_m'), u: 'p', c: 'sub' },
    { l: 'FCF per share ($)', v: F('fcfps'), u: 'ps', cons: 'fcfps' }, { l: 'FCF less SBC', v: F('fcf_sbc'), u: 'bn' }, { l: 'FCF less SBC, margin', v: F('fcf_sbc_m'), u: 'p', c: 'sub' },
    { l: 'Share repurchases (switched off in the model)', v: F('buyback'), u: 'bn', ed: 'bb_amt' }, { l: 'Repurchase price ($)', v: F('bb_px'), u: 'ps', ed: 'bb_px', c: 'sub' },
    { l: 'Shares repurchased (m)', v: F('sh_bb'), u: 'm1', c: 'sub' }, { l: 'Shares added from equity awards (m)', v: F('eso'), u: 'm1', ed: 'eso', c: 'sub' },
    { l: 'Net dilution: period-end diluted shares y/y', v: YY('sh_ye'), u: 'p', c: 'sub' },
    { g: 'Cash and debt (period-end)' },
    { l: 'Cash and marketable securities', v: F('cash'), u: 'bn' }, { l: 'Convertible notes', v: r => fin(r.debt) ? -r.debt : null, u: 'bn' },
    { l: 'Net cash', v: F('net_cash'), u: 'bn', c: 'tot' }, { l: 'Period-end diluted shares (m)', v: F('sh_ye'), u: 'm1' }],
  SB: [['Total revenue ($bn)', r => r.rev / 1000, 'rev', 1e3, 2], ['Gross margin (non-GAAP)', r => r.gm, 'gm', null, 'p'], ['Operating margin (non-GAAP)', r => r.op_m, 'op_m', null, 'p'],
    ['EPS (non-GAAP, $)', r => r.eps, 'eps', 1, 2], ['Free cash flow ($bn)', r => r.fcf / 1000, 'fcf', 1e3, 2], ['FCF margin', r => r.fcf_m, null, null, 'p'],
    ['FCF per share ($)', r => r.fcfps, 'fcfps', 1, 2], ['Net cash ($bn)', r => r.net_cash / 1000, null, 1e3, 1]],
  hideDefault: { groups: [], extras: /book value|equity/i }, noPB: true, dropQrCons: /^consensus/i,
  hist(r) { r.stub = false; },
  post: () => ({}),
  derive(r) {
    r.gm = dv(r.gp, r.rev); r.op_m = dv(r.op, r.rev); r.opex_pct = dv(r.opex_ng, r.rev); r.sm_pct = dv(r.sm, r.rev); r.rd_pct = dv(r.rd, r.rev); r.ga_pct = dv(r.ga, r.rev);
    r.capex_pct = dv(r.capex, r.rev); r.capsw_pct = dv(r.capsw, r.rev); r.capx_all_pct = fin(r.capex) && fin(r.capsw) ? dv(r.capex + r.capsw, r.rev) : null;
    r.cfo_m = dv(r.cfo, r.rev); r.sp = fin(r.cfo_m) && fin(r.op_m) ? r.cfo_m - r.op_m : null; r.fcf_m = dv(r.fcf, r.rev); r.sbc_pct = dv(r.sbc, r.rev); r.op_rep_m = dv(r.op_rep, r.rev);
    r.fcf_sbc = fin(r.fcf) && fin(r.sbc) ? r.fcf - r.sbc : null; r.fcf_sbc_m = dv(r.fcf_sbc, r.rev);
    r.nonop = fin(r.pre_ng) && fin(r.op) ? r.pre_ng - r.op : null; r.pf_tax_r = dv(r.pf_tax_amt, r.pre_ng);
    r.eps = fin(r.eps) && !r.isFy && !fin(r.ni) ? r.eps : dv(r.ni, r.shares); r.eps_rep = dv(r.ni_rep, r.shares); if (!r.isFy) { r.fcfps = dv(r.fcf, r.shares); r.def_mult = dv(r.st_def, r.rev); }
    r.intang_t = sum(r.gw, r.intang); r.gap_m = fin(r.op_m) && fin(r.op_rep_m) ? r.op_m - r.op_rep_m : null;
    if (!fin(r.cash)) r.cash = sum(r.cash0, r.sec);
    if (!fin(r.debt)) r.debt = sum(r.cur_debt, r.lt_debt);
  },
  FLOWS: ['rev', 'expansion', 'new_rev', 'adds', 'st_bill', 'billings', 'rpo_bk', 'rev_na', 'rev_intl', 'gp', 'gp_rep', 'cogs', 'rd', 'sm', 'ga', 'opex_ng', 'op', 'op_rep', 'sbc', 'da', 'ebitda',
    'int_inc', 'int_exp', 'oth', 'ebt', 'tax_amt', 'pre_ng', 'pf_tax_amt', 'ni', 'ni_rep', 'cfo', 'capex', 'capsw', 'fcf', 'buyback', 'sh_bb', 'eso', 'nn_arr'],
  STOCKS: ['nrr', 'cust', 'rpn', 'cust_100k', 'arr_100k_pct', 'cust_1m', 'cust_10m', 'ai_arr_pct', 'ai_arr', 'arr', 'att2', 'att4', 'att6', 'att8', 'att10', 'rpo', 'crpo_g',
    'st_def', 'lt_def', 'def_mult', 'cash', 'cash0', 'sec', 'equity', 'ppe', 'gw', 'intang', 'ar', 'ap', 'cur_debt', 'lt_debt', 'debt', 'sh_eop'],
  agg(r, qs) {
    r.rpn_g = qs.every(x => fin(x.rpn_g) && Math.abs(x.rpn_g) <= 2) ? qs.reduce((a, x) => a + x.rpn_g, 0) / 4 : null;
    r.nonai_g = null;
    r.bb_px = fin(r.sh_bb) && r.sh_bb > 0 ? r.buyback / r.sh_bb : qs.every(x => fin(x.bb_px)) ? qs.reduce((a, x) => a + x.bb_px, 0) / 4 : null;
    if (!qs.every(x => fin(x.eso))) r.eso = null;
  },
  place(t) {
    if (/gross/.test(t)) return 'Margins and opex (non-GAAP)';
    if (/fcf|free cash|cash flow|capex|buyback|repurchas/.test(t)) return 'Cash flow and capital return';
    if (/billing|rpo|deferred/.test(t)) return 'Bookings and billings';
    if (/\bai\b|ai-native|largest|\$100k|\$1m|attach|product/.test(t)) return 'Customers and AI (reported)';
    if (/retention|nrr|customer|usage|optimi|net new/.test(t)) return 'Revenue build';
    if (/eps|net income/.test(t)) return 'EPS';
    if (/opex|operating|ebit|margin|s&m|r&d|g&a|expense|sbc|headcount|hiring/.test(t)) return 'Margins and opex (non-GAAP)';
    if (/revenue|region|international|guide/.test(t)) return 'Revenue build'; return '_end';
  },
  src: I => `Every case is recalculated with the model's own formulas: the saved base case matches the model to within $0.01m every quarter, and the upside and downside match the Summary sheet's FY26-FY29 revenue, EPS and FCF per share (${I.meta.check || 'checked at build'}). Analyst downside CFO margin is the model's row as typed (1.5-6% of revenue in three quarters a year), so downside FCF is not meaningful. Customer, AI, attach, RPO and region lines are reported only. Consensus: Visible Alpha, as pasted in the model's VA Consensus sheet (3Q26 there is the pre-print consensus). Net cash counts cash and marketable securities less the convertible notes.`,
  pdfFoot: 'consensus Visible Alpha (in the model)' };

// SUP
QLYS: { file: 'qr/cases/QLYS.json', engine: 'qr/qlys-engine.js', eng: () => window.__qcEngines && window.__qcEngines.QLYS, fs: 'QLYS-US', name: 'Qualys' },
// PROF
PROF.QLYS = {
  unit: 'US$ m', cur: '$', big: ['$', 'bn'], ps: 1, shM: 1, psd: 2, valYears: ['FY26', 'FY27', 'FY28', 'FY29'],
  yrs: { sb: ['FY26', 'FY27', 'FY28', 'FY29'], vs: ['FY26', 'FY27'], ann: ['FY24', 'FY25', 'FY26', 'FY27', 'FY28', 'FY29'], qm: '4Q25A' },
  growthNote: 'Revenue = direct + partner (channel), each growing y/y on the same quarter a year earlier; current deferred revenue, G&A and R&D also grow y/y: type a year there and an even rate is solved for. Buybacks are a quarterly flow (a year is split evenly).',
  DRV: {
    direct_g: { t: 'pct', lv: 'direct', g: 1 }, partner_g: { t: 'pct', lv: 'partner', g: 1 }, stdef_g: { t: 'pct', lv: 'st_def', g: 1 }, ltdef: { t: 'pct', lv: 'ltdef' },
    gm: { t: 'pct', lv: 'gm' }, sm_pct: { t: 'pct', lv: 'sm_pct' }, ga_g: { t: 'pct', lv: 'ga', g: 1 }, rd_g: { t: 'pct', lv: 'rd', g: 1 },
    cfo_m: { t: 'pct', lv: 'cfo_m' }, capex_pct: { t: 'pct', lv: 'capex_pct' }, pf_tax: { t: 'pct', lv: 'pf_tax_r' },
    bb_amt: { t: 'num', lv: 'buyback', flow: 1 }, bb_px: { t: 'num', lv: 'bb_px' } },
  FIXED: ['bb_amt', 'bb_px', 'pf_tax'],
  ROWS: [
    { g: 'Revenue and channel' },
    { l: 'Total revenue', v: F('rev'), u: 'bn', cons: 'rev', c: 'tot' }, { l: 'Total revenue y/y', v: YY('rev'), u: 'p', c: 'sub' }, { l: 'Total revenue q/q', v: QQ('rev'), u: 'p', c: 'sub' },
    { l: 'Partner (channel) revenue', v: F('partner'), u: 'bn', cons: 'partner' }, { l: 'Partner revenue y/y', v: YY('partner'), u: 'p', ed: 'partner_g', c: 'sub' }, SHR('Partner', 'partner'),
    { l: 'Direct revenue', v: F('direct'), u: 'bn', cons: 'direct' }, { l: 'Direct revenue y/y', v: YY('direct'), u: 'p', ed: 'direct_g', c: 'sub' },
    { l: 'United States (reported)', v: F('rev_us'), u: 'bn', cons: 'rev_us' }, { l: 'United States y/y', v: YY('rev_us'), u: 'p', c: 'sub' },
    { l: 'International (reported)', v: F('rev_intl'), u: 'bn', cons: 'rev_intl' }, { l: 'International y/y', v: YY('rev_intl'), u: 'p', c: 'sub' }, SHR('International', 'rev_intl'),
    { g: 'Customers and retention' },
    { l: 'Net dollar expansion rate (reported)', v: F('nrr'), u: 'p', cons: 'nrr' }, { l: 'Net dollar expansion, ETM/CSAM customers (reported)', v: F('nrr_etm'), u: 'p', c: 'sub' },
    { l: 'Customers spending > $500k (LTM, reported)', v: F('cust_500k'), u: 'n', cons: 'cust_500k' }, { l: 'Customers > $500k y/y', v: YY('cust_500k'), u: 'p', c: 'sub' },
    { l: 'ARR (Visible Alpha actuals)', v: F('arr'), u: 'bn', cons: 'arr' }, { l: 'ARR y/y', v: YY('arr'), u: 'p', c: 'sub' },
    { l: 'ETM / CSAM, % of LTM bookings (reported)', v: F('bk_etm'), u: 'p' }, { l: 'Patch management, % of LTM bookings', v: F('bk_patch'), u: 'p', c: 'sub' },
    { l: 'TotalCloud, % of LTM bookings', v: F('bk_tc'), u: 'p', c: 'sub' },
    { g: 'Billings and deferred revenue' },
    { l: 'Calculated current billings (revenue + change in current deferred)', v: F('ccb'), u: 'bn', cons: 'ccb', c: 'tot' }, { l: 'Current billings y/y', v: YY('ccb'), u: 'p', c: 'sub' },
    { l: 'Total billings (incl. long-term deferred)', v: F('billings'), u: 'bn', cons: 'billings' }, { l: 'Total billings y/y', v: YY('billings'), u: 'p', c: 'sub' },
    { l: 'Deferred revenue, current', v: F('st_def'), u: 'bn' }, { l: 'Current deferred revenue y/y (on the same quarter a year earlier)', v: YY('st_def'), u: 'p', ed: 'stdef_g', c: 'sub' },
    { l: 'Deferred revenue, long-term % of current', v: F('ltdef'), u: 'p', ed: 'ltdef', c: 'sub' },
    { l: 'Remaining performance obligations (reported)', v: F('rpo'), u: 'bn' }, { l: 'RPO y/y', v: YY('rpo'), u: 'p', c: 'sub' },
    { l: 'RPO bookings (revenue + change in RPO)', v: F('rpo_bk'), u: 'bn' }, { l: 'RPO bookings y/y', v: YY('rpo_bk'), u: 'p', c: 'sub' },
    { g: 'Margins and opex (non-GAAP)' },
    { l: 'Gross profit', v: F('gp'), u: 'bn', cons: 'gp' }, { l: 'Gross margin', v: F('gm'), u: 'p', ed: 'gm', cons: 'gm', c: 'tot' },
    { l: 'Sales and marketing', v: F('sm'), u: 'bn', cons: 'sm' }, { l: 'S&M, % of revenue', v: F('sm_pct'), u: 'p', ed: 'sm_pct', c: 'sub' }, { l: 'S&M y/y', v: YY('sm'), u: 'p', c: 'sub' },
    { l: 'Research and development', v: F('rd'), u: 'bn', cons: 'rd' }, { l: 'R&D y/y (on the same quarter a year earlier)', v: YY('rd'), u: 'p', ed: 'rd_g', c: 'sub' }, { l: 'R&D, % of revenue', v: F('rd_pct'), u: 'p', c: 'sub' },
    { l: 'General and administrative', v: F('ga'), u: 'bn', cons: 'ga' }, { l: 'G&A y/y (on the same quarter a year earlier)', v: YY('ga'), u: 'p', ed: 'ga_g', c: 'sub' }, { l: 'G&A, % of revenue', v: F('ga_pct'), u: 'p', c: 'sub' },
    { l: 'Opex (non-GAAP)', v: F('opex_ng'), u: 'bn' }, { l: 'Opex y/y', v: YY('opex_ng'), u: 'p', c: 'sub' },
    { l: 'Headcount (period-end, reported)', v: F('hc'), u: 'n' }, { l: 'Headcount y/y', v: YY('hc'), u: 'p', c: 'sub' },
    { l: 'Operating profit (non-GAAP)', v: F('op'), u: 'bn', cons: 'op', c: 'tot' }, { l: 'Operating margin', v: F('op_m'), u: 'p', cons: 'op_m', c: 'sub' },
    { l: 'Adjusted EBITDA', v: F('ebitda'), u: 'bn', c: 'tot' }, { l: 'Adjusted EBITDA margin', v: F('ebitda_m'), u: 'p', c: 'sub' },
    { l: 'Stock-based compensation (held at the last quarter)', v: F('sbc'), u: 'bn' }, { l: 'SBC, % of revenue', v: F('sbc_pct'), u: 'p', c: 'sub' },
    { l: 'Operating profit (GAAP)', v: F('op_rep'), u: 'bn' }, { l: 'GAAP operating margin', v: F('op_rep_m'), u: 'p', c: 'sub' },
    { l: 'Non-GAAP less GAAP operating margin', v: F('gap_m'), u: 'pt', c: 'sub' },
    { g: 'EPS' },
    { l: 'Interest income', v: F('nonop'), u: 'bn' }, { l: 'Tax rate (non-GAAP)', v: F('pf_tax_r'), u: 'p', ed: 'pf_tax', c: 'sub' },
    { l: 'Net income (non-GAAP)', v: F('ni'), u: 'bn', cons: 'ni' }, { l: 'Diluted shares (m)', v: F('shares'), u: 'm1', cons: 'shares' },
    { l: 'EPS (non-GAAP, $)', v: F('eps'), u: 'ps', cons: 'eps', c: 'tot' }, { l: 'EPS y/y', v: YY('eps'), u: 'p', c: 'sub' },
    { l: 'Net income (GAAP)', v: F('ni_rep'), u: 'bn' }, { l: 'EPS (GAAP, $)', v: F('eps_rep'), u: 'ps' },
    { g: 'Cash flow and capital return' },
    { l: 'Operating cash flow', v: F('cfo'), u: 'bn', cons: 'cfo' }, { l: 'Operating cash flow margin', v: F('cfo_m'), u: 'p', ed: 'cfo_m', c: 'sub' },
    { l: 'Capex', v: F('capex'), u: 'bn', cons: 'capex' }, { l: 'Capex, % of revenue', v: F('capex_pct'), u: 'p', ed: 'capex_pct', c: 'sub' },
    { l: 'Free cash flow', v: F('fcf'), u: 'bn', cons: 'fcf', c: 'tot' }, { l: 'FCF margin', v: F('fcf_m'), u: 'p', c: 'sub' }, { l: 'FCF y/y', v: YY('fcf'), u: 'p', c: 'sub' },
    { l: 'FCF per share ($)', v: F('fcfps'), u: 'ps' }, { l: 'FCF less SBC', v: F('fcf_sbc'), u: 'bn' }, { l: 'FCF less SBC, margin', v: F('fcf_sbc_m'), u: 'p', c: 'sub' },
    { l: 'Share repurchases', v: F('buyback'), u: 'bn', ed: 'bb_amt' }, { l: 'Repurchases, % of FCF', v: F('bb_fcf'), u: 'p', c: 'sub' },
    { l: 'Repurchase price ($)', v: F('bb_px'), u: 'ps', ed: 'bb_px', c: 'sub' }, { l: 'Shares repurchased (m)', v: F('sh_bb'), u: 'm1', c: 'sub' },
    { l: 'Net dilution: period-end diluted shares y/y', v: YY('sh_ye'), u: 'p', c: 'sub' },
    { g: 'Cash (period-end)' },
    { l: 'Cash and short-term investments', v: F('cash'), u: 'bn' }, { l: 'Debt', v: r => fin(r.debt) ? -r.debt : null, u: 'bn' },
    { l: 'Net cash', v: F('net_cash'), u: 'bn', c: 'tot' }, { l: 'Period-end diluted shares (m)', v: F('sh_ye'), u: 'm1' }],
  SB: [['Total revenue ($m)', r => r.rev, 'rev', 1, 0], ['Partner revenue, % of revenue', r => r.partner_sh, null, null, 'p'], ['Current billings ($m)', r => r.ccb, 'ccb', 1, 0],
    ['Gross margin (non-GAAP)', r => r.gm, 'gm', null, 'p'], ['Operating margin (non-GAAP)', r => r.op_m, 'op_m', null, 'p'], ['Adjusted EBITDA margin', r => r.ebitda_m, null, null, 'p'],
    ['EPS (non-GAAP, $)', r => r.eps, 'eps', 1, 2], ['Free cash flow ($m)', r => r.fcf, 'fcf', 1, 0], ['FCF per share ($)', r => r.fcfps, null, 1, 2], ['Net cash ($m)', r => r.net_cash, null, 1, 0]],
  hideDefault: { groups: [], extras: /book value|equity/i }, noPB: true, dropQrCons: /^consensus/i,
  hist(r) { r.stub = false; },
  post: () => ({}),
  derive(r) {
    r.gm = dv(r.gp, r.rev); r.op_m = dv(r.op, r.rev); r.opex_pct = dv(r.opex_ng, r.rev); r.sm_pct = dv(r.sm, r.rev); r.rd_pct = dv(r.rd, r.rev); r.ga_pct = dv(r.ga, r.rev);
    r.capex_pct = dv(r.capex, r.rev); r.cfo_m = dv(r.cfo, r.rev); r.fcf_m = dv(r.fcf, r.rev); r.sbc_pct = dv(r.sbc, r.rev); r.op_rep_m = dv(r.op_rep, r.rev); r.ebitda_m = dv(r.ebitda, r.rev);
    r.partner_sh = dv(r.partner, r.rev); r.bb_fcf = dv(r.buyback, r.fcf);
    r.fcf_sbc = fin(r.fcf) && fin(r.sbc) ? r.fcf - r.sbc : null; r.fcf_sbc_m = dv(r.fcf_sbc, r.rev);
    r.nonop = fin(r.pre_ng) && fin(r.op) ? r.pre_ng - r.op : null; r.pf_tax_r = dv(r.pf_tax_amt, r.pre_ng);
    r.eps = fin(r.eps) && !r.isFy && !fin(r.ni) ? r.eps : dv(r.ni, r.shares); if (!r.isFy) r.eps_rep = fin(r.eps_rep) ? r.eps_rep : dv(r.ni_rep, r.shares); else r.eps_rep = dv(r.ni_rep, r.shares);
    if (!r.isFy) r.fcfps = dv(r.fcf, r.shares);
    r.ltdef = dv(r.lt_def, r.st_def); r.intang_t = sum(r.gw, r.intang);
    r.gap_m = fin(r.op_m) && fin(r.op_rep_m) ? r.op_m - r.op_rep_m : null;
    if (!fin(r.debt)) r.debt = sum(r.cur_debt, r.lt_debt);
  },
  FLOWS: ['direct', 'partner', 'rev', 'rev_us', 'rev_intl', 'ccb', 'billings', 'rpo_bk', 'gp', 'gp_rep', 'cogs', 'sm', 'ga', 'rd', 'opex_ng', 'op', 'op_rep', 'ebitda', 'sbc', 'da',
    'int_inc', 'int_exp', 'pre_ng', 'pf_tax_amt', 'ni', 'ni_rep', 'cfo', 'capex', 'fcf', 'buyback', 'sh_bb'],
  STOCKS: ['nrr', 'nrr_etm', 'cust_500k', 'arr', 'bk_etm', 'bk_patch', 'bk_tc', 'hc', 'rpo', 'st_def', 'lt_def', 'cash', 'cash0', 'corp_inv', 'equity', 'ppe', 'gw', 'intang',
    'ar', 'ap', 'cur_debt', 'lt_debt', 'debt', 'sh_eop', 'basic'],
  agg(r, qs) {
    r.bb_px = fin(r.sh_bb) && r.sh_bb > 0 ? r.buyback / r.sh_bb : qs.every(x => fin(x.bb_px)) ? qs.reduce((a, x) => a + x.bb_px, 0) / 4 : null;
  },
  place(t) {
    if (/gross/.test(t)) return 'Margins and opex (non-GAAP)';
    if (/fcf|cash flow|cfo|capex|buyback|repurchas/.test(t)) return 'Cash flow and capital return';
    if (/billing|rpo|deferred|arr\b/.test(t)) return 'Billings and deferred revenue';
    if (/expansion|ndr|nrr|customer|retention|\$500k|etm|totalcloud|bookings mix/.test(t)) return 'Customers and retention';
    if (/eps|net income/.test(t)) return 'EPS';
    if (/opex|operating|ebit|margin|s&m|r&d|g&a|expense|sbc/.test(t)) return 'Margins and opex (non-GAAP)';
    if (/revenue|partner|channel|direct|international|segment/.test(t)) return 'Revenue and channel'; return '_end';
  },
  src: I => `Every case is recalculated with the model's own formulas: the saved base case matches the model every quarter, and the upside and downside match the Summary sheet's FY26 and FY27 revenue, EPS and FCF per share (${I.meta.check || 'checked at build'}). Consensus: Visible Alpha, as pasted in the model's VA sheet (4Q26 consensus there equals the model's base drivers for several lines). Net cash counts cash and short-term investments only (long-term marketable securities sit in other assets in the model); there is no debt. ARR, NDR, $500k customers, RPO, headcount, geography and bookings mix are reported history only.`,
  pdfFoot: 'consensus Visible Alpha (in the model)' };

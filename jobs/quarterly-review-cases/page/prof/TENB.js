// SUP
TENB: { file: 'qr/cases/TENB.json', engine: 'qr/tenb-engine.js', eng: () => window.__qcEngines && window.__qcEngines.TENB, fs: 'TENB-US', name: 'Tenable' },
// PROF
PROF.TENB = {
  unit: 'US$ m', cur: '$', big: ['$', 'bn'], ps: 1, shM: 1, psd: 2, valYears: ['FY26', 'FY27', 'FY28', 'FY29'],
  yrs: { sb: ['FY26', 'FY27', 'FY28', 'FY29'], vs: ['FY26', 'FY27'], ann: ['FY24', 'FY25', 'FY26', 'FY27', 'FY28', 'FY29'], qm: '4Q25A' },
  growthNote: 'No SRS model: the base is Visible Alpha consensus, solved into drivers. Revenue grows y/y on the same quarter a year earlier: type a year there and an even rate is solved for. Margins and opex are % of revenue. Buybacks, share issuance, other income and SBC are quarterly flows (a year is split evenly).',
  DRV: {
    rev_g: { t: 'pct', lv: 'rev', g: 1 }, gm: { t: 'pct', lv: 'gm' }, sm_pct: { t: 'pct', lv: 'sm_pct' }, rd_pct: { t: 'pct', lv: 'rd_pct' }, ga_pct: { t: 'pct', lv: 'ga_pct' },
    cfo_m: { t: 'pct', lv: 'cfo_m' }, capex_pct: { t: 'pct', lv: 'capex_pct' }, pf_tax: { t: 'pct', lv: 'pf_tax_r' },
    nonop: { t: 'num', lv: 'nonop', flow: 1 }, sbc: { t: 'num', lv: 'sbc', flow: 1 }, eso: { t: 'num', lv: 'eso', flow: 1 },
    bb_amt: { t: 'num', lv: 'buyback', flow: 1 }, bb_px: { t: 'num', lv: 'bb_px' } },
  FIXED: ['bb_amt', 'bb_px', 'pf_tax', 'nonop', 'sbc', 'eso'],
  ROWS: [
    { g: 'Revenue' },
    { l: 'Total revenue', v: F('rev'), u: 'bn', cons: 'rev', c: 'tot' }, { l: 'Total revenue y/y', v: YY('rev'), u: 'p', ed: 'rev_g', c: 'sub' }, { l: 'Total revenue q/q', v: QQ('rev'), u: 'p', c: 'sub' },
    { g: 'Billings and deferred revenue' },
    { l: 'Calculated current billings (VA)', v: F('ccb'), u: 'bn', cons: 'ccb', c: 'tot' }, { l: 'Current billings y/y', v: YY('ccb'), u: 'p', c: 'sub' },
    { l: 'Deferred revenue, current', v: F('st_def'), u: 'bn' }, { l: 'Current deferred revenue y/y', v: YY('st_def'), u: 'p', c: 'sub' },
    { g: 'Customers and retention' },
    { l: 'Net dollar expansion rate (reported)', v: F('nrr'), u: 'p' },
    { l: 'Accounts > $100k ACV (LTM, reported)', v: F('cust_100k'), u: 'n' }, { l: 'Net new $100k+ accounts', v: F('net_100k'), u: 'n', c: 'sub' }, { l: '$100k+ accounts y/y', v: YY('cust_100k'), u: 'p', c: 'sub' },
    { l: 'New enterprise platform customers (reported)', v: F('epc_new'), u: 'n' },
    { g: 'Margins and opex (non-GAAP)' },
    { l: 'Gross profit', v: F('gp'), u: 'bn', cons: 'gp' }, { l: 'Gross margin', v: F('gm'), u: 'p', ed: 'gm', cons: 'gm', c: 'tot' },
    { l: 'Sales and marketing', v: F('sm'), u: 'bn', cons: 'sm' }, { l: 'S&M, % of revenue', v: F('sm_pct'), u: 'p', ed: 'sm_pct', c: 'sub' },
    { l: 'Research and development', v: F('rd'), u: 'bn', cons: 'rd' }, { l: 'R&D, % of revenue', v: F('rd_pct'), u: 'p', ed: 'rd_pct', c: 'sub' },
    { l: 'General and administrative', v: F('ga'), u: 'bn', cons: 'ga' }, { l: 'G&A, % of revenue', v: F('ga_pct'), u: 'p', ed: 'ga_pct', c: 'sub' },
    { l: 'Opex (non-GAAP)', v: F('opex_ng'), u: 'bn' }, { l: 'Opex, % of revenue', v: F('opex_pct'), u: 'p', c: 'sub' },
    { l: 'Operating profit (non-GAAP)', v: F('op'), u: 'bn', cons: 'op', c: 'tot' }, { l: 'Operating margin', v: F('op_m'), u: 'p', cons: 'op_m', c: 'sub' },
    { l: 'Stock-based compensation (held at the last quarter)', v: F('sbc'), u: 'bn', ed: 'sbc', cons: 'sbc' }, { l: 'SBC, % of revenue', v: F('sbc_pct'), u: 'p', c: 'sub' },
    { l: 'Operating profit less SBC (before amortization)', v: F('op_rep'), u: 'bn' }, { l: 'Margin less SBC', v: F('op_rep_m'), u: 'p', c: 'sub' },
    { g: 'EPS' },
    { l: 'Other income, net (interest)', v: F('nonop'), u: 'bn', ed: 'nonop' }, { l: 'Tax rate (non-GAAP)', v: F('pf_tax_r'), u: 'p', ed: 'pf_tax', c: 'sub' },
    { l: 'Net income (non-GAAP)', v: F('ni'), u: 'bn', cons: 'ni' },
    { l: 'Diluted shares (m)', v: F('shares'), u: 'm1', cons: 'shares' }, { l: 'Shares issued, awards (m)', v: F('eso'), u: 'm1', ed: 'eso', c: 'sub' },
    { l: 'EPS (non-GAAP, $)', v: F('eps'), u: 'ps', cons: 'eps', c: 'tot' }, { l: 'EPS y/y', v: YY('eps'), u: 'p', c: 'sub' },
    { g: 'Cash flow and capital return' },
    { l: 'Operating cash flow', v: F('cfo'), u: 'bn', cons: 'cfo' }, { l: 'Operating cash flow margin', v: F('cfo_m'), u: 'p', ed: 'cfo_m', c: 'sub' },
    { l: 'Capex', v: F('capex'), u: 'bn', cons: 'capex' }, { l: 'Capex, % of revenue', v: F('capex_pct'), u: 'p', ed: 'capex_pct', c: 'sub' },
    { l: 'Free cash flow', v: F('fcf'), u: 'bn', cons: 'fcf', c: 'tot' }, { l: 'FCF margin', v: F('fcf_m'), u: 'p', c: 'sub' }, { l: 'FCF y/y', v: YY('fcf'), u: 'p', c: 'sub' },
    { l: 'FCF per share ($)', v: F('fcfps'), u: 'ps' }, { l: 'FCF less SBC', v: F('fcf_sbc'), u: 'bn' }, { l: 'FCF less SBC, margin', v: F('fcf_sbc_m'), u: 'p', c: 'sub' },
    { l: 'Share repurchases', v: F('buyback'), u: 'bn', ed: 'bb_amt' }, { l: 'Repurchases, % of FCF', v: F('bb_fcf'), u: 'p', c: 'sub' },
    { l: 'Repurchase price ($)', v: F('bb_px'), u: 'ps', ed: 'bb_px', c: 'sub' }, { l: 'Shares repurchased (m)', v: F('sh_bb'), u: 'm1', c: 'sub' },
    { l: 'Net dilution: period-end diluted shares y/y', v: YY('sh_ye'), u: 'p', c: 'sub' },
    { g: 'Cash and debt (period-end)' },
    { l: 'Cash and short-term investments', v: F('cash'), u: 'bn' }, { l: 'Debt (convertible from 3Q26; held flat)', v: r => fin(r.debt) ? -r.debt : null, u: 'bn' },
    { l: 'Net cash', v: F('net_cash'), u: 'bn', c: 'tot' }, { l: 'Period-end diluted shares (m)', v: F('sh_ye'), u: 'm1' }],
  SB: [['Total revenue ($m)', r => r.rev, 'rev', 1, 0], ['Gross margin (non-GAAP)', r => r.gm, 'gm', null, 'p'],
    ['Operating margin (non-GAAP)', r => r.op_m, 'op_m', null, 'p'], ['EPS (non-GAAP, $)', r => r.eps, 'eps', 1, 2], ['Free cash flow ($m)', r => r.fcf, 'fcf', 1, 0],
    ['FCF margin', r => r.fcf_m, null, null, 'p'], ['FCF per share ($)', r => r.fcfps, 'fcfps', 1, 2], ['Net cash ($m)', r => r.net_cash, null, 1, 0]],
  hideDefault: { groups: [], extras: /book value|equity/i }, noPB: true, dropQrCons: /^consensus/i,
  hist(r) { r.stub = false; },
  post: () => ({}),
  derive(r) {
    r.gm = dv(r.gp, r.rev); r.op_m = dv(r.op, r.rev); r.sm_pct = dv(r.sm, r.rev); r.rd_pct = dv(r.rd, r.rev); r.ga_pct = dv(r.ga, r.rev);
    if (!fin(r.opex_ng) && fin(r.sm) && fin(r.rd) && fin(r.ga)) r.opex_ng = r.sm + r.rd + r.ga; r.opex_pct = dv(r.opex_ng, r.rev);
    r.capex_pct = dv(r.capex, r.rev); r.cfo_m = dv(r.cfo, r.rev); r.fcf_m = dv(r.fcf, r.rev); r.sbc_pct = dv(r.sbc, r.rev); r.op_rep_m = dv(r.op_rep, r.rev);
    r.bb_fcf = dv(r.buyback, r.fcf); r.fcf_sbc = fin(r.fcf) && fin(r.sbc) ? r.fcf - r.sbc : null; r.fcf_sbc_m = dv(r.fcf_sbc, r.rev);
    if (fin(r.pre_ng) && fin(r.op)) r.nonop = r.pre_ng - r.op; r.pf_tax_r = dv(r.pf_tax_amt, r.pre_ng);
    r.eps = fin(r.eps) && !r.isFy && !fin(r.ni) ? r.eps : dv(r.ni, r.shares);
    if (!r.isFy) r.fcfps = dv(r.fcf, r.shares);
    r.intang_t = 0; if (!fin(r.equity)) r.equity = 0;   // book value is not modelled for TENB (P/B off); equity is a 0 placeholder so net cash computes
    if (!fin(r.debt)) r.debt = sum(r.cur_debt, r.lt_debt);
  },
  FLOWS: ['rev', 'ccb', 'gp', 'sm', 'rd', 'ga', 'opex_ng', 'op', 'op_rep', 'sbc', 'nonop', 'pre_ng', 'pf_tax_amt', 'ni', 'cfo', 'capex', 'fcf', 'buyback', 'sh_bb', 'eso', 'epc_new', 'net_100k'],
  STOCKS: ['nrr', 'cust_100k', 'st_def', 'cash', 'debt', 'equity', 'sh_eop'],
  agg(r, qs) {
    r.bb_px = fin(r.sh_bb) && r.sh_bb > 0 ? r.buyback / r.sh_bb : qs.every(x => fin(x.bb_px)) ? qs.reduce((a, x) => a + x.bb_px, 0) / 4 : null;
  },
  place(t) {
    if (/gross/.test(t)) return 'Margins and opex (non-GAAP)';
    if (/fcf|cash flow|cfo|capex|buyback|repurchas|capital return|convert/.test(t)) return 'Cash flow and capital return';
    if (/billing|rpo|deferred/.test(t)) return 'Billings and deferred revenue';
    if (/expansion|nrr|customer|retention|\$100k|six-figure|6-fig|tenable one|exposure|federal|\bot\b/.test(t)) return 'Customers and retention';
    if (/eps|net income/.test(t)) return 'EPS';
    if (/opex|operating|op\. |margin|s&m|r&d|g&a|expense|sbc|\bai\b|hexa/.test(t)) return 'Margins and opex (non-GAAP)';
    if (/revenue|segment/.test(t)) return 'Revenue'; return '_end';
  },
  src: I => `No SRS model exists for Tenable, so this is built from Visible Alpha consensus (SRS MCP, ${String(I.meta.modified).slice(0, 10)}). "Analyst base" is VA consensus: its drivers are solved from VA so it reproduces consensus revenue, operating profit, EPS, shares and FCF every quarter to 4Q29 (${I.meta.check || 'checked at build'}). "Analyst upside" and "Analyst downside" are mechanical, not an analyst's view: base +/-3 pts revenue growth, +/-2 pts operating margin (via S&M) and +/-2 pts CFO margin (the case names are fixed on this page). 2029 consensus has only 2 brokers. Buybacks after 4Q26 are an assumption ($60m a quarter at the current price; share issuance is solved so diluted shares match VA). Debt is FactSet (the $800m convertible issued in 3Q26, term loan repaid), held flat. Billings, deferred revenue, NRR, $100k accounts and new customers are reported history; book value is not modelled.`,
  pdfFoot: 'base = Visible Alpha consensus; upside/downside mechanical' };

// SUP
  PANW: { file: 'qr/cases/PANW.json', engine: 'qr/panw-engine.js', eng: () => window.__qcEngines && window.__qcEngines.PANW, fs: 'PANW-US', name: 'Palo Alto Networks' },
// PROF
PROF.PANW = {
  unit: 'US$ m', cur: '$', big: ['$', 'bn'], ps: 1, shM: 1, psd: 2, valYears: ['FY27', 'FY28', 'FY29'],
  yrs: { sb: ['FY27', 'FY28', 'FY29'], vs: ['FY27', 'FY28'], ann: ['FY25', 'FY26', 'FY27', 'FY28', 'FY29'], qm: '1Q26A' },
  growthNote: 'Fiscal year ends July. Product, subscription and support revenue, ST deferred revenue, G&A and R&D grow y/y on the same quarter a year earlier: type a year there and an even rate is solved for. LT deferred revenue adds the change of a year earlier; billings = revenue + change in deferred revenue. GAAP gross profit is a segment build (product, subscription and support margins), so those margins move GAAP EPS but not non-GAAP gross margin. Buybacks and award shares are quarterly flows (a year is split evenly).',
  DRV: {
    prod_g: { t: 'pct', lv: 'prod', g: 1 }, subs_g: { t: 'pct', lv: 'subs', g: 1 }, sup_g: { t: 'pct', lv: 'sup', g: 1 }, def_g: { t: 'pct', lv: 'st_def', g: 1 },
    gm: { t: 'pct', lv: 'gm' }, prod_gm: { t: 'pct', lv: 'prod_gm' }, subs_gm: { t: 'pct', lv: 'subs_gm' }, sup_gm: { t: 'pct', lv: 'sup_gm' },
    sm_pct: { t: 'pct', lv: 'sm_pct' }, ga_g: { t: 'pct', lv: 'ga', g: 1 }, rd_g: { t: 'pct', lv: 'rd', g: 1 },
    cfo_m: { t: 'pct', lv: 'cfo_m' }, capex_pct: { t: 'pct', lv: 'capex_pct' }, pf_tax: { t: 'pct', lv: 'pf_tax_r' },
    bb_amt: { t: 'num', lv: 'buyback', flow: 1 }, bb_px: { t: 'num', lv: 'bb_px' }, eso: { t: 'num', lv: 'eso', flow: 1 } },
  FIXED: ['bb_amt', 'bb_px', 'eso', 'pf_tax', 'subs_gm'],
  ROWS: [
    { g: 'Revenue' },
    { l: 'Product revenue', v: F('prod'), u: 'bn', cons: 'prod' }, { l: 'Product revenue y/y', v: YY('prod'), u: 'p', ed: 'prod_g', c: 'sub' }, { l: 'Product revenue q/q', v: QQ('prod'), u: 'p', c: 'sub' },
    { l: 'Subscription revenue', v: F('subs'), u: 'bn', cons: 'subs' }, { l: 'Subscription y/y', v: YY('subs'), u: 'p', ed: 'subs_g', c: 'sub' }, { l: 'Subscription q/q', v: QQ('subs'), u: 'p', c: 'sub' },
    { l: 'Support revenue', v: F('sup'), u: 'bn', cons: 'sup' }, { l: 'Support y/y', v: YY('sup'), u: 'p', ed: 'sup_g', c: 'sub' },
    { l: 'Subscription and support', v: F('ss'), u: 'bn' }, { l: 'Subscription and support y/y', v: YY('ss'), u: 'p', c: 'sub' }, SHR('Subscription and support', 'ss'),
    { l: 'Total revenue', v: F('rev'), u: 'bn', cons: 'rev', c: 'tot' }, { l: 'Total revenue y/y', v: YY('rev'), u: 'p', c: 'sub' }, { l: 'Total revenue q/q', v: QQ('rev'), u: 'p', c: 'sub' },
    { g: 'Revenue by platform (reported)' },
    { l: 'Network & AI security', v: F('pl_net'), u: 'bn' }, { l: 'Network & AI security y/y', v: YY('pl_net'), u: 'p', c: 'sub' },
    { l: 'Cortex (security operations)', v: F('pl_cortex'), u: 'bn' }, { l: 'Cortex y/y', v: YY('pl_cortex'), u: 'p', c: 'sub' },
    { l: 'Idira (identity, incl. CyberArk)', v: F('pl_idira'), u: 'bn' }, { l: 'Idira y/y', v: YY('pl_idira'), u: 'p', c: 'sub' },
    { l: 'Other', v: F('pl_other'), u: 'bn' },
    { g: 'NGS ARR and platformization' },
    { l: 'Next-Gen Security ARR (period-end)', v: F('ngs_arr'), u: 'bn', c: 'tot' }, { l: 'NGS ARR y/y', v: YY('ngs_arr'), u: 'p', c: 'sub' },
    { l: 'Net new NGS ARR', v: F('ngs_nn'), u: 'bn' },
    { l: 'Platformized customers (incl. identity and observability)', v: F('plat'), u: 'n' },
    { g: 'Bookings, deferred revenue and billings' },
    { l: 'Remaining performance obligations', v: F('rpo'), u: 'bn' }, { l: 'RPO y/y', v: YY('rpo'), u: 'p', c: 'sub' },
    { l: 'Current RPO', v: F('crpo'), u: 'bn' }, { l: 'Current RPO y/y', v: YY('crpo'), u: 'p', c: 'sub' },
    { l: 'RPO bookings (revenue + change in RPO)', v: F('rpo_bk'), u: 'bn' }, { l: 'cRPO bookings (revenue + change in cRPO)', v: F('crpo_bk'), u: 'bn' },
    { l: 'Deferred revenue, current', v: F('st_def'), u: 'bn', cons: 'st_def' }, { l: 'Deferred revenue, current y/y', v: YY('st_def'), u: 'p', ed: 'def_g', c: 'sub' },
    { l: 'Deferred revenue, long-term', v: F('lt_def'), u: 'bn', cons: 'lt_def' },
    { l: 'ST billings (revenue + change in current deferred)', v: F('st_bill'), u: 'bn', cons: 'st_bill' }, { l: 'ST billings y/y', v: YY('st_bill'), u: 'p', c: 'sub' },
    { l: 'Total billings', v: F('billings'), u: 'bn', cons: 'billings', c: 'tot' }, { l: 'Total billings y/y', v: YY('billings'), u: 'p', c: 'sub' },
    { g: 'Margins and opex (non-GAAP)' },
    { l: 'Gross profit', v: F('gp'), u: 'bn', cons: 'gp' }, { l: 'Gross margin', v: F('gm'), u: 'p', ed: 'gm', cons: 'gm', c: 'tot' },
    { l: 'Product gross margin (segment build)', v: F('prod_gm'), u: 'p', ed: 'prod_gm', c: 'sub' },
    { l: 'Subscription gross margin (segment build)', v: F('subs_gm'), u: 'p', ed: 'subs_gm', c: 'sub' },
    { l: 'Support gross margin (segment build)', v: F('sup_gm'), u: 'p', ed: 'sup_gm', c: 'sub' },
    { l: 'Sales and marketing', v: F('sm'), u: 'bn' }, { l: 'S&M, % of revenue', v: F('sm_pct'), u: 'p', ed: 'sm_pct', c: 'sub' },
    { l: 'Research and development', v: F('rd'), u: 'bn' }, { l: 'R&D y/y', v: YY('rd'), u: 'p', ed: 'rd_g', c: 'sub' }, { l: 'R&D, % of revenue', v: F('rd_pct'), u: 'p', c: 'sub' },
    { l: 'General and administrative', v: F('ga'), u: 'bn' }, { l: 'G&A y/y', v: YY('ga'), u: 'p', ed: 'ga_g', c: 'sub' }, { l: 'G&A, % of revenue', v: F('ga_pct'), u: 'p', c: 'sub' },
    { l: 'Opex (non-GAAP)', v: F('opex_ng'), u: 'bn' }, { l: 'Opex, % of revenue', v: F('opex_pct'), u: 'p', c: 'sub' },
    { l: 'Operating profit (non-GAAP)', v: F('op'), u: 'bn', cons: 'op', c: 'tot' }, { l: 'Operating margin', v: F('op_m'), u: 'p', cons: 'op_m', c: 'sub' },
    { l: 'Stock-based compensation', v: F('sbc'), u: 'bn' }, { l: 'SBC, % of revenue', v: F('sbc_pct'), u: 'p', c: 'sub' },
    { l: 'Operating profit (GAAP)', v: F('op_rep'), u: 'bn' }, { l: 'GAAP operating margin', v: F('op_rep_m'), u: 'p', c: 'sub' },
    { l: 'Non-GAAP less GAAP operating margin', v: F('gap_m'), u: 'pt', c: 'sub' },
    { l: 'D&A', v: F('da'), u: 'bn' }, { l: 'EBITDA (non-GAAP)', v: F('ebitda'), u: 'bn' },
    { g: 'EPS' },
    { l: 'Other (income) expense, net', v: F('oth_exp'), u: 'bn' }, { l: 'Tax rate (non-GAAP)', v: F('pf_tax_r'), u: 'p', ed: 'pf_tax', c: 'sub' },
    { l: 'Net income (non-GAAP)', v: F('ni'), u: 'bn' }, { l: 'Diluted shares, non-GAAP (m)', v: F('shares'), u: 'm1' },
    { l: 'EPS (non-GAAP, $)', v: F('eps'), u: 'ps', cons: 'eps', c: 'tot' }, { l: 'EPS y/y', v: YY('eps'), u: 'p', c: 'sub' },
    { l: 'Net income (GAAP)', v: F('ni_rep'), u: 'bn' }, { l: 'EPS (GAAP, $)', v: F('eps_rep'), u: 'ps' },
    { g: 'Cash flow and capital return' },
    { l: 'Operating cash flow', v: F('cfo'), u: 'bn', cons: 'cfo' }, { l: 'Operating cash flow margin', v: F('cfo_m'), u: 'p', ed: 'cfo_m', cons: 'cfo_m', c: 'sub' },
    { l: 'Capex', v: F('capex'), u: 'bn' }, { l: 'Capex, % of revenue', v: F('capex_pct'), u: 'p', ed: 'capex_pct', c: 'sub' },
    { l: 'Adjusted free cash flow', v: F('fcf'), u: 'bn', cons: 'fcf', c: 'tot' }, { l: 'Adjusted FCF margin', v: F('fcf_m'), u: 'p', c: 'sub' },
    { l: 'Adjusted FCF per share ($)', v: F('fcfps'), u: 'ps', cons: 'fcfps' }, { l: 'Adjusted FCF less SBC', v: F('fcf_sbc'), u: 'bn' }, { l: 'Adjusted FCF less SBC, margin', v: F('fcf_sbc_m'), u: 'p', c: 'sub' },
    { l: 'Share repurchases', v: F('buyback'), u: 'bn', ed: 'bb_amt' }, { l: 'Repurchase price ($)', v: F('bb_px'), u: 'ps', ed: 'bb_px', c: 'sub' },
    { l: 'Shares repurchased (m)', v: F('sh_bb'), u: 'm1', c: 'sub' }, { l: 'Shares added from equity awards (m)', v: F('eso'), u: 'm1', ed: 'eso', c: 'sub' },
    { l: 'Net dilution: period-end diluted shares y/y', v: YY('sh_ye'), u: 'p', c: 'sub' },
    { g: 'Cash and debt (period-end)' },
    { l: 'Cash and investments (incl. long-term)', v: F('cash'), u: 'bn' }, { l: 'Debt (incl. convertible notes)', v: r => fin(r.debt) ? -r.debt : null, u: 'bn' },
    { l: 'Net cash', v: F('net_cash'), u: 'bn', c: 'tot' }, { l: 'Period-end diluted shares (m)', v: F('sh_ye'), u: 'm1' }],
  SB: [['Total revenue ($bn)', r => r.rev / 1000, 'rev', 1e3, 2], ['Total billings ($bn)', r => r.billings / 1000, 'billings', 1e3, 2], ['Gross margin (non-GAAP)', r => r.gm, 'gm', null, 'p'],
    ['Operating margin (non-GAAP)', r => r.op_m, 'op_m', null, 'p'], ['EPS (non-GAAP, $)', r => r.eps, 'eps', 1, 2], ['Adjusted FCF ($bn)', r => r.fcf / 1000, 'fcf', 1e3, 2],
    ['Adjusted FCF margin', r => r.fcf_m, null, null, 'p'], ['Adjusted FCF per share ($)', r => r.fcfps, 'fcfps', 1, 2], ['Net cash ($bn)', r => r.net_cash / 1000, null, 1e3, 1]],
  hideDefault: { groups: [], extras: /book value|equity|next -gen|attached subscription|^gd: q[1-4]$/i }, noPB: true, dropQrCons: /^consensus/i,
  hist(r) { r.stub = false; },
  post: () => ({}),
  derive(r) {
    r.ss = sum(r.subs, r.sup);
    r.gm = dv(r.gp, r.rev); r.op_m = dv(r.op, r.rev); r.opex_pct = dv(r.opex_ng, r.rev); r.sm_pct = dv(r.sm, r.rev); r.rd_pct = dv(r.rd, r.rev); r.ga_pct = dv(r.ga, r.rev);
    r.capex_pct = dv(r.capex, r.rev); r.cfo_m = dv(r.cfo, r.rev); r.fcf_m = dv(r.fcf, r.rev); r.sbc_pct = dv(r.sbc, r.rev); r.op_rep_m = dv(r.op_rep, r.rev);
    r.fcf_sbc = fin(r.fcf) && fin(r.sbc) ? r.fcf - r.sbc : null; r.fcf_sbc_m = dv(r.fcf_sbc, r.rev);
    r.pf_tax_r = dv(r.pf_tax_amt, r.pre_ng); r.prod_gm = dv(r.gp_prod, r.prod);
    r.eps = fin(r.eps) && !r.isFy && !fin(r.ni) ? r.eps : dv(r.ni, r.shares); r.eps_rep = dv(r.ni_rep, r.shares); if (!r.isFy) r.fcfps = dv(r.fcf, r.shares);
    r.intang_t = sum(r.gw, r.intang); r.gap_m = fin(r.op_m) && fin(r.op_rep_m) ? r.op_m - r.op_rep_m : null;
    if (!fin(r.debt)) r.debt = sum(r.cur_debt, r.lt_debt);
  },
  FLOWS: ['prod', 'subs', 'sup', 'rev', 'st_bill', 'billings', 'gp', 'gp_rep', 'gp_prod', 'gp_svc', 'cogs_pf', 'sm', 'ga', 'rd', 'opex_ng', 'op', 'op_rep', 'sbc', 'da', 'ebitda',
    'oth_exp', 'int_exp', 'pre_ng', 'pf_tax_amt', 'ni', 'ni_rep', 'cfo', 'capex', 'fcf', 'fcf_raw', 'buyback', 'sh_bb', 'eso', 'ngs_nn', 'rpo_bk', 'crpo_bk',
    'pl_net', 'pl_cortex', 'pl_idira', 'pl_other'],
  STOCKS: ['st_def', 'lt_def', 'ngs_arr', 'rpo', 'crpo', 'plat', 'cash', 'cash0', 'st_inv', 'lt_inv', 'equity', 'ppe', 'gw', 'intang', 'ar', 'ap',
    'oca', 'olta', 'ocl_c', 'oltl', 'cur_debt', 'lt_debt', 'debt', 'sh_eop'],
  agg(r, qs) {
    r.subs_gm = wavg(qs, 'subs_gm', 'subs'); r.sup_gm = wavg(qs, 'sup_gm', 'sup');
    r.bb_px = fin(r.sh_bb) && r.sh_bb > 0 ? r.buyback / r.sh_bb : qs.every(x => fin(x.bb_px)) ? qs.reduce((a, x) => a + x.bb_px, 0) / 4 : null;
    if (!qs.every(x => fin(x.eso))) r.eso = null;
  },
  place(t) {
    if (/network|cortex|idira|identity|xsiam|sase|prisma/.test(t)) return 'Revenue by platform (reported)';
    if (/arr|platformiz/.test(t)) return 'NGS ARR and platformization';
    if (/billing|rpo|deferred/.test(t)) return 'Bookings, deferred revenue and billings';
    if (/fcf|free cash|cash flow|cfo|capex|buyback|repurchas/.test(t)) return 'Cash flow and capital return';
    if (/gross|opex|operating|ebit|margin|s&m|r&d|g&a|expense|sbc/.test(t)) return 'Margins and opex (non-GAAP)';
    if (/eps|net income|share|tax/.test(t)) return 'EPS';
    if (/revenue|product|subscription|support|segment/.test(t)) return 'Revenue'; return '_end';
  },
  src: I => `Every case is recalculated with the model's own formulas: the saved base case matches the model to within $0.01m every quarter, and the upside and downside match the Summary sheet's FY27 revenue and EPS (${I.meta.check || 'checked at build'}). Fiscal year ends July; FY27 includes CyberArk. Adjusted FCF in reported quarters excludes HQ, litigation and convertible-note items. NGS ARR, RPO, platform revenue and platformizations are reported only (the model does not forecast them). Consensus: Visible Alpha, as pasted in the model's VA sheet (reported quarters show the actual). Net cash counts cash, short- and long-term investments less all debt.`,
  pdfFoot: 'consensus Visible Alpha (in the model)' };

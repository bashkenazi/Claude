/* qr/cases.js (Bobby Tech Daily) — "Cases & valuation" and the model-driven "Quarterly review" on a stock's Quarterly review tab (#stocks/<key>/mqr).
   Five cases: Analyst upside, base and downside (read from the analyst's SRS model) and My base and My downside (start as copies of an
   analyst case; Bobby changes the drivers by quarter or by year; only his changes are saved, keyed by quarter label, so they carry over
   when the analyst's model is refreshed). Every case is recalculated with a port of the model's own build (one engine per company:
   hynix-engine.js, amd-engine.js, snow-engine.js). One row list per company drives the annual table, the quarterly table and the quarterly review.
   Company specifics (drivers, rows, units, how history and years are built) live in PROF below; everything else is shared.
   Valuation: each case picks P/E, P/FCF, EV/Sales or P/B (total, tangible, tangible ex net cash), a year and a multiple; Bobby picks
   which case sets the upside and which the downside.
   Data: qr/cases/<ID>.json (built by jobs/quarterly-review-cases/build_cases*.py). Guidance, implied and management-comment lines come
   from the analyst's Quarterly Review sheet (page db qr_model/<ID>). Saves: qr_cases/<ID> and qr_cases_log/<ID>__<ts>.
   Price: FactSet, live. PDF: jsPDF + AutoTable (cdnjs), one page wide, through the downloads capability. */
(function () {
'use strict';
const SUP = {
  '000660_KS': { file: 'qr/cases/000660_KS.json', engine: 'qr/hynix-engine.js', eng: () => window.__hxEngine, fs: '000660-KR', name: 'SK Hynix' },
  AMD: { file: 'qr/cases/AMD.json', engine: 'qr/amd-engine.js', eng: () => window.__qcEngines && window.__qcEngines.AMD, fs: 'AMD-US', name: 'AMD' },
  SNOW: { file: 'qr/cases/SNOW.json', engine: 'qr/snow-engine.js', eng: () => window.__qcEngines && window.__qcEngines.SNOW, fs: 'SNOW-US', name: 'Snowflake' },
  DDOG: { file: 'qr/cases/DDOG.json', engine: 'qr/ddog-engine.js', eng: () => window.__qcEngines && window.__qcEngines.DDOG, fs: 'DDOG-US', name: 'Datadog' },
  PANW: { file: 'qr/cases/PANW.json', engine: 'qr/panw-engine.js', eng: () => window.__qcEngines && window.__qcEngines.PANW, fs: 'PANW-US', name: 'Palo Alto Networks' },
  QLYS: { file: 'qr/cases/QLYS.json', engine: 'qr/qlys-engine.js', eng: () => window.__qcEngines && window.__qcEngines.QLYS, fs: 'QLYS-US', name: 'Qualys' },
  DOCN: { file: 'qr/cases/DOCN.json', engine: 'qr/docn-engine.js', eng: () => window.__qcEngines && window.__qcEngines.DOCN, fs: 'DOCN-US', name: 'DigitalOcean' },
  TENB: { file: 'qr/cases/TENB.json', engine: 'qr/tenb-engine.js', eng: () => window.__qcEngines && window.__qcEngines.TENB, fs: 'TENB-US', name: 'Tenable' } };
const idOf = co => { for (const k of [co && co.key, co && co.t, co && co.bbg]) { if (!k) continue; const id = String(k).toUpperCase().replace(/ (US )?EQUITY$/, '').replace(/ US$/, '').replace(/[^A-Z0-9]/g, '_'); if (SUP[id]) return id; } return null; };
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const fin = x => x != null && x !== '' && isFinite(x);
const clone = o => JSON.parse(JSON.stringify(o == null ? {} : o));
// QR number formats: negatives in parentheses; changes carry a sign; margin gaps in points
const paren = (t, neg) => neg && /[1-9]/.test(t) ? '(' + t + ')' : t;
const nf = (x, d) => { if (!fin(x)) return '–'; const v = Math.abs(x) < 0.5 && (d == null || d === 0) ? 0 : +x, a = Math.abs(v);
  return paren(a.toLocaleString('en-US', { maximumFractionDigits: d == null ? (a >= 100 ? 0 : a >= 10 ? 1 : 2) : d, minimumFractionDigits: d == null ? 0 : d }), v < 0); };
const pf = (x, d) => fin(x) ? paren((Math.abs(x) * 100).toFixed(d == null ? 1 : d) + '%', x < 0) : '–';
const spf = (x, d) => { if (!fin(x)) return '–'; const t = (Math.abs(x) * 100).toFixed(d == null ? 0 : d) + '%'; return x < 0 && /[1-9]/.test(t) ? '(' + t + ')' : '+' + t; };
const ptf = (x, sign) => { if (!fin(x)) return ''; const t = (Math.abs(x) * 100).toFixed(1) + 'pts'; return x < 0 && /[1-9]/.test(t) ? '(' + t + ')' : (sign === false ? '' : '+') + t; };
const cls = x => fin(x) ? (x > 0 ? 'c-pos' : x < 0 ? 'c-neg' : '') : '';
const dv = (a, b) => fin(a) && fin(b) && b ? a / b : null;
const gr = (a, b) => fin(a) && fin(b) && b ? a / b - 1 : null;
const sum = (...a) => a.every(fin) ? a.reduce((x, y) => x + y, 0) : null;
const loadJs = src => new Promise((ok, no) => { const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = () => no(new Error('could not load ' + src)); document.head.appendChild(s); });

const CASES = [['an_up', 'Analyst upside'], ['an_base', 'Analyst base'], ['an_down', 'Analyst downside'], ['my_base', 'My base'], ['my_down', 'My downside']];
const CL = Object.fromEntries(CASES);
const AN = { an_up: 'up', an_base: 'base', an_down: 'down' };
const MINE = ['my_base', 'my_down'];
const SEED = { my_base: 'an_base', my_down: 'an_down' };
const METH = [['pe', 'P/E', 'EPS'], ['pfcf', 'P/FCF', 'FCF/share'], ['evs', 'EV/Sales', 'Revenue'], ['pb', 'P/B', 'Book value/share']];
const ML = Object.fromEntries(METH.map(m => [m[0], m[1]]));

// v(r, P): r = a period row; P.prev = the period before (quarter before, or year before), P.ya = same period a year earlier, P.q = quarterly
const gnm = (a, b) => { const g = gr(a, b); return g == null ? null : b < 0 || Math.abs(g) > 2 ? 'nm' : g; };
const G = k => (r, P) => gnm(r[k], P.prev && P.prev[k]);
const YY = k => (r, P) => gnm(r[k], P.ya && P.ya[k]);
const QQ = k => (r, P) => P.q ? gnm(r[k], P.prev && P.prev[k]) : null;
const F = k => r => r[k];
// a growth driver as two rows: y/y (edit a year here) and q/q (edit a quarter here)
const SHR = (lab, k) => ({ l: lab + ', % of revenue', v: r => dv(r[k], r.rev), u: 'p', c: 'sub' });
const GR = (lab, k, ed) => [{ l: lab + ' y/y', v: YY(k), u: 'p', ed, edOn: 'fy', c: 'sub' }, { l: lab + ' q/q', v: QQ(k), u: 'p', ed, edOn: 'q', c: 'sub' }];
const wavg = (qs, pk, bk) => { let n = 0, d = 0; for (const x of qs) { if (!fin(x[pk]) || !fin(x[bk])) return null; n += x[pk] * x[bk]; d += x[bk]; } return d ? n / d : null; };

// ---------- company profiles ----------
// DRV: drivers Bobby can change: t = how it is typed (pct, fx, won, num); lv = the row field it sets; g = a growth driver (setting a year solves for it)
// FIXED: drivers that are the same in all three analyst cases (taken from I.fixed). ps = per-share scale (value per share = amount / shares * ps).
// shM: period-end shares = sh_eop * shM. cur/big: currency symbol and the large unit used in the valuation table.
const PROF = {};
PROF['000660_KS'] = {
  unit: 'KRW bn', cur: '₩', big: ['₩', 'tn'], ps: 1000, shM: 1000, psd: 0, valYears: ['FY27', 'FY28', 'FY29'],
  growthNote: 'Each growth driver has a y/y row (change a year there) and a q/q row (change a quarter there).',
  DRV: {
    hbm_bits_g: { t: 'pct', lv: 'hbm_bits', g: 1 }, hbm_px_g: { t: 'pct', lv: 'hbm_px', g: 1 }, hbm_margin: { t: 'pct', lv: 'hbm_m' },
    ddr_bits_g: { t: 'pct', lv: 'ddr_bits', g: 1 }, ddr_px_g: { t: 'pct', lv: 'ddr_px', g: 1 }, ddr_cost_g: { t: 'pct', lv: 'ddr_cpb', g: 1 },
    nand_bits_g: { t: 'pct', lv: 'nand_bits', g: 1 }, nand_px_g: { t: 'pct', lv: 'nand_px', g: 1 }, nand_cost_g: { t: 'pct', lv: 'nand_cpb', g: 1 },
    fx: { t: 'fx', lv: 'fx' }, sga_g: { t: 'pct', lv: 'sga', g: 1 }, tax: { t: 'pct', lv: 'tax_r' }, cfo_margin: { t: 'pct', lv: 'cfo_m' },
    capex_pct: { t: 'pct', lv: 'capex_pct' }, bb_pct: { t: 'pct', lv: 'bb_pct' }, price: { t: 'won', lv: 'bb_px' } },
  FIXED: ['hbm_bits_g', 'ddr_cost_g', 'nand_cost_g', 'fx', 'tax', 'bb_pct', 'price'],
  ROWS: [
    { g: 'Currency' }, { l: 'KRW per US$', v: F('fx'), u: 'fx', ed: 'fx' },
    { g: 'HBM' }, { l: 'HBM bits (m Gb)', v: F('hbm_bits'), u: 'm' }, ...GR('Bits', 'hbm_bits', 'hbm_bits_g'),
    { l: 'HBM ASP (US$/Gb)', v: F('hbm_px'), u: 'usd' }, ...GR('ASP', 'hbm_px', 'hbm_px_g'),
    { l: 'HBM revenue', v: F('hbm_rev'), u: 'bn', cons: 'hbm_rev' }, SHR('HBM', 'hbm_rev'), { l: 'HBM operating margin', v: F('hbm_m'), u: 'p', ed: 'hbm_margin' }, { l: 'HBM operating profit', v: F('hbm_op'), u: 'bn' },
    { g: 'Conventional DRAM' }, { l: 'Bits (m Gb)', v: F('ddr_bits'), u: 'm' }, ...GR('Bits', 'ddr_bits', 'ddr_bits_g'),
    { l: 'ASP (US$/Gb)', v: F('ddr_px'), u: 'usd' }, ...GR('ASP', 'ddr_px', 'ddr_px_g'),
    { l: 'Cost per bit (US$/Gb)', v: F('ddr_cpb'), u: 'usd' }, ...GR('Cost per bit', 'ddr_cpb', 'ddr_cost_g'),
    { l: 'Conventional DRAM revenue', v: F('ddr_rev'), u: 'bn' }, SHR('Conventional DRAM', 'ddr_rev'), { l: 'Conventional DRAM operating profit', v: F('ddr_op'), u: 'bn' }, { l: 'Operating margin', v: F('ddr_m'), u: 'p', c: 'sub' },
    { g: 'Total DRAM (HBM + conventional)' }, { l: 'Bits (m Gb)', v: F('dram_bits'), u: 'm', cons: 'dram_bits' }, { l: 'Bits y/y', v: YY('dram_bits'), u: 'p', c: 'sub' }, { l: 'Bits q/q', v: QQ('dram_bits'), u: 'p', c: 'sub' },
    { l: 'ASP (US$/Gb)', v: F('dram_px'), u: 'usd', cons: 'dram_px' }, { l: 'ASP y/y', v: YY('dram_px'), u: 'p', c: 'sub' }, { l: 'ASP q/q', v: QQ('dram_px'), u: 'p', c: 'sub' },
    { l: 'DRAM revenue', v: F('dram_rev'), u: 'bn', cons: 'dram_rev', c: 'tot' }, SHR('DRAM', 'dram_rev'), { l: 'HBM share of DRAM revenue', v: F('hbm_sh'), u: 'p', c: 'sub' },
    { l: 'DRAM operating profit', v: F('dram_op'), u: 'bn', c: 'tot' }, { l: 'DRAM operating margin', v: F('dram_m'), u: 'p', c: 'sub' },
    { g: 'NAND' }, { l: 'Bits (m GB)', v: F('nand_bits'), u: 'm' }, ...GR('Bits', 'nand_bits', 'nand_bits_g'),
    { l: 'ASP (US$/GB)', v: F('nand_px'), u: 'usd' }, ...GR('ASP', 'nand_px', 'nand_px_g'),
    { l: 'Cost per bit (US$/GB)', v: F('nand_cpb'), u: 'usd' }, ...GR('Cost per bit', 'nand_cpb', 'nand_cost_g'),
    { l: 'NAND revenue', v: F('nand_rev'), u: 'bn', cons: 'nand_rev', c: 'tot' }, SHR('NAND', 'nand_rev'), { l: 'NAND operating profit', v: F('nand_op'), u: 'bn', c: 'tot' }, { l: 'NAND operating margin', v: F('nand_m'), u: 'p', c: 'sub' },
    { g: 'Income statement' }, { l: 'Other revenue', v: F('other_rev'), u: 'bn' }, SHR('Other', 'other_rev'), { l: 'Total revenue', v: F('rev'), u: 'bn', cons: 'rev', c: 'tot' },
    { l: 'Revenue y/y', v: YY('rev'), u: 'p', c: 'sub' }, { l: 'Revenue q/q', v: QQ('rev'), u: 'p', c: 'sub' },
    { l: 'Gross profit', v: F('gp'), u: 'bn' }, { l: 'Gross margin', v: F('gm'), u: 'p', cons: 'gm', c: 'sub' },
    { l: 'SG&A', v: F('sga'), u: 'bn' }, ...GR('SG&A', 'sga', 'sga_g'), { l: 'Other operating profit', v: F('other_op'), u: 'bn' },
    { l: 'Operating profit', v: F('op'), u: 'bn', cons: 'op', c: 'tot' }, { l: 'Operating margin', v: F('op_m'), u: 'p', cons: 'op_m', c: 'sub' },
    { l: 'Depreciation and amortization', v: F('da'), u: 'bn' }, { l: 'EBITDA', v: F('ebitda'), u: 'bn' },
    { l: 'Interest and other non-operating', v: F('nonop'), u: 'bn' }, { l: 'Pretax profit', v: F('ebt'), u: 'bn' },
    { l: 'Tax rate', v: F('tax_r'), u: 'p', ed: 'tax', c: 'sub' }, { l: 'Net income', v: F('ni'), u: 'bn' },
    { l: 'Average diluted shares (m)', v: F('shares'), u: 'm1' }, { l: 'EPS (₩)', v: F('eps'), u: 'won', cons: 'eps', c: 'tot' }, { l: 'EPS y/y', v: YY('eps'), u: 'p', c: 'sub' },
    { g: 'Cash flow and capital return' }, { l: 'Operating cash flow', v: F('cfo'), u: 'bn', cons: 'cfo' }, { l: 'Operating cash flow, % of revenue', v: F('cfo_m'), u: 'p', ed: 'cfo_margin', c: 'sub' },
    { l: 'Capex', v: F('capex'), u: 'bn', cons: 'capex', c: 'tot' }, { l: 'Capex, % of revenue', v: F('capex_pct'), u: 'p', ed: 'capex_pct', c: 'sub' }, { l: 'Capex y/y', v: YY('capex'), u: 'p', c: 'sub' },
    { l: 'Free cash flow', v: F('fcf'), u: 'bn', cons: 'fcf' }, { l: 'FCF per share (₩)', v: F('fcfps'), u: 'won', cons: 'fcfps' },
    { l: 'Dividends paid', v: r => fin(r.div) ? -r.div : null, u: 'bn' }, { l: 'Share repurchases', v: F('buyback'), u: 'bn', c: 'tot' },
    { l: 'Share repurchases, % of FCF', v: F('bb_pct'), u: 'p', ed: 'bb_pct', c: 'sub' }, { l: 'Shares repurchased (m)', v: F('sh_bb'), u: 'm1', c: 'sub' },
    { l: 'Average repurchase price (₩)', v: F('bb_px'), u: 'won', ed: 'price', c: 'sub' }, { l: 'Treasury shares held (m)', v: F('treas'), u: 'm1', c: 'sub' },
    { g: 'Balance sheet and book value (period-end)' }, { l: 'Cash', v: F('cash'), u: 'bn' }, { l: 'Debt', v: r => fin(r.debt) ? -r.debt : null, u: 'bn' }, { l: 'Net cash', v: F('net_cash'), u: 'bn', c: 'tot' },
    { l: 'Net PP&E', v: F('ppe'), u: 'bn' }, { l: 'Intangible assets', v: F('intang'), u: 'bn' }, { l: 'Net working capital', v: F('nwc'), u: 'bn' }, { l: 'Other assets less other liabilities', v: F('oth_net'), u: 'bn' },
    { l: 'Book value, start of period', v: F('eq_open'), u: 'bn', c: 'sub' }, { l: '+ Net income', v: F('ni'), u: 'bn', c: 'sub' }, { l: '− Dividends', v: F('div'), u: 'bn', c: 'sub' },
    { l: '− Share repurchases', v: r => fin(r.buyback) ? -r.buyback : null, u: 'bn', c: 'sub' }, { l: 'Other movements', v: F('bv_oth'), u: 'bn', c: 'sub' },
    { l: 'Book value (shareholders\' equity)', v: F('equity'), u: 'bn', c: 'tot' }, { l: 'Tangible book value', v: F('tbv'), u: 'bn' }, { l: 'Tangible book ex net cash', v: F('tbv_xc'), u: 'bn' },
    { l: 'Period-end shares (m)', v: F('sh_ye'), u: 'm1' }, { l: 'Book value per share (₩)', v: F('bvps'), u: 'won', cons: 'bvps', c: 'tot' },
    { l: 'Tangible book per share (₩)', v: F('tbvps'), u: 'won' }, { l: 'Tangible book ex net cash per share (₩)', v: F('tbv_xcps'), u: 'won' }, ROE()],
  SB: [['Revenue (₩tn)', r => r.rev / 1000, 'rev', 1e3, 1], ['Operating margin', r => r.op_m, 'op_m', null, 'p'], ['EPS (₩)', r => r.eps, 'eps', 1, 0], ['FCF per share (₩)', r => r.fcfps, 'fcfps', 1, 0],
    ['Capex (₩tn)', r => r.capex / 1000, 'capex', 1e3, 1], ['Book value per share (₩)', r => r.bvps, 'bvps', 1, 0], ['Net cash (₩tn)', r => r.net_cash / 1000, null, 1e3, 1]],
  hist(r, lab, I) {
    const X = I.ext || {}, XL = X.labels || [];
    delete r.price; r.misc = r.misc_liab; r.sh_eop = r.eop_sh;
    r.dram_bits = fin(r.hbm_bits) && fin(r.ddr_bits) ? r.hbm_bits + r.ddr_bits : null;
    r.fx = fin(r.ddr_rev) && fin(r.ddr_bits) && fin(r.ddr_px) && r.ddr_bits && r.ddr_px ? r.ddr_rev / r.ddr_bits / r.ddr_px * 1000 : null;
    r.dram_px = fin(r.fx) && r.dram_bits ? r.dram_rev / r.dram_bits / r.fx * 1000 : null;
    r.div = null; r.buyback = null;
    const x = XL.indexOf(lab);
    if (x >= 0) { r.buyback = X.buyback[x]; r.treas = X.treas_shs[x]; r.sh_bb = x > 0 && X.treas_shs[x] > X.treas_shs[x - 1] ? X.treas_shs[x] - X.treas_shs[x - 1] : 0; r.bb_px = r.sh_bb > 0 ? r.buyback / r.sh_bb * 1000 : null; }
  },
  post: (q, D, i) => ({ fx: D.fx[i], bb_px: q.buyback > 0 ? D.price[i] : null, sh_bb: q.shares_bop - q.shares }),
  derive(r) {
    if (!fin(r.dram_op) && fin(r.op) && fin(r.nand_op) && fin(r.other_op)) r.dram_op = r.op - r.nand_op - r.other_op;   // history: the model leaves DRAM profit blank
    if (!fin(r.ddr_op) && fin(r.dram_op) && fin(r.hbm_op)) r.ddr_op = r.dram_op - r.hbm_op;
    r.hbm_m = dv(r.hbm_op, r.hbm_rev); r.ddr_m = dv(r.ddr_op, r.ddr_rev); r.dram_m = dv(r.dram_op, r.dram_rev); r.nand_m = dv(r.nand_op, r.nand_rev); r.hbm_sh = dv(r.hbm_rev, r.dram_rev);
    r.op_m = dv(r.op, r.rev); r.gm = dv(r.gp, r.rev); r.capex_pct = dv(r.capex, r.rev); r.cfo_m = dv(r.cfo, r.rev); r.tax_r = dv(r.tax_amt, r.ebt);
    r.bb_pct = fin(r.fcf) && r.fcf > 0 && fin(r.buyback) ? r.buyback / r.fcf : null;
    r.da = fin(r.dep) ? r.dep + (r.amort || 0) : null; r.nonop = fin(r.ebt) && fin(r.op) ? r.ebt - r.op : null;
    r.intang_t = r.intang; r.nwc = sum(r.ar, r.inv, r.oca || 0, -r.ap, -(r.accr || 0)); r.oth_net = (r.olta || 0) - (r.misc || 0);
    r.bv_oth = fin(r.eq_open) && fin(r.ni) && fin(r.equity) ? r.equity - r.eq_open - r.ni - (r.div || 0) + (r.buyback || 0) : null;
  },
  FLOWS: ['hbm_rev', 'ddr_rev', 'dram_rev', 'nand_rev', 'other_rev', 'rev', 'hbm_op', 'ddr_op', 'dram_op', 'nand_op', 'other_op', 'op', 'sga', 'gp', 'cogs', 'dep', 'amort', 'ebitda',
    'ebt', 'tax_amt', 'ni', 'cfo', 'capex', 'fcf', 'buyback', 'div', 'sh_bb', 'hbm_bits', 'ddr_bits', 'dram_bits', 'nand_bits'],
  STOCKS: ['cash', 'equity', 'ppe', 'intang', 'ar', 'inv', 'ap', 'accr', 'debt', 'oca', 'olta', 'misc', 'sh_eop', 'treas'],
  agg(r, qs) {
    r.hbm_px = wavg(qs, 'hbm_px', 'hbm_bits'); r.ddr_px = wavg(qs, 'ddr_px', 'ddr_bits'); r.nand_px = wavg(qs, 'nand_px', 'nand_bits'); r.ddr_cpb = wavg(qs, 'ddr_cpb', 'ddr_bits'); r.nand_cpb = wavg(qs, 'nand_cpb', 'nand_bits');
    r.dram_px = fin(r.hbm_px) && fin(r.ddr_px) && r.dram_bits ? (r.hbm_px * r.hbm_bits + r.ddr_px * r.ddr_bits) / r.dram_bits : null;
    r.fx = qs.every(x => fin(x.fx)) ? qs.reduce((a, x) => a + x.fx, 0) / 4 : null;
    r.bb_px = fin(r.sh_bb) && r.sh_bb > 0 ? r.buyback / r.sh_bb * 1000 : null;
  },
  place(t) {
    if (/hbm/.test(t)) return 'HBM'; if (/nand/.test(t)) return 'NAND'; if (/dram|ddr/.test(t)) return 'Total DRAM (HBM + conventional)';
    if (/sharehold|buyback|repurchas|dividend|capex|cash/.test(t)) return 'Cash flow and capital return';
    if (/revenue|margin|consensus|beat|opex|eps|profit|guid/.test(t)) return 'Income statement'; return '_end';
  },
  src: I => `Every case is recalculated with the model's own formulas (the downside case matches the model to the won every quarter; the base case is within ${I.meta.base_check || '0.4%'} of the model's stored base). Consensus: Visible Alpha, as pasted in the model. Share repurchases and treasury shares to 3Q26: ${(I.ext && I.ext.src) || 'not available'}; shares repurchased = rise in treasury shares.`,
  pdfFoot: 'consensus Visible Alpha (in the model); repurchases to 3Q26 FactSet' };

PROF.AMD = {
  unit: 'US$ m', cur: '$', big: ['$', 'bn'], ps: 1, shM: 1, psd: 2, valYears: ['FY27', 'FY28', 'FY29'],
  growthNote: 'Each segment growth driver has a y/y row (change a year there) and a q/q row (change a quarter there). SG&A and R&D are driven y/y.',
  DRV: {
    gpu_g: { t: 'pct', lv: 'gpu', g: 1 }, srv_g: { t: 'pct', lv: 'srv', g: 1 }, client_g: { t: 'pct', lv: 'client', g: 1 }, gaming_g: { t: 'pct', lv: 'gaming', g: 1 }, emb_g: { t: 'pct', lv: 'emb', g: 1 },
    gpu_gm: { t: 'pct', lv: 'gpu_gm' }, cpu_gm: { t: 'pct', lv: 'cpu_gm' }, client_gm: { t: 'pct', lv: 'client_gm' }, gaming_gm: { t: 'pct', lv: 'gaming_gm' }, emb_gm: { t: 'pct', lv: 'emb_gm' },
    gm_adj: { t: 'pct', lv: 'gm_adj' }, sga_g: { t: 'pct', lv: 'sga', g: 1 }, rd_g: { t: 'pct', lv: 'rd', g: 1 }, sbc_pct: { t: 'pct', lv: 'sbc_pct' }, pf_tax: { t: 'pct', lv: 'pf_tax_r' },
    cfo_gap: { t: 'pct', lv: 'cfo_gap' }, capex_pct: { t: 'pct', lv: 'capex_pct' }, bb_pct: { t: 'pct', lv: 'bb_pct' }, price: { t: 'num', lv: 'bb_px' }, dil: { t: 'num', lv: 'dil', flow: 1 } },
  FIXED: ['gpu_gm', 'cpu_gm', 'client_gm', 'gaming_gm', 'emb_gm', 'sbc_pct', 'pf_tax', 'bb_pct', 'price', 'dil'],
  ROWS: [
    { g: 'Revenue by segment' },
    { l: 'Data center GPU (Instinct; model estimate)', v: F('gpu'), u: 'bn', cons: 'gpu' }, ...GR('GPU', 'gpu', 'gpu_g'), SHR('GPU', 'gpu'),
    { l: 'Data center CPU and other (ex GPU)', v: F('srv'), u: 'bn', cons: 'srv' }, ...GR('DC CPU and other', 'srv', 'srv_g'), SHR('DC CPU and other', 'srv'),
    { l: 'Data Center', v: F('dc'), u: 'bn', cons: 'dc', c: 'tot' }, { l: 'Data Center y/y', v: YY('dc'), u: 'p', c: 'sub' }, { l: 'Data Center q/q', v: QQ('dc'), u: 'p', c: 'sub' }, SHR('Data Center', 'dc'),
    { l: 'Client', v: F('client'), u: 'bn', cons: 'client' }, ...GR('Client', 'client', 'client_g'), SHR('Client', 'client'),
    { l: 'Gaming', v: F('gaming'), u: 'bn', cons: 'gaming' }, ...GR('Gaming', 'gaming', 'gaming_g'), SHR('Gaming', 'gaming'),
    { l: 'Embedded', v: F('emb'), u: 'bn', cons: 'emb' }, ...GR('Embedded', 'emb', 'emb_g'), SHR('Embedded', 'emb'),
    { l: 'Total revenue', v: F('rev'), u: 'bn', cons: 'rev', c: 'tot' }, { l: 'Revenue y/y', v: YY('rev'), u: 'p', c: 'sub' }, { l: 'Revenue q/q', v: QQ('rev'), u: 'p', c: 'sub' },
    { g: 'Gross margin (non-GAAP)' },
    { l: 'Data center GPU gross margin', v: F('gpu_gm'), u: 'p', ed: 'gpu_gm' }, { l: 'Data center CPU gross margin', v: F('cpu_gm'), u: 'p', ed: 'cpu_gm' },
    { l: 'Client gross margin', v: F('client_gm'), u: 'p', ed: 'client_gm' }, { l: 'Gaming gross margin', v: F('gaming_gm'), u: 'p', ed: 'gaming_gm' }, { l: 'Embedded gross margin', v: F('emb_gm'), u: 'p', ed: 'emb_gm' },
    { l: 'Gross margin from the segment mix', v: F('gm_mix'), u: 'p', c: 'sub' }, { l: 'Adjustment to the mix margin', v: F('gm_adj'), u: 'p', ed: 'gm_adj', c: 'sub' },
    { l: 'Gross profit', v: F('gp'), u: 'bn' }, { l: 'Gross margin', v: F('gm'), u: 'p', cons: 'gm', c: 'tot' },
    { g: 'Income statement (non-GAAP)' },
    { l: 'SG&A (GAAP)', v: F('sga'), u: 'bn' }, { l: 'SG&A y/y (the model grows it on the same quarter a year earlier)', v: YY('sga'), u: 'p', ed: 'sga_g', c: 'sub' },
    { l: 'R&D (GAAP)', v: F('rd'), u: 'bn' }, { l: 'R&D y/y (same basis)', v: YY('rd'), u: 'p', ed: 'rd_g', c: 'sub' },
    { l: 'Stock-based compensation', v: F('sbc'), u: 'bn' }, { l: 'SBC, % of SG&A + R&D', v: F('sbc_pct'), u: 'p', ed: 'sbc_pct', c: 'sub' },
    { l: 'Opex (non-GAAP)', v: F('opex_ng'), u: 'bn' }, { l: 'Opex, % of revenue', v: F('opex_pct'), u: 'p', c: 'sub' },
    { l: 'Operating profit (non-GAAP)', v: F('op'), u: 'bn', cons: 'op', c: 'tot' }, { l: 'Operating margin', v: F('op_m'), u: 'p', cons: 'op_m', c: 'sub' },
    { l: 'D&A (history incl. acquired-intangible amortization; forecast depreciation only, as in the model)', v: F('da'), u: 'bn' }, { l: 'EBITDA (non-GAAP op. profit + D&A)', v: F('ebitda'), u: 'bn' },
    { l: 'Interest in adj. net income (model subtracts interest income)', v: F('nonop'), u: 'bn' }, { l: 'Tax rate (non-GAAP)', v: F('pf_tax_r'), u: 'p', ed: 'pf_tax', c: 'sub' },
    { l: 'Net income (non-GAAP)', v: F('ni'), u: 'bn' }, { l: 'Average diluted shares (m)', v: F('shares'), u: 'm1' },
    { l: 'EPS (non-GAAP, $)', v: F('eps'), u: 'ps', cons: 'eps', c: 'tot' }, { l: 'EPS y/y', v: YY('eps'), u: 'p', c: 'sub' },
    { l: 'Operating profit (GAAP)', v: F('op_rep'), u: 'bn' }, { l: 'Net income (GAAP)', v: F('ni_rep'), u: 'bn' }, { l: 'EPS (GAAP, $)', v: F('eps_rep'), u: 'ps' },
    { g: 'Cash flow and capital return' }, { l: 'Operating cash flow', v: F('cfo'), u: 'bn' }, { l: 'Operating cash flow, % of revenue', v: F('cfo_m'), u: 'p', c: 'sub' },
    { l: 'Gap to non-GAAP operating margin (pts)', v: F('cfo_gap'), u: 'p', ed: 'cfo_gap', c: 'sub' },
    { l: 'Capex', v: F('capex'), u: 'bn', c: 'tot' }, { l: 'Capex, % of revenue', v: F('capex_pct'), u: 'p', ed: 'capex_pct', c: 'sub' }, { l: 'Capex y/y', v: YY('capex'), u: 'p', c: 'sub' },
    { l: 'Free cash flow', v: F('fcf'), u: 'bn', cons: 'fcf' }, { l: 'FCF per share ($)', v: F('fcfps'), u: 'ps', cons: 'fcfps' },
    { l: 'Share repurchases', v: F('buyback'), u: 'bn', c: 'tot' }, { l: 'Share repurchases, % of FCF', v: F('bb_pct'), u: 'p', ed: 'bb_pct', c: 'sub' },
    { l: 'Repurchase price ($)', v: F('bb_px'), u: 'ps', ed: 'price', c: 'sub' }, { l: 'Shares repurchased (m)', v: F('sh_bb'), u: 'm1', c: 'sub' },
    { l: 'Shares added from equity awards (m)', v: F('dil'), u: 'm1', ed: 'dil', c: 'sub' },
    { g: 'Balance sheet (period-end)' }, { l: 'Cash and short-term investments', v: F('cash'), u: 'bn' }, { l: 'Debt', v: r => fin(r.debt) ? -r.debt : null, u: 'bn' }, { l: 'Net cash', v: F('net_cash'), u: 'bn', c: 'tot' },
    { l: 'Net PP&E', v: F('ppe'), u: 'bn' }, { l: 'Goodwill', v: F('gw'), u: 'bn' }, { l: 'Acquired intangibles', v: F('intang'), u: 'bn' }, { l: 'Net working capital', v: F('nwc'), u: 'bn' }, { l: 'Other assets less other liabilities', v: F('oth_net'), u: 'bn' },
    { g: 'Book value' }, { l: 'Book value, start of period', v: F('eq_open'), u: 'bn', c: 'sub' }, { l: '+ Net income (GAAP)', v: F('ni_rep'), u: 'bn', c: 'sub' }, { l: '+ Stock-based compensation', v: F('sbc'), u: 'bn', c: 'sub' },
    { l: '− Share repurchases', v: r => fin(r.buyback) ? -r.buyback : null, u: 'bn', c: 'sub' }, { l: 'Other movements', v: F('bv_oth'), u: 'bn', c: 'sub' },
    { l: 'Book value (shareholders\' equity)', v: F('equity'), u: 'bn', c: 'tot' }, { l: 'Tangible book value (less goodwill and intangibles)', v: F('tbv'), u: 'bn' }, { l: 'Tangible book ex net cash', v: F('tbv_xc'), u: 'bn' },
    { l: 'Period-end diluted shares (m)', v: F('sh_ye'), u: 'm1' }, { l: 'Book value per share ($)', v: F('bvps'), u: 'ps', c: 'tot' },
    { l: 'Tangible book per share ($)', v: F('tbvps'), u: 'ps' }, { l: 'Tangible book ex net cash per share ($)', v: F('tbv_xcps'), u: 'ps' }, ROE('ni_rep')],
  SB: [['Revenue ($bn)', r => r.rev / 1000, 'rev', 1e3, 1], ['Data Center revenue ($bn)', r => r.dc / 1000, 'dc', 1e3, 1], ['Gross margin', r => r.gm, 'gm', null, 'p'], ['Operating margin (non-GAAP)', r => r.op_m, 'op_m', null, 'p'],
    ['EPS (non-GAAP, $)', r => r.eps, 'eps', 1, 2], ['FCF per share ($)', r => r.fcfps, 'fcfps', 1, 2], ['Capex ($bn)', r => r.capex / 1000, null, 1e3, 2], ['Net cash ($bn)', r => r.net_cash / 1000, null, 1e3, 1]],
  hideDefault: { groups: ['Book value'], extras: /rpo|billing/i }, noPB: true,
  hist(r) { r.stub = false; },
  post: (q, D, i) => ({ dil: D.dil[i], debt: q.cur_debt + q.lt_debt }),
  derive(r) {
    r.gm = dv(r.gp, r.rev); r.op_m = dv(r.op, r.rev); r.opex_pct = dv(r.opex_ng, r.rev); r.capex_pct = dv(r.capex, r.rev); r.cfo_m = dv(r.cfo, r.rev);
    if (!fin(r.gp_mix)) { const m = sum(r.gpu_gm * r.gpu, r.cpu_gm * r.srv, r.client_gm * r.client, r.gaming_gm * r.gaming, r.emb_gm * r.emb); r.gp_mix = fin(m) ? m : null; }
    r.gm_mix = dv(r.gp_mix, r.rev); r.gm_adj = fin(r.gm) && fin(r.gm_mix) ? r.gm - r.gm_mix : null;
    r.cfo_gap = fin(r.op_m) && fin(r.cfo_m) ? r.op_m - r.cfo_m : null;
    r.sbc_pct = dv(r.sbc, sum(r.sga, r.rd));
    r.pre_ng = fin(r.int_inc) ? r.op - r.int_inc - r.int_exp : r.pre_ng; r.pf_tax_r = dv(r.pf_tax_amt, r.pre_ng); r.nonop = fin(r.pre_ng) ? r.pre_ng - r.op : null;
    r.eps_rep = dv(r.ni_rep, r.shares); r.eps = fin(r.eps) && !r.isFy && !fin(r.ni) ? r.eps : dv(r.ni, r.shares);
    r.bb_pct = fin(r.fcf) && r.fcf > 0 && fin(r.buyback) ? r.buyback / r.fcf : null;
    r.intang_t = sum(r.gw, r.intang); r.nwc = sum(r.ar, r.inv, r.oca, -r.ap, -r.ocl_c, -r.ocl); r.oth_net = sum(r.olta, -r.oltl);
    r.bv_oth = fin(r.eq_open) && fin(r.ni_rep) && fin(r.equity) ? r.equity - r.eq_open - r.ni_rep - (r.sbc || 0) - (r.div || 0) + (r.buyback || 0) : null;
  },
  FLOWS: ['gpu', 'srv', 'dc', 'client', 'gaming', 'emb', 'rev', 'gp_mix', 'gp', 'gp_rep', 'sga', 'rd', 'sbc', 'opex_ng', 'op', 'op_rep', 'da', 'ebitda', 'int_inc', 'int_exp', 'pre_ng', 'pf_tax_amt', 'ni', 'ni_rep',
    'cfo', 'capex', 'fcf', 'buyback', 'div', 'sh_bb', 'dil'],
  STOCKS: ['cash', 'equity', 'ppe', 'gw', 'intang', 'ar', 'inv', 'ap', 'ocl', 'ocl_c', 'oca', 'olta', 'oltl', 'cur_debt', 'lt_debt', 'debt', 'sh_eop'],
  agg(r, qs) {
    r.gpu_gm = wavg(qs, 'gpu_gm', 'gpu'); r.cpu_gm = wavg(qs, 'cpu_gm', 'srv'); r.client_gm = wavg(qs, 'client_gm', 'client'); r.gaming_gm = wavg(qs, 'gaming_gm', 'gaming'); r.emb_gm = wavg(qs, 'emb_gm', 'emb');
    r.bb_px = fin(r.sh_bb) && r.sh_bb > 0 ? r.buyback / r.sh_bb : qs.every(x => fin(x.bb_px)) ? qs.reduce((a, x) => a + x.bb_px, 0) / 4 : null;
  },
  place(t) {
    if (/gross/.test(t)) return 'Gross margin (non-GAAP)';
    if (/cash flow|fcf|capex|buyback|repurchas|dividend/.test(t)) return 'Cash flow and capital return';
    if (/segment|rpo|billing|kpi|revenue/.test(t)) return 'Revenue by segment';
    if (/opex|operating|eps|margin|consensus|beat|guid|warrant|profit|expense/.test(t)) return 'Income statement (non-GAAP)'; return '_end';
  },
  src: I => `Every case is recalculated with the model's own formulas; all three analyst cases match the model, recalculated, to within $0.01m every quarter (${I.meta.check || 'checked at build'}). Consensus: Visible Alpha, as pasted in the model. 3Q26 reported: FactSet (statements) and the analyst's Quarterly Review sheet (non-GAAP lines). The GPU / CPU split inside Data Center is the analyst's estimate.`,
  pdfFoot: 'consensus Visible Alpha (in the model); 3Q26 reported FactSet and the QR sheet' };
PROF.SNOW = {
  unit: 'US$ m', cur: '$', big: ['$', 'bn'], ps: 1, shM: 1, psd: 2, valYears: ['FY27', 'FY28', 'FY29', 'FY30'],
  yrs: { sb: ['FY27', 'FY28', 'FY29', 'FY30'], vs: ['FY27', 'FY28'], ann: ['FY25', 'FY26', 'FY27', 'FY28', 'FY29', 'FY30'], qm: '4Q26A' },
  growthNote: 'Product revenue = NRR x product revenue a year earlier + net new customers x revenue per new customer. Professional services and G&A grow y/y on the same quarter a year earlier: type a year there and an even rate is solved for. Net adds, buybacks and award shares are quarterly flows (a year is split evenly).',
  DRV: {
    nrr: { t: 'pct', lv: 'nrr' }, adds: { t: 'num', lv: 'adds', flow: 1 }, avg_g: { t: 'pct', lv: 'avg_g' }, ps_g: { t: 'pct', lv: 'ps', g: 1 }, ltdef: { t: 'pct', lv: 'ltdef' },
    gm: { t: 'pct', lv: 'gm' }, sm_pct: { t: 'pct', lv: 'sm_pct' }, ga_g: { t: 'pct', lv: 'ga', g: 1 }, rd_pct: { t: 'pct', lv: 'rd_pct' },
    cfo_m: { t: 'pct', lv: 'cfo_m' }, capex_pct: { t: 'pct', lv: 'capex_pct' }, pf_tax: { t: 'pct', lv: 'pf_tax_r' },
    bb_amt: { t: 'num', lv: 'buyback', flow: 1 }, bb_px: { t: 'num', lv: 'bb_px' }, eso: { t: 'num', lv: 'eso', flow: 1 } },
  FIXED: ['bb_amt', 'bb_px', 'eso', 'pf_tax'],
  ROWS: [
    { g: 'Product revenue build' },
    { l: 'Product revenue', v: F('prod'), u: 'bn', cons: 'prod', c: 'tot' }, { l: 'Product revenue y/y', v: YY('prod'), u: 'p', c: 'sub' }, { l: 'Product revenue q/q', v: QQ('prod'), u: 'p', c: 'sub' },
    { l: 'Net revenue retention (history: reported TTM; forecast: the model driver)', v: F('nrr'), u: 'p', ed: 'nrr', cons: 'nrr' },
    { l: 'Retained revenue (NRR x product revenue a year earlier)', v: F('retained'), u: 'bn', c: 'sub' },
    { l: 'New-customer revenue', v: F('new_rev'), u: 'bn', c: 'sub' },
    { l: 'Net new customers', v: F('adds'), u: 'n', ed: 'adds' }, { l: 'Total customers', v: F('cust'), u: 'n', cons: 'cust' },
    { l: 'Revenue per new customer ($k)', v: F('avg_new'), u: 'n' }, { l: 'Revenue per new customer q/q', v: (r, P) => P.q ? gnm(r.avg_new, P.prev && P.prev.avg_new) : fin(r.avg_g) && Math.abs(r.avg_g) > 2 ? 'nm' : r.avg_g, u: 'p', ed: 'avg_g', c: 'sub' },
    { l: 'Customers > $1m TTM product revenue', v: F('cust_1m'), u: 'n', cons: 'cust_1m' }, { l: 'Forbes Global 2000 customers', v: F('g2k'), u: 'n' },
    { g: 'Revenue' },
    { l: 'Professional services and other', v: F('ps'), u: 'bn', cons: 'ps' }, { l: 'Professional services y/y', v: YY('ps'), u: 'p', ed: 'ps_g', c: 'sub' },
    { l: 'Total revenue', v: F('rev'), u: 'bn', cons: 'rev', c: 'tot' }, { l: 'Total revenue y/y', v: YY('rev'), u: 'p', c: 'sub' }, { l: 'Total revenue q/q', v: QQ('rev'), u: 'p', c: 'sub' },
    { l: 'Americas (reported)', v: F('rev_am'), u: 'bn' }, { l: 'Americas y/y', v: YY('rev_am'), u: 'p', c: 'sub' }, SHR('Americas', 'rev_am'),
    { l: 'EMEA (reported)', v: F('rev_emea'), u: 'bn' }, { l: 'EMEA y/y', v: YY('rev_emea'), u: 'p', c: 'sub' }, SHR('EMEA', 'rev_emea'),
    { l: 'Asia-Pacific and Japan (reported)', v: F('rev_apj'), u: 'bn' }, { l: 'APJ y/y', v: YY('rev_apj'), u: 'p', c: 'sub' }, SHR('APJ', 'rev_apj'),
    { g: 'Bookings and billings' },
    { l: 'Remaining performance obligations', v: F('rpo'), u: 'bn', cons: 'rpo' }, { l: 'RPO y/y', v: YY('rpo'), u: 'p', c: 'sub' },
    { l: 'RPO bookings (product revenue + change in RPO)', v: F('rpo_bk'), u: 'bn' }, { l: 'RPO bookings y/y', v: YY('rpo_bk'), u: 'p', c: 'sub' },
    { l: 'Current RPO (reported)', v: F('crpo'), u: 'bn' }, { l: 'Current RPO y/y', v: YY('crpo'), u: 'p', c: 'sub' },
    { l: 'Current RPO bookings (product revenue + change in cRPO)', v: F('crpo_bk'), u: 'bn' }, { l: 'Current RPO bookings y/y', v: YY('crpo_bk'), u: 'p', c: 'sub' },
    { l: 'Deferred revenue, current', v: F('st_def'), u: 'bn' }, { l: 'Deferred revenue, long-term % of current', v: F('ltdef'), u: 'p', ed: 'ltdef', c: 'sub' },
    { l: 'Total billings (revenue + change in deferred revenue)', v: F('billings'), u: 'bn', cons: 'billings' }, { l: 'Billings y/y', v: YY('billings'), u: 'p', c: 'sub' },
    { g: 'Margins and opex (non-GAAP)' },
    { l: 'Gross profit', v: F('gp'), u: 'bn' }, { l: 'Gross margin', v: F('gm'), u: 'p', ed: 'gm', cons: 'gm', c: 'tot' },
    { l: 'Product gross margin (non-GAAP, reported)', v: F('prod_gm'), u: 'p', c: 'sub' },
    { l: 'Sales and marketing', v: F('sm'), u: 'bn', cons: 'sm' }, { l: 'S&M, % of revenue', v: F('sm_pct'), u: 'p', ed: 'sm_pct', c: 'sub' },
    { l: 'Research and development', v: F('rd'), u: 'bn', cons: 'rd' }, { l: 'R&D, % of revenue', v: F('rd_pct'), u: 'p', ed: 'rd_pct', c: 'sub' },
    { l: 'General and administrative', v: F('ga'), u: 'bn', cons: 'ga' }, { l: 'G&A y/y (on the same quarter a year earlier)', v: YY('ga'), u: 'p', ed: 'ga_g', c: 'sub' }, { l: 'G&A, % of revenue', v: F('ga_pct'), u: 'p', c: 'sub' },
    { l: 'Opex (non-GAAP)', v: F('opex_ng'), u: 'bn' }, { l: 'Opex, % of revenue', v: F('opex_pct'), u: 'p', c: 'sub' },
    { l: 'Headcount (period-end)', v: F('hc'), u: 'n', cons: 'hc' }, { l: 'Headcount y/y', v: YY('hc'), u: 'p', c: 'sub' },
    { l: 'Operating profit (non-GAAP)', v: F('op'), u: 'bn', cons: 'op', c: 'tot' }, { l: 'Operating margin', v: F('op_m'), u: 'p', cons: 'op_m', c: 'sub' },
    { l: 'Stock-based compensation (held at the last quarter)', v: F('sbc'), u: 'bn' }, { l: 'SBC, % of revenue', v: F('sbc_pct'), u: 'p', c: 'sub' },
    { l: 'Operating profit (GAAP)', v: F('op_rep'), u: 'bn' }, { l: 'GAAP operating margin', v: F('op_rep_m'), u: 'p', c: 'sub' },
    { l: 'Non-GAAP less GAAP operating margin', v: F('gap_m'), u: 'pt', c: 'sub' },
    { l: 'D&A', v: F('da'), u: 'bn' }, { l: 'EBITDA (non-GAAP)', v: F('ebitda'), u: 'bn' },
    { g: 'EPS' },
    { l: 'Interest and other income', v: F('nonop'), u: 'bn' }, { l: 'Tax rate (non-GAAP)', v: F('pf_tax_r'), u: 'p', ed: 'pf_tax', c: 'sub' },
    { l: 'Net income (non-GAAP)', v: F('ni'), u: 'bn' }, { l: 'Diluted shares, non-GAAP (m)', v: F('shares'), u: 'm1' },
    { l: 'EPS (non-GAAP, $)', v: F('eps'), u: 'ps', cons: 'eps', c: 'tot' }, { l: 'EPS y/y', v: YY('eps'), u: 'p', c: 'sub' },
    { l: 'Net income (GAAP)', v: F('ni_rep'), u: 'bn' }, { l: 'EPS (GAAP, $; on non-GAAP shares)', v: F('eps_rep'), u: 'ps' },
    { g: 'Cash flow and capital return' },
    { l: 'Operating cash flow', v: F('cfo'), u: 'bn', cons: 'cfo' }, { l: 'Operating cash flow margin', v: F('cfo_m'), u: 'p', ed: 'cfo_m', c: 'sub' },
    { l: 'Capex', v: F('capex'), u: 'bn', cons: 'capex' }, { l: 'Capex, % of revenue', v: F('capex_pct'), u: 'p', ed: 'capex_pct', c: 'sub' },
    { l: 'Adjusted free cash flow', v: F('fcf'), u: 'bn', cons: 'fcf', c: 'tot' }, { l: 'Adjusted FCF margin', v: F('fcf_m'), u: 'p', c: 'sub' },
    { l: 'Adjusted FCF per share ($)', v: F('fcfps'), u: 'ps' }, { l: 'Adjusted FCF less SBC', v: F('fcf_sbc'), u: 'bn' }, { l: 'Adjusted FCF less SBC, margin', v: F('fcf_sbc_m'), u: 'p', c: 'sub' },
    { l: 'Share repurchases', v: F('buyback'), u: 'bn', ed: 'bb_amt' }, { l: 'Repurchase price ($)', v: F('bb_px'), u: 'ps', ed: 'bb_px', c: 'sub' },
    { l: 'Shares repurchased (m)', v: F('sh_bb'), u: 'm1', c: 'sub' }, { l: 'Shares added from equity awards (m)', v: F('eso'), u: 'm1', ed: 'eso', c: 'sub' },
    { l: 'Net dilution: period-end diluted shares y/y', v: YY('sh_ye'), u: 'p', c: 'sub' },
    { g: 'Cash and debt (period-end)' },
    { l: 'Cash and investments (incl. long-term)', v: F('cash'), u: 'bn' }, { l: 'Debt (incl. convertible notes)', v: r => fin(r.debt) ? -r.debt : null, u: 'bn' },
    { l: 'Net cash', v: F('net_cash'), u: 'bn', c: 'tot' }, { l: 'Period-end diluted shares, non-GAAP (m)', v: F('sh_ye'), u: 'm1' }],
  SB: [['Product revenue ($bn)', r => r.prod / 1000, 'prod', 1e3, 2], ['Total revenue ($bn)', r => r.rev / 1000, 'rev', 1e3, 2], ['Gross margin (non-GAAP)', r => r.gm, 'gm', null, 'p'],
    ['Operating margin (non-GAAP)', r => r.op_m, 'op_m', null, 'p'], ['EPS (non-GAAP, $)', r => r.eps, 'eps', 1, 2], ['Adjusted FCF ($bn)', r => r.fcf / 1000, 'fcf', 1e3, 2],
    ['Adjusted FCF per share ($)', r => r.fcfps, null, 1, 2], ['Net cash ($bn)', r => r.net_cash / 1000, null, 1e3, 1]],
  hideDefault: { groups: [], extras: /book value|equity/i }, noPB: true, dropQrCons: /^consensus/i,
  hist(r) { r.stub = false; },
  post: () => ({}),
  derive(r) {
    r.gm = dv(r.gp, r.rev); r.op_m = dv(r.op, r.rev); r.opex_pct = dv(r.opex_ng, r.rev); r.sm_pct = dv(r.sm, r.rev); r.rd_pct = dv(r.rd, r.rev); r.ga_pct = dv(r.ga, r.rev);
    r.capex_pct = dv(r.capex, r.rev); r.cfo_m = dv(r.cfo, r.rev); r.fcf_m = dv(r.fcf, r.rev); r.sbc_pct = dv(r.sbc, r.rev); r.op_rep_m = dv(r.op_rep, r.rev);
    r.fcf_sbc = fin(r.fcf) && fin(r.sbc) ? r.fcf - r.sbc : null; r.fcf_sbc_m = dv(r.fcf_sbc, r.rev);
    r.nonop = fin(r.pre_ng) && fin(r.op) ? r.pre_ng - r.op : null; r.pf_tax_r = dv(r.pf_tax_amt, r.pre_ng);
    r.eps = fin(r.eps) && !r.isFy && !fin(r.ni) ? r.eps : dv(r.ni, r.shares); r.eps_rep = dv(r.ni_rep, r.shares); if (!r.isFy) r.fcfps = dv(r.fcf, r.shares);
    r.ltdef = dv(r.lt_def, r.st_def); r.intang_t = sum(r.gw, r.intang);
    r.prod_gm = dv(r.gp_prod, r.prod); r.gap_m = fin(r.op_m) && fin(r.op_rep_m) ? r.op_m - r.op_rep_m : null;
    if (!fin(r.debt)) r.debt = sum(r.cur_debt, r.lt_debt);
  },
  FLOWS: ['prod', 'ps', 'rev', 'rev_am', 'rev_emea', 'rev_apj', 'rpo_bk', 'crpo_bk', 'gp_prod', 'retained', 'new_rev', 'adds', 'billings', 'gp', 'gp_rep', 'cogs', 'sm', 'ga', 'rd', 'opex_ng', 'op', 'op_rep', 'sbc', 'da', 'ebitda',
    'int_inc', 'int_exp', 'oth_inc', 'pre_ng', 'pf_tax_amt', 'ni', 'ni_rep', 'cfo', 'capex', 'fcf', 'fcf_raw', 'buyback', 'sh_bb', 'eso'],
  STOCKS: ['nrr', 'cust', 'avg_new', 'cust_1m', 'g2k', 'hc', 'rpo', 'crpo', 'st_def', 'lt_def', 'cash', 'cash0', 'corp_inv', 'lt_inv', 'equity', 'ppe', 'gw', 'intang', 'ar', 'ap',
    'oca', 'olta', 'ocl_c', 'oltl', 'cur_debt', 'lt_debt', 'debt', 'sh_eop', 'basic'],
  agg(r, qs) {
    r.avg_g = qs.every(x => fin(x.avg_g)) ? qs.reduce((a, x) => a + x.avg_g, 0) / 4 : null;
    r.bb_px = fin(r.sh_bb) && r.sh_bb > 0 ? r.buyback / r.sh_bb : qs.every(x => fin(x.bb_px)) ? qs.reduce((a, x) => a + x.bb_px, 0) / 4 : null;
    if (!qs.every(x => fin(x.eso))) r.eso = null;
  },
  place(t) {
    if (/gross/.test(t)) return 'Margins and opex (non-GAAP)';
    if (/fcf|cash flow|capex|buyback|repurchas/.test(t)) return 'Cash flow and capital return';
    if (/billing|rpo|deferred/.test(t)) return 'Bookings and billings';
    if (/retention|nrr|customer|product rev/.test(t)) return 'Product revenue build';
    if (/eps|net income/.test(t)) return 'EPS';
    if (/opex|operating|ebit|margin|s&m|r&d|g&a|expense|sbc/.test(t)) return 'Margins and opex (non-GAAP)';
    if (/revenue|segment/.test(t)) return 'Revenue'; return '_end';
  },
  src: I => `Every case is recalculated with the model's own formulas: the saved base case matches the model to within $0.01m every quarter, and the upside and downside match the Summary sheet's FY27 revenue, EPS and FCF per share (${I.meta.check || 'checked at build'}). Consensus: Visible Alpha, as pasted in the model's VA sheet (3Q27 there is the pre-print consensus). Net cash counts cash, corporate and long-term investments less all debt, including the convertible notes.`,
  pdfFoot: 'consensus Visible Alpha (in the model)' };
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
function ROE(nk) { const k = nk || 'ni'; return { l: 'Return on equity (annualized)', v: (r, P) => { const p = P.prev; return p && fin(r[k]) && fin(r.equity) && fin(p.equity) ? r[k] * (P.q ? 4 : 1) / ((r.equity + p.equity) / 2) : null; }, u: 'p' }; }
let PX = PROF['000660_KS'];
const use = s => { PX = PROF[s.id]; return s; };
const DRVK = () => Object.keys(PX.DRV);
const money = (x, d) => fin(x) ? PX.cur + nf(x, d == null ? PX.psd : d) : '–';
// year ranges shown; a company with a different fiscal calendar sets PX.yrs
const YR = () => Object.assign({ sb: ['FY26', 'FY27', 'FY28', 'FY29'], vs: ['FY27', 'FY28'], ann: ['FY24', 'FY25', 'FY26', 'FY27', 'FY28', 'FY29'], qm: '4Q25A' }, PX.yrs || {});
const bigU = x => fin(x) ? PX.big[0] + nf(x / 1000, 1) + PX.big[1] : '–';

const fmtU = (v, u) => v === 'nm' ? 'nm' : !fin(v) ? '–' : u === 'p' ? pf(v, 1) : u === 'pt' ? ptf(v, false) : u === 'usd' ? paren(Math.abs(+v).toFixed(Math.abs(v) < 1 ? 3 : 2), v < 0) : u === 'ps' ? nf(v, 2) : u === 'm1' ? nf(v, 1) : u === 'bn' && Math.abs(v) < 100 ? nf(v, 1) : nf(v, 0);
// a driver cell shows the same format as the row; typing accepts 5 or 5% for 5%, and (3) for -3
const inDisp = (v, u) => fin(v) ? fmtU(v, u) : '';
const inVal = (v, t) => !fin(v) ? '' : t === 'pct' ? (v * 100).toFixed(1) : t === 'num' ? String(Math.round(v * 100) / 100) : Math.round(v).toLocaleString('en-US');

const CSS = `.qc{margin:0 0 14px}.qc h3{margin:14px 0 6px;font-size:14px}.qc .qc-take{font-size:14px;line-height:1.5;margin:2px 0 8px}.qc .qc-take b{font-family:var(--f-mono)}
.qc .qc-bar{display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center;margin:6px 0;font-size:12.5px}.qc .qc-bar label{display:flex;gap:5px;align-items:center}
.qc select,.qc input.qc-n{font:inherit;font-size:12.5px;padding:2px 4px;border:1px solid var(--rule);border-radius:4px;background:var(--surface);color:var(--ink);max-width:100%}
.qc input.qc-n{width:52px;text-align:right}.qc .qc-chips{display:flex;gap:4px;flex-wrap:wrap}.qc .qc-chips button{font:inherit;font-size:12px;padding:3px 9px;border:1px solid var(--rule);border-radius:12px;background:var(--surface);color:var(--ink);cursor:pointer}
.qc .qc-chips button.on{background:var(--accent);border-color:var(--accent);color:#fff}.qc .qc-btn{font:inherit;font-size:12px;padding:3px 10px;border:1px solid var(--rule);border-radius:5px;background:var(--surface);color:var(--ink);cursor:pointer}
.qc .qc-btn.pri{background:var(--accent);border-color:var(--accent);color:#fff}.qc .qc-btn[disabled]{opacity:.5;cursor:default}
.qc .qc-wrap{overflow:auto;max-height:74vh;border:1px solid var(--rule);border-radius:6px;margin:4px 0 10px}
.qc table.qc-t{border-collapse:separate;border-spacing:0;font-size:12px;font-variant-numeric:tabular-nums;table-layout:fixed}
.qc .qc-t th,.qc .qc-t td{padding:3px 6px;border-bottom:1px solid var(--rule);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;text-align:right;background:var(--surface)}
.qc .qc-t thead th{position:sticky;top:0;z-index:2;background:var(--bg);font-weight:600}.qc .qc-t th.l,.qc .qc-t td.l{text-align:left;position:sticky;left:0;z-index:1;white-space:normal}
.qc .qc-t thead th.l{z-index:3}.qc .qc-t thead th.est{background:linear-gradient(var(--aim-est,transparent),var(--aim-est,transparent)),var(--bg)}.qc .qc-t tr.g td{background:var(--accent-wash);font-weight:700;text-align:left}
.qc .qc-t tr.sub td{color:var(--muted)}.qc .qc-t tr.sub td.l{padding-left:16px}.qc .qc-t tr.cs td{color:var(--muted);font-size:11px;font-style:italic}.qc .qc-t tr.cs td.l{padding-left:16px}
.qc .qc-t tr.tot td{font-weight:700}.qc .qc-t td.dr,.qc .qc-t td.dr input,.qc .qc-t td.dv{color:#1d4ed8;font-weight:600}.qc table.qc-t{table-layout:fixed!important}.qc .qc-t td.ch{background:var(--hl,#fff6c7)}
.qc .qc-t td input.qc-c{width:100%;font:inherit;text-align:right;border:1px solid transparent;border-radius:3px;background:transparent;padding:0 2px;box-sizing:border-box}
.qc .qc-t td input.qc-c:hover,.qc .qc-t td input.qc-c:focus{border-color:#1d4ed8;background:var(--surface)}
.qc .qc-x{border:0;background:none;color:var(--muted,#888);cursor:pointer;font-size:12px;padding:0 4px;margin-left:4px;opacity:0;vertical-align:baseline}.qc .qc-t tr:hover .qc-x,.qc .qc-t tr.hid .qc-x{opacity:1}.qc .qc-t tr.hid td{opacity:.45;text-decoration:line-through}.qc .qc-t tr.hid td .qc-x{text-decoration:none}
.qc .qc-t tr.pk td{background:var(--aim-est)}.qc .qc-t td.lt{text-align:left}
.qc .qc-src{font-size:11.5px;color:var(--muted);margin:4px 0}.qc .qc-msg{font-size:12px;color:var(--warn)}.qc .qc-ok{font-size:12px;color:var(--pos)}
.qc details{margin:6px 0}.qc summary{cursor:pointer;font-weight:600;font-size:13px}.qc .qc-flag{color:var(--warn)}.qc .qc-key{font-size:12px;margin:4px 0}.qc .qc-key b{color:#1d4ed8}.qc .qc-key i{background:var(--hl,#fff6c7);font-style:normal;padding:0 4px}
.qc-qr .qc-t{font-size:11px}.qc-qr .qc-t td.tx{white-space:normal;text-align:left;font-size:10px;line-height:1.25;overflow:hidden;text-overflow:clip;overflow-wrap:anywhere;vertical-align:top}
.qc-qr .qc-t td.tx .clip{display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden}.qc-qr .qc-t td.tx.txn{text-align:right;font-size:11px;vertical-align:middle}
.qc-qr .qc-t tr.gd td{color:#233fbf}.qc-qr .qc-t tr.gd td.l{font-style:italic}.qc-qr .qc-t tr.cm td{color:var(--muted)}.qc-qr .qc-t tr.cm td.l{font-style:italic}
.qc-qr .qc-t tr.qx td.l{font-style:italic}.qc-old>summary{cursor:pointer;font-weight:600;font-size:13px;margin:8px 0}`;
function css() { if (document.getElementById('qc-css')) return; const s = document.createElement('style'); s.id = 'qc-css'; s.textContent = CSS; document.head.appendChild(s); }

const ST = new Map();
let DB = null, MCP = null, DL = null, READY = null;
function ready() {
  if (READY) return READY;
  const c = window.claude;
  READY = (window.__qcTestDb ? Promise.resolve([window.__qcTestDb, null, null]) : c && typeof c.use === 'function'
    ? Promise.all([c.use('db').catch(() => null), c.use('mcp').catch(() => null), c.use('downloads').catch(() => null)]) : Promise.resolve([null, null, null])).then(([d, m, w]) => { DB = d; MCP = m; DL = w; });
  return READY;
}

// ---------- data ----------
async function load(id) {
  let s = ST.get(id); if (s && (s.I || s.loading)) return s.loading || s;
  s = { id, I: null, E: null, doc: null, qrDoc: null, work: null, show: 'my_base', qrCase: 'my_base', cons: true, msg: '', ok: '', px: null, pxd: '', pxs: '' };
  ST.set(id, s);
  s.loading = (async () => {
    const sup = SUP[id];
    if (!sup.eng()) await loadJs(sup.engine);
    s.E = sup.eng();
    const r = await fetch(sup.file); if (!r.ok) throw new Error('cases file ' + r.status); s.I = await r.json();
    use(s); s.HQ = histRows(s.I);
    await ready();
    if (DB) {
      try { const g = await DB.collection('qr_cases').doc(id).get(); s.doc = g && (g.exists === undefined || g.exists) && g.data ? (g.data() || null) : null; } catch (e) { s.msg = 'Saved cases did not load: ' + (e && e.message || e); }
      try { const g = await DB.collection('qr_model').doc(id).get(); s.qrDoc = g && (g.exists === undefined || g.exists) && g.data ? (g.data() || null) : null; } catch (e) { }
      try { const g = await DB.collection('qr_view').doc(id).get(); const v = g && (g.exists === undefined || g.exists) && g.data ? g.data() : null; if (v && Array.isArray(v.hide)) s.hide = new Set(v.hide); } catch (e) { }
    }
    if (!s.hide) s.hide = hideDefaults(s);
    s.work = normalize(s.doc, s.I);
    loadPx(s);
    return s;
  })();
  return s.loading;
}
function normalize(doc, I) {
  const d = clone(doc || {});
  d.ov = d.ov || {}; MINE.forEach(k => { d.ov[k] = d.ov[k] || {}; });
  d.seed = Object.assign({ my_base: 'an_base', my_down: 'an_down' }, d.seed || {});
  const dv0 = I.val_default || {};
  d.val = d.val || {};
  CASES.forEach(([k]) => { d.val[k] = Object.assign({}, (k.endsWith('down') ? dv0.down : dv0.base) || { m: 'pe', y: 'FY27', x: 7, bk: 'total' }, d.val[k] || {}); });
  d.pick = d.pick || { up: 'my_base', dn: 'my_down' };
  return d;
}
async function loadPx(s) {
  const I = s.I; s.px = I.price && I.price.v; s.pxd = I.price && I.price.d; s.pxs = I.price && I.price.src || '';
  if (!MCP) return;
  const s10 = new Date(Date.now() - 12 * 864e5).toISOString().slice(0, 10);
  try {
    const r = await MCP.callTool('FactSet', 'FactSet_GlobalPrices', { ids: [SUP[s.id].fs], data_type: 'prices', startDate: s10, fields: ['price'], adjust: 'SPLIT', request_id: 'qc-px-' + new Date().toISOString().slice(0, 10) }, { cache: { staleTime: 15 * 60e3, gcTime: 7 * 864e5 } });
    let best = null; ((r && r.payload && r.payload.data) || []).forEach(x => { if (x.price != null && (!best || x.date > best.date)) best = x; });
    if (best) { s.px = best.price; s.pxd = best.date; s.pxs = 'FactSet'; s.repaint && s.repaint(); }
  } catch (e) { }
}

// ---------- period rows ----------
function histRows(I) {
  const H = I.hist;
  const out = I.hq.map((lab, j) => {
    const r = { q: lab, est: false }; for (const k in H) r[k] = H[k][j];
    r.debt = (r.cur_debt || 0) + (r.lt_debt || 0);
    PX.hist(r, lab, I);
    return r;
  });
  out.forEach((r, j) => { r.eq_open = j ? out[j - 1].equity : null; derive(r); });
  return out;
}
function derive(r) {
  PX.derive(r);
  if (!fin(r.equity)) return r;
  r.sh_ye = r.sh_eop * PX.shM;
  r.net_cash = r.cash - r.debt; r.tbv = r.equity - r.intang_t; r.tbv_xc = r.tbv - r.net_cash;
  r.bvps = r.equity / r.sh_ye * PX.ps; r.tbvps = r.tbv / r.sh_ye * PX.ps; r.tbv_xcps = r.tbv_xc / r.sh_ye * PX.ps;
  return r;
}
function agg(qs, fy) {
  const r = { fy, q: fy, isFy: true, est: qs.some(x => x.est) };
  PX.FLOWS.forEach(k => { const v = qs.map(x => x[k]); r[k] = v.every(fin) ? v.reduce((a, b) => a + b, 0) : null; });
  PX.STOCKS.forEach(k => { r[k] = qs[3][k]; });
  PX.agg(r, qs);
  r.shares = qs.reduce((a, x) => a + x.shares, 0) / 4;                     // the models: FY EPS on average diluted shares
  r.eps = fin(r.ni) ? r.ni / r.shares * PX.ps : null; r.fcfps = fin(r.fcf) ? r.fcf / r.shares * PX.ps : null;
  r.eq_open = qs[0].eq_open;
  return derive(r);
}
function fyOf(q) { return 'FY' + q.slice(2, 4); }
function yearsOf(all) {
  const by = {}; all.forEach(r => { const f = fyOf(r.q); (by[f] = by[f] || []).push(r); });
  return Object.keys(by).sort().filter(f => by[f].length === 4).map(f => agg(by[f], f));
}

// ---------- cases ----------
function drivers(s, ck, noOv) {
  const I = s.I;
  if (AN[ck]) return Object.assign({}, Object.fromEntries(PX.FIXED.map(f => [f, I.fixed[f]])), I.cases[AN[ck]]);
  const seed = drivers(s, s.work.seed[ck] || SEED[ck]); if (noOv) return seed;
  const ov = s.work.ov[ck] || {}, out = Object.assign({}, seed);
  DRVK().forEach(k => { if (!seed[k]) return; out[k] = I.q.map((q, i) => { const o = ov[k] && ov[k][q]; return fin(o) ? +o : seed[k][i]; }); });
  return out;
}
function runCase(s, ck) {
  use(s);
  const D = drivers(s, ck), Q = s.E.run(s.I, D);
  let prev = s.HQ[s.HQ.length - 1];
  const F = Q.map((q, i) => { const r = Object.assign({}, q, { est: true, eq_open: prev.equity }, PX.post(q, D, i)); prev = r; return derive(r); });
  const all = s.HQ.concat(F), Y = yearsOf(all);
  return { all, F, Y, by: Object.fromEntries(Y.map(r => [r.fy, r])) };
}
function allCases(s) { const o = {}; CASES.forEach(([k]) => { o[k] = runCase(s, k); }); return o; }

// change a year: level drivers are set in each forecast quarter; growth drivers get one even q/q rate across the year's forecast quarters,
// found so the year's y/y lands on the number typed
function setYear(s, ck, k, fy, target) {
  use(s);
  const qs = s.I.q.filter(q => fyOf(q) === fy); if (!qs.length) return;
  const ov = s.work.ov[ck] || (s.work.ov[ck] = {}), keep = clone(ov[k] || {}), D = PX.DRV[k];
  const put = x => { ov[k] = Object.assign({}, keep); qs.forEach(q => { ov[k][q] = x; }); };
  if (!D.g) { put(D.flow ? target / qs.length : target); tidy(s, ck, k); return; }
  const yoy = x => { put(x); const R = runCase(s, ck), y = R.by[fy], p = R.by[prevFy(fy)]; return y && p ? gr(y[D.lv], p[D.lv]) : null; };
  let lo = -0.95, hi = 3; const flo = yoy(lo), fhi = yoy(hi);
  if (!fin(flo) || !fin(fhi)) { ov[k] = keep; return; }
  if (target < flo || target > fhi) { ov[k] = keep; if (!Object.keys(keep).length) delete ov[k]; return { lo: flo, hi: fhi, n: qs.length }; }
  for (let n = 0; n < 60; n++) { const m = (lo + hi) / 2, fm = yoy(m); if (fm < target) lo = m; else hi = m; }
  put((lo + hi) / 2); tidy(s, ck, k); return null;
}
function setQuarters(s, ck, k, qs, v) { use(s); const ov = s.work.ov[ck] || (s.work.ov[ck] = {}); ov[k] = ov[k] || {}; qs.forEach(q => { if (v == null) delete ov[k][q]; else ov[k][q] = v; }); tidy(s, ck, k); }
function tidy(s, ck, k) {   // keep only real changes
  const ov = s.work.ov[ck]; if (!ov || !ov[k]) return; const seed = drivers(s, ck, true);
  for (const q in ov[k]) { const i = s.I.q.indexOf(q); if (i < 0 || !fin(ov[k][q]) || Math.abs(ov[k][q] - seed[k][i]) < 1e-9) delete ov[k][q]; }
  if (!Object.keys(ov[k]).length) delete ov[k];
}

// ---------- consensus ----------
function consAt(s, k, r) {
  if (!k || !r) return null; const I = s.I;
  const get = kk => {
    if (r.isFy) { const cy = I.fy || [], j = cy.indexOf(r.fy + 'E') >= 0 ? cy.indexOf(r.fy + 'E') : cy.indexOf(r.fy + 'A'), a = (I.cons_fy || {})[kk]; return a && j >= 0 ? a[j] : null; }
    const L = I.cons_q_labels || [], j = L.indexOf(r.q), a = (I.cons_q || {})[kk]; return a && j >= 0 ? a[j] : null;
  };
  if (k === 'op_m') return dv(get('op'), get('rev'));
  const v = get(k); return v === 0 ? null : v;   // the model pastes 0 where Visible Alpha has no figure
}

// ---------- valuation ----------
function prevFy(fy) { return 'FY' + String(+fy.slice(2) - 1).padStart(2, '0'); }
function value(s, R, v) {
  const y = R.by[v.y]; if (!y) return { pt: null };
  const x = +v.x; let drv = null, pt = null, note = '';
  if (v.m === 'pe') { drv = y.eps; pt = x * drv; }
  else if (v.m === 'pfcf') { drv = y.fcfps; pt = x * drv; }
  else if (v.m === 'pb') { drv = v.bk === 'tangible' ? y.tbvps : v.bk === 'tangible_xc' ? y.tbv_xcps : y.bvps; pt = x * drv; }
  else if (v.m === 'evs') { const p = R.by[prevFy(v.y)] || y; drv = y.rev; pt = (x * drv + p.net_cash) / p.sh_ye * PX.ps; note = `net cash ${bigU(p.net_cash)} and ${nf(p.sh_ye, 0)}m shares at ${p.fy} year-end`; }
  return { drv, pt: fin(pt) ? pt : null, ret: fin(pt) && fin(s.px) ? pt / s.px - 1 : null, note };
}
function implied(s, R, fy) {
  const y = R.by[fy], p = R.by[prevFy(fy)] || y; if (!y || !fin(s.px)) return {};
  return { pe: s.px / y.eps, pfcf: s.px / y.fcfps, evs: (s.px * p.sh_ye / PX.ps - p.net_cash) / y.rev, pb: s.px / y.bvps, ptb: s.px / y.tbvps };
}

// ---------- tables ----------
function table(cols, body, o) {
  const lw = o.lw || 250, cw = o.cw || 84;
  return `<div class="qc-wrap" data-w="${o.w}"><table class="qc-t" style="width:${lw + cols.length * cw}px"><colgroup><col style="width:${lw}px">${cols.map(() => `<col style="width:${cw}px">`).join('')}</colgroup>
<thead><tr><th class="l">${esc(o.corner || '')}</th>${cols.map(c => `<th class="${c.est ? 'est' : ''}">${esc(c.h)}</th>`).join('')}</tr></thead><tbody>${body}</tbody></table></div>`;
}
// period columns: each {h, est, r, P}
function qCols(R, from, to) {
  const A = R.all, i0 = A.findIndex(r => r.q === from), i1 = A.findIndex(r => r.q === to);
  return A.slice(i0, i1 + 1).map((r, n) => { const i = i0 + n; return { h: r.q, est: r.est, r, P: { prev: A[i - 1], ya: A[i - 4], q: true } }; });
}
function yCols(R, fys) { return fys.map(f => { const r = R.by[f], p = R.by[prevFy(f)]; return r ? { h: f + (r.est ? 'E' : 'A'), est: r.est, r, P: { prev: p, ya: p, q: false } } : null; }).filter(Boolean); }
// stable keys for hiding: section + label (+ #n when a label repeats in a section)
function rowKeys() {
  if (PX.__keyed) return; let g = '', seen = {};
  let par = null;   // a 'sub' row (growth, % of revenue, margin) belongs to the line above it: hiding the line hides it too
  PX.ROWS.forEach(r => { if (r.g) { g = r.g; seen = {}; r.key = 'g|' + g; par = null; return; } const b = g + '|' + r.l; seen[b] = (seen[b] || 0) + 1; r.key = 'r|' + b + (seen[b] > 1 ? '#' + seen[b] : ''); if (r.c === 'sub') r.parent = par; else par = r.key; });
  PX.__keyed = true;
}
// rows hidden by default for a company (until Bobby changes them): whole sections, and analyst-sheet lines matching a pattern
function hideDefaults(s) {
  rowKeys(); const d = PX.hideDefault || {}, out = new Set();
  (d.groups || []).forEach(g => out.add('g|' + g));
  if (d.extras && s.qrDoc) (qrExtrasList(s) || []).forEach(x => { if (d.extras.test(x.lab + ' ' + x.sec)) out.add(x.k); });
  return out;
}
async function saveHide(s) {
  if (!DB) return;
  try { await DB.collection('qr_view').doc(s.id).set({ id: s.id, hide: [...s.hide], at: new Date().toISOString() }); } catch (e) { s.msg = 'Could not save the hidden rows: ' + (e && e.message || e); }
}
// the model rows for one case over the given columns; drivers are inputs (blue) when the case is one of mine
function modelBody(s, ck, cols, tbl, extra) {
  const ed = MINE.includes(ck), ov = ed ? (s.work.ov[ck] || {}) : {}, seed = ed ? runSeed(s, ck) : null, n = cols.length + 1;
  const isCh = (k, c) => { const o = ov[k] || {}; return c.r.isFy ? s.I.q.some(q => fyOf(q) === c.r.fy && fin(o[q])) : fin(o[c.r.q]); };
  let html = '', grp = '', gHid = false;
  const sh = !!s.showHid, H = s.hide;
  const lab = (key, txt, hid) => `<td class="l">${esc(txt)}<button class="qc-x" data-hide="${esc(key)}" title="${hid ? 'Show this row again' : 'Hide this row (also left out of the PDF)'}">${hid ? '↺' : '×'}</button></td>`;
  const flush = g => { if (gHid && !sh) return; (extra && extra[g] || []).forEach(x => { const hid = H.has(x.k) || gHid; if (hid && !sh) return;
    html += `<tr class="qx ${qxKind(x.lab)}${hid ? ' hid' : ''}">${lab(x.k, x.lab, H.has(x.k))}${x.vals.map(v => isNumTxt(v) ? `<td class="tx txn">${esc(v)}</td>` : `<td class="tx" title="${esc(v)}"><div class="clip">${esc(v)}</div></td>`).join('')}</tr>`; }); };
  rowKeys();
  PX.ROWS.forEach(row => {
    if (row.g) { if (grp) flush(grp); grp = row.g; gHid = H.has(row.key); if (gHid && !sh) return; html += `<tr class="g${gHid ? ' hid' : ''}"><td class="l" colspan="${n}">${esc(row.g)}<button class="qc-x" data-hide="${esc(row.key)}" title="${gHid ? 'Show this section again' : 'Hide this whole section'}">${gHid ? '↺' : '×'}</button></td></tr>`; return; }
    const rHid = H.has(row.key) || gHid || (row.parent && H.has(row.parent)); if (rHid && !sh) return;
    const cells = cols.map(c => {
      const v = row.v(c.r, c.P);
      const drv = isDrv(s, row, c);
      if (!drv || !ed) return `<td${drv ? ' class="dv" title="Model driver: pick My base or My downside to change it"' : ''}>${fmtU(v, row.u)}</td>`;
      const D = PX.DRV[row.ed], ch = isCh(row.ed, c), sv = row.v(seedRow(seed, c), seedP(seed, c));
      return `<td class="dr${ch ? ' ch' : ''}" title="${esc('Starting value ' + fmtU(sv, row.u) + (c.r.isFy ? ' · a change here resets the year\'s quarters' : ' · Shift+click copies it to later quarters'))}"><input class="qc-c" data-k="${row.ed}" data-p="${esc(c.r.isFy ? c.r.fy : c.r.q)}" data-t="${D.t}" data-tb="${tbl}" value="${esc(inDisp(v, row.u))}" aria-label="${esc(row.l + ' ' + c.h)}"></td>`;
    }).join('');
    html += `<tr class="${row.c || ''}${rHid ? ' hid' : ''}">${lab(row.key, row.l, H.has(row.key))}${cells}</tr>`;
    if (row.cons && s.cons) consRows(s, row, cols).forEach(x => { html += `<tr class="cs${rHid ? ' hid' : ''}"><td class="l">${esc(x.l)}</td>${x.cells.map((t, i) => `<td class="${x.cl ? cls(x.g[i]) : ''}">${esc(t)}</td>`).join('')}</tr>`; });
  });
  if (grp) flush(grp);
  if (extra && extra._end && extra._end.length) { gHid = H.has('g|_end'); if (!gHid || sh) { html += `<tr class="g${gHid ? ' hid' : ''}"><td class="l" colspan="${n}">Management commentary and other disclosures<button class="qc-x" data-hide="g|_end" title="${gHid ? 'Show this section again' : 'Hide this whole section'}">${gHid ? '↺' : '×'}</button></td></tr>`; flush('_end'); } }
  return html;
}
// a driver cell: the estimate columns where a driver can be changed (in My base or My downside)
function isDrv(s, row, c) { return !!row.ed && c.est && !(row.edOn === 'fy' && !c.r.isFy) && !(row.edOn === 'q' && c.r.isFy) && !(c.r.isFy && s.I.q.filter(q => fyOf(q) === c.r.fy).length < 4); }
// consensus under a line, in the QR standard's wording: Consensus (VA); Consensus y/y on $ lines; beat (reported) or gap (estimates), % for $ lines and points for margins
function consRows(s, row, cols) {
  const cv = cols.map(c => consAt(s, row.cons, c.r)); if (!cv.some(fin)) return [];
  const out = [{ l: 'Consensus (VA)', cells: cv.map(v => fmtU(v, row.u)) }];
  if (row.u !== 'p' && row.u !== 'n') {
    const g = cols.map((c, i) => { const ya = c.P.ya; if (!ya || !fin(cv[i])) return null; const b = !ya.est ? row.v(ya, {}) : consAt(s, row.cons, ya); return gnm(cv[i], b); });
    if (g.some(x => fin(x))) out.push({ l: 'Consensus y/y', cells: g.map(x => fmtU(x, 'p')) });
  }
  // Visible Alpha replaces consensus with the reported figure after a print, so a reported period that matches it exactly shows blank, not a zero beat
  const gap = cols.map((c, i) => { const v = row.v(c.r, c.P), cc = cv[i]; if (!fin(v) || !fin(cc)) return null; const g = row.u === 'p' ? v - cc : v < 0 || cc < 0 ? 'nm' : gr(v, cc); return !c.est && fin(g) && Math.abs(g) < 5e-4 ? null : g; });
  out.push({ l: 'Beat (A) / gap (E) vs consensus', cl: true, g: gap, cells: gap.map(x => x === 'nm' ? 'nm' : row.u === 'p' ? ptf(x) : fin(x) ? spf(x, 1) : '') });
  return out;
}
function runSeed(s, ck) { const w = s.work, o = w.ov; w.ov = Object.assign({}, o, { [ck]: {} }); try { return runCase(s, ck); } finally { w.ov = o; } }
function seedRow(R, c) { return c.r.isFy ? R.by[c.r.fy] : R.all.find(r => r.q === c.r.q); }
function seedP(R, c) { if (c.r.isFy) { const p = R.by[prevFy(c.r.fy)]; return { prev: p, ya: p, q: false }; } const i = R.all.findIndex(r => r.q === c.r.q); return { prev: R.all[i - 1], ya: R.all[i - 4], q: true }; }

const qxKind = lab => /^Gd:/.test(lab) ? 'gd' : /^Comment:/.test(lab) ? 'cm' : '';
const isNumTxt = v => /^\s*$|^\s*(nm|n\/a|[(+\-]?[$₩]?[\d.,]+(%|x|pts|bp)?\)?\s*(↑|↓|\(reit\.\))?)\s*$/i.test(String(v == null ? '' : v));
// guidance, implied and management lines from the analyst's Quarterly Review sheet, each with a key for hiding
function qrExtrasList(s) {
  const d = s.qrDoc; if (!d) return null;
  const rows = [], seen = {};
  (d.sections || []).forEach(sec => { let main = '';
    (sec.rows || []).forEach(r => {
      const lab0 = r.label || '';
      if (r.kind === 'main') main = lab0.replace(/\s*\([^)]*\)/g, '').trim();
      if (!(r.kind === 'gd' || r.kind === 'note' || /\((filed|mgmt)\)/i.test(lab0))) return;
      if (PX.dropQrCons && r.kind === 'gd' && PX.dropQrCons.test(lab0)) return;   // the page shows Visible Alpha consensus, y/y and beat under each line itself
      // a bare guidance/consensus line ("Consensus (VA)", "y/y growth") is named after the line it sits under
      const bare = r.kind === 'gd' && main && /^(consensus|beat|y\/y|q\/q|low|high|% |q - )/i.test(lab0) && lab0.toLowerCase().indexOf(main.toLowerCase()) < 0;
      rows.push({ r, sec: sec.name || '', lab: (r.kind === 'gd' ? 'Gd: ' : r.kind === 'note' ? 'Comment: ' : '') + (bare ? main + ' · ' : '') + lab0 });
    }); });
  (d.manual_rows || []).forEach(m => rows.push({ r: Object.assign({ manual: true }, m), sec: m.section || '', lab: m.label || '' }));
  rows.forEach(x => { const b = 'x|' + x.sec + '|' + x.lab; seen[b] = (seen[b] || 0) + 1; x.k = b + (seen[b] > 1 ? '#' + seen[b] : ''); });
  return rows;
}
function qrExtras(s, cols) {
  const d = s.qrDoc, L = qrExtrasList(s); if (!L) return {};
  const P = (d.periods || []).map(p => p.label), ovr = d.overrides || {}, out = {}, hid = new Set(d.hidden || []);
  L.forEach(x => {
    const r = x.r; if (r.rid && hid.has(r.rid)) return;
    const vals = cols.map(c => { const lab = c.r.isFy ? c.r.fy : c.r.q.replace(/[AE]$/, ''); if (r.manual) return (r.v || {})[lab] || ''; const j = P.indexOf(lab); const o = (ovr[r.rid] || {})[lab]; return o != null ? o : j >= 0 ? ((r.v || [])[j] || '') : ''; });
    if (!vals.some(v => String(v).trim())) return;
    if (vals.every(v => !String(v).trim() || /^FY\d\d[AE]?$/.test(String(v).trim()))) return;   // period-label rows, not content
    const g = PX.place((x.lab + ' ' + x.sec).toLowerCase());
    (out[g] = out[g] || []).push({ k: x.k, lab: x.lab, vals, g });
  });
  return out;
}

// ---------- view ----------
function view(co, host) {
  const id = idOf(co); if (!id) return;
  css();
  let box = host.querySelector('.qc-host'), qr = host.querySelector('.qc-qr');
  const old = [...host.children].find(x => x.matches && x.matches('section.panel') && !x.classList.contains('qc-host') && !x.classList.contains('qc-qr') && x.querySelector('.mq'));
  if (!box) { box = document.createElement('section'); box.className = 'panel qc-host'; host.insertBefore(box, host.firstElementChild); }
  if (!qr) { qr = document.createElement('section'); qr.className = 'panel qc-qr'; box.after(qr); }
  if (old && !old.closest('.qc-old')) { const det = document.createElement('details'); det.className = 'qc-old'; det.innerHTML = '<summary>Analyst\'s Quarterly Review sheet, as read from the model</summary>'; qr.after(det); det.appendChild(old); }
  box.innerHTML = `<div class="panel-h"><h2>${esc(co.t)} · Cases &amp; valuation</h2><span class="muted">five cases · my base and downside editable · to ${esc(YR().ann[YR().ann.length - 1])}</span></div><div class="qc"><p class="qc-src">Loading the model's cases…</p></div>`;
  qr.innerHTML = `<div class="panel-h"><h2>${esc(co.t)} · Quarterly review</h2><span class="muted">the model's lines plus guidance and management comments</span></div><div class="qc"></div>`;
  const el = box.querySelector('.qc'), eq = qr.querySelector('.qc');
  load(id).then(s => { s.repaint = () => { if (el.isConnected) paint(s, el, eq, co); }; paint(s, el, eq, co); })
    .catch(e => { el.innerHTML = `<p class="qc-msg">The cases did not load: ${esc(e && e.message || e)}</p>`; });
}

function paint(s, el, eq, co) {
  use(s);
  const I = s.I, W = s.work, R = allCases(s);
  const V = {}; CASES.forEach(([k]) => { V[k] = value(s, R[k], W.val[k]); });
  const up = V[W.pick.up], dn = V[W.pick.dn];
  const rr = up && dn && fin(up.ret) && fin(dn.ret) && dn.ret < 0 ? up.ret / -dn.ret : null;
  const dirty = JSON.stringify(stripMeta(W)) !== JSON.stringify(stripMeta(normalize(s.doc, I)));
  const vd = v => `${ML[v.m]}${v.m === 'pb' ? (v.bk === 'tangible' ? ' (tangible)' : v.bk === 'tangible_xc' ? ' (tangible ex net cash)' : '') : ''} ${nf(v.x, 1)}x ${v.y}`;
  const opt = (arr, v) => arr.map(([k, l]) => `<option value="${k}"${k === v ? ' selected' : ''}>${esc(l)}</option>`).join('');
  const used = k => k === W.pick.up ? ' · sets the upside' : k === W.pick.dn ? ' · sets the downside' : '';
  const saveBar = `<div class="qc-bar"><button class="qc-btn pri" data-a="save" ${dirty ? '' : 'disabled'}>Save</button><button class="qc-btn" data-a="discard" ${dirty ? '' : 'disabled'}>Discard changes</button>
  <span class="${s.msg ? 'qc-msg' : 'qc-ok'}">${esc(s.msg || s.ok || (dirty ? 'Unsaved changes.' : s.doc && s.doc.saved_at ? 'Saved ' + String(s.doc.saved_at).slice(0, 16).replace('T', ' ') + ' UTC.' : ''))}</span></div>`;
  const rt = x => fin(x) && x < 0 ? spf(x) : '(' + spf(x) + ')';
  const take = `<p class="qc-take">Upside <b>${money(up.pt, 0)}</b> <span class="${cls(up.ret)}">${rt(up.ret)}</span> on ${esc(CL[W.pick.up])}, ${esc(vd(W.val[W.pick.up]))}. Downside <b>${money(dn.pt, 0)}</b> <span class="${cls(dn.ret)}">${rt(dn.ret)}</span> on ${esc(CL[W.pick.dn])}, ${esc(vd(W.val[W.pick.dn]))}. Reward to risk <b>${fin(rr) ? nf(rr, 1) + 'x' : '–'}</b>. Price ${money(s.px)} (${esc([s.pxs, /^\d{4}-/.test(s.pxd || '') ? s.pxd : ''].filter(Boolean).join(', '))}).</p>`;
  const flags = []; MINE.forEach(k => { if (!countOv(W.ov[k])) flags.push(`${CL[k]} has no changes yet, so it equals ${CL[W.seed[k] || SEED[k]]}.`); }); (I.flags || []).forEach(f => flags.push(f));

  // valuation
  const L0 = s.HQ[s.HQ.length - 1], SH = L0.sh_ye, NC = L0.net_cash, tn = bigU;
  const mc0 = fin(s.px) ? s.px * SH / PX.ps : null;   // in the model's unit
  const PB = !PX.noPB || CASES.some(([k]) => W.val[k].m === 'pb');   // book-value columns only where book value matters
  const vcols = ['Method'].concat(PB ? ['Book'] : [], ['Year', 'Multiple', 'Driver', 'Price / target', 'vs price', 'Market cap', 'Net cash', 'EV', "Today's P/E", 'P/FCF', 'EV/Sales'], PB ? ['P/B', 'P/tangible B'] : []).map(h => ({ h }));
  const vt = `<h3>Valuation by case</h3><div class="qc-bar"><label>Upside uses <select data-pick="up">${opt(CASES, W.pick.up)}</select></label><label>Downside uses <select data-pick="dn">${opt(CASES, W.pick.dn)}</select></label></div>`
    + table(vcols, `<tr class="tot"><td class="l">Today</td><td></td>${PB ? '<td></td>' : ''}<td></td><td></td><td></td><td>${money(s.px)}</td><td></td><td>${tn(mc0)}</td><td>${tn(NC)}</td><td>${tn(fin(mc0) ? mc0 - NC : null)}</td><td></td><td></td><td></td>${PB ? '<td></td><td></td>' : ''}</tr>`
      + CASES.map(([k, l]) => { const v = W.val[k], r = V[k], im = implied(s, R[k], v.y), mc = fin(r.pt) ? r.pt * SH / PX.ps : null;
      return `<tr class="${used(k) ? 'pk' : ''}"><td class="l"><b>${esc(l)}</b><span class="muted">${used(k)}</span></td><td class="lt"><select data-v="${k}" data-f="m">${opt(PB ? METH : METH.filter(m => m[0] !== 'pb'), v.m)}</select></td>
      ${!PB ? '' : `<td class="lt">${v.m === 'pb' ? `<select data-v="${k}" data-f="bk">${opt([['total', 'Total'], ['tangible', 'Tangible'], ['tangible_xc', 'Tangible ex net cash']], v.bk)}</select>` : '<span class="muted">–</span>'}</td>`}
      <td class="lt"><select data-v="${k}" data-f="y">${opt(PX.valYears.map(y => [y, y]), v.y)}</select></td><td><input class="qc-n" data-v="${k}" data-f="x" value="${esc(v.x)}" inputmode="decimal">x</td>
      <td title="${esc(r.note || '')}">${v.m === 'evs' ? tn(r.drv) : money(r.drv)}</td><td><b>${money(r.pt, 0)}</b></td><td class="${cls(r.ret)}">${spf(r.ret)}</td>
      <td>${tn(mc)}</td><td>${tn(NC)}</td><td>${tn(fin(mc) ? mc - NC : null)}</td><td>${nf(im.pe, 1)}x</td><td>${nf(im.pfcf, 1)}x</td><td>${nf(im.evs, 1)}x</td>${PB ? `<td>${nf(im.pb, 2)}x</td><td>${nf(im.ptb, 2)}x</td>` : ''}</tr>`; }).join(''), { w: 'val', lw: 220, cw: 90, corner: 'Case' })
    + `<p class="qc-src">Market cap = price (or target) × ${nf(SH, 1)}m diluted shares at ${esc(L0.q)} period-end. Net cash = cash less debt at ${esc(L0.q)} (${tn(NC)}). Enterprise value = market cap less net cash. Driver = the case's EPS, FCF per share, revenue${PB ? ' or book value per share' : ''} in the year chosen. Today's multiples use that case's estimates for that year. EV/Sales adds the case's net cash at the prior year-end.${PB ? ' Book value per share = period-end equity / period-end shares, so repurchases lower it (cash and equity fall by the amount spent).' : ''}</p>`;

  // cases side by side
  const FYS = YR().sb, VS = YR().vs;
  const SB = PX.SB;
  const fm = (v, d) => d === 'p' ? pf(v) : nf(v, d);
  const cmp = (v, c, d) => d === 'p' ? (fin(v) && fin(c) ? v - c : null) : gr(v, c);
  const cmpT = (g, d) => d === 'p' ? ptf(g) : spf(g, 1);
  const sbCols = FYS.map(f => ({ h: f + 'E' })).concat(VS.map(f => ({ h: f + ' vs cons.' })));
  const sbs = `<details open><summary>Cases side by side</summary>` + table(sbCols, SB.map(([lab, get, ck, sc, d]) => {
    const cv = f => { const c = ck && consAt(s, ck, { isFy: true, fy: f }); return fin(c) ? (sc ? c / sc : c) : null; };
    return `<tr class="g"><td class="l" colspan="${sbCols.length + 1}">${esc(lab)}</td></tr>` + CASES.map(([k, l]) => `<tr><td class="l">${esc(l)}<span class="muted">${used(k)}</span></td>${FYS.map(f => `<td>${R[k].by[f] ? fm(get(R[k].by[f]), d) : '–'}</td>`).join('')}${VS.map(f => { const g = ck ? cmp(get(R[k].by[f]), cv(f), d) : null; return `<td class="${cls(g)}">${ck ? cmpT(g, d) : ''}</td>`; }).join('')}</tr>`).join('')
      + (ck ? `<tr class="cs"><td class="l">Consensus (Visible Alpha, in the model)</td>${FYS.map(f => `<td>${fm(cv(f), d)}</td>`).join('')}${VS.map(() => '<td></td>').join('')}</tr>` : '');
  }).join(''), { w: 'sbs', lw: 250, cw: 92, corner: 'Line · case' }) + `</details>`;

  // model: annual and quarterly, same rows
  const chips = (attr, cur) => `<span class="qc-chips">${CASES.map(([k, l]) => `<button data-${attr}="${k}" class="${k === cur ? 'on' : ''}">${esc(l)}</button>`).join('')}</span>`;
  const ck = s.show, RA = R[ck], ed = MINE.includes(ck);
  const aCols = yCols(RA, YR().ann);
  const qColsM = qCols(RA, YR().qm, I.q[I.q.length - 1]);
  const mod = `<h3>Model · ${esc(CL[ck])}</h3><div class="qc-bar">${chips('show', ck)}<label><input type="checkbox" data-a="cons" ${s.cons ? 'checked' : ''}> Show consensus</label><label><input type="checkbox" data-a="showhid" ${s.showHid ? 'checked' : ''}> Show hidden rows (${s.hide.size})</label>
  ${ed ? `<label>Starts from <select data-seed="${ck}">${opt(CASES.filter(c => AN[c[0]]), W.seed[ck] || SEED[ck])}</select></label><button class="qc-btn" data-a="reset" data-c="${ck}">Clear my changes</button>` : ''}</div>
  <p class="qc-key">${ed ? '<b>Blue</b> numbers are drivers you can change, by year or by quarter; <i>shaded</i> = changed. Type percentages as 5 for 5%. Change a year and its quarters are reset to an even path that hits it; change a quarter and the year re-adds. Shift+click a quarter to copy it to every later quarter.' : 'Analyst cases are read-only; their drivers are still shown in blue. Pick My base or My downside to change the blue drivers.'} ${esc(PX.growthNote)} ${esc(fyNote(I))} ${esc(PX.unit)} unless stated.</p>
  <h3>Annual</h3>${table(aCols, modelBody(s, ck, aCols, 'a'), { w: 'ann', lw: 260, cw: 92, corner: CL[ck] })}
  <h3>Quarterly</h3>${table(qColsM, modelBody(s, ck, qColsM, 'q'), { w: 'qtr', lw: 260, cw: 84, corner: CL[ck] })}`;

  const src = `<p class="qc-src">Source: ${esc(I.meta.analyst)}'s model ${I.meta.url ? `<a href="${esc(I.meta.url)}" target="_blank" rel="noopener">${esc(I.meta.file)}</a>` : esc(I.meta.file)}, saved ${esc(String(I.meta.modified).slice(0, 10))}; read ${esc(I.meta.built_at)}. ${esc(PX.src(I))} ${esc(I.meta.notes || '')}</p>`;
  el.innerHTML = take + (flags.length ? `<p class="qc-src qc-flag">${flags.map(esc).join(' ')}</p>` : '') + saveBar + vt + sbs + mod + src;

  // quarterly review
  const qk = s.qrCase, RQ = R[qk];
  const QW = qrWin(I, RQ), qrCols = qCols(RQ, QW.from, QW.to).concat(yCols(RQ, QW.fys));
  const fyA = QW.fys.filter(f => !RQ.by[f].est), fyE = QW.fys.filter(f => RQ.by[f].est), rng = a => a.length ? a[0] + (a.length > 1 ? '–' + a[a.length - 1] : '') : '';
  const X = qrExtras(s, qrCols);
  s.qrPrint = { cols: qrCols, ck: qk, extras: X };
  eq.innerHTML = `<div class="qc-bar"><label>Estimates from <select data-qrcase>${opt(CASES, qk)}</select></label><label><input type="checkbox" data-a="cons" ${s.cons ? 'checked' : ''}> Show consensus</label>
  <label><input type="checkbox" data-a="showhid" ${s.showHid ? 'checked' : ''}> Show hidden rows (${s.hide.size})</label><button class="qc-btn" data-a="hidedef">Default rows</button>
  <button class="qc-btn pri" data-a="pdf">Download PDF (one page wide)</button>${dirty ? '<button class="qc-btn" data-a="save">Save changes</button>' : ''}<span class="qc-msg" data-pdfmsg>${esc(s.pdfMsg || '')}</span></div>
  <p class="qc-key">${esc(QW.from.slice(0, 4))}–${esc(I.hq[I.hq.length - 1].slice(0, 4))} and ${esc(rng(fyA))} are reported; ${esc(I.q[0].slice(0, 4))} on and ${esc(rng(fyE))} are ${esc(CL[qk])}. Italic rows come from the analyst's Quarterly Review sheet: Gd (blue) = guidance or beat, in the column of the call that gave it; Comment (grey) = management. Consensus is Visible Alpha; it shows the reported figure once a quarter is out, so past beats come from the Gd rows. Negatives in ( ); beats in % for $ lines and pts for margins; nm = not meaningful. ${MINE.includes(qk) ? '<b>Blue</b> drivers can be changed here too.' : ''} ${esc(PX.unit)} unless stated.</p>`
    + table(qrCols, modelBody(s, qk, qrCols, 'qr', X), { w: 'qr', lw: 210, cw: 66, corner: (SUP[s.id].name || co.t) + ' · ' + CL[qk] });
  wire(s, el, eq, co);
}
function qrWin(I, R) {
  const y = PX.yrs || {}; if (y.qr && y.qrFy) return { from: y.qr[0], to: y.qr[1], fys: y.qrFy };
  const all = R.all.map(r => r.q), ia = all.indexOf(I.hq[I.hq.length - 1]);
  const fys = [...new Set(all.map(fyOf))].filter(f => R.by[f]), A = fys.filter(f => !R.by[f].est), E = fys.filter(f => R.by[f].est);
  return { from: all[Math.max(0, ia - 7)], to: all[Math.min(all.length - 1, ia + 4)], fys: A.slice(-2).concat(E.slice(0, 3)) };
}
function fyNote(I) { const f = fyOf(I.q[0]), n = I.hq.filter(h => fyOf(h) === f).length; return n ? `${f} has ${['no', 'one', 'two', 'three'][n]} reported quarter${n > 1 ? 's' : ''}, so change it through ${I.q[0].slice(0, 4)}.` : ''; }
function countOv(o) { let n = 0; for (const k in o || {}) for (const q in o[k]) if (fin(o[k][q])) n++; return n; }
function stripMeta(w) { const o = clone(w); delete o.saved_at; delete o.saved_by; delete o.model_file; return o; }

function wire(s, el, eq, co) {
  const W = s.work;
  const rp = () => { const keep = {}; document.querySelectorAll('.qc-wrap[data-w]').forEach(w => { keep[w.dataset.w] = [w.scrollLeft, w.scrollTop]; }); const y = window.scrollY;
    paint(s, el, eq, co); window.scrollTo(0, y); document.querySelectorAll('.qc-wrap[data-w]').forEach(w => { const k = keep[w.dataset.w]; if (k) { w.scrollLeft = k[0]; w.scrollTop = k[1]; } });
    const nf2 = s.nextFocus; s.nextFocus = null; if (nf2) { const t = document.querySelector(`input.qc-c[data-tb="${nf2.tb}"][data-k="${nf2.k}"][data-p="${nf2.p}"]`); if (t) { t.focus(); t.select(); } } };
  const both = sel => [...el.querySelectorAll(sel), ...eq.querySelectorAll(sel)];
  both('[data-show]').forEach(b => b.onclick = () => { s.show = b.dataset.show; rp(); });
  both('[data-qrcase]').forEach(x => x.onchange = () => { s.qrCase = x.value; rp(); });
  both('[data-pick]').forEach(x => x.onchange = () => { W.pick[x.dataset.pick] = x.value; s.ok = ''; rp(); });
  both('[data-v]').forEach(x => x.onchange = () => { const v = W.val[x.dataset.v], f = x.dataset.f; v[f] = f === 'x' ? (fin(parseFloat(x.value)) ? parseFloat(x.value) : v.x) : x.value; s.ok = ''; rp(); });
  both('[data-seed]').forEach(x => x.onchange = () => { W.seed[x.dataset.seed] = x.value; s.ok = ''; rp(); });
  both('[data-a="cons"]').forEach(c => c.onchange = () => { s.cons = c.checked; rp(); });
  both('[data-a="showhid"]').forEach(c => c.onchange = () => { s.showHid = c.checked; rp(); });
  both('[data-hide]').forEach(b => b.onclick = e => { e.preventDefault(); const k = b.dataset.hide; if (s.hide.has(k)) s.hide.delete(k); else s.hide.add(k); rp(); saveHide(s).then(() => { if (s.msg) rp(); }); });
  both('[data-a="hidedef"]').forEach(b => { let armed = false; b.onclick = () => { if (!armed) { armed = true; b.textContent = 'Click again to reset'; setTimeout(() => { armed = false; b.textContent = 'Default rows'; }, 4000); return; } s.hide = hideDefaults(s); rp(); saveHide(s); }; });
  both('[data-a="reset"]').forEach(b => { let armed = false; b.onclick = () => { if (!armed) { armed = true; b.textContent = 'Click again to clear'; setTimeout(() => { armed = false; b.textContent = 'Clear my changes'; }, 4000); return; } W.ov[b.dataset.c] = {}; s.ok = ''; rp(); }; });
  both('[data-a="discard"]').forEach(b => b.onclick = () => { s.work = normalize(s.doc, s.I); s.msg = ''; s.ok = ''; rp(); });
  both('[data-a="save"]').forEach(b => b.onclick = () => doSave(s, rp));
  both('[data-a="pdf"]').forEach(b => b.onclick = () => makePdf(s, co, b, eq));
  both('input.qc-c').forEach(inp => {
    const tb = inp.dataset.tb, ck = tb === 'qr' ? s.qrCase : s.show;
    const commit = fill => {
      const k = inp.dataset.k, p = inp.dataset.p, t = inp.dataset.t, raw0 = String(inp.value).replace(/[%,\s₩$x]|pts/g, ''), ng = /^\(.*\)$/.test(raw0), raw = raw0.replace(/[()]/g, '');
      const n = raw === '' ? null : parseFloat(raw) * (ng ? -1 : 1); if (raw !== '' && !fin(n)) return;
      const v = n == null ? null : t === 'pct' ? n / 100 : n;
      s.msg = '';
      if (/^FY/.test(p)) { if (v == null) setQuarters(s, ck, k, s.I.q.filter(q => fyOf(q) === p), null); else { const bad = setYear(s, ck, k, p, v); if (bad) s.msg = `${p} can only reach ${pf(bad.lo, 1)} to ${pf(bad.hi, 1)} y/y by changing its ${bad.n} forecast quarter${bad.n > 1 ? 's' : ''}; nothing was changed.`; } }
      else { const qi = s.I.q.indexOf(p); setQuarters(s, ck, k, fill ? s.I.q.slice(qi) : [p], v); }
      s.ok = ''; rp();
    };
    inp.addEventListener('change', () => commit(false));
    inp.addEventListener('click', e => { if (e.shiftKey && inp.value !== '' && !/^FY/.test(inp.dataset.p)) commit(true); });
    inp.addEventListener('keydown', e => {
      if (e.key === 'Enter') { e.preventDefault(); inp.blur(); return; }
      if (e.key === 'Tab') { const all = [...inp.closest('tr').querySelectorAll('input.qc-c')], i = all.indexOf(inp) + (e.shiftKey ? -1 : 1), t = all[i]; s.nextFocus = t ? { tb, k: t.dataset.k, p: t.dataset.p } : null; }
    });
  });
}
async function doSave(s, rp) {
  s.msg = ''; s.ok = '';
  if (!DB) { s.msg = 'Saving needs the page open on claude.ai.'; rp(); return; }
  const at = new Date().toISOString();
  const doc = Object.assign(stripMeta(s.work), { saved_at: at, model_file: s.I.meta.file, id: s.id });
  try {
    await DB.collection('qr_cases').doc(s.id).set(clone(doc));
    try { await DB.collection('qr_cases_log').doc(s.id + '__' + at.replace(/[^0-9]/g, '').slice(0, 14)).set({ id: s.id, at, doc: clone(doc) }); } catch (e) { }
    s.doc = clone(doc); s.work = normalize(s.doc, s.I); s.ok = 'Saved.';
  } catch (e) { s.msg = 'Save failed: ' + (e && e.message || e); }
  rp();
}

// ---------- PDF: the quarterly review, one page wide (landscape letter), as many pages tall as it needs ----------
const PDF_LIBS = ['https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js', 'https://cdnjs.cloudflare.com/ajax/libs/jspdf-autotable/3.8.2/jspdf.plugin.autotable.min.js'];
const latin = t => String(t == null ? '' : t).replace(/↑/g, ' up').replace(/↓/g, ' dn').replace(/\(₩\)/g, '(KRW)').replace(/₩/g, 'KRW ').replace(/[–—−]/g, '-').replace(/≥/g, '>=').replace(/≤/g, '<=').replace(/[‘’]/g, "'").replace(/[“”]/g, '"').replace(/…/g, '...').replace(/[^\x00-\xff]/g, '?');
function pdfRows(s) {
  use(s); rowKeys();
  const { cols, ck, extras } = s.qrPrint, out = [], n = cols.length + 1, H = s.hide;
  let grp = '', gHid = false;
  const ext = g => { if (gHid) return; (extras[g] || []).forEach(x => { if (!H.has(x.k)) out.push({ t: 'qx', k: qxKind(x.lab), cells: [x.lab].concat(x.vals), num: x.vals.map(isNumTxt) }); }); };
  PX.ROWS.forEach(row => {
    if (row.g) { if (grp) ext(grp); grp = row.g; gHid = H.has(row.key); if (!gHid) out.push({ t: 'g', cells: [row.g] }); return; }
    if (gHid || H.has(row.key) || (row.parent && H.has(row.parent))) return;
    out.push({ t: row.c || '', cells: [row.l].concat(cols.map(c => fmtU(row.v(c.r, c.P), row.u))), dr: cols.map(c => isDrv(s, row, c)) });
    if (row.cons && s.cons) consRows(s, row, cols).forEach(x => out.push({ t: 'cs', cells: [x.l].concat(x.cells) }));
  });
  if (grp) ext(grp);
  gHid = H.has('g|_end');
  if ((extras._end || []).some(x => !H.has(x.k)) && !gHid) { out.push({ t: 'g', cells: ['Management commentary and other disclosures'] }); ext('_end'); }
  out.forEach(r => { if (r.t === 'g') r.cells[0] = String(r.cells[0]).toUpperCase(); });
  return { head: [[SUP[s.id].name + ' - ' + PX.unit].concat(cols.map(c => c.h))], body: out, n, ck };
}
async function makePdf(s, co, btn, eq) {
  use(s);
  const msg = t => { s.pdfMsg = t; const m = eq.querySelector('[data-pdfmsg]'); if (m) m.textContent = t; };
  if (!DL && !window.__qcTestDl) { msg('PDF download needs the page open on claude.ai.'); return; }
  btn.disabled = true; msg('Building the PDF…');
  try {
    if (!(window.jspdf && window.jspdf.jsPDF)) await loadJs(PDF_LIBS[0]);
    if (typeof new window.jspdf.jsPDF().autoTable !== 'function') await loadJs(PDF_LIBS[1]);
    const doc = new window.jspdf.jsPDF({ orientation: 'landscape', unit: 'pt', format: 'letter' });
    const { head, body, n, ck } = pdfRows(s), PW = doc.internal.pageSize.getWidth(), M = 18, LW = 128, CW = (PW - 2 * M - LW) / (n - 1);
    const fs = n > 20 ? 5.2 : n > 16 ? 5.8 : 6.5;
    const title = latin(`${SUP[s.id].name} (${co.t}) - Quarterly review - estimates: ${CL[ck]} - price ${money(s.px)} (${[s.pxs, /^\d{4}-/.test(s.pxd || '') ? s.pxd : ''].filter(Boolean).join(', ')}) - printed ${new Date().toISOString().slice(0, 10)}`);
    const legend = latin(`${PX.unit} unless stated. Grey columns = estimates (${CL[ck]}). Blue = model drivers. Gd = guidance, in the column of the call that gave it (italic blue). Comment = management (italic grey). Negatives in ( ). Beats in % for $ lines, pts for margins. nm = not meaningful.`);
    const cols = s.qrPrint.cols, NAVY = [31, 56, 100], firstEQ = cols.findIndex(c => c.est && !c.r.isFy) + 1, firstFy = cols.findIndex(c => c.r.isFy) + 1, firstEFy = cols.findIndex(c => c.r.isFy && c.est) + 1;
    const colStyles = { 0: { cellWidth: LW, halign: 'left' } }; for (let i = 1; i < n; i++) colStyles[i] = { cellWidth: CW, halign: 'right' };
    doc.setFontSize(9); doc.setFont('helvetica', 'bold'); doc.text(title, M, M + 4); doc.setFont('helvetica', 'normal'); doc.setFontSize(6); doc.setTextColor(90); doc.text(legend, M, M + 12); doc.setTextColor(20);
    doc.autoTable({
      head: head.map(r => r.map(latin)), startY: M + 18, margin: { left: M, right: M, top: M + 6, bottom: M + 6 }, tableWidth: PW - 2 * M, theme: 'plain', showHead: 'everyPage',
      styles: { fontSize: fs, cellPadding: { top: 1, bottom: 1, left: 1.5, right: 1.5 }, overflow: 'linebreak', lineColor: [225, 228, 235], lineWidth: 0.3, textColor: [20, 20, 20] },
      headStyles: { fontStyle: 'bold', fillColor: NAVY, textColor: 255, halign: 'right' }, columnStyles: colStyles,
      body: body.map(r => r.t === 'g' ? [{ content: latin(r.cells[0]), colSpan: n, styles: { fontStyle: 'bold', fillColor: [220, 227, 238], halign: 'left' } }]
        : r.cells.map((c, i) => ({ content: latin(c), styles: Object.assign({},
          r.t === 'tot' ? { fontStyle: 'bold' } : {}, r.t === 'sub' || r.t === 'cs' ? { textColor: [100, 106, 120] } : {}, r.t === 'cs' ? { fontStyle: 'italic' } : {},
          r.t === 'qx' ? Object.assign({ fontStyle: 'italic', textColor: r.k === 'gd' ? [35, 63, 191] : r.k === 'cm' ? [102, 102, 102] : [20, 20, 20] }, i ? { halign: r.num[i - 1] ? 'right' : 'left', fontSize: r.num[i - 1] ? fs : fs - 0.6 } : {}) : {},
          i && r.dr && r.dr[i - 1] ? { textColor: [29, 78, 216], fontStyle: 'bold' } : {},
          i === 0 && (r.t === 'sub' || r.t === 'cs') ? { cellPadding: { top: 1, bottom: 1, left: 6, right: 1.5 } } : {}) }))),
      didParseCell: d => { if (d.section === 'head' && d.column.index === 0) d.cell.styles.halign = 'left'; const c = cols[d.column.index - 1]; if (d.section === 'body' && c && c.est && !d.cell.styles.fillColor) d.cell.styles.fillColor = [242, 242, 242]; },
      didDrawCell: d => { const i = d.column.index; if (i && (i === firstEQ || i === firstFy || i === firstEFy)) { doc.setDrawColor(...NAVY); doc.setLineWidth(i === firstFy ? 1.1 : 0.6); doc.line(d.cell.x, d.cell.y, d.cell.x, d.cell.y + d.cell.height); doc.setDrawColor(225, 228, 235); doc.setLineWidth(0.3); } },
      didDrawPage: () => { const ph = doc.internal.pageSize.getHeight(); doc.setFontSize(6); doc.setTextColor(120); doc.text(latin(`SRS · Quarterly Reviews · Internal. Source: ${s.I.meta.analyst}'s model ${s.I.meta.file}; ${PX.pdfFoot}. Page ${doc.internal.getNumberOfPages()}`), M, ph - 8); doc.setTextColor(20); }
    });
    const blob = doc.output('blob'), name = `${SUP[s.id].name.replace(/\s+/g, '_')}_Quarterly_Review_${new Date().toISOString().slice(0, 10)}.pdf`;
    if (window.__qcTestDl) window.__qcTestDl(blob, name); else await DL.save({ filename: name, data: blob });
    msg('');
  } catch (e) {
    const c = e && e.code;
    msg(c === 'declined' ? '' : c === 'unavailable' || c === 'not_granted' || c === 'capability_disabled' ? 'PDF download is not available in this view.' : 'The PDF did not build: ' + (e && e.message || e));
  } finally { btn.disabled = false; }
}

// ---------- hook into the Quarterly review tab ----------
function hook() {
  const orig = window.__mqView; if (!orig || orig.__qc) return !!orig;
  const wrapped = function (co, host) { const r = orig.apply(this, arguments); try { if (idOf(co)) view(co, host); } catch (e) { console.error('qr cases', e); } return r; };
  wrapped.__qc = true; window.__mqView = wrapped;
  const m = /^#stocks\/([^/]+)\/mqr/.exec(location.hash || ''); const body = document.getElementById('sk-body');
  if (m && body && !body.querySelector('.qc-host')) { const key = decodeURIComponent(m[1]); view({ key, t: key.replace('-', ' ') }, body); }
  return true;
}
if (!hook()) { let n = 0; const t = setInterval(() => { if (hook() || ++n > 200) clearInterval(t); }, 100); }
window.__qrCases = { view, load, ST, SUP, idOf, runCase, setYear, setQuarters, agg, histRows };
})();

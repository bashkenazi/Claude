/* qr/cases.js (Bobby Tech Daily) — "Cases & valuation" and the model-driven "Quarterly review" on a stock's Quarterly review tab (#stocks/<key>/mqr).
   Five cases: Analyst upside, base and downside (read from the analyst's SRS model) and My base and My downside (start as copies of an
   analyst case; Bobby changes the drivers by quarter or by year; only his changes are saved, keyed by quarter label, so they carry over
   when the analyst's model is refreshed). Every case is recalculated with a port of the model's own build (hynix-engine.js for SK Hynix).
   One row list drives the annual table, the quarterly table and the quarterly review, so all three show the same lines.
   Valuation: each case picks P/E, P/FCF, EV/Sales or P/B (total, tangible, tangible ex net cash), a year and a multiple; Bobby picks
   which case sets the upside and which the downside.
   Data: qr/cases/<ID>.json (built by jobs/quarterly-review-cases/build_cases.py). Guidance, implied and management-comment lines come
   from the analyst's Quarterly Review sheet (page db qr_model/<ID>). Saves: qr_cases/<ID> and qr_cases_log/<ID>__<ts>.
   Price: FactSet, live. PDF: jsPDF + AutoTable (cdnjs), one page wide, through the downloads capability. */
(function () {
'use strict';
const SUP = { '000660_KS': { file: 'qr/cases/000660_KS.json', engine: 'qr/hynix-engine.js', fs: '000660-KR', name: 'SK Hynix' } };
const idOf = co => { for (const k of [co && co.key, co && co.t, co && co.bbg]) { if (!k) continue; const id = String(k).toUpperCase().replace(/ EQUITY$/, '').replace(/[^A-Z0-9]/g, '_'); if (SUP[id]) return id; } return null; };
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const fin = x => x != null && x !== '' && isFinite(x);
const clone = o => JSON.parse(JSON.stringify(o == null ? {} : o));
const nf = (x, d) => fin(x) ? (Math.abs(x) < 0.5 && (d == null || d === 0) ? 0 : +x).toLocaleString('en-US', { maximumFractionDigits: d == null ? (Math.abs(x) >= 100 ? 0 : Math.abs(x) >= 10 ? 1 : 2) : d, minimumFractionDigits: d == null ? 0 : d }) : '–';
const pf = (x, d) => fin(x) ? (x * 100).toFixed(d == null ? 1 : d) + '%' : '–';
const spf = (x, d) => fin(x) ? (x >= 0 ? '+' : '') + (x * 100).toFixed(d == null ? 0 : d) + '%' : '–';
const cls = x => fin(x) ? (x > 0 ? 'c-pos' : x < 0 ? 'c-neg' : '') : '';
const dv = (a, b) => fin(a) && fin(b) && b ? a / b : null;
const gr = (a, b) => fin(a) && fin(b) && b ? a / b - 1 : null;
const loadJs = src => new Promise((ok, no) => { const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = () => no(new Error('could not load ' + src)); document.head.appendChild(s); });

const CASES = [['an_up', 'Analyst upside'], ['an_base', 'Analyst base'], ['an_down', 'Analyst downside'], ['my_base', 'My base'], ['my_down', 'My downside']];
const CL = Object.fromEntries(CASES);
const AN = { an_up: 'up', an_base: 'base', an_down: 'down' };
const MINE = ['my_base', 'my_down'];
const SEED = { my_base: 'an_base', my_down: 'an_down' };
const METH = [['pe', 'P/E', 'EPS'], ['pfcf', 'P/FCF', 'FCF/share'], ['evs', 'EV/Sales', 'Revenue'], ['pb', 'P/B', 'Book value/share']];
const ML = Object.fromEntries(METH.map(m => [m[0], m[1]]));
// drivers Bobby can change: t = how it is typed (pct, fx, won); lv = the row field it sets; g = a growth driver (q/q by quarter)
const DRV = {
  hbm_bits_g: { t: 'pct', lv: 'hbm_bits', g: 1 }, hbm_px_g: { t: 'pct', lv: 'hbm_px', g: 1 }, hbm_margin: { t: 'pct', lv: 'hbm_m' },
  ddr_bits_g: { t: 'pct', lv: 'ddr_bits', g: 1 }, ddr_px_g: { t: 'pct', lv: 'ddr_px', g: 1 }, ddr_cost_g: { t: 'pct', lv: 'ddr_cpb', g: 1 },
  nand_bits_g: { t: 'pct', lv: 'nand_bits', g: 1 }, nand_px_g: { t: 'pct', lv: 'nand_px', g: 1 }, nand_cost_g: { t: 'pct', lv: 'nand_cpb', g: 1 },
  fx: { t: 'fx', lv: 'fx' }, sga_g: { t: 'pct', lv: 'sga', g: 1 }, tax: { t: 'pct', lv: 'tax_r' }, cfo_margin: { t: 'pct', lv: 'cfo_m' },
  capex_pct: { t: 'pct', lv: 'capex_pct' }, bb_pct: { t: 'pct', lv: 'bb_pct' }, price: { t: 'won', lv: 'bb_px' } };
const DKEYS = Object.keys(DRV);
const FIXED_DRV = ['hbm_bits_g', 'ddr_cost_g', 'nand_cost_g', 'fx', 'tax', 'bb_pct', 'price'];

// ---------- the one row list (annual, quarterly and quarterly review) ----------
// v(r, P): r = a period row; P.prev = the period before (quarter before, or year before), P.ya = same period a year earlier, P.q = quarterly
const G = k => (r, P) => gr(r[k], P.prev && P.prev[k]);
const YY = k => (r, P) => gr(r[k], P.ya && P.ya[k]);
const QQ = k => (r, P) => P.q ? gr(r[k], P.prev && P.prev[k]) : null;
const F = k => r => r[k];
const ROWS = [
  { g: 'Currency' }, { l: 'KRW per US$', v: F('fx'), u: 'fx', ed: 'fx' },
  { g: 'HBM' }, { l: 'HBM bits (m Gb)', v: F('hbm_bits'), u: 'm' }, { l: 'Bits growth', v: G('hbm_bits'), u: 'p', ed: 'hbm_bits_g', c: 'sub' },
  { l: 'HBM ASP (US$/Gb)', v: F('hbm_px'), u: 'usd' }, { l: 'ASP growth', v: G('hbm_px'), u: 'p', ed: 'hbm_px_g', c: 'sub' },
  { l: 'HBM revenue', v: F('hbm_rev'), u: 'bn', cons: 'hbm_rev' }, { l: 'HBM operating margin', v: F('hbm_m'), u: 'p', ed: 'hbm_margin' }, { l: 'HBM operating profit', v: F('hbm_op'), u: 'bn' },
  { g: 'Conventional DRAM' }, { l: 'Bits (m Gb)', v: F('ddr_bits'), u: 'm' }, { l: 'Bits growth', v: G('ddr_bits'), u: 'p', ed: 'ddr_bits_g', c: 'sub' },
  { l: 'ASP (US$/Gb)', v: F('ddr_px'), u: 'usd' }, { l: 'ASP growth', v: G('ddr_px'), u: 'p', ed: 'ddr_px_g', c: 'sub' },
  { l: 'Cost per bit (US$/Gb)', v: F('ddr_cpb'), u: 'usd' }, { l: 'Cost per bit growth', v: G('ddr_cpb'), u: 'p', ed: 'ddr_cost_g', c: 'sub' },
  { l: 'Conventional DRAM revenue', v: F('ddr_rev'), u: 'bn' }, { l: 'Conventional DRAM operating profit', v: F('ddr_op'), u: 'bn' }, { l: 'Operating margin', v: F('ddr_m'), u: 'p', c: 'sub' },
  { g: 'Total DRAM (HBM + conventional)' }, { l: 'Bits (m Gb)', v: F('dram_bits'), u: 'm', cons: 'dram_bits' }, { l: 'Bits growth', v: G('dram_bits'), u: 'p', c: 'sub' },
  { l: 'ASP (US$/Gb)', v: F('dram_px'), u: 'usd', cons: 'dram_px' }, { l: 'ASP growth', v: G('dram_px'), u: 'p', c: 'sub' },
  { l: 'DRAM revenue', v: F('dram_rev'), u: 'bn', cons: 'dram_rev', c: 'tot' }, { l: 'HBM share of DRAM revenue', v: F('hbm_sh'), u: 'p', c: 'sub' },
  { l: 'DRAM operating profit', v: F('dram_op'), u: 'bn', c: 'tot' }, { l: 'DRAM operating margin', v: F('dram_m'), u: 'p', c: 'sub' },
  { g: 'NAND' }, { l: 'Bits (m GB)', v: F('nand_bits'), u: 'm' }, { l: 'Bits growth', v: G('nand_bits'), u: 'p', ed: 'nand_bits_g', c: 'sub' },
  { l: 'ASP (US$/GB)', v: F('nand_px'), u: 'usd' }, { l: 'ASP growth', v: G('nand_px'), u: 'p', ed: 'nand_px_g', c: 'sub' },
  { l: 'Cost per bit (US$/GB)', v: F('nand_cpb'), u: 'usd' }, { l: 'Cost per bit growth', v: G('nand_cpb'), u: 'p', ed: 'nand_cost_g', c: 'sub' },
  { l: 'NAND revenue', v: F('nand_rev'), u: 'bn', cons: 'nand_rev', c: 'tot' }, { l: 'NAND operating profit', v: F('nand_op'), u: 'bn', c: 'tot' }, { l: 'NAND operating margin', v: F('nand_m'), u: 'p', c: 'sub' },
  { g: 'Income statement' }, { l: 'Other revenue', v: F('other_rev'), u: 'bn' }, { l: 'Total revenue', v: F('rev'), u: 'bn', cons: 'rev', c: 'tot' },
  { l: 'y/y', v: YY('rev'), u: 'p', c: 'sub' }, { l: 'q/q', v: QQ('rev'), u: 'p', c: 'sub' },
  { l: 'Gross profit', v: F('gp'), u: 'bn' }, { l: 'Gross margin', v: F('gm'), u: 'p', cons: 'gm', c: 'sub' },
  { l: 'SG&A', v: F('sga'), u: 'bn' }, { l: 'SG&A growth', v: G('sga'), u: 'p', ed: 'sga_g', c: 'sub' }, { l: 'Other operating profit', v: F('other_op'), u: 'bn' },
  { l: 'Operating profit', v: F('op'), u: 'bn', cons: 'op', c: 'tot' }, { l: 'Operating margin', v: F('op_m'), u: 'p', cons: 'op_m', c: 'sub' },
  { l: 'Depreciation and amortization', v: F('da'), u: 'bn' }, { l: 'EBITDA', v: F('ebitda'), u: 'bn' },
  { l: 'Interest and other non-operating', v: F('nonop'), u: 'bn' }, { l: 'Pretax profit', v: F('ebt'), u: 'bn' },
  { l: 'Tax rate', v: F('tax_r'), u: 'p', ed: 'tax', c: 'sub' }, { l: 'Net income', v: F('ni'), u: 'bn' },
  { l: 'Average diluted shares (m)', v: F('shares'), u: 'm1' }, { l: 'EPS (₩)', v: F('eps'), u: 'won', cons: 'eps', c: 'tot' }, { l: 'y/y', v: YY('eps'), u: 'p', c: 'sub' },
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
  { l: 'Tangible book per share (₩)', v: F('tbvps'), u: 'won' }, { l: 'Tangible book ex net cash per share (₩)', v: F('tbv_xcps'), u: 'won' },
  { l: 'Return on equity (annualized)', v: (r, P) => { const p = P.prev; return p && fin(r.ni) && fin(r.equity) && fin(p.equity) ? r.ni * (P.q ? 4 : 1) / ((r.equity + p.equity) / 2) : null; }, u: 'p' }];

const fmtU = (v, u) => !fin(v) ? '–' : u === 'p' ? pf(v, 1) : u === 'usd' ? (+v).toFixed(Math.abs(v) < 1 ? 3 : 2) : u === 'm1' ? nf(v, 1) : nf(v, 0);
const inVal = (v, t) => !fin(v) ? '' : t === 'pct' ? (v * 100).toFixed(1) : Math.round(v).toLocaleString('en-US');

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
.qc .qc-t tr.tot td{font-weight:700}.qc .qc-t td.dr,.qc .qc-t td.dr input{color:#1d4ed8;font-weight:600}.qc .qc-t td.ch{background:var(--hl,#fff6c7)}
.qc .qc-t td input.qc-c{width:100%;font:inherit;text-align:right;border:1px solid transparent;border-radius:3px;background:transparent;padding:0 2px;box-sizing:border-box}
.qc .qc-t td input.qc-c:hover,.qc .qc-t td input.qc-c:focus{border-color:#1d4ed8;background:var(--surface)}
.qc .qc-t tr.pk td{background:var(--aim-est)}.qc .qc-t td.lt{text-align:left}
.qc .qc-src{font-size:11.5px;color:var(--muted);margin:4px 0}.qc .qc-msg{font-size:12px;color:var(--warn)}.qc .qc-ok{font-size:12px;color:var(--pos)}
.qc details{margin:6px 0}.qc summary{cursor:pointer;font-weight:600;font-size:13px}.qc .qc-flag{color:var(--warn)}.qc .qc-key{font-size:12px;margin:4px 0}.qc .qc-key b{color:#1d4ed8}.qc .qc-key i{background:var(--hl,#fff6c7);font-style:normal;padding:0 4px}
.qc-qr .qc-t{font-size:11px}.qc-qr .qc-t td.tx{white-space:normal;text-align:left;font-size:10px;line-height:1.25;overflow:visible;text-overflow:clip;word-break:break-word;vertical-align:top}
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
    if (!window.__hxEngine) await loadJs(sup.engine);
    s.E = window.__hxEngine;
    const r = await fetch(sup.file); if (!r.ok) throw new Error('cases file ' + r.status); s.I = await r.json();
    s.HQ = histRows(s.I);
    await ready();
    if (DB) {
      try { const g = await DB.collection('qr_cases').doc(id).get(); s.doc = g && (g.exists === undefined || g.exists) && g.data ? (g.data() || null) : null; } catch (e) { s.msg = 'Saved cases did not load: ' + (e && e.message || e); }
      try { const g = await DB.collection('qr_model').doc(id).get(); s.qrDoc = g && (g.exists === undefined || g.exists) && g.data ? (g.data() || null) : null; } catch (e) { }
    }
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
  const H = I.hist, X = I.ext || {}, XL = X.labels || [];
  const out = I.hq.map((lab, j) => {
    const r = { q: lab, est: false }; for (const k in H) r[k] = H[k][j];
    delete r.price; r.debt = (r.cur_debt || 0) + (r.lt_debt || 0); r.misc = r.misc_liab; r.sh_eop = r.eop_sh;
    r.dram_bits = fin(r.hbm_bits) && fin(r.ddr_bits) ? r.hbm_bits + r.ddr_bits : null;
    r.fx = fin(r.ddr_rev) && fin(r.ddr_bits) && fin(r.ddr_px) && r.ddr_bits && r.ddr_px ? r.ddr_rev / r.ddr_bits / r.ddr_px * 1000 : null;
    r.dram_px = fin(r.fx) && r.dram_bits ? r.dram_rev / r.dram_bits / r.fx * 1000 : null;
    r.div = null; r.buyback = null;
    const x = XL.indexOf(lab);
    if (x >= 0) { r.buyback = X.buyback[x]; r.treas = X.treas_shs[x]; r.sh_bb = x > 0 && X.treas_shs[x] > X.treas_shs[x - 1] ? X.treas_shs[x] - X.treas_shs[x - 1] : 0; r.bb_px = r.sh_bb > 0 ? r.buyback / r.sh_bb * 1000 : null; }
    return r;
  });
  out.forEach((r, j) => { r.eq_open = j ? out[j - 1].equity : null; derive(r); });
  return out;
}
function derive(r) {
  if (!fin(r.dram_op) && fin(r.op) && fin(r.nand_op) && fin(r.other_op)) r.dram_op = r.op - r.nand_op - r.other_op;   // history: the model leaves DRAM profit blank
  if (!fin(r.ddr_op) && fin(r.dram_op) && fin(r.hbm_op)) r.ddr_op = r.dram_op - r.hbm_op;
  r.hbm_m = dv(r.hbm_op, r.hbm_rev); r.ddr_m = dv(r.ddr_op, r.ddr_rev); r.dram_m = dv(r.dram_op, r.dram_rev); r.nand_m = dv(r.nand_op, r.nand_rev); r.hbm_sh = dv(r.hbm_rev, r.dram_rev);
  r.op_m = dv(r.op, r.rev); r.gm = dv(r.gp, r.rev); r.capex_pct = dv(r.capex, r.rev); r.cfo_m = dv(r.cfo, r.rev); r.tax_r = dv(r.tax_amt, r.ebt);
  r.bb_pct = fin(r.fcf) && r.fcf > 0 && fin(r.buyback) ? r.buyback / r.fcf : null;
  r.da = fin(r.dep) ? r.dep + (r.amort || 0) : null; r.nonop = fin(r.ebt) && fin(r.op) ? r.ebt - r.op : null;
  if (!fin(r.equity)) return r;
  r.sh_ye = r.sh_eop * 1000;
  r.net_cash = r.cash - r.debt; r.nwc = r.ar + r.inv + (r.oca || 0) - r.ap - (r.accr || 0); r.oth_net = (r.olta || 0) - (r.misc || 0);
  r.tbv = r.equity - r.intang; r.tbv_xc = r.tbv - r.net_cash;
  r.bvps = r.equity / r.sh_ye * 1000; r.tbvps = r.tbv / r.sh_ye * 1000; r.tbv_xcps = r.tbv_xc / r.sh_ye * 1000;
  r.bv_oth = fin(r.eq_open) && fin(r.ni) ? r.equity - r.eq_open - r.ni - (r.div || 0) + (r.buyback || 0) : null;
  return r;
}
const FLOWS = ['hbm_rev', 'ddr_rev', 'dram_rev', 'nand_rev', 'other_rev', 'rev', 'hbm_op', 'ddr_op', 'dram_op', 'nand_op', 'other_op', 'op', 'sga', 'gp', 'cogs', 'dep', 'amort', 'ebitda',
  'ebt', 'tax_amt', 'ni', 'cfo', 'capex', 'fcf', 'buyback', 'div', 'sh_bb', 'hbm_bits', 'ddr_bits', 'dram_bits', 'nand_bits'];
const STOCKS = ['cash', 'equity', 'ppe', 'intang', 'ar', 'inv', 'ap', 'accr', 'debt', 'oca', 'olta', 'misc', 'sh_eop', 'treas'];
function agg(qs, fy) {
  const r = { fy, q: fy, isFy: true, est: qs.some(x => x.est) };
  FLOWS.forEach(k => { const v = qs.map(x => x[k]); r[k] = v.every(fin) ? v.reduce((a, b) => a + b, 0) : null; });
  STOCKS.forEach(k => { r[k] = qs[3][k]; });
  const wpx = (pk, bk) => { let n = 0, d = 0; for (const x of qs) { if (!fin(x[pk]) || !fin(x[bk])) return null; n += x[pk] * x[bk]; d += x[bk]; } return d ? n / d : null; };
  r.hbm_px = wpx('hbm_px', 'hbm_bits'); r.ddr_px = wpx('ddr_px', 'ddr_bits'); r.nand_px = wpx('nand_px', 'nand_bits'); r.ddr_cpb = wpx('ddr_cpb', 'ddr_bits'); r.nand_cpb = wpx('nand_cpb', 'nand_bits');
  r.dram_px = fin(r.hbm_px) && fin(r.ddr_px) && r.dram_bits ? (r.hbm_px * r.hbm_bits + r.ddr_px * r.ddr_bits) / r.dram_bits : null;
  r.fx = qs.every(x => fin(x.fx)) ? qs.reduce((a, x) => a + x.fx, 0) / 4 : null;
  r.shares = qs.reduce((a, x) => a + x.shares, 0) / 4;                     // the model: FY EPS on average diluted shares
  r.eps = fin(r.ni) ? r.ni / r.shares * 1000 : null; r.fcfps = fin(r.fcf) ? r.fcf / r.shares * 1000 : null;
  r.bb_px = fin(r.sh_bb) && r.sh_bb > 0 ? r.buyback / r.sh_bb * 1000 : null;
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
  if (AN[ck]) return Object.assign({}, Object.fromEntries(FIXED_DRV.map(f => [f, I.fixed[f]])), I.cases[AN[ck]]);
  const seed = drivers(s, s.work.seed[ck] || SEED[ck]); if (noOv) return seed;
  const ov = s.work.ov[ck] || {}, out = Object.assign({}, seed);
  DKEYS.forEach(k => { if (!seed[k]) return; out[k] = I.q.map((q, i) => { const o = ov[k] && ov[k][q]; return fin(o) ? +o : seed[k][i]; }); });
  return out;
}
function runCase(s, ck) {
  const D = drivers(s, ck), Q = s.E.run(s.I, D);
  let prev = s.HQ[s.HQ.length - 1];
  const F = Q.map((q, i) => { const r = Object.assign({}, q, { est: true, fx: D.fx[i], bb_px: q.buyback > 0 ? D.price[i] : null, sh_bb: q.shares_bop - q.shares, eq_open: prev.equity }); prev = r; return derive(r); });
  const all = s.HQ.concat(F), Y = yearsOf(all);
  return { all, F, Y, by: Object.fromEntries(Y.map(r => [r.fy, r])) };
}
function allCases(s) { const o = {}; CASES.forEach(([k]) => { o[k] = runCase(s, k); }); return o; }

// change a year: level drivers are set in each forecast quarter; growth drivers get one even q/q rate across the year's forecast quarters,
// found so the year's y/y lands on the number typed
function setYear(s, ck, k, fy, target) {
  const qs = s.I.q.filter(q => fyOf(q) === fy); if (!qs.length) return;
  const ov = s.work.ov[ck] || (s.work.ov[ck] = {}), keep = clone(ov[k] || {}), D = DRV[k];
  const put = x => { ov[k] = Object.assign({}, keep); qs.forEach(q => { ov[k][q] = x; }); };
  if (!D.g) { put(target); tidy(s, ck, k); return; }
  const yoy = x => { put(x); const R = runCase(s, ck), y = R.by[fy], p = R.by[prevFy(fy)]; return y && p ? gr(y[D.lv], p[D.lv]) : null; };
  let lo = -0.95, hi = 3; const flo = yoy(lo), fhi = yoy(hi);
  if (!fin(flo) || !fin(fhi)) { ov[k] = keep; return; }
  if (target < flo || target > fhi) { ov[k] = keep; if (!Object.keys(keep).length) delete ov[k]; return { lo: flo, hi: fhi, n: qs.length }; }
  for (let n = 0; n < 60; n++) { const m = (lo + hi) / 2, fm = yoy(m); if (fm < target) lo = m; else hi = m; }
  put((lo + hi) / 2); tidy(s, ck, k); return null;
}
function setQuarters(s, ck, k, qs, v) { const ov = s.work.ov[ck] || (s.work.ov[ck] = {}); ov[k] = ov[k] || {}; qs.forEach(q => { if (v == null) delete ov[k][q]; else ov[k][q] = v; }); tidy(s, ck, k); }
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
  else if (v.m === 'evs') { const p = R.by[prevFy(v.y)] || y; drv = y.rev; pt = (x * drv + p.net_cash) / p.sh_ye * 1000; note = `net cash ₩${nf(p.net_cash / 1000, 1)}tn and ${nf(p.sh_ye, 0)}m shares at ${p.fy} year-end`; }
  return { drv, pt: fin(pt) ? pt : null, ret: fin(pt) && fin(s.px) ? pt / s.px - 1 : null, note };
}
function implied(s, R, fy) {
  const y = R.by[fy], p = R.by[prevFy(fy)] || y; if (!y || !fin(s.px)) return {};
  return { pe: s.px / y.eps, pfcf: s.px / y.fcfps, evs: (s.px * p.sh_ye / 1000 - p.net_cash) / y.rev, pb: s.px / y.bvps, ptb: s.px / y.tbvps };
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
// the model rows for one case over the given columns; drivers are inputs (blue) when the case is one of mine
function modelBody(s, ck, cols, tbl, extra) {
  const ed = MINE.includes(ck), ov = ed ? (s.work.ov[ck] || {}) : {}, seed = ed ? runSeed(s, ck) : null, n = cols.length + 1;
  const isCh = (k, c) => { const o = ov[k] || {}; return c.r.isFy ? s.I.q.some(q => fyOf(q) === c.r.fy && fin(o[q])) : fin(o[c.r.q]); };
  let html = '', grp = '';
  const flush = g => { (extra && extra[g] || []).forEach(x => { html += x; }); };
  ROWS.forEach(row => {
    if (row.g) { if (grp) flush(grp); grp = row.g; html += `<tr class="g"><td class="l" colspan="${n}">${esc(row.g)}</td></tr>`; return; }
    const cells = cols.map(c => {
      const v = row.v(c.r, c.P);
      if (!row.ed || !c.est || !ed || (c.r.isFy && s.I.q.filter(q => fyOf(q) === c.r.fy).length < 4)) return `<td>${fmtU(v, row.u)}</td>`;
      const D = DRV[row.ed], ch = isCh(row.ed, c), sv = row.v(seedRow(seed, c), seedP(seed, c));
      return `<td class="dr${ch ? ' ch' : ''}" title="${esc('Starting value ' + fmtU(sv, row.u) + (c.r.isFy ? ' · a change here resets the year\'s quarters' : ' · Shift+click copies it to later quarters'))}"><input class="qc-c" data-k="${row.ed}" data-p="${esc(c.r.isFy ? c.r.fy : c.r.q)}" data-t="${D.t}" data-tb="${tbl}" value="${esc(inVal(v, D.t))}" aria-label="${esc(row.l + ' ' + c.h)}"></td>`;
    }).join('');
    html += `<tr class="${row.c || ''}"><td class="l">${esc(row.l)}</td>${cells}</tr>`;
    if (row.cons && s.cons) {
      const cv = cols.map(c => consAt(s, row.cons, c.r));
      if (cv.some(fin)) {
        html += `<tr class="cs"><td class="l">Consensus</td>${cv.map(v => `<td>${fmtU(v, row.u)}</td>`).join('')}</tr>`;
        html += `<tr class="cs"><td class="l">vs consensus</td>${cols.map((c, i) => { const v = row.v(c.r, c.P), cc = cv[i]; const g = row.u === 'p' ? (fin(v) && fin(cc) ? v - cc : null) : gr(v, cc);
          return `<td class="${cls(g)}">${row.u === 'p' ? (fin(g) ? (g >= 0 ? '+' : '') + (g * 1e4).toFixed(0) + 'bp' : '') : spf(g, 1)}</td>`; }).join('')}</tr>`;
      }
    }
  });
  if (grp) flush(grp);
  (extra && extra._end || []).forEach(x => { html += x; });
  return html;
}
function runSeed(s, ck) { const w = s.work, o = w.ov; w.ov = Object.assign({}, o, { [ck]: {} }); try { return runCase(s, ck); } finally { w.ov = o; } }
function seedRow(R, c) { return c.r.isFy ? R.by[c.r.fy] : R.all.find(r => r.q === c.r.q); }
function seedP(R, c) { if (c.r.isFy) { const p = R.by[prevFy(c.r.fy)]; return { prev: p, ya: p, q: false }; } const i = R.all.findIndex(r => r.q === c.r.q); return { prev: R.all[i - 1], ya: R.all[i - 4], q: true }; }

// guidance, implied and management lines from the analyst's Quarterly Review sheet, placed in the matching group
function qrExtras(s, cols) {
  const d = s.qrDoc; if (!d) return {};
  const P = (d.periods || []).map(p => p.label), ovr = d.overrides || {}, out = {}, n = cols.length + 1;
  const place = (lab, sec) => { const t = (lab + ' ' + sec).toLowerCase();
    if (/hbm/.test(t)) return 'HBM'; if (/nand/.test(t)) return 'NAND'; if (/dram|ddr/.test(t)) return 'Total DRAM (HBM + conventional)';
    if (/sharehold|buyback|repurchas|dividend|capex|cash/.test(t)) return 'Cash flow and capital return';
    if (/revenue|margin|consensus|beat|opex|eps|profit|guid/.test(t)) return 'Income statement'; return '_end'; };
  const rows = [];
  (d.sections || []).forEach(sec => (sec.rows || []).forEach(r => { if (r.kind === 'gd' || r.kind === 'note' || /\((filed|mgmt)\)/i.test(r.label || '')) rows.push([r, sec.name]); }));
  (d.manual_rows || []).forEach(m => rows.push([Object.assign({ manual: true }, m), m.section || '']));
  const hid = new Set(d.hidden || []);
  rows.forEach(([r, sec]) => {
    if (r.rid && hid.has(r.rid)) return;
    const vals = cols.map(c => { const lab = c.r.isFy ? c.r.fy : c.r.q.replace(/[AE]$/, ''); if (r.manual) return (r.v || {})[lab] || ''; const j = P.indexOf(lab); const o = (ovr[r.rid] || {})[lab]; return o != null ? o : j >= 0 ? ((r.v || [])[j] || '') : ''; });
    if (!vals.some(v => String(v).trim())) return;
    const g = place(r.label || '', sec), lab = (r.kind === 'gd' ? 'Gd: ' : r.kind === 'note' ? 'Comment: ' : '') + (r.label || '');
    (out[g] = out[g] || []).push(`<tr class="qx"><td class="l">${esc(lab)}</td>${vals.map(v => `<td class="tx">${esc(v)}</td>`).join('')}</tr>`);
    (out.__pdf = out.__pdf || []).push({ g, lab, vals });
  });
  if (out._end) out._end.unshift(`<tr class="g"><td class="l" colspan="${n}">Management commentary and other disclosures</td></tr>`);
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
  box.innerHTML = `<div class="panel-h"><h2>${esc(co.t)} · Cases &amp; valuation</h2><span class="muted">five cases · my base and downside editable · to FY29</span></div><div class="qc"><p class="qc-src">Loading the model's cases…</p></div>`;
  qr.innerHTML = `<div class="panel-h"><h2>${esc(co.t)} · Quarterly review</h2><span class="muted">the model's lines plus guidance and management comments</span></div><div class="qc"></div>`;
  const el = box.querySelector('.qc'), eq = qr.querySelector('.qc');
  load(id).then(s => { s.repaint = () => { if (el.isConnected) paint(s, el, eq, co); }; paint(s, el, eq, co); })
    .catch(e => { el.innerHTML = `<p class="qc-msg">The cases did not load: ${esc(e && e.message || e)}</p>`; });
}

function paint(s, el, eq, co) {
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
  const take = `<p class="qc-take">Upside <b>₩${nf(up.pt, 0)}</b> <span class="${cls(up.ret)}">(${spf(up.ret)})</span> on ${esc(CL[W.pick.up])}, ${esc(vd(W.val[W.pick.up]))}. Downside <b>₩${nf(dn.pt, 0)}</b> <span class="${cls(dn.ret)}">(${spf(dn.ret)})</span> on ${esc(CL[W.pick.dn])}, ${esc(vd(W.val[W.pick.dn]))}. Reward to risk <b>${fin(rr) ? nf(rr, 1) + 'x' : '–'}</b>. Price ₩${nf(s.px, 0)} (${esc([s.pxs, /^\d{4}-/.test(s.pxd || '') ? s.pxd : ''].filter(Boolean).join(', '))}).</p>`;
  const flags = []; MINE.forEach(k => { if (!countOv(W.ov[k])) flags.push(`${CL[k]} has no changes yet, so it equals ${CL[W.seed[k] || SEED[k]]}.`); }); (I.flags || []).forEach(f => flags.push(f));

  // valuation
  const L0 = s.HQ[s.HQ.length - 1], SH = L0.sh_ye, NC = L0.net_cash, tn = x => fin(x) ? '₩' + nf(x / 1000, 1) + 'tn' : '–';
  const mc0 = fin(s.px) ? s.px * SH / 1000 : null;   // KRW bn
  const vcols = ['Method', 'Book', 'Year', 'Multiple', 'Driver', 'Price / target', 'vs price', 'Market cap', 'Net cash', 'EV', "Today's P/E", 'P/FCF', 'EV/Sales', 'P/B', 'P/tangible B'].map(h => ({ h }));
  const vt = `<h3>Valuation by case</h3><div class="qc-bar"><label>Upside uses <select data-pick="up">${opt(CASES, W.pick.up)}</select></label><label>Downside uses <select data-pick="dn">${opt(CASES, W.pick.dn)}</select></label></div>`
    + table(vcols, `<tr class="tot"><td class="l">Today</td><td></td><td></td><td></td><td></td><td></td><td>₩${nf(s.px, 0)}</td><td></td><td>${tn(mc0)}</td><td>${tn(NC)}</td><td>${tn(fin(mc0) ? mc0 - NC : null)}</td><td></td><td></td><td></td><td></td><td></td></tr>`
      + CASES.map(([k, l]) => { const v = W.val[k], r = V[k], im = implied(s, R[k], v.y), mc = fin(r.pt) ? r.pt * SH / 1000 : null;
      return `<tr class="${used(k) ? 'pk' : ''}"><td class="l"><b>${esc(l)}</b><span class="muted">${used(k)}</span></td><td class="lt"><select data-v="${k}" data-f="m">${opt(METH, v.m)}</select></td>
      <td class="lt">${v.m === 'pb' ? `<select data-v="${k}" data-f="bk">${opt([['total', 'Total'], ['tangible', 'Tangible'], ['tangible_xc', 'Tangible ex net cash']], v.bk)}</select>` : '<span class="muted">–</span>'}</td>
      <td class="lt"><select data-v="${k}" data-f="y">${opt(['FY27', 'FY28', 'FY29'].map(y => [y, y]), v.y)}</select></td><td><input class="qc-n" data-v="${k}" data-f="x" value="${esc(v.x)}" inputmode="decimal">x</td>
      <td title="${esc(r.note || '')}">${v.m === 'evs' ? '₩' + nf(r.drv / 1000, 1) + 'tn' : '₩' + nf(r.drv, 0)}</td><td><b>₩${nf(r.pt, 0)}</b></td><td class="${cls(r.ret)}">${spf(r.ret)}</td>
      <td>${tn(mc)}</td><td>${tn(NC)}</td><td>${tn(fin(mc) ? mc - NC : null)}</td><td>${nf(im.pe, 1)}x</td><td>${nf(im.pfcf, 1)}x</td><td>${nf(im.evs, 1)}x</td><td>${nf(im.pb, 2)}x</td><td>${nf(im.ptb, 2)}x</td></tr>`; }).join(''), { w: 'val', lw: 220, cw: 90, corner: 'Case' })
    + `<p class="qc-src">Market cap = price (or target) × ${nf(SH, 1)}m diluted shares at ${esc(L0.q)} period-end. Net cash = cash less debt at ${esc(L0.q)} (${tn(NC)}). Enterprise value = market cap less net cash. Driver = the case's EPS, FCF per share, revenue or book value per share in the year chosen. Today's multiples use that case's estimates for that year. EV/Sales adds the case's net cash at the prior year-end. Book value per share = period-end equity / period-end shares, so repurchases lower it (cash and equity fall by the amount spent).</p>`;

  // cases side by side
  const FYS = ['FY26', 'FY27', 'FY28', 'FY29'];
  const SB = [['Revenue (₩tn)', r => r.rev / 1000, 'rev', 1e3, 1], ['Operating margin', r => r.op_m, 'op_m', null, 'p'], ['EPS (₩)', r => r.eps, 'eps', 1, 0], ['FCF per share (₩)', r => r.fcfps, 'fcfps', 1, 0],
    ['Capex (₩tn)', r => r.capex / 1000, 'capex', 1e3, 1], ['Book value per share (₩)', r => r.bvps, 'bvps', 1, 0], ['Net cash (₩tn)', r => r.net_cash / 1000, null, 1e3, 1]];
  const fm = (v, d) => d === 'p' ? pf(v) : nf(v, d);
  const cmp = (v, c, d) => d === 'p' ? (fin(v) && fin(c) ? v - c : null) : gr(v, c);
  const cmpT = (g, d) => d === 'p' ? (fin(g) ? (g >= 0 ? '+' : '') + (g * 1e4).toFixed(0) + 'bp' : '') : spf(g, 1);
  const sbCols = FYS.map(f => ({ h: f + 'E' })).concat([{ h: 'FY27 vs cons.' }, { h: 'FY28 vs cons.' }]);
  const sbs = `<details open><summary>Cases side by side</summary>` + table(sbCols, SB.map(([lab, get, ck, sc, d]) => {
    const cv = f => { const c = ck && consAt(s, ck, { isFy: true, fy: f }); return fin(c) ? (sc ? c / sc : c) : null; };
    return `<tr class="g"><td class="l" colspan="${sbCols.length + 1}">${esc(lab)}</td></tr>` + CASES.map(([k, l]) => `<tr><td class="l">${esc(l)}<span class="muted">${used(k)}</span></td>${FYS.map(f => `<td>${R[k].by[f] ? fm(get(R[k].by[f]), d) : '–'}</td>`).join('')}${['FY27', 'FY28'].map(f => { const g = ck ? cmp(get(R[k].by[f]), cv(f), d) : null; return `<td class="${cls(g)}">${ck ? cmpT(g, d) : ''}</td>`; }).join('')}</tr>`).join('')
      + (ck ? `<tr class="cs"><td class="l">Consensus (Visible Alpha, in the model)</td>${FYS.map(f => `<td>${fm(cv(f), d)}</td>`).join('')}<td></td><td></td></tr>` : '');
  }).join(''), { w: 'sbs', lw: 250, cw: 92, corner: 'Line · case' }) + `</details>`;

  // model: annual and quarterly, same rows
  const chips = (attr, cur) => `<span class="qc-chips">${CASES.map(([k, l]) => `<button data-${attr}="${k}" class="${k === cur ? 'on' : ''}">${esc(l)}</button>`).join('')}</span>`;
  const ck = s.show, RA = R[ck], ed = MINE.includes(ck);
  const aCols = yCols(RA, ['FY24', 'FY25', 'FY26', 'FY27', 'FY28', 'FY29']);
  const qColsM = qCols(RA, '4Q25A', I.q[I.q.length - 1]);
  const mod = `<h3>Model · ${esc(CL[ck])}</h3><div class="qc-bar">${chips('show', ck)}<label><input type="checkbox" data-a="cons" ${s.cons ? 'checked' : ''}> Show consensus</label>
  ${ed ? `<label>Starts from <select data-seed="${ck}">${opt(CASES.filter(c => AN[c[0]]), W.seed[ck] || SEED[ck])}</select></label><button class="qc-btn" data-a="reset" data-c="${ck}">Clear my changes</button>` : ''}</div>
  <p class="qc-key">${ed ? '<b>Blue</b> numbers are drivers you can change, by year or by quarter; <i>shaded</i> = changed. Type percentages as 5 for 5%. Change a year and its quarters are reset to an even path that hits it; change a quarter and the year re-adds. Shift+click a quarter to copy it to every later quarter.' : 'Analyst cases are read-only. Pick My base or My downside to change the blue drivers.'} Growth rows are q/q in the quarterly table and y/y in the annual table. FY26 has three reported quarters, so change it through 4Q26. KRW bn unless stated.</p>
  <h3>Annual</h3>${table(aCols, modelBody(s, ck, aCols, 'a'), { w: 'ann', lw: 260, cw: 92, corner: CL[ck] })}
  <h3>Quarterly</h3>${table(qColsM, modelBody(s, ck, qColsM, 'q'), { w: 'qtr', lw: 260, cw: 84, corner: CL[ck] })}`;

  const src = `<p class="qc-src">Source: ${esc(I.meta.analyst)}'s model <a href="${esc(I.meta.url)}" target="_blank" rel="noopener">${esc(I.meta.file)}</a>, saved ${esc(String(I.meta.modified).slice(0, 10))}; read ${esc(I.meta.built_at)}. Every case is recalculated with the model's own formulas (the downside case matches the model to the won every quarter; the base case is within ${esc(I.meta.base_check || '0.4%')} of the model's stored base). Consensus: Visible Alpha, as pasted in the model. Share repurchases and treasury shares to 3Q26: ${esc((I.ext && I.ext.src) || 'not available')}; shares repurchased = rise in treasury shares. ${esc(I.meta.notes || '')}</p>`;
  el.innerHTML = take + (flags.length ? `<p class="qc-src qc-flag">${flags.map(esc).join(' ')}</p>` : '') + saveBar + vt + sbs + mod + src;

  // quarterly review
  const qk = s.qrCase, RQ = R[qk];
  const qrCols = qCols(RQ, '4Q24A', '4Q27E').concat(yCols(RQ, ['FY24', 'FY25', 'FY26', 'FY27', 'FY28', 'FY29']));
  const X = qrExtras(s, qrCols);
  s.qrPrint = { cols: qrCols, ck: qk, extras: X.__pdf || [] };
  eq.innerHTML = `<div class="qc-bar"><label>Estimates from <select data-qrcase>${opt(CASES, qk)}</select></label><label><input type="checkbox" data-a="cons" ${s.cons ? 'checked' : ''}> Show consensus</label>
  <button class="qc-btn pri" data-a="pdf">Download PDF (one page wide)</button>${dirty ? '<button class="qc-btn" data-a="save">Save changes</button>' : ''}<span class="qc-msg" data-pdfmsg>${esc(s.pdfMsg || '')}</span></div>
  <p class="qc-key">4Q24–3Q26 and FY24–FY25 are reported; 4Q26 on and FY26–FY29 are ${esc(CL[qk])}. Italic rows come from the analyst's Quarterly Review sheet (Gd = guidance, beat or consensus line; Comment = management). ${MINE.includes(qk) ? '<b>Blue</b> drivers can be changed here too.' : ''} KRW bn unless stated.</p>`
    + table(qrCols, modelBody(s, qk, qrCols, 'qr', X), { w: 'qr', lw: 210, cw: 66, corner: (SUP[s.id].name || co.t) + ' · ' + CL[qk] });
  wire(s, el, eq, co);
}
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
  both('[data-a="reset"]').forEach(b => { let armed = false; b.onclick = () => { if (!armed) { armed = true; b.textContent = 'Click again to clear'; setTimeout(() => { armed = false; b.textContent = 'Clear my changes'; }, 4000); return; } W.ov[b.dataset.c] = {}; s.ok = ''; rp(); }; });
  both('[data-a="discard"]').forEach(b => b.onclick = () => { s.work = normalize(s.doc, s.I); s.msg = ''; s.ok = ''; rp(); });
  both('[data-a="save"]').forEach(b => b.onclick = () => doSave(s, rp));
  both('[data-a="pdf"]').forEach(b => b.onclick = () => makePdf(s, co, b, eq));
  both('input.qc-c').forEach(inp => {
    const tb = inp.dataset.tb, ck = tb === 'qr' ? s.qrCase : s.show;
    const commit = fill => {
      const k = inp.dataset.k, p = inp.dataset.p, t = inp.dataset.t, raw = String(inp.value).replace(/[%,\s₩$]/g, '');
      const n = raw === '' ? null : parseFloat(raw); if (raw !== '' && !fin(n)) return;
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
const latin = t => String(t == null ? '' : t).replace(/\(₩\)/g, '(KRW)').replace(/₩/g, 'KRW ').replace(/[–—−]/g, '-').replace(/≥/g, '>=').replace(/≤/g, '<=').replace(/[‘’]/g, "'").replace(/[“”]/g, '"').replace(/…/g, '...').replace(/[^\x00-\xff]/g, '?');
function pdfRows(s) {
  const { cols, ck, extras } = s.qrPrint, out = [], n = cols.length + 1, byG = {};
  extras.forEach(x => { (byG[x.g] = byG[x.g] || []).push(x); });
  const ext = g => (byG[g] || []).forEach(x => out.push({ t: 'qx', cells: [x.lab].concat(x.vals) }));
  let grp = '';
  ROWS.forEach(row => {
    if (row.g) { if (grp) ext(grp); grp = row.g; out.push({ t: 'g', cells: [row.g] }); return; }
    out.push({ t: row.c || '', cells: [row.l].concat(cols.map(c => fmtU(row.v(c.r, c.P), row.u))) });
    if (row.cons && s.cons) { const cv = cols.map(c => consAt(s, row.cons, c.r)); if (cv.some(fin)) out.push({ t: 'cs', cells: ['Consensus'].concat(cv.map(v => fmtU(v, row.u))) }); }
  });
  if (grp) ext(grp);
  if (byG._end) { out.push({ t: 'g', cells: ['Management commentary and other disclosures'] }); ext('_end'); }
  return { head: [[SUP[s.id].name + ' - KRW bn'].concat(cols.map(c => c.h))], body: out, n, ck };
}
async function makePdf(s, co, btn, eq) {
  const msg = t => { s.pdfMsg = t; const m = eq.querySelector('[data-pdfmsg]'); if (m) m.textContent = t; };
  if (!DL && !window.__qcTestDl) { msg('PDF download needs the page open on claude.ai.'); return; }
  btn.disabled = true; msg('Building the PDF…');
  try {
    if (!(window.jspdf && window.jspdf.jsPDF)) await loadJs(PDF_LIBS[0]);
    if (typeof new window.jspdf.jsPDF().autoTable !== 'function') await loadJs(PDF_LIBS[1]);
    const doc = new window.jspdf.jsPDF({ orientation: 'landscape', unit: 'pt', format: 'letter' });
    const { head, body, n, ck } = pdfRows(s), PW = doc.internal.pageSize.getWidth(), M = 18, LW = 128, CW = (PW - 2 * M - LW) / (n - 1);
    const fs = n > 20 ? 5.2 : n > 16 ? 5.8 : 6.5;
    const title = latin(`${SUP[s.id].name} (${co.t}) - Quarterly review - estimates: ${CL[ck]} - price ₩${nf(s.px, 0)} (${[s.pxs, /^\d{4}-/.test(s.pxd || '') ? s.pxd : ''].filter(Boolean).join(', ')}) - printed ${new Date().toLocaleDateString('en-US')}`);
    const colStyles = { 0: { cellWidth: LW, halign: 'left' } }; for (let i = 1; i < n; i++) colStyles[i] = { cellWidth: CW, halign: 'right' };
    doc.setFontSize(9); doc.text(title, M, M + 4);
    doc.autoTable({
      head: head.map(r => r.map(latin)), startY: M + 12, margin: { left: M, right: M, top: M + 6, bottom: M + 6 }, tableWidth: PW - 2 * M, theme: 'plain', showHead: 'everyPage',
      styles: { fontSize: fs, cellPadding: { top: 1, bottom: 1, left: 1.5, right: 1.5 }, overflow: 'linebreak', lineColor: [225, 228, 235], lineWidth: 0.3, textColor: [20, 20, 20] },
      headStyles: { fontStyle: 'bold', fillColor: [238, 241, 247], halign: 'right' }, columnStyles: colStyles,
      body: body.map(r => r.t === 'g' ? [{ content: latin(r.cells[0]), colSpan: n, styles: { fontStyle: 'bold', fillColor: [228, 234, 248], halign: 'left' } }]
        : r.cells.map((c, i) => ({ content: latin(c), styles: Object.assign({}, r.t === 'tot' ? { fontStyle: 'bold' } : {}, r.t === 'sub' || r.t === 'cs' ? { textColor: [100, 106, 120] } : {}, r.t === 'cs' ? { fontStyle: 'italic' } : {}, r.t === 'qx' ? (i ? { halign: 'left', fontSize: fs - 0.6 } : { fontStyle: 'italic' }) : {}, i === 0 && (r.t === 'sub' || r.t === 'cs') ? { cellPadding: { top: 1, bottom: 1, left: 6, right: 1.5 } } : {}) }))),
      didParseCell: d => { if (d.section === 'head' && d.column.index === 0) d.cell.styles.halign = 'left'; const c = s.qrPrint.cols[d.column.index - 1]; if (d.section === 'body' && c && c.est && !d.cell.styles.fillColor) d.cell.styles.fillColor = [250, 248, 238]; },
      didDrawPage: () => { const ph = doc.internal.pageSize.getHeight(); doc.setFontSize(6); doc.setTextColor(120); doc.text(latin(`Source: ${s.I.meta.analyst}'s model ${s.I.meta.file}; consensus Visible Alpha (in the model); repurchases to 3Q26 FactSet. Page ${doc.internal.getNumberOfPages()}`), M, ph - 8); doc.setTextColor(20); }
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

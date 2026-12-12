/* qr/cases.js (Bobby Tech Daily) — "Cases & valuation" on a stock's Quarterly review tab (#stocks/<key>/mqr).
   Four cases: Analyst base and Analyst downside (read from the analyst's SRS model), My base and My downside
   (start as copies of the analyst's, Bobby edits the drivers quarter by quarter; only his changes are saved, by quarter label,
   so they carry over when the analyst's model is refreshed). Every case is recalculated with a port of the analyst model's own
   build (hynix-engine.js for SK Hynix), out to FY29. Valuation: each case picks P/E, P/FCF, EV/Sales or P/B (total or tangible book),
   a year and a multiple; Bobby picks which case sets the upside and which the downside.
   Data: qr/cases/<ID>.json (built from the model by jobs/quarterly-review-cases/build_cases.py). Saves: page db qr_cases/<ID>
   (his overrides, valuation settings and picks) and qr_cases_log/<ID>__<ts> (every save). Price: FactSet, live. */
(function () {
'use strict';
const SUP = { '000660_KS': { file: 'qr/cases/000660_KS.json', engine: 'qr/hynix-engine.js', fs: '000660-KR' } };
const idOf = co => { for (const k of [co && co.key, co && co.t, co && co.bbg]) { if (!k) continue; const id = String(k).toUpperCase().replace(/ EQUITY$/, '').replace(/[^A-Z0-9]/g, '_'); if (SUP[id]) return id; } return null; };
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const fin = x => x != null && x !== '' && isFinite(x);
const clone = o => JSON.parse(JSON.stringify(o == null ? {} : o));
const nf = (x, d) => fin(x) ? (+x).toLocaleString('en-US', { maximumFractionDigits: d == null ? (Math.abs(x) >= 100 ? 0 : Math.abs(x) >= 10 ? 1 : 2) : d, minimumFractionDigits: d == null ? 0 : d }) : '–';
const pf = (x, d) => fin(x) ? (x * 100).toFixed(d == null ? 1 : d) + '%' : '–';
const spf = (x, d) => fin(x) ? (x >= 0 ? '+' : '') + (x * 100).toFixed(d == null ? 0 : d) + '%' : '–';
const cls = x => fin(x) ? (x > 0 ? 'c-pos' : x < 0 ? 'c-neg' : '') : '';
const loadJs = src => new Promise((ok, no) => { const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = () => no(new Error('could not load ' + src)); document.head.appendChild(s); });

const CASES = [['an_base', 'Analyst base'], ['an_down', 'Analyst downside'], ['my_base', 'My base'], ['my_down', 'My downside']];
const CL = Object.fromEntries(CASES);
const SEED = { my_base: 'an_base', my_down: 'an_down' };
const METH = [['pe', 'P/E', 'EPS'], ['pfcf', 'P/FCF', 'FCF/share'], ['evs', 'EV/Sales', 'Revenue'], ['pb', 'P/B', 'Book value/share']];
const ML = Object.fromEntries(METH.map(m => [m[0], m[1]]));
// drivers Bobby can edit (pct = shown as %, fx = level)
const DRV = [
  ['HBM', [['hbm_bits_g', 'HBM bits, q/q', 'pct'], ['hbm_px_g', 'HBM price ($/Gb), q/q', 'pct'], ['hbm_margin', 'HBM operating margin', 'pct']]],
  ['Conventional DRAM', [['ddr_bits_g', 'Bits, q/q', 'pct'], ['ddr_px_g', 'Price ($/Gb), q/q', 'pct'], ['ddr_cost_g', 'Cost per bit, q/q', 'pct']]],
  ['NAND', [['nand_bits_g', 'Bits, q/q', 'pct'], ['nand_px_g', 'Price ($/GB), q/q', 'pct'], ['nand_cost_g', 'Cost per bit, q/q', 'pct']]],
  ['Company', [['fx', 'KRW per US$', 'fx'], ['sga_g', 'SG&A, q/q', 'pct'], ['tax', 'Tax rate', 'pct'], ['cfo_margin', 'Operating cash flow, % of revenue', 'pct'], ['capex_pct', 'Capex, % of revenue', 'pct'], ['bb_pct', 'Buybacks, % of FCF', 'pct']]]];
const DKEYS = DRV.flatMap(g => g[1].map(x => x[0]));
const FIXED_DRV = ['hbm_bits_g', 'ddr_cost_g', 'nand_cost_g', 'fx', 'tax', 'bb_pct'];

const ST = new Map(); // id -> state
let DB = null, MCP = null, READY = null;
function ready() {
  if (READY) return READY;
  const c = window.claude;
  READY = (window.__qcTestDb ? Promise.resolve([window.__qcTestDb, null]) : c && typeof c.use === 'function'
    ? Promise.all([c.use('db').catch(() => null), c.use('mcp').catch(() => null)]) : Promise.resolve([null, null])).then(([d, m]) => { DB = d; MCP = m; });
  return READY;
}

const CSS = `.qc{margin:0 0 14px}.qc h3{margin:12px 0 6px;font-size:14px}.qc .qc-take{font-size:14px;line-height:1.5;margin:2px 0 8px}.qc .qc-take b{font-family:var(--f-mono)}
.qc .qc-bar{display:flex;flex-wrap:wrap;gap:6px 14px;align-items:center;margin:6px 0;font-size:12.5px}.qc .qc-bar label{display:flex;gap:5px;align-items:center}
.qc select,.qc input.qc-n{font:inherit;font-size:12.5px;padding:2px 4px;border:1px solid var(--rule);border-radius:4px;background:var(--surface);color:var(--ink)}
.qc input.qc-n{width:58px;text-align:right}.qc .qc-chips{display:flex;gap:4px;flex-wrap:wrap}.qc .qc-chips button{font:inherit;font-size:12px;padding:3px 9px;border:1px solid var(--rule);border-radius:12px;background:var(--surface);color:var(--ink);cursor:pointer}
.qc .qc-chips button.on{background:var(--accent);border-color:var(--accent);color:#fff}.qc .qc-btn{font:inherit;font-size:12px;padding:3px 10px;border:1px solid var(--rule);border-radius:5px;background:var(--surface);color:var(--ink);cursor:pointer}
.qc .qc-btn.pri{background:var(--accent);border-color:var(--accent);color:#fff}.qc .qc-btn[disabled]{opacity:.5;cursor:default}
.qc .qc-wrap{overflow:auto;max-height:72vh;border:1px solid var(--rule);border-radius:6px;margin:4px 0 10px}
.qc table{border-collapse:separate;border-spacing:0;font-size:12px;font-variant-numeric:tabular-nums;width:100%}
.qc th,.qc td{padding:3px 7px;border-bottom:1px solid var(--rule);white-space:nowrap;text-align:right;background:var(--surface)}
.qc thead th{position:sticky;top:0;z-index:2;background:var(--bg);font-weight:600}.qc th.l,.qc td.l{text-align:left;position:sticky;left:0;z-index:1;min-width:230px;max-width:320px;white-space:normal}
.qc thead th.l{z-index:3}.qc tr.g td{background:var(--accent-wash);font-weight:700;text-align:left}.qc tr.sub td{color:var(--muted);font-size:11.5px}.qc tr.sub td.l{padding-left:18px}
.qc tr.tot td{font-weight:700}.qc td.ed{background:var(--hl)}.qc td.ed input{background:transparent}.qc td input.qc-c{width:56px;font:inherit;text-align:right;border:1px solid transparent;border-radius:3px;background:transparent;color:inherit;padding:0 2px}
.qc td input.qc-c:hover,.qc td input.qc-c:focus{border-color:var(--accent);background:var(--surface)}.qc td.act{color:var(--muted)}.qc th.act{color:var(--muted)}
.qc .qc-pick td,.qc .qc-pick th{text-align:left}.qc .qc-pick td.n{text-align:right}.qc tr.pk td{background:var(--aim-est)}
.qc .qc-src{font-size:11.5px;color:var(--muted);margin:4px 0}.qc .qc-msg{font-size:12px;color:var(--warn)}.qc .qc-ok{font-size:12px;color:var(--pos)}
.qc details{margin:6px 0}.qc summary{cursor:pointer;font-weight:600;font-size:13px}.qc .qc-flag{color:var(--warn)}
.qc .dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:4px;vertical-align:baseline}`;
function css() { if (document.getElementById('qc-css')) return; const s = document.createElement('style'); s.id = 'qc-css'; s.textContent = CSS; document.head.appendChild(s); }

// ---------- data ----------
async function load(id) {
  let s = ST.get(id); if (s && (s.I || s.loading)) return s.loading || s;
  s = { id, I: null, E: null, doc: null, work: null, show: 'my_base', qShow: 'my_base', cons: true, msg: '', ok: '', px: null, pxd: '', pxs: '' };
  ST.set(id, s);
  s.loading = (async () => {
    const sup = SUP[id];
    if (!window.__hxEngine) await loadJs(sup.engine);
    s.E = window.__hxEngine;
    const r = await fetch(sup.file); if (!r.ok) throw new Error('cases file ' + r.status); s.I = await r.json();
    await ready();
    if (DB) { try { const g = await DB.collection('qr_cases').doc(id).get(); s.doc = g && (g.exists === undefined || g.exists) && g.data ? (g.data() || null) : null; } catch (e) { s.msg = 'Saved cases did not load: ' + (e && e.message || e); } }
    s.work = normalize(s.doc, s.I);
    loadPx(s);
    return s;
  })();
  return s.loading;
}
function normalize(doc, I) {
  const d = clone(doc || {});
  d.ov = d.ov || {}; d.ov.my_base = d.ov.my_base || {}; d.ov.my_down = d.ov.my_down || {};
  d.seed = d.seed || { my_base: 'an_base', my_down: 'an_down' };
  const dv = I.val_default || {};
  d.val = d.val || {};
  CASES.forEach(([k]) => { d.val[k] = Object.assign({}, (k.endsWith('down') ? dv.down : dv.base) || { m: 'pe', y: 'FY27', x: 7, bk: 'total' }, d.val[k] || {}); });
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

// ---------- cases ----------
function drivers(s, ck) {
  const I = s.I, base = (k => Object.assign({}, Object.fromEntries(FIXED_DRV.map(f => [f, I.fixed[f]])), I.cases[k]));
  if (ck === 'an_base') return base('base');
  if (ck === 'an_down') return base('down');
  const seed = drivers(s, s.work.seed[ck] || SEED[ck]), ov = s.work.ov[ck] || {}, out = {};
  DKEYS.forEach(k => { out[k] = I.q.map((q, i) => { const o = ov[k] && ov[k][q]; return fin(o) ? +o : seed[k][i]; }); });
  Object.keys(seed).forEach(k => { if (!out[k]) out[k] = seed[k]; });
  return out;
}
function runCase(s, ck) {
  const Q = s.E.run(s.I, drivers(s, ck)), Y = s.E.years(s.I, Q);
  Y.forEach(enrich); Q.forEach(enrich);
  return { Q, Y, by: Object.fromEntries(Y.map(r => [r.fy, r])) };
}
function enrich(r) {
  enrichPl(r); if (!fin(r.equity)) return;
  const sh = r.sh_eop * 1000; r.sh_ye = sh;
  r.net_cash = r.cash - r.debt; r.nwc = r.ar + r.inv + r.oca - r.ap - r.accr; r.oth_net = r.olta - r.misc;
  r.tbv = r.equity - r.intang; r.tbv_xc = r.tbv - r.net_cash;
  r.bvps = r.equity / sh * 1000; r.tbvps = r.tbv / sh * 1000; r.tbv_xcps = r.tbv_xc / sh * 1000;
}
function enrichPl(r) {
  const dv = (a, b) => fin(a) && fin(b) && b ? a / b : null;
  if (!fin(r.dram_op) && fin(r.op) && fin(r.nand_op) && fin(r.other_op)) r.dram_op = r.op - r.nand_op - r.other_op;   // history rows: the model leaves DRAM profit blank
  r.op_m = dv(r.op, r.rev); r.gm = dv(r.gp, r.rev); r.capex_pct = dv(r.capex, r.rev); r.dram_m = dv(r.dram_op, r.dram_rev); r.nand_m = dv(r.nand_op, r.nand_rev); r.hbm_sh = dv(r.hbm_rev, r.dram_rev);
}
function allCases(s) { const o = {}; CASES.forEach(([k]) => { o[k] = runCase(s, k); }); return o; }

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

// ---------- view ----------
function view(co, host) {
  const id = idOf(co); if (!id) return;
  css();
  let box = host.querySelector('.qc-host');
  if (!box) { box = document.createElement('section'); box.className = 'panel qc-host'; const first = host.firstElementChild; host.insertBefore(box, first); }
  box.innerHTML = `<div class="panel-h"><h2>${esc(co.t)} · Cases &amp; valuation</h2><span class="muted">analyst base and downside from the model · my base and downside editable · to FY29</span></div><div class="qc"><p class="qc-src">Loading the model's cases…</p></div>`;
  const el = box.querySelector('.qc');
  load(id).then(s => { s.repaint = () => { if (el.isConnected) paint(s, el, co); }; paint(s, el, co); })
    .catch(e => { el.innerHTML = `<p class="qc-msg">The cases did not load: ${esc(e && e.message || e)}</p>`; });
}

function paint(s, el, co) {
  const I = s.I, W = s.work, R = allCases(s);
  const V = {}; CASES.forEach(([k]) => { V[k] = value(s, R[k], W.val[k]); });
  const up = V[W.pick.up], dn = V[W.pick.dn];
  const rr = up && dn && fin(up.ret) && fin(dn.ret) && dn.ret < 0 ? up.ret / -dn.ret : null;
  const dirty = JSON.stringify(stripMeta(W)) !== JSON.stringify(stripMeta(normalize(s.doc, I)));
  const edits = ['my_base', 'my_down'].map(k => [k, countOv(W.ov[k])]);
  const vd = (k, v) => `${ML[v.m]}${v.m === 'pb' ? (v.bk === 'tangible' ? ' (tangible)' : v.bk === 'tangible_xc' ? ' (tangible ex net cash)' : '') : ''} ${nf(v.x, 1)}x ${v.y}`;
  const take = `<p class="qc-take">Upside <b>₩${nf(up.pt, 0)}</b> <span class="${cls(up.ret)}">(${spf(up.ret)})</span> on ${esc(CL[W.pick.up])}, ${esc(vd(W.pick.up, W.val[W.pick.up]))}. Downside <b>₩${nf(dn.pt, 0)}</b> <span class="${cls(dn.ret)}">(${spf(dn.ret)})</span> on ${esc(CL[W.pick.dn])}, ${esc(vd(W.pick.dn, W.val[W.pick.dn]))}. Reward to risk <b>${fin(rr) ? nf(rr, 1) + 'x' : '–'}</b>. Price ₩${nf(s.px, 0)} (${esc([s.pxs, s.pxd].filter(Boolean).join(', '))}).</p>`;
  const flags = [];
  edits.forEach(([k, n]) => { if (!n) flags.push(`${CL[k]} has no changes yet, so it equals ${CL[W.seed[k] || SEED[k]]}.`); });
  (I.flags || []).forEach(f => flags.push(f));
  const head = `${take}${flags.length ? `<p class="qc-src qc-flag">${flags.map(esc).join(' ')}</p>` : ''}
  <div class="qc-bar"><button class="qc-btn pri" data-a="save" ${dirty ? '' : 'disabled'}>Save</button><button class="qc-btn" data-a="discard" ${dirty ? '' : 'disabled'}>Discard changes</button>
  <span class="${s.msg ? 'qc-msg' : 'qc-ok'}">${esc(s.msg || s.ok || (dirty ? 'Unsaved changes.' : s.doc && s.doc.saved_at ? 'Saved ' + String(s.doc.saved_at).slice(0, 16).replace('T', ' ') + ' UTC.' : ''))}</span></div>`;

  // valuation table
  const years = ['FY27', 'FY28', 'FY29'];
  const opt = (arr, v) => arr.map(([k, l]) => `<option value="${k}"${k === v ? ' selected' : ''}>${esc(l)}</option>`).join('');
  const vt = `<h3>Valuation by case</h3><div class="qc-bar"><label>Upside uses <select data-pick="up">${opt(CASES, W.pick.up)}</select></label><label>Downside uses <select data-pick="dn">${opt(CASES, W.pick.dn)}</select></label></div>
  <div class="qc-wrap"><table class="qc-pick"><thead><tr><th class="l">Case</th><th>Method</th><th>Book</th><th>Year</th><th>Multiple</th><th>Driver</th><th class="n">Target price</th><th class="n">vs price</th><th class="n">Today's P/E</th><th class="n">P/FCF</th><th class="n">EV/Sales</th><th class="n">P/B</th><th class="n">P/tangible B</th></tr></thead><tbody>
  ${CASES.map(([k, l]) => { const v = W.val[k], r = V[k], im = implied(s, R[k], v.y); const used = k === W.pick.up ? ' · sets the upside' : k === W.pick.dn ? ' · sets the downside' : '';
    return `<tr class="${used ? 'pk' : ''}"><td class="l"><b>${esc(l)}</b><span class="muted">${used}</span></td><td><select data-v="${k}" data-f="m">${opt(METH, v.m)}</select></td>
    <td>${v.m === 'pb' ? `<select data-v="${k}" data-f="bk">${opt([['total', 'Total'], ['tangible', 'Tangible'], ['tangible_xc', 'Tangible ex net cash']], v.bk)}</select>` : '<span class="muted">–</span>'}</td>
    <td><select data-v="${k}" data-f="y">${opt(years.map(y => [y, y]), v.y)}</select></td><td><input class="qc-n" data-v="${k}" data-f="x" value="${esc(v.x)}" inputmode="decimal">x</td>
    <td class="n" title="${esc(r.note || '')}">${esc((METH.find(m => m[0] === v.m) || [])[2] || '')} ${v.m === 'evs' ? '₩' + nf(r.drv / 1000, 1) + 'tn' : '₩' + nf(r.drv, 0)}</td>
    <td class="n"><b>₩${nf(r.pt, 0)}</b></td><td class="n ${cls(r.ret)}">${spf(r.ret)}</td>
    <td class="n">${nf(im.pe, 1)}x</td><td class="n">${nf(im.pfcf, 1)}x</td><td class="n">${nf(im.evs, 1)}x</td><td class="n">${nf(im.pb, 2)}x</td><td class="n">${nf(im.ptb, 2)}x</td></tr>`; }).join('')}
  </tbody></table></div><p class="qc-src">Today's multiples use each case's estimates for the year chosen on that row. EV/Sales adds the case's net cash at the prior year-end. Book value per share uses year-end equity and year-end shares (the model divides by the year's average shares, which overstates it when buybacks shrink the count).</p>`;

  // side-by-side
  const C = I.cons_fy || {}, cy = I.fy || [], cIdx = fy => cy.indexOf(fy + 'E') >= 0 ? cy.indexOf(fy + 'E') : cy.indexOf(fy + 'A');
  const consV = (k, fy) => { const a = C[k]; const j = cIdx(fy); return a && j >= 0 ? a[j] : null; };
  const SB = [['Revenue (₩tn)', r => r.rev / 1000, 'rev', v => v / 1000, 1], ['Operating margin', r => r.op_m, null, null, 'p'], ['EPS (₩)', r => r.eps, 'eps', v => v, 0], ['FCF per share (₩)', r => r.fcfps, 'fcfps', v => v, 0],
    ['Capex (₩tn)', r => r.capex / 1000, 'capex', v => v / 1000, 1], ['Book value per share (₩)', r => r.bvps, 'bvps', v => v, 0], ['Net cash (₩tn)', r => r.net_cash / 1000, null, null, 1]];
  const FYS = ['FY26', 'FY27', 'FY28', 'FY29'];
  const fmt = (v, d) => d === 'p' ? pf(v) : nf(v, d);
  const sbs = `<details open><summary>Cases side by side</summary><div class="qc-wrap"><table><thead><tr><th class="l">Line · case</th>${FYS.map(f => `<th>${f}E</th>`).join('')}<th>FY27 vs consensus</th><th>FY28 vs consensus</th></tr></thead><tbody>
  ${SB.map(([lab, get, ck, cf, d]) => `<tr class="g"><td class="l" colspan="${FYS.length + 3}">${esc(lab)}</td></tr>` + CASES.map(([k, l]) => { const Rk = R[k];
    return `<tr><td class="l">${esc(l)}${k === W.pick.up ? ' <span class="muted">· sets the upside</span>' : k === W.pick.dn ? ' <span class="muted">· sets the downside</span>' : ''}</td>${FYS.map(f => `<td>${Rk.by[f] ? fmt(get(Rk.by[f]), d) : '–'}</td>`).join('')}${['FY27', 'FY28'].map(f => { const c = ck && consV(ck, f), v = Rk.by[f] && get(Rk.by[f]); const g = fin(c) && fin(v) && c ? v / cf(c) - 1 : null; return `<td class="${cls(g)}">${ck ? spf(g, 1) : ''}</td>`; }).join('')}</tr>`; }).join('')
    + (ck ? `<tr class="sub"><td class="l">Consensus (Visible Alpha, in the model)</td>${FYS.map(f => `<td>${fin(consV(ck, f)) ? fmt(cf(consV(ck, f)), d) : '–'}</td>`).join('')}<td></td><td></td></tr>` : '')).join('')}
  </tbody></table></div></details>`;

  // annual detail for one case
  const chips = (attr, cur) => `<span class="qc-chips">${CASES.map(([k, l]) => `<button data-${attr}="${k}" class="${k === cur ? 'on' : ''}">${esc(l)}</button>`).join('')}</span>`;
  const RA = R[s.show], hy = annualHist(s);
  const AY = [hy].concat(FYS.map(f => RA.by[f]));
  const ann = `<h3>Annual model · ${esc(CL[s.show])}</h3><div class="qc-bar">${chips('show', s.show)}<label><input type="checkbox" data-a="cons" ${s.cons ? 'checked' : ''}> Show consensus</label></div>
  <div class="qc-wrap"><table><thead><tr><th class="l">KRW bn unless stated</th>${AY.map(r => `<th>${esc(r ? (r.fy + (r.fy === 'FY25' ? 'A' : 'E')) : '')}</th>`).join('')}</tr></thead><tbody>${annRows(AY, s, consV)}</tbody></table></div>`;

  // quarterly drivers and outputs
  const RQ = R[s.qShow], ed = s.qShow.startsWith('my_');
  const ovk = ed ? (W.ov[s.qShow] || {}) : {};
  const seedD = ed ? drivers(Object.assign({}, s, { work: Object.assign({}, W, { ov: { my_base: {}, my_down: {} } }) }), s.qShow) : null;
  const curD = drivers(s, s.qShow);
  const QL = I.q, last = lastHist(s);
  const qt = `<h3>Quarterly drivers · ${esc(CL[s.qShow])}</h3><div class="qc-bar">${chips('qshow', s.qShow)}${ed ? `<label>Start from <select data-seed="${s.qShow}">${opt(CASES.filter(c => c[0] !== s.qShow), W.seed[s.qShow] || SEED[s.qShow])}</select></label><button class="qc-btn" data-a="reset" data-c="${s.qShow}">Clear my changes</button>` : '<span class="muted">Analyst cases are read-only. Pick My base or My downside to edit.</span>'}</div>
  ${ed ? '<p class="qc-src">Type a percentage (for example 5 for 5%). Yellow cells are your changes; hover to see the starting value. Tab moves along the row. Shift+click a cell to fill your value to every later quarter.</p>' : ''}
  <div class="qc-wrap"><table><thead><tr><th class="l">Driver</th><th class="act">${esc(last.q)}</th>${QL.map(q => `<th>${esc(q)}</th>`).join('')}</tr></thead><tbody>
  ${DRV.map(([g, rows]) => `<tr class="g"><td class="l" colspan="${QL.length + 2}">${esc(g)}</td></tr>` + rows.map(([k, l, t]) => `<tr><td class="l">${esc(l)}</td><td class="act">${t === 'fx' ? nf(last.fx, 0) : pf(histDriver(s, k), 1)}</td>${QL.map((q, i) => {
    const v = curD[k][i], isEd = ed && ovk[k] && fin(ovk[k][q]), shown = t === 'fx' ? nf(v, 0) : fin(v) ? (v * 100).toFixed(1) : '';
    return ed ? `<td class="${isEd ? 'ed' : ''}" title="Starting value ${esc(t === 'fx' ? nf(seedD[k][i], 0) : pf(seedD[k][i], 1))}"><input class="qc-c" data-k="${k}" data-q="${esc(q)}" data-t="${t}" value="${esc(shown)}"></td>` : `<td>${t === 'fx' ? nf(v, 0) : pf(v, 1)}</td>`; }).join('')}</tr>`).join('')).join('')}
  <tr class="g"><td class="l" colspan="${QL.length + 2}">Result</td></tr>
  ${QROWS.map(([l, f, d, ck]) => `<tr${l.startsWith('  ') ? ' class="sub"' : ''}><td class="l">${esc(l.trim())}</td><td class="act">${fmt(f(last), d)}</td>${RQ.Q.map(r => `<td>${fmt(f(r), d)}</td>`).join('')}</tr>` + (ck && s.cons && I.cons_q && I.cons_q[ck] ? `<tr class="sub"><td class="l">Consensus</td><td class="act">${fmt(consQ(s, ck, last.q, d), d)}</td>${RQ.Q.map(r => `<td>${fmt(consQ(s, ck, r.q, d), d)}</td>`).join('')}</tr>` : '')).join('')}
  </tbody></table></div>`;

  const src = `<p class="qc-src">Source: ${esc(I.meta.analyst)}'s model <a href="${esc(I.meta.url)}" target="_blank" rel="noopener">${esc(I.meta.file)}</a>, saved ${esc(String(I.meta.modified).slice(0, 10))}; read ${esc(I.meta.built_at)}. Every case is recalculated with the model's own formulas (checked: the downside case matches the model to the won every quarter; the base case is within ${esc(I.meta.base_check || '0.4%')} of the model's stored base). Consensus: Visible Alpha, as pasted in the model. ${esc(I.meta.notes || '')}</p>`;
  el.innerHTML = head + vt + sbs + ann + qt + src;
  wire(s, el, co);
}
const QROWS = [
  ['HBM revenue', r => r.hbm_rev, 0], ['Conventional DRAM revenue', r => r.ddr_rev, 0], ['NAND revenue', r => r.nand_rev, 0], ['Total revenue', r => r.rev, 0, 'rev'],
  ['Operating profit', r => r.op, 0, 'op'], ['  Operating margin', r => r.op / r.rev, 'p'], ['EPS (₩)', r => r.eps, 0, 'eps'],
  ['Capex', r => r.capex, 0, 'capex'], ['Free cash flow', r => r.fcf, 0, 'fcf'], ['Cash (end of quarter)', r => r.cash, 0], ['Book value (end of quarter)', r => r.equity, 0]];
function lastHist(s) { const H = s.I.hist, j = s.I.hq.length - 1, r = { q: s.I.hq[j] }; for (const k in H) r[k] = H[k][j]; r.fx = s.I.fixed.fx_hist ? s.I.fixed.fx_hist[j] : null; if (!fin(r.fx) && fin(r.ddr_rev) && fin(r.ddr_bits) && fin(r.ddr_px)) r.fx = r.ddr_rev / r.ddr_bits / r.ddr_px * 1000; return r; }
function histDriver(s, k) {
  const H = s.I.hist, j = s.I.hq.length - 1, g = a => a && fin(a[j]) && fin(a[j - 1]) && a[j - 1] ? a[j] / a[j - 1] - 1 : null;
  return { hbm_bits_g: g(H.hbm_bits), hbm_px_g: g(H.hbm_px), hbm_margin: fin(H.hbm_op[j]) ? H.hbm_op[j] / H.hbm_rev[j] : null, ddr_bits_g: g(H.ddr_bits), ddr_px_g: g(H.ddr_px), ddr_cost_g: g(H.ddr_cpb),
    nand_bits_g: g(H.nand_bits), nand_px_g: g(H.nand_px), nand_cost_g: g(H.nand_cpb), sga_g: g(H.sga), tax: fin(H.tax_amt[j]) && H.ebt[j] ? H.tax_amt[j] / H.ebt[j] : null,
    cfo_margin: H.cfo[j] / H.rev[j], capex_pct: H.capex[j] / H.rev[j], bb_pct: null }[k];
}
function consQ(s, ck, q, d) { const C = s.I.cons_q, L = s.I.cons_q_labels || [], j = L.indexOf(q); const v = j >= 0 && C[ck] ? C[ck][j] : null; return v; }
function annualHist(s) {
  const H = s.I.hist, L = s.I.hq, idx = L.map((q, j) => q.slice(2, 4) === '25' ? j : -1).filter(j => j >= 0); if (idx.length !== 4) return null;
  const sum = k => H[k] && idx.every(j => fin(H[k][j])) ? idx.reduce((a, j) => a + H[k][j], 0) : null, lastv = k => H[k] ? H[k][idx[3]] : null;
  const r = { fy: 'FY25' };
  ['hbm_rev', 'ddr_rev', 'dram_rev', 'nand_rev', 'other_rev', 'rev', 'dram_op', 'nand_op', 'other_op', 'op', 'sga', 'gp', 'dep', 'amort', 'ebitda', 'ni', 'cfo', 'capex', 'fcf', 'hbm_bits', 'ddr_bits', 'nand_bits'].forEach(k => { r[k] = sum(k); });
  ['cash', 'equity', 'ppe', 'intang', 'ar', 'inv', 'ap', 'oca', 'olta'].forEach(k => { r[k] = lastv(k); });
  r.debt = (lastv('cur_debt') || 0) + (lastv('lt_debt') || 0); r.misc = lastv('misc_liab'); r.accr = lastv('accr') || 0;
  r.shares = idx.reduce((a, j) => a + (H.shares[j] || 0), 0) / 4; r.sh_eop = (H.eop_sh && fin(H.eop_sh[idx[3]]) ? H.eop_sh[idx[3]] : H.shares[idx[3]] / 1000);
  r.eps = fin(r.ni) ? r.ni / r.shares * 1000 : null; r.fcfps = fin(r.fcf) ? r.fcf / r.shares * 1000 : null; r.dram_bits = fin(r.hbm_bits) && fin(r.ddr_bits) ? r.hbm_bits + r.ddr_bits : null;
  enrich(r); return r;
}
function annRows(AY, s, consV) {
  const fy = r => r && r.fy, yy = (r, k) => { const i = AY.indexOf(r); const p = AY[i - 1]; return r && p && fin(r[k]) && fin(p[k]) && p[k] ? r[k] / p[k] - 1 : null; };
  const rows = [
    ['g', 'Revenue'], ['HBM revenue', r => r.hbm_rev, 0], ['  HBM share of DRAM revenue', r => r.hbm_sh, 'p'], ['Conventional DRAM revenue', r => r.ddr_rev, 0], ['DRAM revenue', r => r.dram_rev, 0, 'dram_rev'],
    ['  DRAM bits, y/y', r => yy(r, 'dram_bits'), 'p'], ['NAND revenue', r => r.nand_rev, 0, 'nand_rev'], ['  NAND bits, y/y', r => yy(r, 'nand_bits'), 'p'], ['Other revenue', r => r.other_rev, 0],
    ['t', 'Total revenue', r => r.rev, 0, 'rev'], ['  y/y', r => yy(r, 'rev'), 'p'],
    ['g', 'Profit'], ['DRAM operating profit', r => r.dram_op, 0], ['  DRAM margin', r => r.dram_m, 'p'], ['NAND operating profit', r => r.nand_op, 0], ['  NAND margin', r => r.nand_m, 'p'],
    ['Gross profit', r => r.gp, 0], ['  Gross margin', r => r.gm, 'p', 'gm'], ['SG&A', r => r.sga, 0], ['t', 'Operating profit', r => r.op, 0, 'op'], ['  Operating margin', r => r.op_m, 'p'], ['EBITDA', r => r.ebitda, 0],
    ['Net income', r => r.ni, 0], ['Diluted shares, average (m)', r => r.shares, 0], ['t', 'EPS (₩)', r => r.eps, 0, 'eps'], ['  y/y', r => yy(r, 'eps'), 'p'],
    ['g', 'Cash flow and capex'], ['Operating cash flow', r => r.cfo, 0, 'cfo'], ['t', 'Capex', r => r.capex, 0, 'capex'], ['  Capex, % of revenue', r => r.capex_pct, 'p'], ['  Depreciation and amortization', r => fin(r.dep) ? r.dep + (r.amort || 0) : null, 0],
    ['Free cash flow', r => r.fcf, 0, 'fcf'], ['FCF per share (₩)', r => r.fcfps, 0, 'fcfps'], ['Buybacks', r => r.buyback, 0],
    ['g', 'Book value (year-end)'], ['Cash', r => r.cash, 0], ['Less debt', r => fin(r.debt) ? -r.debt : null, 0], ['  Net cash', r => r.net_cash, 0], ['Net PP&E', r => r.ppe, 0], ['Intangible assets', r => r.intang, 0],
    ['Net working capital', r => r.nwc, 0], ['Other assets less other liabilities', r => r.oth_net, 0], ['t', 'Book value (shareholders\' equity)', r => r.equity, 0],
    ['Tangible book value', r => r.tbv, 0], ['Tangible book value ex net cash', r => r.tbv_xc, 0], ['Year-end diluted shares (m)', r => r.sh_ye, 0],
    ['t', 'Book value per share (₩)', r => r.bvps, 0, 'bvps'], ['Tangible book value per share (₩)', r => r.tbvps, 0], ['Tangible book ex net cash per share (₩)', r => r.tbv_xcps, 0],
    ['Return on equity', r => { const i = AY.indexOf(r), p = AY[i - 1]; return r && p && fin(r.ni) && fin(r.equity) && fin(p.equity) ? r.ni / ((r.equity + p.equity) / 2) : null; }, 'p']];
  const fmt = (v, d) => d === 'p' ? pf(v) : nf(v, d);
  const W = AY.length + 1;
  return rows.map(x => {
    if (x[0] === 'g') return `<tr class="g"><td class="l" colspan="${W}">${esc(x[1])}</td></tr>`;
    const tot = x[0] === 't', [l, f, d, ck] = tot ? x.slice(1) : x;
    const main = `<tr class="${tot ? 'tot' : l.startsWith('  ') ? 'sub' : ''}"><td class="l">${esc(l.trim())}</td>${AY.map(r => `<td>${r ? fmt(f(r), d) : '–'}</td>`).join('')}</tr>`;
    if (!ck || !s.cons) return main;
    const cv = AY.map(r => r ? consV(ck, r.fy) : null);
    if (!cv.some(fin)) return main;
    return main + `<tr class="sub"><td class="l">Consensus</td>${cv.map(v => `<td>${fmt(v, d)}</td>`).join('')}</tr>`
      + `<tr class="sub"><td class="l">vs consensus</td>${AY.map((r, i) => { const v = r && f(r), c = cv[i]; const g = d === 'p' ? (fin(v) && fin(c) ? (v - c) : null) : (fin(v) && fin(c) && c ? v / c - 1 : null); return `<td class="${cls(g)}">${d === 'p' ? (fin(g) ? (g >= 0 ? '+' : '') + (g * 10000).toFixed(0) + 'bp' : '') : spf(g, 1)}</td>`; }).join('')}</tr>`;
  }).join('');
}
function countOv(o) { let n = 0; for (const k in o || {}) for (const q in o[k]) if (fin(o[k][q])) n++; return n; }
function stripMeta(w) { const o = clone(w); delete o.saved_at; delete o.saved_by; delete o.model_file; return o; }

function wire(s, el, co) {
  const W = s.work, rp = () => paint(s, el, co);
  el.querySelectorAll('[data-show]').forEach(b => b.onclick = () => { s.show = b.dataset.show; rp(); });
  el.querySelectorAll('[data-qshow]').forEach(b => b.onclick = () => { s.qShow = b.dataset.qshow; rp(); });
  el.querySelectorAll('[data-pick]').forEach(x => x.onchange = () => { W.pick[x.dataset.pick] = x.value; s.ok = ''; rp(); });
  el.querySelectorAll('[data-v]').forEach(x => x.onchange = () => { const v = W.val[x.dataset.v], f = x.dataset.f; v[f] = f === 'x' ? (fin(parseFloat(x.value)) ? parseFloat(x.value) : v.x) : x.value; s.ok = ''; rp(); });
  el.querySelectorAll('[data-seed]').forEach(x => x.onchange = () => { W.seed[x.dataset.seed] = x.value; s.ok = ''; rp(); });
  const cons = el.querySelector('[data-a="cons"]'); if (cons) cons.onchange = () => { s.cons = cons.checked; rp(); };
  el.querySelectorAll('[data-a="reset"]').forEach(b => b.onclick = () => { if (confirm('Clear all your changes to ' + CL[b.dataset.c] + '?')) { W.ov[b.dataset.c] = {}; s.ok = ''; rp(); } });
  const disc = el.querySelector('[data-a="discard"]'); if (disc) disc.onclick = () => { s.work = normalize(s.doc, s.I); s.msg = ''; s.ok = ''; rp(); };
  const save = el.querySelector('[data-a="save"]'); if (save) save.onclick = () => doSave(s, rp);
  el.querySelectorAll('input.qc-c').forEach(inp => {
    const commit = (fill) => {
      const k = inp.dataset.k, q = inp.dataset.q, t = inp.dataset.t, raw = String(inp.value).replace(/[%,\s]/g, '');
      const ck = s.qShow, ov = W.ov[ck] || (W.ov[ck] = {});
      const seed = drivers(Object.assign({}, s, { work: Object.assign({}, W, { ov: { my_base: {}, my_down: {} } }) }), ck);
      const qi = s.I.q.indexOf(q), targets = fill ? s.I.q.slice(qi) : [q];
      targets.forEach(qq => {
        const i = s.I.q.indexOf(qq);
        if (raw === '') { if (ov[k]) delete ov[k][qq]; return; }
        const n = parseFloat(raw); if (!fin(n)) return;
        const v = t === 'fx' ? n : n / 100;
        if (Math.abs(v - seed[k][i]) < 1e-9) { if (ov[k]) delete ov[k][qq]; } else (ov[k] || (ov[k] = {}))[qq] = v;
      });
      if (ov[k] && !Object.keys(ov[k]).length) delete ov[k];
      s.ok = ''; const y = window.scrollY, ws = el.querySelectorAll('.qc-wrap'), sc = ws[ws.length - 1], sl = sc ? sc.scrollLeft : 0, st = sc ? sc.scrollTop : 0;
      rp(); window.scrollTo(0, y);
      const ws2 = el.querySelectorAll('.qc-wrap'), qw = ws2[ws2.length - 1]; if (qw) { qw.scrollLeft = sl; qw.scrollTop = st; }
      const nf2 = s.nextFocus; s.nextFocus = null;
      if (nf2) { const t2 = el.querySelector(`input.qc-c[data-k="${nf2.k}"][data-q="${nf2.q}"]`); if (t2) { t2.focus(); t2.select(); } }
    };
    inp.addEventListener('change', () => commit(false));
    inp.addEventListener('click', e => { if (e.shiftKey && inp.value !== '') { commit(true); } });
    inp.addEventListener('keydown', e => {
      if (e.key === 'Enter') { e.preventDefault(); inp.blur(); return; }
      if (e.key === 'Tab') { const L = s.I.q, i = L.indexOf(inp.dataset.q) + (e.shiftKey ? -1 : 1); s.nextFocus = i >= 0 && i < L.length ? { k: inp.dataset.k, q: L[i] } : null; }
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

// ---------- hook into the Quarterly review tab ----------
function hook() {
  const orig = window.__mqView; if (!orig || orig.__qc) return !!orig;
  const wrapped = function (co, host) { const r = orig.apply(this, arguments); try { if (idOf(co)) view(co, host); } catch (e) { console.error('qr cases', e); } return r; };
  wrapped.__qc = true; window.__mqView = wrapped;
  // repaint if the Quarterly review tab is already open
  const m = /^#stocks\/([^/]+)\/mqr/.exec(location.hash || ''); const body = document.getElementById('sk-body');
  if (m && body && !body.querySelector('.qc-host')) { const key = decodeURIComponent(m[1]); view({ key, t: key.replace('-', ' ') }, body); }
  return true;
}
if (!hook()) { let n = 0; const t = setInterval(() => { if (hook() || ++n > 200) clearInterval(t); }, 100); }
window.__qrCases = { view, load, ST, SUP, idOf };
})();

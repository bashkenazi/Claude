/* rr v1 — Risk / reward: back-of-the-envelope bear / base / bull for every Tier 1–3 stock.
   Data: db doc rr/universe (Visible Alpha fiscal-year consensus, written by Claude from Snowflake SRS_VENDORS.FUNDAMENTALS),
   live FactSet (last price, market value, FY consensus high/low, net debt, 5 years of monthly NTM consensus and month-end prices).
   Edits per stock are saved for everyone in rr_edit/<id>. Views: Stocks › company › Risk / reward, and #stocks/~rr (all names). */
(function () {
'use strict';
const RR = { db: null, mcp: null, uni: null, by: new Map(), edits: new Map(), mkt: {}, loading: new Set(), err: '' };
const U = x => String(x == null ? '' : x).toUpperCase().trim();
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const fin = x => x != null && isFinite(x);
const idOf = t => U(t).replace(/[^A-Z0-9]/g, '_');
const keyOf = t => String(t).replace(/\s+/g, '-');
const METHODS = { pe: { l: 'P/E', drv: 'eps', dl: 'EPS', fs: 'EPS' }, evebitda: { l: 'EV/EBITDA', drv: 'ebitda', dl: 'EBITDA', fs: 'EBITDA' }, evs: { l: 'EV/sales', drv: 'rev', dl: 'Revenue', fs: 'SALES' }, pfcf: { l: 'P/FCF', drv: 'fcf', dl: 'FCF', fs: 'FCF' } };
const MK = ['pe', 'evebitda', 'evs', 'pfcf'];
const SC = [['bear', 'Bear'], ['base', 'Base'], ['bull', 'Bull']];

RR.ready = (window.claude && typeof window.claude.use === 'function'
  ? Promise.all([window.claude.use('db').catch(() => null), window.claude.use('mcp').catch(() => null)])
  : Promise.resolve([null, null])).then(async ([d, m]) => {
  RR.db = d; RR.mcp = m;
  if (!d) { RR.err = 'The page database is not available in this view.'; return; }
  try {
    const s = await d.collection('rr').doc('universe').get();
    if (s.exists) { RR.uni = JSON.parse(JSON.stringify(s.data())); RR.uni.names.forEach(n => [n.t, n.bbg, n.va, n.bbg.replace(/ US$/, ''), n.bbg.replace(/ JT$/, ' JP'), n.va.replace(/ JP$/, ' JT')].forEach(k => { if (k && !RR.by.has(U(k))) RR.by.set(U(k), n); })); }
    else RR.err = 'No risk / reward universe saved yet (rr/universe). Ask Claude to refresh it.';
  } catch (e) { RR.err = 'Could not read rr/universe.'; }
  try { const q = await d.collection('rr_edit').get(); (q ? q.docs : []).forEach(x => { if (x.exists) RR.edits.set(x.id, JSON.parse(JSON.stringify(x.data()))); }); } catch (e) { }
});
const find = co => co && (RR.by.get(U(co.t)) || RR.by.get(U(co.bbg)) || RR.by.get(U(String(co.bbg || '').replace(/ JP$/, ' JT'))) || RR.by.get(U(String(co.bbg || '').replace(/ JT$/, ' JP'))));

// ---------- FactSet (live, cached by the connector) ----------
const fsCall = (tool, input, ttl) => RR.mcp.callTool('FactSet', tool, input, { cache: { staleTime: ttl || 6 * 3600e3, gcTime: 7 * 864e5 } }).then(r => (r && r.payload && r.payload.data) || []);
const iso = d => d.toISOString().slice(0, 10);
const chunks = (a, n) => { const o = []; for (let i = 0; i < a.length; i += n) o.push(a.slice(i, i + n)); return o; };
async function loadMkt(names, onStep) {
  const ids = [...new Set(names.map(n => n.fs).filter(Boolean))].filter(i => !RR.mkt[i] && !RR.loading.has(i));
  if (!ids.length || !RR.mcp) return;
  ids.forEach(i => { RR.loading.add(i); RR.mkt[i] = { px: null, pxd: null, cur: null, mv: null, fy: {}, h: {} }; });
  const now = new Date(), s5 = iso(new Date(now.getFullYear() - 5, now.getMonth(), 1)), s10 = iso(new Date(Date.now() - 12 * 864e5)), end = iso(now);
  const O = i => RR.mkt[i];
  let done = 0; const tick = () => { done++; if (onStep) onStep(done, total); };
  const jobs = [];
  chunks(ids, 50).forEach(b => {
    jobs.push(() => fsCall('FactSet_GlobalPrices', { ids: b, data_type: 'prices', startDate: s10, fields: ['price'], adjust: 'SPLIT', request_id: 'rr-px-' + end }, 15 * 60e3)
      .then(rows => rows.forEach(r => { const o = O(r.requestId); if (o && r.price != null && (!o.pxd || r.date > o.pxd)) { o.px = r.price; o.pxd = r.date; o.cur = r.currency; } })));
    jobs.push(() => fsCall('FactSet_GlobalPrices', { ids: b, data_type: 'market_value', request_id: 'rr-mv-' + end }, 6 * 3600e3)
      .then(rows => rows.forEach(r => { const o = O(r.requestId); if (o) { o.mv = r.currentMarketValue; o.mvc = r.currency; } })));
    jobs.push(() => fsCall('FactSet_GlobalPrices', { ids: b, data_type: 'prices', startDate: s5, frequency: 'M', fields: ['price'], adjust: 'SPLIT', request_id: 'rr-mpx-' + end.slice(0, 7) }, 24 * 3600e3)
      .then(rows => rows.forEach(r => { const o = O(r.requestId); if (!o || r.price == null) return; const d = new Date(r.date + 'T00:00:00Z'); d.setUTCDate(d.getUTCDate() + 5); (o.h.PX = o.h.PX || {})[iso(d).slice(0, 7)] = r.price; })));
  });
  ['EPS', 'SALES', 'EBITDA', 'FCF', 'NET_DEBT'].forEach(m => chunks(ids, 400).forEach(b => jobs.push(() => fsCall('FactSet_EstimatesConsensus', { ids: b, estimate_type: 'consensus_rolling', metrics: [m], relativeFiscalStart: 0, relativeFiscalEnd: 3, periodicity: 'ANN', currency: 'LOCAL', request_id: 'rr-fy-' + end }, 12 * 3600e3)
    .then(rows => rows.forEach(r => { const o = O(r.requestId); if (!o) return; (o.fy[m] = o.fy[m] || []).push({ end: r.fiscalEndDate, mean: r.mean, med: r.median, hi: r.high, lo: r.low, n: r.estimateCount, cur: r.estimateCurrency }); })))));
  ['EPS', 'SALES', 'EBITDA'].forEach(m => chunks(ids, 60).forEach(b => jobs.push(() => fsCall('FactSet_EstimatesConsensus', { ids: b, estimate_type: 'consensus_rolling', metrics: [m], relativeFiscalStart: 1, relativeFiscalEnd: 1, periodicity: 'NTMA', currency: 'LOCAL', startDate: s5, endDate: end, frequency: 'AM', request_id: 'rr-ntm-' + end.slice(0, 7) }, 24 * 3600e3)
    .then(rows => rows.forEach(r => { const o = O(r.requestId); if (!o || r.mean == null) return; (o.h[m] = o.h[m] || {})[String(r.estimateDate).slice(0, 7)] = r.mean; })))));
  const total = jobs.length;
  // run a few at a time so the connector is not flooded
  let k = 0; const worker = async () => { while (k < jobs.length) { const j = jobs[k++]; try { await j(); } catch (e) { } tick(); } };
  await Promise.all([worker(), worker(), worker(), worker()]);
  ids.forEach(i => RR.loading.delete(i));
}

// ---------- model ----------
const q = (a, p) => { if (!a.length) return null; const s = a.slice().sort((x, y) => x - y), i = (s.length - 1) * p, lo = Math.floor(i), hi = Math.ceil(i); return s[lo] + (s[hi] - s[lo]) * (i - lo); };
const endOf = (n, y) => n.fye ? new Date(`${y}-${n.fye}T00:00:00Z`) : new Date(`${y}-12-31T00:00:00Z`);
function fsFor(m, arrRows, endD) { let best = null, bd = 1e18; (arrRows || []).forEach(r => { const d = Math.abs(new Date(r.end + 'T00:00:00Z') - endD); if (d < bd) { bd = d; best = r; } }); return bd <= 45 * 864e5 ? best : null; }

function model(n, ed) {
  ed = ed || {};
  const mk = RR.mkt[n.fs] || null, d = n.d || {};
  const years = [...new Set(Object.values(d).flatMap(o => Object.keys(o || {})))].map(Number).filter(y => y > (n.y0 || 0)).sort();
  const soon = new Date(Date.now() + 270 * 864e5);
  const autoY = years.find(y => endOf(n, y) >= soon) || years[1] || years[0];
  const Y = ed.year && years.includes(+ed.year) ? +ed.year : autoY;
  const Y1 = years[0];
  const pxL = mk && mk.px, cur = mk && mk.cur;
  const ccyOk = !n.ccy || !cur || n.ccy === cur;
  // driver value for metric k in year y: Visible Alpha when the currency matches the listing, else FactSet mean
  const fsK = { eps: 'EPS', rev: 'SALES', ebitda: 'EBITDA', fcf: 'FCF' };
  const drv = (k, y) => { const v = d[k] && d[k][y]; if (ccyOk && fin(v)) return { v, src: 'Visible Alpha · ' + ((n.k || {})[k] || k) };
    const r = mk && fsFor(k, mk.fy[fsK[k]], endOf(n, y)); if (r && fin(r.mean)) return { v: k === 'eps' ? r.mean : r.mean * 1e6, src: 'FactSet consensus mean' + (ccyOk ? '' : ' (Visible Alpha reports in ' + n.ccy + ')') }; return { v: null, src: '' }; };
  const px = fin(+ed.px) && ed.px !== '' ? +ed.px : pxL;
  const sh = mk && fin(mk.mv) && fin(pxL) && pxL ? mk.mv * 1e6 / pxL : null;
  let nd = null, ndSrc = '';
  const ndVa = d.nd ? (d.nd[n.y0] ?? d.nd[String(n.y0)]) : null;
  if (ccyOk && fin(ndVa)) { nd = ndVa; ndSrc = 'Visible Alpha FY' + String(n.y0).slice(2) + ' net debt'; }
  else if (mk && mk.fy.NET_DEBT) { const r = mk.fy.NET_DEBT.slice().sort((a, b) => a.end < b.end ? -1 : 1).filter(r => new Date(r.end) <= new Date()).pop() || mk.fy.NET_DEBT[0]; if (r && fin(r.med ?? r.mean)) { nd = (r.med ?? r.mean) * 1e6; ndSrc = 'FactSet net debt, FY ending ' + r.end; } }
  if (ed.nd != null && ed.nd !== '' && fin(+ed.nd)) { nd = +ed.nd * 1e6; ndSrc = 'your input'; }
  const mcap = fin(px) && fin(sh) ? px * sh : null, ev = fin(mcap) ? mcap + (nd || 0) : null;
  const D = {}, D1 = {};
  ['eps', 'rev', 'ebitda', 'fcf'].forEach(k => { D[k] = drv(k, Y); D1[k] = drv(k, Y1); });
  const mult = (m, dd) => { const v = dd[METHODS[m].drv].v; if (!fin(v) || v <= 0) return null; return m === 'pe' ? (fin(px) ? px / v : null) : m === 'pfcf' ? (fin(mcap) ? mcap / v : null) : (fin(ev) ? ev / v : null); };
  // 5-year NTM multiple history (monthly); EV uses today's share count and net debt
  const H = {};
  if (mk && mk.h.PX) {
    const P = mk.h.PX, months = Object.keys(P).sort();
    const ser = (m) => months.map(ym => { const p = P[ym]; if (!fin(p)) return null;
      if (m === 'pe') { const e = (mk.h.EPS || {})[ym]; return fin(e) && e > 0 ? p / e : null; }
      if (m === 'evs' || m === 'evebitda') { const x = (mk.h[m === 'evs' ? 'SALES' : 'EBITDA'] || {})[ym]; return fin(x) && x > 0 && fin(sh) ? (p * sh + (nd || 0)) / (x * 1e6) : null; }
      return null; }).map((v, i) => ({ ym: months[i], v })).filter(o => fin(o.v) && o.v > 0 && o.v < (m === 'pe' ? 250 : 150));
    ['pe', 'evs', 'evebitda'].forEach(m => { const s = ser(m); if (s.length < 12) return; const v = s.map(o => o.v), last = v[v.length - 1];
      H[m] = { s, min: Math.min(...v), p25: q(v, .25), med: q(v, .5), p75: q(v, .75), max: Math.max(...v), now: last, pct: v.filter(x => x <= last).length / v.length, n: v.length, from: s[0].ym }; });
  }
  // primary method: the obvious one for the business
  const cm = {}; MK.forEach(m => { cm[m] = mult(m, D); });
  const revPrev = drv('rev', Y - 1).v;
  const pick = () => {
    const sub = n.sub || '', eps = D.eps.v, eb = D.ebitda.v, rv = D.rev.v, fc = D.fcf.v;
    if (/Holding Cos/.test(sub)) return ['pe', 'Holding company: valued on NAV in practice; P/E shown as a cross-check.'];
    if (/GPU Rental|DC Infra|IPPs|Power Generation|Power EPC|Nuclear/.test(sub) && fin(eb) && eb > 0) return ['evebitda', 'Capital-heavy, contracted or asset-backed business: valued on EV/EBITDA.'];
    if (!(fin(eps) && eps > 0) || (fin(cm.pe) && cm.pe > 80)) return fin(eb) && eb > 0 && fin(cm.evebitda) && cm.evebitda < 60 ? ['evebitda', 'Earnings negative or not yet meaningful, EBITDA positive: EV/EBITDA.'] : ['evs', 'Earnings negative or not yet meaningful: EV/sales.'];
    if (/Software/.test(sub)) { const g = fin(rv) && fin(revPrev) && revPrev ? rv / revPrev - 1 : null, fm = fin(fc) && fin(rv) && rv ? fc / rv : null;
      if (fin(g) && g < 0.12) return ['pe', `Mature software (FY${String(Y).slice(2)} revenue growth ${Math.round(g * 100)}%): P/E.`];
      if (fin(cm.pe) && cm.pe <= 35) return ['pe', `Profitable software on a normal earnings multiple (${cm.pe.toFixed(0)}x FY${String(Y).slice(2)}): P/E.`];
      if (fin(fm) && fm >= 0.15) return ['pfcf', `Growth software with a ${Math.round(fm * 100)}% FCF margin: price / FCF.`];
      if (!fin(cm.pe) || cm.pe <= 60) return ['pe', 'Profitable software, FCF depressed by investment: P/E.'];
      return ['evs', 'Growth software with earnings and FCF not yet representative: EV/sales.']; }
    if (/Space/.test(sub)) return ['evs', 'Pre-profit growth story: EV/sales.'];
    return ['pe', 'Profitable hardware, semis, internet or services business: P/E.'];
  };
  const [autoM, why] = pick();
  const M = ed.method && METHODS[ed.method] ? ed.method : autoM;
  // scenario defaults: drivers from the FactSet broker range (low / mean / high) applied to the base; multiples from the 5-year NTM range
  const base = D[METHODS[M].drv].v;
  const fr = mk && fsFor(M, mk.fy[METHODS[M].fs], endOf(n, Y));
  const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
  const rLo = fr && fin(fr.lo) && fin(fr.mean) && fr.mean > 0 ? clamp(fr.lo / fr.mean, 0.4, 1) : 0.85;
  const rHi = fr && fin(fr.hi) && fin(fr.mean) && fr.mean > 0 ? clamp(fr.hi / fr.mean, 1, 2.5) : 1.15;
  const h = H[M];
  const defM = h ? { bear: h.p25, base: h.med, bull: h.p75 } : fin(cm[M]) ? { bear: cm[M] * 0.75, base: cm[M], bull: cm[M] * 1.25 } : { bear: null, base: null, bull: null };
  const defD = fin(base) ? { bear: base * rLo, base, bull: base * rHi } : { bear: null, base: null, bull: null };
  const defP = { bear: 25, base: 50, bull: 25 };
  const val = (o, k, def) => o && o[k] != null && o[k] !== '' && fin(+o[k]) ? +o[k] : def;
  const unit = M === 'pe' ? 1 : 1e6;   // drivers other than EPS are entered in millions
  const S = {};
  SC.forEach(([k]) => {
    const p = val(ed.p, k, defP[k]), dv = val(ed.drv, k, fin(defD[k]) ? defD[k] / unit : null), mv = val(ed.mult, k, defM[k]);
    const dAbs = fin(dv) ? dv * unit : null;
    let tp = null;
    if (fin(dAbs) && fin(mv)) { if (M === 'pe') tp = dAbs * mv; else if (M === 'pfcf') tp = fin(sh) ? dAbs * mv / sh : null; else tp = fin(sh) ? (dAbs * mv - (nd || 0)) / sh : null; }
    S[k] = { p, drv: dv, mult: mv, tp, ret: fin(tp) && fin(px) && px ? tp / px - 1 : null, defDrv: fin(defD[k]) ? defD[k] / unit : null, defMult: defM[k], defP: defP[k] };
  });
  const pSum = SC.reduce((a, [k]) => a + (S[k].p || 0), 0) || 100;
  const ev1 = SC.every(([k]) => fin(S[k].tp)) ? SC.reduce((a, [k]) => a + S[k].tp * (S[k].p || 0), 0) / pSum : null;
  const er = fin(ev1) && fin(px) && px ? ev1 / px - 1 : null;
  const up = S.bull.ret, dn = S.bear.ret;
  const ratio = fin(up) && fin(dn) ? (dn < 0 ? (up > 0 ? up / -dn : 0) : Infinity) : null;
  const wUp = SC.reduce((a, [k]) => a + (fin(S[k].ret) && S[k].ret > 0 ? S[k].ret * S[k].p : 0), 0), wDn = SC.reduce((a, [k]) => a + (fin(S[k].ret) && S[k].ret < 0 ? -S[k].ret * S[k].p : 0), 0);
  const skew = wDn > 0 ? wUp / wDn : (wUp > 0 ? Infinity : null);
  // base-case target on every method (median multiple x FY driver) for the cross-check table
  const all = {};
  MK.forEach(m => { const dv = D[METHODS[m].drv].v, mm = H[m] ? H[m].med : cm[m]; let tp = null;
    if (fin(dv) && dv > 0 && fin(mm)) tp = m === 'pe' ? dv * mm : m === 'pfcf' ? (fin(sh) ? dv * mm / sh : null) : (fin(sh) ? (dv * mm - (nd || 0)) / sh : null);
    all[m] = { d1: D1[METHODS[m].drv].v, d: dv, src: D[METHODS[m].drv].src, now: cm[m], now1: mult(m, D1), h: H[m] || null, tp, ret: fin(tp) && fin(px) ? tp / px - 1 : null }; });
  return { n, mk, Y, Y1, years, px, pxL, pxd: mk && mk.pxd, cur: cur || n.ccy, ccyOk, sh, nd, ndSrc, mcap, ev, M, autoM, why, S, ev1, er, ratio, skew, all, fr, rLo, rHi, H, unit, pSum };
}

// ---------- formatting ----------
const fX = x => fin(x) ? (+x).toFixed(1) + 'x' : '–';
const fP = x => fin(x) ? (x > 0 ? '+' : '') + Math.round(x * 100) + '%' : '–';
const fN = (x, dp) => { if (!fin(x)) return '–'; const a = Math.abs(x); return a >= 1e12 ? (x / 1e12).toFixed(2) + 'T' : a >= 1e9 ? (x / 1e9).toFixed(2) + 'B' : a >= 1e6 ? (x / 1e6).toFixed(1) + 'M' : a >= 1000 ? Math.round(x).toLocaleString('en-US') : (+x).toFixed(dp == null ? 2 : dp); };
const fPx = x => !fin(x) ? '–' : Math.abs(x) >= 1000 ? Math.round(x).toLocaleString('en-US') : (+x).toFixed(2);
const cls = x => fin(x) ? (x >= 0 ? 'c-pos' : 'c-neg') : '';
const fR = r => r == null ? '–' : r === Infinity ? 'no downside' : r.toFixed(1) + ' : 1';
const verdict = m => { if (!fin(m.er) || m.ratio == null) return ''; const r = m.ratio;
  if (r === Infinity || (r >= 3 && m.er > 0.15)) return 'Skew strongly favours the upside';
  if (r >= 1.5 && m.er > 0) return 'Skew favours the upside';
  if (r >= 0.67) return 'Balanced risk / reward';
  return 'Skew favours the downside'; };

function spark(h, sc) {
  if (!h || !h.s || h.s.length < 2) return '';
  const W = 520, Hh = 120, pad = 22, v = h.s.map(o => o.v), lo = Math.min(...v, sc ? Math.min(...[sc.bear, sc.base, sc.bull].filter(fin)) : Infinity), hi = Math.max(...v, sc ? Math.max(...[sc.bear, sc.base, sc.bull].filter(fin)) : -Infinity);
  const x = i => pad + i * (W - 2 * pad) / (v.length - 1), y = val => Hh - pad - (val - lo) / ((hi - lo) || 1) * (Hh - 2 * pad);
  const line = v.map((val, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)},${y(val).toFixed(1)}`).join('');
  const hl = (val, c, t) => fin(val) ? `<line x1="${pad}" x2="${W - pad}" y1="${y(val).toFixed(1)}" y2="${y(val).toFixed(1)}" stroke="${c}" stroke-dasharray="3 3" stroke-width="1"/><text x="${W - pad + 2}" y="${(y(val) + 3).toFixed(1)}">${t}</text>` : '';
  return `<svg class="chart rr-spark" viewBox="0 0 ${W + 40} ${Hh}" role="img" aria-label="5-year NTM multiple history"><path d="${line}" fill="none" stroke="var(--accent)" stroke-width="1.5"/>${hl(h.med, 'var(--muted)', 'med ' + h.med.toFixed(1))}${sc ? hl(sc.bear, 'var(--neg)', 'bear') + hl(sc.bull, 'var(--pos)', 'bull') : ''}<text x="${pad}" y="${Hh - 4}">${esc(h.from)}</text><text x="${W - pad - 40}" y="${Hh - 4}">now ${h.now.toFixed(1)}x</text></svg>`;
}

// ---------- per-stock view ----------
const CSS = `.rr-top{display:flex;flex-wrap:wrap;gap:8px 18px;align-items:center;font-size:12.5px;margin:4px 0 8px}
.rr-top label{display:inline-flex;gap:4px;align-items:center}.rr-in{width:86px;font:inherit;font-family:var(--f-mono);font-size:12px;text-align:right;padding:2px 4px;border:1px solid var(--rule);border-radius:4px;background:var(--accent-wash);color:var(--accent)}
.rr-in.set{border-color:var(--accent);font-weight:600}.rr-in::placeholder{color:var(--muted);opacity:1}
.rr-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,150px),1fr));border:1px solid var(--rule);border-radius:8px;overflow:hidden;background:var(--surface)}
.rr-cards>div{padding:10px 12px;border-right:1px solid var(--rule);display:flex;flex-direction:column;gap:2px}.rr-cards>div:last-child{border-right:0}
.rr-cards .v{font-family:var(--f-mono);font-size:20px;font-weight:600}.rr-cards .l{font-size:12px;color:var(--muted)}
.rr-verd{padding:8px 12px;border-left:3px solid var(--accent);background:var(--accent-wash);border-radius:0 8px 8px 0;font-size:13.5px}
.rr-m button{font-size:12.5px}.rr-star{color:var(--warn);font-weight:700}.rr-t td.rr-pri,.rr-t th.rr-pri{background:var(--accent-wash)}
.rr-t th.bear{color:var(--neg)}.rr-t th.bull{color:var(--pos)}.rr-spark{max-width:600px}.rr-note{font:inherit;font-size:13px;width:100%;max-width:900px;min-height:52px;padding:6px;border:1px solid var(--rule-2);border-radius:6px;background:var(--surface);color:var(--ink)}
.rr-uni td a{text-decoration:none}.rr-uni td a:hover{text-decoration:underline}.rr-prog{font-size:12px;color:var(--muted)}`;
function css() { if (document.getElementById('rr-css')) return; const s = document.createElement('style'); s.id = 'rr-css'; s.textContent = CSS; document.head.appendChild(s); }

function viewHtml(m, ed, st) {
  const n = m.n, Ym = 'FY' + String(m.Y).slice(2) + 'E', Y1m = 'FY' + String(m.Y1).slice(2) + 'E', M = m.M, MM = METHODS[M], u = m.unit === 1 ? '' : ' (M)';
  const inp = (path, val, def, w) => { const set = val != null && val !== ''; return `<input class="rr-in${set ? ' set' : ''}" data-p="${path}" value="${set ? esc(val) : ''}" placeholder="${fin(def) ? esc(Math.abs(def) >= 1e4 ? Math.round(def) : +(+def).toFixed(2)) : ''}" inputmode="decimal"${w ? ` style="width:${w}px"` : ''} title="Default ${fin(def) ? esc((+def).toFixed(2)) : '–'}; type to override, clear to go back">`; };
  let h = `<div class="rr-top"><label>Price ${m.cur ? `<span class="sub">${esc(m.cur)}</span>` : ''} ${inp('px', ed.px, m.pxL)}</label><span class="sub">${m.pxd ? 'FactSet close ' + esc(m.pxd) : (RR.mcp ? 'loading price…' : 'no live price here')}</span>
<span>Mkt cap <b class="mono">${fN(m.mcap)}</b></span><label>Net debt (M) <span class="sub" title="${esc(m.ndSrc || 'no source found')}">ⓘ</span> ${inp('nd', ed.nd, fin(m.nd) ? m.nd / 1e6 : null, 96)}</label><span>EV <b class="mono">${fN(m.ev)}</b></span>
<label>Target year <select data-p="year">${m.years.map(y => `<option value="${y}"${y === m.Y ? ' selected' : ''}>FY${String(y).slice(2)}E</option>`).join('')}</select></label>
<span class="seg rr-m" role="group" aria-label="Valuation method">${MK.map(k => `<button type="button" data-m="${k}" aria-pressed="${k === M}">${METHODS[k].l}${k === m.autoM ? ' <span class="rr-star" title="Primary method for this business">★</span>' : ''}</button>`).join('')}</span></div>`;
  h += `<p class="sub" style="margin:0 0 8px"><span class="rr-star">★</span> ${esc(m.why)}${M !== m.autoM ? ` You are using ${esc(MM.l)} instead.` : ''}${!m.ccyOk ? ` Visible Alpha reports in ${esc(n.ccy)} but the stock trades in ${esc(m.cur)}, so drivers use FactSet consensus.` : ''}</p>`;
  // scenarios
  h += `<div class="tbl-wrap"><table class="dt rr-t"><thead><tr><th>${esc(MM.l)} · ${esc(Ym)}</th>${SC.map(([k, l]) => `<th class="n ${k}">${l}</th>`).join('')}<th>How the default is set</th></tr></thead><tbody>
<tr><td class="qr-name">Probability %</td>${SC.map(([k]) => `<td class="n">${inp('p.' + k, ed.p && ed.p[k], m.S[k].defP, 60)}</td>`).join('')}<td class="sub">25 / 50 / 25${Math.round(m.pSum) !== 100 ? ` · <span class="c-neg">adds to ${Math.round(m.pSum)}%, weights are rescaled</span>` : ''}</td></tr>
<tr><td class="qr-name">${esc(MM.dl)} ${esc(Ym)}${u}</td>${SC.map(([k]) => `<td class="n">${inp('drv.' + k, ed.drv && ed.drv[k], m.S[k].defDrv, 96)}</td>`).join('')}<td class="sub">Base = ${esc(m.all[M].src || 'consensus')}; bear / bull scaled by the FactSet broker low / high (${fin(m.rLo) ? Math.round((m.rLo - 1) * 100) : '–'}% / +${fin(m.rHi) ? Math.round((m.rHi - 1) * 100) : '–'}%)${m.fr ? `, ${m.fr.n || '?'} estimates` : ', no FactSet range: ±15%'}</td></tr>
<tr><td class="qr-name">${esc(MM.l)} multiple</td>${SC.map(([k]) => `<td class="n">${inp('mult.' + k, ed.mult && ed.mult[k], m.S[k].defMult, 70)}</td>`).join('')}<td class="sub">${m.H[M] ? `5-year NTM range since ${esc(m.H[M].from)}: 25th pct / median / 75th pct (low ${fX(m.H[M].min)}, high ${fX(m.H[M].max)})` : `No 5-year history: today's ${esc(Ym)} multiple ±25%`}</td></tr>
<tr class="qr-main"><td class="qr-name"><b>Target price</b></td>${SC.map(([k]) => `<td class="n"><b>${fPx(m.S[k].tp)}</b></td>`).join('')}<td class="sub">${M === 'pe' ? 'EPS × P/E' : M === 'pfcf' ? 'FCF × multiple ÷ shares' : 'driver × multiple − net debt, ÷ shares'}${M !== 'pe' && fin(m.sh) ? ` · ${fN(m.sh)} shares` : ''}</td></tr>
<tr><td class="qr-name">Return vs price</td>${SC.map(([k]) => `<td class="n ${cls(m.S[k].ret)}"><b>${fP(m.S[k].ret)}</b></td>`).join('')}<td></td></tr>
</tbody></table></div>`;
  h += `<div class="rr-cards"><div><span class="v ${cls(m.er)}">${fP(m.er)}</span><span class="l">Probability-weighted return</span></div><div><span class="v">${fPx(m.ev1)}</span><span class="l">Expected value</span></div><div><span class="v">${fR(m.ratio)}</span><span class="l">Upside / downside (bull ÷ bear)</span></div><div><span class="v">${fR(m.skew)}</span><span class="l">Probability-weighted up / down</span></div><div><span class="v">${m.H[M] ? Math.round(m.H[M].pct * 100) + '%' : '–'}</span><span class="l">Today's NTM ${esc(MM.l)} vs 5 years (percentile)</span></div></div>`;
  const v = verdict(m); if (v) h += `<p class="rr-verd"><b>${esc(v)}.</b> Bull ${fP(m.S.bull.ret)}, bear ${fP(m.S.bear.ret)}, base ${fP(m.S.base.ret)} on ${esc(Ym)} ${esc(MM.dl)} at ${esc(MM.l)}.</p>`;
  if (m.H[M]) h += spark(m.H[M], { bear: m.S.bear.mult, base: m.S.base.mult, bull: m.S.bull.mult });
  // every method
  h += `<h3 style="margin-top:12px">Every method · base case at the 5-year median multiple</h3><div class="tbl-wrap"><table class="dt rr-t"><thead><tr><th>Method</th><th class="n">Driver ${esc(Y1m)}</th><th class="n">Driver ${esc(Ym)}</th><th class="n">Today on ${esc(Y1m)}</th><th class="n">Today on ${esc(Ym)}</th><th class="n">NTM now</th><th class="n">5y low</th><th class="n">25th</th><th class="n">Median</th><th class="n">75th</th><th class="n">5y high</th><th class="n">Pctl</th><th class="n">Target @ median</th><th class="n">vs price</th></tr></thead><tbody>
${MK.map(k => { const a = m.all[k], H = a.h, pri = k === M ? ' rr-pri' : '', du = k === 'pe' ? 1 : 1e6; return `<tr><td class="${pri}">${k === m.autoM ? '<span class="rr-star">★</span> ' : ''}${esc(METHODS[k].l)} <span class="sub">${esc(METHODS[k].dl)}${k === 'pe' ? '' : ' M'}</span></td><td class="n${pri}">${fin(a.d1) ? fN(a.d1 / du) : '–'}</td><td class="n${pri}">${fin(a.d) ? fN(a.d / du) : '–'}</td><td class="n${pri}">${fX(a.now1)}</td><td class="n${pri}">${fX(a.now)}</td><td class="n${pri}">${H ? fX(H.now) : '–'}</td><td class="n${pri}">${H ? fX(H.min) : '–'}</td><td class="n${pri}">${H ? fX(H.p25) : '–'}</td><td class="n${pri}">${H ? fX(H.med) : '–'}</td><td class="n${pri}">${H ? fX(H.p75) : '–'}</td><td class="n${pri}">${H ? fX(H.max) : '–'}</td><td class="n${pri}">${H ? Math.round(H.pct * 100) + '%' : '–'}</td><td class="n${pri}">${fPx(a.tp)}</td><td class="n ${cls(a.ret)}${pri}">${fP(a.ret)}</td></tr>`; }).join('')}
</tbody></table></div><p class="sub qr-foot">Drivers: Visible Alpha fiscal-year consensus (reported where the year is done), saved ${esc((RR.uni || {}).as_of || '')}. Price, market value, broker high / low, net debt and the 5-year monthly NTM consensus and month-end prices are live from FactSet. P/FCF has no history (FactSet has no NTM FCF series here), so its median falls back to today's multiple. Historical EV multiples use today's share count and net debt. Amounts in ${esc(m.cur || n.ccy || '')}, millions except EPS and price.</p>`;
  h += `<label class="sub" style="display:flex;flex-direction:column;gap:4px;margin-top:8px">Notes on the scenarios (saved for everyone)<textarea class="rr-note" data-p="note">${esc(ed.note || '')}</textarea></label>
<div class="qr-bar ctl" style="position:static;border:0"><button type="button" class="btn" data-a="save">Save scenario</button><button type="button" class="btn" data-a="reset">Reset to defaults</button><button type="button" class="btn" data-a="refresh">Refresh FactSet</button><span class="muted qr-msg">${esc(st.msg || '')}${ed.updated ? ' · saved ' + esc(String(ed.updated).slice(0, 10)) : ''}</span></div>`;
  return h;
}

function setPath(o, p, v) { const ks = p.split('.'); let x = o; for (let i = 0; i < ks.length - 1; i++) x = x[ks[i]] = x[ks[i]] || {}; if (v === '' || v == null) delete x[ks[ks.length - 1]]; else x[ks[ks.length - 1]] = v; }

async function rrView(co, host) {
  css();
  host.innerHTML = `<section class="panel"><div class="panel-h"><h2>${esc(co.t)} · Risk / reward</h2><span class="muted">back of the envelope · bear / base / bull · <a class="ext" href="#stocks/~rr">all Tier 1–3 names →</a></span></div><div class="rr-body"><p class="sub">Loading…</p></div></section>`;
  const body = host.querySelector('.rr-body');
  await RR.ready;
  const n = find(co);
  if (!n) { body.innerHTML = `<p class="sub">${esc(RR.err || ('No risk / reward data for ' + co.t + ' yet. It covers the Tier 1–3 names with Visible Alpha coverage.'))}</p>`; return; }
  const id = idOf(n.t), st = { msg: '' };
  let ed = JSON.parse(JSON.stringify(RR.edits.get(id) || {}));
  const paint = () => { if (!document.body.contains(body)) return; const f = document.activeElement, fp = f && f.dataset && f.dataset.p, pos = f && f.selectionStart;
    try { body.innerHTML = viewHtml(model(n, ed), ed, st); } catch (e) { console.error(e); body.innerHTML = `<p class="sub c-neg">Risk / reward error: ${esc(e && e.message || e)} — tell Claude this message.</p>`; return; }
    if (fp) { const x = body.querySelector(`[data-p="${fp}"]`); if (x) { x.focus(); try { x.setSelectionRange(pos, pos); } catch (e) { } } } };
  paint();
  if (!n.fs) st.msg = 'No FactSet id for this name: enter the price by hand.';
  else if (!RR.mcp) st.msg = 'Live FactSet data needs the page open on claude.ai.';
  else { st.msg = 'Loading FactSet…'; paint(); await loadMkt([n], (a, b) => { st.msg = `Loading FactSet ${a}/${b}…`; }); st.msg = ''; }
  paint();
  body.addEventListener('input', e => { const t = e.target, p = t.dataset && t.dataset.p; if (!p || p === 'year' || p === 'note') { if (p === 'note') ed.note = t.value; return; } const v = t.value.trim().replace(/,/g, ''); if (v !== '' && !fin(+v)) return; setPath(ed, p, v === '' ? '' : +v); paint(); });
  body.addEventListener('change', e => { const t = e.target; if (t.dataset && t.dataset.p === 'year') { ed.year = +t.value; delete ed.drv; paint(); } });
  body.addEventListener('click', async e => { const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.m) { ed.method = b.dataset.m; delete ed.drv; delete ed.mult; paint(); return; }
    const a = b.dataset.a;
    if (a === 'reset') { if (!confirm('Clear your inputs for ' + n.t + ' and go back to the defaults?')) return; ed = {}; st.msg = 'Defaults restored (not saved yet).'; paint(); }
    if (a === 'refresh') { delete RR.mkt[n.fs]; st.msg = 'Refreshing FactSet…'; paint(); await loadMkt([n]); st.msg = ''; paint(); }
    if (a === 'save') { if (!RR.db) { st.msg = 'Cannot save in this view.'; paint(); return; }
      const m = model(n, ed); const doc = Object.assign({}, ed, { t: n.t, updated: new Date().toISOString(), sum: { m: m.M, y: m.Y, px: m.px, bear: m.S.bear.tp, base: m.S.base.tp, bull: m.S.bull.tp, er: m.er, ratio: fin(m.ratio) ? m.ratio : null } });
      try { await RR.db.collection('rr_edit').doc(id).set(JSON.parse(JSON.stringify(doc))); RR.edits.set(id, doc); ed = JSON.parse(JSON.stringify(doc)); st.msg = 'Saved for everyone.'; } catch (err) { st.msg = 'Save failed: ' + (err && err.message || err); }
      paint(); }
  });
}

// ---------- all names ----------
const UST = { tier: '', sort: 'er', dir: 'desc', q: '', sub: '' };
async function rrAll(host) {
  css();
  host.innerHTML = `<section class="panel"><div class="panel-h"><div><span class="eyebrow">Stocks · Risk / reward</span><h2 style="margin-top:4px">Risk / reward · Tier 1–3</h2></div><span class="muted rr-prog">Loading…</span></div><div class="rr-ub"></div></section>`;
  const ub = host.querySelector('.rr-ub'), prog = host.querySelector('.rr-prog');
  await RR.ready;
  if (!RR.uni) { ub.innerHTML = `<p class="sub">${esc(RR.err)}</p>`; return; }
  const names = RR.uni.names.filter(n => n.d && n.d.rev);
  const paint = () => {
    if (!document.body.contains(ub)) return;
    const rows = names.filter(n => (!UST.tier || String(n.tier) === UST.tier) && (!UST.sub || n.sub === UST.sub) && (!UST.q || (n.t + ' ' + n.name + ' ' + n.sub).toLowerCase().includes(UST.q))).map(n => { const ed = RR.edits.get(idOf(n.t)); let m = null; try { m = model(n, ed); } catch (e) { } return { n, m, ed }; });
    const kv = (r, k) => { const m = r.m; if (!m) return null; return { er: m.er, ratio: m.ratio === Infinity ? 99 : m.ratio, skew: m.skew === Infinity ? 99 : m.skew, bear: m.S.bear.ret, base: m.S.base.ret, bull: m.S.bull.ret, pct: m.H[m.M] ? m.H[m.M].pct : null, now: m.all[m.M].now, t: r.n.t, tier: r.n.tier }[k]; };
    rows.sort((a, b) => { const x = kv(a, UST.sort), y = kv(b, UST.sort); if (typeof x === 'string' || typeof y === 'string') return UST.dir === 'asc' ? String(x).localeCompare(String(y)) : String(y).localeCompare(String(x)); if (!fin(x) && !fin(y)) return 0; if (!fin(x)) return 1; if (!fin(y)) return -1; return UST.dir === 'asc' ? x - y : y - x; });
    const subs = [...new Set(names.map(n => n.sub).filter(Boolean))].sort();
    const th = (k, l, t) => `<th class="n" data-k="${k}" title="${esc(t || '')}" aria-sort="${UST.sort === k ? (UST.dir === 'asc' ? 'ascending' : 'descending') : 'none'}">${l}</th>`;
    ub.innerHTML = `<div class="ctl" style="position:static"><input type="search" class="rr-q" placeholder="Search" value="${esc(UST.q)}"><div class="seg">${['', '1', '2', '3'].map(t => `<button type="button" data-tier="${t}" aria-pressed="${UST.tier === t}">${t ? 'Tier ' + t : 'All'}</button>`).join('')}</div><select class="rr-sub"><option value="">All subsectors</option>${subs.map(s => `<option${s === UST.sub ? ' selected' : ''}>${esc(s)}</option>`).join('')}</select><span class="count">${rows.length} names · defaults unless a scenario was saved (✎)</span></div>
<p class="sub" style="margin:0">Each row uses the stock's primary method (★ rule on the stock's Risk / reward tab) on the fiscal year about 12 months out: bear / base / bull = FactSet broker low / mean / high for the driver × the 25th / median / 75th percentile of its 5-year NTM multiple, weighted 25 / 50 / 25. Open a name to change any input.</p>
<div class="tbl-wrap"><table class="dt sortable rr-uni"><thead><tr><th data-k="t">Company</th>${th('tier', 'Tier')}<th>Subsector</th><th>Method</th><th class="n">Price</th>${th('bear', 'Bear')}${th('base', 'Base')}${th('bull', 'Bull')}${th('er', 'Exp. return', 'Probability-weighted')}${th('ratio', 'Up / down', 'Bull upside ÷ bear downside')}${th('skew', 'Wtd up / down')}${th('now', 'Multiple now', 'On the target year')}${th('pct', '5y pctl', "Today's NTM multiple vs 5 years")}</tr></thead><tbody>
${rows.map(({ n, m, ed }) => m ? `<tr><td><a href="#stocks/${encodeURIComponent(keyOf(n.t))}/rr"><b>${esc(n.t)}</b></a> <span class="sub">${esc(n.name !== n.t ? n.name : '')}</span>${ed && ed.updated ? ' <span title="Saved scenario">✎</span>' : ''}</td><td class="n">T${n.tier}</td><td class="sub">${esc(n.sub)}</td><td>${esc(METHODS[m.M].l)} <span class="sub">FY${String(m.Y).slice(2)}</span></td><td class="n">${fPx(m.px)}</td><td class="n ${cls(m.S.bear.ret)}">${fP(m.S.bear.ret)}</td><td class="n ${cls(m.S.base.ret)}">${fP(m.S.base.ret)}</td><td class="n ${cls(m.S.bull.ret)}">${fP(m.S.bull.ret)}</td><td class="n ${cls(m.er)}"><b>${fP(m.er)}</b></td><td class="n">${fR(m.ratio)}</td><td class="n">${fR(m.skew)}</td><td class="n">${fX(m.all[m.M].now)}</td><td class="n">${m.H[m.M] ? Math.round(m.H[m.M].pct * 100) + '%' : '–'}</td></tr>` : `<tr><td><b>${esc(n.t)}</b></td><td class="n">T${n.tier}</td><td colspan="11" class="sub">could not compute</td></tr>`).join('')}
</tbody></table></div><p class="sub qr-foot">Not covered (no Visible Alpha revenue): ${esc(RR.uni.names.filter(n => !(n.d && n.d.rev)).map(n => n.t).join(', ') || 'none')}. Drivers saved ${esc(RR.uni.as_of || '')}; market data live from FactSet.</p>`;
    const qi = ub.querySelector('.rr-q'); qi.addEventListener('input', () => { UST.q = qi.value.trim().toLowerCase(); const p = qi.selectionStart; paint(); const q2 = ub.querySelector('.rr-q'); q2.focus(); q2.setSelectionRange(p, p); });
    ub.querySelectorAll('[data-tier]').forEach(b => b.addEventListener('click', () => { UST.tier = b.dataset.tier; paint(); }));
    ub.querySelector('.rr-sub').addEventListener('change', e => { UST.sub = e.target.value; paint(); });
    ub.querySelectorAll('th[data-k]').forEach(t => t.addEventListener('click', () => { const k = t.dataset.k; UST.dir = UST.sort === k && UST.dir === 'desc' ? 'asc' : 'desc'; UST.sort = k; paint(); }));
  };
  paint();
  if (!RR.mcp) { prog.textContent = 'Live FactSet data needs the page open on claude.ai.'; return; }
  let last = 0;
  await loadMkt(names, (a, b) => { prog.textContent = `Loading FactSet ${a}/${b}…`; if (Date.now() - last > 2500) { last = Date.now(); paint(); } });
  prog.textContent = 'FactSet loaded ' + new Date().toLocaleTimeString();
  paint();
}

// Tier 3 names join the Stocks list so each has a Risk / reward tab
const SEC = { Semis: /Semis|WFE|DRAM|NAND|Foundry|Wafers|Testing|Packaging|OSAT|Analog|Compute|Wireless/, Hardware: /ODMs|Optical|PCB|Networking|Connectors|MLCC|Storage|HDD|Devices|Distributors/, 'Power & DC infra': /Power|HVAC|GPU Rental|DC Infra|IPPs|Nuclear/, Software: /Software|Holding/, Internet: /Internet/, 'IT Services': /IT Services/ };
const secOf = sub => { for (const [k, re] of Object.entries(SEC)) if (re.test(sub || '')) return k; return 'Other'; };
function rrAdd(S) {
  if (!RR.uni || !S) return; S.companies = Array.isArray(S.companies) ? S.companies : [];
  const have = new Set(); S.companies.forEach(c => { have.add(U(c.t)); have.add(U(c.bbg)); });
  RR.uni.names.forEach(n => { if (have.has(U(n.t)) || have.has(U(n.bbg)) || have.has(U(n.va))) return; have.add(U(n.t));
    S.companies.push({ key: keyOf(n.t), t: n.t, bbg: n.bbg, name: n.name || n.t, tier: n.tier, sector: secOf(n.sub), sub: n.sub || '', subs: n.sub ? [n.sub] : [], coverage: '', rids: [], drivers: [], metrics: [], thesis: {}, debate: {}, extra: true }); });
}

window.__rrView = rrView; window.__rrAll = rrAll; window.__rrAdd = rrAdd; window.__rrFind = co => find(co); window.__rrDbg = { RR, model, loadMkt };
// the page renders before this file loads: repaint once the universe is in
RR.ready.then(() => { if (/^#stocks(\/|$)/.test(location.hash || '')) window.dispatchEvent(new HashChangeEvent('hashchange')); });
})();

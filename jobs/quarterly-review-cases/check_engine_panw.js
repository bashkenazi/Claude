// node check_engine_panw.js <PANW.json> <PANW.check.json>
// The saved case (Summary!D6) must match the model every forecast quarter; all three cases vs the Summary sheet's FY27 figures (memory cells: may be stale).
const fs = require('fs'), E = require('./page/panw-engine.js');
const I = JSON.parse(fs.readFileSync(process.argv[2])), C = JSON.parse(fs.readFileSync(process.argv[3]));
const name = { 1: 'up', 2: 'base', 3: 'down' }[C.switch];
const ED = ['bb_amt', 'eso', 'pf_tax', 'bb_px', 'subs_gm'];
const drv = c => Object.assign(Object.fromEntries(ED.map(k => [k, I.fixed[k]])), I.cases[c]);
const pct = (a, b) => b ? (a / b - 1) * 100 : (a - b);
let worst = 0, wk = '';
const Q = E.run(I, drv(name));
for (const k of Object.keys(C.live)) {
  C.live[k].forEach((v, i) => {
    const r = Q[i]; if (!r || v == null || r[k] == null) return;
    const e = Math.abs(r[k] - v), rel = Math.abs(v) > 1 ? e / Math.abs(v) : e;
    if (rel > worst) { worst = rel; wk = `${k} ${C.q[i]}`; }
    if (rel > 1e-6) console.log('gap', name, k, C.q[i], r[k], v);
  });
}
console.log(`saved ${name} case vs model, every quarter ${C.q[0]}-${C.q[C.q.length - 1]}: worst relative gap ${worst.toExponential(2)} (${wk})`);
// FY: reported quarters of the year + engine quarters
const fyOf = q => 'FY' + q.slice(2, 4);
for (const c of ['up', 'base', 'down']) {
  const R = E.run(I, drv(c)), by = {};
  I.hq.forEach((h, j) => { (by[fyOf(h)] = by[fyOf(h)] || []).push({ rev: I.hist.rev[j], ni: I.hist.ni[j], fcf: I.hist.fcf[j], shares: I.hist.shares[j] }); });
  R.forEach(r => { (by[fyOf(r.q)] = by[fyOf(r.q)] || []).push(r); });
  const out = [];
  C.fy_e.forEach(L => {
    const f = L.slice(0, 4), qs = by[f]; if (!qs || qs.length !== 4) return;
    const rev = qs.reduce((a, x) => a + x.rev, 0), ni = qs.reduce((a, x) => a + x.ni, 0), fcf = qs.reduce((a, x) => a + x.fcf, 0), sh = qs.reduce((a, x) => a + x.shares, 0) / 4;
    const j = C.summary_years.findIndex(y => y.slice(2, 4) === f.slice(2));
    const S = C.summary, tag = j >= 0 ? ` vs Summary: rev ${pct(rev, S.rev[c][j]).toFixed(3)}% eps ${pct(ni / sh, S.eps[c][j]).toFixed(3)}% fcf/sh ${pct(fcf / sh, S.fcfps[c][j]).toFixed(3)}%` : '';
    if (c === name) { const k = C.fy_e.indexOf(L); out.push(`${f} rev ${pct(rev, C.live_fy.rev[k]).toFixed(4)}% eps ${pct(ni / sh, C.live_fy.eps[k]).toFixed(4)}% fcf/sh ${pct(fcf / sh, C.live_fy.fcf[k] / C.live_fy.shares[k]).toFixed(4)}% vs model FY${tag}`); }
    else if (tag) out.push(f + tag);
    else out.push(`${f} rev ${rev.toFixed(0)} eps ${(ni / sh).toFixed(2)} fcf/sh ${(fcf / sh).toFixed(2)}`);
  });
  console.log(c.padEnd(5), out.join(' | '));
}

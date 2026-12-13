// node check_engine_tenb.js <TENB.json> <TENB.check.json>
// The base case (VA consensus) must reproduce VA consensus every forecast quarter; prints FY revenue, EPS and FCF for all three cases.
const fs = require('fs'), E = require('./page/tenb-engine.js');
const I = JSON.parse(fs.readFileSync(process.argv[2])), C = JSON.parse(fs.readFileSync(process.argv[3]));
const ED = ['bb_amt', 'bb_px', 'pf_tax'];
const drv = c => Object.assign(Object.fromEntries(ED.map(k => [k, I.fixed[k]])), I.cases[c]);
const pct = (a, b) => b ? (a / b - 1) * 100 : (a - b);
let worst = 0, wk = '';
const Q = E.run(I, drv('base'));
for (const k of Object.keys(C.live)) {
  C.live[k].forEach((v, i) => {
    const r = Q[i]; if (!r || v == null || r[k] == null) return;
    const rel = Math.abs(v) > 1 ? Math.abs(r[k] - v) / Math.abs(v) : Math.abs(r[k] - v);
    if (rel > worst) { worst = rel; wk = `${k} ${C.q[i]}`; }
    if (rel > 1e-6) console.log('gap base', k, C.q[i], r[k], v);
  });
}
console.log(`base case vs VA consensus (${Object.keys(C.live).join(', ')}), every quarter ${C.q[0]}-${C.q[C.q.length - 1]}: worst relative gap ${worst.toExponential(2)} (${wk})`);
const fyOf = q => 'FY' + q.slice(2, 4);
const fys = C.fy_e.map(L => L.slice(0, 4)), CF = C.cons_fy, fyAll = I.fy.map(L => L.slice(0, 4));
for (const c of ['up', 'base', 'down']) {
  const R = E.run(I, drv(c)), by = {};
  I.hq.forEach((h, j) => { (by[fyOf(h)] = by[fyOf(h)] || []).push({ rev: I.hist.rev[j], ni: I.hist.ni[j], fcf: I.hist.fcf[j], shares: I.hist.shares[j], op: I.hist.op[j] }); });
  R.forEach(r => { (by[fyOf(r.q)] = by[fyOf(r.q)] || []).push(r); });
  const out = fys.map(f => {
    const qs = by[f]; if (!qs || qs.length !== 4) return f + ' n/a';
    const s = k => qs.reduce((a, x) => a + x[k], 0), sh = s('shares') / 4, j = fyAll.indexOf(f);
    const rev = s('rev'), eps = s('ni') / sh, fcf = s('fcf'), opm = s('op') / rev;
    if (c === 'base') return `${f} rev ${pct(rev, CF.rev[j]).toFixed(4)}% eps ${pct(eps, CF.eps[j]).toFixed(4)}% fcf ${pct(fcf, CF.fcf[j]).toFixed(4)}% vs VA FY`;
    return `${f} rev ${rev.toFixed(0)} (${pct(rev, CF.rev[j]).toFixed(1)}% vs VA) opm ${(opm * 100).toFixed(1)}% eps ${eps.toFixed(2)} fcf ${fcf.toFixed(0)}`;
  });
  console.log(c.padEnd(5), out.join(' | '));
}

// node check_engine_amd.js <AMD.json> <AMD.check.json>: the saved case (Summary!W5) must match the model every quarter; all three cases vs the Summary sheet by year.
const fs = require('fs'), E = require('./page/amd-engine.js');
const I = JSON.parse(fs.readFileSync(process.argv[2])), C = JSON.parse(fs.readFileSync(process.argv[3]));
const name = { 1: 'up', 2: 'base', 3: 'down' }[C.switch];
const drv = c => Object.assign({}, I.fixed, I.cases[c]);
const pct = (a, b) => b ? (a / b - 1) * 100 : (a - b);
let worst = 0;
const Q = E.run(I, drv(name)), stub = E.run.lastStub, rows = [stub].concat(Q);
for (const k of Object.keys(C.live)) {
  C.live[k].forEach((v, i) => { const r = rows[i]; if (!r || v == null || r[k] == null) return; const e = Math.abs(r[k] - v); const rel = Math.abs(v) > 1 ? e / Math.abs(v) : e; if (rel > worst) worst = rel; if (rel > 1e-6) console.log('live', name, k, C.q[i], r[k], v); });
}
console.log(`saved ${name} case vs model, every quarter 3Q26-4Q29: worst relative gap ${worst.toExponential(2)}`);
// years: FY26 = 1Q26..2Q26 reported (model) + stub + 4Q26
const hy = (k, j) => I.hist[k][j];
for (const c of ['up', 'base', 'down']) {
  const Q2 = E.run(I, drv(c)), s = E.run.lastStub, all = { '3Q26': s }; Q2.forEach(r => { all[r.q.slice(0, 4)] = r; });
  const yr = (y, k) => { const qs = ['1Q', '2Q', '3Q', '4Q'].map(x => x + y); return qs.map(q => all[q] ? all[q][k] : hy(k, I.hq.findIndex(h => h.startsWith(q)))); };
  const out = [];
  [['26', 2], ['27', 3], ['28', 4], ['29', 5]].forEach(([y, j]) => {
    const rev = yr(y, 'rev').reduce((a, b) => a + b, 0), ni = yr(y, 'ni').reduce((a, b) => a + b, 0), fcf = yr(y, 'fcf').reduce((a, b) => a + b, 0);
    const sh = yr(y, 'shares').reduce((a, b) => a + b, 0) / 4;
    const S = C.summary;
    out.push(`FY${y} rev ${pct(rev, S.rev[c][j]).toFixed(3)}% eps ${pct(ni / sh, S.eps[c][j]).toFixed(3)}% fcf/sh ${pct(fcf / sh, S.fcfps[c][j]).toFixed(3)}%`);
  });
  console.log(c.padEnd(5), out.join(' | '));
}

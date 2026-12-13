// node check_engine.js <cases.json>  — checks page/hynix-engine.js against the model as saved (downside) and its Summary sheet (base, downside)
const E = require(__dirname + '/page/hynix-engine.js');
const f = process.argv[2], I = require(f), C = require(f.replace('.json', '.check.json'));
const pct = (a, b) => (b == null || a == null) ? 'n/a' : ((a / b - 1) * 100).toFixed(3) + '%';
const D = E.run(I, Object.assign({}, I.cases.down)); let bad = 0;
['rev', 'op', 'ni', 'eps', 'cfo', 'capex', 'fcf', 'shares', 'cash', 'equity', 'ppe', 'dep'].forEach(k => D.forEach((q, i) => { const m = C.live[k][i]; if (m && Math.abs(q[k] / m - 1) > 1e-6) { bad++; console.log('MISMATCH', k, q.q, q[k], m); } }));
console.log('downside quarterly vs model:', bad ? bad + ' mismatches' : 'all match');
for (const c of ['base', 'down']) E.years(I, E.run(I, I.cases[c])).forEach(r => { const j = C.summary_years.indexOf(r.fy + 'E'); console.log(c, r.fy, 'rev', pct(r.rev, C.summary.rev[c][j]), 'eps', pct(r.eps, C.summary.eps[c][j]), 'fcf/sh', pct(r.fcfps, C.summary.fcfps[c][j])); });
process.exit(bad ? 1 : 0);

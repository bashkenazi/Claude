/* SK Hynix case engine: a line-for-line port of Poojan's SK HYNIX model (Rev and Model sheets), quarterly 4Q26-4Q29.
   inputs = qr/cases/000660_KS.json (written by build_cases.py from the model); drv = one case's quarterly drivers.
   Returns quarterly rows and fiscal-year rows (FY26-FY29). Units: KRW bn, bits in Gb m / GB m, prices US$ per Gb/GB, per-share KRW. */
(function (root) {
'use strict';
const last = a => a[a.length - 1];
function run(I, drv) {
  const F = I.fixed, H = I.hist, n = I.q.length, Q = [];
  const h = k => last(H[k]);
  let p = { hbm_bits: h('hbm_bits'), hbm_px: h('hbm_px'), ddr_bits: h('ddr_bits'), ddr_px: h('ddr_px'), nand_bits: h('nand_bits'), nand_px: h('nand_px'),
    ddr_cpb: h('ddr_cpb'), nand_cpb: h('nand_cpb'), sga: h('sga'), other_op: h('other_op'), cash: h('cash'), equity: h('equity'), ppe: h('ppe'), intang: h('intang'),
    ar: h('ar'), inv: h('inv'), ap: h('ap'), accr: h('accr') || 0, sh: h('eop_sh'),
    pp: { land: h('pp_land'), bld: h('pp_bld'), str: h('pp_str'), mach: h('pp_mach'), veh: h('pp_veh'), oth: h('pp_oth'), cip: h('pp_cip') }, accdep: h('accdep') };
  const revHist = H.other_rev.slice();
  const debt = h('cur_debt') + h('lt_debt'), oca = h('oca'), olta = h('olta'), misc = h('misc_liab');
  for (let i = 0; i < n; i++) {
    const d = k => drv[k][i], f = k => (drv[k] || F[k])[i], fx = f('fx');
    const q = { q: I.q[i] };
    q.hbm_bits = p.hbm_bits * (1 + f('hbm_bits_g')); q.hbm_px = p.hbm_px * (1 + d('hbm_px_g'));
    q.ddr_bits = p.ddr_bits * (1 + d('ddr_bits_g')); q.ddr_px = p.ddr_px * (1 + d('ddr_px_g'));
    q.nand_bits = p.nand_bits * (1 + d('nand_bits_g')); q.nand_px = p.nand_px * (1 + d('nand_px_g'));
    q.hbm_rev = q.hbm_px * q.hbm_bits * fx / 1000; q.ddr_rev = q.ddr_bits * q.ddr_px * fx / 1000; q.dram_rev = q.hbm_rev + q.ddr_rev;
    q.dram_bits = q.hbm_bits + q.ddr_bits; q.dram_px = q.dram_rev / q.dram_bits / fx * 1000;
    q.nand_rev = q.nand_bits * q.nand_px * fx / 1000;
    q.other_rev = revHist[revHist.length - 4] * (1 + f('other_rev_yy')); revHist.push(q.other_rev);
    q.rev = q.dram_rev + q.nand_rev + q.other_rev;
    q.hbm_op = d('hbm_margin') * q.hbm_rev;
    q.ddr_cpb = p.ddr_cpb * (1 + f('ddr_cost_g')); q.ddr_cost = q.ddr_cpb * fx * q.ddr_bits / 1000;
    q.dram_op = q.dram_rev - ((q.hbm_rev - q.hbm_op) + q.ddr_cost);
    q.nand_cpb = p.nand_cpb * (1 + f('nand_cost_g')); q.nand_op = q.nand_rev - q.nand_cpb * fx / 1000 * q.nand_bits;
    q.other_op = p.other_op;
    q.op = q.dram_op + q.nand_op + q.other_op;
    q.sga = p.sga * (1 + d('sga_g')); q.gp = q.op + q.sga; q.cogs = q.rev - q.gp;
    // PP&E (the model's own schedule)
    q.capex = d('capex_pct') * q.rev;
    // the model splits capex by each asset class's share: of gross PP&E for the first forecast quarter, of accumulated depreciation after that
    const den = i === 0 ? Object.values(p.pp).reduce((a, b) => a + b, 0) : p.accdep;
    const pp = {}; for (const k in p.pp) pp[k] = p.pp[k] + (p.pp[k] / den) * q.capex;
    const L = F.life; q.dep = pp.bld / L.bld[i] + pp.str / L.str[i] + pp.mach / L.mach[i] + pp.veh / L.veh[i] + pp.oth / L.oth[i];
    q.amort = f('amort'); q.ebitda = q.op + q.dep + q.amort;
    q.int_inc = p.cash * f('cash_rate') / 4; q.net_int = -q.int_inc + f('int_exp');
    q.ebt = q.op - q.net_int; q.tax_amt = f('tax') * q.ebt; q.ni = q.ebt - q.tax_amt;
    q.cfo = d('cfo_margin') * q.rev; q.fcf = q.cfo - q.capex;
    const bb0 = f('bb_pct') * q.fcf; q.buyback = bb0 < 0 ? 0 : bb0;
    q.shares_bop = p.sh * 1000; q.sh_eop = p.sh - q.buyback / f('price'); q.shares = q.sh_eop * 1000;
    q.div = -f('dps') * q.shares;
    q.eps = q.ni / q.shares * 1000; q.fcfps = q.fcf / q.shares * 1000;
    q.cash = p.cash + q.cfo - q.capex - q.buyback + q.div;
    q.equity = p.equity + q.ni + q.div - q.buyback;
    q.ppe = p.ppe + q.capex - q.dep; q.intang = p.intang - q.amort;
    q.ar = F.dso[i] / 91.25 * q.rev; q.inv = F.inv_days[i] / 91.25 * q.cogs; q.ap = q.cogs * F.ap_days[i] / 91.25;
    const other = q.cfo - (q.ni + q.dep + q.amort + (p.ar - q.ar) + (p.inv - q.inv) + (q.ap - p.ap)); q.accr = p.accr + other;
    q.debt = debt; q.oca = oca; q.olta = olta; q.misc = misc;
    q.assets = q.cash + q.ar + q.inv + oca + q.ppe + q.intang + olta; q.liab = q.ap + q.accr + debt + misc; q.bs_check = q.assets - q.liab - q.equity;
    Q.push(q);
    p = Object.assign({}, p, { hbm_bits: q.hbm_bits, hbm_px: q.hbm_px, ddr_bits: q.ddr_bits, ddr_px: q.ddr_px, nand_bits: q.nand_bits, nand_px: q.nand_px, ddr_cpb: q.ddr_cpb, nand_cpb: q.nand_cpb,
      sga: q.sga, other_op: q.other_op, cash: q.cash, equity: q.equity, ppe: q.ppe, intang: q.intang, ar: q.ar, inv: q.inv, ap: q.ap, accr: q.accr, sh: q.sh_eop, pp, accdep: p.accdep + q.dep });
  }
  return Q;
}
// Fiscal years (Dec year-end). FY26 = 1Q26A..3Q26A from history + 4Q26 from the engine.
const FLOW = ['hbm_rev', 'ddr_rev', 'dram_rev', 'nand_rev', 'other_rev', 'rev', 'hbm_op', 'dram_op', 'nand_op', 'other_op', 'op', 'sga', 'gp', 'cogs', 'dep', 'amort', 'ebitda', 'net_int', 'ebt', 'tax_amt', 'ni', 'cfo', 'capex', 'fcf', 'buyback', 'div', 'hbm_bits', 'ddr_bits', 'dram_bits', 'nand_bits'];
const STOCK = ['cash', 'equity', 'ppe', 'intang', 'ar', 'inv', 'ap', 'accr', 'debt', 'oca', 'olta', 'misc', 'sh_eop'];
function years(I, Q) {
  const H = I.hist, hq = I.hq, all = [];
  // history quarters as rows (only the fields we have)
  hq.forEach((lab, j) => { const r = { q: lab }; for (const k in H) r[k] = H[k][j]; if (r.eop_sh != null) r.sh_eop = r.eop_sh; r.debt = (r.cur_debt || 0) + (r.lt_debt || 0); r.misc = r.misc_liab; r.dram_bits = (r.hbm_bits || 0) + (r.ddr_bits || 0); all.push(r); });
  Q.forEach(r => all.push(r));
  const out = [];
  for (const y of [2026, 2027, 2028, 2029]) {
    const yy = String(y).slice(2), qs = all.filter(r => /^[1-4]Q(\d\d)/.exec(r.q) && r.q.slice(2, 4) === yy);
    if (qs.length !== 4) continue;
    const r = { fy: 'FY' + yy };
    FLOW.forEach(k => { const v = qs.map(x => x[k]); r[k] = v.every(x => x != null) ? v.reduce((a, b) => a + b, 0) : null; });
    STOCK.forEach(k => { r[k] = last(qs)[k]; });
    r.shares = qs.reduce((a, x) => a + x.shares, 0) / 4;             // model: FY EPS on average diluted shares
    r.eps = r.ni / r.shares * 1000; r.fcfps = r.fcf / r.shares * 1000;
    r.hbm_px = r.hbm_rev / r.hbm_bits / avgFx(qs) * 1000; r.ddr_px = r.ddr_rev / r.ddr_bits / avgFx(qs) * 1000;
    r.dram_px = r.dram_rev / r.dram_bits / avgFx(qs) * 1000; r.nand_px = r.nand_rev / r.nand_bits / avgFx(qs) * 1000;
    out.push(r);
  }
  return out;
  function avgFx(qs) { return I.fx_hist_avg && I.fx_hist_avg[qs[0].q.slice(2, 4)] || I.fixed.fx[0]; }
}
const api = { run, years };
if (typeof module !== 'undefined') module.exports = api; else root.__hxEngine = api;
})(typeof window !== 'undefined' ? window : globalThis);

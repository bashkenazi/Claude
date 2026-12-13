/* Datadog case engine: a port of Poojan's DDOG model (Rev and Model sheets), quarterly from the first estimate quarter.
   inputs = qr/cases/DDOG.json (written by build_cases_ddog.py); drv = one case's quarterly drivers (case drivers plus the editable fixed ones).
   Units: US$ m; shares m; per-share US$. int_inc is positive when it is income.
   CFO margin: where the cfo_m driver is null the model's formula runs (this quarter's non-GAAP operating margin + last year's CFO-less-operating
   margin gap + the model's step, -2% / -1%); a typed value (the model's 2029 values, the downside row, or an edit) is used as is. */
(function (root) {
'use strict';
function run(I, drv) {
  const F = I.fixed, S = I.start, C = I.const, n = I.q.length, Q = [];
  const lag = {}; for (const k in I.lag) lag[k] = I.lag[k].slice();
  const L4 = k => lag[k][lag[k].length - 4];
  const cls = ['lease', 'comp', 'furn', 'sw'];
  const fin = x => x != null && x !== '' && isFinite(x);
  let p = { cust: S.cust, st_def: S.st_def, lt_def: S.lt_def, cash0: S.cash0, sec: S.sec, ar: S.ar, ap: S.ap, ppe: S.ppe, intang: S.intang,
    gross: Object.assign({}, S.gross), debt: S.debt, equity: S.equity, sh: S.sh, pf: S.pf, oth_liab: S.oth_liab };
  for (let i = 0; i < n; i++) {
    const d = k => (drv[k] || F[k])[i];
    const q = { q: I.q[i] };
    // revenue (Rev sheet): expansion (NRR x revenue a year earlier) + new accounts (net adds x revenue per new customer)
    q.nrr = d('nrr'); q.expansion = q.nrr * L4('rev');
    q.rpn_g = d('rpn_g'); q.rpn = L4('rpn') * (1 + q.rpn_g);
    q.adds_g = d('adds_g'); q.adds = L4('adds') * (1 + q.adds_g); q.cust = p.cust + q.adds;
    q.new_rev = q.adds * q.rpn / 1000; q.rev = q.expansion + q.new_rev; q.arpc = q.rev / ((p.cust + q.cust) / 2) * 1000;
    // deferred revenue and billings
    q.def_mult = d('def_mult'); q.st_def = q.def_mult * q.rev; q.lt_mult = d('lt_mult'); q.lt_def = q.lt_mult * q.rev;
    q.st_bill = q.st_def - p.st_def + q.rev; q.billings = q.st_bill + q.lt_def - p.lt_def;
    // non-GAAP P&L (Model sheet)
    q.gp = d('gm') * q.rev;
    q.rd_g = d('rd_g'); q.rd = L4('rd') * (1 + q.rd_g); q.ga_g = d('ga_g'); q.ga = L4('ga') * (1 + q.ga_g); q.sm_g = d('sm_g'); q.sm = L4('sm') * (1 + q.sm_g);
    q.opex_ng = q.rd + q.ga + q.sm; q.op = q.gp - q.opex_ng; q.op_m = q.op / q.rev;
    // GAAP: SBC by line, amortization of intangibles in COGS
    q.sbc_cogs = d('sbc_cogs'); q.sbc = q.sbc_cogs + d('sbc_rd') + d('sbc_sm') + d('sbc_ga'); q.amort = d('amort');
    q.cogs = (q.rev - q.gp) + q.sbc_cogs + q.amort; q.gp_rep = q.rev - q.cogs;
    q.op_rep = q.gp_rep - (q.opex_ng + q.sbc - q.sbc_cogs + d('sbc_oth'));
    // PP&E: capex split by class on last quarter's gross; depreciation = this quarter's gross / life
    q.capex = d('capex_pct') * q.rev;
    const G0 = cls.reduce((a, k) => a + (p.gross[k] || 0), 0), g = {}; let dep = 0;
    cls.forEach(k => { g[k] = (p.gross[k] || 0) + (G0 ? (p.gross[k] || 0) / G0 * q.capex : 0); const lf = F.life[k]; if (lf) dep += g[k] / lf; });
    q.dep = dep; q.da = q.dep + q.amort; q.ebitda = q.op + q.da;
    // interest: income on last quarter's cash + securities, expense on the notes' opening balance
    q.debt = p.debt + d('draw');
    q.int_inc = (p.cash0 + p.sec) * d('inc_rate') * 0.25; q.int_exp = d('exp_rate') * p.debt / 4; q.oth = d('oth');
    const net_int = q.int_exp - q.int_inc;
    q.ebt = q.op_rep - net_int - q.oth; q.tax_amt = q.ebt < 0 ? 0 : d('tax') * q.ebt; q.ni_rep = q.ebt - q.tax_amt;
    q.pre_ng = q.op - q.oth - net_int; q.pf_tax_r = d('pf_tax'); q.pf_tax_amt = q.pre_ng < 0 ? 0 : q.pf_tax_r * q.pre_ng; q.ni = q.pre_ng - q.pf_tax_amt;
    // cash flow
    const m = drv.cfo_m && drv.cfo_m[i];
    q.cfo_m = fin(m) ? +m : q.op_m + L4('sp') + d('cfo_adj');
    q.cfo = q.cfo_m * q.rev; q.sp = q.cfo_m - q.op_m;
    q.capsw = d('capsw_pct') * q.rev; q.fcf = q.cfo - q.capex - q.capsw;
    // shares: +awards - buybacks at the repurchase price; non-GAAP diluted moves with GAAP diluted
    q.buyback = d('bb_amt'); q.bb_px = d('bb_px'); q.sh_bb = q.bb_px ? q.buyback / q.bb_px : 0; q.eso = d('eso');
    q.sh_eop = p.sh + q.eso - q.sh_bb; q.shares = q.sh_eop - p.sh + p.pf;
    q.div = d('dps') * q.sh_eop;
    q.eps = q.ni / q.shares; q.eps_rep = q.ni_rep / q.sh_eop; q.fcfps = q.fcf / q.shares;
    q.cash0 = p.cash0 + q.cfo - q.capex - q.capsw + d('draw') - q.buyback - q.div; q.sec = S.sec; q.cash = q.cash0 + q.sec;
    // balance sheet
    q.ar = d('dso') / 91.25 * q.rev; q.ap = q.cogs * d('dpo') / 91.25;
    q.all_other = q.cfo - (q.ni_rep + q.da + q.sbc + (p.ar - q.ar) + (q.ap - p.ap) + (q.st_def - p.st_def + q.lt_def - p.lt_def));
    q.oth_liab = p.oth_liab + q.all_other;
    q.ppe = p.ppe + q.capex - q.dep; q.intang = p.intang - q.amort + q.capsw; q.gw = S.gw;
    q.equity = p.equity + q.ni_rep - q.div - q.buyback + q.sbc;
    q.cur_debt = C.cur_debt; q.lt_debt = q.debt;
    q.assets = q.cash0 + q.sec + q.ar + C.oca + q.ppe + q.gw + q.intang + C.olta;
    q.liab = q.ap + C.cur_debt + q.st_def + C.ocl + q.debt + q.lt_def + C.oltl + q.oth_liab; q.bs_check = q.assets - q.liab - q.equity;
    lag.rev.push(q.rev); lag.rpn.push(q.rpn); lag.adds.push(q.adds); lag.rd.push(q.rd); lag.ga.push(q.ga); lag.sm.push(q.sm); lag.sp.push(q.sp);
    p = { cust: q.cust, st_def: q.st_def, lt_def: q.lt_def, cash0: q.cash0, sec: q.sec, ar: q.ar, ap: q.ap, ppe: q.ppe, intang: q.intang,
      gross: g, debt: q.debt, equity: q.equity, sh: q.sh_eop, pf: q.shares, oth_liab: q.oth_liab };
    Q.push(q);
  }
  return Q;
}
const api = { run };
if (typeof module !== 'undefined') module.exports = api; else (root.__qcEngines = root.__qcEngines || {}).DDOG = api;
})(typeof window !== 'undefined' ? window : globalThis);

/* Snowflake case engine: a port of Poojan's SNOW model (Revenue and Model sheets), quarterly from the first estimate quarter.
   inputs = qr/cases/SNOW.json (written by build_cases_snow.py); drv = one case's quarterly drivers (case drivers plus the editable fixed ones).
   Units: US$ m; shares m; per-share US$. Sign: int_inc is the model's "Interest (Income)" line, negative when it is income. */
(function (root) {
'use strict';
function run(I, drv) {
  const F = I.fixed, S = I.start, C = I.const, n = I.q.length, Q = [];
  const lag = { prod: I.lag.prod.slice(), ps: I.lag.ps.slice(), ga: I.lag.ga.slice() };
  const cls = ['comp', 'furn', 'lease', 'sw', 'cip'];
  let p = { rev: S.rev, cust: S.cust, avg_new: S.avg_new, st_def: S.st_def, lt_def: S.lt_def, cash0: S.cash0, ar: S.ar, ap: S.ap, ppe: S.ppe, intang: S.intang,
    acc_dep: S.acc_dep, gross: Object.assign({}, S.gross), debt: S.debt, equity: S.equity, basic: S.basic, pf_dil: S.pf_dil, oth_liab: S.oth_liab };
  for (let i = 0; i < n; i++) {
    const d = k => (drv[k] || F[k])[i];
    const q = { q: I.q[i] };
    // revenue (Revenue sheet): retained + new-customer product revenue; PS y/y
    q.nrr = d('nrr'); q.nrr_q = q.nrr; q.retained = q.nrr * lag.prod[lag.prod.length - 4];
    q.adds = d('adds'); q.cust = p.cust + q.adds;
    q.avg_g = d('avg_g'); q.avg_new = p.avg_new * (1 + q.avg_g); q.new_rev = q.adds * q.avg_new / 1000;
    q.prod = q.retained + q.new_rev;
    q.ps_g = d('ps_g'); q.ps = lag.ps[lag.ps.length - 4] * (1 + q.ps_g);
    q.rev = q.prod + q.ps;
    // deferred revenue and billings
    q.st_def = p.st_def * (q.rev / p.rev); q.ltdef = d('ltdef'); q.lt_def = q.ltdef * q.st_def;
    q.billings = q.rev + (q.st_def - p.st_def) + (q.lt_def - p.lt_def);
    // non-GAAP P&L (Model sheet)
    q.gp = d('gm') * q.rev;
    q.sm = d('sm_pct') * q.rev; q.ga_g = d('ga_g'); q.ga = lag.ga[lag.ga.length - 4] * (1 + q.ga_g); q.rd = d('rd_pct') * q.rev;
    q.opex_ng = q.sm + q.ga + q.rd; q.op = q.gp - q.opex_ng;
    q.sbc_cogs = d('sbc_cogs'); q.sbc = q.sbc_cogs + d('sbc_sm') + d('sbc_rd') + d('sbc_ga');
    q.cogs = q.rev - q.gp + q.sbc_cogs; q.gp_rep = q.rev - q.cogs; q.op_rep = q.op - q.sbc;
    // PP&E: capex split by class on last quarter's gross; depreciation = last quarter's gross / life; amortization fixed
    q.capex = d('capex_pct') * q.rev;
    const G0 = cls.reduce((a, k) => a + (p.gross[k] || 0), 0), g = {}; let dep = 0;
    cls.forEach(k => { const lf = F.life[k]; if (lf) dep += (p.gross[k] || 0) / lf; g[k] = (p.gross[k] || 0) + (G0 ? (p.gross[k] || 0) / G0 * q.capex : 0); });
    q.dep = dep; q.amort = d('amort'); q.da = q.dep + q.amort; q.ebitda = q.op + q.da;
    q.ppe = p.ppe + q.capex - q.dep; q.intang = p.intang - q.amort; q.gw = S.gw;
    // cash flow and cash (CFO margin by case; no dependence on interest, so no circularity)
    q.cfo = d('cfo_m') * q.rev; q.buyback = d('bb_amt'); q.div = d('dps') * 0;
    q.debt = p.debt + d('debt_new') - d('debt_paid');
    q.cash0 = p.cash0 + q.cfo - q.capex + (q.debt - p.debt) + d('ipo') - q.buyback - q.div + d('fx');
    q.corp_inv = S.corp_inv; q.lt_inv = S.lt_inv; q.cash = q.cash0 + S.corp_inv + S.lt_inv;
    // interest on average balances at the last quarter's rates
    q.int_inc = d('inc_rate') * ((p.cash0 + S.corp_inv) + (q.cash0 + S.corp_inv)) / 2 / 4;
    q.int_exp = d('exp_rate') * (p.debt + q.debt) / 2 / 4; q.oth_inc = d('oth_inc');
    q.pre_ng = q.op - q.int_inc - q.int_exp - q.oth_inc; q.pf_tax_r = d('pf_tax'); q.pf_tax_amt = q.pre_ng < 0 ? 0 : q.pf_tax_r * q.pre_ng; q.ni = q.pre_ng - q.pf_tax_amt;
    q.ebt = q.op_rep - q.oth_inc - (q.int_inc + q.int_exp); q.tax_amt = q.ebt < 0 ? 0 : d('tax') * q.ebt; q.ni_rep = q.ebt - q.tax_amt;
    // shares: basic +awards - buybacks at the repurchase price; non-GAAP diluted moves with basic
    q.bb_px = d('bb_px'); q.sh_bb = q.buyback / q.bb_px; q.eso = d('eso');
    q.basic = p.basic + q.eso - q.sh_bb; q.shares = q.basic - p.basic + p.pf_dil; q.sh_eop = q.shares;
    q.eps = q.ni / q.shares; q.eps_rep = q.ni_rep / q.shares;
    q.fcf_raw = q.cfo - q.capex; q.fcf = q.fcf_raw + d('payroll'); q.fcfps = q.fcf / q.shares;
    // balance sheet
    q.ar = d('dso') / 91.25 * q.rev; q.ap = q.cogs * d('dpo') / 91.25;
    const other = q.cfo - (q.ni_rep + q.da + q.sbc + (p.ar - q.ar) + (q.ap - p.ap) + (q.lt_def - p.lt_def) + (q.st_def - p.st_def));
    q.oth_liab = p.oth_liab + other;
    q.equity = p.equity + q.ni_rep + q.sbc - q.div - q.buyback;
    q.oca = C.oca; q.olta = C.olta; q.ocl_c = C.ocl_c; q.oltl = C.oltl + (q.oth_liab - S.oth_liab);
    q.cur_debt = S.cur_debt; q.lt_debt = q.debt - S.cur_debt;
    q.assets = q.cash0 + S.corp_inv + q.ar + C.oca + q.ppe + q.intang + S.gw + C.olta + S.lt_inv;
    q.liab = q.ap + C.ocl_c + q.st_def + q.debt + q.lt_def + C.oltl + q.oth_liab; q.bs_check = q.liab + q.equity - q.assets;
    lag.prod.push(q.prod); lag.ps.push(q.ps); lag.ga.push(q.ga);
    p = { rev: q.rev, cust: q.cust, avg_new: q.avg_new, st_def: q.st_def, lt_def: q.lt_def, cash0: q.cash0, ar: q.ar, ap: q.ap, ppe: q.ppe, intang: q.intang,
      acc_dep: p.acc_dep + q.dep, gross: g, debt: q.debt, equity: q.equity, basic: q.basic, pf_dil: q.shares, oth_liab: q.oth_liab };
    Q.push(q);
  }
  return Q;
}
const api = { run };
if (typeof module !== 'undefined') module.exports = api; else (root.__qcEngines = root.__qcEngines || {}).SNOW = api;
})(typeof window !== 'undefined' ? window : globalThis);

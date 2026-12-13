/* DigitalOcean case engine: a port of Poojan's DOCN model (Model and Revenue sheets), quarterly from the first estimate quarter.
   inputs = qr/cases/DOCN.json (written by build_cases_docn.py); drv = one case's quarterly drivers (case drivers plus the editable fixed ones).
   Units: US$ m; shares m; per-share US$; customers 000s; ARPU $ a month. int_inc is income (positive); the model's "Interest (Income)" row is its negative. */
(function (root) {
'use strict';
function run(I, drv) {
  const F = I.fixed, S = I.start, C = I.const, n = I.q.length, Q = [];
  const lag = { rev: I.lag.rev.slice(), def: I.lag.def.slice(), ga: I.lag.ga.slice(), rd: I.lag.rd.slice(), arpu: I.lag.arpu.slice() };
  const cls = ['office', 'comp', 'furn', 'sw', 'lease', 'other'];
  let p = { rev: S.rev, cust: S.cust, st_def: S.st_def, lt_def: S.lt_def || 0, cash0: S.cash0, ar: S.ar, ap: S.ap, ppe: S.ppe, intang: S.intang,
    gross: Object.assign({}, S.gross), debt: S.debt, equity: S.equity, basic: S.basic, dil: S.dil, pf_dil: S.pf_dil, oth_liab: S.oth_liab };
  const y4 = a => a[a.length - 4];
  for (let i = 0; i < n; i++) {
    const d = k => (drv[k] || F[k])[i];
    const q = { q: I.q[i] };
    // revenue (Revenue sheet): y/y on the same quarter a year earlier
    q.rev_g = d('rev_g'); q.rev = y4(lag.rev) * (1 + q.rev_g);
    // deferred revenue and billings
    q.def_g = d('def_g'); q.st_def = y4(lag.def) * (1 + q.def_g); q.ltdef = d('ltdef'); q.lt_def = q.ltdef * q.st_def;
    q.billings = q.rev + (q.st_def - p.st_def) + (q.lt_def - p.lt_def);
    // customers and ARPU (side lines; they do not feed revenue)
    q.adds = d('adds'); q.cust = p.cust + q.adds; q.arpu_g = d('arpu_g'); q.arpu = y4(lag.arpu) * (1 + q.arpu_g);
    // non-GAAP P&L (Model sheet)
    q.gp = d('gm') * q.rev;
    q.sm = d('sm_pct') * q.rev; q.ga_g = d('ga_g'); q.ga = y4(lag.ga) * (1 + q.ga_g); q.rd_g = d('rd_g'); q.rd = y4(lag.rd) * (1 + q.rd_g);
    q.opex_ng = q.sm + q.ga + q.rd;
    q.sbc_cogs = d('sbc_cogs'); const sSm = d('sbc_sm'), sRd = d('sbc_rd'), sGa = d('sbc_ga');
    q.sbc = q.sbc_cogs + sSm + sRd + sGa + d('sbc_rs');
    q.cogs = q.rev - q.gp + q.sbc_cogs; q.gp_rep = q.rev - q.cogs;
    q.op = q.gp_rep - q.opex_ng;                                     // the model's non-GAAP EBIT keeps COGS SBC as a cost
    q.op_rep = q.gp_rep - (q.sm + sSm) - (q.ga + sGa) - (q.rd + sRd);
    // PP&E: capex split by class on last quarter's gross; depreciation = last quarter's gross / life; amortization = FY / 4
    q.capex = d('capex_pct') * q.rev;
    const G0 = cls.reduce((a, k) => a + (p.gross[k] || 0), 0), g = {}; let dep = 0;
    cls.forEach(k => { const lf = F.life[k]; if (lf) dep += (p.gross[k] || 0) / lf; g[k] = (p.gross[k] || 0) + (G0 ? (p.gross[k] || 0) / G0 * q.capex : 0); });
    q.dep = dep; q.amort = d('amort'); q.da = q.dep + q.amort; q.ebitda = q.op + q.da;
    q.ppe = p.ppe + q.capex - q.dep; q.intang = p.intang - q.amort; q.gw = S.gw;
    // cash flow and cash (CFO margin by case; no dependence on interest, so no circularity)
    q.cfo = d('cfo_m') * q.rev; q.buyback = d('bb_amt'); q.div = d('div');
    q.debt = p.debt + d('debt_new') - d('debt_paid');
    q.cash0 = p.cash0 + q.cfo - q.capex - d('acq') + (q.debt - p.debt) - q.buyback - q.div + d('fx');
    q.corp_inv = S.corp_inv; q.cash = q.cash0 + S.corp_inv;
    // interest on average balances at the last quarter's rates
    q.int_inc = d('inc_rate') * (p.cash0 + q.cash0) / 2 / 4;
    q.int_exp = d('exp_rate') * (p.debt + q.debt) / 2 / 4; q.oth_inc = d('oth_inc');
    q.tax_r = d('tax');
    q.pre_ng = q.op + q.int_inc - q.int_exp - q.oth_inc; q.pf_tax_amt = q.pre_ng < 0 ? 0 : q.tax_r * q.pre_ng; q.ni = q.pre_ng - q.pf_tax_amt;
    q.ebt = q.op_rep - q.oth_inc - (q.int_exp - q.int_inc); q.tax_amt = q.ebt < 0 ? 0 : q.tax_r * q.ebt; q.ni_rep = q.ebt - q.tax_amt;
    // shares: basic + awards - buybacks at the repurchase price; GAAP diluted - buybacks; non-GAAP diluted (incl. the convertible notes) + awards - buybacks
    q.bb_px = d('bb_px'); q.sh_bb = q.bb_px ? q.buyback / q.bb_px : 0; q.eso = d('eso');
    q.basic = p.basic + q.eso - q.sh_bb; q.dil = p.dil - q.sh_bb; q.shares = p.pf_dil + q.eso - q.sh_bb; q.sh_eop = q.shares;
    q.eps = q.ni / q.shares; q.eps_rep = q.ni_rep / q.dil;
    q.fcf = q.cfo - q.capex; q.fcfps = q.fcf / q.shares; q.fcfps_m = q.fcf / q.dil;   // fcfps_m: the model's FCF/share (GAAP diluted shares)
    // balance sheet
    q.ar = d('dso') / 91.25 * q.rev; q.ap = q.cogs * d('dpo') / 91.25;
    const other = q.cfo - (q.ni_rep + q.da + q.sbc + (p.ar - q.ar) + (q.ap - p.ap) + (q.lt_def - p.lt_def) + (q.st_def - p.st_def));
    q.oth_liab = p.oth_liab + other;
    q.equity = p.equity + q.ni_rep + q.sbc - q.div - q.buyback;
    q.oca = C.oca; q.olta = C.olta; q.ocl_c = C.ocl_c;
    q.cur_debt = S.cur_debt; q.lt_debt = q.debt - S.cur_debt;
    q.assets = q.cash0 + S.corp_inv + q.ar + C.oca + q.ppe + q.intang + S.gw + C.olta;
    q.liab = q.ap + C.ocl_c + q.st_def + q.debt + q.lt_def + q.oth_liab; q.bs_check = q.liab + q.equity - q.assets;
    lag.rev.push(q.rev); lag.def.push(q.st_def); lag.ga.push(q.ga); lag.rd.push(q.rd); lag.arpu.push(q.arpu);
    p = { rev: q.rev, cust: q.cust, st_def: q.st_def, lt_def: q.lt_def, cash0: q.cash0, ar: q.ar, ap: q.ap, ppe: q.ppe, intang: q.intang,
      gross: g, debt: q.debt, equity: q.equity, basic: q.basic, dil: q.dil, pf_dil: q.shares, oth_liab: q.oth_liab };
    Q.push(q);
  }
  return Q;
}
const api = { run };
if (typeof module !== 'undefined') module.exports = api; else (root.__qcEngines = root.__qcEngines || {}).DOCN = api;
})(typeof window !== 'undefined' ? window : globalThis);

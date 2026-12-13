/* Qualys case engine: a port of Poojan's QLYS model (Revenue and Model sheets), quarterly from the first estimate quarter.
   inputs = qr/cases/QLYS.json (written by build_cases_qlys.py); drv = one case's quarterly drivers (case drivers plus the editable fixed ones).
   Units: US$ m; shares m; per-share US$. Sign: int_inc is the model's "Interest (Income)" line, negative when it is income. */
(function (root) {
'use strict';
function run(I, drv) {
  const F = I.fixed, S = I.start, C = I.const, n = I.q.length, Q = [];
  const lag = { direct: I.lag.direct.slice(), partner: I.lag.partner.slice(), st_def: I.lag.st_def.slice(), ga: I.lag.ga.slice(), rd: I.lag.rd.slice() };
  const L4 = k => lag[k][lag[k].length - 4];
  const cls = ['comp', 'sw', 'furn', 'scan', 'lease'];
  let p = { rev: S.rev, st_def: S.st_def, lt_def: S.lt_def, cash0: S.cash0, ar: S.ar, inv: S.inv || 0, ap: S.ap, ppe: S.ppe, intang: S.intang, gross: Object.assign({}, S.gross),
    debt: S.debt || 0, equity: S.equity, basic: S.basic, dil: S.dil, pf_dil: S.pf_dil, oth_liab: S.oth_liab };
  for (let i = 0; i < n; i++) {
    const d = k => (drv[k] || F[k])[i];
    const q = { q: I.q[i] };
    // revenue (Revenue sheet): direct and partner, each y/y on the same quarter a year earlier
    q.direct_g = d('direct_g'); q.direct = L4('direct') * (1 + q.direct_g);
    q.partner_g = d('partner_g'); q.partner = L4('partner') * (1 + q.partner_g);
    q.rev = q.direct + q.partner;
    // deferred revenue and billings
    q.stdef_g = d('stdef_g'); q.st_def = L4('st_def') * (1 + q.stdef_g); q.ltdef = d('ltdef'); q.lt_def = q.ltdef * q.st_def;
    q.ccb = q.rev + q.st_def - p.st_def; q.billings = q.ccb + q.lt_def - p.lt_def;
    // non-GAAP P&L (Model sheet)
    q.gm = d('gm'); q.gp = q.gm * q.rev;
    q.sm = d('sm_pct') * q.rev;
    q.ga_g = d('ga_g'); q.ga = L4('ga') * (1 + q.ga_g); q.rd_g = d('rd_g'); q.rd = L4('rd') * (1 + q.rd_g);
    q.opex_ng = q.sm + q.ga + q.rd; q.op = q.gp - q.opex_ng;
    q.sbc_cogs = d('sbc_cogs'); q.sbc = q.sbc_cogs + d('sbc_sm') + d('sbc_rd') + d('sbc_ga');
    q.cogs = q.rev - q.gp + q.sbc_cogs; q.gp_rep = q.rev - q.cogs; q.op_rep = q.op - q.sbc;
    // PP&E: capex split by class on last quarter's gross; depreciation = last quarter's gross / life; amortization fixed
    q.capex = d('capex_pct') * q.rev;
    const G0 = cls.reduce((a, k) => a + (p.gross[k] || 0), 0), g = {}; let dep = 0;
    cls.forEach(k => { const lf = F.life[k][i]; if (lf) dep += (p.gross[k] || 0) / lf; g[k] = (p.gross[k] || 0) + (G0 ? (p.gross[k] || 0) / G0 * q.capex : 0); });
    q.dep = dep; q.amort = d('amort'); q.da = q.dep + q.amort; q.ebitda = q.op + q.da;
    q.ppe = p.ppe + q.capex - q.dep; q.intang = p.intang - q.amort; q.gw = S.gw;
    // cash flow and cash (CFO margin by case; no dependence on interest, so no circularity)
    q.cfo = d('cfo_m') * q.rev; q.buyback = d('bb_amt');
    q.debt = p.debt + d('debt_new') - d('debt_paid');
    q.corp_inv = S.corp_inv; q.cur_debt = 0; q.lt_debt = q.debt;
    q.int_exp = d('exp_rate') * (p.debt + q.debt) / 2 / 4; q.oth_inc = d('oth_inc');
    // shares: basic and diluted fall by the shares repurchased at the repurchase price
    q.bb_px = d('bb_px'); q.sh_bb = q.buyback / q.bb_px; q.eso = d('eso');
    q.basic = p.basic + q.eso - q.sh_bb; q.dil = p.dil - q.sh_bb; q.shares = p.pf_dil - q.sh_bb; q.sh_eop = q.shares;
    q.div = q.basic * d('dps');   // the model: basic shares x dividend per share (none)
    q.cash0 = p.cash0 + q.cfo - q.capex + d('oth_cf') + (q.debt - p.debt) - q.buyback - q.div;
    q.cash = q.cash0 + S.corp_inv;
    // interest income on average cash + short-term investments at the last quarter's yield
    q.int_inc = -(d('inc_rate') * ((p.cash0 + S.corp_inv) + (q.cash0 + S.corp_inv)) / 2 / 4);
    q.pre_ng = q.op - q.int_inc - q.int_exp - q.oth_inc; q.pf_tax_r = d('pf_tax'); q.pf_tax_amt = q.pf_tax_r * q.pre_ng; q.ni = q.pre_ng - q.pf_tax_amt;
    q.ebt = q.op_rep - q.oth_inc - (q.int_inc + q.int_exp); q.tax_amt = d('tax') * q.ebt; q.ni_rep = q.ebt - q.tax_amt;
    q.eps = q.ni / q.shares; q.eps_rep = q.ni_rep / q.dil;
    q.fcf = q.cfo - q.capex; q.fcfps = q.fcf / q.dil;
    // balance sheet
    q.ar = d('dso') / 91.25 * q.rev; q.inv = p.inv; q.ap = q.cogs * d('dpo') / 91.25;
    const other = q.cfo - (q.ni_rep + q.da + q.sbc + (p.ar - q.ar) + (p.inv - q.inv) + (q.ap - p.ap) + (q.lt_def - p.lt_def) + (q.st_def - p.st_def));
    q.oth_liab = p.oth_liab + other;
    q.equity = p.equity + q.ni_rep + q.sbc - q.div - q.buyback;
    q.assets = q.cash0 + S.corp_inv + q.ar + q.inv + C.oca + q.ppe + q.intang + S.gw + C.olta;
    q.liab = q.ap + C.ocl_c + q.st_def + q.debt + q.lt_def + q.oth_liab; q.bs_check = q.liab + q.equity - q.assets;
    lag.direct.push(q.direct); lag.partner.push(q.partner); lag.st_def.push(q.st_def); lag.ga.push(q.ga); lag.rd.push(q.rd);
    p = { rev: q.rev, st_def: q.st_def, lt_def: q.lt_def, cash0: q.cash0, ar: q.ar, inv: q.inv, ap: q.ap, ppe: q.ppe, intang: q.intang, gross: g,
      debt: q.debt, equity: q.equity, basic: q.basic, dil: q.dil, pf_dil: q.shares, oth_liab: q.oth_liab };
    Q.push(q);
  }
  return Q;
}
const api = { run };
if (typeof module !== 'undefined') module.exports = api; else (root.__qcEngines = root.__qcEngines || {}).QLYS = api;
})(typeof window !== 'undefined' ? window : globalThis);

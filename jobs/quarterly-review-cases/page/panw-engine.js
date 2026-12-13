/* Palo Alto Networks case engine: a port of Poojan's PANW model (Revenue and Model sheets), quarterly from the first estimate quarter.
   inputs = qr/cases/PANW.json (written by build_cases_panw.py); drv = one case's quarterly drivers (case drivers plus the editable fixed ones).
   Units: US$ m; shares m; per-share US$. Fiscal year ends July. oth_exp is the model's "Other (Income) exp" line (positive = expense). */
(function (root) {
'use strict';
function run(I, drv) {
  const F = I.fixed, S = I.start, C = I.const, n = I.q.length, Q = [];
  const lag = {}; Object.keys(I.lag).forEach(k => { lag[k] = I.lag[k].slice(); });
  const l4 = k => lag[k][lag[k].length - 4];
  const cls = ['off', 'comp', 'furn', 'sw'];
  let p = { st_def: S.st_def, lt_def: S.lt_def, cash0: S.cash0, ar: S.ar, ap: S.ap, ppe: S.ppe, intang: S.intang, gross: Object.assign({}, S.gross),
    debt: S.debt, equity: S.equity, sh: S.sh, oth_liab: S.oth_liab };
  for (let i = 0; i < n; i++) {
    const d = k => (drv[k] || F[k])[i];
    const q = { q: I.q[i] };
    // revenue (Revenue sheet): product, subscription and support each y/y on the same quarter a year earlier
    q.prod_g = d('prod_g'); q.prod = l4('prod') * (1 + q.prod_g);
    q.subs_g = d('subs_g'); q.subs = l4('subs') * (1 + q.subs_g);
    q.sup_g = d('sup_g'); q.sup = l4('sup') * (1 + q.sup_g);
    q.rev = q.prod + q.subs + q.sup;
    // deferred revenue and billings
    q.def_g = d('def_g'); q.st_def = l4('st_def') * (1 + q.def_g);
    q.lt_chg = l4('lt_chg'); q.lt_def = p.lt_def + q.lt_chg;
    q.st_bill = q.rev + q.st_def - p.st_def; q.billings = q.st_bill + q.lt_def - p.lt_def;
    // non-GAAP P&L (Model sheet)
    q.gp = d('gm') * q.rev;
    q.sm = d('sm_pct') * q.rev; q.ga_g = d('ga_g'); q.ga = l4('ga') * (1 + q.ga_g); q.rd_g = d('rd_g'); q.rd = l4('rd') * (1 + q.rd_g);
    q.opex_ng = q.sm + q.ga + q.rd; q.op = q.gp - q.opex_ng;
    // GAAP: segment gross profit build less COGS items; opex plus SBC, amortization and other items
    q.prod_gm = d('prod_gm'); q.sup_gm = d('sup_gm'); q.subs_gm = d('subs_gm');
    q.gp_prod = q.prod * q.prod_gm; q.gp_svc = q.subs * q.subs_gm + q.sup * q.sup_gm; q.cogs_pf = q.rev - q.gp_prod - q.gp_svc;
    q.gp_rep = q.gp_prod - d('adj_prod') + q.gp_svc - d('adj_svc');
    q.op_rep = q.gp_rep - (q.sm + d('adj_sm')) - (q.ga + d('adj_ga')) - (q.rd + d('adj_rd'));
    q.sbc = d('sbc');
    // PP&E: capex split by class on last quarter's gross; depreciation = last quarter's gross / life; amortization = FY figure / 4
    q.capex_pct = d('capex_pct'); q.capex = q.capex_pct * q.rev;
    const G0 = cls.reduce((a, k) => a + (p.gross[k] || 0), 0), g = {}; let dep = 0;
    cls.forEach(k => { const lf = F.life[k]; if (lf) dep += (p.gross[k] || 0) / lf; g[k] = (p.gross[k] || 0) + (G0 ? (p.gross[k] || 0) / G0 * q.capex : 0); });
    q.dep = dep; q.amort = d('amort'); q.da = q.dep + q.amort; q.ebitda = q.op + q.da;
    q.ppe = p.ppe + q.capex - q.dep; q.intang = p.intang - q.amort; q.gw = S.gw;
    // cash flow and cash (CFO margin by case, so no circularity through interest)
    q.cfo_m = d('cfo_m'); q.cfo = q.cfo_m * q.rev; q.buyback = d('bb_amt');
    q.debt = p.debt + d('debt_new') - d('debt_paid');
    q.sh_bb = q.buyback && d('bb_px') ? q.buyback / d('bb_px') : 0; q.bb_px = d('bb_px'); q.eso = d('eso');
    q.sh = p.sh + q.eso - q.sh_bb; q.div = q.sh * (d('dps') || 0);
    q.cash0 = p.cash0 + q.cfo - q.capex + (q.debt - p.debt) - q.buyback - q.div + d('fx');
    q.st_inv = S.st_inv; q.lt_inv = S.lt_inv; q.cash = q.cash0 + S.st_inv + S.lt_inv;
    // other (income) expense: minus the yield on average cash + ST investments; interest expense on average debt
    q.int_inc = d('inc_rate') * ((p.cash0 + S.st_inv) + (q.cash0 + S.st_inv)) / 2 / 4; q.oth_exp = -q.int_inc;
    q.int_exp = d('exp_rate') * (p.debt + q.debt) / 2 / 4;
    q.pre_ng = q.op - q.int_exp - q.oth_exp; q.pf_tax_r = d('pf_tax'); q.pf_tax_amt = q.pre_ng > 0 ? q.pf_tax_r * q.pre_ng : 0; q.ni = q.pre_ng - q.pf_tax_amt;
    q.ebt = q.op_rep - q.oth_exp - q.int_exp; q.tax_amt = q.ebt > 0 ? q.pf_tax_r * q.ebt : 0; q.ni_rep = q.ebt - q.tax_amt;
    // shares: period-end diluted; EPS on period-end shares (the model's convention)
    q.shares = q.sh; q.sh_eop = q.sh;
    q.eps = q.ni / q.shares; q.eps_rep = q.ni_rep / q.shares;
    q.fcf_raw = q.cfo - q.capex; q.fcf = q.fcf_raw; q.fcfps = q.fcf / q.shares;
    // balance sheet
    q.dso = d('dso'); q.dpo = d('dpo');
    q.ar = q.dso / 91.25 * q.billings; q.ap = q.cogs_pf * q.dpo / 91.25;
    const other = q.cfo - (q.ni_rep + q.da + q.sbc + (p.ar - q.ar) + (q.ap - p.ap) + (q.lt_def - p.lt_def) + (q.st_def - p.st_def));
    q.oth_liab = p.oth_liab + other;
    q.equity = p.equity + q.ni_rep + q.sbc - q.div - q.buyback;
    q.cur_debt = S.cur_debt; q.lt_debt = q.debt - S.cur_debt;
    q.oca = C.oca; q.olta = C.olta; q.ocl_c = C.ocl_c; q.oltl = C.oltl + q.oth_liab;
    q.assets = q.cash0 + S.st_inv + q.ar + C.oca + q.ppe + q.intang + S.gw + S.lt_inv + C.olta;
    q.liab = q.ap + C.ocl_c + q.st_def + q.debt + q.lt_def + C.oltl + q.oth_liab; q.bs_check = q.liab + q.equity - q.assets;
    ['prod', 'subs', 'sup', 'st_def', 'lt_chg', 'ga', 'rd'].forEach(k => lag[k].push(q[k]));
    p = { st_def: q.st_def, lt_def: q.lt_def, cash0: q.cash0, ar: q.ar, ap: q.ap, ppe: q.ppe, intang: q.intang, gross: g, debt: q.debt, equity: q.equity, sh: q.sh, oth_liab: q.oth_liab };
    Q.push(q);
  }
  return Q;
}
const api = { run };
if (typeof module !== 'undefined') module.exports = api; else (root.__qcEngines = root.__qcEngines || {}).PANW = api;
})(typeof window !== 'undefined' ? window : globalThis);

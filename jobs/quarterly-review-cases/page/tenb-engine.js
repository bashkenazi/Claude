/* Tenable case engine: a simple driver model built on Visible Alpha consensus (there is no SRS model for TENB), quarterly from 4Q26.
   inputs = qr/cases/TENB.json (written by build_cases_tenb.py); drv = one case's quarterly drivers (case drivers plus the editable fixed ones).
   Units: US$ m; shares m; per-share US$. The base drivers are solved from VA consensus, so the base reproduces it every quarter. */
(function (root) {
'use strict';
function run(I, drv) {
  const F = I.fixed, S = I.start, n = I.q.length, Q = [];
  const lag = I.lag.rev.slice();
  let p = { shares: S.shares, cash: S.cash, debt: S.debt, equity: S.equity };
  for (let i = 0; i < n; i++) {
    const d = k => (drv[k] || F[k])[i];
    const q = { q: I.q[i] };
    // revenue: y/y on the same quarter a year earlier
    q.rev_g = d('rev_g'); q.rev = lag[lag.length - 4] * (1 + q.rev_g);
    // non-GAAP P&L
    q.gm = d('gm'); q.gp = q.gm * q.rev;
    q.sm = d('sm_pct') * q.rev; q.rd = d('rd_pct') * q.rev; q.ga = d('ga_pct') * q.rev;
    q.opex_ng = q.sm + q.rd + q.ga; q.op = q.gp - q.opex_ng;
    q.sbc = d('sbc'); q.op_rep = q.op - q.sbc;
    q.nonop = d('nonop'); q.pre_ng = q.op + q.nonop; q.pf_tax_r = d('pf_tax'); q.pf_tax_amt = q.pf_tax_r * q.pre_ng; q.ni = q.pre_ng - q.pf_tax_amt;
    // shares: prior + issuance - buybacks at the buyback price
    q.buyback = d('bb_amt'); q.bb_px = d('bb_px'); q.sh_bb = q.buyback / q.bb_px; q.eso = d('eso');
    q.shares = p.shares + q.eso - q.sh_bb; q.sh_eop = q.shares;
    q.eps = q.ni / q.shares;
    // cash flow
    q.cfo = d('cfo_m') * q.rev; q.capex = d('capex_pct') * q.rev; q.fcf = q.cfo - q.capex; q.fcfps = q.fcf / q.shares;
    // cash and debt (debt held flat; option proceeds and other flows ignored)
    q.debt = p.debt; q.cur_debt = 0; q.lt_debt = q.debt; q.cash = p.cash + q.fcf - q.buyback;
    q.equity = p.equity;   // book value is not modelled (P/B is off for TENB)
    lag.push(q.rev);
    p = { shares: q.shares, cash: q.cash, debt: q.debt, equity: q.equity };
    Q.push(q);
  }
  return Q;
}
const api = { run };
if (typeof module !== 'undefined') module.exports = api; else (root.__qcEngines = root.__qcEngines || {}).TENB = api;
})(typeof window !== 'undefined' ? window : globalThis);

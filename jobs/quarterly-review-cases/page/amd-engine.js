/* AMD case engine: a port of Poojan's AMD model (Rev and Model sheets), quarterly 4Q26-4Q29.
   inputs = qr/cases/AMD.json (written by build_cases_amd.py); drv = one case's quarterly drivers (plus drv._stub for 3Q26).
   The model has 3Q26 revenue and gross profit as reported but opex, cash flow and balance sheet still estimated, so the engine first
   re-runs 3Q26 the way the model does (the "stub") and rolls 4Q26 on from there. run() returns 4Q26..4Q29 only.
   Units: US$ m; shares m; per-share US$. */
(function (root) {
'use strict';
function run(I, drv) {
  const F = I.fixed, S = I.start, C = I.const, n = I.q.length, Q = [];
  const lag = { sga: I.lag.sga.slice(), rd: I.lag.rd.slice(), dso: I.lag.dso.slice(), dio: I.lag.dio.slice(), dpo: I.lag.dpo.slice() };
  let p = { gpu: S.gpu, srv: S.srv, client: S.client, gaming: S.gaming, emb: S.emb, cash: S.cash, ar: S.ar, inv: S.inv, ap: S.ap, ocl: S.ocl, ppe: S.ppe, equity: S.equity, sh: S.shares };
  const ds = drv._stub || {}, fs = F._stub || {};
  for (let i = -1; i < n; i++) {
    const stub = i < 0;
    const d = k => stub ? ds[k] : drv[k][i];
    const f = k => stub ? (k in ds ? ds[k] : fs[k]) : (drv[k] || F[k])[i];
    const q = { q: stub ? I.stub_q : I.q[i], stub };
    // revenue (Rev sheet): five lines grown q/q; in the stub the segment totals are reported and only the GPU / server split is estimated
    q.gpu = p.gpu * (1 + d('gpu_g'));
    if (stub) { q.dc = I.stub.dc; q.srv = q.dc - q.gpu; q.client = I.stub.client; q.gaming = I.stub.gaming; q.emb = I.stub.emb; }
    else { q.srv = p.srv * (1 + d('srv_g')); q.dc = q.gpu + q.srv; q.client = p.client * (1 + d('client_g')); q.gaming = p.gaming * (1 + d('gaming_g')); q.emb = p.emb * (1 + d('emb_g')); }
    q.rev = q.dc + q.client + q.gaming + q.emb;
    // gross margin by division (Rev 215-246) and the case's adjustment (Model 465-468)
    q.gpu_gm = f('gpu_gm'); q.cpu_gm = f('cpu_gm'); q.client_gm = f('client_gm'); q.gaming_gm = f('gaming_gm'); q.emb_gm = f('emb_gm');
    q.gp_mix = q.gpu_gm * q.gpu + q.cpu_gm * q.srv + q.client_gm * q.client + q.gaming_gm * q.gaming + q.emb_gm * q.emb;
    q.gm_mix = q.gp_mix / q.rev; q.gm_adj = stub ? null : d('gm_adj');
    q.gp = stub ? I.stub.gp : (q.gm_mix + q.gm_adj) * q.rev;                                  // PF (non-GAAP) gross profit
    q.sbc_cogs = f('sbc_cogs'); q.gp_rep = q.gp - q.sbc_cogs - f('acq') - f('amort_cogs'); q.cogs = q.rev - q.gp_rep;
    // opex: SG&A and R&D grow y/y on the same quarter a year earlier
    q.sga = lag.sga[lag.sga.length - 4] * (1 + d('sga_g')); q.rd = lag.rd[lag.rd.length - 4] * (1 + d('rd_g'));
    q.sbc = f('sbc_pct') * (q.sga + q.rd);
    q.opex = q.sga + q.rd + f('amort_opex');
    q.opex_ng = q.opex - (q.sbc - q.sbc_cogs) - f('legal') - f('amort_adj');
    q.op = q.gp - q.opex_ng; q.op_rep = q.gp_rep - q.opex;
    q.da = p.ppe * f('da_rate') / 4; q.ebitda = q.op + q.da;
    // interest: income on opening cash; the model's adj. net income subtracts it (Model 243), kept as the model has it
    q.int_inc = p.cash * f('cash_rate') * 0.25; q.int_exp = f('int_exp');
    q.ebt = q.op_rep + q.int_inc - q.int_exp; q.tax_amt = f('tax') * q.ebt; q.ni_rep = q.ebt - q.tax_amt;
    q.pf_tax_amt = (q.op - q.int_inc - q.int_exp) * f('pf_tax'); q.ni = q.op - q.int_inc - q.int_exp - q.pf_tax_amt;
    // cash flow: CFO margin = adj. op. margin less the gap; capex % of revenue
    q.cfo_gap = d('cfo_gap'); q.cfo = (q.op / q.rev - q.cfo_gap) * q.rev;
    q.capex = d('capex_pct') * q.rev; q.fcf = q.cfo - q.capex;
    const bb0 = f('bb_pct') * q.fcf; q.buyback = bb0 < 0 ? 0 : bb0; q.bb_px = f('price');
    q.sh_bb = q.buyback / q.bb_px; q.shares_bop = p.sh; q.shares = p.sh + f('dil') - q.sh_bb; q.sh_eop = q.shares;
    q.div = -f('dps') * q.shares;
    q.eps = q.ni / q.shares; q.fcfps = q.fcf / q.shares;
    // balance sheet
    q.cash = p.cash + q.cfo - q.capex - q.buyback + q.div;
    const dso = lag.dso[lag.dso.length - 4], dio = lag.dio[lag.dio.length - 4], dpo = lag.dpo[lag.dpo.length - 4];
    q.ar = dso / 91.25 * q.rev; q.inv = dio * q.cogs / 91.25; q.ap = dpo * q.cogs / 91.25;
    const other = q.cfo - (q.ni_rep + q.da + q.sbc + (p.ar - q.ar) + (p.inv - q.inv) + (q.ap - p.ap)); q.ocl = p.ocl + other;
    q.ppe = p.ppe + q.capex - q.da; q.equity = p.equity + q.ni_rep + q.div - q.buyback + q.sbc;
    q.intang = C.intang; q.gw = C.gw; q.oca = C.oca; q.olta = C.olta; q.cur_debt = C.cur_debt; q.lt_debt = C.lt_debt; q.ocl_c = C.ocl_c; q.oltl = C.oltl;
    q.assets = q.cash + q.ar + q.inv + C.oca + q.ppe + C.intang + C.gw + C.olta;
    q.liab = C.cur_debt + q.ap + C.ocl_c + q.ocl + C.lt_debt + C.oltl; q.bs_check = q.assets - q.liab - q.equity;
    lag.sga.push(q.sga); lag.rd.push(q.rd); lag.dso.push(dso); lag.dio.push(dio); lag.dpo.push(dpo);
    p = { gpu: q.gpu, srv: q.srv, client: q.client, gaming: q.gaming, emb: q.emb, cash: q.cash, ar: q.ar, inv: q.inv, ap: q.ap, ocl: q.ocl, ppe: q.ppe, equity: q.equity, sh: q.shares };
    if (stub) run.lastStub = q; else Q.push(q);
  }
  return Q;
}
const api = { run };
if (typeof module !== 'undefined') module.exports = api; else (root.__qcEngines = root.__qcEngines || {}).AMD = api;
})(typeof window !== 'undefined' ? window : globalThis);

/* ai-agent-compute v1 (Bobby, 2026-12-21): AI › Agent compute. How much CPU, DRAM, GPU/XPU, HBM and context storage an AI agent
   uses, anchored on Meta Muse (each user gets a CPU-only Linux VM; inference runs on GPUs elsewhere), and what that means for
   power (GW), capex ($bn, vs Meta capex) and memory (PB, vs HBM bit demand) in the bottoms-up views.
   Data: page db collection "ai", doc "agent_compute" (assumptions, datapoints, sources); falls back to ai/agent-compute.json.
   Live inputs from Rebecca's AI Industry Model (db ai/srs_model): all-in AI capex $bn/GW (k_cpg), shell $bn/GW (k_dc ÷ k_gw),
   Meta capex (hyp_meta_capex), HBM bit demand (mem_hbm_demand). Bobby's scenario is kept in db ai/agent_compute_inputs (+ localStorage).
   Shown: full view in #v-aiagent (AI mode 'agents'); compact assumption panels injected after Rebecca's model (#ai-rcmodel, capex + power),
   after Memory prices (#ai-mem) and at the end of DC capacity (#v-aidccap).
   Ratings (rg.js): takeaway (.dp), callouts (li), assumption and datapoint tables (Datapoint / Source / Date headers) and the
   compact panels' assumption tables (Source / Date). Model tiles and the sensitivity grid are model output, not datapoints. */
(function () {
  if (window.__agentCx) return;
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const ls = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } };
  const KEYS = ['dau', 'hrs', 'peak', 'head', 'cores', 'cpuCores', 'cpuPrice', 'wCore', 'gb', 'dramPrice', 'ctxTok', 'kvKB', 'ctxDram', 'dauPerGpu', 'kwGpu', 'hbmGb', 'events', 'wh'];
  const DAU = { today: 2.5, m100: 100, b1: 1000 };
  const DAUL = { today: 'Muse today (~2.5M DAU)', m100: '100M DAU', b1: '1B DAU (Meta’s goal)' };
  const INTL = { bear: 'Bear', base: 'Base', bull: 'Bull' };
  const WLL = { cu: 'Computer use (Muse)', tool: 'Code / tool sandboxes (DSec)' };
  const X = window.__agentCx = { d: null, rm: null, inp: null, p: { dau: 'm100', int: 'base', wl: 'cu', custom: false }, year: 2027,
    f: { res: new Set(), dir: new Set(), q: '', s: 'date', sd: -1 }, a: { grp: new Set(), q: '', s: '', sd: 1 },
    cu: { steps: 50, ctx: 30000, shot: 1036, keep: 3, out: 300 }, db: null, host: null, started: false };

  // ---------- formatting ----------
  const n0 = v => v == null || !isFinite(v) ? '–' : Math.round(v).toLocaleString('en-US');
  const big = v => { if (v == null || !isFinite(v)) return '–'; const a = Math.abs(v); return a >= 1e9 ? (v / 1e9).toFixed(a >= 1e10 ? 0 : 1) + 'B' : a >= 1e6 ? (v / 1e6).toFixed(a >= 1e7 ? 0 : 1) + 'M' : a >= 1e3 ? (v / 1e3).toFixed(a >= 1e4 ? 0 : 1) + 'K' : v.toFixed(a >= 10 ? 0 : 2); };
  const bn = v => v == null || !isFinite(v) ? '–' : '$' + (v >= 100 ? Math.round(v).toLocaleString('en-US') : v >= 10 ? v.toFixed(0) : v.toFixed(1)) + 'bn';
  const gw = v => v == null || !isFinite(v) ? '–' : (v >= 10 ? v.toFixed(0) : v >= 1 ? v.toFixed(1) : v.toFixed(2)) + ' GW';
  const pb = v => v == null || !isFinite(v) ? '–' : v >= 1000 ? (v / 1000).toFixed(v >= 1e4 ? 0 : 1) + ' EB' : (v >= 10 ? v.toFixed(0) : v.toFixed(1)) + ' PB';
  const pc = v => v == null || !isFinite(v) ? '–' : (v * 100 >= 10 ? (v * 100).toFixed(0) : (v * 100).toFixed(1)) + '%';
  const iv = v => v == null ? '–' : Math.abs(v) >= 1000 ? (+v).toLocaleString('en-US') : String(v);
  const dot = r => `<span class="agx-dot r${r < 0 ? 'm' + (-r) : r}" aria-label="${['very negative', 'negative', 'neutral', 'positive', 'very positive'][(r || 0) + 2]}"></span>`;
  const rw = r => ['Very Negative', 'Negative', 'Neutral', 'Positive', 'Very Positive'][(r || 0) + 2];
  const lnk = (t, u) => u ? `<a class="ext" href="${esc(u)}" target="_blank" rel="noopener">${esc(t)}</a>` : esc(t) + ' <span class="sub">(no link)</span>';

  // ---------- data ----------
  const A = () => (X.d && X.d.assumptions) || [];
  const aOf = id => A().find(a => a.id === id) || {};
  function rv(id) {
    const fb = (X.d && X.d.rebecca_fallback) || {};
    const m = X.rm, years = (m && m.years) || fb.years || [];
    let row = null;
    if (m && m.sections) for (const s of m.sections) { const r = (s.rows || []).find(r => r.id === id); if (r) { row = r.v; break; } }
    if (!row) row = fb[id];
    const i = years.indexOf(X.year);
    return row && i >= 0 && row[i] != null ? +row[i] : null;
  }
  const rmAsOf = () => (X.rm && X.rm.as_of) || ((X.d && X.d.rebecca_fallback) || {}).as_of || '';
  const rmLive = () => !!(X.rm && X.rm.sections);
  function presetInp(p) {
    const o = {}; A().forEach(a => { if (KEYS.includes(a.id)) o[a.id] = a[p.int] != null ? a[p.int] : a.base; });
    o.dau = DAU[p.dau] || o.dau;
    if (p.wl === 'tool') { o.cores = 0.08; o.gb = 0.66; }
    return o;
  }
  function calc(inp) {
    const i = inp || X.inp || {}, r = {};
    const users = i.dau * 1e6;
    r.L = users * i.hrs / 24 * i.peak * (1 + i.head / 100);
    r.liveShare = r.L / users;
    r.cores = r.L * i.cores; r.cpus = r.cores / i.cpuCores; r.cpuCap = r.cpus * i.cpuPrice / 1e9;
    r.dramPB = r.L * i.gb / 1e6; r.dramCap = r.L * i.gb * i.dramPrice / 1e9;
    r.ctxGB = i.ctxTok * i.kvKB * 1000 / 1e9; r.ctxPB = r.L * r.ctxGB / 1e6;
    r.ctxDramPB = r.ctxPB * i.ctxDram / 100; r.ctxNandPB = r.ctxPB - r.ctxDramPB; r.ctxCap = r.ctxDramPB * 1e6 * i.dramPrice / 1e9;
    r.cpuGW = r.cores * i.wCore / 1e9;
    r.gpus = users / i.dauPerGpu; r.gpuGW = r.gpus * i.kwGpu / 1e6; r.hbmPB = r.gpus * i.hbmGb / 1e6;
    r.fdGW = users * i.events * i.wh / 24 / 1e9;
    r.cpg = rv('k_cpg'); const kdc = rv('k_dc'), kgw = rv('k_gw'); r.shell = kdc && kgw ? kdc / kgw : null;
    r.gpuCap = r.cpg != null ? r.gpuGW * r.cpg : null;
    r.shellCap = r.shell != null ? r.cpuGW * r.shell : 0;
    r.cpuLayerCap = r.cpuCap + r.dramCap + r.ctxCap + r.shellCap;
    r.tot = r.gpuCap != null ? r.gpuCap + r.cpuLayerCap : null;
    r.meta = rv('hyp_meta_capex'); r.pctMeta = r.tot != null && r.meta ? r.tot / r.meta : null;
    const hd = rv('mem_hbm_demand'); r.hbmDem = hd != null ? hd * 0.125 : null; r.pctHbm = r.hbmDem ? r.hbmPB / r.hbmDem : null;
    r.ratio = r.gpus ? r.cpus / r.gpus : null; r.cpuShareCap = r.tot ? r.cpuLayerCap / r.tot : null;
    r.cpuSharePw = (r.cpuGW + r.gpuGW) ? r.cpuGW / (r.cpuGW + r.gpuGW) : null;
    r.memDramPB = r.dramPB + r.ctxDramPB;
    return r;
  }
  const scen = () => X.p.custom ? 'Custom inputs' : `${DAUL[X.p.dau]} · ${INTL[X.p.int]} · ${WLL[X.p.wl]}`;

  // ---------- persistence ----------
  function save() {
    const v = { inp: X.inp, p: X.p, year: X.year, at: new Date().toISOString() };
    ls('td-agx-v1', JSON.stringify(v));
    if (X.db) { try { X.db.collection('ai').doc('agent_compute_inputs').set(v); } catch (e) {} }
  }
  function restore(v) {
    if (!v || !v.inp) return false;
    const o = presetInp(v.p || X.p); KEYS.forEach(k => { if (v.inp[k] != null && isFinite(+v.inp[k])) o[k] = +v.inp[k]; });
    X.inp = o; if (v.p) X.p = Object.assign({}, X.p, v.p); if (v.year) X.year = +v.year; X.savedAt = v.at || ''; return true;
  }

  // ---------- CSS ----------
  function css() {
    if (document.getElementById('agx-css')) return; const s = document.createElement('style'); s.id = 'agx-css';
    s.textContent = `.agx .tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(165px,1fr));gap:10px;margin:8px 0}
.agx .tile{border:1px solid var(--rule,#e5e7eb);border-radius:8px;padding:8px 10px;background:var(--surface,#fff)}.agx .tile .v{font-size:21px;font-weight:700;color:var(--ink,#111)}.agx .tile .l{font-size:12px;color:var(--muted,#6b7280)}.agx .tile .s{font-size:11px;color:var(--muted,#6b7280);margin-top:2px}
.agx .tg{font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.04em;color:var(--muted,#6b7280);margin:12px 0 0}
.agx table{width:100%;border-collapse:collapse;font-size:13px}.agx th,.agx td{padding:5px 7px;border-bottom:1px solid var(--rule,#e5e7eb);text-align:left;vertical-align:top}
.agx th{position:sticky;top:calc(var(--mast-h,53px) + 44px);background:var(--surface,#fff);z-index:1;cursor:pointer;white-space:nowrap;font-size:12px}.agx td.num,.agx th.num{text-align:right;white-space:nowrap}
.agx td:first-child,.agx th:first-child{position:sticky;left:0;background:var(--surface,#fff)}.agx th:first-child{z-index:2}
.agx .bar{position:sticky;top:var(--mast-h,53px);z-index:3;background:var(--surface,#fff);display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:6px 0;border-bottom:1px solid var(--rule,#e5e7eb)}
.agx .chip{border:1px solid var(--rule,#e5e7eb);border-radius:999px;padding:2px 9px;font-size:12px;background:transparent;color:var(--ink,#111);cursor:pointer;font-family:inherit}.agx .chip[aria-pressed=true]{background:var(--accent,#2563eb);color:#fff;border-color:var(--accent,#2563eb)}
.agx input[type=search]{font:inherit;font-size:13px;padding:3px 8px;border:1px solid var(--rule-2,#c5cad4);border-radius:6px;background:var(--surface,#fff);color:var(--ink,#111);min-width:180px}
.agx .cnt{font-size:12px;color:var(--muted,#6b7280);margin-left:auto}
.agx .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:6px 14px;margin-top:8px}
.agx .grid label{display:flex;justify-content:space-between;gap:8px;align-items:center;font-size:12.5px;padding:3px 0;border-bottom:1px dashed var(--rule,#e5e7eb)}
.agx .grid input{width:96px;font:inherit;font-size:13px;padding:2px 6px;border:1px solid var(--rule-2,#c5cad4);border-radius:5px;background:var(--surface,#fff);color:var(--ink,#111);text-align:right}
.agx .grid input.chg{border-color:#d39a00;background:rgba(211,154,0,.08)}
.agx .seg{display:inline-flex;flex-wrap:wrap;gap:0;border:1px solid var(--rule,#e5e7eb);border-radius:7px;overflow:hidden;margin:2px 8px 2px 0}.agx .seg button{border:0;background:transparent;padding:4px 10px;font-size:12.5px;cursor:pointer;color:var(--ink,#111);font-family:inherit}.agx .seg button+button{border-left:1px solid var(--rule,#e5e7eb)}.agx .seg button[aria-pressed=true]{background:var(--accent,#2563eb);color:#fff}
.agx-dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:5px;vertical-align:middle;flex:none}.agx-dot.r2{background:#15803d;box-shadow:11px 0 0 #15803d;margin-right:16px}.agx-dot.r1{background:#22c55e}.agx-dot.r0{border:1.5px solid #9ca3af;box-sizing:border-box}.agx-dot.rm1{background:#ef4444}.agx-dot.rm2{background:#b91c1c;box-shadow:11px 0 0 #b91c1c;margin-right:16px}
.agx .agx-tk{padding:10px 12px;border-radius:8px;background:var(--surface-2,#f3f4f6);border-left:4px solid #15803d;margin:8px 0}
.agx ul.agx-co{margin:6px 0 0;padding-left:0}.agx ul.agx-co li{list-style:none;margin:4px 0}
.agx .inf{background:#fef3c7;color:#92400e;border-radius:4px;padding:0 5px;font-size:11px;font-weight:700;margin-right:4px}
.agx .st{font-size:10.5px;border-radius:4px;padding:0 4px;border:1px solid var(--rule,#e5e7eb);color:var(--muted,#6b7280);white-space:nowrap}
.agx .sens th{position:static}.agx .sens td.num{font-variant-numeric:tabular-nums}.agx .sens td.on{outline:2px solid var(--accent,#2563eb);outline-offset:-2px}
.agx .c-pos{color:var(--pos,#16a34a);font-weight:600}.agx .c-neg{color:var(--neg,#dc2626);font-weight:600}
.agx .mini-h{display:flex;flex-wrap:wrap;gap:8px;align-items:baseline;justify-content:space-between}.agx .go{font-size:12.5px}
.agx .wrap{overflow-x:auto}.agx details>summary{cursor:pointer;font-weight:600;margin-top:8px}`;
    document.head.appendChild(s);
  }

  // ---------- pieces ----------
  function tilesHtml(r, kind) {
    const t = (l, v, s) => `<div class="tile"><div class="l">${l}</div><div class="v">${v}</div>${s ? `<div class="s">${s}</div>` : ''}</div>`;
    const y = X.year, src = `Rebecca's model ${rmLive() ? '(live' : '(snapshot'}, as of ${esc(rmAsOf())})`;
    const cap = `<div class="tg">Capex · ${y} $ · ${esc(src)}</div><div class="tiles">` +
      t('Agent layer capex, total', bn(r.tot), `GPU layer ${bn(r.gpuCap)} + CPU layer ${bn(r.cpuLayerCap)}`) +
      t(`% of Meta ${y} capex`, pc(r.pctMeta), `Meta ${y} capex ${bn(r.meta)} (Rebecca)`) +
      t('GPU layer capex', bn(r.gpuCap), `${gw(r.gpuGW)} × ${r.cpg != null ? '$' + r.cpg + 'bn/GW all-in' : '–'}`) +
      t('CPU layer capex', bn(r.cpuLayerCap), `CPUs ${bn(r.cpuCap)} · DRAM ${bn(r.dramCap + r.ctxCap)} · shell ${bn(r.shellCap)}`) +
      t('CPU layer share of capex', pc(r.cpuShareCap), 'CPU + DRAM + shell ÷ total') + `</div>`;
    const pw = `<div class="tg">Power · GW of critical IT load</div><div class="tiles">` +
      t('GPU layer', gw(r.gpuGW), `${big(r.gpus)} GPUs × ${X.inp.kwGpu} kW`) +
      t('CPU / sandbox layer', gw(r.cpuGW), `${big(r.cores)} cores × ${X.inp.wCore} W`) +
      t('FD energy cross-check (GPU)', gw(r.fdGW), `${X.inp.events} events × ${X.inp.wh} Wh per DAU per day`) +
      t('CPU share of power', pc(r.cpuSharePw), 'CPU layer ÷ (CPU + GPU layer)') + `</div>`;
    const mem = `<div class="tg">Memory · PB (1 PB = 1M GB)</div><div class="tiles">` +
      t('Sandbox DRAM', pb(r.dramPB), `${big(r.L)} live agents × ${X.inp.gb} GB · ${bn(r.dramCap)}`) +
      t('Warm context (KV), total', pb(r.ctxPB), `${(r.ctxGB).toFixed(1)} GB per live agent (${big(X.inp.ctxTok)} tokens × ${X.inp.kvKB} KB)`) +
      t('Context held in DRAM', pb(r.ctxDramPB), `${X.inp.ctxDram}% of warm context · ${bn(r.ctxCap)}`) +
      t('Context on NAND (SSD)', pb(r.ctxNandPB), 'rest of warm context') +
      t('HBM on the GPU layer', pb(r.hbmPB), `${pc(r.pctHbm)} of ${y} HBM bit demand (${pb(r.hbmDem)}, Rebecca)`) + `</div>`;
    const un = `<div class="tg">Units</div><div class="tiles">` +
      t('Live agents at peak', big(r.L), `${pc(r.liveShare)} of DAU`) +
      t('Server CPUs', big(r.cpus), `${X.inp.cpuCores}-core equivalents`) +
      t('GPUs', big(r.gpus), `${n0(X.inp.dauPerGpu)} DAU per GPU`) +
      t('CPU : GPU (sockets)', r.ratio == null ? '–' : (r.ratio >= 1 ? r.ratio.toFixed(1) + ' : 1' : '1 : ' + (1 / r.ratio).toFixed(1)), 'agent layer only') + `</div>`;
    if (kind === 'capex') return cap + pw;
    if (kind === 'power') return pw + un;
    if (kind === 'memory') return mem;
    return cap + pw + mem + un;
  }
  function sensHtml() {
    const ds = [2.5, 10, 100, 500, 1000], ints = ['bear', 'base', 'bull'];
    const cell = (d, it) => { const inp = presetInp({ dau: 'm100', int: it, wl: X.p.wl }); inp.dau = d; const r = calc(inp);
      const on = !X.p.custom && X.p.int === it && DAU[X.p.dau] === d; return `<td class="num${on ? ' on' : ''}">${bn(r.tot)} <span class="sub">${pc(r.pctMeta)}</span><br><span class="sub">${gw(r.gpuGW + r.cpuGW)} · ${pb(r.dramPB + r.ctxDramPB)} DRAM</span></td>`; };
    return `<div class="wrap"><table class="sens"><thead><tr><th>DAU</th>${ints.map(i => `<th class="num">${INTL[i]}</th>`).join('')}</tr></thead><tbody>` +
      ds.map(d => `<tr><td>${d >= 1000 ? (d / 1000) + 'B' : d + 'M'} DAU</td>${ints.map(i => cell(d, i)).join('')}</tr>`).join('') +
      `</tbody></table></div><p class="sub">Each cell: agent-layer capex in ${X.year} $ (GPU + CPU layers) and % of Meta’s ${X.year} capex in Rebecca’s model; then GW (CPU + GPU layers) and DRAM (sandbox + context). Workload: ${esc(WLL[X.p.wl])}. Outlined cell = current preset.</p>`;
  }
  function inputsHtml() {
    const base = presetInp(X.p), grp = {};
    A().filter(a => KEYS.includes(a.id)).forEach(a => { (grp[a.grp] = grp[a.grp] || []).push(a); });
    const nChg = KEYS.filter(k => X.inp[k] !== base[k]).length;
    return `<details${nChg ? ' open' : ''}><summary>Edit inputs${nChg ? ` · ${nChg} changed from the ${esc(INTL[X.p.int])} preset` : ''}</summary>` +
      Object.entries(grp).map(([g, xs]) => `<div class="tg">${esc(g)}</div><div class="grid">${xs.map(a => `<label title="${esc(a.dp)} — ${esc(a.src)}, ${esc(a.date)}"><span>${esc(a.l)} <span class="sub">(${esc(a.u)})</span></span><input type="number" step="any" data-agxk="${a.id}" value="${X.inp[a.id]}" class="${X.inp[a.id] !== base[a.id] ? 'chg' : ''}"></label>`).join('')}</div>`).join('') +
      `<p><button type="button" class="btn" data-agx="reset">Reset to preset</button> <span class="sub">Saved to this page’s database${X.savedAt ? ' · last saved ' + esc(X.savedAt.slice(0, 16).replace('T', ' ')) : ''}; the compact panels on Models &amp; data, Memory prices and DC capacity use the same inputs.</span></p></details>`;
  }
  const ST = { D: 'disclosed', O: 'observed', E: 'estimate', C: 'SRS calc', A: 'SRS assumption' };
  function asmRows() {
    let xs = A().slice();
    if (X.a.grp.size) xs = xs.filter(a => X.a.grp.has(a.grp));
    if (X.a.q) { const q = X.a.q.toLowerCase(); xs = xs.filter(a => (a.l + ' ' + a.dp + ' ' + a.src).toLowerCase().includes(q)); }
    if (X.a.s) { const k = X.a.s; xs.sort((a, b) => { const x = a[k], y = b[k]; return (typeof x === 'number' && typeof y === 'number' ? x - y : String(x).localeCompare(String(y))) * X.a.sd; }); }
    return xs;
  }
  function asmTable(xs, cur) {
    const th = (k, l, c) => `<th class="${c || ''}" data-agxas="${k}">${l}${X.a.s === k ? (X.a.sd > 0 ? ' ▲' : ' ▼') : ''}</th>`;
    return `<div class="wrap"><table><thead><tr>${th('l', 'Assumption')}${th('bear', 'Bear', 'num')}${th('base', 'Base', 'num')}${th('bull', 'Bull', 'num')}${cur ? '<th class="num">Your input</th>' : ''}${th('u', 'Unit')}${th('dp', 'Datapoint')}${th('src', 'Source')}${th('date', 'Date')}</tr></thead><tbody>` +
      xs.map(a => `<tr><td><b>${esc(a.l)}</b> <span class="st">${esc(ST[a.st] || a.st)}</span><br><span class="sub">${esc(a.grp)}</span></td><td class="num">${iv(a.bear)}</td><td class="num"><b>${iv(a.base)}</b></td><td class="num">${iv(a.bull)}</td>${cur ? `<td class="num">${KEYS.includes(a.id) ? '<b>' + iv(X.inp[a.id]) + '</b>' : '–'}</td>` : ''}<td>${esc(a.u)}</td><td>${esc(a.dp)}</td><td>${lnk(a.src, a.url)}</td><td style="white-space:nowrap">${esc(a.date)}</td></tr>`).join('') +
      `</tbody></table></div>`;
  }
  function dpRows() {
    let xs = ((X.d && X.d.datapoints) || []).slice();
    if (X.f.res.size) xs = xs.filter(x => X.f.res.has(x.res));
    if (X.f.dir.size) xs = xs.filter(x => X.f.dir.has(x.r > 0 ? 'pos' : x.r < 0 ? 'neg' : 'neu'));
    if (X.f.q) { const q = X.f.q.toLowerCase(); xs = xs.filter(x => (x.text + ' ' + x.src + ' ' + x.res).toLowerCase().includes(q)); }
    const k = X.f.s; xs.sort((a, b) => (k === 'r' ? (a.r - b.r) : String(a[k]).localeCompare(String(b[k]))) * X.f.sd);
    return xs;
  }
  function dpTable(xs) {
    const th = (k, l) => `<th data-agxds="${k}">${l}${X.f.s === k ? (X.f.sd > 0 ? ' ▲' : ' ▼') : ''}</th>`;
    return `<div class="wrap"><table><thead><tr>${th('r', 'Rating')}${th('date', 'Date')}${th('src', 'Source')}${th('text', 'Datapoint')}${th('res', 'Resource')}</tr></thead><tbody>` +
      xs.map(x => `<tr><td style="white-space:nowrap">${dot(x.r)}<span class="sub">${rw(x.r)}</span></td><td style="white-space:nowrap"><b>${esc(x.date)}</b></td><td>${lnk(x.src, x.url)}</td><td class="${x.r > 0 ? '' : x.r < 0 ? 'c-neg' : ''}">${esc(x.text)}</td><td>${esc(x.res)}</td></tr>`).join('') + `</tbody></table></div>`;
  }
  function cuHtml() {
    const c = X.cu, perStep = c.shot + c.out, ctxStep = c.ctx + c.keep * c.shot;
    const inTok = c.steps * ctxStep, newTok = c.steps * perStep, outTok = c.steps * c.out;
    const f = (k, l, u) => `<label><span>${l} <span class="sub">(${u})</span></span><input type="number" step="any" data-agxcu="${k}" value="${c[k]}"></label>`;
    return `<div class="grid">${f('steps', 'Steps per task', 'steps')}${f('ctx', 'Text context carried', 'tokens')}${f('shot', 'Tokens per screenshot', 'tokens')}${f('keep', 'Screenshots kept in context', 'images')}${f('out', 'Output tokens per step', 'tokens')}</div>
      <div class="tiles"><div class="tile"><div class="l">Input tokens processed per task</div><div class="v">${big(inTok)}</div><div class="s">steps × (context + kept screenshots); Evercore: 0.6–4M per agentic task</div></div>
      <div class="tile"><div class="l">New (uncached) tokens per task</div><div class="v">${big(newTok)}</div><div class="s">one new screenshot + output per step</div></div>
      <div class="tile"><div class="l">Output tokens per task</div><div class="v">${big(outTok)}</div><div class="s">OSWorld 2.0: 37K–224K</div></div>
      <div class="tile"><div class="l">Context per step</div><div class="v">${big(ctxStep)}</div><div class="s">${(ctxStep * X.inp.kvKB * 1000 / 1e9).toFixed(1)} GB KV at ${X.inp.kvKB} KB/token</div></div></div>
      <p class="sub">Computer use is the heaviest agent: every step sends a new screenshot, so it is <b>prefill-heavy</b> (favours compute-dense prefill parts such as Rubin CPX with <b>128 GB GDDR7</b>), runs <b>~50–100+ steps</b>, is <b>model-latency-bound</b> (planning 76–96% of wall-clock), and keeps a real browser busy (<b>0.5–1 core, 4–8 GB</b> per live session vs ~0.08 core / 0.66 GB for code sandboxes). When Muse drives apps <b>on your Mac</b>, the sandbox CPU and DRAM sit on the user's device and only GPU inference stays in the cloud.</p>
      <div class="wrap"><table><thead><tr><th>Per-step input</th><th>Value</th><th>Unit</th><th>Source</th></tr></thead><tbody>${((X.d && X.d.cu) || []).map(r => `<tr><td>${esc(r.l)}</td><td><b>${esc(r.v)}</b></td><td>${esc(r.u)}</td><td>${esc(r.s)}</td></tr>`).join('')}</tbody></table></div>`;
  }
  function inputsRead() {
    const m = new Map(); [...A(), ...((X.d && X.d.datapoints) || [])].forEach(x => { const k = x.src + '|' + (x.url || ''); if (!m.has(k)) m.set(k, x); });
    return [...m.values()].sort((a, b) => String(b.date).localeCompare(String(a.date))).map(x => `<li>${lnk(x.src, x.url)} · <b>${esc(x.date)}</b></li>`).join('');
  }
  function takeaway(r) {
    const t = X.d.takeaway || {};
    return `<div class="agx-tk dp" data-dp="agx-takeaway">${dot(t.r || 0)}<b>Takeaway: ${rw(t.r || 0)}.</b> ${esc(t.text)} <b>${esc(scen())}, ${X.year}:</b> the agent layer needs <b>${bn(r.tot)}</b> of capex (<b>${pc(r.pctMeta)}</b> of Meta’s ${X.year} capex in Rebecca’s model; <b>${pc(1 - (r.cpuShareCap || 0))}</b> of it GPU), <b>${gw(r.gpuGW + r.cpuGW)}</b> of IT power and <b>${pb(r.dramPB + r.ctxDramPB)}</b> of DRAM.</div>`;
  }
  function controls() {
    const seg = (k, m) => `<span class="seg" role="group">${Object.entries(m).map(([v, l]) => `<button type="button" data-agxp="${k}" data-v="${v}" aria-pressed="${!X.p.custom && X.p[k] === v}">${esc(l)}</button>`).join('')}</span>`;
    const ys = ((X.rm && X.rm.years) || ((X.d && X.d.rebecca_fallback) || {}).years || []).filter(y => y >= 2026);
    return `<div>${seg('dau', DAUL)}${seg('int', INTL)}${seg('wl', WLL)}<label class="sub">Capex year <select data-agxy>${ys.map(y => `<option${y === X.year ? ' selected' : ''}>${y}</option>`).join('')}</select></label></div>`;
  }

  // ---------- full view ----------
  function full() {
    if (!X.d) return '<section class="panel"><p class="sub">Loading agent compute…</p></section>';
    const r = calc(), d = X.d;
    const grps = [...new Set(A().map(a => a.grp))], ress = [...new Set((d.datapoints || []).map(x => x.res))];
    const ax = asmRows(), dx = dpRows();
    return `<div class="agx">
<section class="panel"><span class="eyebrow">AI · Agent compute</span><h1>What an AI agent uses: CPU, DRAM, GPU / XPU, HBM — Meta Muse as the anchor</h1>
<p class="lede">Bottoms-up assumptions for the agent layer, wired into power (GW), capex ($bn, vs Meta) and memory (PB). Every assumption is sourced and rateable; change the inputs and every compact panel on Models &amp; data, Memory prices and DC capacity follows.</p>
<p class="sub">As of <b>${esc(d.as_of)}</b> · ${esc(d.refresh || '')} · Rebecca’s model ${rmLive() ? 'live' : 'snapshot'} as of <b>${esc(rmAsOf())}</b></p>
${takeaway(r)}
<b>Key callouts</b><ul class="agx-co">${(d.callouts || []).map(c => `<li>${dot(c.r)}${c.inf ? '<span class="inf">⚡ Inflection</span>' : ''}<b>${esc(c.text)}</b> | ${lnk(c.src, c.url)}, <b>${esc(c.date)}</b></li>`).join('')}</ul></section>

<section class="panel" id="agx-model"><div class="panel-h"><h2>Sizing model · ${esc(scen())}</h2><span class="sub">Live agents = DAU × agent-hours ÷ 24 × peak-to-average × (1 + headroom)</span></div>
${controls()}<div id="agx-tiles">${tilesHtml(r, 'all')}</div>${inputsHtml()}
<h3>Sensitivity: DAU × intensity</h3>${sensHtml()}</section>

<section class="panel" id="agx-frame"><div class="panel-h"><h2>Framework: agent-seconds, then work vs occupancy</h2><span class="sub">Memory is held for an agent’s whole wall-clock life; compute is used only while it works</span></div>
<div class="wrap"><table><thead><tr><th>Resource</th><th>Scales with</th><th>Type</th></tr></thead><tbody>
<tr><td><b>DRAM (sandbox)</b></td><td>live agents × resident GB</td><td>Occupancy: wall-clock</td></tr>
<tr><td><b>CPU</b></td><td>live agents × cores per live agent (after oversubscription)</td><td>Mostly occupancy: cores reserved per VM</td></tr>
<tr><td><b>GPU / XPU</b></td><td>output tokens + uncached prompt tokens</td><td>Work: model steps</td></tr>
<tr><td><b>HBM</b></td><td>GPU count × GB per GPU; KV of agents generating now</td><td>Work + context length</td></tr>
<tr><td><b>Context tier (DRAM → NAND)</b></td><td>live agents × context tokens × KV bytes per token</td><td>Occupancy</td></tr></tbody></table></div>
<h3>One task’s timeline</h3><div class="wrap"><table><thead><tr><th>Phase</th><th>CPU</th><th>DRAM</th><th>GPU</th><th>HBM</th></tr></thead><tbody>${(d.timeline || []).map(t => `<tr>${t.map((c, i) => i ? `<td>${esc(c)}</td>` : `<td><b>${esc(c)}</b></td>`).join('')}</tr>`).join('')}</tbody></table></div>
<p class="sub"><b>Duty cycle:</b> DSec ~90% of sandboxes average ≤5% of requested CPU; tool-heavy agents spend up to 90.6% of latency in tools; computer-use agents spend 76–96% in planning (model). <b>Agents per task</b> multiply all four: Anthropic 3–5 subagents (&gt;10 complex), FD 4–8 long term.</p></section>

<section class="panel" id="agx-asm"><div class="panel-h"><h2>Key assumptions · Bear / Base / Bull</h2><span class="sub">Bear / Bull = lower / higher compute demand · status: disclosed, observed, estimate, SRS calc, SRS assumption</span></div>
<div class="bar">${grps.map(g => `<button type="button" class="chip" data-agxag="${esc(g)}" aria-pressed="${X.a.grp.has(g)}">${esc(g)}</button>`).join('')}<input type="search" placeholder="Search assumptions" data-agxaq value="${esc(X.a.q)}"><button type="button" class="chip" data-agx="aclear">Clear</button><span class="cnt">showing ${ax.length} of ${A().length}</span></div>
<div id="agx-asm-t">${asmTable(ax, true)}</div></section>

<section class="panel" id="agx-cu"><div class="panel-h"><h2>Computer use - 🟢🟢 Very Positive for CPU and DRAM</h2><span class="sub">~98% of Muse actions run through a browser or computer use (Tegus, 2026-10-28)</span></div>${cuHtml()}</section>

<section class="panel" id="agx-dps"><div class="panel-h"><h2>Datapoints</h2><span class="sub">Newest first · dot = effect on CPU / memory / GPU demand</span></div>
<div class="bar">${ress.map(g => `<button type="button" class="chip" data-agxdr="${esc(g)}" aria-pressed="${X.f.res.has(g)}">${esc(g)}</button>`).join('')}${[['pos', 'Positive'], ['neg', 'Negative'], ['neu', 'Neutral']].map(([k, l]) => `<button type="button" class="chip" data-agxdd="${k}" aria-pressed="${X.f.dir.has(k)}">${l}</button>`).join('')}<input type="search" placeholder="Search datapoints" data-agxdq value="${esc(X.f.q)}"><button type="button" class="chip" data-agx="dclear">Clear</button><span class="cnt">showing ${dx.length} of ${(d.datapoints || []).length}</span></div>
<div id="agx-dp-t">${dpTable(dx)}</div></section>

<section class="panel"><h2>Inputs read</h2><ul>${inputsRead()}</ul><p class="sub">Transcript and expert-network items came through SRS documents (Quartr, BWG, Third Bridge, Cleveland) and have no permanent link; re-pull them in SRS to click through. Gaps: Meta has disclosed no hardware specs or tokens per DAU; nothing found on OpenAI agent VM specs or GPU-hours per agent task.</p></section></div>`;
  }

  // ---------- compact panels ----------
  const MINI = { capex: { t: 'Agent compute layer · capex and power assumptions (Meta lens)', ids: ['dau', 'hrs', 'cores', 'cpuPrice', 'gb', 'dauPerGpu', 'kwGpu'] },
    power: { t: 'Agent compute layer · power assumptions', ids: ['dau', 'hrs', 'peak', 'cores', 'wCore', 'dauPerGpu', 'kwGpu', 'wh'] },
    memory: { t: 'Agent compute layer · memory assumptions (DRAM, context, HBM)', ids: ['dau', 'hrs', 'gb', 'dramPrice', 'ctxTok', 'kvKB', 'ctxDram', 'hbmGb'] } };
  function miniHtml(kind) {
    if (!X.d || !X.inp) return '<p class="sub">Loading agent compute assumptions…</p>';
    const m = MINI[kind], r = calc();
    const rows = m.ids.map(aOf).filter(a => a.id);
    return `<div class="mini-h"><h2>${esc(m.t)}</h2><span class="sub">${esc(scen())} · ${X.year} · as of ${esc(X.d.as_of)}</span></div>
${takeaway(r)}${tilesHtml(r, kind)}
<div class="wrap"><table><thead><tr><th>Assumption</th><th class="num">Your input</th><th class="num">Bear – Bull</th><th>Unit</th><th>Source</th><th>Date</th></tr></thead><tbody>${rows.map(a => `<tr><td><b>${esc(a.l)}</b><br><span class="sub">${esc(a.dp)}</span></td><td class="num"><b>${iv(X.inp[a.id])}</b></td><td class="num">${iv(a.bear)} – ${iv(a.bull)}</td><td>${esc(a.u)}</td><td>${lnk(a.src, a.url)}</td><td style="white-space:nowrap">${esc(a.date)}</td></tr>`).join('')}</tbody></table></div>
<p class="go"><a href="#ai" data-agx="go">Open AI › Agent compute ›</a> <span class="sub">full assumptions, sensitivity, computer use and datapoints; change the scenario there.</span></p>`;
  }
  function mkMini(kind) { const s = document.createElement('section'); s.className = 'panel agx'; s.id = 'agx-mini-' + kind; s.innerHTML = miniHtml(kind); return s; }
  function refreshMinis() { ['capex', 'power', 'memory'].forEach(k => { const el = document.getElementById('agx-mini-' + k); if (el) el.innerHTML = miniHtml(k); }); }
  function inject() {
    if (!X.d) return;
    const rc = document.getElementById('ai-rcmodel'); if (rc && !document.getElementById('agx-mini-capex')) rc.insertAdjacentElement('afterend', mkMini('capex'));
    const mem = document.getElementById('ai-mem'); if (mem && !document.getElementById('agx-mini-memory')) mem.insertAdjacentElement('afterend', mkMini('memory'));
    const dc = document.getElementById('v-aidccap'); if (dc && !dc.hidden && dc.children.length && !document.getElementById('agx-mini-power')) dc.appendChild(mkMini('power'));
  }

  // ---------- paint ----------
  function paint() { if (!X.host) { const h = document.getElementById('v-aiagent'); if (h && !h.hidden) X.host = h; } if (X.host && !X.host.hidden) X.host.innerHTML = full(); refreshMinis(); }
  function paintTables() {
    const a = document.getElementById('agx-asm-t'); if (a) { a.innerHTML = asmTable(asmRows(), true); const c = a.closest('section').querySelector('.cnt'); if (c) c.textContent = `showing ${asmRows().length} of ${A().length}`; }
    const d = document.getElementById('agx-dp-t'); if (d) { const xs = dpRows(); d.innerHTML = dpTable(xs); const c = d.closest('section').querySelector('.cnt'); if (c) c.textContent = `showing ${xs.length} of ${(X.d.datapoints || []).length}`; }
  }
  function go() {
    try { aiModeSet('agents'); } catch (e) { ls('ai-mode-v2', 'agents'); }
    if (location.hash !== '#ai') history.replaceState(null, '', '#ai');
    try { aiShow(); } catch (e) {}
    window.scrollTo(0, 0);
  }

  // ---------- events ----------
  document.addEventListener('click', e => {
    const t = e.target.closest && e.target.closest('[data-agx], [data-agxp], [data-agxag], [data-agxdr], [data-agxdd], [data-agxas], [data-agxds]'); if (!t || !t.closest('.agx')) return;
    if (t.dataset.agx === 'go') { e.preventDefault(); go(); return; }
    if (t.dataset.agx === 'reset') { X.p.custom = false; X.inp = presetInp(X.p); save(); paint(); return; }
    if (t.dataset.agx === 'aclear') { X.a.grp.clear(); X.a.q = ''; paint(); return; }
    if (t.dataset.agx === 'dclear') { X.f.res.clear(); X.f.dir.clear(); X.f.q = ''; paint(); return; }
    if (t.dataset.agxp) { X.p[t.dataset.agxp] = t.dataset.v; X.p.custom = false; X.inp = presetInp(X.p); save(); paint(); return; }
    const tog = (s, v) => { s.has(v) ? s.delete(v) : s.add(v); };
    if (t.dataset.agxag) { tog(X.a.grp, t.dataset.agxag); t.setAttribute('aria-pressed', X.a.grp.has(t.dataset.agxag)); paintTables(); return; }
    if (t.dataset.agxdr) { tog(X.f.res, t.dataset.agxdr); t.setAttribute('aria-pressed', X.f.res.has(t.dataset.agxdr)); paintTables(); return; }
    if (t.dataset.agxdd) { tog(X.f.dir, t.dataset.agxdd); t.setAttribute('aria-pressed', X.f.dir.has(t.dataset.agxdd)); paintTables(); return; }
    if (t.dataset.agxas) { const k = t.dataset.agxas; if (X.a.s === k) { if (X.a.sd > 0) X.a.sd = -1; else X.a.s = ''; } else { X.a.s = k; X.a.sd = 1; } paintTables(); return; }
    if (t.dataset.agxds) { const k = t.dataset.agxds; if (X.f.s === k) X.f.sd = -X.f.sd; else { X.f.s = k; X.f.sd = k === 'date' ? -1 : 1; } paintTables(); return; }
  });
  document.addEventListener('change', e => {
    const t = e.target; if (!t.closest || !t.closest('.agx')) return;
    if (t.dataset.agxk) { const v = +t.value; if (!isFinite(v) || v <= 0 && !['head', 'ctxDram'].includes(t.dataset.agxk)) return; X.inp[t.dataset.agxk] = v; X.p.custom = KEYS.some(k => X.inp[k] !== presetInp(X.p)[k]); save(); clearTimeout(X.pt); X.pt = setTimeout(paint, 0); return; }
    if (t.hasAttribute('data-agxy')) { X.year = +t.value; save(); clearTimeout(X.pt); X.pt = setTimeout(paint, 0); return; }
    if (t.dataset.agxcu) { const v = +t.value; if (isFinite(v) && v >= 0) { X.cu[t.dataset.agxcu] = v; const s = document.getElementById('agx-cu'); if (s) s.innerHTML = s.querySelector('.panel-h').outerHTML + cuHtml(); } }
  });
  document.addEventListener('input', e => {
    const t = e.target; if (!t.closest || !t.closest('.agx')) return;
    if (t.hasAttribute('data-agxaq')) { X.a.q = t.value; paintTables(); }
    if (t.hasAttribute('data-agxdq')) { X.f.q = t.value; paintTables(); }
  });

  // ---------- start ----------
  async function start() {
    if (X.started) return; X.started = true; css();
    try { restore(JSON.parse(ls('td-agx-v1') || 'null')); } catch (e) {}
    const ready = () => { if (!X.inp) X.inp = presetInp(X.p); else { const o = presetInp(X.p); KEYS.forEach(k => { if (X.inp[k] == null) X.inp[k] = o[k]; }); } paint(); inject(); };
    fetch('ai/agent-compute.json').then(r => r.json()).then(d => { if (!X.dbDoc) { X.d = d; ready(); } }).catch(() => {});
    let db = null; try { db = window.claude && window.claude.use ? await window.claude.use('db') : null; } catch (e) {}
    X.db = db;
    if (db) {
      db.collection('ai').doc('agent_compute').onSnapshot(s => { if (s && s.exists) { X.dbDoc = true; X.d = JSON.parse(JSON.stringify(s.data())); ready(); } }, () => {});
      db.collection('ai').doc('srs_model').onSnapshot(s => { if (s && s.exists) { X.rm = JSON.parse(JSON.stringify(s.data())); if (X.d) paint(); } }, () => {});
      try { const s = await db.collection('ai').doc('agent_compute_inputs').get(); if (s && s.exists) { const v = s.data(); const loc = JSON.parse(ls('td-agx-v1') || 'null'); if (!loc || String(v.at || '') > String(loc.at || '')) { restore(JSON.parse(JSON.stringify(v))); if (X.d) paint(); } } } catch (e) {}
    }
    new MutationObserver(() => { clearTimeout(X.mo); X.mo = setTimeout(inject, 250); }).observe(document.body, { childList: true, subtree: true });
  }
  X.show = host => { X.host = host || document.getElementById('v-aiagent'); css(); if (X.host) X.host.innerHTML = full(); if (!X.started) start(); };
  X.calc = calc; X.presetInp = presetInp;
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();

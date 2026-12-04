/* AI tab › AI-native ARR (Bobby, 2026-12-04).
   Data: page database, collection "ai", doc "arr_native", written by jobs/ai-native-arr (build.py) from the SRS ARR claims
   ledger (apps.srsinvest.com/ai/arr_estimates, "All claims"), mirrored in Supabase ai_arr_claims / ai_native_valuations.
   Shape: { as_of, ledger_generated_at, source_page, method, companies: [row], ledger_cols: [...], ledger: [[...]] } */
(function () {
  const S = { doc: null, err: '', started: false, q: '', cat: '', scope: 'native', prod: false, sort: 'arr', dir: -1, open: new Set(), lq: '', lco: '', lsort: 'as_of', ldir: -1, lhor: 'current', ln: 50, hid: new Set() };
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const ls = (k, v) => { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } };
  const fd = d => { if (!d) return '–'; const x = new Date(String(d).slice(0, 10) + 'T12:00:00'); return isNaN(x) ? String(d) : x.toLocaleDateString(undefined, { month: 'short', day: 'numeric', year: 'numeric' }); };
  const fm = d => { if (!d) return '–'; const x = new Date(String(d).slice(0, 10) + 'T12:00:00'); return isNaN(x) ? String(d) : x.toLocaleDateString(undefined, { month: 'short', year: '2-digit' }); };
  const usd = m => m == null ? '–' : (Math.abs(m) >= 1000 ? '$' + (m / 1000).toFixed(m >= 100000 ? 0 : 1) + 'bn' : '$' + (Math.abs(m) >= 10 ? Math.round(m) : m.toFixed(1)) + 'm');
  const bn = b => b == null ? '–' : '$' + (b >= 100 ? Math.round(b).toLocaleString() : b >= 10 ? b.toFixed(1) : b.toFixed(2)) + 'bn';
  const pct = x => x == null || !isFinite(x) ? '–' : (x >= 0 ? '+' : '') + (Math.abs(x) >= 10 ? Math.round(x * 100).toLocaleString() : (x * 100).toFixed(0)) + '%';
  const mult = x => x == null || !isFinite(x) ? '–' : x.toFixed(x >= 100 ? 0 : 1) + 'x';
  const cls = x => x == null ? '' : x > 0 ? 'up' : x < 0 ? 'dn' : '';
  const CATS = ['Frontier lab', 'China lab', 'App', 'Inference / infra', 'Neocloud', 'Big Tech segment', 'China Big Tech segment'];
  const COL = { 'Frontier lab': 'var(--accent)', 'China lab': '#c8362f', 'App': '#0b8a3e', 'Inference / infra': '#b7791f', 'Neocloud': '#8a4fc7', 'Big Tech segment': 'var(--muted)', 'China Big Tech segment': 'var(--rule-2)' };
  const CONF = { high: 3, med: 2, low: 1 };

  if (!document.getElementById('arn-css')) {
    const css = document.createElement('style'); css.id = 'arn-css';
    css.textContent = `
.arn .arn-ctl { display:flex; gap:8px 14px; flex-wrap:wrap; align-items:center; font-size:12.5px; }
.arn .arn-ctl label { display:inline-flex; gap:6px; align-items:center; color:var(--ink-2); }
.arn .arn-ctl input[type=search] { padding:4px 8px; border:1px solid var(--rule-2); border-radius:6px; background:var(--surface); width:200px; max-width:100%; }
.arn .arn-ctl select { padding:4px 6px; }
.arn table.arn-t th[data-k], .arn table.arn-l th[data-lk] { cursor:pointer; user-select:none; white-space:nowrap; }
.arn table.arn-t th[aria-sort="ascending"]::after, .arn table.arn-l th[aria-sort="ascending"]::after { content:" ▲"; }
.arn table.arn-t th[aria-sort="descending"]::after, .arn table.arn-l th[aria-sort="descending"]::after { content:" ▼"; }
.arn table.arn-t td, .arn table.arn-l td { white-space:nowrap; }
.arn table.arn-t tbody tr.arn-r { cursor:pointer; }
.arn table.arn-t tbody tr.arn-r:hover td { background:var(--surface-2); }
.arn table.arn-t tbody tr.arn-r.open td { background:var(--accent-wash); }
.arn tr.arn-d > td { background:var(--bg); white-space:normal; padding:10px 14px; }
.arn .arn-dg { display:grid; grid-template-columns:repeat(auto-fit, minmax(min(100%, 320px), 1fr)); gap:10px 24px; font-size:12.5px; color:var(--ink-2); }
.arn .arn-dg p { margin:0; }
.arn .arn-dg b { color:var(--ink); }
.arn .arn-sub { font-size:11px; color:var(--muted); display:block; }
.arn .arn-cat { display:inline-flex; align-items:center; gap:5px; font-size:12px; }
.arn .arn-cat i, .arn .arn-key i { width:9px; height:9px; border-radius:2px; display:inline-block; flex:none; }
.arn .arn-key { display:flex; gap:4px 12px; flex-wrap:wrap; font-size:12px; }
.arn .arn-key button { all:unset; cursor:pointer; display:inline-flex; align-items:center; gap:5px; padding:2px 4px; border-radius:4px; color:var(--ink-2); }
.arn .arn-key button[aria-pressed="false"] { opacity:.38; text-decoration:line-through; }
.arn .arn-key button:focus-visible { outline:2px solid var(--accent); }
.arn .arn-bars { display:grid; grid-template-columns:minmax(110px, 190px) minmax(0, 1fr) 72px; gap:4px 10px; align-items:center; font-size:12.5px; }
.arn .arn-bars .t { height:14px; background:var(--surface-2); border-radius:3px; position:relative; }
.arn .arn-bars .t i { position:absolute; left:0; top:0; bottom:0; border-radius:3px; min-width:2px; }
.arn .arn-bars .v { text-align:right; font-family:var(--f-mono); font-variant-numeric:tabular-nums; }
.arn .arn-bars .n { overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
.arn .arn-spark { vertical-align:middle; }
.arn .arn-spark path { fill:none; stroke:var(--accent); stroke-width:1.5; }
.arn .arn-spark circle { fill:var(--accent); }
.arn .st-Public { background:var(--accent-wash); color:var(--accent); }
.arn .st-Acquired, .arn .st-Sale { background:var(--warn-wash); color:var(--warn); }
.arn .cf-low { color:var(--muted); } .arn .cf-high { color:var(--pos); }
.arn td.up { color:var(--pos); } .arn td.dn { color:var(--neg); }
.arn table.arn-l td.w { white-space:normal; min-width:260px; max-width:520px; font-size:12px; }
.arn .arn-scale { display:inline-flex; }
@media (max-width:700px) { .arn .arn-bars { grid-template-columns:minmax(90px, 120px) minmax(0, 1fr) 64px; } }
`;
    document.head.appendChild(css);
  }

  // ---------- rows ----------
  function rows() {
    const D = S.doc; if (!D) return [];
    const q = S.q.trim().toLowerCase();
    return (D.companies || []).filter(r => {
      if (r.arr_usd_m == null) return false;
      if (S.scope === 'native' && !r.ai_native) return false;
      if (S.scope === 'other' && r.ai_native) return false;
      if (!S.prod && r.parent) return false;
      if (S.cat && r.category !== S.cat) return false;
      if (S.hid.has(r.category)) return false;
      if (q && !(`${r.company} ${r.category} ${r.source || ''} ${r.parent || ''}`.toLowerCase().includes(q))) return false;
      return true;
    });
  }
  const KEYS = {
    company: r => r.company.toLowerCase(), category: r => r.category, arr: r => r.arr_usd_m, as_of: r => r.as_of || '', conf: r => CONF[r.confidence] || 0,
    m3: r => r.m3_pct, yoy: r => r.yoy_pct, prev: r => r.prev_pct, cagr: r => r.prev_cagr, fwd: r => r.fwd_usd_m, fwdg: r => r.fwd_pct,
    val: r => r.val_usd_bn, val_date: r => r.val_date || '', ev: r => r.ev_arr, evf: r => r.ev_fwd, status: r => r.status || '', n: r => r.n_claims
  };
  function sorted(xs) {
    const f = KEYS[S.sort] || KEYS.arr, d = S.dir;
    return xs.slice().sort((a, b) => { const x = f(a), y = f(b); if (x == null && y == null) return 0; if (x == null) return 1; if (y == null) return -1; return (x < y ? -1 : x > y ? 1 : 0) * d; });
  }

  function spark(h) {
    if (!h || h.length < 2) return '';
    const w = 84, ht = 22, xs = h.map(p => new Date(p[0]).getTime()), ys = h.map(p => p[1]);
    const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
    const X = t => 2 + (x1 > x0 ? (t - x0) / (x1 - x0) : 0.5) * (w - 4), Y = v => ht - 2 - (y1 > y0 ? (v - y0) / (y1 - y0) : 0.5) * (ht - 4);
    const d = h.map((p, i) => `${i ? 'L' : 'M'}${X(xs[i]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join('');
    const last = h[h.length - 1];
    return `<svg class="arn-spark" width="${w}" height="${ht}" viewBox="0 0 ${w} ${ht}" role="img" aria-label="ARR history, ${h.length} points"><title>${esc(h.map(p => fm(p[0]) + ' ' + usd(p[1])).join(' · '))}</title><path d="${d}"/><circle cx="${X(xs[xs.length - 1]).toFixed(1)}" cy="${Y(last[1]).toFixed(1)}" r="2"/></svg>`;
  }

  function statsHtml(R) {
    const tot = R.filter(r => !r.parent).reduce((s, r) => s + r.arr_usd_m, 0);
    const big2 = R.filter(r => r.company_key === 'anthropic' || r.company_key === 'openai').filter(r => !r.parent).reduce((s, r) => s + r.arr_usd_m, 0);
    const evs = R.filter(r => r.ev_arr != null && !r.parent).map(r => r.ev_arr).sort((a, b) => a - b);
    const med = evs.length ? (evs.length % 2 ? evs[(evs.length - 1) / 2] : (evs[evs.length / 2 - 1] + evs[evs.length / 2]) / 2) : null;
    const vt = R.filter(r => !r.parent && r.val_usd_bn != null).reduce((s, r) => s + r.val_usd_bn, 0);
    return `<div class="summary">` +
      `<div class="stat"><span class="v">${usd(tot)}</span><span class="l">Sum of latest ARR estimates (${R.filter(r => !r.parent).length} companies shown)</span></div>` +
      `<div class="stat"><span class="v">${tot ? Math.round(100 * big2 / tot) + '%' : '–'}</span><span class="l">Anthropic + OpenAI share of that</span></div>` +
      `<div class="stat"><span class="v">${usd(tot - big2)}</span><span class="l">Everyone else</span></div>` +
      `<div class="stat"><span class="v">${bn(vt)}</span><span class="l">Sum of last valuations</span></div>` +
      `<div class="stat"><span class="v">${mult(med)}</span><span class="l">Median EV / ARR</span></div></div>` +
      `<p class="sub">Estimates are dated differently (see "As of"), so the sum mixes months. ARR definitions differ by company (gross vs net, bookings, compute rental): read the basis and note before comparing.</p>`;
  }

  function barsHtml(R) {
    const xs = R.filter(r => !r.parent).slice().sort((a, b) => b.arr_usd_m - a.arr_usd_m);
    if (!xs.length) return '';
    const log = S.log, mx = Math.max(...xs.map(r => r.arr_usd_m)), mn = Math.min(...xs.map(r => r.arr_usd_m));
    const w = v => log ? Math.max(1, 100 * (Math.log10(v) - Math.log10(mn) + 0.15) / (Math.log10(mx) - Math.log10(mn) + 0.15)) : 100 * v / mx;
    const cats = [...new Set((S.doc.companies || []).filter(r => r.arr_usd_m != null && (S.scope === 'all' || (S.scope === 'native') === !!r.ai_native)).map(r => r.category))];
    const key = `<div class="arn-key" role="group" aria-label="Filter by category">${CATS.filter(c => cats.includes(c)).map(c => `<button type="button" data-arnc="${esc(c)}" aria-pressed="${!S.hid.has(c)}"><i style="background:${COL[c]}"></i>${esc(c)}</button>`).join('')}</div>`;
    return `<section class="panel" data-srs-section="arr-bars"><div class="panel-h"><h2>Latest ARR estimate by company</h2>` +
      `<span class="arn-ctl"><span class="seg arn-scale" role="group" aria-label="Scale"><button type="button" data-arns="lin" aria-pressed="${!log}">Linear</button><button type="button" data-arns="log" aria-pressed="${!!log}">Log</button></span></span></div>` +
      key + `<div class="arn-bars">${xs.map(r => `<span class="n" title="${esc(r.company)}">${esc(r.company)}</span><span class="t" title="${esc(`${r.company}: ${usd(r.arr_usd_m)} as of ${fd(r.as_of)} · ${r.source || ''}`)}"><i style="width:${w(r.arr_usd_m).toFixed(1)}%;background:${COL[r.category] || 'var(--muted)'}"></i></span><span class="v">${usd(r.arr_usd_m)}</span>`).join('')}</div>` +
      `<p class="sub">Click a category to hide or show it. Log scale makes the smaller labs readable.</p></section>`;
  }

  function th(k, l, n, t) { return `<th${n ? ' class="n"' : ''} data-k="${k}"${S.sort === k ? ` aria-sort="${S.dir > 0 ? 'ascending' : 'descending'}"` : ''}${t ? ` title="${esc(t)}"` : ''}>${l}</th>`; }

  function detailHtml(r) {
    const L = ledgerRows().filter(x => x.company_key === r.company_key && (r.parent ? x.entity === r.company : x.scope !== 'product'));
    const hist = (r.hist || []).slice(-12);
    return `<div class="arn-dg">` +
      `<div><p><b>Estimate:</b> ${usd(r.arr_usd_m)}${r.arr_low_usd_m !== r.arr_high_usd_m ? ` (range ${usd(r.arr_low_usd_m)}–${usd(r.arr_high_usd_m)})` : ''} · ${esc(r.metric || '')} · ${fd(r.as_of)}</p>` +
      `<p><b>Source:</b> ${r.source_url ? `<a class="ext" href="${esc(r.source_url)}" target="_blank" rel="noopener">${esc(r.source)}</a>` : esc(r.source || '–')} (${esc(r.source_type || '')}, ${esc(r.confidence || '')} confidence)</p>` +
      (r.original ? `<p><b>As stated:</b> ${esc(r.original)}</p>` : '') +
      (r.note ? `<p class="sub">${esc(r.note)}</p>` : '') +
      (r.latest_3p_usd_m != null ? `<p><b>Latest non-SRS claim:</b> ${usd(r.latest_3p_usd_m)} (${fd(r.latest_3p_as_of)}, ${esc(r.latest_3p_source)})</p>` : '') +
      (r.range_n > 1 ? `<p><b>All sources within 45 days:</b> ${usd(r.range_low_usd_m)}–${usd(r.range_high_usd_m)} (${r.range_n} claims)</p>` : '') + `</div>` +
      `<div><p><b>Growth</b></p>` +
      `<p>3-month: ${pct(r.m3_pct)}${r.m3_base_as_of ? ` vs ${fm(r.m3_base_as_of)}` : ''}</p>` +
      `<p>Year on year: ${pct(r.yoy_pct)}${r.yoy_base_as_of ? ` vs ${usd(r.yoy_base_usd_m)} at ${fm(r.yoy_base_as_of)}` : ' (no claim ~12 months earlier)'}</p>` +
      `<p>Vs prior claim: ${pct(r.prev_pct)}${r.prev_as_of ? ` vs ${usd(r.prev_usd_m)} at ${fm(r.prev_as_of)} (${r.prev_months} months; ${pct(r.prev_cagr)} annualized) · ${esc(r.prev_source || '')}` : ''}</p>` +
      `<p>Forward: ${r.fwd_usd_m != null ? `${usd(r.fwd_usd_m)}${r.fwd_low_usd_m !== r.fwd_high_usd_m ? ` (${usd(r.fwd_low_usd_m)}–${usd(r.fwd_high_usd_m)})` : ''} by ${fm(r.fwd_as_of)} (${pct(r.fwd_pct)}) · ${esc(r.fwd_source || '')}${r.fwd_n > 1 ? ` · ${r.fwd_n} forecasts for that date` : ''}` : 'no forecast in the ledger'}</p>` +
      (hist.length > 1 ? `<p class="sub">History: ${hist.map(p => `${fm(p[0])} ${usd(p[1])}`).join(' · ')}</p>` : '') + `</div>` +
      `<div><p><b>Last valuation:</b> ${r.val_usd_bn != null ? `${bn(r.val_usd_bn)} · ${esc(r.val_round || '')} · ${fd(r.val_date)}` : '–'}</p>` +
      (r.val_source ? `<p><b>Source:</b> ${r.val_url ? `<a class="ext" href="${esc(r.val_url)}" target="_blank" rel="noopener">${esc(r.val_source)}</a>` : esc(r.val_source)} (${esc(r.val_conf || '')})</p>` : '') +
      (r.val_note ? `<p class="sub">${esc(r.val_note)}</p>` : '') +
      `<p><a class="ext" href="#" data-arnl="${esc(r.parent ? r.company : r.company_key)}">Show its ${L.length} claims in the ledger below ↓</a></p></div></div>`;
  }

  function tableHtml(R) {
    const xs = sorted(R);
    const head = `<tr>${th('company', 'Company')}${th('category', 'Category')}${th('arr', 'ARR est.', 1, 'Latest ARR / run-rate estimate, USD')}${th('as_of', 'As of')}<th>Source</th>${th('conf', 'Conf.')}<th>Trend</th>${th('m3', '3M', 1, 'Change vs the estimate ~3 months earlier')}${th('yoy', 'YoY', 1, 'Change vs the claim ~12 months earlier')}${th('prev', 'Vs prior', 1, 'Change vs the previous claim at least 45 days earlier')}${th('cagr', 'Annualized', 1, 'The vs-prior change, annualized')}${th('fwd', 'Fwd ARR', 1, 'Nearest forecast in the ledger')}${th('fwdg', 'Fwd chg', 1, 'Forward ARR vs today’s estimate')}${th('val', 'Last valuation', 1)}${th('val_date', 'Val. date')}${th('status', 'Status')}${th('ev', 'EV / ARR', 1)}${th('evf', 'EV / fwd', 1)}</tr>`;
    const body = xs.map(r => {
      const k = r.parent ? r.company : r.company_key, op = S.open.has(k);
      return `<tr class="arn-r${op ? ' open' : ''}" data-arno="${esc(k)}" tabindex="0" aria-expanded="${op}">` +
        `<td><b>${esc(r.company)}</b>${r.parent ? `<span class="arn-sub">product line of ${esc(r.parent)}</span>` : ''}${r.entities && r.entities.length ? `<span class="arn-sub">${esc(r.entities.join('; '))}</span>` : ''}</td>` +
        `<td><span class="arn-cat"><i style="background:${COL[r.category] || 'var(--muted)'}"></i>${esc(r.category)}</span></td>` +
        `<td class="n"><b>${usd(r.arr_usd_m)}</b>${r.basis && r.basis !== 'ARR / run-rate' ? `<span class="arn-sub">${esc(r.basis)}</span>` : ''}</td>` +
        `<td>${fm(r.as_of)}</td>` +
        `<td title="${esc(r.source || '')}">${esc((r.source || '').length > 34 ? r.source.slice(0, 33) + '…' : r.source || '')}${r.srs_model ? ' <span class="chip">SRS</span>' : ''}</td>` +
        `<td class="cf-${esc(r.confidence || '')}">${esc(r.confidence || '–')}</td>` +
        `<td>${spark(r.hist)}</td>` +
        `<td class="n ${cls(r.m3_pct)}">${pct(r.m3_pct)}</td><td class="n ${cls(r.yoy_pct)}">${pct(r.yoy_pct)}</td>` +
        `<td class="n ${cls(r.prev_pct)}" title="${r.prev_as_of ? esc(`vs ${usd(r.prev_usd_m)} at ${fm(r.prev_as_of)}`) : ''}">${pct(r.prev_pct)}</td>` +
        `<td class="n ${cls(r.prev_cagr)}">${pct(r.prev_cagr)}</td>` +
        `<td class="n">${usd(r.fwd_usd_m)}${r.fwd_as_of ? `<span class="arn-sub">${fm(r.fwd_as_of)}</span>` : ''}</td>` +
        `<td class="n ${cls(r.fwd_pct)}">${pct(r.fwd_pct)}</td>` +
        `<td class="n">${bn(r.val_usd_bn)}</td><td>${fm(r.val_date)}</td>` +
        `<td>${r.status ? `<span class="chip st-${esc(r.status.split(' ')[0])}">${esc(r.status)}</span>` : ''}</td>` +
        `<td class="n">${mult(r.ev_arr)}</td><td class="n">${mult(r.ev_fwd)}</td></tr>` +
        (op ? `<tr class="arn-d"><td colspan="18">${detailHtml(r)}</td></tr>` : '');
    }).join('');
    return `<div class="tbl-wrap"><table class="dt arn-t"><thead>${head}</thead><tbody>${body || '<tr><td colspan="18" class="sub">No companies match these filters.</td></tr>'}</tbody></table></div>`;
  }

  // ---------- claims ledger ----------
  function ledgerRows() {
    const D = S.doc; if (!D) return [];
    const C = D.ledger_cols || [];
    return (D.ledger || []).map(a => { const o = {}; C.forEach((c, i) => { o[c] = a[i]; }); o.mid = o.annual_low != null && o.annual_high != null ? (o.annual_low + o.annual_high) / 2 : null; return o; });
  }
  const LKEYS = { entity: r => r.entity.toLowerCase(), metric: r => r.metric, horizon: r => r.horizon, mid: r => r.mid, as_of: r => r.as_of || '', source: r => (r.source || '').toLowerCase(), source_type: r => r.source_type || '', confidence: r => CONF[r.confidence] || 0 };
  function ledgerHtml() {
    const all = ledgerRows();
    const q = S.lq.trim().toLowerCase();
    let L = all.filter(r => {
      if (S.scope === 'native' && !r.ai_native) return false;
      if (S.scope === 'other' && r.ai_native) return false;
      if (S.lhor && r.horizon !== S.lhor) return false;
      if (S.lco && r.company_key !== S.lco && r.entity !== S.lco) return false;
      if (q && !(`${r.entity} ${r.source} ${r.note || ''} ${r.original || ''}`.toLowerCase().includes(q))) return false;
      return true;
    });
    const f = LKEYS[S.lsort] || LKEYS.as_of, d = S.ldir;
    L.sort((a, b) => { const x = f(a), y = f(b); if (x == null && y == null) return 0; if (x == null) return 1; if (y == null) return -1; return (x < y ? -1 : x > y ? 1 : 0) * d; });
    const n = L.length; const shown = L.slice(0, S.ln);
    const cos = [...new Map(all.filter(r => S.scope === 'all' || (S.scope === 'native') === !!r.ai_native).map(r => [r.company_key, r])).values()].filter(r => r.company_key !== 'market').sort((a, b) => a.company_key.localeCompare(b.company_key));
    const names = new Map((S.doc.companies || []).map(r => [r.company_key, r.parent ? null : r.company]));
    const lth = (k, l, nn) => `<th${nn ? ' class="n"' : ''} data-lk="${k}"${S.lsort === k ? ` aria-sort="${S.ldir > 0 ? 'ascending' : 'descending'}"` : ''}>${l}</th>`;
    return `<section class="panel" id="arn-ledger" data-srs-section="arr-claims"><div class="panel-h"><h2>Every claim behind the estimates</h2><a class="ext" href="${esc(S.doc.source_page || 'https://apps.srsinvest.com/ai/arr_estimates/')}" target="_blank" rel="noopener">Source ledger on apps.srsinvest.com ↗</a></div>` +
      `<div class="arn-ctl"><label for="arn-lco">Company <select id="arn-lco"><option value="">All</option>${cos.map(r => `<option value="${esc(r.company_key)}"${S.lco === r.company_key ? ' selected' : ''}>${esc(names.get(r.company_key) || r.entity)}</option>`).join('')}${S.lco && !cos.some(r => r.company_key === S.lco) ? `<option value="${esc(S.lco)}" selected>${esc(S.lco)}</option>` : ''}</select></label>` +
      `<label for="arn-lhor">Horizon <select id="arn-lhor"><option value=""${!S.lhor ? ' selected' : ''}>All</option><option value="current"${S.lhor === 'current' ? ' selected' : ''}>Current (reported / estimated)</option><option value="forecast"${S.lhor === 'forecast' ? ' selected' : ''}>Forecasts</option></select></label>` +
      `<label for="arn-lq">Search <input type="search" id="arn-lq" value="${esc(S.lq)}" placeholder="Source, note, number…"></label><span class="count">${n} claims</span></div>` +
      `<div class="tbl-wrap"><table class="dt arn-l"><thead><tr>${lth('entity', 'Entity')}${lth('metric', 'Metric')}${lth('horizon', 'Horizon')}${lth('mid', 'Annualized', 1)}${lth('as_of', 'As of')}${lth('source', 'Source')}${lth('source_type', 'Type')}${lth('confidence', 'Conf.')}<th>Note</th></tr></thead><tbody>` +
      shown.map(r => `<tr><td>${esc(r.entity)}</td><td>${esc(r.metric)}${r.period_months && r.period_months !== 12 ? `<span class="arn-sub">${r.period_months}-month × ${12 / r.period_months}</span>` : ''}</td><td>${esc(r.horizon)}</td>` +
        `<td class="n">${r.annual_low != null && r.annual_low !== r.annual_high ? `${usd(r.annual_low)}–${usd(r.annual_high)}` : usd(r.mid)}</td><td>${fd(r.as_of)}</td>` +
        `<td title="${esc(r.source)}">${r.url ? `<a class="ext" href="${esc(r.url)}" target="_blank" rel="noopener">${esc((r.source || '').slice(0, 40))}</a>` : esc((r.source || '').slice(0, 40))}${r.recap ? ' <span class="chip out">recap</span>' : ''}</td>` +
        `<td>${esc(r.source_type || '')}</td><td class="cf-${esc(r.confidence || '')}">${esc(r.confidence || '')}</td><td class="w">${r.original ? `<b>${esc(r.original)}</b> ` : ''}${esc(r.note || '')}</td></tr>`).join('') +
      `</tbody></table></div>${n > S.ln ? `<button type="button" class="btn more" data-arnm="1">Show ${Math.min(100, n - S.ln)} more (${n - S.ln} hidden)</button>` : ''}</section>`;
  }

  function bodyHtml() {
    const D = S.doc, R = rows();
    return statsHtml(R) +
      `<div class="arn-ctl ctl" data-srs-hide><label for="arn-scope">Show <select id="arn-scope"><option value="native"${S.scope === 'native' ? ' selected' : ''}>AI-native companies</option><option value="other"${S.scope === 'other' ? ' selected' : ''}>Big Tech AI segments</option><option value="all"${S.scope === 'all' ? ' selected' : ''}>Everything</option></select></label>` +
      `<label for="arn-cat">Category <select id="arn-cat"><option value="">All</option>${CATS.map(c => `<option${S.cat === c ? ' selected' : ''}>${esc(c)}</option>`).join('')}</select></label>` +
      `<label><input type="checkbox" id="arn-prod"${S.prod ? ' checked' : ''}> Product lines (Claude Code, OpenAI ads)</label>` +
      `<label for="arn-q">Search <input type="search" id="arn-q" value="${esc(S.q)}" placeholder="Company or source"></label><span class="count">${R.length} rows · click a row for detail, a header to sort</span></div>` +
      barsHtml(R) +
      `<section class="panel" data-srs-section="arr-table"><div class="panel-h"><h2>ARR, growth and valuation</h2><span class="sub">ARR in USD; valuation is post-money, market cap if listed, or deal value if acquired</span></div>${tableHtml(R)}</section>` +
      ledgerHtml() +
      `<details class="fr"><summary>How the estimate and growth rates are built</summary><p class="sub">${esc(D.method || '')}</p><p class="sub">Data: page database ai/arr_native, from ${esc(D.source_page || '')} (ledger generated ${esc(D.ledger_generated_at || '')}). Supabase ${esc(D.supabase || '')}; view ai_native_arr_latest. Refresh: jobs/ai-native-arr in the bashkenazi/Claude repo.</p></details>`;
  }

  function html() {
    const D = S.doc;
    const hd = `<div class="panel-h"><h2>AI-native ARR</h2><span class="sub">${D ? `Updated ${esc(fd(D.updated_at || D.as_of))} · ledger ${esc(fd(D.ledger_generated_at))}` : ''}</span></div>` +
      `<p class="lede">Latest ARR estimate for every AI-native company in the SRS ARR claims ledger, with growth (3-month, year on year, vs the prior claim and annualized), the nearest forecast, and the last valuation with EV / ARR.</p>`;
    if (!D) return `<section class="panel arn" id="ai-arr">${hd}<p class="sub">${esc(S.err || 'Loading ARR estimates…')}</p></section>`;
    return `<div class="arn" id="ai-arr"><section class="panel">${hd}</section><div id="arn-body">${bodyHtml()}</div></div>`;
  }

  function save() { ls('td-arn', JSON.stringify({ scope: S.scope, cat: S.cat, prod: S.prod, sort: S.sort, dir: S.dir, log: !!S.log, hid: [...S.hid] })); }
  function restore() { try { const o = JSON.parse(ls('td-arn') || '{}'); ['scope', 'cat', 'prod', 'sort', 'dir', 'log'].forEach(k => { if (o[k] !== undefined) S[k] = o[k]; }); if (Array.isArray(o.hid)) S.hid = new Set(o.hid); } catch (e) {} }

  function mount() {
    const sec = document.getElementById('ai-arr'); if (!sec || !S.doc || sec.dataset.wired) return; sec.dataset.wired = '1';
    const re = keep => { const b = sec.querySelector('#arn-body'); if (!b) return; const f = document.activeElement && document.activeElement.id; const pos = f && document.activeElement.selectionStart; b.innerHTML = bodyHtml(); save(); if (f) { const i = b.querySelector('#' + f); if (i) { i.focus(); if (pos != null && i.setSelectionRange) try { i.setSelectionRange(pos, pos); } catch (e) {} } } if (keep) { const t = b.querySelector(keep); if (t) t.scrollIntoView({ block: 'start', behavior: 'smooth' }); } };
    sec.addEventListener('click', e => {
      const h = e.target.closest('th[data-k]'); if (h) { const k = h.dataset.k; if (S.sort === k) S.dir = -S.dir; else { S.sort = k; S.dir = ['company', 'category', 'status'].includes(k) ? 1 : -1; } re(); return; }
      const lh = e.target.closest('th[data-lk]'); if (lh) { const k = lh.dataset.lk; if (S.lsort === k) S.ldir = -S.ldir; else { S.lsort = k; S.ldir = ['entity', 'metric', 'horizon', 'source', 'source_type'].includes(k) ? 1 : -1; } re(); return; }
      const c = e.target.closest('[data-arnc]'); if (c) { const v = c.dataset.arnc; if (S.hid.has(v)) S.hid.delete(v); else S.hid.add(v); re(); return; }
      const sc = e.target.closest('[data-arns]'); if (sc) { S.log = sc.dataset.arns === 'log'; re(); return; }
      const m = e.target.closest('[data-arnm]'); if (m) { S.ln += 100; re(); return; }
      const l = e.target.closest('[data-arnl]'); if (l) { e.preventDefault(); S.lco = l.dataset.arnl; S.lhor = ''; S.ln = 200; re('#arn-ledger'); return; }
      if (e.target.closest('a')) return;
      const r = e.target.closest('tr[data-arno]'); if (r) { const k = r.dataset.arno; if (S.open.has(k)) S.open.delete(k); else S.open.add(k); re(); }
    });
    sec.addEventListener('keydown', e => { if ((e.key === 'Enter' || e.key === ' ') && e.target.matches && e.target.matches('tr[data-arno]')) { e.preventDefault(); e.target.click(); } });
    sec.addEventListener('change', e => {
      const id = e.target.id;
      if (id === 'arn-scope') { S.scope = e.target.value; S.lco = ''; } else if (id === 'arn-cat') S.cat = e.target.value; else if (id === 'arn-prod') S.prod = e.target.checked;
      else if (id === 'arn-lco') { S.lco = e.target.value; S.ln = 200; } else if (id === 'arn-lhor') S.lhor = e.target.value; else return;
      re();
    });
    sec.addEventListener('input', e => { if (e.target.id === 'arn-q') { S.q = e.target.value; re(); } else if (e.target.id === 'arn-lq') { S.lq = e.target.value; re(); } });
  }

  function load(cb) {
    if (S.started) return; S.started = true; restore();
    if (!(window.claude && typeof window.claude.use === 'function')) { S.err = 'Kept in this page’s database; open the page on claude.ai to see it.'; return; }
    window.claude.use('db').then(db => {
      if (!db) { S.err = 'Not available in this view.'; cb(); return; }
      db.collection('ai').doc('arr_native').onSnapshot(s => { S.doc = s && s.exists ? JSON.parse(JSON.stringify(s.data())) : null; S.err = S.doc ? '' : 'Not saved yet.'; const sec = document.getElementById('ai-arr'); if (sec) delete sec.dataset.wired; cb(); }, () => { S.err = 'Could not load the ARR estimates.'; cb(); });
    }).catch(() => { S.err = 'Could not open this page’s database.'; cb(); });
  }

  let HOST = null;
  const paintHost = () => { if (!HOST || HOST.hidden) return; HOST.innerHTML = html(); mount(); };
  function show(host) { HOST = host || document.getElementById('v-aiarr'); if (location.hash !== '#ai/arr') { try { history.replaceState(null, '', '#ai/arr'); } catch (e) {} } paintHost(); load(paintHost); }

  window.__aiArr = { html, mount, load, show };
  if (/^#ai\/arr/.test(location.hash)) { try { localStorage.setItem('ai-mode-v2', 'arr'); } catch (e) {} try { window.dispatchEvent(new HashChangeEvent('hashchange')); } catch (e) {} }
})();

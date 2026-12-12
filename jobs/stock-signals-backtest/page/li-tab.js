/* leading-indicators v1 (Bobby, 2026-12-08): Leading vs coincident indicators of revenue-growth inflections.
   Top tab #leadind (Overview · Leading · Coincident · Supabase datapoints · Datasets · Method) and a per-company
   "Leading indicators" sub-tab on each Stocks page (window.__liView(cur, el)).
   Data: li/data.json beside the page ({overview, docs: {<Stocks key>: doc}}), built by li/build.py from the per-company studies.
   Built from SRS models (SharePoint), FactSet prices, Supabase research_evidence / meta_signals and Ade's Datasets (Notion). */
(function () {
  if (window.__liTab) return; window.__liTab = 1;
  const KEY = 'leadind', COL = 'leading_indicators';
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const S = { db: null, docs: {}, ov: null, loaded: false, err: '', sec: 'overview', f: { q: '', sector: 'All', src: 'All', cls: 'All', tier: 'All' }, sort: ['lead_quarters', -1], unsub: null };
  try { const s = JSON.parse(localStorage.getItem('td-li') || '{}'); if (s.sec) S.sec = s.sec; } catch (e) {}
  const save = () => { try { localStorage.setItem('td-li', JSON.stringify({ sec: S.sec })); } catch (e) {} };
  /* stock-signals backtest (li/bt-tab.js): per-stock switcher + "Stock signals" top section */
  if (!document.querySelector('script[src="li/bt-tab.js"]')) { const bs = document.createElement('script'); bs.src = 'li/bt-tab.js'; document.body.appendChild(bs); }
  /* thesis watch (li/tw-tab.js): "Thesis watch" sub-tab on each Stocks page, from the thesis_watch collection */
  if (!document.querySelector('script[src="li/tw-tab.js"]')) { const ts = document.createElement('script'); ts.src = 'li/tw-tab.js'; document.body.appendChild(ts); }
  const stockMode = () => { try { return localStorage.getItem('td-li-stock') || 'sig'; } catch (e) { return 'sig'; } };
  const whenBt = fn => { if (window.__btView) fn(); else setTimeout(() => whenBt(fn), 100); };
  const pct = v => v == null || v === '' || isNaN(+v) ? 'n/a' : (+v).toFixed(1) + '%'; /* stored as percent */
  const num = (v, d = 1) => v == null || v === '' || isNaN(+v) ? 'n/a' : (+v).toLocaleString('en-US', { maximumFractionDigits: d, minimumFractionDigits: d });
  const dirCls = d => d === 'positive' ? 'c-pos' : d === 'negative' ? 'c-neg' : '';
  const typCls = t => t === 'acceleration' ? 'c-pos' : t === 'deceleration' ? 'c-neg' : '';
  const clsChip = c => `<span class="chip li-c li-c-${esc(c || 'unknown').replace(/\s+/g, '-')}">${esc(c || 'unknown')}</span>`;

  const CSS = `
  .li-wrap{padding:4px 0 24px}
  .li-sec{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0 12px}
  .li-sec button{border:1px solid var(--line,#dde2e7);background:transparent;padding:5px 10px;border-radius:6px;cursor:pointer;font:inherit}
  .li-sec button.on{background:var(--accent,#0e5e6f);color:#fff;border-color:transparent}
  .li-filters{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin:6px 0 10px}
  .li-filters input,.li-filters select{font:inherit;padding:4px 6px;border:1px solid var(--line,#dde2e7);border-radius:5px;background:transparent;color:inherit}
  .li-tbl{width:100%;border-collapse:collapse;font-size:13px}
  .li-tbl th{text-align:left;font-weight:600;border-bottom:1px solid var(--line,#dde2e7);padding:6px;cursor:pointer;white-space:nowrap}
  .li-tbl td{border-bottom:1px solid var(--line,#eef0f2);padding:6px;vertical-align:top}
  .li-tbl td.n{text-align:right;white-space:nowrap}
  .li-call{border-left:3px solid var(--accent,#0e5e6f);padding:8px 12px;margin:10px 0;background:rgba(14,94,111,.06);border-radius:4px}
  .li-c{font-size:11px}.li-c-leading{background:#e3f3ea;color:#1f7a4d}.li-c-coincident{background:#e1eff1;color:#0e5e6f}
  .li-c-lagging{background:#fbf0d9;color:#9a6200}.li-c-not-useful,.li-c-unknown{background:#eceff2;color:#6b7480}
  .li-meta{font-size:12px;opacity:.75}
  .li-chart{width:100%;max-width:980px;height:auto;display:block;margin:6px 0}
  .li-dp{padding:6px 0;border-bottom:1px solid var(--line,#eef0f2)}
  .li-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;margin:8px 0}
  .li-kpi{border:1px solid var(--line,#dde2e7);border-radius:6px;padding:8px 10px}
  .li-kpi b{display:block;font-size:18px}
  .c-pos{color:#1f7a4d}.c-neg{color:#b0352b}
  `;
  function css() { if (document.getElementById('li-css')) return; const st = document.createElement('style'); st.id = 'li-css'; st.textContent = CSS; document.head.appendChild(st); }

  async function db() { if (S.db) return S.db; try { S.db = window.claude && window.claude.use ? await window.claude.use('db') : null; } catch (e) { S.db = null; } return S.db; }
  async function load() {
    if (S.loaded || S.loading) return; S.loading = true;
    try {
      const r = await fetch('li/data.json', { cache: 'no-cache' }); if (!r.ok) throw new Error('HTTP ' + r.status);
      const j = await r.json(); S.ov = j.overview || null; S.docs = j.docs || {}; S.loaded = true;
    } catch (e) { S.err = 'Leading-indicator data could not load: ' + (e && e.message || e); }
    S.loading = false; paintAll();
  }

  /* ---------- shared pieces ---------- */
  function chart(doc) {
    const s = (doc.series || []).filter(x => x.rev_yy != null);
    if (s.length < 3) return '<p class="sub">Not enough reported quarters to chart.</p>';
    const W = 960, H = 280, L = 48, R = 56, T = 30, B = 34, n = s.length, bw = (W - L - R) / n;
    const yy = s.map(x => +x.rev_yy);
    const lo = Math.min(0, ...yy), hi = Math.max(...yy, 1);
    const yv = v => T + (H - T - B) * (1 - (v - lo) / (hi - lo || 1));
    const px = s.map(x => x.price_at_report == null ? null : +x.price_at_report), pv = px.filter(v => v != null);
    const plo = pv.length ? Math.min(...pv) : 0, phi = pv.length ? Math.max(...pv) : 1;
    const yp = v => T + (H - T - B) * (1 - (v - plo) / (phi - plo || 1));
    const infl = {}; (doc.inflections || []).forEach(i => { infl[i.first_period] = i; });
    let g = `<svg class="li-chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="Revenue growth y/y (bars, %) and share price at each report (line)">`;
    g += `<line x1="${L}" x2="${W - R}" y1="${yv(0)}" y2="${yv(0)}" stroke="#c9d0d6"/>`;
    s.forEach((x, i) => {
      const v = yy[i], y0 = yv(0), y1 = yv(v), xx = L + i * bw + bw * .15, inf = infl[x.period];
      g += `<rect x="${xx}" y="${Math.min(y0, y1)}" width="${bw * .7}" height="${Math.abs(y1 - y0) || 1}" fill="${v >= 0 ? '#7fb8a0' : '#d99a93'}"><title>${esc(x.period)}: revenue ${v.toFixed(1)}% y/y</title></rect>`;
      if (inf) g += `<text x="${xx + bw * .35}" y="${T - 6}" font-size="12" text-anchor="middle" fill="${inf.type === 'acceleration' ? '#1f7a4d' : '#b0352b'}">${inf.type === 'acceleration' ? '▲' : '▼'}</text>`;
      if (i % Math.ceil(n / 12) === 0) g += `<text x="${xx + bw * .35}" y="${H - 14}" font-size="10" text-anchor="middle" fill="#6b7480">${esc(x.period)}</text>`;
    });
    if (pv.length > 1) { let d = ''; s.forEach((x, i) => { if (px[i] == null) return; d += (d ? 'L' : 'M') + (L + i * bw + bw / 2) + ',' + yp(px[i]); }); g += `<path d="${d}" fill="none" stroke="#0e5e6f" stroke-width="2"/>`; }
    g += `<text x="4" y="12" font-size="10" fill="#6b7480">rev y/y %</text><text x="${W - 4}" y="12" font-size="10" text-anchor="end" fill="#0e5e6f">price at report (${esc(doc.price_ccy || 'local ccy')})</text>`;
    g += `<text x="4" y="${yv(hi) + 10}" font-size="10" fill="#6b7480">${hi.toFixed(0)}%</text><text x="4" y="${yv(lo)}" font-size="10" fill="#6b7480">${lo.toFixed(0)}%</text>`;
    if (pv.length) g += `<text x="${W - 4}" y="${yp(phi) + 10}" font-size="10" text-anchor="end" fill="#0e5e6f">${num(phi, 0)}</text><text x="${W - 4}" y="${yp(plo)}" font-size="10" text-anchor="end" fill="#0e5e6f">${num(plo, 0)}</text>`;
    return g + '</svg><p class="li-meta">Bars: revenue growth, % y/y, reported quarters (▲ acceleration, ▼ deceleration start). Line: share price on the report date.</p>';
  }
  function inflTable(doc) {
    const a = doc.inflections || []; if (!a.length) return '<p class="sub">No inflection of 5+ pts y/y over 2+ quarters in the history read.</p>';
    return `<table class="li-tbl"><thead><tr><th>Inflection</th><th>First quarter</th><th>Reported</th><th>Revenue y/y, from → to (%)</th><th>Stock turned</th><th>Price at stock turn</th><th>Price at report</th><th>Stock lead (months, + = stock first)</th><th>What the stock did</th></tr></thead><tbody>${a.map(i => `<tr>
      <td class="${typCls(i.type)}">${i.type === 'acceleration' ? '▲' : '▼'} ${esc(i.type)}</td><td>${esc(i.first_period)}</td><td>${esc(i.report_date)}</td>
      <td class="n">${pct(i.rev_yy_from)} → ${pct(i.rev_yy_to)}</td><td>${esc(i.stock_turn_date || 'n/a')}</td><td class="n">${num(i.stock_turn_price, 2)}</td><td class="n">${num(i.price_at_report, 2)}</td>
      <td class="n">${i.stock_lead_months == null ? 'n/a' : num(i.stock_lead_months, 1)}</td><td>${esc(i.stock_move_note || '')}</td></tr>`).join('')}</tbody></table>`;
  }
  function indTable(rows, withCo) {
    if (!rows.length) return '<p class="sub">Nothing matches these filters.</p>';
    const [k, dir] = S.sort;
    rows = rows.slice().sort((a, b) => { const x = a[k], y = b[k]; if (x == null) return 1; if (y == null) return -1; return (x > y ? 1 : x < y ? -1 : 0) * dir; });
    const th = (key, lab) => `<th data-lisort="${key}">${lab}${k === key ? (dir > 0 ? ' ▲' : ' ▼') : ''}</th>`;
    return `<table class="li-tbl"><thead><tr>${withCo ? th('_co', 'Company') : ''}${th('name', 'Indicator')}${th('class', 'Type')}${th('lead_quarters', 'Lead (quarters)')}${th('hit_rate', 'Hit rate')}${th('source', 'Source')}<th>Basis / units</th><th>Evidence</th></tr></thead><tbody>${rows.map(r => `<tr>
      ${withCo ? `<td><a href="#stocks/${esc(r._key)}/leadind">${esc(r._co)}</a></td>` : ''}<td>${esc(r.name)}</td><td>${clsChip(r.class)}</td><td class="n">${r.lead_quarters == null ? 'n/a' : esc(r.lead_quarters)}</td>
      <td>${esc(r.hit_rate || 'n/a')}</td><td>${esc(r.source || '')}${r.untested ? ' (untested)' : ''}</td><td>${esc(r.unit_basis || '')}</td><td>${esc(r.evidence || '')}</td></tr>`).join('')}</tbody></table>`;
  }
  function dpList(doc, withCo) {
    const sb = doc.supabase || {}, a = (sb.datapoints || []);
    if (!a.length) return '<p class="sub">No Supabase datapoint inside the test window pointed at the inflection before it was reported.</p>';
    return a.map(d => `<div class="dp li-dp" data-dp="1"><span class="li-meta">${esc(d.event_date)} · ${esc(d.source || '')} · ${clsChip(d.class)}${d.lead_weeks != null ? ' · ' + esc(d.lead_weeks) + ' weeks before the print' : ''}${withCo ? ' · ' + esc(withCo) : ''}</span><br><span class="${dirCls(d.direction)}">${esc(d.text)}</span> <span class="li-meta">SB ${esc(d.sb)}</span></div>`).join('');
  }
  function wireSort(host, rerender) { host.querySelectorAll('[data-lisort]').forEach(th => th.addEventListener('click', () => { const k = th.dataset.lisort; S.sort = [k, S.sort[0] === k ? -S.sort[1] : -1]; rerender(); })); }

  /* ---------- per-company sub-tab ---------- */
  function keyOf(cur) { return String(cur.key || cur.t || '').replace(/\s+/g, '-'); }
  function findDoc(cur) {
    const c = [keyOf(cur), String(cur.t || '').replace(/\s+/g, '-'), String(cur.bbg || '').replace(/\s+/g, '-'), String(cur.bbg || '').split(' ')[0]].filter(Boolean);
    const U = x => String(x || '').toUpperCase().replace(/\s+/g, '-');
    for (const k of c) { if (S.docs[k]) return S.docs[k]; const u = Object.keys(S.docs).find(x => U(x) === U(k)); if (u) return S.docs[u]; }
    for (const k of c) { const d = Object.values(S.docs).find(x => (x.aliases || []).some(a => U(a) === U(k))); if (d) return d; }
    return null;
  }
  let stockHost = null, stockCur = null;
  function paintStock() {
    if (!stockHost || !document.body.contains(stockHost)) return;
    css();
    if (!S.loaded) { stockHost.innerHTML = `<section class="panel"><p class="sub">${esc(S.err || 'Loading leading indicators…')}</p></section>`; return; }
    const doc = findDoc(stockCur);
    if (!doc) { stockHost.innerHTML = `<section class="panel"><div class="panel-h"><h2>Leading indicators · ${esc(stockCur.t || stockCur.key)}</h2></div><p class="sub">Not studied yet. Tier 1 is done first, then Tier 2; ask Claude to "run leading indicators on ${esc(stockCur.t || stockCur.key)}".</p></section>`; return; }
    const m = doc.model || {}, ind = (doc.indicators || []);
    const lead = ind.filter(x => x.class === 'leading'), co = ind.filter(x => x.class === 'coincident'), rest = ind.filter(x => x.class !== 'leading' && x.class !== 'coincident');
    const sb = doc.supabase || {}, bt = sb.led_by_type || {};
    stockHost.innerHTML = `<div class="li-wrap"><section class="panel"><div class="panel-h"><h2>Leading indicators · ${esc(doc.company || doc.ticker)}</h2><span class="sub">As of ${esc(doc.generated || '')} · refreshed after each earnings season (1 Mar, 1 Jun, 1 Sep, 1 Dec) with a mid-quarter data check (12 Jan, Apr, Jul, Oct)</span></div>
      <div class="li-call"><b>Could we have caught it?</b> ${esc(doc.caught || 'n/a')}</div>
      ${(doc.read || []).length ? '<ul>' + doc.read.map(r => `<li>${esc(r)}</li>`).join('') + '</ul>' : ''}
      <p class="li-meta">Model: ${esc(m.source || '')}${m.file ? ' · ' + (m.web_url ? `<a href="${esc(m.web_url)}" target="_blank" rel="noopener">${esc(m.file)}</a>` : esc(m.file)) : ''}${m.modified ? ' · last saved ' + esc(m.modified) : ''} · revenue line: ${esc(m.revenue_line || 'n/a')}${m.notes ? ' · ' + esc(m.notes) : ''}</p></section>
      <section class="panel"><div class="panel-h"><h2>Revenue growth and the stock</h2></div>${chart(doc)}${inflTable(doc)}</section>
      <section class="panel"><div class="panel-h"><h2>Leading indicators (${lead.length})</h2><span class="sub">Turned before revenue growth did</span></div>${indTable(lead.map(x => ({ ...x, class: x.class })), false)}</section>
      <section class="panel"><div class="panel-h"><h2>Coincident indicators (${co.length})</h2><span class="sub">Turned in the same quarter</span></div>${indTable(co, false)}</section>
      ${rest.length ? `<section class="panel"><div class="panel-h"><h2>Lagging or not useful (${rest.length})</h2></div>${indTable(rest, false)}</section>` : ''}
      <section class="panel"><div class="panel-h"><h2>Supabase datapoints that led or coincided</h2><span class="sub">${esc(sb.window || '')} · ${esc(sb.n_checked || 0)} datapoints checked · led by type: ${Object.entries(bt).filter(([, v]) => v).map(([k, v]) => esc(k) + ' ' + esc(v)).join(', ') || 'none'}</span></div>${dpList(doc)}</section>
      ${(doc.gaps || []).length ? `<section class="panel"><div class="panel-h"><h2>Gaps</h2></div><ul>${doc.gaps.map(g => `<li>${esc(g)}</li>`).join('')}</ul></section>` : ''}</div>`;
    wireSort(stockHost, paintStock);
  }
  window.__liView = function (cur, el) {
    stockCur = cur; const mode = stockMode();
    el.innerHTML = `<div class="li-sec" data-lisw="1"><button data-lim="sig" class="${mode === 'sig' ? 'on' : ''}">Stock signals backtest</button><button data-lim="fund" class="${mode === 'fund' ? 'on' : ''}">Fundamental leading indicators</button></div><div data-liin="1"></div>`;
    const inner = el.querySelector('[data-liin]');
    el.querySelectorAll('[data-lim]').forEach(b => b.addEventListener('click', () => { try { localStorage.setItem('td-li-stock', b.dataset.lim); } catch (e) {} window.__liView(cur, el); }));
    if (mode === 'sig') { stockHost = null; inner.innerHTML = '<section class="panel"><p class="sub">Loading the stock-signal backtest…</p></section>'; whenBt(() => window.__btView(keyOf(cur), inner)); }
    else { stockHost = inner; paintStock(); load(); }
  };

  /* ---------- top tab ---------- */
  function install() {
    const nav = document.querySelector('nav.tabs');
    if (nav && !nav.querySelector('a[href="#' + KEY + '"]')) {
      const a = document.createElement('a'); a.href = '#' + KEY; a.textContent = 'Leading indicators';
      const after = nav.querySelector('a[href="#stocks"]'); after ? after.after(a) : nav.appendChild(a);
    }
    let v = document.getElementById('v-' + KEY);
    if (!v) { v = document.createElement('div'); v.className = 'view'; v.dataset.view = KEY; v.id = 'v-' + KEY; (document.querySelector('main') || document.body).appendChild(v); }
    return v;
  }
  function allInd() { const out = []; Object.entries(S.docs).forEach(([k, d]) => (d.indicators || []).forEach(x => out.push({ ...x, _key: k, _co: d.company || d.ticker, _sector: d.sector || '', _tier: String(d.tier || 1) }))); return out; }
  function filt(rows) {
    const f = S.f, q = f.q.toLowerCase();
    return rows.filter(r => (f.tier === 'All' || r._tier === f.tier) && (f.sector === 'All' || r._sector === f.sector) && (f.src === 'All' || (r.source || '') === f.src) && (!q || JSON.stringify(r).toLowerCase().includes(q)));
  }
  function filters(rows) {
    const secs = ['All', ...new Set(Object.values(S.docs).map(d => d.sector || '').filter(Boolean))].sort(), srcs = ['All', ...new Set(rows.map(r => r.source || '').filter(Boolean))];
    return `<div class="li-filters"><input id="li-q" placeholder="Search indicator, company, evidence" value="${esc(S.f.q)}" size="32">
      <label>Tier <select id="li-tier">${['All', '1', '2'].map(s => `<option ${s === S.f.tier ? 'selected' : ''}>${s}</option>`).join('')}</select></label>
      <label>Sector <select id="li-sector">${secs.map(s => `<option ${s === S.f.sector ? 'selected' : ''}>${esc(s)}</option>`).join('')}</select></label>
      <label>Source <select id="li-src">${srcs.map(s => `<option ${s === S.f.src ? 'selected' : ''}>${esc(s)}</option>`).join('')}</select></label></div>`;
  }
  function wireFilters(host) {
    const q = host.querySelector('#li-q'); if (q) q.addEventListener('input', () => { S.f.q = q.value; clearTimeout(S.qt); S.qt = setTimeout(() => { paintTop(); const n = document.getElementById('li-q'); if (n) { n.focus(); n.setSelectionRange(n.value.length, n.value.length); } }, 250); });
    [['li-tier', 'tier'], ['li-sector', 'sector'], ['li-src', 'src']].forEach(([id, k]) => { const el = host.querySelector('#' + id); if (el) el.addEventListener('change', () => { S.f[k] = el.value; paintTop(); }); });
  }
  function overview() {
    const docs = Object.entries(S.docs).filter(([k, d]) => (S.f.tier === 'All' || String(d.tier || 1) === S.f.tier) && (S.f.sector === 'All' || (d.sector || '') === S.f.sector)).sort((a, b) => (a[1].sector || '').localeCompare(b[1].sector || '') || a[0].localeCompare(b[0]));
    const ind = allInd(), nl = ind.filter(x => x.class === 'leading').length, nc = ind.filter(x => x.class === 'coincident').length;
    const ov = S.ov || {};
    return `<div class="li-grid"><div class="li-kpi">Companies studied<b>${docs.length}</b></div><div class="li-kpi">Leading indicators found<b>${nl}</b></div><div class="li-kpi">Coincident indicators found<b>${nc}</b></div><div class="li-kpi">Supabase datapoints that led<b>${docs.reduce((s, [, d]) => s + ((d.supabase || {}).datapoints || []).filter(x => x.class === 'leading').length, 0)}</b></div></div>
      ${(ov.summary || []).length ? '<div class="li-call"><b>What worked across names</b><ul>' + ov.summary.map(x => `<li>${esc(x)}</li>`).join('') + '</ul></div>' : ''}
      <table class="li-tbl"><thead><tr><th>Company</th><th>Sector</th><th>Latest inflection</th><th>Revenue y/y, from → to (%)</th><th>Best leading indicator</th><th>Lead (quarters)</th><th>Stock vs fundamentals (months, + = stock first)</th><th>Could we have caught it?</th></tr></thead><tbody>${docs.map(([k, d]) => {
        const inf = (d.inflections || []).slice(-1)[0] || {}, best = (d.indicators || []).filter(x => x.class === 'leading').sort((a, b) => (b.lead_quarters || 0) - (a.lead_quarters || 0))[0] || {};
        return `<tr><td><a href="#stocks/${esc(k)}/leadind">${esc(d.company || k)}</a></td><td>${esc(d.sector || '')}</td><td class="${typCls(inf.type)}">${inf.type ? (inf.type === 'acceleration' ? '▲ ' : '▼ ') + esc(inf.first_period) + ' (' + esc(inf.report_date) + ')' : 'none found'}</td>
          <td class="n">${inf.type ? pct(inf.rev_yy_from) + ' → ' + pct(inf.rev_yy_to) : ''}</td><td>${esc(best.name || 'none found')}</td><td class="n">${best.lead_quarters == null ? '' : esc(best.lead_quarters)}</td><td class="n">${inf.stock_lead_months == null ? 'n/a' : num(inf.stock_lead_months, 1)}</td><td>${esc(d.caught || '')}</td></tr>`;
      }).join('')}</tbody></table>`;
  }
  function datasets() {
    const ov = S.ov || {}, a = ov.datasets || [];
    if (!a.length) return '<p class="sub">Ade’s dataset review has not loaded.</p>';
    return `${(ov.ds_summary || []).length ? '<div class="li-call"><b>Ade’s datasets: what’s most predictive</b><ul>' + ov.ds_summary.map(x => `<li>${esc(x)}</li>`).join('') + '</ul></div>' : ''}
      <p class="li-meta">Source: Data Notes › Datasets (Reference) in Notion, Ade’s ratings 1–10, read ${esc(ov.generated || '')}.</p>
      <table class="li-tbl"><thead><tr><th>Dataset</th><th>Ade rating (1–10)</th><th>What it measures</th><th>Coverage</th><th>Cadence / lag</th><th>History from</th><th>Last published</th><th>Next expected</th><th>Leading or coincident</th><th>Predictive evidence</th><th>Status</th></tr></thead><tbody>${a.slice().sort((x, y) => (y.ade_rating || 0) - (x.ade_rating || 0)).map(d => `<tr>
        <td>${d.url ? `<a href="${esc(d.url)}" target="_blank" rel="noopener">${esc(d.name)}</a>` : esc(d.name)}${d.vendor && d.vendor !== d.name ? ' · ' + esc(d.vendor) : ''}</td><td class="n">${d.ade_rating == null ? 'n/a' : esc(d.ade_rating)}</td><td>${esc(d.measures || '')}</td><td>${esc((d.coverage || []).join(', '))}</td>
        <td>${esc(d.cadence || '')}${d.lag ? ' / ' + esc(d.lag) : ''}</td><td>${esc(d.history_from || '')}</td><td>${esc(d.last_published || 'n/a')}</td><td>${esc(d.next_expected || 'n/a')}</td><td>${clsChip(d.lead_or_coincident)}</td><td>${esc(d.predictive_evidence || '')}</td><td>${esc(d.status || '')}${d.usable ? ' · usable: ' + esc(d.usable) : ''}</td></tr>`).join('')}</tbody></table>
      ${(ov.ds_conflicts || []).length ? '<h3>Where Ade’s Notion database and pages disagree</h3><ul>' + ov.ds_conflicts.map(c => `<li class="dp" data-dp="1">${esc(typeof c === 'string' ? c : (c.dataset ? c.dataset + ': ' + (c.field || '') + ' is ' + (c.db ?? 'blank') + ' in the database, ' + (c.page ?? 'blank') + ' on the page' + (c.note ? ' (' + c.note + ')' : '') : Object.values(c).filter(v => typeof v !== 'object').join(' · ')))}</li>`).join('') + '</ul>' : ''}`;
  }
  function sbTab() {
    const tot = {}; let rows = [];
    Object.entries(S.docs).forEach(([k, d]) => { const sb = d.supabase || {}; Object.entries(sb.led_by_type || {}).forEach(([t, v]) => { tot[t] = (tot[t] || 0) + (+v || 0); }); (sb.datapoints || []).forEach(x => rows.push({ ...x, _co: d.company || k })); });
    rows = rows.filter(r => S.f.cls === 'All' || r.class === S.f.cls).sort((a, b) => String(b.event_date).localeCompare(String(a.event_date)));
    return `<p class="li-meta">Supabase research_evidence (project hftouzahniiwigcchvje), tested only where history covers the inflection (mostly 2024 onward).</p>
      <div class="li-grid">${Object.entries(tot).sort((a, b) => b[1] - a[1]).map(([t, v]) => `<div class="li-kpi">${esc(t)} datapoints that led<b>${v}</b></div>`).join('') || '<p class="sub">No datapoint type led in the windows tested.</p>'}</div>
      <div class="li-filters"><label>Type <select id="li-cls">${['All', 'leading', 'coincident'].map(s => `<option ${s === S.f.cls ? 'selected' : ''}>${s}</option>`).join('')}</select></label></div>
      ${rows.map(d => `<div class="dp li-dp" data-dp="1"><span class="li-meta">${esc(d.event_date)} · ${esc(d._co)} · ${esc(d.source || '')} · ${clsChip(d.class)}${d.lead_weeks != null ? ' · ' + esc(d.lead_weeks) + ' weeks before the print' : ''}</span><br><span class="${dirCls(d.direction)}">${esc(d.text)}</span> <span class="li-meta">SB ${esc(d.sb)}</span></div>`).join('') || '<p class="sub">None.</p>'}`;
  }
  function method() {
    return `<ul><li><b>Inflection:</b> revenue growth (y/y, reported quarters) turns by 5+ pts over 2+ quarters; the segment that matters is checked too (data center, HBM, product revenue).</li>
      <li><b>Leading:</b> the indicator turned in an earlier reported quarter; lead is in quarters, hit rate counts the inflections where it worked. <b>Coincident:</b> turned in the same quarter. <b>Lagging:</b> turned after.</li>
      <li><b>Stock:</b> FactSet prices; stock lead = months between the stock’s own turn and the report date that first showed the fundamental turn (+ means the stock moved first).</li>
      <li><b>Sources:</b> latest SRS model per company (SharePoint, file and date on each page), Visible Alpha where no model exists, FactSet prices, Supabase research_evidence and meta_signals, Ade’s Datasets (Notion Data Notes) and the SRS AI hub (apps.srsinvest.com/ai).</li>
      <li><b>Refresh:</b> two scheduled tasks: after each earnings season (1 Mar, 1 Jun, 1 Sep, 1 Dec) the models are re-read; mid-quarter (12 Jan, Apr, Jul, Oct) the leading indicators and new Supabase datapoints are checked for a change in direction. Tier 1 done 2026-12-08; Tier 2 being added in waves.</li></ul>`;
  }
  function paintTop() {
    const v = document.getElementById('v-' + KEY); if (!v || !v.classList.contains('on')) return; css();
    let host = v.querySelector('.li-top'); if (!host) { host = document.createElement('div'); host.className = 'li-top'; v.appendChild(host); }
    if (!S.loaded) { host.innerHTML = `<section class="panel"><div class="panel-h"><h2>Leading and coincident indicators</h2></div><p class="sub">${esc(S.err || 'Loading…')}</p></section>`; return; }
    const secs = [['overview', 'Overview'], ['leading', 'Leading indicators'], ['coincident', 'Coincident indicators'], ['supabase', 'Supabase datapoints'], ['datasets', 'Datasets (Ade)'], ['signals', 'Stock signals backtest'], ['method', 'Method & sources']];
    let body = '';
    if (S.sec === 'overview') body = overview();
    else if (S.sec === 'leading' || S.sec === 'coincident') { const rows = allInd().filter(x => x.class === S.sec); body = filters(rows) + indTable(filt(rows), true); }
    else if (S.sec === 'supabase') body = sbTab();
    else if (S.sec === 'datasets') body = datasets();
    else if (S.sec === 'signals') body = '<div data-bttop="1"><p class="sub">Loading the stock-signal backtest…</p></div>';
    else body = method();
    host.innerHTML = `<div class="li-wrap"><section class="panel"><div class="panel-h"><h2>Leading and coincident indicators</h2><span class="sub">Which datapoints turned before revenue growth did · Tier 1 · as of ${esc((S.ov || {}).generated || '')}</span></div>
      <div class="li-sec">${secs.map(([k, l]) => `<button data-lisec="${k}" class="${k === S.sec ? 'on' : ''}">${l}</button>`).join('')}</div>${body}</section></div>`;
    host.querySelectorAll('[data-lisec]').forEach(b => b.addEventListener('click', () => { S.sec = b.dataset.lisec; save(); paintTop(); }));
    const c = host.querySelector('#li-cls'); if (c) c.addEventListener('change', () => { S.f.cls = c.value; paintTop(); });
    wireFilters(host); wireSort(host, paintTop);
    const bt = host.querySelector('[data-bttop]'); if (bt) whenBt(() => window.__btTop(bt));
  }
  function paintAll() { paintTop(); paintStock(); }
  function route() {
    const view = install(), h = (location.hash || '').slice(1).split('/');
    if (h[0] === KEY) {
      document.querySelectorAll('.view').forEach(el => el.classList.toggle('on', el === view));
      document.querySelectorAll('nav.tabs a').forEach(a => { if (a.getAttribute('href') === '#' + KEY) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); });
      load(); paintTop();
    }
  }
  /* per-company sub-tab without editing index.html: add a "Leading indicators" link next to the Stocks sub-tabs and,
     on #stocks/<key>/leadind, take over #sk-body (same approach as meta-tab's injectStock). */
  function injectStock() {
    const h = (location.hash || '').slice(1).split('/'); if (h[0] !== 'stocks' || !h[1]) return;
    const key = decodeURIComponent(h[1]), sub = h[2] || '', body = document.getElementById('sk-body'); if (!body) return;
    const vs = document.getElementById('v-stocks') || document;
    let link = vs.querySelector('a[data-li-link]');
    if (!link || link.dataset.liLink !== key) {
      if (link) link.remove();
      const sibs = [...vs.querySelectorAll('a[href^="#stocks/"]')].filter(a => (a.getAttribute('href') || '').split('/').length >= 3 && decodeURIComponent((a.getAttribute('href') || '').split('/')[1]) === key);
      const a = document.createElement('a'); a.href = '#stocks/' + encodeURIComponent(key) + '/leadind'; a.textContent = 'Leading indicators'; a.dataset.liLink = key;
      if (sibs.length) { const last = sibs[sibs.length - 1]; a.className = last.className; last.after(a); }
      else { const bar = document.createElement('div'); bar.className = 'li-sec'; bar.dataset.liBar = key; a.className = 'chip'; bar.appendChild(a); const old = vs.querySelector('[data-li-bar]'); if (old) old.remove(); body.insertAdjacentElement('beforebegin', bar); }
    }
    link = vs.querySelector('a[data-li-link]');
    if (link) { if (sub === 'leadind') link.setAttribute('aria-current', 'page'); else link.removeAttribute('aria-current'); }
    if (sub !== 'leadind') return;
    if (body.dataset.li === key && body.querySelector('.li-wrap, .panel')) return;
    vs.querySelectorAll('a[href^="#stocks/"][aria-current]').forEach(x => { if (x !== link) x.removeAttribute('aria-current'); });
    body.dataset.li = key;
    window.__liView({ key, t: key.replace(/-/g, ' ') }, body);
  }
  const skObs = new MutationObserver(() => { clearTimeout(S.skT); S.skT = setTimeout(() => { const b = document.getElementById('sk-body'); if (b && !(location.hash || '').includes('/leadind')) delete b.dataset.li; injectStock(); }, 60); });
  function watchStocks() { const vs = document.getElementById('v-stocks'); if (vs && !vs.dataset.liObs) { vs.dataset.liObs = '1'; skObs.observe(vs, { childList: true, subtree: true }); } }
  window.__renderLeadInd = () => { load(); paintAll(); };
  window.addEventListener('hashchange', () => setTimeout(() => { watchStocks(); const b = document.getElementById('sk-body'); if (b) delete b.dataset.li; injectStock(); }, 30));
  setTimeout(() => { watchStocks(); injectStock(); }, 500);
  window.addEventListener('hashchange', () => setTimeout(route, 0));
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', () => setTimeout(route, 0)); else setTimeout(route, 0);
})();

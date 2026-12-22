/* forecast-tab v1.1 (Bobby, 2026-12-21; 2026-12-22 adds the Funding gap section and the site-by-site schedule under By state): "Forecast" top tab = Claude's own forecast of the AI build, separate from Rebecca's model.
   Capex by operator, accelerator dollars by vendor, units and GW of chip demand, land/power/shell by operator and US state,
   chips vs homes, GPU rental prices by family and install-base blend, DRAM/HBM/NAND demand vs supply. 4Q26, 2027, 2028, 2029.
   Data: page db forecast/latest (written by the ai-forecast skill), fallback fc/forecast.json. Datapoints behind each driver
   render as .li rows with SB ids so rg.js (ratings, Read) and src.js (Source) attach. Refreshed weekly by the "AI forecast (weekly)" task. */
(function () {
  if (window.__fcTab) return; window.__fcTab = 1;
  const KEY = 'forecast';
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const md = s => esc(s).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>');
  const S = { alt: {}, doc: null, err: '', sec: 'sum', rng: false, cmp: true, open: new Set(), op: 'All', loaded: false };
  try { const s = JSON.parse(localStorage.getItem('td-fc') || '{}'); if (s.sec) S.sec = s.sec; if (s.rng != null) S.rng = s.rng; if (s.cmp != null) S.cmp = s.cmp; } catch (e) {}
  const save = () => { try { localStorage.setItem('td-fc', JSON.stringify({ sec: S.sec, rng: S.rng, cmp: S.cmp })); } catch (e) {} };
  const dots = r => r >= 2 ? '🟢🟢 ' : r === 1 ? '🟢 ' : r === -1 ? '🔴 ' : r <= -2 ? '🔴🔴 ' : '';
  const fmt = (v, r) => {
    if (v == null || v === '' || isNaN(+v)) return '–';
    if (r && r.pct) return (+v * 100).toFixed(0) + '%';
    const d = r && r.d != null ? r.d : (Math.abs(v) >= 100 ? 0 : Math.abs(v) >= 10 ? 1 : 2);
    return (+v).toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d });
  };
  const SECS = [['sum', 'Summary'], ['capex', 'Capex'], ['accel', 'GPU & ASIC $'], ['units', 'Units & GW'], ['lps', 'Land, power, shell'], ['states', 'By state'], ['gap', 'Chips vs homes'], ['fund', 'Funding gap'], ['rent', 'GPU rental'], ['dram', 'DRAM & HBM'], ['nand', 'NAND'], ['method', 'Method & log']];

  function load() {
    if (S.loaded) return; S.loaded = true;
    const fb = () => fetch('fc/forecast.json').then(r => r.json()).then(d => { if (!S.doc) { S.doc = d; paint(); } }).catch(() => { if (!S.doc) { S.err = 'Could not load the forecast.'; paint(); } });
    (async () => {
      try {
        const db = window.claude && window.claude.use ? await window.claude.use('db') : null; if (!db) throw 0;
        const t = setTimeout(fb, 8000);
        db.collection('forecast').doc('latest').onSnapshot(sn => { clearTimeout(t); if (sn && sn.exists) { S.doc = JSON.parse(JSON.stringify(sn.data())); paint(); } else fb(); }, () => { clearTimeout(t); fb(); });
      } catch (e) { fb(); }
    })();
  }
  function install() {
    const nav = document.querySelector('nav.tabs');
    if (nav && !nav.querySelector('a[href="#' + KEY + '"]')) {
      const a = document.createElement('a'); a.href = '#' + KEY; a.textContent = 'Forecast';
      const after = nav.querySelector('a[href="#today"]') || nav.firstElementChild; after ? after.after(a) : nav.appendChild(a);
    }
    let v = document.getElementById('v-' + KEY);
    if (!v) { v = document.createElement('div'); v.className = 'view'; v.dataset.view = KEY; v.id = 'v-' + KEY; (document.querySelector('main') || document.body).appendChild(v); }
    return v;
  }
  function css() {
    if (document.getElementById('fc-css')) return;
    const s = document.createElement('style'); s.id = 'fc-css';
    s.textContent = '.fc-nav{display:flex;flex-wrap:wrap;gap:6px;position:sticky;top:0;z-index:3;background:var(--bg,#fff);padding:6px 0}.fc-nav a{padding:4px 10px;border:1px solid var(--rule,#e5e7eb);border-radius:999px;text-decoration:none;font-size:13px}.fc-nav a[aria-current]{background:var(--ink,#111);color:var(--bg,#fff)}' +
      '.fc-t{border-collapse:collapse;width:100%;font-size:13px}.fc-t th,.fc-t td{padding:5px 8px;border-bottom:1px solid var(--rule,#e5e7eb);text-align:right;white-space:nowrap;vertical-align:top}.fc-t th:first-child,.fc-t td:first-child{text-align:left;white-space:normal;position:sticky;left:0;background:var(--bg,#fff)}.fc-t thead th{position:sticky;top:0;background:var(--bg,#fff);z-index:2}' +
      '.fc-t tr.tot td{font-weight:700;border-top:2px solid var(--rule,#e5e7eb)}.fc-t tr.sub td:first-child{padding-left:20px}.fc-t tr.chk td,.fc-t tr.memo td{color:var(--muted,#6b7280);font-size:12px}.fc-t tr.cmp td{color:var(--muted,#6b7280);font-size:11.5px;border-bottom:0;padding-top:0}' +
      '.fc-t tr.row{cursor:pointer}.fc-t tr.row:hover td{background:color-mix(in srgb,var(--muted,#6b7280) 6%,transparent)}.fc-rg{display:block;font-size:10.5px;color:var(--muted,#6b7280)}.fc-why td{background:color-mix(in srgb,var(--muted,#6b7280) 5%,transparent);text-align:left!important;white-space:normal!important}' +
      '.fc-why .li{padding:4px 0}.fc-scroll{overflow-x:auto}.fc-bul li{margin:6px 0;line-height:1.45}.fc-tg{margin-left:10px;font-size:13px;white-space:nowrap}.fc-how{border:1px solid var(--rule,#e5e7eb);border-radius:8px;padding:8px 10px;margin:4px 0 12px}.fc-how-h{display:flex;gap:8px;align-items:center}.fc-alt{font-size:11.5px;padding:1px 8px;border:1px solid var(--rule,#e5e7eb);border-radius:999px;background:none;cursor:pointer}.fc-step{display:flex;justify-content:space-between;gap:12px;padding:4px 0;border-bottom:1px solid var(--rule,#e5e7eb);font-size:13px}.fc-step>span:last-child{white-space:nowrap;min-width:70px;text-align:right}.fc-step.tot{font-weight:700;border-top:2px solid var(--rule,#e5e7eb)}.fc-step.ref{color:var(--muted,#6b7280)}.fc-conf{font-size:10.5px;padding:1px 6px;border-radius:999px;border:1px solid var(--rule,#e5e7eb)}';
    document.head.appendChild(s);
  }
  const vsCell = (c, s) => { if (c == null || s == null || !s) return '<td class="sub">–</td>'; const p = c / s - 1; return `<td class="mono ${p > 0.005 ? 'c-pos' : p < -0.005 ? 'c-neg' : ''}">${(p > 0 ? '+' : '') + (p * 100).toFixed(0)}%</td>`; };
  function dpList(ids) {
    const D = (S.doc.dps || {});
    if (!ids || !ids.length) return '<p class="sub">No single datapoint drives this; it is a judgment set from the totals.</p>';
    return '<div class="list">' + ids.map(i => { const x = D[String(i)]; if (!x) return `<div class="li"><div class="body">SB #${esc(i)}</div></div>`;
      return `<div class="li"><div class="body">${x.t ? '<b>' + esc(x.t) + '</b> ' : ''}${esc(x.x)} <span class="sub">${esc(x.s || '')} · ${esc(x.d)}</span> <span class="sub mono">SB #${esc(i)}</span></div></div>`; }).join('') + '</div>';
  }
  function table(sec) {
    const P = S.doc.periods; const hasSt = sec.rows.some(r => r.street && r.street.some(x => x != null));
    let h = `<div class="fc-scroll"><table class="fc-t"><thead><tr><th>${esc(sec.t)} <span class="sub">(${esc(sec.u)})</span></th>${P.map(p => `<th>${p}</th>`).join('')}${hasSt && S.cmp ? '<th>vs Street 2027</th><th>vs Street 2028</th>' : ''}</tr></thead><tbody>`;
    sec.rows.forEach(r => {
      if (!r.v) return;
      const k = r.k || 'row', id = r.id, can = !!(r.why || (r.src && r.src.length) || r.note);
      h += `<tr class="${k === 'row' ? 'row' : k}${can ? ' row' : ''}" data-fcr="${esc(id)}"><td>${can ? (S.open.has(id) ? '▾ ' : '▸ ') : ''}${esc(r.l)} <span class="sub">${esc(r.u || '')}</span>${r.conf ? ` <span class="fc-conf">${esc(r.conf)}</span>` : ''}${r.now != null ? ` <span class="sub">now $${fmt(r.now, { d: 2 })}</span>` : ''}</td>` +
        P.map((p, i) => `<td class="mono">${fmt(r.v[i], r)}${S.rng && r.lo && r.hi && r.lo[i] != null ? `<span class="fc-rg">${fmt(r.lo[i], r)}–${fmt(r.hi[i], r)}</span>` : ''}</td>`).join('') +
        (hasSt && S.cmp ? (r.street ? vsCell(r.v[1], r.street[1]) + vsCell(r.v[2], r.street[2]) : '<td></td><td></td>') : '') + '</tr>';
      if (S.cmp && r.street && r.street.some(x => x != null)) h += `<tr class="cmp"><td>${esc(r.street_l || 'Street (FactSet / Visible Alpha consensus)')}</td>${P.map((p, i) => `<td class="mono">${fmt(r.street[i], r)}</td>`).join('')}${hasSt ? '<td></td><td></td>' : ''}</tr>`;
      if (S.cmp && r.reb && r.reb.some(x => x != null)) h += `<tr class="cmp"><td>${esc(r.reb_l || "Rebecca's model")}</td>${P.map((p, i) => `<td class="mono">${fmt(r.reb[i], r)}</td>`).join('')}${hasSt ? '<td></td><td></td>' : ''}</tr>`;
      if (can && S.open.has(id)) h += `<tr class="fc-why"><td colspan="${P.length + 1 + (hasSt && S.cmp ? 2 : 0)}">${r.why ? `<p style="margin:2px 0 6px"><b>Why:</b> ${esc(r.why)}</p>` : ''}${r.note ? `<p class="sub" style="margin:2px 0 6px">${esc(r.note)}</p>` : ''}${r.us_share != null ? `<p class="sub" style="margin:2px 0 6px">US share of this operator's adds: ${(r.us_share * 100).toFixed(0)}%</p>` : ''}${r.src ? dpList(r.src) : ''}</td></tr>`;
    });
    return h + '</tbody></table></div>';
  }
  function howBox(h, key) {
    if (!h || !h.steps) return '';
    const useAlt = S.alt[key] && h.alt; const steps = useAlt ? h.alt.steps : h.steps; const p = useAlt ? h.alt.p : h.p;
    const sv = (st) => st.v == null ? '' : (st.d ? ((st.v > 0 ? '+' : st.v < 0 ? '−' : '') + fmt(Math.abs(st.v))) : fmt(st.v));
    const cls = (st) => st.d ? (st.v > 0.005 ? 'c-pos' : st.v < -0.005 ? 'c-neg' : '') : '';
    return `<div class="fc-how"><div class="fc-how-h"><b>How we got here${p ? ' (' + esc(p) + ')' : ''}</b>${h.alt ? ` <button type="button" class="fc-alt" data-fcalt="${esc(key)}">show ${esc(useAlt ? h.p : h.alt.p)}</button>` : ''}</div><p class="sub" style="margin:2px 0 6px">${esc(h.intro || '')}</p><div class="fc-bridge">` +
      steps.map(st => `<div class="fc-step${st.end || st.sub ? ' tot' : st.ref ? ' ref' : ''}"><span>${esc(st.t)}${st.src && st.src.length ? ` <span class="sub mono">(datapoints ${st.src.map(i => esc(i)).join(', ')})</span>` : ''}</span><span class="mono ${cls(st)}">${sv(st)}</span></div>`).join('') + '</div></div>';
  }
  function secPanel(id) {
    const sec = (S.doc.sections || []).find(s => s.id === id); if (!sec) return '';
    let extra = '';
    if (sec.calls) extra = `<p>${Object.entries(sec.calls).map(([k, c]) => `<b>${esc(k.toUpperCase())} price call:</b> ${S.doc.periods.map(p => `${p} <span class="${c[p] === 'up' ? 'c-pos' : c[p] === 'down' ? 'c-neg' : ''}">${esc(c[p])}</span>`).join(' · ')}`).join('<br>')}</p>`;
    return `<section class="panel"><h2>${esc(sec.t)}</h2>${howBox(sec.how, sec.id)}${extra}${table(sec)}<p class="sub">Click a row for the reason and the datapoints behind it. ${S.rng ? 'Small figures under each value are the bear–bull range.' : ''}</p></section>`;
  }
  function states() {
    const st = S.doc.states || {}, P = S.doc.periods, top = st.top || [];
    const ops = ['All', ...new Set(top.flatMap(r => Object.values(r.ops || {}).flatMap(o => Object.keys(o))))];
    const val = (r, i) => S.op === 'All' ? r.v[i] : ((r.ops || {})[P[i]] || {})[S.op] || 0;
    const rows = top.map(r => ({ r, tot: P.reduce((a, p, i) => a + (val(r, i) || 0), 0) })).filter(x => x.tot > 0.001).sort((a, b) => b.tot - a.tot);
    return `<section class="panel"><h2>Land, power and shell by US state</h2>${howBox(S.doc.how_states, 'states')}<p class="sub">${esc(st.note || '')}</p><p>Operator <select id="fc-op">${ops.map(o => `<option${o === S.op ? ' selected' : ''}>${esc(o)}</option>`).join('')}</select></p>` +
      `<div class="fc-scroll"><table class="fc-t"><thead><tr><th>State <span class="sub">(GW critical IT added)</span></th>${P.map(p => `<th>${p}</th>`).join('')}<th>2027–29</th></tr></thead><tbody>` +
      rows.map(({ r, tot }) => `<tr><td><b>${esc(r.s)}</b>${S.op === 'All' ? `<span class="fc-rg">${esc(Object.entries((r.ops || {})['2027'] || {}).sort((a, b) => b[1] - a[1]).slice(0, 4).map(([o, g]) => `${o} ${g}`).join(' · '))}</span>` : ''}</td>${P.map((p, i) => `<td class="mono">${fmt(val(r, i), { d: 2 })}</td>`).join('')}<td class="mono">${fmt(P.slice(1).reduce((a, p, i) => a + (val(r, i + 1) || 0), 0), { d: 1 })}</td></tr>`).join('') +
      '</tbody></table></div></section>' + siteList(st);
  }
  function siteList(st) {
    const L = st.sites || [], SP = st.site_periods || [];
    if (!L.length) return '';
    const f = L.filter(x => S.op === 'All' || (x.ops || []).includes(S.op));
    const g = st.gating ? `<p class="sub">${esc(st.gating.t)} <span class="mono">(datapoints ${(st.gating.src || []).map(i => esc(i)).join(', ')})</span></p>` : '';
    const al = Object.entries(st.allow || {}).map(([k, v]) => `${esc(k)} ${v.map(x => fmt(x, { d: 1 })).join(' / ')}`).join(' · ');
    return `<section class="panel fc-sites"><h2>Site-by-site schedule${S.op === 'All' ? '' : ': ' + esc(S.op)}</h2><p class="sub">IT MW energized in ${SP.map(esc).join(' and ')}, site by site. Existing-campus allowance by state, GW ${SP.map(esc).join(' / ')}: ${al}.</p>${g}` +
      `<div class="fc-scroll"><table class="fc-t"><thead><tr><th>Site</th><th>State</th><th>Capacity user</th><th>Tracker MW</th>${SP.map(p => `<th>${esc(p)} add</th>`).join('')}</tr></thead><tbody>` +
      f.map(x => `<tr><td><b>${esc(x.n)}</b><span class="fc-rg" style="white-space:normal">${esc(x.why || '')}${x.src && x.src.length ? ` <span class="mono">(SB ${x.src.map(i => esc(i)).join(', ')})</span>` : ''}</span></td><td>${esc(x.s)}</td><td>${esc(x.u || '')}</td><td class="mono">${x.mw == null ? 'n/d' : fmt(x.mw, { d: 0 }) + ' ' + esc(x.b || '')}</td>${(x.v || []).map(v => `<td class="mono">${fmt(v, { d: 0 })}</td>`).join('')}</tr>`).join('') +
      '</tbody></table></div></section>';
  }
  function summary() {
    const d = S.doc, b = d.bullets || [];
    const vs = (d.vs_street || []).map(x => `<tr><td>${esc(x.l)} <span class="sub">${esc(x.sec)}</span></td><td>${esc(x.p)}</td><td class="mono">${fmt(x.claude)}</td><td class="mono">${fmt(x.street)}</td><td class="mono ${x.pct > 0 ? 'c-pos' : 'c-neg'}">${(x.pct > 0 ? '+' : '') + (x.pct * 100).toFixed(0)}%</td></tr>`).join('');
    const ch = (d.changes || []).filter(c => !c.err);
    return `<section class="panel"><h2>What we think</h2><ul class="fc-bul">${b.map(x => `<li>${dots(x.r)}${md(x.t)}</li>`).join('')}</ul><p class="sub">Every section opens with <b>How we got here</b>: the bridge from the Street (or our starting point) to our number, step by step, with the datapoints behind each step.</p></section>` +
      `<section class="panel"><h2>Where we differ most from the Street</h2><div class="fc-scroll"><table class="fc-t"><thead><tr><th>Line</th><th>Year</th><th>Claude</th><th>Street</th><th>Gap</th></tr></thead><tbody>${vs || '<tr><td colspan="5" class="sub">No Street lines to compare.</td></tr>'}</tbody></table></div><p class="sub">Units as in each section ($bn for capex and chip revenue). Street = FactSet capex and Visible Alpha chip consensus as carried in the AI tab One page.</p></section>` +
      `<section class="panel"><h2>What moved since the last run</h2>${ch.length ? `<div class="fc-scroll"><table class="fc-t"><thead><tr><th>Line</th><th>Period</th><th>Was</th><th>Now</th><th>Change</th></tr></thead><tbody>${ch.map(c => `<tr><td>${esc(c.l)} <span class="sub">${esc(c.sec)} · ${esc(c.u)}</span></td><td>${esc(c.p)}</td><td class="mono">${fmt(c.old)}</td><td class="mono">${fmt(c.new)}</td><td class="mono ${c.new > c.old ? 'c-pos' : 'c-neg'}">${(c.new > c.old ? '+' : '') + fmt(c.new - c.old)}</td></tr>`).join('')}</tbody></table></div>` : `<p class="sub">${(d.log || []).length > 1 ? 'Nothing moved by more than 2% this run.' : 'First run (baseline, ' + esc(d.as_of) + '). From the next weekly run this lists every number that moved and the datapoints that moved it.'}</p>`}` +
      `${(d.log || []).length ? `<details><summary>Run log</summary><ul class="b">${d.log.map(l => `<li><b>${esc(l.date)}</b> ${esc(l.text)}</li>`).join('')}</ul></details>` : ''}</section>` +
      `<section class="panel"><h2>What to watch</h2><ul class="b">${(d.watch || []).map(w => `<li>${esc(w)}</li>`).join('')}</ul></section>`;
  }
  function method() {
    const d = S.doc;
    return `<section class="panel"><h2>Method</h2><ul class="b">${(d.method || []).map(m => `<li>${esc(m)}</li>`).join('')}</ul><p><b>Scenarios.</b> Bear: ${esc((d.scen || {}).bear || '')}. Bull: ${esc((d.scen || {}).bull || '')}.</p>` +
      `<h3>Sources</h3><div class="fc-scroll"><table class="fc-t"><thead><tr><th>Source</th><th>What it gives</th><th>Cadence / lag</th><th>Last</th><th>Next</th></tr></thead><tbody>` +
      [['Supabase research_evidence', 'Every datapoint (SB ids) from the digests', 'Continuous / hours', d.as_of, 'Daily'], ['AI tab: DC capacity tracker (ai/dc_capacity)', 'US sites by status and MW, for the state split', 'Daily / 1 day', d.as_of, 'Daily'],
       ['AI tab: GPU rental prices (ai/gpu_market)', 'Silicon Data, Ornn, Compute Desk, SemiAnalysis quotes', 'Daily / 1 day', d.as_of, 'Daily'], ['AI tab: One page (ai/one_page)', 'FactSet capex and Visible Alpha chip consensus; Rebecca rows', 'Weekly / days', '2026-11-24 (Street), 2026-12-14 (Rebecca)', 'Next One page refresh'],
       ['Supply/demand models (sd/data dram, nand)', 'Nomura DRAM and Bernstein NAND 2026 end-market bases', 'Per model update', '2026-12-04', 'When a new model file lands']]
        .map(r => `<tr>${r.map((c, i) => `<td${i ? '' : ''}>${esc(c)}</td>`).join('')}</tr>`).join('') + `</tbody></table></div>` +
      `<p class="sub">Datapoint watermark SB #${esc(d.watermark_sb)} · updated ${esc((d.updated_at || '').slice(0, 16).replace('T', ' '))} UTC · refreshed weekly by the "AI forecast (weekly)" scheduled task (Mondays).</p></section>`;
  }
  let host = null;
  function paint() {
    const v = document.getElementById('v-' + KEY); if (!v || !v.classList.contains('on')) return; css(); host = v;
    if (!S.doc) { v.innerHTML = `<section class="panel"><p class="sub">${esc(S.err || 'Loading the forecast…')}</p></section>`; return; }
    const d = S.doc, lead = (d.bullets || [])[0];
    v.innerHTML = `<section class="panel"><div class="panel-h"><h2>Claude forecast: AI build ${dots(lead ? lead.r : 0)}</h2><span class="sub">${esc(d.view || '')} · as of ${esc(d.as_of)} · 4Q26 is one quarter, other columns calendar years</span></div>` +
      `<p style="margin:6px 0">${lead ? md(lead.t) : ''}</p><p class="sub" style="margin:0">${esc(d.lede || '')}</p>` +
      `<label class="fc-tg"><input type="checkbox" id="fc-rng"${S.rng ? ' checked' : ''}> bear–bull ranges</label><label class="fc-tg"><input type="checkbox" id="fc-cmp"${S.cmp ? ' checked' : ''}> Street and Rebecca</label></section>` +
      `<nav class="fc-nav">${SECS.map(([k, l]) => `<a href="#${KEY}/${k}" data-fcs="${k}"${k === S.sec ? ' aria-current="page"' : ''}>${l}</a>`).join('')}</nav>` +
      (S.sec === 'sum' ? summary() : S.sec === 'states' ? states() : S.sec === 'method' ? method() : secPanel(S.sec));
  }
  document.addEventListener('click', e => {
    const al = e.target.closest && e.target.closest('[data-fcalt]'); if (al) { e.preventDefault(); e.stopPropagation(); const k = al.dataset.fcalt; S.alt[k] = !S.alt[k]; paint(); return; }
    const s = e.target.closest && e.target.closest('[data-fcs]'); if (s) { e.preventDefault(); S.sec = s.dataset.fcs; save(); history.replaceState(null, '', '#' + KEY + '/' + S.sec); paint(); return; }
    const r = e.target.closest && e.target.closest('tr[data-fcr]'); if (r && host && host.contains(r) && !e.target.closest('button')) { const id = r.dataset.fcr; S.open.has(id) ? S.open.delete(id) : S.open.add(id); paint(); }
  });
  document.addEventListener('change', e => {
    if (!e.target) return;
    if (e.target.id === 'fc-rng') { S.rng = e.target.checked; save(); paint(); }
    if (e.target.id === 'fc-cmp') { S.cmp = e.target.checked; save(); paint(); }
    if (e.target.id === 'fc-op') { S.op = e.target.value; paint(); }
  });
  function route() {
    const view = install(), h = (location.hash || '').slice(1).split('/');
    if (h[0] === KEY) {
      if (h[1] && SECS.some(([k]) => k === h[1])) S.sec = h[1];
      document.querySelectorAll('.view').forEach(el => el.classList.toggle('on', el === view));
      document.querySelectorAll('nav.tabs a').forEach(a => { if (a.getAttribute('href') === '#' + KEY) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); });
      load(); paint();
    }
  }
  window.addEventListener('hashchange', () => setTimeout(route, 0));
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', () => setTimeout(route, 0)); else setTimeout(route, 0);
  setTimeout(route, 900); setTimeout(route, 2500); /* deep links like #forecast/lps: re-assert after the main router's first paint */
})();

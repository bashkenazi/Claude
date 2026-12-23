/* SHARED COPY for colleagues (2026-12-23): standalone, read-only snapshot of the Tech Daily Forecast tab. No database: forecast data from fc/forecast.json; view choices and funding adjustments stay in each viewer's browser (localStorage, keys td-fcs-*). Ratings filter removed. Refresh weekly by copying fc/ from Tech Daily.
   forecast-tab v1.1 (Bobby, 2026-12-21; 2026-12-22 adds the Funding gap section and the site-by-site schedule under By state): "Forecast" top tab = Claude's own forecast of the AI build, separate from Rebecca's model.
   Capex by operator, accelerator dollars by vendor, units and GW of chip demand, land/power/shell by operator and US state,
   chips vs homes, GPU rental prices by family and install-base blend, DRAM/HBM/NAND demand vs supply. 4Q26, 2027, 2028, 2029.
   Data: page db forecast/latest (written by the ai-forecast skill), fallback fc/forecast.json. Datapoints behind each driver
   render as .li rows with SB ids so rg.js (ratings, Read) and src.js (Source) attach. Refreshed weekly by the "AI forecast (weekly)" task. */
(function () {
  if (window.__fcTab) return; window.__fcTab = 1;
  const KEY = 'forecast';
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const md = s => esc(s).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/\b(20\d\d-\d\d-\d\d)\b/g, '<b>$1</b>');
  const S = { alt: {}, doc: null, err: '', sec: 'sum', rng: false, cmp: true, open: new Set(), op: 'All', loaded: false };
  try { const s = JSON.parse(localStorage.getItem('td-fcs') || '{}'); if (s.sec) S.sec = s.sec; if (s.rng != null) S.rng = s.rng; if (s.cmp != null) S.cmp = s.cmp; } catch (e) {}
  const save = () => { try { localStorage.setItem('td-fcs', JSON.stringify({ sec: S.sec, rng: S.rng, cmp: S.cmp })); } catch (e) {} };
  const dots = r => r >= 2 ? '🟢🟢 ' : r === 1 ? '🟢 ' : r === -1 ? '🔴 ' : r <= -2 ? '🔴🔴 ' : '';
  /* decimals by unit (Bobby, 2026-12-23): $ billions and EB 0, GW and m units 1, bn GB 1, $/GPU-hr 2, % 0 */
  const decOf = u => { u = String(u || '').toLowerCase(); if (!u) return null; if (/\/gpu|\/hr/.test(u)) return 2; if (u.trim() === '%') return 0; if (/\$\s?bn|\$bn|\$ billion/.test(u)) return 0; if (/^eb\b|\beb$/.test(u.trim())) return 0; if (/\bgw\b/.test(u)) return 1; if (/bn gb/.test(u)) return 1; if (/^m\b|m units|\bunits\b/.test(u)) return 1; if (/\bmw\b/.test(u)) return 0; return null; };
  const fmt = (v, r) => {
    if (v == null || v === '' || isNaN(+v)) return '–';
    if (r && r.pct) return (+v * 100).toFixed(0) + '%';
    const ud = r ? decOf(r.u) : null;
    const d = ud != null ? ud : r && r.d != null ? r.d : (Math.abs(v) >= 100 ? 0 : Math.abs(v) >= 10 ? 1 : 2);
    return (+v).toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d });
  };
  const SECS = [['sum', 'Summary'], ['capex', 'Capex'], ['accel', 'GPU & ASIC $'], ['units', 'Units & GW'], ['lps', 'Land, power, shell'], ['states', 'By state'], ['gap', 'Chips vs homes'], ['fund', 'Funding gap'], ['rent', 'GPU rental'], ['dram', 'DRAM & HBM'], ['nand', 'NAND'], ['method', 'Method & log']];

  function load() {
    if (S.loaded) return; S.loaded = true;
    const fb = () => fetch('fc/forecast.json').then(r => r.json()).then(d => { if (!S.doc) { S.doc = d; paint(); } }).catch(() => { if (!S.doc) { S.err = 'Could not load the forecast.'; paint(); } });
    fb();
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
      '.fc-t tr.tot td{font-weight:700;border-top:2px solid var(--rule,#e5e7eb)}.fc-t tr.sub td:first-child{padding-left:20px}.fc-t tr.chk td,.fc-t tr.memo td{color:var(--muted,#6b7280);font-size:12px}.fc-t tr.cmp td{color:var(--muted,#6b7280);font-size:11.5px;border-bottom:0;padding-top:0}.fc-t tr.cmp td:first-child{padding-left:30px}.fc-fund tr.fc-cohd td{padding-top:12px;border-bottom:1px solid var(--rule,#e5e7eb)}.fc-fund tr.fc-ind td:first-child{padding-left:22px}.fc-fund tr.fc-ind.cmp td:first-child{padding-left:30px}.fc-fund .fc-b{font-weight:700}.fc-t td.fc-wrap{white-space:normal;text-align:left}.fc-adj{width:64px;text-align:right;font:inherit;padding:1px 4px;border:1px solid var(--rule-2,#c5cad4);border-radius:4px;background:var(--surface,#fff);color:inherit}.fc-adjrow td{background:color-mix(in srgb,var(--accent,#2563eb) 5%,transparent)}.fc-t tr.fc-why td{padding-left:30px!important}.fc-t th{font-weight:700}' +
      '.fc-t tr.row{cursor:pointer}.fc-t tr.row:hover td{background:color-mix(in srgb,var(--muted,#6b7280) 6%,transparent)}.fc-rg{display:block;font-size:10.5px;color:var(--muted,#6b7280)}.fc-why td{background:color-mix(in srgb,var(--muted,#6b7280) 5%,transparent);text-align:left!important;white-space:normal!important}' +
      '.fc-why .li{padding:4px 0}.fc-scroll{overflow-x:auto}.fc-bul li{margin:6px 0;line-height:1.45}.fc-tg{margin-left:10px;font-size:13px;white-space:nowrap}.fc-how{border-top:2px solid var(--rule,#e5e7eb);padding:12px 0 4px;margin:16px 0 4px}.fc-how-h{display:flex;gap:10px;align-items:center}.fc-how-h h3{margin:0;font-size:15px}.fc-how-sum{margin:6px 0;font-size:14px;line-height:1.5}.fc-walk{font-size:13.5px;line-height:1.5}.fc-w{display:grid;grid-template-columns:96px minmax(0,1fr);gap:14px;padding:8px 6px;border-bottom:1px solid var(--rule,#e5e7eb)}.fc-w-v{text-align:right;font-weight:700;white-space:nowrap}.fc-w-n{font-size:14px}.fc-w-ln{color:var(--ink-2,inherit);padding-left:10px;position:relative}.fc-w-ln:before{content:"\\00B7";position:absolute;left:0;color:var(--muted,#6b7280)}.fc-w-dp{font-size:11px;color:var(--muted,#6b7280);margin-top:3px}.fc-w.start,.fc-w.ref{background:color-mix(in srgb,var(--muted,#6b7280) 6%,transparent)}.fc-w.ref{color:var(--muted,#6b7280)}.fc-w.tot{background:color-mix(in srgb,var(--muted,#6b7280) 9%,transparent);border-top:2px solid var(--rule-2,#c5cad4)}.fc-w.tot .fc-w-n{font-weight:700}.fc-w-hd{font-size:11px;text-transform:uppercase;letter-spacing:.04em;color:var(--muted,#6b7280);padding-top:2px;padding-bottom:4px}.fc-w-hd .fc-w-v{font-weight:600}.fc-alt{font-size:11.5px;padding:1px 8px;border:1px solid var(--rule,#e5e7eb);border-radius:999px;background:none;cursor:pointer}.fc-step{display:flex;justify-content:space-between;gap:12px;padding:4px 0;border-bottom:1px solid var(--rule,#e5e7eb);font-size:13px}.fc-step>span:last-child{white-space:nowrap;min-width:70px;text-align:right}.fc-step.tot{font-weight:700;border-top:2px solid var(--rule,#e5e7eb)}.fc-step.ref{color:var(--muted,#6b7280)}.fc-conf{font-size:10.5px;padding:1px 6px;border-radius:999px;border:1px solid var(--rule,#e5e7eb)}';
    document.head.appendChild(s);
  }
  const vsCell = (c, s) => { if (c == null || s == null || !s) return '<td class="sub">–</td>'; const p = c / s - 1; return `<td class="mono ${p > 0.005 ? 'c-pos' : p < -0.005 ? 'c-neg' : ''}">${(p > 0 ? '+' : '') + (p * 100).toFixed(0)}%</td>`; };
  function dpList(ids) {
    const D = (S.doc.dps || {});
    if (!ids || !ids.length) return '<p class="sub">No single datapoint drives this; it is a judgment set from the totals.</p>';
    return '<div class="list">' + ids.map(i => { const x = D[String(i)]; if (!x) return `<div class="li"><div class="body">SB #${esc(i)}</div></div>`;
      return `<div class="li"><div class="body">${x.t ? '<b>' + esc(x.t) + '</b> ' : ''}${hlNum(esc(x.x))} <span class="sub"><b>${esc(x.d)}</b> · ${esc(x.s || '')}</span> <span class="sub mono">SB #${esc(i)}</span></div></div>`; }).join('') + '</div>';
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
      if (can && S.open.has(id)) h += `<tr class="fc-why"><td colspan="${P.length + 1 + (hasSt && S.cmp ? 2 : 0)}">${r.why ? `<p style="margin:2px 0 6px"><b>Why:</b> ${hlNum(esc(r.why))}</p>` : ''}${r.note ? `<p class="sub" style="margin:2px 0 6px">${hlDate(esc(r.note))}</p>` : ''}${r.us_share != null ? `<p class="sub" style="margin:2px 0 6px">US share of this operator's adds: ${(r.us_share * 100).toFixed(0)}%</p>` : ''}${r.src ? dpList(r.src) : ''}</td></tr>`;
    });
    return h + '</tbody></table></div>';
  }
  /* how-v2 (Bobby, 2026-12-23): numbers first, the walk underneath, easier to read: one line per step, the name and every number bolded,
     the value in its own column with ▲/▼, the reasoning split at semicolons, a one-line summary on top of the walk. Steps are divs, not rows,
     so rg.js adds no rating buttons to them (the datapoints behind each row are rateable in the table). */
  const DATE_RE = /\b(20\d\d-\d\d-\d\d|[1-4]Q\d\d|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]* \d{1,2}(?:, 20\d\d)?)\b/g;
  const hlDate = h => h.replace(DATE_RE, '<b>$1</b>');
  const hlNum = h => hlDate(h.replace(/\*\*(.+?)\*\*/g, '$1').replace(/\*\*/g, '')).replace(/-&gt;/g, '→').replace(/(^|[\s(\/~≈<>+−–-])((?:US)?\$\s?\d[\d,.]*(?:\s?[–-]\s?\$?\d[\d,.]*)?\s?(?:bn|B|M|k|T|tn)?\b(?:\/(?:GW|hr|GPU-hr))?|[+−–-]?\d[\d,.]*(?:\s?[–-]\s?\d[\d,.]*)?\s?(?:%|GW|MW|EB|bn|B|M|k|x|wpm|pts?)(?![a-z]))/g, '$1<b>$2</b>');
  function stepParts(t) {
    t = String(t || '').trim(); let name = '', rest = t;
    let m = t.match(/^=\s*(.*)$/); if (m) return { name: m[1], rest: '' };
    m = t.match(/^([^:.;]{1,70}?):\s*[+\-−]?[\d.,]+\.\s*(.*)$/) || t.match(/^([^:;]{1,70}?):\s*(.*)$/);
    if (m) { name = m[1]; rest = m[2]; }
    return { name, rest };
  }
  function howBox(h, key, unit) {
    if (!h || !h.steps) return '';
    const useAlt = S.alt[key] && h.alt; const steps = useAlt ? h.alt.steps : h.steps; const p = useAlt ? h.alt.p : h.p;
    const ud0 = decOf(unit); const num = (v, sign) => { const a = Math.abs(v), d = ud0 != null ? ud0 : a >= 100 ? 0 : a >= 10 ? 1 : 2; const x = a.toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d }); return sign ? (v > 0 ? '+' : v < 0 ? '−' : '') + x : (v < 0 ? '−' : '') + x; };
    const sv = st => st.v == null ? '' : st.d ? `${st.v > 0.005 ? '▲' : st.v < -0.005 ? '▼' : ''} ${num(st.v, true)}` : num(st.v);
    const cls = st => st.d ? (st.v > 0.005 ? 'c-pos' : st.v < -0.005 ? 'c-neg' : '') : '';
    // one-line summary: start → end, and the three biggest moves
    const start = steps.find(st => !st.d && !st.ref && st.v != null && !st.end && !st.sub), end = [...steps].reverse().find(st => (st.end || st.sub) && st.v != null);
    const moves = steps.filter(st => st.d && st.v != null && Math.abs(st.v) > 0.005).sort((x, y) => Math.abs(y.v) - Math.abs(x.v)).slice(0, 3);
    unit = String(unit || '').split(/[,;]/)[0].trim(); const u = unit ? ' ' + esc(unit) : '';
    let sum = '';
    if (start && end && /^(start|street)|\b2026\b|buyers want/i.test(String(start.t).trim()) && Math.abs(end.v - start.v) > 1e-9) { const ch = end.v - start.v, pc = start.v ? ch / Math.abs(start.v) : null;
      sum = `<p class="fc-how-sum">From <b>${num(start.v)}</b> to <b>${num(end.v)}${u}</b> <span class="mono ${ch > 0.005 ? 'c-pos' : ch < -0.005 ? 'c-neg' : ''}">(${num(ch, true)}${pc != null && isFinite(pc) ? ', ' + (pc > 0 ? '+' : pc < 0 ? '−' : '') + Math.abs(pc * 100).toFixed(0) + '%' : ''})</span>` +
        (moves.length ? `. Biggest moves: ${moves.map(st => `<b>${esc(stepParts(st.t).name || String(st.t || '').split(/[:.;(]/)[0].slice(0, 40))}</b> <span class="mono ${cls(st)}">${num(st.v, true)}</span>`).join(' · ')}` : '') + '</p>'; }
    const row = st => { const k = st.end || st.sub ? ' tot' : st.ref ? ' ref' : !st.d ? ' start' : '';
      const { name, rest } = stepParts(st.t);
      const lines = name && rest ? rest.split(/;\s+/).map(x => `<div class="fc-w-ln">${hlNum(esc(x))}</div>`).join('') : '';
      const dp = st.src && st.src.length ? `<div class="fc-w-dp">Datapoints: ${st.src.map(i => 'SB ' + esc(i)).join(' · ')}</div>` : '';
      return `<div class="fc-w${k}"><div class="fc-w-v mono ${cls(st)}">${sv(st)}</div><div class="fc-w-t"><div class="fc-w-n">${name ? `<b>${esc(name)}</b>` : hlNum(esc(st.t))}</div>${lines}${dp}</div></div>`; };
    return `<div class="fc-how"><div class="fc-how-h"><h3>How we got here${p ? ' · ' + esc(p) : ''}</h3>${h.alt ? ` <button type="button" class="fc-alt" data-fcalt="${esc(key)}">show ${esc(useAlt ? h.p : h.alt.p)}</button>` : ''}</div>${sum}` +
      `${h.intro ? `<p class="sub" style="margin:2px 0 8px">${esc(h.intro)}</p>` : ''}<div class="fc-walk"><div class="fc-w fc-w-hd"><div class="fc-w-v">${unit ? esc(unit) : 'Value'}</div><div class="fc-w-t">Step and why</div></div>${steps.map(row).join('')}</div></div>`;
  }
  function secPanel(id) {
    const sec = (S.doc.sections || []).find(s => s.id === id); if (!sec) return '';
    let extra = '';
    if (sec.calls) extra = `<p>${Object.entries(sec.calls).map(([k, c]) => `<b>${esc(k.toUpperCase())} price call:</b> ${S.doc.periods.map(p => `${p} <span class="${c[p] === 'up' ? 'c-pos' : c[p] === 'down' ? 'c-neg' : ''}">${esc(c[p])}</span>`).join(' · ')}`).join('<br>')}</p>`;
    return `<section class="panel"><h2>${esc(sec.t)}</h2>${extra}${table(sec)}<p class="sub">Click a row for the reason and the datapoints behind it. ${S.rng ? 'Small figures under each value are the bear–bull range.' : ''}</p>${howBox(sec.how, sec.id, sec.u)}</section>`;
  }
  function states() {
    const st = S.doc.states || {}, P = S.doc.periods, top = st.top || [];
    const ops = ['All', ...new Set(top.flatMap(r => Object.values(r.ops || {}).flatMap(o => Object.keys(o))))];
    const val = (r, i) => S.op === 'All' ? r.v[i] : ((r.ops || {})[P[i]] || {})[S.op] || 0;
    const rows = top.map(r => ({ r, tot: P.reduce((a, p, i) => a + (val(r, i) || 0), 0) })).filter(x => x.tot > 0.001).sort((a, b) => b.tot - a.tot);
    return `<section class="panel"><h2>Land, power and shell by US state</h2><p class="sub">${esc(st.note || '')}</p><p>Operator <select id="fc-op">${ops.map(o => `<option${o === S.op ? ' selected' : ''}>${esc(o)}</option>`).join('')}</select></p>` +
      `<div class="fc-scroll"><table class="fc-t"><thead><tr><th>State <span class="sub">(GW critical IT added)</span></th>${P.map(p => `<th>${p}</th>`).join('')}<th>2027–29</th></tr></thead><tbody>` +
      rows.map(({ r, tot }) => `<tr><td><b>${esc(r.s)}</b>${S.op === 'All' ? `<span class="fc-rg">${esc(Object.entries((r.ops || {})['2027'] || {}).sort((a, b) => b[1] - a[1]).slice(0, 4).map(([o, g]) => `${o} ${g}`).join(' · '))}</span>` : ''}</td>${P.map((p, i) => `<td class="mono">${fmt(val(r, i), { d: 1 })}</td>`).join('')}<td class="mono">${fmt(P.slice(1).reduce((a, p, i) => a + (val(r, i + 1) || 0), 0), { d: 1 })}</td></tr>`).join('') +
      '</tbody></table></div>' + howBox(S.doc.how_states, 'states', 'GW') + '</section>' + siteList(st);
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
  const secU = id => { const x = ((S.doc || {}).sections || []).find(s => s.id === id || s.t === id); return x ? String(x.u || '').split(/[,;]/)[0] : ''; };
  function summary() {
    const d = S.doc, b = d.bullets || [];
    const vs = (d.vs_street || []).map(x => `<tr><td>${esc(x.l)} <span class="sub">${esc(x.sec)}</span></td><td>${esc(x.p)}</td><td class="mono">${fmt(x.claude, { u: secU(x.sec) })}</td><td class="mono">${fmt(x.street, { u: secU(x.sec) })}</td><td class="mono ${x.pct > 0 ? 'c-pos' : 'c-neg'}">${(x.pct > 0 ? '+' : '') + (x.pct * 100).toFixed(0)}%</td></tr>`).join('');
    const ch = (d.changes || []).filter(c => !c.err);
    return `<section class="panel"><h2>What we think</h2><ul class="fc-bul">${b.map(x => `<li>${dots(x.r)}${md(x.t)}</li>`).join('')}</ul><p class="sub">Each section shows our numbers first and ends with <b>How we got here</b>: the walk from the Street (or our starting point) to our number, one step per line, with the datapoints behind each step.</p></section>` +
      `<section class="panel"><h2>Where we differ most from the Street</h2><div class="fc-scroll"><table class="fc-t"><thead><tr><th>Line</th><th>Year</th><th>Claude</th><th>Street</th><th>Gap</th></tr></thead><tbody>${vs || '<tr><td colspan="5" class="sub">No Street lines to compare.</td></tr>'}</tbody></table></div><p class="sub">Units as in each section ($bn for capex and chip revenue). Street = FactSet capex and Visible Alpha chip consensus as carried in the AI tab One page.</p></section>` +
      `<section class="panel"><h2>What moved since the last run</h2>${ch.length ? `<div class="fc-scroll"><table class="fc-t"><thead><tr><th>Line</th><th>Period</th><th>Was</th><th>Now</th><th>Change</th></tr></thead><tbody>${ch.map(c => `<tr><td>${esc(c.l)} <span class="sub">${esc(c.sec)} · ${esc(c.u)}</span></td><td>${esc(c.p)}</td><td class="mono">${fmt(c.old, { u: c.u })}</td><td class="mono">${fmt(c.new, { u: c.u })}</td><td class="mono ${c.new > c.old ? 'c-pos' : 'c-neg'}">${(c.new > c.old ? '+' : '') + fmt(c.new - c.old, { u: c.u })}</td></tr>`).join('')}</tbody></table></div>` : `<p class="sub">${(d.log || []).length > 1 ? 'Nothing moved by more than 2% this run.' : 'First run (baseline, ' + esc(d.as_of) + '). From the next weekly run this lists every number that moved and the datapoints that moved it.'}</p>`}` +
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
  /* dp-panel v1 (Bobby, 2026-12-23): at the bottom of each sub-tab, the Supabase datapoints relevant to it (newest 600 by topic, plus
     every datapoint the section cites), filterable like the rest of Tech Daily: Bobby's ratings (most important, strong), positive or
     negative, window, cited only, search. Rows are .li with "SB #id" so rg.js adds Read / Weekly / Strong / Weak / Most important /
     Not relevant / Feedback and src.js adds Source. Data: fc/dp/<section>.json, rebuilt weekly by the AI forecast task. */
  const DP_SEC = { capex: 'capex', accel: 'accel', units: 'units', lps: 'lps', states: 'lps', gap: 'gap', fund: 'fund', rent: 'rent', dram: 'dram', nand: 'nand' };
  S.dp = {}; S.dpf = { r: '', dir: '', w: '', q: '', cited: false, n: 30 };
  const rgOf = x => { try { return window.__RG && window.__RG.ratingOfText ? window.__RG.ratingOfText('SB #' + x[0] + ' ' + x[3]) : null; } catch (e) { return null; } };
  const ageD = d => { const t = Date.parse(d); return isFinite(t) ? (Date.now() - t) / 864e5 : 9999; };
  function dpPanel(id) {
    const sec = DP_SEC[id]; if (!sec) return '';
    if (!S.dp[sec]) { S.dp[sec] = 'loading'; fetch('fc/dp/' + sec + '.json').then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(j => { S.dp[sec] = j; drawDp(); }).catch(e => { S.dp[sec] = { err: String(e && e.message || e) }; drawDp(); }); }
    return `<section class="panel fc-dps" id="fc-dps" data-sec="${esc(sec)}"><div id="fc-dps-in">${dpInner(sec)}</div></section>`;
  }
  function drawDp() { const el = document.getElementById('fc-dps-in'), p = document.getElementById('fc-dps'); if (el && p) el.innerHTML = dpInner(p.dataset.sec); }
  function dpInner(sec) {
    const D = S.dp[sec], f = S.dpf;
    const head = n => `<div class="panel-h"><h2>Datapoints behind this section</h2><span class="sub">${n}</span></div>`;
    if (!D || D === 'loading') return head('Loading datapoints from Supabase…');
    if (D.err) return head('Could not load the datapoints (' + esc(D.err) + ').');
    const rows = D.rows || [];
    const xs = rows.filter(x => {
      if (f.cited && !x[7]) return false;
      if (f.dir && x[5] !== f.dir) return false;
      if (f.w && ageD(x[1]) > +f.w) return false;
      if (f.r) { const g = rgOf(x); if (f.r === 'most' ? g !== 'most' : f.r === 'strong' ? !(g === 'strong' || g === 'most') : g !== f.r) return false; }
      if (f.q && !(x[2] + ' ' + x[3] + ' ' + x[4]).toLowerCase().includes(f.q)) return false;
      return true;
    });
    const seg = (key, opts) => `<div class="seg" role="group">${opts.map(([v, l]) => `<button type="button" data-fcdpf="${key}" data-v="${esc(v)}" aria-pressed="${String(f[key]) === String(v)}">${l}</button>`).join('')}</div>`;
    const cnt = k => rows.filter(x => x[5] === k).length;
    const li = x => { const c = x[5] === 'p' ? 'pos' : x[5] === 'n' ? 'neg' : 'mix';
      return `<div class="li"><span class="stripe ${c}"></span><div class="body">${x[2] ? `<b class="mono">${esc(x[2])}</b> ` : ''}${hlNum(esc(x[3]))}<div class="sub"><b>${esc(x[1])}</b> · ${esc(x[4] || '')} · <span class="mono">SB #${esc(x[0])}</span>${x[7] ? ' · <span class="chip">used in the forecast</span>' : ''}</div></div></div>`; };
    return head(`${rows.length} from Supabase research_evidence · newest first · topic match since <b>${esc(D.since || '')}</b> plus every datapoint this section cites · rebuilt <b>${esc(D.as_of || '')}</b> by the weekly forecast task`) +
      `<div class="ctl fc-dpctl">` +
      `${seg('dir', [['', 'Any direction'], ['p', 'Positive ' + cnt('p')], ['n', 'Negative ' + cnt('n')], ['m', 'Mixed ' + cnt('m')]])}` +
      `${seg('w', [['7', '7d'], ['30', '30d'], ['90', '90d'], ['', 'All']])}` +
      `<label class="fc-tg"><input type="checkbox" data-fcdpc="1"${f.cited ? ' checked' : ''}> used in the forecast only</label>` +
      `<label>Search <input type="search" id="fc-dpq" value="${esc(f.q)}" placeholder="Ticker, word or source"></label><span class="count">${xs.length} shown</span></div>` +
      (xs.length ? `<div class="list">${xs.slice(0, f.n).map(li).join('')}</div>${xs.length > f.n ? `<button type="button" class="btn" data-fcdpmore="1">Show ${Math.min(50, xs.length - f.n)} more (${xs.length - f.n} not shown)</button>` : ''}` : `<p class="sub">No datapoints match these filters.</p>`) +
      '';
  }
  document.addEventListener('click', e => {
    const b = e.target.closest && e.target.closest('[data-fcdpf]'); if (b) { e.preventDefault(); S.dpf[b.dataset.fcdpf] = b.dataset.v; S.dpf.n = 30; drawDp(); return; }
    const m = e.target.closest && e.target.closest('[data-fcdpmore]'); if (m) { e.preventDefault(); S.dpf.n += 50; drawDp(); }
  });
  document.addEventListener('change', e => { if (e.target && e.target.dataset && e.target.dataset.fcdpc) { S.dpf.cited = e.target.checked; S.dpf.n = 30; drawDp(); } });
  document.addEventListener('input', e => { if (e.target && e.target.id === 'fc-dpq') { S.dpf.q = e.target.value.trim().toLowerCase(); S.dpf.n = 30; const pos = e.target.selectionStart; drawDp(); const q = document.getElementById('fc-dpq'); if (q) { q.focus(); try { q.setSelectionRange(pos, pos); } catch (x) {} } } });
  /* fund-v2 (Bobby, 2026-12-23): Funding gap rebuilt. Direct spenders first: Street cash from operations, a row Bobby can add to or
     subtract from (saved to page db fc_fund_adj/latest), our capex, consensus capex and the net shortfall, 2025 to 2029. Then what each has
     raised (stock, debt, IG or not, leases not yet commenced and guarantees) and its balance sheet. Then NVIDIA, Broadcom and AMD, who
     can help but are not direct spenders, with the same numbers. Then the IG, HY and ABS markets and tech's share. Data: fc/fund.json. */
  S.fund = null; S.adj = null; S.fy = '2027';
  const f0 = v => v == null || isNaN(+v) ? '–' : (+v).toLocaleString('en-US', { maximumFractionDigits: 0 });
  const f1 = v => v == null || isNaN(+v) ? '–' : (+v).toLocaleString('en-US', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  const fx = v => v == null || isNaN(+v) ? '–' : (+v).toFixed(1) + 'x';
  const adjOf = (t, y) => { const a = (S.adj || {})[t]; return a && a[y] != null && !isNaN(+a[y]) ? +a[y] : 0; };
  async function fundLoad() {
    if (S.fund) return; S.fund = 'loading';
    try { const r = await fetch('fc/fund.json'); if (!r.ok) throw new Error(r.status); S.fund = await r.json(); } catch (e) { S.fund = { err: String(e && e.message || e) }; }
    if (!S.adj) { try { S.adj = JSON.parse(localStorage.getItem('td-fcs-adj') || '{}'); } catch (e) { S.adj = {}; } }
    drawFund();
  }
  let adjT = null;
  function adjSave() { clearTimeout(adjT); adjT = setTimeout(async () => {
    try { localStorage.setItem('td-fcs-adj', JSON.stringify(S.adj)); } catch (e) {}
  }, 600); }
  function drawFund() { const el = document.getElementById('fc-fund'); if (el) el.innerHTML = fundInner(); }
  function fundPanel() { if (!S.fund) fundLoad(); return `<div id="fc-fund">${fundInner()}</div>`; }
  function fundInner() {
    const F = S.fund;
    if (!F || F === 'loading') return `<section class="panel"><p class="sub">Loading the funding data…</p></section>`;
    if (F.err) return `<section class="panel"><p class="sub">Could not load the funding data (${esc(F.err)}).</p></section>`;
    const Y = F.years, yh = y => y === '2025' ? '2025A' : y + 'E';
    const head = `<thead><tr><th>$bn, calendar years</th>${Y.map(y => `<th class="mono">${yh(y)}</th>`).join('')}</tr></thead>`;
    const gapC = v => v == null ? '' : v > 0.05 ? 'c-neg' : v < -0.05 ? 'c-pos' : '';
    const gapF = v => v == null ? '–' : v > 0.05 ? f0(v) : v < -0.05 ? '(' + f0(-v) + ') surplus' : '0';
    const calc = c => { const o = {}; Y.forEach(y => { const cf = c.cfo[y], a = adjOf(c.t, y), ac = cf == null ? null : cf + a, ou = (c.capex_ours || {})[y], co = c.capex_cons[y];
      o[y] = { cf, a, ac, ou, co, g: ac == null || ou == null ? null : ou - ac, gc: ac == null || co == null ? null : co - ac }; }); return o; };
    const D = F.direct.map(c => ({ c, k: calc(c) }));
    const tot = {}; Y.forEach(y => { const s = k => D.reduce((a, d) => a + (d.k[y][k] == null ? 0 : d.k[y][k]), 0); tot[y] = { cf: s('cf'), a: s('a'), ac: s('ac'), ou: s('ou'), co: s('co'), g: s('g'), gc: s('gc'),
      pos: D.reduce((a, d) => a + Math.max(0, d.k[y].g || 0), 0), posc: D.reduce((a, d) => a + Math.max(0, d.k[y].gc || 0), 0) }; });
    const row = (lab, cells, cls) => `<tr class="${cls || ''}"><td>${lab}</td>${cells.join('')}</tr>`;
    const num = (v, c) => `<td class="mono ${c || ''}">${f0(v)}</td>`;
    const block = (title, t, k, isTot) => {
      const inp = y => isTot ? `<td class="mono">${k[y].a ? (k[y].a > 0 ? '+' : '') + f0(k[y].a) : '–'}</td>` :
        `<td class="mono"><input class="fc-adj" type="number" step="1" data-t="${esc(t)}" data-y="${esc(y)}" value="${adjOf(t, y) || ''}" placeholder="±" aria-label="Adjustment to ${esc(title)} ${y} cash from operations, $bn"></td>`;
      return row(`<b>${title}</b>`, Y.map(() => '<td></td>'), 'fc-cohd') +
        row('Cash from operations (Street; 2025 reported)', Y.map(y => num(k[y].cf)), 'fc-ind') +
        row('Your adjustment (+ add / − subtract)', Y.map(inp), 'fc-ind fc-adjrow') +
        row('Cash from operations after your adjustment', Y.map(y => num(k[y].ac)), 'fc-ind fc-b') +
        row('Our capex (Claude forecast)', Y.map(y => num(k[y].ou)), 'fc-ind') +
        row('Consensus capex (FactSet)', Y.map(y => num(k[y].co)), 'fc-ind cmp') +
        row('<b>Net shortfall on our capex</b> (capex − cash from operations)', Y.map(y => `<td class="mono fc-b ${gapC(k[y].g)}">${gapF(k[y].g)}</td>`), 'fc-ind') +
        row('Net shortfall on consensus capex', Y.map(y => `<td class="mono ${gapC(k[y].gc)}">${gapF(k[y].gc)}</td>`), 'fc-ind cmp') +
        (isTot ? row('Sum of company shortfalls only (what must be raised; surpluses don\u2019t move between companies)', Y.map(y => `<td class="mono fc-b c-neg">${f0(k[y].pos)}</td>`), 'fc-ind') : '');
    };
    const ty = S.fy;
    const lead = `<p style="margin:4px 0 8px"><b>${yh(ty)}:</b> the eight direct spenders need <b class="c-neg">$${f0(tot[ty].pos)}bn</b> of outside money on our capex (<b>$${f0(tot[ty].posc)}bn</b> on consensus capex), after <b>$${f0(tot[ty].ac)}bn</b> of cash from operations against <b>$${f0(tot[ty].ou)}bn</b> of our capex. ${Y.filter(y => y !== '2025').map(y => `<button type="button" class="fc-alt" data-fcfy="${y}"${y === ty ? ' aria-pressed="true" style="font-weight:700"' : ''}>${yh(y)}</button>`).join(' ')}</p>`;
    const s1 = `<section class="panel"><div class="panel-h"><h2>1 · Direct spenders: they build and pay for the capacity</h2><span class="sub">Amazon, Microsoft, Alphabet, Meta, Oracle, SpaceX, CoreWeave, Nebius · as of <b>${esc(F.as_of)}</b></span></div>${lead}` +
      `<div class="tw"><table data-norg class="fc-t fc-fund">${head}<tbody>${block('All eight direct spenders', '', tot, true)}${D.map(d => block(`${esc(d.c.name)} <span class="sub mono">${esc(d.c.t)}</span>`, d.c.t, d.k, false)).join('')}</tbody></table></div>` +
      `<p class="sub">${esc(F.basis)} Type a number in "Your adjustment" to add to (+) or take from (−) Street cash from operations; it is saved in your browser only (nobody else sees it) and every shortfall updates. A shortfall in red needs outside money; a surplus in green is cash left after capex.</p></section>`;
    const fin = cs => `<div class="tw"><table data-norg class="fc-t"><thead><tr><th>Company</th><th class="mono">Stock raised<br>2025</th><th class="mono">Stock raised<br>2026 YTD</th><th class="mono">Debt raised<br>2025</th><th class="mono">Debt raised<br>2026 YTD</th><th>Investment grade?</th><th>Off balance sheet (leases not yet started, guarantees)</th></tr></thead><tbody>` +
      cs.map(c => `<tr><td><b>${esc(c.name)}</b> <span class="sub mono">${esc(c.t)}</span></td><td class="mono">${f1(c.fin.stock25)}</td><td class="mono">${f1(c.fin.stock26)}</td><td class="mono">${c.fin.debt25 == null ? 'n/a' : f1(c.fin.debt25)}</td><td class="mono">${c.fin.debt26 == null ? (c.fin.debt_note ? 'n/a*' : 'n/a') : f1(c.fin.debt26)}</td>` +
        `<td class="fc-wrap" style="min-width:22ch;max-width:32ch"><b class="${c.rating === 'IG' ? 'c-pos' : 'c-neg'}">${esc(c.rating === 'IG' ? 'Yes' : 'No')}</b> <span class="sub">${esc(c.rating_note)}</span></td><td class="fc-wrap" style="min-width:28ch;max-width:44ch"><b class="mono">${c.obs.v == null ? '–' : '$' + f1(c.obs.v) + 'bn'}</b>${c.obs.asof ? ` <span class="sub">as of <b>${esc(c.obs.asof)}</b></span>` : ''}<div class="sub">${hlNum(esc(c.obs.note))}</div></td></tr>`).join('') +
      `</tbody></table></div><p class="sub">${cs.filter(c => c.fin.debt_note).map(c => `* <b>${esc(c.name)}</b>: ${hlNum(esc(c.fin.debt_note))}. `).join('')}Stock and debt raised: FactSet cash-flow lines (sale of common and preferred stock; issuance of long-term debt, gross), calendar 2025 and 2026 so far (Oracle through Nov). Off balance sheet: leases signed but not yet commenced, from the latest 10-Q, plus guarantees noted.</p>`;
    const bs = cs => `<div class="tw"><table data-norg class="fc-t"><thead><tr><th>Company</th><th>As of</th><th class="mono">Total debt</th><th class="mono">Cash and ST investments</th><th class="mono">Net debt</th><th class="mono">EBITDA, last 4 quarters</th><th class="mono">Net debt ÷ EBITDA</th></tr></thead><tbody>` +
      cs.map(c => `<tr><td><b>${esc(c.name)}</b></td><td><b>${esc(c.bs.date || '')}</b></td><td class="mono">${f1(c.bs.debt)}</td><td class="mono">${f1(c.bs.cash)}</td><td class="mono">${f1(c.bs.net)}</td><td class="mono">${f1(c.bs.ebitda_ltm)}</td><td class="mono ${c.bs.nd_ebitda > 3 ? 'c-neg' : c.bs.nd_ebitda < 1 ? 'c-pos' : ''}"><b>${c.bs.nd_ebitda == null ? 'n/m' : fx(c.bs.nd_ebitda)}</b></td></tr>`).join('') +
      `</tbody></table></div><p class="sub">FactSet, latest reported quarter. Total debt includes lease liabilities where FactSet counts them. Net debt ÷ EBITDA below zero means net cash.</p>`;
    const s2 = `<section class="panel"><div class="panel-h"><h2>2 · What the direct spenders have raised, and what sits off the balance sheet</h2><span class="sub">$bn</span></div>${fin(F.direct)}<h3 style="margin:14px 0 6px">Balance sheet</h3>${bs(F.direct)}</section>`;
    const I = F.indirect;
    const ih = `<div class="tw"><table data-norg class="fc-t fc-fund">${head}<tbody>` + I.map(c => row(`<b>${esc(c.name)}</b> <span class="sub mono">${esc(c.t)}</span>`, Y.map(() => '<td></td>'), 'fc-cohd') +
      row('Cash from operations (Street; 2025 reported)', Y.map(y => num(c.cfo[y])), 'fc-ind') + row('Capex (consensus)', Y.map(y => num(c.capex_cons[y])), 'fc-ind') +
      row('<b>Free cash flow</b> (cash from operations − capex)', Y.map(y => `<td class="mono fc-b c-pos">${f0(c.cfo[y] == null || c.capex_cons[y] == null ? null : c.cfo[y] - c.capex_cons[y])}</td>`), 'fc-ind')).join('') + `</tbody></table></div>`;
    const s3 = `<section class="panel"><div class="panel-h"><h2>3 · Not direct spenders: NVIDIA, Broadcom and AMD can help fund the build</h2><span class="sub">vendor financing, guarantees, backstops and equity stakes, from their own cash flow and balance sheets</span></div>${ih}<h3 style="margin:14px 0 6px">Raised, ratings and guarantees</h3>${fin(I)}<h3 style="margin:14px 0 6px">Balance sheet</h3>${bs(I)}</section>`;
    const M = F.markets;
    const s4 = `<section class="panel"><div class="panel-h"><h2>4 · The markets that fill the gap: investment grade, high yield and ABS</h2><span class="sub">US, $bn</span></div>` +
      `<div class="tw"><table data-norg class="fc-t"><thead><tr><th>Market</th><th>Year</th><th class="mono">Annual issuance</th><th class="mono">Tech / AI issuance</th><th class="mono">Tech % of issuance</th><th>Source</th></tr></thead><tbody>` +
      M.rows.map(r => `<tr><td style="white-space:nowrap"><b>${esc(r.m)}</b></td><td><b>${esc(r.y)}</b></td><td class="mono">${f0(r.iss)}</td><td class="mono">${r.tech == null ? '–' : f1(r.tech)}</td><td class="mono"><b>${r.tech_pct == null ? '–' : f1(r.tech_pct) + '%'}</b></td><td class="sub fc-wrap" style="max-width:60ch">${hlDate(esc(r.src))}</td></tr>`).join('') +
      `</tbody></table></div><h3 style="margin:14px 0 6px">How big the markets are (amount outstanding)</h3><div class="tw"><table data-norg class="fc-t"><thead><tr><th>Market</th><th class="mono">Outstanding</th><th>As of</th><th>Source</th></tr></thead><tbody>` +
      M.outstanding.map(r => `<tr><td style="white-space:nowrap"><b>${esc(r.m)}</b></td><td class="mono">${f0(r.v)}</td><td><b>${esc(r.asof)}</b></td><td class="sub fc-wrap">${esc(r.src)}</td></tr>`).join('') +
      `</tbody></table></div><p class="sub">${hlNum(esc(M.ai_total))} ${esc(M.note)} For scale: our <b>${yh(ty)}</b> shortfall of <b>$${f0(tot[ty].pos)}bn</b> compares with <b>$1,880bn</b> of all US IG issuance in 2026 through Nov 4.</p></section>`;
    // walk for the chosen year
    const steps = [{ t: `Cash from operations, eight direct spenders (Street, after your adjustments)`, v: tot[ty].ac }];
    D.slice().sort((a, b) => (b.k[ty].ou || 0) - (a.k[ty].ou || 0)).forEach(d => { const k = d.k[ty]; if (k.ou == null) return;
      steps.push({ t: `${d.c.name}: our capex ${f0(k.ou)} vs cash from operations ${f0(k.ac)}; ${k.g > 0 ? 'shortfall ' + f0(k.g) : 'surplus ' + f0(-k.g)}; ${d.c.rating === 'IG' ? 'investment grade' : 'not investment grade'}`, v: -k.ou, d: 1 }); });
    steps.push({ t: `= Cash left after our capex, all eight together (negative = short)`, v: tot[ty].ac - tot[ty].ou, end: 1 });
    steps.push({ t: `= Must be raised: the sum of company shortfalls (surpluses stay with the company that earns them)`, v: tot[ty].pos, ref: 1 });
    const walk = howBox({ p: yh(ty), intro: 'Start from Street cash from operations, take off each company\u2019s capex in our forecast, end at what is left. Companies with a surplus cannot hand it to those with a shortfall, so the amount that must be raised is the sum of shortfalls in the table above.', steps }, 'fundw', '$bn');
    return s1 + s2 + s3 + s4 + `<section class="panel">${walk}</section>`;
  }
  document.addEventListener('change', e => { const el = e.target; if (!el || !el.classList || !el.classList.contains('fc-adj')) return; const t = el.dataset.t, y = el.dataset.y, v = el.value.trim();
    S.adj = S.adj || {}; S.adj[t] = S.adj[t] || {}; if (v === '' || isNaN(+v)) delete S.adj[t][y]; else S.adj[t][y] = +v; adjSave(); drawFund(); });
  document.addEventListener('click', e => { const b = e.target.closest && e.target.closest('[data-fcfy]'); if (b) { e.preventDefault(); S.fy = b.dataset.fcfy; drawFund(); } });
  let host = null;
  function paint() {
    const v = document.getElementById('v-' + KEY); if (!v || !v.classList.contains('on')) return; css(); host = v;
    if (!S.doc) { v.innerHTML = `<section class="panel"><p class="sub">${esc(S.err || 'Loading the forecast…')}</p></section>`; return; }
    const d = S.doc, lead = (d.bullets || [])[0];
    v.innerHTML = `<section class="panel"><div class="panel-h"><h2>Claude forecast: AI build ${dots(lead ? lead.r : 0)}</h2><span class="sub">${esc(d.view || '')} · as of <b>${esc(d.as_of)}</b> · 4Q26 is one quarter, other columns calendar years</span></div>` +
      `<p style="margin:6px 0">${lead ? md(lead.t) : ''}</p><p class="sub" style="margin:0">${esc(d.lede || '')}</p>` +
      `<label class="fc-tg"><input type="checkbox" id="fc-rng"${S.rng ? ' checked' : ''}> bear–bull ranges</label><label class="fc-tg"><input type="checkbox" id="fc-cmp"${S.cmp ? ' checked' : ''}> Street and Rebecca</label></section>` +
      `<nav class="fc-nav">${SECS.map(([k, l]) => `<a href="#${k}" data-fcs="${k}"${k === S.sec ? ' aria-current="page"' : ''}>${l}</a>`).join('')}</nav>` +
      (S.sec === 'sum' ? summary() : S.sec === 'states' ? states() : S.sec === 'method' ? method() : S.sec === 'fund' ? fundPanel() : secPanel(S.sec)) + dpPanel(S.sec);
  }
  document.addEventListener('click', e => {
    const al = e.target.closest && e.target.closest('[data-fcalt]'); if (al) { e.preventDefault(); e.stopPropagation(); const k = al.dataset.fcalt; S.alt[k] = !S.alt[k]; paint(); return; }
    const s = e.target.closest && e.target.closest('[data-fcs]'); if (s) { e.preventDefault(); S.sec = s.dataset.fcs; save(); history.replaceState(null, '', '#' + S.sec); paint(); return; }
    const r = e.target.closest && e.target.closest('tr[data-fcr]'); if (r && host && host.contains(r) && !e.target.closest('button')) { const id = r.dataset.fcr; S.open.has(id) ? S.open.delete(id) : S.open.add(id); paint(); }
  });
  document.addEventListener('change', e => {
    if (!e.target) return;
    if (e.target.id === 'fc-rng') { S.rng = e.target.checked; save(); paint(); }
    if (e.target.id === 'fc-cmp') { S.cmp = e.target.checked; save(); paint(); }
    if (e.target.id === 'fc-op') { S.op = e.target.value; paint(); }
  });
  function route() {
    const view = install(), h = (location.hash || '').slice(1).split('/'), hs = h[0] === KEY ? h[1] : h[0];
    {
      if (hs && SECS.some(([k]) => k === hs)) S.sec = hs;
      document.querySelectorAll('.view').forEach(el => el.classList.toggle('on', el === view));
      document.querySelectorAll('nav.tabs a').forEach(a => { if (a.getAttribute('href') === '#' + KEY) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); });
      load(); paint();
    }
  }
  window.addEventListener('hashchange', () => setTimeout(route, 0));
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', () => setTimeout(route, 0)); else setTimeout(route, 0);
})();

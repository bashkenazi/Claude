/* Thesis watch v1 (Bobby, 2026-12-12): every thesis claim (meta_thesis tenet) tied to a number we can check, with a
   green and a red threshold, the latest reading, when it last changed state, and the kill criteria for the position.
   Reads the database collection thesis_watch (one document per Stocks key), written by the thesis-watch skill.
   Shows as a "Thesis watch" sub-tab on each Stocks page (#stocks/<key>/tw), with the board of all watched names below.
   Loaded by li/li-tab.js. Read-only. */
(function () {
  if (window.__twTab) return; window.__twTab = 1;
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const plain = o => JSON.parse(JSON.stringify(o || {}));
  const S = { db: null, docs: {}, ready: false, err: '', host: null, key: '', bq: '', bf: new Set(), sort: ['score', 1] };
  const U = s => String(s || '').toUpperCase().replace(/\s+/g, '-');
  const LV = { 'strong positive': 2, positive: 1, neutral: 0, negative: -1, 'strong negative': -2 };
  const dots = n => n === 0 || n == null ? '<span class="tw-ring" title="Neutral"></span>'
    : Array(Math.abs(n)).fill(`<span class="tw-dot" style="background:${n > 1 ? '#15803d' : n > 0 ? '#22c55e' : n < -1 ? '#b91c1c' : '#ef4444'}"></span>`).join('');
  const word = n => ({ 2: 'Very Positive', 1: 'Positive', 0: 'Neutral', '-1': 'Negative', '-2': 'Very Negative' }[n]);
  const lvl = st => LV[st] != null ? LV[st] : 0;
  const daysAgo = d => { const t = Date.parse(d); return isNaN(t) ? 1e9 : (Date.now() - t) / 864e5; };
  const CSS = `
  .tw-dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:2px;vertical-align:middle}
  .tw-ring{display:inline-block;width:9px;height:9px;border-radius:50%;border:1.5px solid #9ca3af;vertical-align:middle;margin-right:2px}
  .tw-take{font-size:14px;margin:4px 0 10px}
  .tw-wrap .tw-tbl{width:100%;border-collapse:collapse;font-size:13px}
  .tw-wrap .tw-tbl th{position:sticky;top:0;background:var(--bg,#fff);z-index:2;text-align:left;font-weight:600;border-bottom:1px solid var(--line,#dde2e7);padding:6px;cursor:pointer;white-space:nowrap}
  .tw-wrap .tw-tbl td{border-bottom:1px solid var(--line,#eef0f2);padding:6px;vertical-align:top}
  .tw-wrap .tw-tbl td:first-child,.tw-wrap .tw-tbl th:first-child{position:sticky;left:0;background:var(--bg,#fff);z-index:1}
  .tw-wrap .n{text-align:right;white-space:nowrap}
  .tw-scroll{overflow:auto;max-height:70vh}
  .tw-meta{font-size:12px;opacity:.7}
  .tw-bar{display:flex;gap:8px;align-items:center;flex-wrap:nowrap;overflow-x:auto;margin:6px 0 8px}
  .tw-bar input{font:inherit;padding:4px 6px;border:1px solid var(--line,#dde2e7);border-radius:5px;background:transparent;color:inherit}
  .tw-bar button{font:inherit;padding:3px 8px;border:1px solid var(--line,#dde2e7);border-radius:5px;background:transparent;color:inherit;cursor:pointer}
  .tw-bar button.on{border-color:#2563eb;background:rgba(37,99,235,.08)}
  .tw-kill{border-left:3px solid #b91c1c;padding:6px 10px;margin:8px 0;background:rgba(185,28,28,.05)}
  .tw-kill.ok{border-left-color:#9ca3af;background:transparent}
  details.tw-d>summary{cursor:pointer;font-weight:600;margin:10px 0 6px}
  .c-pos{color:#15803d}.c-neg{color:#b91c1c}`;
  function css() { if (document.getElementById('tw-css')) return; const st = document.createElement('style'); st.id = 'tw-css'; st.textContent = CSS; document.head.appendChild(st); }

  function spark(h) {
    const pts = (h || []).filter(x => x && x.v != null && !isNaN(+x.v)).slice(-12); if (pts.length < 2) return '';
    const vs = pts.map(x => +x.v), lo = Math.min(...vs), hi = Math.max(...vs), W = 80, H = 20;
    const d = pts.map((x, i) => `${i ? 'L' : 'M'}${(i * W / (pts.length - 1)).toFixed(1)},${(H - 2 - (H - 4) * ((+x.v - lo) / ((hi - lo) || 1))).toFixed(1)}`).join('');
    return `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" aria-label="Last ${pts.length} readings"><path d="${d}" fill="none" stroke="#0e5e6f" stroke-width="1.5"/></svg>`;
  }
  function claimRow(c) {
    const n = lvl(c.status), ch = c.changed && daysAgo(c.changed) <= 7;
    const thr = c.direction === 'lower_better' ? `🟢 ≤ ${esc(c.green_txt || c.green)} · 🔴 ≥ ${esc(c.red_txt || c.red)}` : `🟢 ≥ ${esc(c.green_txt || c.green)} · 🔴 ≤ ${esc(c.red_txt || c.red)}`;
    const L = c.latest || {}, P = c.prev || {};
    return `<tr class="dp" data-dp="1"><td>${dots(n)} <b>${esc(c.tenet_n ? c.tenet_n + '. ' : '')}${esc(c.title)}</b>${c.conviction != null ? `<div class="tw-meta">Conviction ${esc(c.conviction)}/10</div>` : ''}</td>
      <td>${esc(c.metric)}<div class="tw-meta">${esc(c.unit || '')}</div></td><td class="n">${thr}</td>
      <td class="n ${n > 0 ? 'c-pos' : n < 0 ? 'c-neg' : ''}"><b>${esc(L.txt != null ? L.txt : L.v)}</b><div class="tw-meta">${esc(L.d || '')}</div></td>
      <td class="n">${esc(P.txt != null ? P.txt : (P.v != null ? P.v : 'n/a'))}<div class="tw-meta">${esc(P.d || '')}</div></td>
      <td>${spark(c.history)}</td>
      <td>${ch ? '⚡ ' : ''}${esc(c.changed || '')}${c.prev_status && c.prev_status !== c.status ? `<div class="tw-meta">was ${esc(c.prev_status)}</div>` : ''}</td>
      <td>${esc(c.next_check || '')}<div class="tw-meta">${esc(c.cadence || '')}</div></td>
      <td>${c.source_url ? `<a href="${esc(c.source_url)}" target="_blank" rel="noopener">${esc(c.source || 'source')}</a>` : esc(c.source || '')}${c.why ? `<div class="tw-meta">${esc(c.why)}</div>` : ''}</td></tr>`;
  }
  function stockHtml(doc, key) {
    const cl = doc.claims || [], cnt = { p: 0, z: 0, n: 0 };
    cl.forEach(c => { const v = lvl(c.status); v > 0 ? cnt.p++ : v < 0 ? cnt.n++ : cnt.z++; });
    const net = cl.length ? cl.reduce((a, c) => a + lvl(c.status), 0) / cl.length : 0;
    const r = net >= 1.25 ? 2 : net >= 0.4 ? 1 : net <= -1.25 ? -2 : net <= -0.4 ? -1 : 0;
    const kills = doc.kill || [], tripped = kills.filter(k => k.tripped);
    const recent = cl.filter(c => c.changed && daysAgo(c.changed) <= 7);
    const take = `${dots(r)} <b>Thesis watch: ${word(r)}.</b> ${cnt.p} of ${cl.length} claims on track, ${cnt.n} off track, ${cnt.z} in between${tripped.length ? `; <b class="c-neg">${tripped.length} kill criterion tripped</b>` : '; no kill criterion tripped'}${recent.length ? `; ⚡ ${recent.length} changed in the last 7 days` : ''}.`;
    return `<section class="panel tw-wrap"><div class="panel-h"><h2>Thesis watch · ${esc(doc.company || key)}</h2><span class="sub">${esc(doc.stance || '')} · as of ${esc(doc.as_of || '')} · checked ${esc(doc.cadence || 'weekdays')} by the thesis-watch skill; alerts go to Slack when a claim changes state</span></div>
      <div class="tw-take">${take}</div>
      ${recent.length ? `<ul>${recent.map(c => `<li class="dp" data-dp="1">⚡ ${dots(lvl(c.status))} <b>${esc(c.title)}</b>: ${esc(c.metric)} ${esc((c.latest || {}).txt || '')} (${esc((c.latest || {}).d || '')}), was ${esc(c.prev_status || 'n/a')}. ${esc(c.why || '')}</li>`).join('')}</ul>` : ''}
      <div class="tw-scroll"><table class="tw-tbl" data-twt="claims"><thead><tr><th>Claim</th><th>What we watch</th><th>Thresholds</th><th>Latest</th><th>Prior</th><th>Trend</th><th>Changed state</th><th>Next check</th><th>Source</th></tr></thead><tbody>${cl.map(claimRow).join('')}</tbody></table></div>
      <h3>Kill criteria</h3>${kills.length ? kills.map(k => `<div class="tw-kill dp ${k.tripped ? '' : 'ok'}" data-dp="1">${dots(k.tripped ? -2 : 0)} <b>${esc(k.text)}</b><div class="tw-meta">${['Now: ' + (k.now || 'n/a'), k.d, k.source].filter(Boolean).map(esc).join(' · ')}</div></div>`).join('') : '<p class="sub">None set yet.</p>'}
      ${(doc.gaps || []).length ? `<details class="tw-d"><summary>Gaps (claims with no checkable number yet)</summary><ul>${doc.gaps.map(g => `<li>${esc(g)}</li>`).join('')}</ul></details>` : ''}
      <details class="tw-d"><summary>How it works</summary><ul>
        <li>Each claim is a tenet of the thesis (META thesis owner) tied to one number we can check, from SRS data first (Visible Alpha, Taiwan monthly revenue, Korea exports, Snowflake datasets, FactSet).</li>
        <li>🟢 at or beyond the green threshold, 🔴 at or beyond the red one, neutral in between; two dots when the reading is beyond its threshold by more than half the gap between them.</li>
        <li>⚡ marks a claim that changed state in the last 7 days. A change sends a Slack message to Bobby and a task to the thesis owner.</li>
        <li>Kill criteria are the readings that would make us exit, set with the thesis and checked on the same run.</li></ul></details></section>
      <section class="panel tw-wrap"><details class="tw-d" ${S.boardOpen ? 'open' : ''} data-twboard="1"><summary>All watched names (${Object.keys(S.docs).length})</summary>${boardHtml()}</details></section>`;
  }
  function boardRows() {
    return Object.entries(S.docs).map(([k, d]) => {
      const cl = d.claims || [], v = cl.map(c => lvl(c.status)), net = v.length ? v.reduce((a, b) => a + b, 0) / v.length : 0;
      const last = cl.map(c => c.changed || '').sort().pop() || '';
      return { key: k, company: d.company || k, stance: d.stance || '', p: v.filter(x => x > 0).length, z: v.filter(x => x === 0).length, n: v.filter(x => x < 0).length,
        score: net, kill: (d.kill || []).filter(x => x.tripped).length, last, as_of: d.as_of || '' };
    });
  }
  function boardHtml() {
    let rows = boardRows(); const q = S.bq.toLowerCase();
    if (q) rows = rows.filter(r => JSON.stringify(r).toLowerCase().includes(q));
    if (S.bf.has('off')) rows = rows.filter(r => r.n > 0); if (S.bf.has('kill')) rows = rows.filter(r => r.kill > 0); if (S.bf.has('new')) rows = rows.filter(r => daysAgo(r.last) <= 7);
    const [k, d] = S.sort; rows.sort((a, b) => (typeof a[k] === 'string' ? String(a[k]).localeCompare(b[k]) : a[k] - b[k]) * d);
    const th = (key, l) => `<th data-tws="${key}">${l}${k === key ? (d > 0 ? ' ▲' : ' ▼') : ''}</th>`;
    const total = Object.keys(S.docs).length;
    return `<div class="tw-bar"><input data-twq="1" placeholder="Search name or stance" value="${esc(S.bq)}" size="24">
      ${[['off', 'Has a claim off track'], ['kill', 'Kill criterion tripped'], ['new', 'Changed in 7 days']].map(([f, l]) => `<button data-twf="${f}" class="${S.bf.has(f) ? 'on' : ''}">${l}</button>`).join('')}
      <span class="tw-meta" style="margin-left:auto">Showing ${rows.length} of ${total}</span></div>
      <div class="tw-scroll" style="max-height:50vh"><table class="tw-tbl"><thead><tr>${th('company', 'Company')}${th('score', 'Read')}${th('stance', 'Stance')}${th('p', '🟢 On track')}${th('z', 'In between')}${th('n', '🔴 Off track')}${th('kill', 'Kill tripped')}${th('last', 'Last change')}${th('as_of', 'As of')}</tr></thead><tbody>${rows.map(r => {
        const rr = r.score >= 1.25 ? 2 : r.score >= 0.4 ? 1 : r.score <= -1.25 ? -2 : r.score <= -0.4 ? -1 : 0;
        return `<tr class="dp" data-dp="1"><td><a href="#stocks/${encodeURIComponent(r.key)}/tw">${esc(r.company)}</a></td><td>${dots(rr)} ${word(rr)}</td><td>${esc(r.stance)}</td><td class="n c-pos">${r.p}</td><td class="n">${r.z}</td><td class="n c-neg">${r.n}</td><td class="n ${r.kill ? 'c-neg' : ''}">${r.kill}</td><td>${daysAgo(r.last) <= 7 ? '⚡ ' : ''}${esc(r.last)}</td><td>${esc(r.as_of)}</td></tr>`;
      }).join('')}</tbody></table></div>`;
  }
  function paint() {
    const el = S.host; if (!el || !document.body.contains(el)) return; css();
    if (!S.ready) { el.innerHTML = '<section class="panel"><p class="sub">Loading thesis watch…</p></section>'; return; }
    if (S.err) { el.innerHTML = `<section class="panel"><p class="sub">${esc(S.err)}</p></section>`; return; }
    const key = S.key, doc = S.docs[key] || Object.entries(S.docs).find(([k, d]) => U(k) === U(key) || U(d.bbg) === U(key) || U((d.bbg || '').split(' ')[0]) === U(key))?.[1];
    el.innerHTML = doc ? stockHtml(doc, key) : `<section class="panel tw-wrap"><div class="panel-h"><h2>Thesis watch · ${esc(key)}</h2></div><p class="sub">No watched claims for this name yet. Ask Claude to "run thesis watch on ${esc(key)}" to set them up from the thesis tenets.</p><details class="tw-d" open><summary>All watched names (${Object.keys(S.docs).length})</summary>${boardHtml()}</details></section>`;
    const q = el.querySelector('[data-twq]'); if (q) q.addEventListener('input', () => { S.bq = q.value; clearTimeout(S.qt); S.qt = setTimeout(() => { S.boardOpen = true; paint(); const n = S.host.querySelector('[data-twq]'); if (n) { n.focus(); n.setSelectionRange(n.value.length, n.value.length); } }, 250); });
    el.querySelectorAll('[data-twf]').forEach(b => b.addEventListener('click', () => { const f = b.dataset.twf; S.bf.has(f) ? S.bf.delete(f) : S.bf.add(f); S.boardOpen = true; paint(); }));
    el.querySelectorAll('[data-tws]').forEach(t => t.addEventListener('click', () => { const k = t.dataset.tws; S.sort = [k, S.sort[0] === k ? -S.sort[1] : -1]; S.boardOpen = true; paint(); }));
    const bd = el.querySelector('[data-twboard]'); if (bd) bd.addEventListener('toggle', () => { S.boardOpen = bd.open; });
    el.querySelectorAll('table[data-twt] thead th').forEach((th, i) => th.addEventListener('click', () => {
      const tb = th.closest('table'), body = tb.tBodies[0], d = th.dataset.dir === '-1' ? 1 : -1; th.dataset.dir = d;
      [...body.rows].sort((a, b) => a.cells[i].innerText.localeCompare(b.cells[i].innerText, undefined, { numeric: true }) * d).forEach(r => body.appendChild(r));
    }));
  }
  function start() {
    if (S.started) return; S.started = true;
    const testDb = window.__twTestDb;   /* layout checks only: a stand-in database with sample documents */
    if (!testDb && !(window.claude && typeof window.claude.use === 'function')) { S.ready = true; S.err = 'The database is not available here.'; paint(); return; }
    (testDb ? Promise.resolve(testDb) : window.claude.use('db')).then(db => {
      if (!db) { S.ready = true; S.err = 'The database is not available here.'; paint(); return; }
      db.collection('thesis_watch').onSnapshot(snap => { S.docs = {}; snap.docs.forEach(d => { if (!String(d.id).startsWith('_')) S.docs[d.id] = plain(d.data()); }); S.ready = true; paint(); },
        e => { S.ready = true; S.err = 'Thesis watch could not load: ' + (e && e.message || e); paint(); });
    }).catch(e => { S.ready = true; S.err = 'Thesis watch could not load: ' + (e && e.message || e); paint(); });
  }
  window.__twView = function (key, el) { S.host = el; S.key = key; start(); paint(); };

  /* "Thesis watch" link next to the Stocks sub-tabs; on #stocks/<key>/tw it takes over #sk-body (same approach as li-tab). */
  function inject() {
    const h = (location.hash || '').slice(1).split('/'); if (h[0] !== 'stocks' || !h[1]) return;
    const key = decodeURIComponent(h[1]), sub = h[2] || '', body = document.getElementById('sk-body'); if (!body) return;
    const vs = document.getElementById('v-stocks') || document;
    let link = vs.querySelector('a[data-tw-link]');
    if (!link || link.dataset.twLink !== key) {
      if (link) link.remove();
      const anchor = vs.querySelector('a[data-li-link]') || [...vs.querySelectorAll('a[href^="#stocks/"]')].filter(a => (a.getAttribute('href') || '').split('/').length >= 3 && decodeURIComponent((a.getAttribute('href') || '').split('/')[1]) === key).pop();
      if (!anchor) return;
      const a = document.createElement('a'); a.href = '#stocks/' + encodeURIComponent(key) + '/tw'; a.textContent = 'Thesis watch'; a.dataset.twLink = key; a.className = anchor.className; anchor.after(a);
    }
    link = vs.querySelector('a[data-tw-link]');
    if (link) { if (sub === 'tw') link.setAttribute('aria-current', 'page'); else link.removeAttribute('aria-current'); }
    if (sub !== 'tw') return;
    if (body.dataset.tw === key && body.querySelector('.tw-wrap')) return;
    vs.querySelectorAll('a[href^="#stocks/"][aria-current]').forEach(x => { if (x !== link) x.removeAttribute('aria-current'); });
    body.dataset.tw = key; window.__twView(key, body);
  }
  const obs = new MutationObserver(() => { clearTimeout(S.t); S.t = setTimeout(() => { const b = document.getElementById('sk-body'); if (b && !(location.hash || '').endsWith('/tw')) delete b.dataset.tw; inject(); }, 80); });
  function watch() { const vs = document.getElementById('v-stocks'); if (vs && !vs.dataset.twObs) { vs.dataset.twObs = '1'; obs.observe(vs, { childList: true, subtree: true }); } }
  window.addEventListener('hashchange', () => setTimeout(() => { watch(); const b = document.getElementById('sk-body'); if (b) delete b.dataset.tw; inject(); }, 40));
  setTimeout(() => { watch(); inject(); }, 600);
})();

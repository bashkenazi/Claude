/* ideas-fb v1 (Bobby, 2026-12-13): "Your take" feedback on every idea we recommend (META ideas callouts, META weekly pitches,
   Ideas tab cards). Bobby picks Pursue / Watch / Pass / Wrong direction and writes what he thinks; we save the price at triage
   and score later how good the triage was (direction-adjusted return since triage), so the scout learns which ideas resonate.
   db: idea_feedback/<key> {key, ticker, direction, headline, source, verdict, why, at, px0, px0_date, fs, edits[]}.
   Placeholders: <div class="idf" data-idf="<key>" data-tk data-dir data-head data-src></div>; Ideas-tab article.idea cards are decorated.
   v1.1 (2026-12-23): optional data-fs (FactSet id) and data-ctx (JSON: the idea board's state when the verdict is given, saved as ctx
   and to Supabase idea_feedback.context for calibration); F.save and F.paint are exposed so the Idea board's row buttons can save. */
(function () {
  if (window.__IDF) return;
  const F = window.__IDF = { db: null, mcp: null, fb: {}, by: new Map(), px: {}, pxAt: 0, open: null, started: false };
  const E = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const U = s => String(s || '').toUpperCase().replace(/[-_.]+/g, ' ').replace(/\s+/g, ' ').trim();
  const hash = s => { let h = 5381; for (let i = 0; i < s.length; i++) h = ((h << 5) + h + s.charCodeAt(i)) >>> 0; return h.toString(36); };
  const today = () => new Date().toISOString().slice(0, 10);
  const VERD = [['pursue', '✓ Pursue', 'Worth work: put it in the pipeline'], ['watch', '👀 Watch', 'Interesting, not yet'], ['pass', '✕ Pass', 'Not for me'], ['flip', '⇄ Wrong direction', 'I would do the opposite trade']];
  const VL = Object.fromEntries(VERD.map(v => [v[0], v[1]]));
  const pct = v => v == null || !isFinite(v) ? '–' : (v >= 0 ? '+' : '') + (v * 100).toFixed(1) + '%';

  function css() {
    if (document.getElementById('idf-css')) return;
    const s = document.createElement('style'); s.id = 'idf-css';
    s.textContent = `.idf{margin-top:8px;border-top:1px dashed var(--rule,#e5e7eb);padding-top:6px}.idf .idf-h{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.idf button.v{font:inherit;font-size:12px;padding:2px 8px;border:1px solid var(--rule,#e5e7eb);border-radius:6px;background:transparent;color:inherit;cursor:pointer}
.idf button.v.on{background:var(--accent-soft,#e8f0fe);border-color:currentColor;font-weight:600}.idf textarea{width:100%;font:inherit;font-size:13px;margin-top:6px;padding:6px;border:1px solid var(--rule,#e5e7eb);border-radius:6px;background:var(--surface);color:inherit}
.idf .idf-s{font-size:12px;color:var(--muted,#6b7280)}.idf .idf-why{font-size:13px;margin-top:4px}.idf .up{color:var(--pos)}.idf .dn{color:var(--neg)}
.idf-score table{width:100%;border-collapse:collapse;font-size:13px}.idf-score th,.idf-score td{padding:4px 6px;border-bottom:1px solid var(--rule,#e5e7eb);text-align:left}.idf-score td.n,.idf-score th.n{text-align:right}`;
    document.head.appendChild(s);
  }

  // ---------- data ----------
  async function start() {
    if (F.started) return; F.started = true; css();
    try { F.db = window.claude && window.claude.use ? await window.claude.use('db') : null; } catch (e) {}
    try { F.mcp = window.claude && window.claude.use ? await window.claude.use('mcp') : null; } catch (e) {}
    if (F.db) {
      try { const u = await F.db.doc('rr/universe').get(); if (u.exists) (JSON.parse(JSON.stringify(u.data())).names || []).forEach(n => [n.t, n.bbg, n.va].forEach(k => { if (k && !F.by.has(U(k))) F.by.set(U(k), n); })); } catch (e) {}
      F.db.collection('idea_feedback').onSnapshot(s => { const m = {}; s.docs.forEach(d => { m[d.id] = JSON.parse(JSON.stringify(d.data())); }); F.fb = m; paintAll(); refreshPx(); setTimeout(syncAll, 3000); }, () => {});
    }
    new MutationObserver(() => { clearTimeout(F.t); F.t = setTimeout(scan, 150); }).observe(document.body, { childList: true, subtree: true });
    scan();
  }
  function fsId(tk) {
    const k = U(tk); const n = F.by.get(k) || F.by.get(k + ' US') || F.by.get(k.replace(/ JP$/, ' JT'));
    if (n && n.fs) return n.fs;
    if (/^[A-Z.]{1,6}$/.test(k)) return k + '-US';
    return null;
  }
  async function lastPx(ids) {
    if (!F.mcp || !ids.length) return {};
    const s0 = new Date(Date.now() - 12 * 864e5).toISOString().slice(0, 10), out = {};
    for (let i = 0; i < ids.length; i += 50) {
      try {
        const r = await F.mcp.callTool('FactSet', 'FactSet_GlobalPrices', { ids: ids.slice(i, i + 50), data_type: 'prices', startDate: s0, endDate: today(), frequency: 'D', fields: ['price'], adjust: 'SPLIT', request_id: 'idf-px' }, { cache: { staleTime: 6 * 3600e3, gcTime: 864e5 } });
        ((r && r.payload && r.payload.data) || []).forEach(x => { if (x && isFinite(x.price) && (!out[x.requestId] || x.date >= out[x.requestId].d)) out[x.requestId] = { p: +x.price, d: x.date }; });
      } catch (e) { F.pxErr = (e && (e.code || e.message)) || 'price error'; }
    }
    return out;
  }
  async function refreshPx() {
    if (Date.now() - F.pxAt < 6 * 3600e3 && Object.keys(F.px).length) return;
    const ids = [...new Set(Object.values(F.fb).map(x => x.fs).filter(Boolean))]; if (!ids.length) return;
    F.pxAt = Date.now(); Object.assign(F.px, await lastPx(ids)); paintAll();
  }
  const ret = x => { const now = x && x.fs && F.px[x.fs]; if (!now || !x.px0) return null; const r = now.p / x.px0 - 1; return x.direction === 'short' ? -r : r; };


  // central copy: Supabase public.idea_feedback (project hftouzahniiwigcchvje), upserted on every save
  const q = v => v == null || v === '' ? 'null' : "'" + String(v).replace(/'/g, "''") + "'";
  const qn = v => v == null || !isFinite(+v) ? 'null' : String(+v);
  async function sbUpsert(d) {
    if (!F.mcp || !d || !d.key) return false;
    const sql = `insert into public.idea_feedback (key,ticker,fs_id,direction,headline,source,verdict,why,triaged_at,px0,px0_date,edits,pipeline_status,context,updated_at) values (${q(d.key)},${q(d.ticker)},${q(d.fs)},${q(d.direction === 'short' ? 'short' : 'long')},${q(d.headline)},${q(d.source)},${q(d.verdict)},${q(d.why)},${q(d.at)},${qn(d.px0)},${q(d.px0_date)},${q(JSON.stringify(d.edits || []))}::jsonb,${q(d.pipeline_status)},${d.ctx ? q(JSON.stringify(d.ctx)) + '::jsonb' : 'null'},now()) on conflict (key) do update set ticker=excluded.ticker,fs_id=excluded.fs_id,direction=excluded.direction,headline=excluded.headline,source=excluded.source,verdict=excluded.verdict,why=excluded.why,triaged_at=excluded.triaged_at,px0=excluded.px0,px0_date=excluded.px0_date,edits=excluded.edits,pipeline_status=case when excluded.pipeline_status='pending' and idea_feedback.pipeline_status='added' then 'added' else excluded.pipeline_status end,context=coalesce(excluded.context,idea_feedback.context),updated_at=now()`;
    try { await F.mcp.callTool('Supabase', 'execute_sql', { project_id: 'hftouzahniiwigcchvje', query: sql }); return true; } catch (e) { F.sbErr = (e && (e.code || e.message)) || 'Supabase error'; return false; }
  }
  async function syncAll() {
    if (F.syncing || !F.db) return; F.syncing = true;
    for (const [k, d] of Object.entries(F.fb)) { if (d && d.at && d.sb_at !== d.at) { if (await sbUpsert(d)) { d.sb_at = d.at; try { await F.db.collection('idea_feedback').doc(k).set(JSON.parse(JSON.stringify(d))); } catch (e) {} } } }
    F.syncing = false;
  }
  async function save(key, meta, patch) {
    (F.recent = F.recent || {})[key] = 1;
    const cur = F.fb[key] || {};
    const doc = Object.assign({ key, ticker: meta.tk, direction: meta.dir || 'long', headline: meta.head, source: meta.src }, cur, patch, { at: new Date().toISOString() });
    if (!doc.fs && meta.fs) doc.fs = meta.fs;
    if (!doc.fs) doc.fs = fsId(doc.ticker);
    if ('verdict' in patch && meta.ctx) doc.ctx = meta.ctx;
    if ('verdict' in patch) { if (doc.verdict === 'pursue') { if (doc.pipeline_status !== 'added') doc.pipeline_status = 'pending'; if (!doc.pursued_at) doc.pursued_at = new Date().toISOString(); } else if (doc.pipeline_status) doc.pipeline_status = 'removed'; }
    if (doc.px0 == null && doc.fs) { const p = (await lastPx([doc.fs]))[doc.fs]; if (p) { doc.px0 = p.p; doc.px0_date = p.d; } }
    doc.edits = (cur.edits || []).concat([{ at: doc.at, verdict: doc.verdict || null, why: (doc.why || '').slice(0, 300) }]).slice(-10);
    F.fb[key] = doc; paintAll();
    if (await sbUpsert(doc)) doc.sb_at = doc.at;
    if (F.db) { try { await F.db.collection('idea_feedback').doc(key).set(JSON.parse(JSON.stringify(doc))); } catch (e) { F.err = 'Could not save: ' + (e && e.message || e); paintAll(); } }
  }

  // ---------- UI ----------
  function metaOf(el) { let ctx = null; try { ctx = el.dataset.ctx ? JSON.parse(el.dataset.ctx) : null; } catch (e) {} return { tk: el.dataset.tk || '', dir: (el.dataset.dir || 'long').toLowerCase().includes('short') ? 'short' : 'long', head: el.dataset.head || '', src: el.dataset.src || '', fs: el.dataset.fs || '', ctx }; }
  function render(el) {
    const key = el.dataset.idf, x = F.fb[key] || {}, m = metaOf(el), r = ret(x), open = F.open === key;
    const ta = el.querySelector('textarea'); if (open && ta && document.activeElement === ta) return;
    const sig = JSON.stringify([x.verdict, x.why, x.px0, r, open]); if (el.dataset.sig === sig) return; el.dataset.sig = sig;
    el.innerHTML = `<div class="idf-h"><span class="idf-s"><b>Your take:</b></span>${VERD.map(([v, l, t]) => `<button type="button" class="v${x.verdict === v ? ' on' : ''}" data-idfv="${v}" title="${E(t)}">${l}</button>`).join('')}
      <button type="button" class="v" data-idfw="1">💬 ${x.why ? 'Edit note' : 'What I think'}</button>
      ${x.verdict ? `<span class="idf-s">triaged ${E(String(x.at || '').slice(0, 10))}${x.px0 ? ` at ${E(x.px0)}` : ''}${r != null ? ` · since: <b class="${r >= 0 ? 'up' : 'dn'}">${pct(r)}</b> ${m.dir === 'short' ? '(short)' : ''}` : ''}</span>` : ''}</div>
      ${x.why && !open ? `<div class="idf-why">${E(x.why)}</div>` : ''}
      ${open ? `<textarea rows="3" placeholder="What do you think of this idea? What resonates or doesn't, what would make it work, what's missing (valuation, catalyst, crowding, already known)…">${E(x.why || '')}</textarea><div class="idf-h" style="margin-top:4px"><button type="button" class="v on" data-idfs="1">Save</button><button type="button" class="v" data-idfx="1">Cancel</button><span class="idf-s">Ctrl/⌘+Enter saves · goes to the scout so it learns what you look for</span></div>` : ''}`;
    if (open) { const t = el.querySelector('textarea'); if (t && document.activeElement !== t) { t.focus(); t.addEventListener('keydown', e => { if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) el.querySelector('[data-idfs]').click(); if (e.key === 'Escape') { F.open = null; render(el); } }); } }
  }
  document.addEventListener('click', e => {
    const b = e.target.closest && e.target.closest('[data-idfv],[data-idfw],[data-idfs],[data-idfx]'); if (!b) return;
    const el = b.closest('.idf'); if (!el) return; e.preventDefault(); e.stopPropagation();
    const key = el.dataset.idf, m = metaOf(el), x = F.fb[key] || {};
    if (b.dataset.idfv) { const v = b.dataset.idfv; save(key, m, { verdict: x.verdict === v ? null : v }); if (x.verdict !== v && !x.why) { F.open = key; } return; }
    if (b.dataset.idfw) { F.open = F.open === key ? null : key; el.dataset.sig = ''; render(el); return; }
    if (b.dataset.idfx) { F.open = null; el.dataset.sig = ''; render(el); return; }
    if (b.dataset.idfs) { const t = el.querySelector('textarea'); F.open = null; save(key, m, { why: (t && t.value || '').trim() }); }
  }, true);

  // Ideas tab (idea-generator cards): add a placeholder to each article.idea
  function decorateIdeasTab() {
    document.querySelectorAll('.view[data-view="ideas"] article.idea').forEach(a => {
      if (a.querySelector(':scope > .idf')) return;
      const tkEl = a.querySelector('.top .tk, .top .tk-chip'), tk = tkEl ? tkEl.textContent.trim() : '';
      const head = ((a.querySelector('p b') || {}).textContent || (a.querySelector('.top b') || {}).textContent || '').trim();
      if (!tk && !head) return;
      const chip = [...a.querySelectorAll('.top .chip')].map(c => c.textContent).join(' ').toLowerCase();
      const d = document.createElement('div'); d.className = 'idf';
      d.dataset.idf = 'gen-' + hash(U(tk) + '|' + head.slice(0, 120)); d.dataset.tk = tk; d.dataset.head = head.slice(0, 300); d.dataset.src = 'ideas-tab';
      d.dataset.dir = /short/.test(chip) ? 'short' : 'long';
      a.appendChild(d);
    });
  }
  function scan() { decorateIdeasTab(); pursuedUI(); document.querySelectorAll('.idf[data-idf]').forEach(render); scorePanel(); }
  function paintAll() { pursuedUI(); document.querySelectorAll('.idf[data-idf]').forEach(el => { el.dataset.sig = ''; render(el); }); scorePanel(); }



  // ---------- resurfacing: new Supabase datapoints since Bobby's take (any verdict) ----------
  const nk = t => U(t).replace(/ (US|UW|UN|UQ|EQUITY)$/, '');
  async function sbNew() {
    if (!F.mcp || Date.now() - (F.ndAt || 0) < 30 * 60e3) return;
    const xs = Object.values(F.fb).filter(x => x && x.verdict && x.ticker && x.at); if (!xs.length) return; F.ndAt = Date.now();
    const vals = xs.map(x => `(${q(nk(x.ticker))},${q(x.key)},${q(x.at)}::timestamptz)`).join(',');
    const sql = `with t(tk,key,since) as (values ${vals}) select t.key, count(e.id) n, max(e.event_date)::text last, (array_agg(left(e.evidence_text,220) order by e.created_at desc))[1:3] top, (array_agg(e.id order by e.created_at desc))[1:5] ids from t join public.research r on upper(regexp_replace(regexp_replace(r.ticker,'[-_.]+',' ','g'),' (US|UW|UN|UQ)$','')) = t.tk join public.research_evidence e on e.research_id = r.id and e.created_at > t.since group by t.key`;
    try { const r = await F.mcp.callTool('Supabase', 'execute_sql', { project_id: 'hftouzahniiwigcchvje', query: sql });
      let rows = r && r.payload && (r.payload.data || r.payload.result || r.payload); if (typeof rows === 'string') { const m = rows.match(/\[[\s\S]*\]/); rows = m ? JSON.parse(m[0]) : []; }
      F.nd = {}; (Array.isArray(rows) ? rows : []).forEach(x => { if (x && x.key && +x.n > 0) F.nd[x.key] = x; }); F.ndSig = Date.now(); pursuedUI(true);
    } catch (e) {}
  }
  const ndBadge = x => { const n = (F.nd || {})[x.key]; return n ? `<span class="chip s-positive" title="New datapoints in Supabase since your take">↻ ${n.n} new datapoint${+n.n > 1 ? 's' : ''} since your take</span>` : ''; };
  const ndList = x => { const n = (F.nd || {})[x.key]; return n && Array.isArray(n.top) && n.top.length ? `<ul class="b sub">${n.top.map((t, i) => `<li>${E(t)}${n.ids && n.ids[i] ? ` <span class="mono">(SB ${E(n.ids[i])})</span>` : ''}</li>`).join('')}</ul>` : ''; };

  // ---------- Pursued (Ideas view sub-tab) and Pipeline (added from Pursue) ----------
  async function sbStatus() {
    if (!F.mcp || Date.now() - (F.stAt || 0) < 10 * 60e3) return; F.stAt = Date.now();
    try { const r = await F.mcp.callTool('Supabase', 'execute_sql', { project_id: 'hftouzahniiwigcchvje', query: "select key, pipeline_status, pipeline_added_at, notion_url from public.idea_feedback where verdict = 'pursue' or pipeline_status is not null" });
      let rows = r && r.payload && (r.payload.data || r.payload.result || r.payload); if (typeof rows === 'string') { const m = rows.match(/\[[\s\S]*\]/); rows = m ? JSON.parse(m[0]) : []; }
      F.st = {}; (Array.isArray(rows) ? rows : []).forEach(x => { if (x && x.key) F.st[x.key] = x; }); pursuedUI(true);
    } catch (e) {}
  }
  const pursued = () => Object.values(F.fb).filter(x => x && x.verdict === 'pursue').sort((a, b) => String(b.pursued_at || b.at).localeCompare(String(a.pursued_at || a.at)));
  function pCard(x) {
    const r = ret(x), st = (F.st || {})[x.key] || {}, inNotion = st.pipeline_status === 'added' || x.pipeline_status === 'added';
    return `<article class="pl-card ${x.direction === 'short' ? 'short' : 'long'}"><div class="pl-h"><span class="tk-chip">${E(x.ticker)}</span> <span class="chip ${x.direction === 'short' ? 'dn' : 'up'}">${E(x.direction)}</span><span class="chip out">${E(VL[x.verdict] || '')} ${E(String((x.verdict === 'pursue' ? x.pursued_at : 0) || x.at).slice(0, 10))}</span>${x.verdict !== 'pursue' ? '' : inNotion ? '<span class="chip a-aligned">in Notion pipeline</span>' : '<span class="chip">Notion pipeline: queued</span>'}${ndBadge(x)}<span class="pl-up mono ${r == null ? '' : r >= 0 ? 'c-pos' : 'c-neg'}">${r == null ? '' : pct(r) + ' since'}</span></div>
      <p class="pl-pitch">${E(x.headline || '')}</p>${ndList(x)}${x.why ? `<div class="sub"><b>Your note:</b> ${E(x.why)}</div>` : ''}
      <div class="pl-meta sub">from ${E(x.source || '')}${x.px0 ? ` · triaged at ${E(x.px0)} (${E(x.px0_date || '')})` : ''}${st.notion_url && /^https:\/\//.test(st.notion_url) ? ` · <a class="ext" href="${E(st.notion_url)}" target="_blank" rel="noopener">Notion entry</a>` : ''}</div>
      <div class="idf" data-idf="${E(x.key)}" data-tk="${E(x.ticker)}" data-dir="${E(x.direction)}" data-head="${E(String(x.headline || '').slice(0, 300))}" data-src="${E(x.source || '')}"></div></article>`;
  }
  function tabSec(vI, seg, id, it, label, html, sig, force) {
    if (seg && !seg.querySelector(`[data-v="${it}"]`)) {
      const b = document.createElement('button'); b.type = 'button'; b.dataset.v = it; b.setAttribute('aria-pressed', 'false');
      const ref = seg.querySelector(it === 'pursued' ? '[data-v="pipeline"]' : '[data-v="pursued"]') || seg.querySelector('[data-v="pipeline"]'); ref ? ref.after(b) : seg.appendChild(b);
      b.addEventListener('click', () => { seg.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', String(x === b))); vI.querySelectorAll('[data-it]').forEach(el => { el.style.display = el.dataset.it === it ? '' : 'none'; }); });
    }
    if (seg) seg.querySelectorAll(`[data-v="${it}"]`).forEach(b => { if (b.textContent !== label) b.textContent = label; });
    let sec = document.getElementById(id);
    if (!sec) { sec = document.createElement('section'); sec.className = 'panel'; sec.id = id; sec.dataset.it = it; const ref = document.getElementById('id-ideas'); ref ? ref.before(sec) : vI.appendChild(sec); const on = seg && seg.querySelector('[aria-pressed="true"]'); if (on && on.dataset.v && on.dataset.v !== it) sec.style.display = 'none'; }
    if (force || sec.dataset.sig !== sig) { sec.dataset.sig = sig; sec.innerHTML = html; }
  }
  function pursuedUI(force) {
    const vI = document.getElementById('v-ideas'); if (!vI) return;
    const seg = vI.querySelector('#it-type');
    const all = Object.values(F.fb).filter(x => x && x.verdict);
    const xs = pursued(), ws = all.filter(x => x.verdict === 'watch').sort((a, b) => String(b.at).localeCompare(String(a.at)));
    const rs = all.filter(x => (F.nd || {})[x.key]).sort((a, b) => String(((F.nd || {})[b.key] || {}).last).localeCompare(String(((F.nd || {})[a.key] || {}).last)));
    const sigOf = a => a.map(x => x.key + x.verdict + (x.why || '').length + ((F.st || {})[x.key] || {}).pipeline_status + (((F.nd || {})[x.key] || {}).n || 0)).join('|') + Object.keys(F.px).length;
    tabSec(vI, seg, 'idf-pursued', 'pursued', 'Pursued' + (xs.length ? ' (' + xs.length + ')' : ''),
      `<div class="panel-h"><h2>Pursued · ideas you marked ✓ Pursue or ＋ Pipeline</h2><span class="muted">${xs.length} · each is added to the Pipeline here and queued for the Notion Ideas Pipeline</span></div>` + (xs.length ? `<div class="pl-list">${xs.map(pCard).join('')}</div>` : '<p class="empty-panel">Nothing pursued yet. Click ✓ Pursue under any idea, or ＋ Pipeline on the Idea board.</p>'), sigOf(xs), force);
    tabSec(vI, seg, 'idf-watch', 'watch', 'Watch' + (ws.length ? ' (' + ws.length + ')' : ''),
      `<div class="panel-h"><h2>Watch · ideas you marked 👀 Watch</h2><span class="muted">${ws.length} · interesting, not yet</span></div>` + (ws.length ? `<div class="pl-list">${ws.map(pCard).join('')}</div>` : '<p class="empty-panel">Nothing on watch. Click 👀 Watch under any idea.</p>'), sigOf(ws), force);
    // resurfaced: any triaged idea (pursued, watch, passed, wrong direction) with new datapoints since the take, shown at the top of New ideas
    let rz = document.getElementById('idf-resurf'); const idd = document.getElementById('id-ideas');
    if (rs.length && idd) {
      if (!rz) { rz = document.createElement('div'); rz.id = 'idf-resurf'; idd.prepend(rz); }
      const sig = sigOf(rs); if (force || rz.dataset.sig !== sig) { rz.dataset.sig = sig; rz.innerHTML = `<div class="panel-h"><h2>↻ Resurfaced · new datapoints on ideas you already triaged</h2><span class="muted">${rs.length} · pursued, watch, passed or wrong direction</span></div><div class="pl-list">${rs.map(pCard).join('')}</div>`; }
    } else if (rz) rz.remove();
    // New ideas stays fresh: hide idea cards you already triaged (they live in Pursued / Watch / the triage record, and come back via Resurfaced)
    if (idd) idd.querySelectorAll('article.idea').forEach(a => { const f = a.querySelector(':scope > .idf'), x = f && F.fb[f.dataset.idf]; const hide = !!(x && x.verdict) && F.open !== f.dataset.idf && !(F.recent || {})[f.dataset.idf]; if (a.hidden !== hide) a.hidden = hide; });
    // Pipeline: added-from-Pursue block
    const plh = document.getElementById('pl-host'), sig = sigOf(xs);
    if (plh) {
      let pb = document.getElementById('idf-pl');
      if (!pb && xs.length) { pb = document.createElement('section'); pb.className = 'panel'; pb.id = 'idf-pl'; const ctl = plh.querySelector('.ctl'); ctl ? ctl.before(pb) : plh.appendChild(pb); }
      if (pb) { if (!xs.length) pb.remove(); else if (force || pb.dataset.sig !== sig) { pb.dataset.sig = sig; pb.innerHTML = `<div class="panel-h"><h2>Added from ✓ Pursue</h2><span class="muted">${xs.length} · status: pursued idea</span></div><div class="pl-list">${xs.map(x => pCard(x).replace(/<div class="idf"[^>]*><\/div>/, '')).join('')}</div>`; } }
    }
    sbStatus(); sbNew();
  }

  // ---------- triage scorecard (top of the Ideas views) ----------
  function scorePanel() {
    const host = document.getElementById('v-meta-ideas') || document.querySelector('.view[data-view="ideas"]'); if (!host) return;
    let p = document.getElementById('idf-score');
    const xs = Object.values(F.fb).filter(x => x && x.verdict).sort((a, b) => String(b.at).localeCompare(String(a.at)));
    const html = scoreHtml(xs);
    if (!p) { p = document.createElement('section'); p.className = 'panel idf-score'; p.id = 'idf-score'; host.prepend(p); }
    if (p.dataset.sig !== html.length + ':' + xs.length + ':' + Object.keys(F.px).length) { p.dataset.sig = html.length + ':' + xs.length + ':' + Object.keys(F.px).length; p.innerHTML = html; }
  }
  function scoreHtml(xs) {
    const g = { pursue: [], watch: [], pass: [], flip: [] }; xs.forEach(x => { if (g[x.verdict]) g[x.verdict].push(x); });
    const avg = a => { const r = a.map(ret).filter(v => v != null); return r.length ? r.reduce((s, v) => s + v, 0) / r.length : null; };
    const right = (x, r) => r == null ? null : x.verdict === 'pursue' ? r > 0 : x.verdict === 'pass' ? r <= 0.05 : x.verdict === 'flip' ? r < 0 : null;
    const graded = xs.map(x => right(x, ret(x))).filter(v => v != null), hit = graded.length ? graded.filter(Boolean).length / graded.length : null;
    const row = (k, l, rule) => `<tr><td>${l}</td><td class="n">${g[k].length}</td><td class="n">${pct(avg(g[k]))}</td><td class="idf-s">${rule}</td></tr>`;
    return `<div class="panel-h"><h2>Your triage record</h2><span class="muted">${xs.length} ideas triaged · ${hit == null ? 'hit rate n/a yet' : 'triage hit rate ' + Math.round(hit * 100) + '% of ' + graded.length}</span></div>
      <p class="sub">Every idea below has a <b>Your take</b> row: Pursue, Watch, Pass or Wrong direction, plus what you think. We save the price when you triage and track the direction-adjusted move since, so you can see how good the triage was and the scout learns which ideas resonate.Saved centrally to Supabase <span class="mono">idea_feedback</span>${F.sbErr ? ' <b>(Supabase copy failing: ' + E(F.sbErr) + ')</b>' : ''}.${F.pxErr ? ' <b>Prices could not load (' + E(F.pxErr) + ').</b>' : ''}</p>
      <table><thead><tr><th>Your call</th><th class="n">Ideas</th><th class="n">Avg move since (in the idea's direction)</th><th>Counts as right when</th></tr></thead><tbody>
      ${row('pursue', VL.pursue, 'the idea worked (move &gt; 0)')}${row('watch', VL.watch, 'not graded')}${row('pass', VL.pass, 'it did not work (move ≤ +5%)')}${row('flip', VL.flip, 'it went against the idea')}</tbody></table>
      ${xs.length ? `<details style="margin-top:8px"><summary>All triaged ideas (${xs.length})</summary><table><thead><tr><th>Date</th><th>Ticker</th><th>Idea</th><th>Your call</th><th class="n">Since</th><th>What you said</th></tr></thead><tbody>
      ${xs.map(x => { const r = ret(x), ok = right(x, r); return `<tr><td>${E(String(x.at).slice(0, 10))}</td><td>${E(x.ticker)} <span class="idf-s">${E(x.direction)}</span></td><td>${E(String(x.headline || '').slice(0, 140))}</td><td>${E(VL[x.verdict] || '')}${ok == null ? '' : ok ? ' ✓' : ' ✗'}</td><td class="n">${pct(r)}</td><td>${E(x.why || '')}</td></tr>`; }).join('')}</tbody></table></details>` : ''}`;
  }

  window.__IDF.start = start; F.save = save; F.paint = paintAll;
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();

/* ideas/board.js v1 (Bobby, 2026-12-23): the Idea board on the Stocks tab (#stocks/~ideas, and on top of the Stocks landing).
   Replaces the Signal score as the way ideas surface. Reads page db idea_board/latest, written by jobs/idea-board/td_doc.py
   after each board run. Ratings use rg.js: each idea row is rated through its "What changed" cell; each trigger line and each
   cited datapoint in an opened row is its own [data-dp] item, keyed by its SB # id so Read and ratings reach every tab.
   v1.1 (2026-12-23): "Your take" on every idea (Bobby: "there should definitely be buttons where I can enter feedback"). Row buttons
   ✓ Pursue / 👀 Watch / ✕ Pass / ⇄ Wrong direction / 💬 save through meta/ideas-fb.js to idea_feedback/<key> and Supabase
   public.idea_feedback (source idea-board, context = the board state at that moment). A pass hides the idea until something new
   fires. The verdicts and reasons are synced to the Notion page OpenClaw Agent Feedback (Idea Board toggle) and calibrate the board.
   The take cell holds only buttons and chips, which rg.js strips from row text, so a verdict never changes a row's rating key.
   v1.2 (Bobby, 2026-12-23: "a separate tab in the Tech Daily, not in the Stocks tab ... part of the pipeline tab ... click and add it
   to the pipeline ... text feedback"): lives in Pipeline › Idea board (#ideas/board); #stocks/~ideas redirects there. ✓ Pursue is now
   "＋ Pipeline" (same record: Pipeline › Pursued and the Notion Ideas Pipeline queue). An opened row has its own Your take block with
   an always-open note box, and the top of the board takes free-text feedback on the board itself (idea_feedback/ib-board-<time>). */
(function () {
  if (window.__ideaBoard) return;
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const KEY = 'ib.filters.v1';
  const IB = window.__IB = { doc: null, err: '', started: false, hosts: new Set(), teasers: new Set(), drafts: {},
    st: { q: '', side: '', tiers: ['A', 'B', 'C'], trig: [], theme: [], grp: [], book: '', rate: '', take: '', sort: 'tier', dir: 'desc' }, open: new Set(), fb: {}, recent: new Set() };
  try { const s = JSON.parse(localStorage.getItem(KEY) || 'null'); if (s && typeof s === 'object') Object.assign(IB.st, s); } catch (e) {}
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(IB.st)); } catch (e) {} };
  const TRIG = [['evidence_change', 'Evidence'], ['business_model', 'Business change'], ['meta_numbers', 'META numbers'], ['numbers_gap', 'Numbers gap'], ['earnings_change', 'Earnings'], ['revisions', 'Revisions'], ['technical', 'Technical'], ['insider_buy', 'Insider buying'], ['insider_sell', 'Insider selling'], ['cheap', 'Cheap'], ['expensive', 'Expensive'], ['growth_accel', 'Growth accelerating'], ['growth_decel', 'Growth decelerating'], ['beats_up', 'Beats getting larger'], ['beats_down', 'Beats getting smaller'], ['theme', 'Theme']];
  const TIER = { A: 0, B: 1, C: 2 };
  const VERD = [['pursue', '＋', 'Add to pipeline', 'Put it in the Pipeline (Pipeline › Pursued) and queue it for the Notion Ideas Pipeline'], ['watch', '👀', 'Watch', 'Interesting, not yet'], ['pass', '✕', 'Pass', 'Not for me: hide it until something new fires'], ['flip', '⇄', 'Wrong direction', 'I would do the opposite trade']];
  const VL = { pursue: '✓ In pipeline', watch: '👀 Watch', pass: '✕ Pass', flip: '⇄ Wrong direction' };
  const BOARD_META = { tk: '', dir: 'long', head: 'Feedback on the Idea board', src: 'idea-board', fs: '' };
  const fbKey = r => 'ib-' + r.d + '-' + String(r.t).toUpperCase().replace(/[^A-Z0-9]+/g, '_');
  const headOf = r => { const l = lead(r); return (l.l + ': ' + l.w).slice(0, 300); };
  const ctxOf = (r, D) => ({ board: 'idea-board', as_of: D.as_of, tier: r.tier, sc: r.sc, tr: r.tr.map(t => [t.k, t.s]), ag: r.ag.map(t => [t.k, t.s]), fl: r.fl.map(f => f[0]), th: r.th });
  /* something new since the take: a datapoint dated after it, a trigger that was not there, or a better tier */
  function since(r, x) {
    if (!x || !x.verdict || !x.at) return '';
    const d0 = String(x.at).slice(0, 10), c = x.ctx || {};
    const dts = r.tr.flatMap(t => (t.it || []).map(i => i.dt)).filter(Boolean).sort();
    if (dts.length && dts[dts.length - 1] > d0) return 'new datapoint ' + dts[dts.length - 1];
    const had = new Set((c.tr || []).map(t => t[0]));
    if (c.tr) { const nw = r.tr.filter(t => !had.has(t.k)); if (nw.length) return 'new trigger: ' + nw.map(t => t.l).join(', '); }
    if (c.tier && TIER[r.tier] < TIER[c.tier]) return 'tier ' + c.tier + ' → ' + r.tier;
    return '';
  }
  const opp = d => d === 'long' ? 'short' : 'long';
  const cap = s => s ? s[0].toUpperCase() + s.slice(1) : '';
  const bars = n => '●'.repeat(n) + '○'.repeat(Math.max(0, 3 - n));
  /* direction for the business: long ideas read positive, short ideas negative; strength 3 or tier A = very */
  const dcls = (d, very) => d === 'long' ? (very ? 'd-vp' : 'd-p') : (very ? 'd-vn' : 'd-n');
  const scls = sc => sc >= 2 ? 'd-vp' : sc > 0 ? 'd-p' : sc <= -2 ? 'd-vn' : sc < 0 ? 'd-n' : 'd-0';
  const dot = c => `<span class="dt-d ${c}" aria-hidden="true"></span>`;
  const lead = r => r.tr.find(t => t.k !== 'theme') || r.tr[0] || { l: '', w: '' };
  const inf = r => r.tr.some(t => t.inf);
  const STYLE = `
.ib-take{font-size:15px;margin:0}.ib-take b{font-weight:650}
.ib-call{margin:0;padding-left:18px;display:flex;flex-direction:column;gap:4px}
.ib-kpis{display:flex;flex-wrap:wrap;gap:8px}
.ib-kpi{display:flex;flex-direction:column;gap:2px;min-width:96px;padding:8px 10px;border:1px solid var(--rule);border-radius:8px;background:var(--surface);cursor:pointer;text-align:left;font:inherit;color:var(--ink)}
.ib-kpi b{font-family:var(--f-mono);font-size:20px}.ib-kpi[aria-pressed="true"]{border-color:var(--ink);box-shadow:inset 0 0 0 1px var(--ink)}
.ib-rule{font-size:12.5px;color:var(--ink-2);margin:0}
.ib-bar{position:sticky;top:var(--mast-h,0px);z-index:6;background:var(--surface);border:1px solid var(--rule);border-radius:8px;padding:8px 10px;display:flex;flex-wrap:wrap;gap:6px 8px;align-items:center}
.ib-bar input[type=search]{flex:1 1 180px;min-width:140px;font:inherit;font-size:13px;padding:5px 8px;border:1px solid var(--rule-2);border-radius:6px;background:var(--surface);color:var(--ink)}
.ib-bar select{font:inherit;font-size:12.5px;padding:4px 6px;border:1px solid var(--rule-2);border-radius:6px;background:var(--surface);color:var(--ink)}
.ib-ms{position:relative}.ib-ms>summary{list-style:none;cursor:pointer;font-size:12.5px;text-transform:none;letter-spacing:0;font-weight:500;color:var(--ink);padding:4px 8px;border:1px solid var(--rule-2);border-radius:6px;background:var(--surface)}
.ib-ms>summary::-webkit-details-marker{display:none}.ib-ms[data-on]>summary{border-color:var(--ink);font-weight:600}
.ib-ms-o{position:absolute;z-index:8;top:calc(100% + 4px);left:0;min-width:220px;max-height:300px;overflow:auto;background:var(--surface);border:1px solid var(--rule-2);border-radius:8px;padding:6px;box-shadow:0 6px 20px rgba(0,0,0,.18)}
.ib-ms-o label{display:flex;gap:6px;align-items:center;font-size:12.5px;padding:3px 4px;white-space:nowrap;cursor:pointer}
.ib-act{display:flex;flex-wrap:wrap;gap:4px;margin-top:2px}.ib-act .chip{cursor:pointer}
.ib-cnt{font-size:12px;color:var(--muted);margin-left:auto}
.ib-tbl{width:100%;border-collapse:separate;border-spacing:0}
.ib-tbl thead th{position:sticky;top:0;z-index:3;background:var(--surface);cursor:pointer;user-select:none}
.ib-tbl thead th[aria-sort=ascending]::after{content:" ▲"}.ib-tbl thead th[aria-sort=descending]::after{content:" ▼"}
.ib-tbl td.ib-tk,.ib-tbl th.ib-tk{position:sticky;left:0;z-index:2;background:var(--surface)}.ib-tbl thead th.ib-tk{z-index:4}
.ib-tbl tr.ib-row{cursor:pointer}.ib-tbl tr.ib-row td{vertical-align:top}
.ib-tbl tr.ib-inf td{background:var(--warn-wash)}
.ib-tbl td.ib-w{white-space:normal;min-width:300px;max-width:560px;line-height:1.4}
.ib-tbl td.ib-cs{white-space:normal;min-width:200px;max-width:320px}
.ib-c{font-size:11.5px;margin:1px 2px 1px 0}.ib-c.ib-long{background:var(--pos-wash);color:var(--pos)}.ib-c.ib-short{background:var(--neg-wash);color:var(--neg)}
.ib-c .ib-b{letter-spacing:.5px;font-size:9.5px}
.ib-fl{background:var(--warn-wash);color:var(--warn)}
.ib-det>td{background:var(--surface-2);white-space:normal}
.ib-dg{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);gap:12px 20px}
@media(max-width:900px){.ib-dg{grid-template-columns:minmax(0,1fr)}}
.ib-dp{padding:4px 0;line-height:1.45}.ib-dp .dt-d{margin-right:4px;vertical-align:middle}
.ib-ev{padding-left:20px;font-size:12.5px;color:var(--ink-2)}
.ib-dp a{color:var(--accent)}
.ib-src{width:100%}.ib-src td{white-space:normal}
.ib-tbl[data-rate=strong] tr.ib-row:not(.rg-strong),.ib-tbl[data-rate=weak] tr.ib-row:not(.rg-weak),.ib-tbl[data-rate=irr] tr.ib-row:not(.rg-irr),.ib-tbl[data-rate=none] tr.ib-row.rg-strong,.ib-tbl[data-rate=none] tr.ib-row.rg-weak,.ib-tbl[data-rate=none] tr.ib-row.rg-irr{display:none}
.ib-tbl[data-rate] tr.ib-det{display:none}
.ib-yt{white-space:normal;min-width:190px;max-width:220px}.ib-yt .ib-v.ib-plb,.ib-fb .ib-v.ib-plb{font-weight:600;white-space:nowrap}.ib-yt .ib-v{font:inherit;font-size:12px;line-height:1;padding:3px 5px;margin:0 2px 2px 0;border:1px solid var(--rule-2);border-radius:5px;background:var(--surface);color:var(--ink);cursor:pointer}
.ib-yt .ib-v.on{border-color:var(--ink);box-shadow:inset 0 0 0 1px var(--ink);font-weight:700;background:var(--surface-2)}
.ib-yt .ib-vd{display:block;width:fit-content;max-width:100%;font-size:11px;margin:2px 0 0;white-space:normal}
.ib-fb{margin:0 0 12px;padding:8px 10px;border:1px solid var(--rule);border-radius:8px;background:var(--surface)}
.ib-fb-h{display:flex;flex-wrap:wrap;gap:6px;align-items:center}.ib-fb-h a{font-size:12.5px;color:var(--accent)}
.ib-fb .ib-v{font:inherit;font-size:12.5px;line-height:1.2;padding:4px 8px;border:1px solid var(--rule-2);border-radius:6px;background:var(--surface);color:var(--ink);cursor:pointer}
.ib-fb .ib-v.on{border-color:var(--ink);box-shadow:inset 0 0 0 1px var(--ink);font-weight:700;background:var(--surface-2)}
.ib-fb-l{display:block;margin-top:8px;font-size:12.5px;font-weight:600}.ib-fb-l .sub{font-weight:400}
.ib-fb textarea,.ib-bfb textarea{display:block;width:100%;box-sizing:border-box;font:inherit;font-size:13px;margin-top:4px;padding:6px 8px;border:1px solid var(--rule-2);border-radius:6px;background:var(--surface);color:var(--ink);resize:vertical}
.ib-fb-a{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:6px}
.ib-bfb{margin-top:10px;padding-top:10px;border-top:1px solid var(--rule)}.ib-bfb label{font-size:13px}
.ib-bfb-l{margin:8px 0 0;font-size:12.5px;display:flex;flex-direction:column;gap:3px}.ib-bfb-l>div{padding-left:10px;border-left:2px solid var(--rule-2)}
`;
  function css() { if (document.getElementById('ib-css')) return; const s = document.createElement('style'); s.id = 'ib-css'; s.textContent = STYLE; document.head.appendChild(s); }

  function start() {
    if (IB.started) return; IB.started = true;
    const t = setTimeout(() => { if (!IB.doc) { IB.err = 'The idea board did not load within 10 seconds. Reload the page to try again.'; drawAll(); } }, 10000);
    (window.claude && window.claude.use ? window.claude.use('db') : Promise.resolve(null)).then(db => {
      if (!db) { clearTimeout(t); IB.err = 'The page database is not available in this view.'; drawAll(); return; }
      try { if (!window.__IDF && !document.getElementById('idf-js')) { const sc = document.createElement('script'); sc.id = 'idf-js'; sc.src = 'meta/ideas-fb.js'; document.head.appendChild(sc); } } catch (e) {}
      db.collection('idea_feedback').onSnapshot(s => { const m = {}; s.docs.forEach(d => { m[d.id] = JSON.parse(JSON.stringify(d.data())); }); IB.fb = m; paintTakes(); }, () => {});
      db.doc('idea_board/latest').onSnapshot(s => {
        clearTimeout(t); const d = s && s.exists !== false && s.data ? s.data() : null;
        IB.doc = d ? JSON.parse(JSON.stringify(d)) : null; IB.err = d ? '' : 'No idea board has been saved yet.'; drawAll();
      }, () => { clearTimeout(t); IB.err = 'Could not read the idea board from the page database.'; drawAll(); });
    }).catch(() => { clearTimeout(t); IB.err = 'Could not open the page database.'; drawAll(); });
  }
  let drawAll = function () { IB.hosts.forEach(h => { if (h.isConnected) draw(h); else IB.hosts.delete(h); }); };

  function pass(r) {
    const s = IB.st, q = s.q.trim().toLowerCase();
    if (s.side && r.d !== s.side) return false;
    if (!s.tiers.includes(r.tier)) return false;
    if (s.trig.length && !r.tr.some(t => s.trig.includes(t.k))) return false;
    if (s.theme.length && !r.th.some(k => s.theme.includes(k))) return false;
    if (s.grp.length && !s.grp.includes(r.g)) return false;
    if (s.book && (s.book === 'in') !== !!r.b) return false;
    if (q && !r._t.includes(q)) return false;
    const k = fbKey(r), x = IB.fb[k], v = x && x.verdict;
    if (!s.take) { if ((v === 'pass' || v === 'flip') && !since(r, x) && !IB.recent.has(k)) return false; }
    else if (s.take === 'none') { if (v) return false; }
    else if (s.take === 'new') { if (!since(r, x)) return false; }
    else if (s.take !== 'all' && v !== s.take) return false;
    return true;
  }
  const SORT = {
    tier: (a, b) => TIER[a.tier] - TIER[b.tier] || b.sc - a.sc || a.t.localeCompare(b.t),
    t: (a, b) => a.t.localeCompare(b.t), side: (a, b) => a.d.localeCompare(b.d) || TIER[a.tier] - TIER[b.tier] || b.sc - a.sc,
    sc: (a, b) => a.sc - b.sc || TIER[b.tier] - TIER[a.tier], n: (a, b) => a.tr.length - b.tr.length || a.sc - b.sc,
    ag: (a, b) => a.ag.length - b.ag.length, g: (a, b) => a.g.localeCompare(b.g) || TIER[a.tier] - TIER[b.tier]
  };
  const ASC = { t: 1, g: 1 };

  function ms(id, label, opts, sel) {
    return `<details class="ib-ms" id="${id}"${sel.length ? ' data-on' : ''}><summary>${esc(label)}${sel.length ? ` (${sel.length})` : ''} ▾</summary><div class="ib-ms-o">${opts.map(([v, l, n]) => `<label><input type="checkbox" value="${esc(v)}"${sel.includes(v) ? ' checked' : ''}> ${esc(l)}${n != null ? ` <span class="sub">${n}</span>` : ''}</label>`).join('')}</div></details>`;
  }
  function trigLine(t, side, D) {
    const it = t.it || [];
    const src = `<span class="sub">| ${esc(t.src)}, ${esc(D.as_of)}${it.length ? '' : ' (computed, no link)'}</span>`;
    return `<div class="ib-dp" data-dp>${dot(dcls(side, t.s >= 3))}${t.inf ? '<b>⚡ Inflection:</b> ' : ''}<b>${esc(t.l)}</b> <span class="mono" aria-label="strength ${t.s} of 3">${bars(t.s)}</span> ${esc(t.w)} ${src}</div>` +
      it.map(i => { const who = [i.p, i.f].filter(Boolean).join(' · ');
        return `<div class="ib-dp ib-ev" data-dp>${dot(scls(i.sc))}<b>${esc(i.dt)}</b> | ${i.u && /^https:\/\//.test(i.u) ? `<a href="${esc(i.u)}" target="_blank" rel="noopener">${esc(who)} ↗</a>` : `${esc(who)} <span class="sub">(no link)</span>`} | ${esc(i.x)} <span class="sub">${i.id ? 'SB #' + esc(i.id) : 'META callout #' + esc(i.mc)}</span></div>`; }).join('');
  }
  /* buttons and chips only: rg.js strips both from row text, so the row's rating key does not move */
  function takeCell(r) {
    const k = fbKey(r), x = IB.fb[k] || {}, nw = since(r, x);
    return VERD.map(([v, ic, l, t]) => { const on = x.verdict === v, pl = v === 'pursue';
      return `<button type="button" class="ib-v${on ? ' on' : ''}${pl ? ' ib-plb' : ''}" data-ibv="${v}" title="${esc(pl && on ? 'In the Pipeline: click to take it out' : l + ': ' + t)}" aria-label="${esc(pl && on ? 'In pipeline' : l)}" aria-pressed="${on}">${pl ? (on ? '✓ Pipeline' : '＋ Pipeline') : ic}</button>`; }).join('') +
      `<button type="button" class="ib-v" data-ibv="note" title="${esc(x.why ? 'Your note: ' + x.why : 'Write a note on this idea')}" aria-label="Note">💬${x.why ? '✎' : ''}</button>` +
      (x.verdict && x.verdict !== 'pursue' ? `<span class="chip out ib-vd">${esc(VL[x.verdict] || '')} ${esc(String(x.at || '').slice(0, 10))}</span>` : '') +
      (nw ? `<span class="chip s-positive ib-vd" title="Something new since your take">↻ ${esc(nw)}</span>` : '');
  }
  function takeSum() {
    const xs = Object.values(IB.fb).filter(x => x && x.verdict && x.source === 'idea-board'), c = v => xs.filter(x => x.verdict === v).length;
    return `<b>Your take:</b> ${xs.length ? `${xs.length} triaged · ✓ ${c('pursue')} in pipeline · 👀 ${c('watch')} · ✕ ${c('pass')} · ⇄ ${c('flip')}` : 'nothing triaged yet'}. <b>＋ Pipeline</b> adds an idea to the Pipeline (Pipeline › Pursued, and queued for the Notion Ideas Pipeline). 👀 Watch, ✕ Pass and ⇄ Wrong direction judge it; a pass hides it until something new fires (a newer datapoint, a new trigger or a better tier). 💬 or opening a row gives you a note box. Every verdict and note goes to the Notion page OpenClaw Agent Feedback (Idea Board toggle) on the daily sync and into the board's calibration.`;
  }
  function paintTakes() {
    IB.hosts.forEach(h => { if (!h.isConnected) return;
      const rows = (IB.doc && IB.doc.rows) || [];
      h.querySelectorAll('td.ib-yt[data-k]').forEach(td => { const r = rows.find(x => x.d + ':' + x.t === td.dataset.k); if (r) td.innerHTML = takeCell(r); });
      h.querySelectorAll('.ib-fb[data-k] .ib-fb-h').forEach(el => { const k = el.parentElement.dataset.k, r = rows.find(x => x.d + ':' + x.t === k); if (r) el.innerHTML = fbHead(r); });
      const bl = h.querySelector('#ib-bfb-list'); if (bl) bl.innerHTML = boardNotes();
      const s = h.querySelector('#ib-take-sum'); if (s) s.innerHTML = takeSum(); });
  }
  function fbHead(r) {
    const x = IB.fb[fbKey(r)] || {};
    return `<b>Your take</b>${VERD.map(([v, ic, l, t]) => { const on = x.verdict === v, pl = v === 'pursue';
      return `<button type="button" class="ib-v${on ? ' on' : ''}${pl ? ' ib-plb' : ''}" data-ibv="${v}" aria-pressed="${on}" title="${esc(pl && on ? 'Click to take it out of the Pipeline' : t)}">${pl ? (on ? '✓ In the pipeline' : '＋ Add to pipeline') : esc(ic + ' ' + l)}</button>`; }).join('')}` +
      (x.verdict === 'pursue' ? `<a href="#ideas" data-ibgo="pursued">See it in Pipeline › Pursued →</a>` : '');
  }
  function boardNotes() {
    const xs = Object.values(IB.fb).filter(x => x && String(x.key || '').startsWith('ib-board-') && x.why).sort((a, b) => String(b.at).localeCompare(String(a.at)));
    return xs.length ? `<div class="ib-bfb-l">${xs.slice(0, 6).map(x => `<div><b>${esc(String(x.at || '').slice(0, 10))}</b> ${esc(x.why)}</div>`).join('')}</div>${xs.length > 6 ? `<p class="sub">${xs.length - 6} earlier notes are on the Notion page.</p>` : ''}` : '';
  }
  function detail(r, D, key) {
    const TH = D.themes || {};
    const k = fbKey(r), x = IB.fb[k] || {}, dr = IB.drafts[k];
    return `<tr class="ib-det" data-for="${esc(r.d + ':' + r.t)}"><td colspan="9"><i class="rt" hidden></i><div class="ib-fb" data-k="${esc(r.d + ':' + r.t)}"><div class="ib-fb-h">${fbHead(r)}</div>
<label class="ib-fb-l">Your note on ${esc(r.t)} <span class="sub">what resonates or doesn't, what would make it work, what's missing (valuation, catalyst, crowding, already known)</span><textarea rows="2" data-ibnote>${esc(dr != null ? dr : x.why || '')}</textarea></label>
<div class="ib-fb-a"><button type="button" class="btn" data-ibsave>Save note</button><span class="sub" data-ibst>${x.why ? 'Saved ' + esc(String(x.at || '').slice(0, 10)) + ' · goes to Notion on the daily sync' : 'Ctrl/⌘ + Enter saves'}</span></div></div><div class="ib-dg"><div>
<div class="eyebrow">Why it is on the board · ${esc(cap(r.d))} · tier ${esc(r.tier)} · score ${esc(r.sc)}</div>${r.tr.map(t => trigLine(t, r.d, D)).join('')}</div><div>
${r.ag.length ? `<div class="eyebrow">Against (shown, not scored)</div>${r.ag.map(t => trigLine(t, opp(r.d), D)).join('')}` : '<div class="eyebrow">Against</div><p class="sub">Nothing points the other way.</p>'}
${r.fl.length ? `<div class="eyebrow" style="margin-top:8px">Flags</div>${r.fl.map(([f, w]) => `<div class="ib-dp"><span class="chip ib-fl">${esc(cap(f))}</span> ${esc(w)}</div>`).join('')}` : ''}
${r.th.length ? `<div class="eyebrow" style="margin-top:8px">Themes</div>${r.th.map(k => { const x = TH[k] || [k, '', '', k]; return `<div class="ib-dp">${esc(x[3])} <span class="sub">(${esc(x[1])}, ${esc(x[2])})</span></div>`; }).join('')}` : ''}
${key ? `<p style="margin-top:8px"><a href="#stocks/${encodeURIComponent(key)}/debate">Open the ${esc(r.t)} stock page →</a></p>` : ''}
</div></div></td></tr>`;
  }

  function draw(host) {
    css();
    const D = IB.doc;
    if (!D) { host.innerHTML = `<section class="panel"><h2>Idea board</h2><p class="sub">${esc(IB.err || 'Loading the idea board…')}</p></section>`; return; }
    const rows = (D.rows || []).map(r => { if (!r._t) r._t = [r.t, r.n, r.g, ...r.tr.flatMap(t => [t.l, t.w, ...(t.it || []).map(i => i.x + ' ' + i.p + ' ' + i.f)]), ...r.ag.map(t => t.l + ' ' + t.w), ...r.fl.map(f => f.join(' ')), ...r.th.map(k => ((D.themes || {})[k] || [k])[0])].join(' ').toLowerCase(); return r; });
    const st = IB.st, ST = window.__ibST || [];
    const KEYS = new Map(); ST.forEach(c => (c.rids || []).forEach(x => KEYS.set(x, c.key)));
    const keyOf = r => KEYS.get(r.rid) || '';
    const hidP = st.take ? 0 : rows.filter(r => { const x = IB.fb[fbKey(r)]; return x && (x.verdict === 'pass' || x.verdict === 'flip') && !since(r, x) && !IB.recent.has(fbKey(r)); }).length;
    const L = rows.filter(pass), cmp = SORT[st.sort] || SORT.tier, dir = st.sort === 'tier' ? 1 : (st.dir === 'asc' ? 1 : -1);
    L.sort((a, b) => dir * cmp(a, b) || a.t.localeCompare(b.t));
    const C = D.counts || {}, nL = rows.filter(r => r.d === 'long').length, nS = rows.length - nL;
    const tilt = nL >= nS * 1.25 ? ['d-p', 'Positive tilt', 'more long set-ups than short'] : nS >= nL * 1.25 ? ['d-n', 'Negative tilt', 'more short set-ups than long'] : ['d-0', 'Balanced', 'long and short set-ups are about even'];
    const A = rows.filter(r => r.tier === 'A').sort((a, b) => (inf(b) - inf(a)) || b.sc - a.sc);
    const call = [...A.filter(inf).slice(0, 2), ...A.filter(r => !inf(r) && r.d === 'long').slice(0, 2), ...A.filter(r => !inf(r) && r.d === 'short').slice(0, 2)].slice(0, 5);
    const cl = r => { const l = lead(r), i = (l.it || [])[0]; return `<li>${dot(dcls(r.d, true))}${inf(r) ? '<b>⚡ Inflection:</b> ' : ''}<b>${esc(r.t)}</b> ${esc(r.d)} · tier ${esc(r.tier)} · score <b>${esc(r.sc)}</b> · ${esc(r.tr.length)} triggers: <b>${esc(l.l)}</b> ${esc(l.w)}${i ? ` | ${esc(i.f || i.p)}, <b>${esc(i.dt)}</b>` : ` | ${esc(l.src)}, ${esc(D.as_of)}`}</li>`; };
    const groups = [...new Set(rows.map(r => r.g).filter(Boolean))].sort((a, b) => a.localeCompare(b));
    const themesU = [...new Set(rows.flatMap(r => r.th))].sort();
    const kpi = (t, d) => { const n = (C[t] || {})[d] || 0, on = st.side === d && st.tiers.length === 1 && st.tiers[0] === t; return `<button type="button" class="ib-kpi" data-t="${t}" data-d="${d}" aria-pressed="${on}"><span class="sub">${dot(dcls(d, t === 'A'))} Tier ${t} ${d}</span><b>${n}</b></button>`; };
    const run = D.run || {};
    const head = `<section class="panel"><span class="eyebrow">Idea board · as of ${esc(D.as_of)} · ${esc(D.names)} names screened · ${esc(D.n_trig)} triggers · refreshed by ${run.task ? esc(run.task) : 'a manual run (no scheduled task yet)'}</span>
<p class="ib-take">${dot(tilt[0])} <b>Takeaway: ${esc(tilt[1])}.</b> <b>${nL} long</b> vs <b>${nS} short</b> names on the board (${esc(tilt[2])}); <b>${esc((C.A || {}).long || 0)} long</b> and <b>${esc((C.A || {}).short || 0)} short</b> reach tier A.</p>
<div><b>Key callouts</b><ul class="ib-call">${call.map(cl).join('')}</ul></div>
<div class="ib-kpis">${['A', 'B', 'C'].map(t => kpi(t, 'long') + kpi(t, 'short')).join('')}</div>
<p class="ib-rule"><b>Tiers:</b> score = strongest trigger (1 to 3) + 0.5 for each other trigger on the same side; triggers from the same earnings report (Earnings, Growth, Beats) count as one input, so each extra one adds 0.25. <b>A</b>: score 3.5+ with 2+ independent non-theme inputs agreeing, or 3+ with 3+ of them. <b>B</b>: score 2+. <b>C</b>: score 1+, so one trigger is enough; a theme alone never passes C. Triggers on the other side show under Against and do not lower the score.</p>
<p class="ib-rule" id="ib-take-sum">${takeSum()}</p>
<div class="ib-bfb"><label for="ib-bfb-t"><b>💬 Feedback on the Idea board</b> <span class="sub">anything to change: rules, triggers, themes, what you want to see or never see. Saved with today's date, copied to Notion (OpenClaw Agent Feedback › Idea Board) on the daily sync, and listed by the weekday refresh as a change to make.</span></label>
<textarea id="ib-bfb-t" rows="2" placeholder="e.g. Rank inflections above everything else · drop names under $2bn from shorts · RPA vendors belong on the short side">${esc(IB.drafts.board || '')}</textarea>
<div class="ib-fb-a"><button type="button" class="btn" id="ib-bfb-s">Send feedback</button><span class="sub" id="ib-bfb-st"></span></div><div id="ib-bfb-list">${boardNotes()}</div></div></section>`;
    const bar = `<div class="ib-bar" role="group" aria-label="Idea board filters">
<input type="search" id="ib-q" placeholder="Search ticker, name or reason" value="${esc(st.q)}" aria-label="Search ideas">
<div class="seg" id="ib-side">${[['', 'All'], ['long', 'Long'], ['short', 'Short']].map(([v, l]) => `<button type="button" data-v="${v}" aria-pressed="${st.side === v}">${l}</button>`).join('')}</div>
<div class="seg" id="ib-tier">${['A', 'B', 'C'].map(t => `<button type="button" data-v="${t}" aria-pressed="${st.tiers.includes(t)}">${t}</button>`).join('')}</div>
${ms('ib-trig', 'Trigger', TRIG.map(([k, l]) => [k, l, rows.filter(r => r.tr.some(t => t.k === k)).length]), st.trig)}
${ms('ib-theme', 'Theme', themesU.map(k => [k, ((D.themes || {})[k] || [k])[0], rows.filter(r => r.th.includes(k)).length]), st.theme)}
${ms('ib-grp', 'Group', groups.map(g => [g, g, rows.filter(r => r.g === g).length]), st.grp)}
<select id="ib-book" aria-label="Book"><option value="">Book and not</option><option value="in"${st.book === 'in' ? ' selected' : ''}>In book only</option><option value="out"${st.book === 'out' ? ' selected' : ''}>Not in book</option></select>
<select id="ib-rate" aria-label="Your rating"><option value="">Any rating</option><option value="strong"${st.rate === 'strong' ? ' selected' : ''}>▲ Strong</option><option value="weak"${st.rate === 'weak' ? ' selected' : ''}>▼ Weak</option><option value="irr"${st.rate === 'irr' ? ' selected' : ''}>✕ Not relevant</option><option value="none"${st.rate === 'none' ? ' selected' : ''}>Not rated yet</option></select>
<select id="ib-take" aria-label="Your take"><option value="">Hide passed (unless new)</option>${[['all', 'All, incl. passed'], ['none', 'Not triaged yet'], ['new', '↻ New since your take'], ...VERD.map(v => [v[0], VL[v[0]]])].map(([v, l]) => `<option value="${v}"${st.take === v ? ' selected' : ''}>${esc(l)}</option>`).join('')}</select>
<button type="button" class="btn" id="ib-reset">Clear</button>
<span class="ib-cnt" id="ib-cnt" aria-live="polite">Showing ${L.length} of ${rows.length}${hidP ? ` · ${hidP} passed hidden` : ''}</span></div>`;
    const TH = [['t', 'Ticker', 'ib-tk'], ['side', 'Side · tier', ''], ['', 'Your take', ''], ['sc', 'Score', 'n'], ['n', 'Triggers', ''], ['', 'What changed', ''], ['ag', 'Against', ''], ['', 'Flags', ''], ['g', 'Themes · group', '']];
    const sortKey = st.sort === 'tier' ? 'side' : st.sort;
    const tbody = L.map(r => {
      const l = lead(r), i = (l.it || [])[0], k = keyOf(r), op = IB.open.has(r.d + ':' + r.t);
      const chips = r.tr.map(t => `<span class="chip ib-c ib-${r.d}" title="${esc(t.l + ': ' + t.w)}">${esc(t.l)} <span class="ib-b">${bars(t.s)}</span></span>`).join('');
      const ag = r.ag.map(t => `<span class="chip ib-c ib-${opp(r.d)}" title="${esc(t.l + ': ' + t.w)}">${esc(t.l)} <span class="ib-b">${bars(t.s)}</span></span>`).join('');
      return `<tr class="ib-row${inf(r) ? ' ib-inf' : ''}" data-k="${esc(r.d + ':' + r.t)}" aria-expanded="${op}">
<td class="ib-tk">${dot(dcls(r.d, r.tier === 'A'))}${k ? `<a href="#stocks/${encodeURIComponent(k)}/debate"><b>${esc(r.t)}</b></a>` : `<b>${esc(r.t)}</b>`}${r.b ? ' <span class="chip out">in book</span>' : ''}<div class="sub"> ${esc(r.n || r.g)}</div></td>
<td><span class="chip ${r.d === 'long' ? (r.tier === 'A' ? 's-very_positive' : 's-positive') : (r.tier === 'A' ? 's-very_negative' : 's-negative')}">${esc(cap(r.d))} · ${esc(r.tier)}</span></td>
<td class="ib-yt" data-k="${esc(r.d + ':' + r.t)}">${takeCell(r)}</td>
<td class="n"><span class="chip out mono">${esc(r.sc)}</span></td>
<td class="ib-cs">${chips}</td>
<td class="ib-w">${inf(r) ? '<b>⚡ Inflection:</b> ' : ''}<b>${esc(l.l)}:</b> ${esc(l.w)}${i ? ` · <b>${esc(i.dt)}</b> ${esc(i.f || i.p)}: ${esc(i.x)}` : ''}</td>
<td class="ib-cs">${ag || '<span class="chip out">none</span>'}</td>
<td class="ib-cs">${r.fl.map(([f, w]) => `<span class="chip ib-fl" title="${esc(w)}">${esc(cap(f))}</span>`).join(' ')}</td>
<td class="ib-cs">${r.th.map(x => `<span class="chip out">${esc(((D.themes || {})[x] || [x])[0])}</span>`).join(' ')}<span class="chip out">${esc(r.g)}</span></td></tr>${op ? detail(r, D, k) : ''}`;
    }).join('');
    const src = (D.src || []).map(s => `<tr><td>${esc(s[0])}</td><td>${esc(s[1])}</td><td>${esc(s[2])}</td><td>${esc(s[3])}</td><td class="mono">${esc(s[4])}</td><td>${esc(s[5])}</td></tr>`).join('');
    const foot = `<section class="panel"><details><summary><b>How the board works and its sources</b> <span class="sub">Built ${esc(D.built_at)} from the ${esc(D.as_of)} run; the next run is ${run.next ? esc(run.next) : 'not scheduled yet'}.</span></summary>
<ul class="sub" style="margin:8px 0;padding-left:18px;display:flex;flex-direction:column;gap:4px">
<li>Sixteen triggers, each long or short with strength 1 to 3. Any one can put a name on the board: Bobby's criteria are ORs, not ANDs.</li>
<li>Evidence and Business change read Supabase datapoints scored with the idea-board rubric (tone over 30 days vs the prior 90; large business-model, pricing, customer and share changes). META numbers reads the META agents' numbers callouts.</li>
<li>Numbers gap carries the current run-rate (next-quarter guide, else y/y growth) forward against Street NTM revenue. Earnings reads the latest guide or sales surprise vs consensus. Revisions ranks NTM revisions across the universe and against peers.</li>
<li>Growth accelerating / decelerating (Bobby, 2026-12-23): reported y/y sales growth in local currency, latest quarter (120 days, $400m+ sales) vs the one before; it fires at 5pp or a quarter of the prior rate, whichever is larger; strength 2 for a second straight quarter, a turn (⚡) or 3x the threshold. Beats getting larger / smaller: the latest sales and EPS surprise vs consensus against the average of the prior 2-3 quarters (sales 2pp, EPS 7pp where a profit was expected); strength 2 for three quarters in a row, a big move (5pp / 20pp) or sales and EPS agreeing. Both cap at 2, and with Earnings they count as one input for the tiers.</li>
<li>Technical reads weekly trend, 52-week highs and lows and 13-week strength vs peers. Insider buying and selling read Form 4 trades by size, seniority and breadth. Cheap and Expensive compare NTM P/E with its own 5-year history and peers.</li>
<li>Flags are warnings, not triggers. A ⚡ marks a datapoint tone that flipped sign.</li>
<li>Three kinds of feedback. <b>Feedback on the Idea board</b> (the box at the top) is free text about the board itself. <b>Your take</b> (＋ Pipeline / 👀 Watch / ✕ Pass / ⇄ Wrong direction, plus a note) judges the idea: saved with the price that day and the board's triggers at that moment, so the scorecard can show what you added to the pipeline and how it moved. <b>▲ Strong / ▼ Weak / ✕ Not relevant</b> judges a single row, trigger line or datapoint: it goes to the Datapoint Filter feedback. Both reach the Notion page OpenClaw Agent Feedback and the board's calibration (which triggers produce ideas you pursue, and which you pass on and why).</li></ul>
<div class="tbl-wrap"><table class="dt ib-src" data-norg><thead><tr><th>Source</th><th>What it captures</th><th>Cadence</th><th>Lag</th><th>Last published</th><th>Next expected</th></tr></thead><tbody>${src}</tbody></table></div>
<p class="sub">Inputs read: Supabase research_evidence and meta_callouts; FactSet EstimatesConsensus, GlobalPrices, Fundamentals and CalendarEvents; Insider Score insider transactions; jobs/idea-board/themes.json. Code and rules: jobs/idea-board in the Claude repository.</p></details></section>`;
    const y = host.contains(document.activeElement) && document.activeElement.id === 'ib-q' ? document.activeElement.selectionStart : null;
    host.innerHTML = head + bar + `<section class="panel" style="padding:0"><div class="panel-h" style="padding:12px 14px 0"><h2>${dot(tilt[0])} Idea board: ${esc(tilt[1].toLowerCase())}</h2><span class="sub">Click a row for every trigger, the datapoints behind it and their sources · click a header to sort</span></div><div class="tbl-wrap"><table class="dt ib-tbl"${st.rate ? ` data-rate="${esc(st.rate)}"` : ''}><thead><tr>${TH.map(([k, l, c]) => `<th class="${c}"${k ? ` data-s="${k}" aria-sort="${sortKey === k ? (st.sort === 'tier' || st.dir === 'desc' ? 'descending' : 'ascending') : 'none'}"` : ''}>${l}</th>`).join('')}</tr></thead><tbody>${tbody}</tbody></table></div>${L.length ? '' : '<p class="sub" style="padding:12px">No ideas match these filters.</p>'}</section>` + foot;
    if (y != null) { const q = host.querySelector('#ib-q'); q.focus(); q.setSelectionRange(y, y); }
    bind(host, D, rows, keyOf);
    if (st.rate) setTimeout(() => { const n = [...host.querySelectorAll('tr.ib-row')].filter(tr => tr.offsetParent).length; const c = host.querySelector('#ib-cnt'); if (c) c.textContent = `Showing ${n} of ${rows.length} (rating filter)`; }, 600);
  }

  /* a row button saves through ideas-fb (same record, price at triage and Supabase copy as every other "Your take"), then opens
     the row with the note box so the reason is one step away */
  function saveNote(r, tr, D, det) {
    const F = window.__IDF, k = fbKey(r), ta = det.querySelector('[data-ibnote]'), st = det.querySelector('[data-ibst]'), why = (ta.value || '').trim();
    if (!F || !F.save) { if (st) st.textContent = 'Feedback is still loading: try again in a moment'; return; }
    const x = F.fb[k] || IB.fb[k] || {};
    IB.fb[k] = Object.assign({}, x, { key: k, ticker: r.t, direction: r.d, source: 'idea-board', why, at: new Date().toISOString() }); delete IB.drafts[k]; IB.recent.add(k);
    F.save(k, { tk: r.t, dir: r.d, head: headOf(r), src: 'idea-board', fs: r.fs || '', ctx: ctxOf(r, D) }, { why });
    if (st) st.textContent = why ? 'Saved ✓ · goes to Notion on the daily sync' : 'Note cleared'; paintTakes();
  }
  function sendBoard(host) {
    const F = window.__IDF, ta = host.querySelector('#ib-bfb-t'), st = host.querySelector('#ib-bfb-st'), why = (ta.value || '').trim();
    if (!why) { st.textContent = 'Write something first'; return; }
    if (!F || !F.save) { st.textContent = 'Feedback is still loading: try again in a moment'; return; }
    const at = new Date().toISOString(), k = 'ib-board-' + at.replace(/[^0-9]/g, '').slice(0, 14);
    IB.fb[k] = { key: k, source: 'idea-board', headline: BOARD_META.head, why, at }; IB.drafts.board = ''; ta.value = '';
    F.save(k, BOARD_META, { why });
    st.textContent = 'Sent ✓ · copied to Notion on the daily sync'; paintTakes();
  }
  function verdict(v, r, tr, D, openRow) {
    const F = window.__IDF, k = fbKey(r);
    openRow(tr, r);
    if (!F || !F.save) { const td = tr.querySelector('td.ib-yt'); if (td) td.insertAdjacentHTML('beforeend', '<span class="chip ib-fl ib-vd">Feedback is still loading: try again in a moment</span>'); return; }
    const x = F.fb[k] || IB.fb[k] || {}, meta = { tk: r.t, dir: r.d, head: headOf(r), src: 'idea-board', fs: r.fs || '', ctx: ctxOf(r, D) };
    IB.recent.add(k);
    const focus = () => setTimeout(() => { const det = tr.parentElement.querySelector(`tr.ib-det[data-for="${CSS.escape(tr.dataset.k)}"]`), ta = det && det.querySelector('[data-ibnote]'); if (ta) ta.focus({ preventScroll: true }); }, 0);
    if (v === 'note') { focus(); return; }
    const nv = x.verdict === v ? null : v;
    IB.fb[k] = Object.assign({}, x, { key: k, ticker: r.t, direction: r.d, source: 'idea-board', verdict: nv, at: new Date().toISOString(), ctx: meta.ctx }); paintTakes();
    if (nv && !x.why) focus();
    F.save(k, meta, { verdict: nv });
  }
  function bind(host, D, rows, keyOf) {
    const st = IB.st, re = () => { save(); draw(host); };
    const $ = s => host.querySelector(s);
    $('#ib-q').addEventListener('input', e => { st.q = e.target.value; re(); });
    host.querySelectorAll('#ib-side button').forEach(b => b.addEventListener('click', () => { st.side = b.dataset.v; re(); }));
    host.querySelectorAll('#ib-tier button').forEach(b => b.addEventListener('click', () => { const t = b.dataset.v; st.tiers = st.tiers.includes(t) ? st.tiers.filter(x => x !== t) : [...st.tiers, t].sort(); if (!st.tiers.length) st.tiers = ['A', 'B', 'C']; re(); }));
    [['#ib-trig', 'trig'], ['#ib-theme', 'theme'], ['#ib-grp', 'grp']].forEach(([s, k]) => { const d = $(s); d.addEventListener('change', () => { st[k] = [...d.querySelectorAll('input:checked')].map(x => x.value); IB.reopen = s; re(); }); });
    if (IB.reopen) { const d = $(IB.reopen); if (d) d.open = true; IB.reopen = ''; }
    $('#ib-book').addEventListener('change', e => { st.book = e.target.value; re(); });
    $('#ib-rate').addEventListener('change', e => { st.rate = e.target.value; re(); });
    $('#ib-take').addEventListener('change', e => { st.take = e.target.value; re(); });
    $('#ib-reset').addEventListener('click', () => { Object.assign(st, { q: '', side: '', tiers: ['A', 'B', 'C'], trig: [], theme: [], grp: [], book: '', rate: '', take: '', sort: 'tier', dir: 'desc' }); re(); });
    host.querySelectorAll('.ib-kpi').forEach(b => b.addEventListener('click', () => { const on = b.getAttribute('aria-pressed') === 'true'; st.side = on ? '' : b.dataset.d; st.tiers = on ? ['A', 'B', 'C'] : [b.dataset.t]; re(); }));
    host.querySelectorAll('.ib-tbl thead th[data-s]').forEach(th => th.addEventListener('click', () => { const k = th.dataset.s; if (k === 'side' && st.sort === 'tier') { st.sort = 'side'; st.dir = 'asc'; } else if (st.sort === k) st.dir = st.dir === 'desc' ? 'asc' : 'desc'; else { st.sort = k; st.dir = ASC[k] ? 'asc' : 'desc'; } re(); }));
    const openRow = (tr, r) => { const k = tr.dataset.k; if (tr.parentElement.querySelector(`tr.ib-det[data-for="${CSS.escape(k)}"]`)) return;
      IB.open.add(k); tr.setAttribute('aria-expanded', 'true');
      let at = tr; while (at.nextElementSibling && at.nextElementSibling.classList.contains('rg-why')) at = at.nextElementSibling;
      at.insertAdjacentHTML('afterend', detail(r, D, keyOf(r))); };
    const rowOf = el => { const det = el.closest('tr.ib-det'); return el.closest('tr.ib-row') || (det && det.parentElement.querySelector(`tr.ib-row[data-k="${CSS.escape(det.dataset.for)}"]`)); };
    $('#ib-bfb-s').addEventListener('click', () => sendBoard(host));
    $('#ib-bfb-t').addEventListener('input', e => { IB.drafts.board = e.target.value; });
    $('#ib-bfb-t').addEventListener('keydown', e => { if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) sendBoard(host); });
    const tb = host.querySelector('.ib-tbl tbody');
    tb.addEventListener('input', e => { const ta = e.target.closest('[data-ibnote]'); if (!ta) return; const tr = rowOf(ta), r = tr && rows.find(x => x.d + ':' + x.t === tr.dataset.k); if (r) IB.drafts[fbKey(r)] = ta.value; });
    tb.addEventListener('keydown', e => { const ta = e.target.closest('[data-ibnote]'); if (!ta || e.key !== 'Enter' || !(e.metaKey || e.ctrlKey)) return; e.preventDefault(); const tr = rowOf(ta), r = tr && rows.find(x => x.d + ':' + x.t === tr.dataset.k); if (r) saveNote(r, tr, D, ta.closest('tr.ib-det')); });
    tb.addEventListener('click', e => {
      const go = e.target.closest('[data-ibgo]');
      if (go) { e.preventDefault(); const b = document.querySelector(`#it-type [data-v="${go.dataset.ibgo}"]`); if (b) { b.click(); window.scrollTo({ top: 0 }); } return; }
      const sv = e.target.closest('[data-ibsave]');
      if (sv) { e.preventDefault(); const tr = rowOf(sv), r = tr && rows.find(x => x.d + ':' + x.t === tr.dataset.k); if (r) saveNote(r, tr, D, sv.closest('tr.ib-det')); return; }
      const vb = e.target.closest('[data-ibv]');
      if (vb) { e.preventDefault(); e.stopPropagation(); const tr = rowOf(vb), r = tr && rows.find(x => x.d + ':' + x.t === tr.dataset.k); if (r) verdict(vb.dataset.ibv, r, tr, D, openRow); return; }
      if (e.target.closest('a, button, input, textarea, label, .rg-acts, .rg-str, .rg-why')) return;
      const tr = e.target.closest('tr.ib-row'); if (!tr) return;
      const k = tr.dataset.k, r = rows.find(x => x.d + ':' + x.t === k); if (!r) return;
      const ex = tr.parentElement.querySelector(`tr.ib-det[data-for="${CSS.escape(k)}"]`);
      if (ex) { ex.remove(); IB.open.delete(k); tr.setAttribute('aria-expanded', 'false'); return; }
      openRow(tr, r);
    });
    document.addEventListener('click', e => { host.querySelectorAll('details.ib-ms[open]').forEach(d => { if (!d.contains(e.target)) d.open = false; }); }, { once: true, capture: true });
  }

  /* Pipeline › Everything shows this summary; the full board is its own sub-tab (Pipeline › Idea board) */
  function teaser(h) {
    css();
    const D = IB.doc;
    if (!D) { h.innerHTML = `<div class="panel-h"><h2>Idea board · long and short ideas</h2></div><p class="sub">${esc(IB.err || 'Loading the idea board…')}</p>`; return; }
    const C = D.counts || {}, rows = D.rows || [], nL = rows.filter(r => r.d === 'long').length, nS = rows.length - nL;
    const xs = Object.values(IB.fb).filter(x => x && x.verdict && x.source === 'idea-board'), inPl = xs.filter(x => x.verdict === 'pursue').length;
    h.innerHTML = `<div class="panel-h"><h2>Idea board · long and short ideas</h2><span class="muted">as of ${esc(D.as_of)} · ${esc(D.names)} names screened</span></div>
<p class="ib-take"><b>${nL} long</b> and <b>${nS} short</b> ideas; <b>${esc((C.A || {}).long || 0)} long</b> and <b>${esc((C.A || {}).short || 0)} short</b> reach tier A. ${xs.length ? `You have triaged ${xs.length}, ${inPl} in the pipeline.` : 'Nothing triaged yet.'}</p>
<p style="margin:8px 0 0"><button type="button" class="btn" data-ibopen>Open the Idea board →</button></p>`;
    h.querySelector('[data-ibopen]').addEventListener('click', () => { const b = document.querySelector('#it-type [data-v="board"]'); if (b) { b.click(); window.scrollTo({ top: 0 }); } });
  }
  const _drawAll = drawAll;
  drawAll = function () { _drawAll(); IB.teasers.forEach(h => { if (h.isConnected) teaser(h); else IB.teasers.delete(h); }); };
  window.__ideaBoardTeaser = h => { if (!h) return; IB.teasers.add(h); start(); teaser(h); };
  window.__ideaBoard = (host, stocks) => { if (!host) return; if (stocks) window.__ibST = stocks; IB.hosts.add(host); start(); draw(host); };
  window.addEventListener('claude:export', e => { if (!IB.doc || !e.detail || !e.detail.setRows || !document.querySelector('.ib-tbl')) return;
    e.detail.setRows('.ib-tbl', (IB.doc.rows || []).map(r => ({ Ticker: r.t, Company: r.n, Group: r.g, Side: r.d, Tier: r.tier, Score: String(r.sc), 'In book': r.b ? 'yes' : '',
      Triggers: r.tr.map(t => `${t.l} ${t.s}: ${t.w}` + (t.it || []).map(i => ` [${i.dt} ${i.f || i.p}: ${i.x}${i.id ? ' SB #' + i.id : ''}]`).join('')).join('; '),
      Against: r.ag.map(t => `${t.l} ${t.s}: ${t.w}`).join('; '), Flags: r.fl.map(f => f.join(': ')).join('; '),
      Themes: r.th.map(k => ((IB.doc.themes || {})[k] || [k])[0]).join(', '), 'Your take': (VL[(IB.fb[fbKey(r)] || {}).verdict] || ''), 'Your note': ((IB.fb[fbKey(r)] || {}).why || '') }))); });
  document.querySelectorAll('[data-ib]').forEach(h => window.__ideaBoard(h));
  document.querySelectorAll('[data-ibt]').forEach(h => window.__ideaBoardTeaser(h));
})();

/* stock-signals backtest v1 (Bobby, 2026-12-12): which signals have actually moved each stock, and when its trends ran out.
   Lives in the Leading indicators tab: a "Stock signals" section on each Stocks page (#stocks/<key>/leadind) and on the top tab.
   Data: li/bt.json beside the page, built by jobs/stock-signals-backtest/build_bt.py from Snowflake views
   SRS_ANALYSTS.BOBBY_ASHKENAZI.LI_BT_* (Visible Alpha daily prices and consensus history, UBS crowding).
   API: window.__btView(key, el)  per-stock panel;  window.__btTop(el)  universe view. */
(function () {
  if (window.__btTab) return; window.__btTab = 1;
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const S = { d: null, err: '', loading: false, f: { q: '', sector: new Set(), read: new Set(), status: new Set(), tier: 'All' }, sort: ['net', -1], ssort: null, hosts: new Set() };
  const pc = (v, d = 1) => v == null || isNaN(+v) ? 'n/a' : ((+v) >= 0 ? '+' : '') + (+v * 100).toFixed(d) + '%';
  const nf = (v, d = 2) => v == null || isNaN(+v) ? 'n/a' : (+v).toFixed(d);
  const sg = v => v == null || isNaN(+v) ? '' : (+v > 0 ? 'c-pos' : +v < 0 ? 'c-neg' : '');
  const READ = { 'strong bullish': 2, 'bullish': 1, 'lean bullish': 1, 'mixed': 0, 'neutral': 0, 'lean bearish': -1, 'bearish': -1, 'strong bearish': -2 };
  const dots = n => n === 0 || n == null ? '<span class="bt-ring" title="Neutral"></span>'
    : Array(Math.abs(n)).fill(`<span class="bt-dot" style="background:${n > 1 ? '#15803d' : n > 0 ? '#22c55e' : n < -1 ? '#b91c1c' : '#ef4444'}"></span>`).join('');
  const readDots = r => dots(READ[r] || 0);
  const readWord = r => ({ 'strong bullish': 'Very Positive', 'bullish': 'Positive', 'lean bullish': 'Positive (weak evidence)', 'mixed': 'Neutral (mixed)', 'neutral': 'Neutral', 'lean bearish': 'Negative (weak evidence)', 'bearish': 'Negative', 'strong bearish': 'Very Negative' }[r] || 'Neutral');
  const verdictChip = v => `<span class="chip bt-v bt-v-${esc(String(v).replace(/\s+/g, '-'))}">${esc(v)}</span>`;

  const CSS = `
  .bt-dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:2px;vertical-align:middle}
  .bt-ring{display:inline-block;width:9px;height:9px;border-radius:50%;border:1.5px solid #9ca3af;vertical-align:middle;margin-right:2px}
  .bt-v{font-size:11px}.bt-v-works{background:#e3f3ea;color:#1f7a4d}.bt-v-weak{background:#fbf0d9;color:#9a6200}.bt-v-no-edge{background:#eceff2;color:#6b7480}
  .bt-take{font-size:14px;margin:4px 0 8px}
  .bt-wrap .li-tbl th{position:sticky;top:0;background:var(--bg,#fff);z-index:2}
  .bt-wrap .li-tbl td:first-child,.bt-wrap .li-tbl th:first-child{position:sticky;left:0;background:var(--bg,#fff);z-index:1}
  .bt-scroll{overflow:auto;max-height:70vh}
  .bt-bar{display:flex;gap:8px;flex-wrap:nowrap;overflow-x:auto;align-items:center;margin:6px 0 10px;position:sticky;top:0;background:var(--bg,#fff);z-index:5;padding:4px 0}
  .bt-bar input,.bt-bar select{font:inherit;padding:4px 6px;border:1px solid var(--line,#dde2e7);border-radius:5px;background:transparent;color:inherit}
  .bt-ms{position:relative}.bt-ms>button{font:inherit;padding:4px 8px;border:1px solid var(--line,#dde2e7);border-radius:5px;background:transparent;cursor:pointer;color:inherit}
  .bt-ms>button.on{border-color:#2563eb;background:rgba(37,99,235,.08)}
  .bt-pop{display:none;position:fixed;z-index:60;background:var(--bg,#fff);border:1px solid var(--line,#dde2e7);border-radius:8px;box-shadow:0 6px 20px rgba(0,0,0,.15);padding:6px;max-height:300px;overflow:auto;min-width:200px}
  .bt-pop.open{display:block}.bt-pop label{display:flex;gap:6px;align-items:center;padding:3px 6px;cursor:pointer;white-space:nowrap}
  .bt-count{margin-left:auto;opacity:.7;white-space:nowrap}
  .bt-hint{font-size:12px;opacity:.75;margin:2px 0 8px}
  details.bt-d>summary{cursor:pointer;font-weight:600;margin:8px 0}
  .bt-legend{display:flex;gap:14px;flex-wrap:wrap;font-size:12px;opacity:.85;margin:2px 0}
  .bt-legend i{display:inline-block;width:14px;height:3px;vertical-align:middle;margin-right:4px}
  .bt-tip{position:fixed;pointer-events:none;background:#111827;color:#fff;padding:4px 7px;border-radius:5px;font-size:12px;display:none;z-index:70}
  `;
  function css() { if (document.getElementById('bt-css')) return; const st = document.createElement('style'); st.id = 'bt-css'; st.textContent = CSS; document.head.appendChild(st); }

  async function load() {
    if (S.d || S.loading) return; S.loading = true;
    try { const r = await fetch('li/bt.json', { cache: 'no-cache' }); if (!r.ok) throw new Error('HTTP ' + r.status); S.d = await r.json(); }
    catch (e) { S.err = 'Stock-signal backtest could not load: ' + (e && e.message || e); }
    S.loading = false; S.hosts.forEach(h => { try { h(); } catch (e) {} });
  }
  function tip() { let t = document.getElementById('bt-tip'); if (!t) { t = document.createElement('div'); t.id = 'bt-tip'; t.className = 'bt-tip'; document.body.appendChild(t); } return t; }
  /* click-to-sort for static tables (past trend runs): sorts rows in place by the cell's number, else its text */
  function wireDomSort(el) {
    el.querySelectorAll('table.bt-rs').forEach(tb => tb.querySelectorAll('thead th').forEach((th, i) => {
      th.style.cursor = 'pointer'; th.title = 'Click to sort';
      th.addEventListener('click', () => {
        const d = th.dataset.dir === '-1' ? 1 : -1; tb.querySelectorAll('thead th').forEach(x => { delete x.dataset.dir; x.textContent = x.textContent.replace(/ [▲▼]$/, ''); });
        th.dataset.dir = d; th.textContent += d > 0 ? ' ▲' : ' ▼';
        const num = t => { const m = String(t).replace(/[−–]/g, '-').replace(/,/g, '').match(/-?\+?\d+(\.\d+)?/); return m ? parseFloat(m[0]) : null; };
        const body = tb.tBodies[0], rows = [...body.rows];
        rows.sort((a, b) => { const x = a.cells[i].innerText, y = b.cells[i].innerText, nx = i ? num(x) : null, ny = i ? num(y) : null;
          if (nx != null && ny != null) return (nx - ny) * d; if (nx == null && ny != null) return 1; if (ny == null && nx != null) return -1; return x.localeCompare(y) * d; });
        rows.forEach(r => body.appendChild(r));
      });
    }));
  }
  function wireTips(el) {
    const t = tip();
    el.querySelectorAll('[data-t]').forEach(x => {
      x.addEventListener('mousemove', e => { t.style.display = 'block'; t.textContent = x.dataset.t; t.style.left = (e.clientX + 10) + 'px'; t.style.top = (e.clientY + 10) + 'px'; });
      x.addEventListener('mouseleave', () => { t.style.display = 'none'; });
    });
  }

  /* ---------- per-stock ---------- */
  function chart(doc) {
    const c = doc.chart || {}, n = (c.wk || []).length; if (n < 10) return '<p class="sub">Not enough weekly prices to chart.</p>';
    const W = 960, H = 250, L = 52, R = 14, T = 16, B = 26, H2 = 90;
    const px = c.px, ma = c.ma, vals = px.concat(ma).filter(v => v != null), lo = Math.min(...vals), hi = Math.max(...vals);
    const x = i => L + (W - L - R) * i / (n - 1), y = v => T + (H - T - B) * (1 - (v - lo) / (hi - lo || 1));
    const idx = {}; c.wk.forEach((w, i) => idx[w] = i);
    let g = `<svg class="li-chart" viewBox="0 0 ${W} ${H + H2}" role="img" aria-label="Weekly close and 40-week average, local currency; revenue revisions below">`;
    (doc.runs || []).forEach(rn => {
      const a = rn.start < c.wk[0] ? 0 : idx[rn.start], b = idx[rn.end]; if (a == null || b == null) return;
      g += `<rect x="${x(a)}" y="${T}" width="${Math.max(1, x(b) - x(a))}" height="${H - T - B}" fill="${rn.dir === 'up' ? '#22c55e' : '#ef4444'}" opacity=".07"/>`;
      const ti = idx[rn.turn]; if (ti != null && !rn.open) g += `<text x="${x(ti)}" y="${rn.dir === 'up' ? y(px[ti]) - 6 : y(px[ti]) + 14}" font-size="12" text-anchor="middle" fill="${rn.dir === 'up' ? '#b91c1c' : '#15803d'}">${rn.dir === 'up' ? '▼' : '▲'}</text>`;
    });
    for (let k = 0; k <= 4; k++) { const v = lo + (hi - lo) * k / 4; g += `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" stroke="#eef0f2"/><text x="${L - 6}" y="${y(v) + 4}" font-size="10" text-anchor="end" fill="#6b7480">${v >= 100 ? v.toFixed(0) : v.toFixed(2)}</text>`; }
    const path = a => a.map((v, i) => v == null ? '' : `${i && a[i - 1] != null ? 'L' : 'M'}${x(i).toFixed(1)},${y(v).toFixed(1)}`).join('');
    g += `<path d="${path(ma)}" fill="none" stroke="#9ca3af" stroke-width="1.5" stroke-dasharray="4 3"/><path d="${path(px)}" fill="none" stroke="#0e5e6f" stroke-width="2"/>`;
    const step = Math.max(1, Math.floor(n / 9));
    for (let i = 0; i < n; i += step) g += `<text x="${x(i)}" y="${H - 8}" font-size="10" text-anchor="middle" fill="#6b7480">${esc(c.wk[i].slice(0, 7))}</text>`;
    for (let i = 0; i < n; i += 2) g += `<rect x="${x(i) - 3}" y="${T}" width="6" height="${H - T - B}" fill="transparent" data-t="${esc(c.wk[i])} · close ${nf(px[i])} · 40-wk avg ${nf(ma[i])} · RSI ${nf(c.rsi[i], 0)} · rev revision 13w ${pc(c.rr[i])}"/>`;
    const rr = c.rr || [], rv = rr.filter(v => v != null);
    if (rv.length > 5) {
      const m = Math.max(0.02, ...rv.map(Math.abs)), y0 = H + H2 / 2, ys = v => y0 - (H2 / 2 - 8) * v / m;
      g += `<text x="4" y="${H + 10}" font-size="10" fill="#6b7480">Revenue consensus revision, 13 weeks, % (NTM)</text><line x1="${L}" x2="${W - R}" y1="${y0}" y2="${y0}" stroke="#c9d0d6"/>`;
      rr.forEach((v, i) => { if (v == null) return; g += `<rect x="${x(i) - 2}" y="${Math.min(y0, ys(v))}" width="3" height="${Math.abs(ys(v) - y0) || 1}" fill="${v >= 0 ? '#22c55e' : '#ef4444'}" data-t="${esc(c.wk[i])} · revenue revision ${pc(v)}"/>`; });
      g += `<text x="${L - 6}" y="${ys(m) + 4}" font-size="10" text-anchor="end" fill="#6b7480">${pc(m, 0)}</text><text x="${L - 6}" y="${ys(-m) + 4}" font-size="10" text-anchor="end" fill="#6b7480">${pc(-m, 0)}</text>`;
    } else g += `<text x="${L}" y="${H + 30}" font-size="11" fill="#6b7480">No Visible Alpha revenue consensus history for this name.</text>`;
    return g + `</svg><div class="bt-legend"><span><i style="background:#0e5e6f"></i>Weekly close (${esc(doc.vaticker || '')}, local currency, split-adjusted)</span><span><i style="background:#9ca3af"></i>40-week average</span><span><i style="background:#22c55e;opacity:.4"></i>Run above the average</span><span><i style="background:#ef4444;opacity:.4"></i>Run below</span><span>▼ top of a past uptrend · ▲ bottom of a past downtrend</span></div>`;
  }
  function sigTable(doc) {
    const a = (doc.signals || []).slice(); if (!a.length) return '<p class="sub">No signal had 52+ weeks of history with forward returns.</p>';
    if (S.ssort) { const [k, d] = S.ssort; a.sort((p, q) => { const x = p[k], y = q[k]; if (x == null) return 1; if (y == null) return -1; return (typeof x === 'string' ? x.localeCompare(y) : x - y) * d; }); }
    const th = (k, l, t) => `<th data-bts="${k}" title="${esc(t || '')}">${l}${S.ssort && S.ssort[0] === k ? (S.ssort[1] > 0 ? ' ▲' : ' ▼') : ''}</th>`;
    return `<div class="bt-scroll"><table class="li-tbl"><thead><tr>${th('label', 'Signal')}${th('read', 'Read now')}${th('verdict', 'Verdict', 'works: |t| ≥ 2 and the same sign in both halves of history; weak: |t| ≥ 1.3, same sign')}${th('style', 'How it works', 'momentum: high reading, better next 13 weeks; contrarian: high reading, worse')}${th('t', 't-stat', 'Rank correlation t-stat with the sample shrunk by 13 for overlapping windows')}${th('ic13', 'Rank corr, next 13 wks')}${th('ic26', 'Rank corr, next 26 wks')}<th>1st / 2nd half</th>${th('hi_x13', 'Top fifth: next 13 wks vs coverage')}${th('lo_x13', 'Bottom fifth: next 13 wks vs coverage')}${th('spread', 'Spread (top − bottom)')}${th('oos_spread', 'Out-of-sample spread', 'Second half of history, using cut points set on the first half')}<th>Hit rate top / bottom (beat coverage)</th><th>15%+ drawdown odds, 26 wks: top / bottom</th>${th('cur_pct', 'Now (percentile of own history)')}<th>Fifth cut points (20th / 80th)</th>${th('n', 'Weeks tested')}</tr></thead><tbody>${a.map(s => {
      const rd = s.read === 'bullish' ? 1 : s.read === 'bearish' ? -1 : 0;
      return `<tr class="dp" data-dp="1"><td>${dots(rd)} <b>${esc(s.label)}</b><div class="li-meta">${esc(s.family)} · ${esc(s.unit)}</div></td>
      <td class="${rd > 0 ? 'c-pos' : rd < 0 ? 'c-neg' : ''}">${esc(s.read)}${s.exp_x13 != null && s.read !== 'neutral' ? ' · history ' + pc(s.exp_x13) + ' vs coverage next 13 wks' : ''}</td>
      <td>${verdictChip(s.verdict)}</td><td>${esc(s.style || '')}</td><td class="n">${nf(s.t)}</td><td class="n ${sg(s.ic13)}">${nf(s.ic13, 3)}</td><td class="n ${sg(s.ic26)}">${nf(s.ic26, 3)}</td>
      <td class="n">${nf(s.ic_h1, 2)} / ${nf(s.ic_h2, 2)}${s.stable ? '' : ' ⚠'}</td><td class="n ${sg(s.hi_x13)}">${pc(s.hi_x13)}</td><td class="n ${sg(s.lo_x13)}">${pc(s.lo_x13)}</td>
      <td class="n ${sg(s.spread)}">${pc(s.spread)}</td><td class="n ${sg(s.oos_spread)}">${pc(s.oos_spread)}</td><td class="n">${pc(s.hi_hit, 0).replace('+', '')} / ${pc(s.lo_hit, 0).replace('+', '')}</td>
      <td class="n">${pc(s.hi_dd15, 0).replace('+', '')} / ${pc(s.lo_dd15, 0).replace('+', '')}</td><td class="n">${esc(s.cur_txt)} (${pc(s.cur_pct, 0).replace('+', '')}, ${esc(s.zone)} fifth) <span class="li-meta">${esc(s.cur_wk || '')}</span></td>
      <td class="n">${esc(s.p20_txt)} / ${esc(s.p80_txt)}</td><td class="n">${esc(s.n)} <span class="li-meta">from ${esc(s.first)}</span></td></tr>`;
    }).join('')}</tbody></table></div>`;
  }
  const SL = { ext40: 'Stretch vs 40-week average', mom13: '13-week return', mom12_1: '12-month momentum', rsi14: '14-week RSI', volr: 'Volume surge', rev_rev13: 'Revenue revisions', eps_rev13: 'EPS revisions', pe_z3y: 'Forward P/E vs own 3 years', crowd: 'UBS crowding', dd52: 'Distance from 52-week high' };
  function runTable(doc, dir) {
    const a = (doc.runs || []).filter(r => r.dir === dir).slice().reverse(); if (!a.length) return '<p class="sub">None of 13+ weeks.</p>';
    const up = dir === 'up';
    return `<div class="bt-scroll" style="max-height:40vh"><table class="li-tbl bt-rs"><thead><tr><th>Run</th><th>Weeks</th><th>${up ? 'Top' : 'Bottom'} (week)</th><th>Weeks to ${up ? 'top' : 'bottom'}</th><th>Move start → ${up ? 'top' : 'bottom'}</th><th>Stretch at ${up ? 'top' : 'bottom'} (vs 40-wk avg)</th><th>${up ? 'Max' : 'Min'} stretch</th><th>RSI at turn / ${up ? 'max' : 'min'} RSI</th><th>RSI extreme led price by (wks)</th><th>Revenue revision at turn (13 wks)</th><th>Revisions led price by (wks)</th><th>Fwd P/E z at turn</th><th>Next 26 wks after the turn</th></tr></thead><tbody>${a.map(r => `<tr class="dp" data-dp="1">
      <td>${dots(r.open ? 0 : up ? -1 : 1)} ${esc(r.start)} → ${r.open ? '<b>still running</b>' : esc(r.end)}</td><td class="n">${esc(r.weeks)}</td><td>${esc(r.turn)} <span class="li-meta">@ ${nf(r.px_turn)}</span></td><td class="n">${esc(r.wk_to_turn)}</td>
      <td class="n ${sg(r.move)}">${pc(r.move, 0)}</td><td class="n ${sg(r.ext_turn)}">${pc(r.ext_turn, 0)}</td><td class="n">${pc(r.ext_max, 0)}</td><td class="n">${nf(r.rsi_turn, 0)} / ${nf(r.rsi_ext, 0)}</td>
      <td class="n">${r.rsi_lead == null ? 'n/a' : esc(r.rsi_lead)}</td><td class="n ${sg(r.rr_turn)}">${pc(r.rr_turn)}</td><td class="n">${r.rr_lead == null ? 'n/a' : esc(r.rr_lead)}</td><td class="n">${nf(r.pz_turn)}</td>
      <td class="n ${sg(r.after)}">${r.open ? 'n/a' : pc(r.after, 0)}</td></tr>`).join('')}</tbody></table></div>`;
  }
  function markerTable(doc, dir) {
    const a = (doc.markers || {})[dir] || []; if (!a.length) return `<p class="sub">Fewer than 40 weeks inside ${dir === 'up' ? 'up' : 'down'}trends of 26+ weeks: not tested.</p>`;
    const up = dir === 'up';
    return `<table class="li-tbl"><thead><tr><th>Marker</th><th>Reading</th><th>Next 13 wks when it fired</th><th>Next 13 wks, all mature-trend weeks</th><th>Edge</th><th>15%+ drawdown odds within 26 wks: fired / all</th><th>Weeks fired / tested</th></tr></thead><tbody>${a.map(m => `<tr class="dp" data-dp="1">
      <td>${dots((m.edge || 0) < 0 ? -1 : 1)} <b>${esc(SL[m.sig] || m.sig)}</b> in its ${esc(m.zone)} fifth</td><td>${m.zone === 'top' ? '≥ ' : '≤ '}${esc(fmtCut(m.sig, m.cut))}</td>
      <td class="n ${sg(m.fa13_zone)}">${pc(m.fa13_zone)}</td><td class="n ${sg(m.fa13_all)}">${pc(m.fa13_all)}</td><td class="n ${sg(m.edge)}">${pc(m.edge)}</td>
      <td class="n">${pc(m.dd15_zone, 0).replace('+', '')} / ${pc(m.dd15_all, 0).replace('+', '')}</td><td class="n">${esc(m.n_zone)} / ${esc(m.n)}</td></tr>`).join('')}</tbody></table>
      <p class="li-meta">${up ? 'Inside uptrends already 26+ weeks old: the readings that came before the weakest next 13 weeks (absolute return, local currency).' : 'Inside downtrends already 26+ weeks old: the readings that came before the strongest next 13 weeks.'} Cut points are set on the whole history (in-sample).</p>`;
  }
  function fmtCut(sig, v) {
    if (v == null) return 'n/a';
    if (['ext40', 'mom13', 'mom12_1', 'rev_rev13', 'eps_rev13', 'dd52'].includes(sig)) return pc(v);
    if (sig === 'volr') return nf(v) + 'x';
    return nf(v, 1);
  }
  function stockHtml(doc) {
    const r = doc.read, cr = (doc.runs || []).find(x => x.open), t = doc.trend || {};
    const take = `${readDots(r)} <b>Stock signals: ${esc(readWord(r))}.</b> ${esc(doc.status)}${cr ? ` (${cr.weeks} weeks, ${pc(cr.move_now, 0)} since it began, ${pc(cr.ext_now, 0)} vs the 40-week average)` : ''}. ${doc.n_works ? `${doc.n_works} signal${doc.n_works > 1 ? 's' : ''} passed the test on this stock’s own history.` : 'No signal passed the test on this stock’s own history.'}`;
    return `<section class="panel bt-wrap"><div class="panel-h"><h2>Stock signals backtest · ${esc(doc.company)}</h2><span class="sub">Weekly, ${esc(doc.price_from)} to ${esc(doc.price_to)} · as of ${esc((S.d || {}).generated || '')} · refreshed weekly (Sunday) by the scheduled task “Stock signals backtest refresh”</span></div>
      <div class="bt-take">${take}</div>
      <ul>${(doc.summary || []).map(b => `<li class="dp" data-dp="1">${b.startsWith('No signal') ? dots(0) : dots(0)} ${esc(b)}</li>`).join('')}</ul>
      <p class="bt-hint">Forward returns are measured against the equal-weight average of the ${esc((S.d || {}).overview ? S.d.overview.n_stocks : '')} Tier 1-2 names (local currency), so a signal is judged on whether it picked this stock’s outperformance, not the market.</p></section>
      <section class="panel bt-wrap"><div class="panel-h"><h2>Price, trend runs and revisions (last 3 years)</h2></div>${chart(doc)}</section>
      <section class="panel bt-wrap"><div class="panel-h"><h2>Which signals have mattered for ${esc(doc.company)}</h2><span class="sub">Each signal ranked against this stock’s next 13 and 26 weeks vs coverage, over its own history · click a header to sort</span></div>${sigTable(doc)}
      <p class="li-meta">Revision signals use Visible Alpha consensus: revenue = “${esc(doc.rev_kpi || 'n/a')}”, EPS = “${esc(doc.eps_kpi || 'n/a')}”, blended to next twelve months by fiscal year-end. Prices: Visible Alpha daily market data (${esc(doc.vaticker || '')}).</p></section>
      <section class="panel bt-wrap"><div class="panel-h"><h2>Trend exhaustion: past uptrends and their tops</h2><span class="sub">${t.up_n || 0} uptrends of 26+ weeks · median ${nf(t.up_med_weeks, 0)} weeks, ${pc(t.up_med_move, 0)} to the top, peak stretch ${pc(t.up_med_ext, 0)}, then ${pc(t.up_med_after, 0)} within 26 weeks</span></div>
      ${markerTable(doc, 'up')}<details class="bt-d"><summary>Every uptrend of 13+ weeks</summary>${runTable(doc, 'up')}</details></section>
      <section class="panel bt-wrap"><div class="panel-h"><h2>Bottoming: past downtrends and their lows</h2><span class="sub">${t.dn_n || 0} downtrends of 26+ weeks · median ${nf(t.dn_med_weeks, 0)} weeks, ${pc(t.dn_med_move, 0)} to the low, then ${pc(t.dn_med_after, 0)} within 26 weeks</span></div>
      ${markerTable(doc, 'down')}<details class="bt-d"><summary>Every downtrend of 13+ weeks</summary>${runTable(doc, 'down')}</details></section>
      <section class="panel bt-wrap"><details class="bt-d"><summary>Method, sources and limits</summary>${methodHtml()}</details></section>`;
  }
  function methodHtml() {
    return `<ul>
      <li><b>Question:</b> for each stock, which readings (price trend, revisions, valuation, crowding) came before it beat or lagged the other Tier 1-2 names over the next 13 and 26 weeks, and what marked the end of its trends.</li>
      <li><b>Data:</b> Visible Alpha daily market data (split-adjusted closes, local currency) from 2007; Visible Alpha consensus history for next-12-month revenue and EPS (as-of each week, from 2018-2022 depending on name); UBS crowding hub (software names, from 2017). All in Snowflake views SRS_ANALYSTS.BOBBY_ASHKENAZI.LI_BT_MAP, LI_BT_W, LI_BT_KPI, LI_BT_FWD, LI_BT_P, LI_BT_STATS, LI_BT_TREND, LI_BT_MATURE.</li>
      <li><b>Test:</b> Spearman rank correlation between each weekly reading and the next 13 weeks’ log return minus the coverage equal-weight return. t-stats shrink the sample 13-fold for overlapping windows. A signal “works” at |t| ≥ 2 with the same sign in both halves of history, “weak” at |t| ≥ 1.3. The out-of-sample spread sets the top and bottom fifths on the first half and measures the second half.</li>
      <li><b>Read now:</b> a signal that works or is weak, sitting in its top or bottom fifth today. The stock read weights those by |t|.</li>
      <li><b>Trend runs:</b> consecutive weeks above or below the 40-week average; tops and bottoms are the highest or lowest close inside each run. Exhaustion markers: inside trends already 26+ weeks old, the signal extremes that came before the weakest (or, in downtrends, strongest) next 13 weeks.</li>
      <li><b>Limits:</b> 13 signals per stock are tested, so expect about one false “weak” per stock by chance; fifth cut points are in-sample except the out-of-sample column; revision history is short (mostly 2021 onward) and covers 85 names for revenue, 73 for EPS; NBIS starts at its Oct-2024 relisting; Compeq (2313 TT) has no Visible Alpha price feed. This is a record of what has worked, not a forecast.</li></ul>`;
  }
  window.__btView = function (key, el) {
    css(); const paint = () => {
      if (!document.body.contains(el)) { S.hosts.delete(paint); return; }
      if (!S.d) { el.innerHTML = `<section class="panel"><p class="sub">${esc(S.err || 'Loading the stock-signal backtest…')}</p></section>`; return; }
      const docs = S.d.docs || {}, U = s => String(s || '').toUpperCase().replace(/\s+/g, '-');
      const doc = docs[key] || Object.values(docs).find(d => U(d.key) === U(key) || U(d.bbg) === U(key) || U((d.bbg || '').split(' ')[0]) === U(key));
      if (!doc) { el.innerHTML = `<section class="panel"><p class="sub">No stock-signal backtest for ${esc(key)} (no Visible Alpha price history mapped).</p></section>`; return; }
      el.innerHTML = stockHtml(doc);
      el.querySelectorAll('[data-bts]').forEach(th => th.addEventListener('click', () => { const k = th.dataset.bts; S.ssort = [k, S.ssort && S.ssort[0] === k ? -S.ssort[1] : -1]; paint(); }));
      wireTips(el); wireDomSort(el);
    };
    S.hosts.add(paint); paint(); load();
  };

  /* ---------- universe ---------- */
  function ms(id, label, vals, set) {
    return `<div class="bt-ms" data-ms="${id}"><button class="${set.size ? 'on' : ''}">${esc(label)}${set.size ? ' (' + set.size + ')' : ''} ▾</button><div class="bt-pop">${vals.map(v => `<label><input type="checkbox" value="${esc(v)}" ${set.has(v) ? 'checked' : ''}>${esc(v)}</label>`).join('')}</div></div>`;
  }
  function topHtml() {
    const ov = S.d.overview || {}, f = S.f, q = f.q.toLowerCase();
    const all = ov.board || [];
    let rows = all.filter(b => (!f.sector.size || f.sector.has(b.sector)) && (!f.read.size || f.read.has(b.read)) && (!f.status.size || f.status.has(b.status)) && (f.tier === 'All' || String(b.tier) === f.tier)
      && (!q || JSON.stringify(b).toLowerCase().includes(q)));
    const [k, d] = S.sort;
    const val = b => k === 'net' ? (READ[b.read] || 0) * 10 + (b.net || 0) : k === 'weeks' ? (b.run ? (b.run.dir === 'up' ? 1 : -1) * b.run.weeks : 0) : k === 'ext' ? (b.run ? b.run.ext_now : null) : b[k];
    rows.sort((a, b) => { const x = val(a), y = val(b); if (x == null) return 1; if (y == null) return -1; return (typeof x === 'string' ? x.localeCompare(y) : x - y) * d; });
    const th = (key, l) => `<th data-btt="${key}">${l}${k === key ? (d > 0 ? ' ▲' : ' ▼') : ''}</th>`;
    const secs = [...new Set(all.map(b => b.sector))].sort(), reads = Object.keys(READ).filter(r => all.some(b => b.read === r)), stats = [...new Set(all.map(b => b.status))].sort();
    const sigRows = (ov.signals || []).slice().sort((a, b) => (b.works_mom + b.works_con) - (a.works_mom + a.works_con));
    const bull = all.filter(b => READ[b.read] > 0).length, bear = all.filter(b => READ[b.read] < 0).length, exh = all.filter(b => /exhaustion|bottoming/.test(b.status));
    const best = sigRows[0] || {}, pez = sigRows.find(s => s.sig === 'pe_z3y') || {};
    return `<div class="bt-take">${dots(0)} <b>Takeaway: Neutral.</b> Stock-by-stock, few signals clear the bar: <b>${esc(best.label || '')}</b> works on ${esc((best.works_mom || 0) + (best.works_con || 0))} of ${esc(best.n_stocks || 0)} names; <b>forward P/E vs its own 3 years</b> is the most consistent (median rank corr ${nf(pez.med_ic13, 2)}, cheap beats rich by ${pc(-(pez.med_oos || 0), 0)} out of sample). Today <b>${bull}</b> names read positive and <b>${bear}</b> negative; <b>${exh.length}</b> show exhaustion or bottoming signs.</div>
      <h3>Which signals work, across the ${esc(ov.n_stocks)} names</h3>
      <div class="bt-scroll" style="max-height:45vh"><table class="li-tbl"><thead><tr><th>Signal</th><th>Family</th><th>Names tested</th><th>Median rank corr, next 13 wks</th><th>Works as momentum (names)</th><th>Works as contrarian (names)</th><th>Weak (names)</th><th>Median spread top − bottom fifth, 13 wks vs coverage</th><th>Median out-of-sample spread</th><th>Unit</th></tr></thead><tbody>${sigRows.map(s => `<tr class="dp" data-dp="1">
        <td>${dots((s.med_oos || 0) > 0.01 ? 1 : (s.med_oos || 0) < -0.01 ? -1 : 0)} <b>${esc(s.label)}</b></td><td>${esc(s.family)}</td><td class="n">${esc(s.n_stocks)}</td><td class="n ${sg(s.med_ic13)}">${nf(s.med_ic13, 3)}</td><td class="n">${esc(s.works_mom)}</td><td class="n">${esc(s.works_con)}</td><td class="n">${esc(s.weak)}</td>
        <td class="n ${sg(s.med_spread)}">${pc(s.med_spread)}</td><td class="n ${sg(s.med_oos)}">${pc(s.med_oos)}</td><td class="li-meta">${esc(s.unit)}</td></tr>`).join('')}</tbody></table></div>
      <h3>Every name: what works and where it stands now</h3>
      <div class="bt-bar"><input id="bt-q" placeholder="Search name, signal, status" value="${esc(f.q)}" size="28">
        ${ms('sector', 'Sector', secs, f.sector)}${ms('read', 'Read now', reads, f.read)}${ms('status', 'Trend status', stats, f.status)}
        <label>Tier <select id="bt-tier">${['All', '1', '2'].map(s => `<option ${s === f.tier ? 'selected' : ''}>${s}</option>`).join('')}</select></label>
        <button id="bt-clear" class="chip">Clear</button><span class="bt-count">Showing ${rows.length} of ${all.length}</span></div>
      <div class="bt-scroll"><table class="li-tbl"><thead><tr>${th('company', 'Company')}${th('net', 'Read now')}${th('sector', 'Sector')}${th('status', 'Trend status')}${th('weeks', 'Run (weeks, + above / − below)')}${th('ext', 'Stretch vs 40-wk avg')}<th>Longer / more stretched than past runs</th><th>Exhaustion markers firing</th>${th('n_works', 'Signals that work')}<th>Best signals (t-stat)</th><th>At an extreme now</th></tr></thead><tbody>${rows.map(b => {
        const rn = b.run || {};
        return `<tr class="dp" data-dp="1"><td><a href="#stocks/${encodeURIComponent(b.key)}/leadind" data-btgo="${esc(b.key)}">${esc(b.company)}</a></td><td class="${READ[b.read] > 0 ? 'c-pos' : READ[b.read] < 0 ? 'c-neg' : ''}">${readDots(b.read)} ${esc(b.read)}</td><td>${esc(b.sector)}</td><td>${esc(b.status)}</td>
        <td class="n ${rn.dir === 'up' ? 'c-pos' : rn.dir === 'down' ? 'c-neg' : ''}">${rn.weeks ? (rn.dir === 'up' ? '+' : '−') + rn.weeks : 'n/a'}</td><td class="n ${sg(rn.ext_now)}">${pc(rn.ext_now, 0)}</td>
        <td class="n">${rn.n_past ? `${rn.age_rank} / ${rn.ext_rank} of ${rn.n_past}` : 'n/a'}</td><td>${esc((rn.markers_fired || []).map(m => SL[m] || m).join(', ') || '')}</td><td class="n">${esc(b.n_works)}</td>
        <td>${esc((b.top || []).map(s => `${s.label} (${s.style}, ${s.t > 0 ? '+' : ''}${s.t})`).join('; '))}</td><td>${(b.drivers || []).map(x => `<span class="${x.read === 'bullish' ? 'c-pos' : 'c-neg'}">${esc(x.label)} ${esc(x.cur)}</span>`).join('; ')}</td></tr>`;
      }).join('')}</tbody></table></div>
      <details class="bt-d"><summary>Median rank correlation by sector (next 13 weeks vs coverage)</summary>${sectorTbl(ov)}</details>
      <details class="bt-d"><summary>Method, sources and limits</summary>${methodHtml()}<p class="li-meta">Refresh: scheduled task “Stock signals backtest refresh”, Sundays; it rebuilds the Snowflake export and li/bt.json (job jobs/stock-signals-backtest in the Claude repo).</p></details>`;
  }
  function sectorTbl(ov) {
    const sigs = (ov.signals || []).map(s => s.sig), lab = Object.fromEntries((ov.signals || []).map(s => [s.sig, s.label]));
    return `<div class="bt-scroll" style="max-height:50vh"><table class="li-tbl"><thead><tr><th>Sector</th><th>Names</th>${sigs.map(s => `<th>${esc(lab[s])}</th>`).join('')}</tr></thead><tbody>${(ov.sectors || []).slice().sort((a, b) => a.sector.localeCompare(b.sector)).map(r => `<tr><td>${esc(r.sector)}</td><td class="n">${esc(r.n)}</td>${sigs.map(s => `<td class="n ${sg(r[s])}">${r[s] == null ? '' : nf(r[s], 2)}</td>`).join('')}</tr>`).join('')}</tbody></table></div><p class="li-meta">Green: higher reading came before better next-13-week returns vs coverage (momentum); red: before worse (contrarian).</p>`;
  }
  window.__btTop = function (el) {
    css(); const paint = () => {
      if (!document.body.contains(el)) { S.hosts.delete(paint); return; }
      if (!S.d) { el.innerHTML = `<p class="sub">${esc(S.err || 'Loading the stock-signal backtest…')}</p>`; return; }
      el.innerHTML = topHtml();
      const q = el.querySelector('#bt-q'); if (q) q.addEventListener('input', () => { S.f.q = q.value; clearTimeout(S.qt); S.qt = setTimeout(() => { paint(); const n = el.querySelector('#bt-q'); if (n) { n.focus(); n.setSelectionRange(n.value.length, n.value.length); } }, 250); });
      const t = el.querySelector('#bt-tier'); if (t) t.addEventListener('change', () => { S.f.tier = t.value; paint(); });
      const c = el.querySelector('#bt-clear'); if (c) c.addEventListener('click', () => { S.f = { q: '', sector: new Set(), read: new Set(), status: new Set(), tier: 'All' }; paint(); });
      el.querySelectorAll('[data-ms]').forEach(w => {
        const set = S.f[w.dataset.ms], btn = w.querySelector('button'), pop = w.querySelector('.bt-pop');
        btn.addEventListener('click', e => { e.stopPropagation(); document.querySelectorAll('.bt-pop.open').forEach(p => p !== pop && p.classList.remove('open')); const b = btn.getBoundingClientRect(); pop.style.left = b.left + 'px'; pop.style.top = (b.bottom + 4) + 'px'; pop.classList.toggle('open'); });
        pop.addEventListener('click', e => e.stopPropagation());
        pop.querySelectorAll('input').forEach(cb => cb.addEventListener('change', () => { cb.checked ? set.add(cb.value) : set.delete(cb.value); paint(); }));
      });
      el.querySelectorAll('[data-btt]').forEach(th => th.addEventListener('click', () => { const k = th.dataset.btt; S.sort = [k, S.sort[0] === k ? -S.sort[1] : -1]; paint(); }));
      el.querySelectorAll('[data-btgo]').forEach(a => a.addEventListener('click', () => { try { localStorage.setItem('td-li-stock', 'sig'); } catch (e) {} }));
    };
    S.hosts.add(paint); paint(); load();
  };
  document.addEventListener('click', () => document.querySelectorAll('.bt-pop.open').forEach(p => p.classList.remove('open')));
})();

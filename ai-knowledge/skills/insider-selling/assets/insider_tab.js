/* insider-selling v4 — Stocks › Insider selling sub-tab (layout agreed with Bobby 2026-12-24). Reads the page's `insider_selling` and `pay_governance` collections (doc id = Stocks key). */
const ISD = { docs: {}, pg: {}, started: false };
function isStart() {
  if (ISD.started) return; ISD.started = true;
  (window.claude && window.claude.use ? window.claude.use('db') : Promise.resolve(null)).then(db => {
    if (!db) return;
    const listen = (name, key) => db.collection(name).onSnapshot(snap => {
      ISD[key] = {}; snap.docs.forEach(d => { ISD[key][String(d.id).toUpperCase()] = JSON.parse(JSON.stringify(d.data())); });
      if ((location.hash || '').startsWith('#stocks/')) renderStocks();
    }, () => {});
    listen('insider_selling', 'docs'); listen('pay_governance', 'pg');
  }).catch(() => {});
}
const isFind = (store, cur) => {
  if (!cur) return null;
  const ks = [cur.key, cur.t, cur.bbg].filter(Boolean).map(k => String(k).toUpperCase());
  for (const k of ks) { if (store[k]) return store[k]; const dash = k.replace(/\s+/g, '-'); if (store[dash]) return store[dash]; }
  return null;
};
const isDoc = cur => isFind(ISD.docs, cur);
const pgDoc = cur => isFind(ISD.pg, cur);
function isView(cur, el) {
  const D = isDoc(cur), G = pgDoc(cur);
  if (!D) { el.innerHTML = '<section class="panel"><p class="muted">No insider selling run yet for this name. Say "run insider selling on ' + esc(cur.t) + '".</p></section>'; return; }
  const WK = ['1M', '3M', '6M', '9M', '12M'], W = el.__isw || '12M', open = el.__iso || (el.__iso = new Set());
  const n0 = v => v == null || !isFinite(v) ? '–' : Math.round(+v).toLocaleString();
  const pc = (v, nd = 1) => v == null || !isFinite(v) ? '–' : (+v).toFixed(nd) + '%';
  const mn = v => { if (v == null || !isFinite(v)) return '–'; const a = Math.abs(v); return (v < 0 ? '−$' : '$') + (a >= 1e9 ? (a / 1e9).toFixed(1) + 'bn' : a >= 1e6 ? (a / 1e6).toFixed(2) + 'm' : a >= 1e3 ? (a / 1e3).toFixed(0) + 'k' : a.toFixed(0)); };
  const days = { '1M': 30, '3M': 91, '6M': 182, '9M': 273, '12M': 365 };
  const inW = d => { const end = new Date(D.asof + 'T00:00:00'), t = new Date(d + 'T00:00:00'); return (end - t) / 864e5 < days[W] && t <= end; };
  const trTag = t => ({ accelerating: 'trend change: accelerating', slowing: 'trend change: slowing', stopped: 'stopped', routine: 'routine', none: 'no selling' })[t] || '';
  let h = `<section class="panel"><div class="panel-h"><h2>Insider selling</h2><span class="sub">as of ${esc(D.asof)} · proxy ${esc(D.proxy_filed || '')} (record ${esc(D.proxy_record_date || '')})${D.generated ? ' · ' + esc(D.generated) : ''}${D.notion_url ? ` · <a href="${esc(D.notion_url)}" target="_blank" rel="noopener">Notion</a>` : ''}</span></div>`;
  if (D.verdict) h += `<p><b>${esc(D.verdict)}</b></p>`;
  h += `<details><summary><b>Summary: where the trend changed</b></summary><ul>${arr(D.read).map(x => `<li>${esc(x)}</li>`).join('')}</ul></details></section>`;
  // 2. windows
  h += `<section class="panel" style="padding:0"><div class="panel-h" style="padding:14px 16px 0"><h2>Selling and buying by window</h2></div><div class="tbl-wrap"><table class="dt"><thead><tr><th>Window</th><th class="n">Sellers</th><th class="n">Shares sold</th><th class="n">$ sold</th><th class="n">% of vested stake</th><th class="n">% of total stake</th><th class="n">% shares out</th><th class="n">Vested in window</th><th class="n">% 10b5-1</th><th class="n">Buys $</th><th class="n">Buys outside 10b5-1</th></tr></thead><tbody>` +
    WK.map(k => { const w = (D.windows || {})[k] || {}; return `<tr><td>${k}</td><td class="n">${n0(w.sellers)}</td><td class="n">${n0(w.shares_sold)}</td><td class="n">${mn(w.value_sold)}</td><td class="n"><b>${pc(w.pct_vested_stake)}</b></td><td class="n">${pc(w.pct_total_stake)}</td><td class="n">${pc(w.pct_shares_out, 3)}</td><td class="n">${n0(w.vested_in_window)}</td><td class="n">${pc(w.pct_10b5, 0)}</td><td class="n">${mn(w.buy_value)}</td><td class="n">${mn(w.buy_value_discretionary)}</td></tr>`; }).join('') +
    `</tbody></table></div><p class="sub" style="padding:0 16px 12px">Vested stake = proxy beneficial ownership incl. RSUs vesting within 60 days. Total stake = vested + unvested RSUs after 60 days + unvested PSUs at target. Vested in window = gross vests.</p></section>`;
  // 3. insiders
  const btn = k => `<button type="button" class="chip" data-isw="${k}" aria-pressed="${k === W}">${k}</button>`;
  const ins = arr(D.insiders).filter(r => r.stake);
  h += `<section class="panel" style="padding:0"><div class="panel-h" style="padding:14px 16px 0"><h2>Insiders · ${W}</h2></div><div class="chips" style="padding:0 16px" role="group" aria-label="Window">${WK.map(btn).join('')}</div><div class="tbl-wrap"><table class="dt"><thead><tr><th>Insider</th><th class="n">Vested stake (proxy)</th><th class="n">Unvested RSU</th><th class="n">Unvested PSU</th><th class="n">Total stake</th><th class="n">Sold (sh)</th><th class="n">Sold ($)</th><th class="n">Bought (sh)</th><th class="n">Vested in window</th><th class="n">% of vested stake</th><th class="n">% of total stake</th><th class="n">% 10b5-1 (12M)</th><th>Trend</th></tr></thead><tbody>` +
    ins.map(r => {
      const s = r.stake, v = (r.vw || {})[W] || {}, key = r.name, isOpen = open.has(key), t = r.trend || {};
      let row = `<tr class="is-row" data-isn="${esc(key)}" tabindex="0" style="cursor:pointer"><td><b>${isOpen ? '▾' : '▸'} ${esc(r.name)}</b><br><span class="sub">${esc(r.role || '')}</span></td><td class="n">${n0(s.vested)}</td><td class="n">${n0(s.unvested_rsu)}</td><td class="n">${n0(s.unvested_psu)}</td><td class="n">${n0(s.total)}</td><td class="n">${n0((r.shares || {})[W])}</td><td class="n">${mn((r.value || {})[W])}</td><td class="n">${(r.buy_shares || {})[W] ? n0(r.buy_shares[W]) : '–'}</td><td class="n">${n0(v.vested_in_window)}</td><td class="n"><b>${pc(v.pct_vested_sold)}</b></td><td class="n">${pc(v.pct_total_sold)}</td><td class="n">${pc(r.pct_10b5_12m, 0)}</td><td><span class="chip mono">${esc(trTag(t.tag))}</span></td></tr>`;
      if (isOpen) {
        const items = [...arr(D.trades).filter(x => x.insider === r.name && inW(x.date)), ...arr(D.vests).filter(x => x.insider === r.name && inW(x.date)).map(x => ({ ...x, vest: 1 }))].sort((a, b) => b.date.localeCompare(a.date));
        row += `<tr><td colspan="13" style="background:var(--bg2,transparent);padding:8px 16px 14px">${r.trend_note ? `<p>${esc(r.trend_note)}</p>` : ''}<p class="sub">Monthly shares sold, last 3M avg ${n0(t.last3m_monthly)} vs prior 12M avg ${n0(t.prior12m_monthly)}${r.rating != null ? ` · smart-seller rating ${(+r.rating).toFixed(1)} (n=${r.rating_n})` : ''}</p><table class="dt"><thead><tr><th>Date</th><th>Type</th><th class="n">Shares</th><th class="n">Price</th><th class="n">Value</th><th>Plan</th><th class="n">% of vested stake</th></tr></thead><tbody>${items.length ? items.map(x => `<tr><td>${esc(x.date)}</td><td>${esc(x.kind)}</td><td class="n">${n0(x.shares)}</td><td class="n">${x.price ? '$' + (+x.price).toFixed(2) : '–'}</td><td class="n">${x.vest ? '–' : mn(x.value)}</td><td>${x.vest ? '–' : esc(x.plan || '')}</td><td class="n">${x.vest || x.kind === 'Form 144' || !s.vested ? '–' : pc(100 * x.shares / s.vested, 2)}</td></tr>`).join('') : '<tr><td colspan="7">No trades or vests in this window.</td></tr>'}</tbody></table></td></tr>`;
      }
      return row;
    }).join('') + `</tbody></table></div><p class="sub" style="padding:0 16px 12px">Click a name for the trend note and itemized trades and vests. Above 100% of vested stake = sells as shares vest (compare with vested in window).</p></section>`;
  // 4. pay and governance
  if (G) {
    const P = arr(G.pay_mix), E = arr(G.how_earned), T = arr(G.target_table), GV = arr(G.governance);
    h += `<section class="panel" style="padding:0"><div class="panel-h" style="padding:14px 16px 0"><h2>Pay & governance</h2><span class="sub">proxy ${esc(G.proxy_filed || '')}</span></div>`;
    if (P.length) h += `<div class="tbl-wrap"><table class="dt"><thead><tr><th>Executive (${esc(String(P[0].year || ''))})</th><th class="n">Salary</th><th class="n">Cash bonus</th><th class="n">Time RSUs</th><th class="n">PRSUs</th><th class="n">Other</th><th class="n">Total</th><th class="n">y/y</th></tr></thead><tbody>${P.map(r => `<tr><td>${esc(r.name)} <span class="sub">${esc(r.role || '')}</span></td>${['salary', 'bonus', 'rsu', 'prsu', 'other'].map(k => `<td class="n">${mn(r[k])} <span class="sub">${pc(r[k + '_pct'])}</span></td>`).join('')}<td class="n"><b>${mn(r.total)}</b></td><td class="n">${pc(r.yoy_pct)}</td></tr>`).join('')}</tbody></table></div>`;
    if (E.length) h += `<div class="tbl-wrap"><table class="dt"><thead><tr><th>How each piece is earned</th><th>Driver</th><th>Result</th><th>Versus Street</th></tr></thead><tbody>${E.map(r => `<tr><td>${esc(r.component)}</td><td>${esc(r.driver)}</td><td>${esc(r.result || '')}</td><td>${esc(r.vs_street || '')}</td></tr>`).join('')}</tbody></table></div>`;
    if (T.length) h += `<div class="tbl-wrap"><table class="dt"><thead><tr>${arr(T[0]).map(c => `<th>${esc(c)}</th>`).join('')}</tr></thead><tbody>${T.slice(1).map(r => `<tr>${arr(r).map(c => `<td>${esc(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
    if (GV.length) h += `<div class="tbl-wrap"><table class="dt"><thead><tr><th>Governance</th><th>Detail</th></tr></thead><tbody>${GV.map(r => `<tr><td>${esc(r.item)}</td><td>${esc(r.detail)}</td></tr>`).join('')}</tbody></table></div>`;
    h += `</section>`;
  }
  // 5. what Canary and InsiderScore flagged
  const RP = arr(D.reports), FL = arr(D.patterns).filter(p => /Canary|InsiderScore/.test(p.src || ''));
  if (RP.length || FL.length) h += `<section class="panel" style="padding:0"><div class="panel-h" style="padding:14px 16px 0"><h2>What Canary and Verity (InsiderScore) flagged</h2></div><div class="tbl-wrap"><table class="dt"><thead><tr><th>Date</th><th>Source</th><th>Flag</th></tr></thead><tbody>${[...RP.map(r => ({ date: r.date, src: r.src, text: (r.title || '') + (r.summary ? ' — ' + r.summary : ''), url: r.url })), ...FL.map(p => ({ date: p.date, src: p.src, text: p.text }))].sort((a, b) => String(b.date || '').localeCompare(String(a.date || ''))).map(r => `<tr><td>${esc(r.date || '')}</td><td>${r.url ? `<a href="${esc(r.url)}" target="_blank" rel="noopener">${esc(r.src)}</a>` : esc(r.src)}</td><td>${esc(r.text)}</td></tr>`).join('')}</tbody></table></div></section>`;
  if (arr(D.notes).length) h += `<section class="panel"><h2>Data notes</h2><ul>${arr(D.notes).map(x => `<li class="muted">${esc(x)}</li>`).join('')}</ul></section>`;
  el.innerHTML = h;
  el.querySelectorAll('[data-isw]').forEach(b => b.addEventListener('click', () => { el.__isw = b.dataset.isw; isView(cur, el); }));
  const tog = r => { const k = r.dataset.isn; open.has(k) ? open.delete(k) : open.add(k); isView(cur, el); };
  el.querySelectorAll('tr.is-row').forEach(r => { r.addEventListener('click', () => tog(r)); r.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); tog(r); } }); });
}

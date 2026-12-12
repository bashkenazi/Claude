"""Turn the prototype page (page/index.html) into page/overview.js, a module the Tech Daily AI tab loads.
CSS is scoped under .aov; hash routing becomes in-module state; data comes from the page database."""
import json, os, re
H = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(H, 'page/index.html')).read()

css = src[src.index('<style>') + 7:src.index('</style>')]
css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
skip = r'^(:root|@media \(prefers-color-scheme|\*\{|body|a\{|a:hover|button,input|:focus-visible|\.mast|\.wrap|\.brand|\.crumb|\.stamp|main\{|\.mono\{|\.muted\{)'
css = '\n'.join(l.strip() for l in css.split('\n') if l.strip() and not re.match(skip, l.strip()))
def pre(m):
    sel, body = m.group(1), m.group(2)
    if sel.strip().startswith('@'): return m.group(0)
    return ','.join('.aov ' + p.strip() for p in sel.split(',')) + '{' + body + '}'
css = re.sub(r'([^{}]+)\{([^{}]*)\}', pre, css)
css = """.aov{--s2:#8a93a6;--s3:#b7791f;display:flex;flex-direction:column;gap:20px;font-size:15px;line-height:1.5}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .aov{--s2:#7d8698;--s3:#e3a64a}}
:root[data-theme="dark"] .aov{--s2:#7d8698;--s3:#e3a64a}
.aov a{color:var(--accent);text-decoration:none}.aov a:hover{text-decoration:underline}
.aov .aov-top{display:flex;gap:6px 14px;align-items:center;flex-wrap:wrap}
.aov .aov-stamp{margin-left:auto;font-size:12.5px;color:var(--muted)}
.aov .mono{font-family:var(--f-mono);font-variant-numeric:tabular-nums}.aov .muted{color:var(--muted)}
""" + css

js = src[src.index('<script>') + 8:src.rindex('</script>')]
js = js[:js.index("fetch('data.json')")]
def R(a, b, cnt=1):
    global js
    n = js.count(a); assert n == cnt, (n, a[:90]); js = js.replace(a, b)
R("const $ = s => document.querySelector(s);", "let ROOT = null;\nconst $ = s => ROOT.querySelector(s);")
R("let D = null, DP = null, NOW = null;", "let D = null, DP = null, NOW = null, DB = null;")
R("const S = {hideRead: 0,", "const S = {view: '', hideRead: 0,")
js = js.replace('href="#ai-${t.p}"', 'href="#ai" data-go="${t.p}"').replace('href="#ai-${a.id}"', 'href="#ai" data-go="${a.id}"')
R('<a class="more" href="#ai-all" data-act="all24"', '<a class="more" href="#ai" data-go="all" data-act="all24"')
R("""`<a href="#${k}"${(h === k) ? ' aria-current="page"' : ''}>""", """`<a href="#ai" data-go="${k.slice(3)}"${(h === k) ? ' aria-current="page"' : ''}>""")
R("""  const h = location.hash.slice(1) || 'ai', m = h.match(/^ai-([a-z]+)$/), id = m ? m[1] : '';""", """  if (!ROOT || !D) return;
  const id = S.view, h = id ? 'ai-' + id : 'ai';""")
R("$('#nav').innerHTML", "$('#aov-nav').innerHTML")
R("$('#app').innerHTML", "$('#aov-main').innerHTML")
R("  if ((id) && !DP) loadDP();", "  if (!DP) loadDP();")
R("""function loadDP() { if (loadDP.p) return; loadDP.p = fetch('dp.json').then(r => r.json()).then(j => { DP = j.rows; render(true); }).catch(() => {}); }""",
"""function loadDP() {
  if (loadDP.p) return;
  const T = window.__aiOvTestData;
  loadDP.p = (T ? Promise.resolve(T.dp.rows) : DB ? DB.collection('ai_dp').get().then(q => { const rows = []; q.forEach(d => { const x = d.data(); (x.rows || []).forEach(r => rows.push(r)); }); return rows.sort((a, b) => b[1].localeCompare(a[1])); }) : Promise.resolve(null))
    .then(rows => { if (rows) { DP = rows; render(true); } }).catch(() => {});
}""")
R("""document.addEventListener('click', e => {
  const rk""", """function onClick(e) {
  const go = e.target.closest('[data-go]');
  if (go) { e.preventDefault(); if (go.dataset.act === 'all24') { S.ex = {w: '1', sort: 'impact', dir: 'all', g: '', q: '', n: 10}; } else S.ex = {w: '7', sort: 'impact', dir: 'all', g: '', q: '', n: 10}; S.view = go.dataset.go; render(false); return; }
  const rk""")
R("""  else if (act === 'all24') { S.ex.w = '1'; S.ex.sort = 'impact'; S.ex.n = 10; return; }\n""", "")
R("""  e.preventDefault(); render(true);
});
document.addEventListener('change', e => {""", """  e.preventDefault(); render(true);
}
function onChange(e) {""")
R("""  S.ex[k] = e.target.value; S.ex.n = 10; render(true);
});
let qt; document.addEventListener('input', e => { if""", """  S.ex[k] = e.target.value; S.ex.n = 10; render(true);
}
let qt; function onInput(e) { if""")
R("""el.setSelectionRange(el.value.length, el.value.length)); }, 250); });
window.addEventListener('hashchange', () => { S.ex = {w: location.hash === '#ai-all' ? S.ex.w : '7', sort: 'impact', dir: 'all', g: '', q: '', n: 10}; render(false); });
""", """el.setSelectionRange(el.value.length, el.value.length)); }, 250); }
""")
R("  if (keepScroll) window.scrollTo(0, y); else if (h !== cur) window.scrollTo(0, 0);",
  "  if (keepScroll) window.scrollTo(0, y); else if (h !== cur && cur) window.scrollTo(0, ROOT.getBoundingClientRect().top + window.scrollY - ((document.querySelector('.mast') || {}).offsetHeight || 0) - 12);")
js = js.strip()
assert js.startswith('{')
js = js[1:]
js += """
function setData(d) { D = d; NOW = new Date(d.asof + 'Z'); }
function msg(t) { const m = ROOT && ROOT.querySelector('#aov-main'); if (m) m.innerHTML = '<section class="panel"><p class="note">' + esc(t) + '</p></section>'; }
function loadOverview() {
  if (loadOverview.p) return loadOverview.p;
  const T = window.__aiOvTestData;
  if (T) { setData(T.data); return loadOverview.p = Promise.resolve(); }
  return loadOverview.p = (window.claude && window.claude.use ? window.claude.use('db') : Promise.resolve(null)).then(db => {
    DB = db; if (!db) { msg('The AI overview needs the page open on claude.ai.'); return; }
    const tm = setTimeout(() => { if (!D) msg('The AI overview data can’t be reached yet.'); }, 10000);
    db.doc('ai/overview').onSnapshot(sn => { clearTimeout(tm); if (!sn.exists) { msg('Not built yet. The AI tab routine writes it each weekday morning.'); return; } setData(JSON.parse(JSON.stringify(sn.data()))); stamp(); render(true); }, () => { clearTimeout(tm); msg('The AI overview data could not be read.'); });
  }).catch(() => {});
}
function stamp() { const s = ROOT && ROOT.querySelector('#aov-stamp'); if (s && D) s.textContent = 'Data as of ' + when(D.asof) + ' UTC'; }
function show(el) {
  if (!el) return;
  if (ROOT !== el) {
    ROOT = el; el.classList.add('aov');
    if (!document.getElementById('aov-css')) { const st = document.createElement('style'); st.id = 'aov-css'; st.textContent = CSS; document.head.appendChild(st); }
    el.innerHTML = '<div class="aov-top"><nav class="areas" id="aov-nav" aria-label="AI areas"></nav><span class="aov-stamp" id="aov-stamp"></span></div><div id="aov-main" style="display:flex;flex-direction:column;gap:20px"><section class="panel"><p class="note">Loading the AI overview…</p></section></div>';
    el.addEventListener('click', onClick); el.addEventListener('change', onChange); el.addEventListener('input', onInput);
    initRead();
  }
  loadOverview().then(() => { if (D) { stamp(); render(false); } });
}
window.__aiOv = {show};
const el0 = document.getElementById('v-aiov'); if (el0 && !el0.hidden) show(el0);
"""
js = js.rstrip()
# drop the prototype's trailing block close, if present
if js.count('{') < js.count('}'): pass
out = ("/* AI overview for the Bobby Tech Daily AI tab. Generated by make_module.py from page/index.html.\n"
       "   Reads page-db doc ai/overview and collection ai_dp; read state in data/users/<id>/ai_read. */\n"
       "(function () {\nconst CSS = " + json.dumps(css) + ";\n" + js + "\n})();\n")
open(os.path.join(H, 'page/overview.js'), 'w').write(out)
print('overview.js', len(out))

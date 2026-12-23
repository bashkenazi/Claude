"""Refresh the shared "AI build forecast" artifact from Bobby Tech Daily's Forecast tab.

Usage:
  python3 -I refresh.py SRC_DIR [DB_DUMP]

SRC_DIR  folder holding Tech Daily's fc/ files as read_file saved them:
         SRC_DIR/fc/forecast-tab.js, fc/forecast.json, fc/fund.json, fc/dp/*.json
DB_DUMP  optional: the file db_get(forecast/latest, as_file=true) saved. Used instead of
         fc/forecast.json when its updated_at is newer (the live tab reads the db first).

Writes into this folder (fc/...), applies the shared-copy edits to forecast-tab.js and
stamps fc/refresh.json. Exits non-zero, changing nothing, if an edit no longer applies
(the tab's code changed): then update EDITS below to match and run again.
Reads Tech Daily only; never writes to it.
"""
import datetime, glob, json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))

EDITS = [
    ("/* forecast-tab v1.1", "/* SHARED COPY for colleagues: standalone, read-only snapshot of the Tech Daily Forecast tab, made by refresh.py. No database: forecast data from fc/forecast.json; view choices and funding adjustments stay in each viewer's browser (localStorage td-fcs, td-fcs-adj). Ratings filter removed. Plain #section hashes.\n   forecast-tab v1.1"),
    ("localStorage.getItem('td-fc') ||", "localStorage.getItem('td-fcs') ||"),
    ("localStorage.setItem('td-fc', JSON", "localStorage.setItem('td-fcs', JSON"),
    ("""    (async () => {
      try {
        const db = window.claude && window.claude.use ? await window.claude.use('db') : null; if (!db) throw 0;
        const t = setTimeout(fb, 8000);
        db.collection('forecast').doc('latest').onSnapshot(sn => { clearTimeout(t); if (sn && sn.exists) { S.doc = JSON.parse(JSON.stringify(sn.data())); paint(); } else fb(); }, () => { clearTimeout(t); fb(); });
      } catch (e) { fb(); }
    })();""", "    fb();"),
    ("    try { const db = window.claude && window.claude.use ? await window.claude.use('db') : null; if (db) { const sn = await db.collection('fc_fund_adj').doc('latest').get(); S.adj = sn && sn.exists ? (JSON.parse(JSON.stringify(sn.data())).adj || {}) : {}; } } catch (e) {}\n", ""),
    ("localStorage.getItem('td-fc-adj') ||", "localStorage.getItem('td-fcs-adj') ||"),
    ("    try { localStorage.setItem('td-fc-adj', JSON.stringify(S.adj)); } catch (e) {}\n    try { const db = window.claude && window.claude.use ? await window.claude.use('db') : null; if (db) await db.collection('fc_fund_adj').doc('latest').set({ adj: S.adj, at: new Date().toISOString() }); } catch (e) {}\n",
     "    try { localStorage.setItem('td-fcs-adj', JSON.stringify(S.adj)); } catch (e) {}\n"),
    ("""`<div class="ctl fc-dpctl">${seg('r', [['', 'All'], ['most', '★ Most important'], ['strong', '▲ Strong'], ['weak', '▼ Weak']])}` +""", """`<div class="ctl fc-dpctl">` +"""),
    ("""      `<p class="sub">Ratings (★ / ▲ / ▼) are the ones you give with the buttons on each datapoint, anywhere in Tech Daily.</p>`;""", "      '';"),
    ("it is saved for you and every shortfall updates.", "it is saved in your browser only (nobody else sees it) and every shortfall updates."),
    ("history.replaceState(null, '', '#' + KEY + '/' + S.sec)", "history.replaceState(null, '', '#' + S.sec)"),
    ("""`<a href="#${KEY}/${k}" data-fcs""", """`<a href="#${k}" data-fcs"""),
    ("""    const view = install(), h = (location.hash || '').slice(1).split('/');
    if (h[0] === KEY) {
      if (h[1] && SECS.some(([k]) => k === h[1])) S.sec = h[1];""", """    const view = install(), h = (location.hash || '').slice(1).split('/'), hs = h[0] === KEY ? h[1] : h[0];
    {
      if (hs && SECS.some(([k]) => k === hs)) S.sec = hs;"""),
    ("  setTimeout(route, 900); setTimeout(route, 2500); /* deep links like #forecast/lps: re-assert after the main router's first paint */\n", ""),
    ("    try { const db = window.claude && window.claude.use ? await window.claude.use('db') : null; if (db) { const sn = await db.collection('forecast_notes').doc('howto').get(); if (sn && sn.exists) S.notes = String((sn.data() || {}).text || ''); } } catch (e) {}\n", ""),
    ("localStorage.getItem('td-fc-notes') ||", "localStorage.getItem('td-fcs-notes') ||"),
    ("    try { localStorage.setItem('td-fc-notes', S.notes || ''); } catch (e) {}\n    let ok = false; try { const db = window.claude && window.claude.use ? await window.claude.use('db') : null; if (db) { await db.collection('forecast_notes').doc('howto').set({ text: S.notes || '', at: new Date().toISOString() }); ok = true; } } catch (e) {}\n",
     "    try { localStorage.setItem('td-fcs-notes', S.notes || ''); } catch (e) {}\n    const ok = false;\n"),
    ("'Saved in this browser'", "'Saved in your browser only'"),
    (" The datapoint panel at the very bottom has the filters and rating buttons.", " The datapoint panel at the very bottom has the filters."),
    ("localStorage.getItem('td-fc-how')", "localStorage.getItem('td-fcs-how')"),
    ("localStorage.setItem('td-fc-how',", "localStorage.setItem('td-fcs-how',"),
]
# Things the shared copy must never contain after the edits (database access, Bobby's ratings).
FORBIDDEN = ["collection('forecast')", "collection('fc_fund_adj')", "collection('forecast_notes')", "'★ Most important'", "has the filters and rating buttons"]


def db_doc(path):
    for line in open(path, encoding="utf-8"):
        for j in [i for i, c in enumerate(line) if c == "{"]:
            try:
                o = json.loads(line[j:])
            except ValueError:
                continue
            if isinstance(o, dict) and "data" in o:
                return o["data"]
    return None


def main():
    src = os.path.join(os.path.abspath(sys.argv[1]), "fc")
    js = open(os.path.join(src, "forecast-tab.js"), encoding="utf-8").read()
    for old, new in EDITS:
        n = js.count(old)
        if n != 1:
            sys.exit(f"EDIT NO LONGER APPLIES ({n} matches): {old[:100]!r}")
        js = js.replace(old, new)
    for bad in FORBIDDEN:
        if bad in js:
            sys.exit(f"Shared copy still contains {bad!r}")

    fc = json.load(open(os.path.join(src, "forecast.json"), encoding="utf-8"))
    used = "fc/forecast.json"
    if len(sys.argv) > 2:
        d = db_doc(sys.argv[2])
        if d and str(d.get("updated_at", "")) > str(fc.get("updated_at", "")):
            fc, used = d, "db forecast/latest"
    dps = sorted(glob.glob(os.path.join(src, "dp", "*.json")))
    if not dps:
        sys.exit("No fc/dp/*.json files in SRC_DIR")
    for p in dps:
        json.load(open(p, encoding="utf-8"))  # must parse
    json.load(open(os.path.join(src, "fund.json"), encoding="utf-8"))

    out = os.path.join(HERE, "fc")
    os.makedirs(os.path.join(out, "dp"), exist_ok=True)
    for p in glob.glob(os.path.join(out, "dp", "*.json")):
        os.remove(p)
    for p in dps:
        shutil.copy(p, os.path.join(out, "dp", os.path.basename(p)))
    shutil.copy(os.path.join(src, "fund.json"), os.path.join(out, "fund.json"))
    json.dump(fc, open(os.path.join(out, "forecast.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    open(os.path.join(out, "forecast-tab.js"), "w", encoding="utf-8").write(js)
    stamp = {"refreshed_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
             "forecast_as_of": fc.get("as_of"), "forecast_updated_at": fc.get("updated_at"), "forecast_from": used}
    json.dump(stamp, open(os.path.join(out, "refresh.json"), "w"), indent=1)
    print(json.dumps(stamp))
    print("files:", ["fc/forecast-tab.js", "fc/forecast.json", "fc/fund.json", "fc/refresh.json"] + ["fc/dp/" + os.path.basename(p) for p in dps])


if __name__ == "__main__":
    main()

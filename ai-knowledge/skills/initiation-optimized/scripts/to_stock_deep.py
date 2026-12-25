"""Turn a filled initiation report script (the INJECT data in report_template.py) into a
Bobby Tech Daily `stock_deep` document: up to fifteen "Initiation" tabs on the company's Stocks page
(Changes in update mode, Initiation, Thesis & conviction, Our view, Business, Primer, Guidance, Inflections, Competition, Valuation,
What moves it, Bull/bear, Debate, Datapoints, Mgmt & sources).
Refuses to write while any field still holds template placeholder text (ALLOW_PLACEHOLDERS=1 to test).

Usage:
  python to_stock_deep.py --script <filled report.py> --out <doc.json> --date YYYY-MM-DD
                          [--extra '<json>'] [--prev <existing stock_deep doc.json>] [--pdf <path>]

--extra  Company card for a ticker that is not on the Stocks list yet:
         {"name","bbg","tier","sector","sub","thesis":{"stance","tenets":[]}}
         (put the overall conviction in the stance; the tenets themselves live on the Thesis & conviction tab)
--prev   The company's current stock_deep document (ArtifactData get, out_dir). Its other tabs,
         title, source and extra are kept; only tabs whose key starts with "init" are replaced.
--pdf    Path of a PDF built in the same run; mentioned in the first note when given.
"""
import argparse, html, json, os, re, runpy, sys

ap = argparse.ArgumentParser()
ap.add_argument("--script", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--date", required=True)
ap.add_argument("--extra")
ap.add_argument("--prev")
ap.add_argument("--pdf")
a = ap.parse_args()

g = runpy.run_path(a.script, run_name="not_main")   # loads the INJECT data without building the PDF
G = lambda k, d=None: g.get(k, d)

if "find_placeholders" in g:
    left = g["find_placeholders"](g)
    if left and not os.environ.get("ALLOW_PLACEHOLDERS"):
        sys.exit(f"Placeholder text still in: {', '.join(left)}. Fill them (or set them empty) before publishing.")

ALLOWED = re.compile(r"</?(b|i)>|<br\s*/?>", re.I)

def clean(x):
    """Tab HTML: bold, italics and line breaks only; everything else escaped."""
    if x is None:
        return ""
    t = str(getattr(x, "text", x))
    keep = []
    def stash(m):
        tag = m.group(0).lower()
        keep.append("<br>" if tag.startswith("<br") else tag)
        return f"\x00{len(keep)-1}\x00"
    t = ALLOWED.sub(stash, t)
    t = re.sub(r"<[^>]+>", "", t)
    t = html.escape(html.unescape(t), quote=False)
    return re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], t).strip()

def h(t): return {"k": "h", "h": clean(t)}
def p(t): return {"k": "p", "h": clean(t)}
def note(t): return {"k": "note", "h": clean(t)}
def ul(items): return {"k": "ul", "items": [{"d": 0, "h": clean(i)} for i in items if clean(i)]}
def table(rows, cols=None):
    rows = [[clean(c) for c in r] for r in rows]
    if cols is None:
        cols, rows = rows[0], rows[1:]
    return {"k": "table", "cols": [clean(c) for c in cols], "rows": rows}
def toggle(title, blocks): return {"k": "toggle", "title": clean(title), "b": blocks}
def paras(x): return [p(s) for s in (x if isinstance(x, (list, tuple)) else [x]) if s]
def sec(title, body):
    body = [b for b in body if not (b.get("k") == "ul" and not b.get("items"))]   # drop empty bullet lists
    return ([h(title)] + body) if body else []

T = G("TICKER")
head = f"<b>Initiation ({a.date}): {G('RATING')}.</b> {G('PRICE')} · market cap {G('MARKET_CAP')}."
if a.pdf:
    head += f" PDF: {a.pdf}"

summary = [note(head)]
summary += sec("Thesis", paras(G("THESIS_PARAGRAPHS", [])))
summary += sec("Company overview", paras(G("EXEC_OVERVIEW")))
summary += sec("What is changing", [ul(G("EXEC_CHANGES", []))])
summary += sec("Debate", [ul([f"<b>Bull:</b> {clean(G('EXEC_BULL'))}", f"<b>Bear:</b> {clean(G('EXEC_BEAR'))}",
                              f"<b>What resolves it:</b> {clean(G('EXEC_DEBATE'))}"])])
if G("KEY_VARS_DATA"):
    summary += sec("Key variables", [table(G("KEY_VARS_DATA"))])
if G("FIN_DATA"):
    summary += sec("Financial summary", [table(G("FIN_DATA"), cols=["Metric"] + list(G("FIN_YEARS", [])))])

biz = sec("What the products are", paras(G("PRODUCTS_PRIMER")) + ([table(G("PRODUCTS_DATA"))] if G("PRODUCTS_DATA") else []))
biz += sec("Value proposition", paras(G("BIZ_VALUE_PROP")))
biz += sec("Customers and suppliers", paras(G("BIZ_CUSTOMER")))
biz += sec("Supply chain position", paras(G("BIZ_SUPPLY_CHAIN")))
if G("SEG_COMMENTARY_DATA"): biz += sec("Segments: commentary", [table(G("SEG_COMMENTARY_DATA"))])
if G("SEG_TAM_DATA"): biz += sec("Segments: TAM and share", [table(G("SEG_TAM_DATA"))])
biz += sec("What matters", [ul(G("BIZ_WHAT_MATTERS", []))])
biz += sec("Cost structure and capital intensity", [ul(G("BIZ_COST_STRUCTURE", []))])
biz += sec("Capital allocation", paras(G("BIZ_CAPEX")))

guide = []
if G("GUIDANCE_DATA"):
    guide = sec("Guidance and surprise history", [
        note("Forward guide vs Street is the column that best predicts the direction of estimate revisions."),
        table(G("GUIDANCE_DATA"))])

infl = sec("End market and demand", [ul(G("INFLECTION_END_MARKET", []))])
if G("MGMT_SENTIMENT_DATA"): infl += sec("Management sentiment", [table(G("MGMT_SENTIMENT_DATA"))])
infl += sec("Supply chain, customers and suppliers", [ul(G("INFLECTION_SUPPLY_CHAIN", []))])

comp = []
for ms in G("MARKET_SHARE_DATA", []) or []:
    meta = " · ".join(x for x in [f"<b>Size:</b> {clean(ms.get('size'))}" if ms.get("size") else "",
                                   f"<b>Basis:</b> {clean(ms.get('basis'))}" if ms.get("basis") else "",
                                   f"<b>Source:</b> {clean(ms.get('source'))}" if ms.get("source") else ""] if x)
    comp += [h(f"Market share: {clean(ms.get('market', ''))}")] + ([p(meta)] if meta else []) + \
            [table(ms.get("rows", []), cols=["Company", "Share now", "~3 yrs ago", "Trend", "Why"])]
comp += sec("Share shifts", [ul(G("MARKET_SHARE_NOTES", []) or [])])
comp += sec("Peers", paras(G("PEER_PROSE", [])))
if G("COMP_TABLE_DATA"): comp += sec("Peer financials and valuation", [table(G("COMP_TABLE_DATA"))])
if G("COMP_RISK_DATA"): comp += sec("Competitive risk by segment", [table(G("COMP_RISK_DATA"))])
LAB = {"tam": "TAM", "penetration": "Penetration and growth", "trends": "Secular trends", "value_chain": "Value chain",
       "pricing": "Pricing power", "barriers": "Barriers to entry", "risks": "Industry risks"}
for em in G("END_MARKETS", []):
    inner = []
    for k, v in em.items():
        if k == "name":
            continue
        lab = LAB.get(k, k.replace("_", " ").capitalize())
        inner += [p(f"<b>{lab}</b>"), ul(v)] if isinstance(v, (list, tuple)) else [p(f"<b>{lab}:</b> {clean(v)}")]
    comp.append(toggle(f"End market: {clean(em.get('name', ''))}", inner))

val = sec("Valuation", paras(G("VALUATION_NARRATIVE")))
if G("MULT_DATA"): val += sec("Multiples vs history", [table(G("MULT_DATA"))])
if G("BROKER_PT_DATA"): val += sec("Broker price targets", [table(G("BROKER_PT_DATA"))])
val += sec("Holders and technical setup", [ul(G("HOLDER_BULLETS", []))])
val += sec("Catalysts", [ul(G("CATALYST_BULLETS", []))])

hist = sec("The debate today", paras(G("DEBATE_NOW")))
if G("DEBATE_TIMELINE"): hist += sec("How the debate moved (last 9 months)", [table(G("DEBATE_TIMELINE"))])
hist += sec("What shifted", [ul(G("DEBATE_SHIFTS", []) or [])])
hist += sec("Tech specialist and desk views", [ul(G("TECH_SPECIALIST_NOTES", []) or [])])

# primer, our view, our numbers vs consensus, what moves the stock, update-mode delta
def tbl(name):
    v = G(name)
    return [table([list(r) for r in v])] if v and len(v) > 1 else []
primer = sec("The industry in brief", paras(G("PRIMER_OVERVIEW", [])))
primer += sec("Value chain", tbl("PRIMER_VALUE_CHAIN"))
primer += sec("How the money is made", [ul(G("PRIMER_ECONOMICS", []) or [])])
primer += sec("Cycles: how they ran and where we are", [ul(G("PRIMER_CYCLE", []) or [])])
primer += sec("Drivers to model", tbl("PRIMER_DRIVERS"))
primer += sec("Glossary", tbl("PRIMER_GLOSSARY"))
primer += sec("Best primers to read", tbl("PRIMER_READING"))

ours = sec("Our view today", paras(G("OUR_VIEW_NOW")))
ours += sec("Our numbers vs consensus", ([note(G("VS_STREET_SOURCE"))] if G("VS_STREET_SOURCE") else []) + tbl("VS_STREET_DATA")
            + [ul(G("VS_STREET_NOTES", []) or [])])
ours += sec("Every call we made, and how it played out", tbl("OUR_VIEW_HISTORY"))
if G("OUR_WORK") and len(G("OUR_WORK")) > 1:
    ours.append(toggle(f"Everything SRS has on the name ({len(G('OUR_WORK')) - 1})", tbl("OUR_WORK")))

moves = sec("What has moved the stock", [ul(G("MOVES_SUMMARY", []) or [])])
moves += sec("Price and estimate signals that worked", tbl("MOVES_SIGNALS"))
moves += sec("Fundamental leading indicators", tbl("MOVES_LEADING"))
moves += sec("Trends: past tops and bottoms", [ul(G("MOVES_TRENDS", []) or [])])

# thesis and conviction (tenets, per-tenet conviction, investment reads)
thesis = sec("Summary pitch", [ul(G("THESIS_PITCH", []) or [])])
if G("THESIS_OVERALL"): thesis += [note(f"<b>Overall conviction:</b> {clean(G('THESIS_OVERALL'))}")]
thesis += sec("Conviction by tenet", tbl("THESIS_CONVICTION"))
for t in G("THESIS_TENETS", []) or []:
    inner = [ul(t.get("bullets", []) or [])]
    for st in t.get("subtenets", []) or []:
        inner.append(toggle(st.get("title", ""), [ul(st.get("bullets", []) or [])]))
    if t.get("read"): inner.append(p(f"<b>Investment read:</b> {clean(t['read'])}"))
    conv = t.get("conviction")
    title = clean(t.get("title", "")) + (f" - Conviction {conv}/10" if conv not in (None, "") else "")
    thesis.append(toggle(title, [b for b in inner if not (b.get("k") == "ul" and not b.get("items"))]))
thesis += sec("What would change our mind", [ul(G("THESIS_CHANGE_MIND", []) or [])])

delta = []
if G("DELTA_SINCE"):
    delta = [note(f"<b>Update since the deep dive of {clean(G('DELTA_SINCE'))}.</b>")]
    delta += sec("What changed", [ul(G("DELTA_SUMMARY", []) or [])])
    delta += sec("Before and now", tbl("DELTA_DATA"))

dps = []
if G("DATAPOINTS") and len(G("DATAPOINTS")) > 1: dps += sec("Datapoints (newest first)", [table(G("DATAPOINTS"))])
if G("EXPERT_CALLS") and len(G("EXPERT_CALLS")) > 1:
    dps += sec(f"Expert calls ({len(G('EXPERT_CALLS')) - 1})", [table(G("EXPERT_CALLS"))])
if G("INDEPENDENT_RESEARCH") and len(G("INDEPENDENT_RESEARCH")) > 1:
    dps += sec("Independent research (SemiAnalysis, Substack, Citrini and others)", [table(G("INDEPENDENT_RESEARCH"))])

bb = sec("Bull case", [ul(G("BULL_POINTS", []))]) + sec("Bear case", [ul(G("BEAR_POINTS", []))])
bb += sec("What resolves the debate", paras(G("BULL_BEAR_SYNTHESIS")))
if G("KEY_QUESTIONS"):
    bb += sec("Key questions to monitor", [table([list(q) for q in G("KEY_QUESTIONS")],
                                                 cols=["Question", "Why it matters", "How to check"])])
if G("RISK_DATA"): bb += sec("Risk factors", [table(G("RISK_DATA"))])

mg = sec("Management changes (last 12 months)", [ul(G("MGMT_CHANGES_BULLETS", []))])
if G("MGMT_DATA"): mg += sec("Management", [table(G("MGMT_DATA"))])
if G("READING_TRACKER"):
    mg.append(toggle("Research sources and reading tracker",
                     [table([list(r) for r in G("READING_TRACKER")], cols=["Category", "Source", "Status"])]))

new_tabs = [t for t in [
    {"key": "init-delta", "label": "Init · Changes", "blocks": delta, "dp_rx": "."},
    {"key": "init", "label": "Initiation", "blocks": summary, "dp_rx": "."},
    {"key": "init-thesis", "label": "Init · Thesis & conviction", "blocks": thesis, "dp_rx": "."},
    {"key": "init-ours", "label": "Init · Our view", "blocks": ours, "dp_rx": "."},
    {"key": "init-biz", "label": "Init · Business", "blocks": biz, "dp_rx": "."},
    {"key": "init-primer", "label": "Init · Primer", "blocks": primer, "dp_rx": "."},
    {"key": "init-fin", "label": "Init · Guidance", "blocks": guide, "dp_rx": "(guid|beat|miss|consensus|street|revenue|EPS)"},
    {"key": "init-infl", "label": "Init · Inflections", "blocks": infl, "dp_rx": "."},
    {"key": "init-comp", "label": "Init · Competition & share", "blocks": comp, "dp_rx": "(compet|share|peer|pric)"},
    {"key": "init-val", "label": "Init · Valuation", "blocks": val, "dp_rx": "(valuation|multiple|P/E|target|buyback|insider|13F)"},
    {"key": "init-moves", "label": "Init · What moves it", "blocks": moves, "dp_rx": "(signal|trend|RSI|revision|momentum|crowd)"},
    {"key": "init-debate", "label": "Init · Bull/bear & risks", "blocks": bb, "dp_rx": "."},
    {"key": "init-hist", "label": "Init · Debate (9 mo)", "blocks": hist, "dp_rx": "."},
    {"key": "init-dp", "label": "Init · Datapoints & experts", "blocks": dps, "dp_rx": "."},
    {"key": "init-mgmt", "label": "Init · Mgmt & sources", "blocks": mg, "dp_rx": "(CEO|CFO|management|appoint|resign)"},
] if t["blocks"]]

if a.prev:
    prev = json.load(open(a.prev))
    prev = {k: v for k, v in prev.items() if k not in ("version", "id", "_id", "__name__")}
    old_tabs = prev.get("tabs", [])
    pos = next((i for i, t in enumerate(old_tabs) if str(t.get("key", "")).startswith("init")), len(old_tabs))
    kept = [t for t in old_tabs if not str(t.get("key", "")).startswith("init")]
    pos -= sum(1 for t in old_tabs[:pos] if str(t.get("key", "")).startswith("init"))
    doc = dict(prev, tabs=kept[:pos] + new_tabs + kept[pos:])   # init tabs stay where they were
    if a.extra and "extra" not in prev:
        doc["extra"] = json.loads(a.extra)
else:
    doc = {"ticker": T, "title": f"{T} initiation", "as_of": a.date, "source": {"kind": "initiation", "url": ""},
           "tabs": new_tabs}
    if a.extra:
        doc["extra"] = json.loads(a.extra)

json.dump(doc, open(a.out, "w"), ensure_ascii=False, indent=1)
print(a.out, f"{len(json.dumps(doc))} bytes", [(t["key"], len(t["blocks"])) for t in doc["tabs"]])

"""v2 data build for the AI overview prototype.
Inputs: db/ai/*.json (Tech Daily page db, collection `ai`), dp30.json (30 days of AI-classified
Supabase research_evidence). Outputs site/data.json (overview + dashboards) and site/dp.json (explorer).
Text marked AUTHORED is the synthesis a morning routine would write; everything else is copied or computed."""
import json, os, re, math, collections
H = os.path.dirname(os.path.abspath(__file__))
def J(n): return json.load(open(os.path.join(H, 'data/pagedb/ai', n + '.json')))
import datetime as _dt
NOW = os.environ.get('ASOF') or '2026-12-01T12:00'          # run time, UTC, 'YYYY-MM-DDTHH:MM'
_n = _dt.datetime.fromisoformat(NOW)
SINCE = os.environ.get('SINCE') or (_n - _dt.timedelta(hours=26)).isoformat()[:16]   # the "last 24 hours" window (covers the prior morning sweep)
D7 = (_n - _dt.timedelta(days=7)).isoformat()[:16]; D30 = (_n - _dt.timedelta(days=30)).isoformat()[:16]
AU = os.path.join(H, 'out/authored.json')
AUD = json.load(open(AU)) if os.path.exists(AU) else {}

# ---------------- datapoints: sub-group + impact score ----------------
dp = json.load(open(os.path.join(H, 'data/dp30.json')))
SUB = [('Memory & storage', r'\b(HBM|DRAM|NAND|HDD|SSD|nearline|Micron|Hynix|Kioxia|SanDisk)\b|^(MU|WDC|STX|SNDK|000660|005930|285A)'),
       ('Accelerators & servers', r'\b(GPU|TPU|ASIC|XPU|Rubin|Blackwell|GB300|GB200|NVL\d+|Trainium|MI\d{3}|server)s?\b'),
       ('Foundry & packaging', r'\b(TSMC|N2|N3|A16|A14|CoWoS|substrate|ABF|foundry|wafer|packag\w*)\b|^(TSM|2330|4062)'),
       ('Optics & networking', r'\b(optic\w*|transceiver|laser|InP|CPO|photonic\w*|switch\w*|SerDes|Ethernet|DCI)\b|^(LITE|COHR|AAOI|CIEN|ANET|300308)'),
       ('Semicap', r'\b(WFE|etch|deposition|lithograph\w*|SPE|EUV|tool\w*)\b|^(AMAT|LRCX|KLAC|ASML|8035|INDUSTRY_SEMICAP)'),
       ('Components & power', r'\b(MLCC|PCB|capacitor|thermal|cooling|power supply|transformer|turbine)\b')]
TIER = {'company': 3, 'sell_side': 2.2, 'independent_research': 2.2, 'news': 1.6, 'substack': 1.1, 'twitter': .7, 'email': 1.5}
CONF = {'high': 1, 'medium': .6, 'low': .2}
CORE = set('NVDA TSM MU AVGO AMD GOOGL MSFT AMZN META ORCL ANTH OPENAI CRWV NBIS 000660 005930 SPCX'.split())

def size(ev):
    s = 0
    for v, u in re.findall(r'(\d+(?:\.\d+)?)\s?(GW|MW)\b', ev):
        gw = float(v) / (1000 if u == 'MW' else 1); s = max(s, math.log10(1 + gw * 4))
    for v, u in re.findall(r'\$\s?(\d+(?:\.\d+)?)\s?(T|tn|trn|B|bn|billion)\b', ev):
        bn = float(v) * (1000 if u in ('T', 'tn', 'trn') else 1); s = max(s, math.log10(1 + bn) * .9)
    for v in re.findall(r'(\d+(?:\.\d+)?)\s?%', ev):
        s = max(s, min(float(v), 200) / 100)
    return min(s, 2.5)

def score(r):
    imp = r['imp']; d = 1 if imp in ('positive', 'negative') else .6
    return round((TIER.get(r['st'], 1.2) + CONF.get(r['conf'], .5) + size(r['ev']) + (.5 if r['tk'] in CORE else 0)) * d, 2)

def subgroup(r):
    for name, rx in SUB:
        if re.search(rx, r['ev']) or re.search(rx, r['tk'] or ''): return name
    return 'Other'

def src(r):
    return re.split(r", (?:20\d\d|')", (r['ps'] or '').strip())[0][:90]

# hand overrides for the 24h set where the keyword rules misfile (same mapping as v1)
OVR = {70387: 'demand', 70371: 'demand', 70383: 'build', 70381: 'build', 70327: 'build', 70397: 'build', 70357: 'build',
       70368: 'build', 70341: 'build', 70339: 'build', 70336: 'build', 70369: 'finance', 70318: 'finance', 70380: 'pricing',
       70382: 'pricing', 70320: 'pricing', 70399: 'policy', 70317: 'policy', 70379: 'policy', 70378: 'policy'}
OVR = {int(k): v for k, v in AUD['area_override'].items()} if 'area_override' in AUD else OVR
rows = []
for r in dp:
    a = OVR.get(r['id'], r['a'])
    if a == 'demand' and r['id'] not in OVR and not re.search(r'token|OpenRouter|API pric|inference demand|\b(Anthropic|OpenAI|Gemini|ChatGPT|Claude|Bedrock|Copilot)\b', r['ev']):
        a = 'supply' if r['tk'] and re.search(r'AI|GPU|data.?cent|accelerat', r['ev']) else None
    if a is None: continue
    ev = r['ev'].strip().replace('**', '')
    if len(ev) >= 519: ev = ev.rsplit(' ', 1)[0] + '…'
    imp = {'positive': 'pos', 'negative': 'neg'}.get(r['imp'], 'mix')
    rows.append([r['id'], r['t'], r['tk'] or '', a, subgroup(r) if a == 'supply' else '', imp, score(r), ev, src(r),
                 (r['ss'] or '')[:110], r['st'], r['conf'], r.get('ed') or ''])
rows.sort(key=lambda x: x[1], reverse=True)
json.dump(dict(cols='id t tk a g imp sc ev src src2 st conf ed'.split(), rows=rows), open(os.path.join(H, 'out/dp.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
BY = {r[0]: r for r in rows}

def bal(area, days):
    """impact-weighted balance in [-1,1] and counts over the window"""
    lo = {1: SINCE, 7: D7, 30: D30}[days]
    xs = [r for r in rows if r[3] == area and r[1] >= lo]
    p = sum(r[6] for r in xs if r[5] == 'pos'); n = sum(r[6] for r in xs if r[5] == 'neg')
    return dict(b=round((p - n) / (p + n), 2) if p + n else 0, n=len(xs), pos=sum(1 for r in xs if r[5] == 'pos'), neg=sum(1 for r in xs if r[5] == 'neg'))

# ---------------- view docs ----------------
trk, cap, tok, gpu, out, aps = J('dc_tracker'), J('dc_capacity'), J('token_demand'), J('gpu_market'), J('dc_outlook'), J('apps_signals')
views = {k: dict(name=n, asof=a) for k, n, a in [
    ('capacity', 'DC capacity', cap['as_of']), ('apps', 'SRS apps signals', aps['asof']), ('tracker', 'Data center tracker', trk['as_of']),
    ('tokens', 'Token demand', tok['as_of']), ('gpu', 'GPU market', gpu['as_of']), ('outlook', 'Build outlook', out['as_of']),
    ('cheat', 'Cheat sheet', J('cheat_sheet')['as_of']), ('banks', 'Bank forecasts', J('bank_forecasts')['asof'])]}

# ---------------- DEMAND dashboard ----------------
o = aps['or']; ti = aps['tok']
w_or = o['w']; tot = o['tot']; shares = {s['n']: s['v'] for s in o['s']}
ten = shares.get('Tencent')
ex_t = [round(t * (1 - (ten[i] or 0) / 100), 1) for i, t in enumerate(tot)] if ten else None
demand = dict(
  read=[  # AUTHORED synthesis, each with its sources
    ['Token volume is growing roughly 4–10x a year. Company disclosures run from ~4x (Google first-party, Microsoft first-party) to ~17x (Bedrock Fortune 500); China is 6–7x.', 'Alphabet 3Q26 call; MSFT IR (GS group); Amazon 3Q26 call; Mizuho checks'],
    ['Google’s growth rate is slowing but the absolute adds are rising: +60% q/q in 1Q to +40% in 3Q, yet +16B tokens a minute added in 3Q vs +6B in 1Q.', 'Alphabet 1Q26 and 3Q26 calls'],
    ['OpenRouter’s jump to 300T tokens in the week of Nov 16 (+51% w/w) is almost all Tencent’s free model (share 10% → 39%). Excluding Tencent, volume grew ~3.5% w/w.', 'Yipit view of OpenRouter, wk of Nov 16'],
    ['Price per token keeps falling (broad index −34% over 4 weeks) except where demand is ahead of supply: Google doubles Gemini Argon and Carbon prices from today.', 'Silicon Data token index; Google AI Studio pricing page'],
    ['OpenAI gives no token figure. The nearest signals are usage limits being hit 40% faster on GPT-6.2 Astra and run-rate revenue +20% m/m in July.', 'OpenAI staff on X (Nov 26); CFO Sarah Friar at GS (Sep 8)']],
  table=[  # AUTHORED from token_demand view + Supabase; latest statement per company on token growth
    dict(co='Google (first-party API)', stmt='~32B tokens a minute, +40% q/q, >4x y/y (7B → 10B → 16B → 32B over four quarters)', g='~4.6x y/y', d='2026-10-28', src='Alphabet 3Q26 earnings call', st='company'),
    dict(co='Google (all surfaces)', stmt='>3,000 trillion tokens a month', g='~7x y/y', d='2026-09-09', src='Broker estimate (SB 51105)', st='broker'),
    dict(co='Google (Antigravity coding agent)', stmt='Tokens a day +82% in six weeks since the Argon launch', g='~10%/week', d='2026-11-24', src='Sundar Pichai on X', st='company'),
    dict(co='Microsoft (first-party)', stmt='First-party token throughput up 4x; pricing a gradual tailwind, no hockey stick', g='4x (period not given)', d='2026-11-24', src='Microsoft IR (J. Neilson) at GS group', st='company'),
    dict(co='Amazon Bedrock', stmt='Fortune 500 token volume nearly 17x y/y; spend nearly 7x', g='~17x y/y', d='2026-10-29', src='Amazon 3Q26 earnings call', st='company'),
    dict(co='Anthropic', stmt='Messages API requests ~1,800x from early 2024 to fall 2026; added ~$10bn of ARR in October', g='n/a (requests, not tokens)', d='2026-11-25', src='Anthropic engineering blog; IPO roadshow', st='company'),
    dict(co='OpenAI', stmt='No token figure. GPT-6.2 plan limits hit 40% faster on Astra and 25% on Sol vs the prior week', g='not disclosed', d='2026-11-26', src='OpenAI staff (T. Sottiaux) on X', st='company'),
    dict(co='OpenRouter (all labs)', stmt='300T tokens in the week of Nov 16, +83% vs four weeks earlier; ex-Tencent ~+3.5% w/w', g='+83% in 4 weeks', d='2026-11-16', src='Yipit view of OpenRouter', st='dataset'),
    dict(co='China', stmt='China AI token consumption 6–7x y/y in 1Q26; Zhipu MaaS >40x since early 2026; Baidu Qianfan >9x y/y', g='6–7x y/y', d='2026-05-03', src='Mizuho checks; Zhipu 1H26 call; Baidu 2Q26 call', st='broker'),
    dict(co='Enterprise mix (Databricks)', stmt='Open-weight models 30.9% of enterprise tokens (week of Nov 2) vs 7.3% in July', g='share shift', d='2026-11-16', src='Databricks AI Index', st='company'),
    dict(co='Forecasts', stmt='NVIDIA: ~10x a year; Dell: 87x through 2030 to ~3,600 quadrillion; Jefferies/KB: US big four 7x in 12 months', g='~10x/yr', d='2026-11-24', src='NVIDIA (SB 36401); Dell 3Q FY27 call; Jefferies/KB', st='forecast')],
  or_=dict(w=w_or, tot=tot, ex_tencent=ex_t, spend=o['spend'][:6], latest_share=[[s['n'], s['v'][-1]] for s in o['s']], note=o['note'], asof=o['asof']),
  tok=dict(w=ti['w'], s=[dict(n=s['n'], v=s['v']) for s in ti['s']], asof=ti['asof'], note=ti['note']),
  arr={k: [[x['d'], x['hi'], x['src'], x['st']] for x in sorted(v, key=lambda x: x['d'])] for k, v in aps['arr']['labs'].items()},
)

# ---------------- PRICING dashboard ----------------
srcs = {x['k']: x['src'] for x in aps['gpu']['latest']}
pricing = dict(
  charts={g: dict(w=c['w'], s=[dict(k=s['k'], n=s['n'], v=s['v'], src=srcs.get(s['k'], '')) for s in c['s']]) for g, c in aps['gpu']['charts'].items()},
  latest=[[x['n'], x['gpu'], x['v'], x.get('c4'), x.get('c12'), x['d'], x['src']] for x in aps['gpu']['latest']],
  note=aps['gpu']['note'], asof=aps['gpu']['asof'],
  terms=[[r['date'], r['gpu'], r['term'], r['price'], r['chg'], r['signal'], r['src']] for r in gpu['prices']],
  events=[[e['date'], e['gpu'], e['event'], e.get('qty', ''), e.get('price', ''), e['signal'], e['note'], e['src']] for e in sorted(gpu['events'], key=lambda e: e['date'], reverse=True)],
  view=gpu['view'])

# ---------------- BUILD dashboard: GW ledger ----------------
DIR = {'approved': 1, 'cleared': 1, 'energized': 1, 'contracted': 1, 'proceeding': 1,
       'delayed': -1, 'relocated': -1, 'paused': -1, 'at_risk': -1, 'cancelled': -2, 'denied': -2, 'shut': -2}
led = []
for p in trk['projects']:
    led.append(dict(d=p['date'], n=p['project'], st=p['state'], mw=float(p['mw']) if p['mw'] not in (None, 'None') else None,
                    s=p['status'], dir=DIR.get(p['status'], int(p['dir']) if p['dir'] not in (None, 'None') else 0), y=p['year'],
                    ev=p['event'], src=p['src'], us='non-US' not in p['state']))
# last 24h, from Supabase (tagged by hand: these are site-level events with a size)
_LED24 = [dict(d='2026-11-30', n='Anthropic Western Downs Digital Park (Queensland)', st='AU (non-US)', mw=1440, s='paused', dir=-1, y='2028+',
             ev='State froze the planning decision for 60 business days to assess grid, water and community impacts', src='Reuters via SCMP (SB #70383)', us=False),
        dict(d='2026-11-30', n='Nebius Israel (with Crusoe, Highrise AI, SDS AI)', st='IL (non-US)', mw=200, s='contracted', dir=1, y='2027+',
             ev='>200 MW contracted; includes the 134 MW Mega Aor lease already filed', src='NVIDIA newsroom PR (SB #70381)', us=False),
        dict(d='2026-11-29', n='xAI/SpaceX Colossus 2 (Memphis)', st='TN', mw=1000, s='energized', dir=1, y='2026',
             ev='Connected to TVA at 500 kV; ~1 GW is the company’s figure, TVA gave no MW', src='Musk on X; TVA on X (SB #70327)', us=True)]
led += AUD.get('ledger_add', _LED24 if not AUD else [])
for r in cap['rows']:   # DC capacity sites that changed in the last 30 days with a size and a decisive status
    DUP = ('Effingham', 'Cannoli', 'Pine Island', 'Botetourt', 'Prince William', 'Eco TIP')   # already in the tracker or handled below
    if (r[10] or '') >= D30[:10] and r[6] and r[8] in ('approved', 'delayed', 'shut') and not any(k in r[1] for k in DUP):
        led.append(dict(d=r[10], n=r[1], st=r[4], mw=float(r[6]), s=r[8], dir=DIR[r[8]], y='', ev=r[9] or '',
                        src='; '.join(s[0] for s in (r[13] or [])[:2]) or 'DC capacity view', us=True))
eco = [r for r in cap['rows'] if r[0] and 'eco' in r[0].lower() and r[4] == 'NC']
if eco:
    r = eco[0]; led.append(dict(d=r[10], n=r[1], st=r[4], mw=float(r[6]), s='proceeding', dir=1, y='', ev=r[9],
                                src='; '.join(s[0] for s in (r[13] or [])[:2]) or 'DC capacity view', us=True))
led.sort(key=lambda x: x['d'], reverse=True)

ST = ['progressing', 'approved', 'pending', 'delayed', 'shut']
sd = collections.defaultdict(lambda: dict.fromkeys(ST, 0.0))
for r in cap['rows']:
    if r[6]: sd[r[4]][r[8]] += r[6] / 1000
states = sorted(([k] + [round(v[s], 2) for s in ST] for k, v in sd.items()), key=lambda x: -sum(x[1:]))[:12]

build = dict(
  ledger=led,
  redline=[dict(y='2027', base=26, hit=1.4, risk=0, src='DC tracker view (Nov 26)'), dict(y='2028', base=31, hit=2.8, risk=2.9, src='DC tracker view (Nov 26)')],
  thresholds=dict(amber=.05, red=.10),
  bridge=dict(rows=out['bridge']['rows'], refs=[['Jefferies (Nov 5)', 26.7], ['Goldman (Nov)', 24], ['Morgan Stanley (since Nov 8)', 19.9]],
              title=out['bridge']['title'], src='Build outlook view (Nov 22): SemiAnalysis pre-vote model, SRS estimates; sell-side from Jefferies, Goldman, Morgan Stanley (SB 68026)'),
  forecast=out['forecast'],
  states=dict(cols=ST, rows=states, src='DC capacity view (Dec 1): 160 US sites; sized sites only, IT and gross MW mixed where that is all a site reports'),
  power=[  # AUTHORED condensation of the 24h power/equipment datapoints
    ['Cummins: data-center capacity committed through 2H28, approaching 2029; no meaningful cancellations or delays post-midterm.', 'Cummins mgmt via Bernstein survey (SB #70339)', 'pos'],
    ['Forgent: no material change in aggregate demand post-midterm; projects relocating, not cancelled.', 'Forgent mgmt via Bernstein survey (SB #70336)', 'pos'],
    ['GE Vernova: 2030 gas slots fully contracted by YE26; data centers only ~20% of backlog; construction labor the rising timing risk.', 'GE Vernova IR, BofA meetings (SB #70368)', 'pos'],
    ['Heavy-duty gas turbine lead times 2.0 years in 3Q26 vs 1.6 in 2025; 38% of 3Q orders ship in 2028.', 'McCoy order data via CLSA (SB #70341)', 'pos'],
    ['PJM kept 22.3 GW of large-load adjustments in the 2029/30 auction; the market monitor sees it clearing at the cap. Auction Dec 9–15.', 'PJM Board via Power Stack (SB #70357)', 'pos'],
    ['SpaceX permit filing shows ~4.3 GW of Bloom fuel cells for Starbase, ~2x Bloom’s year-end capacity (no order announced).', 'Permit filing via J.P. Morgan (SB #70397)', 'pos']],
  cap_lede=cap['lede'], view=trk['view'],
  policy=[list(x[:5]) for x in sorted(trk['policy'], key=lambda x: x[0], reverse=True)])

# ---------------- SUPPLY: sub-area summaries (AUTHORED, sources inline) ----------------
supply = [
  dict(g='Memory & storage', imp='pos', t='Tightest link in the chain: Samsung gets ~150% higher HBM prices for 2027; Micron Japan says customers get ~50% of the DRAM they want in 2026 and 2027 is sold out; China nearline HDD demand still well above supply.', src='KB Securities via Jefferies (SB #70396); Micron Japan president via MoneyDJ (SB #70322); Edgewater checks (SB #70351)'),
  dict(g='Accelerators & servers', imp='mix', t='Nomura cuts 2026 Rubin shipments 19% to 1.63M on HBM4, thermal and PCB issues, but lifts 2027 NVL72 racks 14% to 75k. BofA puts MediaTek at 55–65% of Google TPUv8 units vs Broadcom 35–45%. Amazon is discounting to win Trainium customers beyond the labs.', src='Nomura via TechNews (SB #70323); BofA supply-chain checks (SB #70333, #70328); Bloomberg (SB #70375)'),
  dict(g='Foundry & packaging', imp='pos', t='Foundry utilization near 100%: TSMC March-quarter production +1% q/q vs −4% seasonal norm. Ibiden approved ~¥171.5bn for a new GPU substrate building, operating from FY2030.', src='BlueFin supplier polling (SB #70377); Ibiden IR notice (SB #70325)'),
  dict(g='Optics & networking', imp='mix', t='Nomura cut 1.6T transceiver forecasts to 60.5M (FY27) and 104.5M (FY28) from 71.5M/126M. Chinese laser supply grows (Yuanjie, 4th expansion this year); UMC fits out a Singapore silicon-photonics cleanroom.', src='Nomura (SB #70316); Yuanjie announcement (SB #70386); UMC disclosure (SB #70385)'),
  dict(g='Semicap', imp='pos', t='Japan SPE exports +62% y/y in October; Mizuho sees 2027 WFE up >30%. The offset: SemiAnalysis says Chinese toolmakers outsell AMAT, Lam and TEL combined in China in 2027, with Naura and AMEC passing Lam in China etch in 2028.', src='Japan MoF trade data (SB #70315); Mizuho (SB #70330); SemiAnalysis (SB #70360)'),
  dict(g='Components & power', imp='pos', t='MLCC shortage spreading to CPU power and optical-grade parts through 1H27; Japanese and Korean suppliers add almost no 2027 capacity and are raising prices, some to ODMs for the first time. Murata sees data-center MLCC revenue +135–140% this fiscal year.', src='TrendForce (SB #70324); Murata IR Day (SB #70321)')]
for s in supply:
    xs = [r for r in rows if r[3] == 'supply' and r[4] == s['g'] and r[1] >= D7]
    p = sum(r[6] for r in xs if r[5] == 'pos'); n = sum(r[6] for r in xs if r[5] == 'neg')
    s.update(n7=len(xs), b7=round((p - n) / (p + n), 2) if p + n else 0)

# ---------------- areas (scorecard + area summaries; AUTHORED with sources) ----------------
A = [
 dict(id='demand', name='Demand & lab revenue', status='supports', metric='~4–10x', metric_l='token volume growth a year across company disclosures',
      line='Volumes compounding; Google doubles Argon and Carbon API prices today. Anthropic delayed its next pretraining run by at least six weeks.',
      src='Alphabet, Amazon, Microsoft calls; Google pricing page; CNBC', spark=dict(lbl='OpenRouter tokens a week', v=tot[-12:]), views=['tokens', 'apps'],
      watch='Argon/Carbon usage after the price increase; Google’s q/q token growth (+60% → +40%).'),
 dict(id='pricing', name='Compute pricing', status='weakens', metric='$3.20', metric_l='Ornn H100 per GPU-hour, +6% over 4 weeks',
      line='Spot indices are firm, but multi-year rates on top GPUs reportedly fell 30–40% in weeks and server inventories are building.',
      src='Ornn index; The Information (SB #70380, #70382)', spark=dict(lbl='Ornn H100, weekly', v=[x for x in aps['gpu']['charts']['H100']['s'][0]['v'][-26:]]), views=['gpu', 'apps'],
      watch='More Hopper non-renewals; the gap between spot and 1–3 year contract prices.'),
 dict(id='supply', name='Chips & supply chain', status='supports', metric='~150%', metric_l='Samsung’s 2027 HBM price increase',
      line='Memory is the tightest link; Nomura trims 2026 Rubin units but lifts 2027 racks.',
      src='KB Securities; Micron Japan; Nomura', spark=None, views=[],
      watch='HBM4 yields behind the Rubin cut; whether memory and MLCC price increases stick in 1Q27 contracts.'),
 dict(id='build', name='Data centers: GW, sites & power', status='mixed', metric='~9%', metric_l='of our 31 GW 2028 US base delayed or lost (red line 10%)',
      line='Tracked US sites: more GW approved than delayed over the last 30 days. Equipment vendors see no post-midterm slowdown.',
      src='DC tracker (Nov 26); DC capacity (Dec 1); Bernstein survey', spark=None, views=['tracker', 'capacity', 'outlook'],
      watch='Orange County, FL hearing (today); PJM auction Dec 9–15; ERCOT report to PUCT Dec 10; Effingham vote in January.'),
 dict(id='finance', name='Financing & credit', status='mixed', metric='SOFR+325', metric_l='CoreWeave $4.3B loan, secured on Meta-contract chips',
      line='Investment-grade-backed paper still clears; Nvidia tightens GPU allocation to neoclouds.',
      src='Bloomberg via Wells Fargo (SB #70369); The Information (SB #70318)', spark=None, views=['outlook'],
      watch='Whether the CoreWeave loan closes at that price; more bank sales of data-center loans.'),
 dict(id='policy', name='Export controls & China', status='weakens', metric='$13.3B', metric_l='Nvidia-hardware deals in Megaspeed’s records',
      line='Leakage stories building; Nvidia answers with GPU location checks for non-US neoclouds.',
      src='Reuters (SB #70399); NVIDIA press release (SB #70379)', spark=None, views=[],
      watch='BIS action on Megaspeed’s suppliers; the NDAA text on the MATCH Act.'),
]
SUMM = {  # AUTHORED area summaries: [text, source]
 'demand': demand['read'],
 'pricing': [['The Information: multi-year rental rates on some of Nvidia’s most advanced GPUs fell 30–40% in a couple of weeks after Chinese customers cancelled reserved neocloud capacity; GPU server inventories are piling up. One executive’s account, not an index.', 'The Information (SB #70380, #70382)'],
             ['Spot indices do not show it yet: Ornn H100 $3.20 (+6% over 4 weeks), H200 $7.15 (+15%), B200 $9.49 (+1%, −3.0% since Nov 28).', 'Ornn index (SRS apps feed, Nov 29)'],
             ['Musk: SpaceX prices for large coherent training blocks are rising, sometimes sharply, while blocks under ~5k GPUs get cheaper.', 'Elon Musk on X (SB #70320)']],
 'supply': [[s['t'], s['src']] for s in supply[:3]],
 'build': [['Tracked US sites, last 30 days: the GW ledger below nets approvals against delays and losses, weighted by MW.', 'DC tracker (Nov 26); DC capacity (Dec 1); Supabase'],
           ['2027: ~1.4 GW delayed or lost, ~5.5% of our 26 GW base (amber line 5%). 2028: ~2.8 GW, ~9% of 31 GW (red line 10%), plus ~2.9 GW at risk.', 'DC tracker view (Nov 26)'],
           ['Our 2028 base of 31 GW sits above the Street (Jefferies 26.7, Goldman 24, Morgan Stanley 19.9) and half of SemiAnalysis’s pre-vote 62 GW.', 'Build outlook view (Nov 22)'],
           ['New today: Queensland froze Anthropic’s 1.44 GW site for 60 business days; Colossus 2 connected to TVA (~1 GW, company figure).', 'Reuters (SB #70383); Musk, TVA (SB #70327)']],
 'finance': [['Morgan Stanley and MUFG began syndicating a $4.3B CoreWeave loan secured on chips under its Meta contract, at SOFR+325 with OID 98.5–99, expected to be rated investment grade. Not yet closed.', 'Bloomberg via Wells Fargo (SB #70369)'],
             ['Nvidia now asks neoclouds to list customers and their capacity needs before allocating GPUs, and can pull chips if a project runs late. Unconfirmed by Nvidia.', 'The Information (SB #70318)'],
             ['Credit has split by quality: IG sponsors and IG-backed SPVs clear at ~100–250bp over early 2026; non-IG neoclouds pay low-teens even secured. The Oracle–OpenAI chain is the weak link.', 'Build outlook view (Nov 22)']],
 'policy': [['Entity-Listed Megaspeed recorded $13.3B of 2024–25 contracts, deposits and loans for export-controlled Nvidia hardware, incl. a $1.52B order for 440 Blackwell systems from Alibaba’s Apex. Records do not show hardware reaching China.', 'Reuters (SB #70399)'],
            ['Gigabyte traced a GB300 NVL72 rack found in Shanghai loan filings to a sample shipped under licence to a Malaysian customer.', 'Gigabyte via CNA/Reuters (SB #70317)'],
            ['Nvidia will require non-US neoclouds to run Fleet Intelligence (GPU identity and location checks) and will hire a chief compliance officer.', 'NVIDIA press release (SB #70379)'],
            ['A softer MATCH Act draft drops the automatic denial of servicing licences for Chinese fabs; five EU states backed Dutch opposition.', 'POLITICO Europe (SB #70378)']],
}
for a in A:
    a['summary'] = SUMM[a['id']]
    a['b1'], a['b7'], a['b30'] = bal(a['id'], 1), bal(a['id'], 7), bal(a['id'], 30)

# ---------------- ranked 24h list (AUTHORED order and wording; sources and ids attached) ----------------
TOP = [
 ('pricing', 'neg', 3, 'GPU rental: multi-year rates on top Nvidia GPUs fell 30–40% in a couple of weeks; server inventories are piling up and sellers are discounting.', 'The Information', [70380, 70382]),
 ('supply', 'pos', 3, 'Memory: Samsung gets ~150% higher HBM prices for 2027; Micron Japan says customers get half the DRAM they want and 2027 is sold out.', 'KB Securities via Jefferies; Micron Japan president via MoneyDJ', [70396, 70322]),
 ('demand', 'neg', 3, 'Anthropic delays pretraining of its next frontier model by at least six weeks, to January, for security and alignment work; >100 staff moved.', 'Dario Amodei via CNBC', [70387]),
 ('policy', 'neg', 3, 'China leakage: Megaspeed’s records show $13.3B of Nvidia-hardware deals; Nvidia will require GPU location checks at non-US neoclouds.', 'Reuters; NVIDIA press release', [70399, 70379]),
 ('finance', 'pos', 2, 'CoreWeave: $4.3B loan secured on Meta-contract chips is syndicating at SOFR+325, expected investment grade.', 'Bloomberg via Wells Fargo', [70369]),
 ('supply', 'mix', 2, 'Nomura cuts 2026 Rubin GPU shipments 19% to 1.63M (HBM4, thermal, PCB) but raises 2027 NVL72 racks 14% to 75k.', 'Nomura via TechNews', [70323]),
 ('build', 'neg', 2, 'Queensland freezes Anthropic’s 1.44 GW Western Downs site for 60 business days; a pause, not a rejection.', 'Reuters via SCMP', [70383]),
 ('finance', 'neg', 2, 'Nvidia asks neoclouds for customer lists before allocating GPUs and can pull chips from late projects.', 'The Information', [70318]),
 ('pricing', 'pos', 2, 'Spot indices still firm: Ornn H100 $3.20 (+6% in 4 weeks), H200 $7.15 (+15%); B200 $9.49, −3.0% since Nov 28.', 'Ornn index via SRS apps feed', []),
 ('supply', 'mix', 2, 'Google TPUv8: BofA puts MediaTek at 55–65% of units vs Broadcom 35–45%, with a larger MediaTek share of TPUv9 likely.', 'BofA supply-chain checks', [70333, 70328]),
 ('build', 'pos', 2, 'Cummins, Forgent and GE Vernova see no post-midterm cancellations; Cummins’ DC capacity is committed through 2H28.', 'Bernstein survey; BofA IR meetings', [70339, 70336, 70368]),
 ('pricing', 'pos', 1, 'Musk: SpaceX prices for large training blocks are rising, sometimes sharply; blocks under ~5k GPUs are getting cheaper.', 'Elon Musk on X', [70320]),
 ('build', 'pos', 1, 'PJM keeps 22.3 GW of large loads in the 2029/30 auction; the market monitor sees it clearing at the cap.', 'PJM Board via Power Stack', [70357]),
 ('supply', 'pos', 1, 'Japan chip-equipment exports +62% y/y in October; SEAJ sales +41%.', 'Japan MoF trade data; SEAJ', [70315, 70398]),
 ('supply', 'neg', 1, 'SemiAnalysis: Chinese toolmakers outsell AMAT, Lam and TEL combined in China in 2027; Naura and AMEC pass Lam in China etch in 2028.', 'SemiAnalysis', [70360, 70358, 70361]),
 ('build', 'pos', 1, 'Colossus 2 connected to TVA at 500 kV, adding ~1 GW (company figure; TVA gave no MW).', 'Musk on X; TVA', [70327]),
 ('supply', 'pos', 1, 'Amazon discounts to win Trainium customers beyond the labs (Pinterest, Uber, Nasdaq); $7.5B Decart deal targets CUDA compatibility.', 'Bloomberg', [70375]),
 ('demand', 'pos', 1, 'Aschenbrenner forecasts $1T+ of combined lab run-rate revenue exiting 2027 and H100 rental earnings of $5–10/hr today.', 'Situational Awareness Q3 letter via Wells Fargo', [70371]),
 ('supply', 'pos', 1, 'MLCC shortage spreading to CPU power and optical-grade parts; Japanese suppliers raising prices to ODMs for the first time.', 'TrendForce; Murata IR Day', [70324, 70321]),
 ('policy', 'pos', 1, 'Softer MATCH Act draft drops the automatic denial of servicing licences for Chinese fabs.', 'POLITICO Europe', [70378]),
]
top = [dict(p=p, imp=i, w=w, t=t, s=s, ids=ids) for p, i, w, t, s, ids in TOP]

# ---------------- dates on every source ----------------
MON = dict(Jan=1, Feb=2, Mar=3, Apr=4, May=5, Jun=6, Jul=7, Aug=8, Sep=9, Oct=10, Nov=11, Dec=12)
MAN = {'The Information': '2026-11-30', 'Micron Japan; KB Securities': '2026-12-01', 'SRS view': '2026-12-01',
       'Alphabet 3Q26 call; MSFT IR (GS group); Amazon 3Q26 call; Mizuho checks': '2026-11-24', 'Alphabet 1Q26 and 3Q26 calls': '2026-10-28',
       'Yipit view of OpenRouter, wk of Nov 16': '2026-11-23', 'Silicon Data token index; Google AI Studio pricing page': '2026-11-29',
       'Alphabet, Amazon, Microsoft calls; Google pricing page; CNBC': '2026-11-30', 'Ornn index; The Information (SB #70380, #70382)': '2026-11-30',
       'KB Securities; Micron Japan; Nomura': '2026-12-01', 'DC tracker (Nov 26); DC capacity (Dec 1); Bernstein survey': '2026-12-01',
       'DC tracker (Nov 26); DC capacity (Dec 1); Supabase': '2026-12-01'}
def sdate(src, text=''):
    if src in MAN: return MAN[src]
    ids = [int(i) for i in re.findall(r'#(\d{5})', src + ' ' + text)]
    ds = [BY[i][1][:10] for i in ids if i in BY]
    if ds: return max(ds)
    m = re.findall(r'\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) (\d{1,2})\b', src)
    if m: return max('2026-%02d-%02d' % (MON[a], int(b)) for a, b in m)
    return ''
for a in A:
    a['summary'] = [[t, sr, sdate(sr, t)] for t, sr in [x[:2] for x in a['summary']]]
    a['src_d'] = sdate(a['src'])
for x in build['power']: x.append(sdate(x[1]))
for x in supply: x['d'] = sdate(x['src'])
for t in top:
    t['d'] = max((BY[i][1][:10] for i in t['ids'] if i in BY), default='2026-11-29')
CALL = [[c[0], c[1], sdate(c[1])] for c in [['Demand and memory still point up, but GPU rental pricing is showing its first cracks: multi-year rates on top Nvidia GPUs reportedly fell 30–40% in weeks.', 'The Information'], ['Memory suppliers say 2027 is sold out and HBM prices rise ~150%.', 'Micron Japan; KB Securities'], ['Nothing in the last 24 hours moves our capex numbers; the thing to watch is term pricing.', 'SRS view']]]
for k, x in [('demand', demand['read'])]: pass
missing = [(a['id'], s[1]) for a in A for s in a['summary'] if not s[2]] + [x[1] for x in build['power'] if not x[3]] + [x['g'] for x in supply if not x['d']]
print('undated:', missing)
cal = [x[:3] + [x[4] if len(x) > 4 else ''] for x in trk['policy'] if x[0] >= SINCE[:10]] + AUD.get('calendar_add', [])
data = dict(asof=NOW, since=SINCE, views=views, areas=A, top=top, calendar=cal,
            call=CALL, _old=[['Demand and memory still point up, but GPU rental pricing is showing its first cracks: multi-year rates on top Nvidia GPUs reportedly fell 30–40% in weeks.', 'The Information'],
                  ['Memory suppliers say 2027 is sold out and HBM prices rise ~150%.', 'Micron Japan; KB Securities'],
                  ['Nothing in the last 24 hours moves our capex numbers; the thing to watch is term pricing.', 'SRS view']],
            demand=demand, pricing=pricing, build=build, supply=supply,
            n24=sum(1 for r in rows if r[1] >= SINCE), n30=len(rows))
# ---------------- authored overrides (written each morning by the AI tab routine) ----------------
# out/authored.json may hold any of: call, top, areas{<id>: {status, metric, metric_l, line, src, summary, watch}},
# demand_read, demand_table, supply{<segment>: {imp, t, src}}, power. Each source string should carry SB ids or a date.
if AUD:
    au = AUD
    if 'call' in au: data['call'] = [[c[0], c[1], c[2] if len(c) > 2 else sdate(c[1])] for c in au['call']]
    if 'top' in au:
        data['top'] = [dict(t, d=t.get('d') or max((BY[i][1][:10] for i in t.get('ids', []) if i in BY), default=NOW[:10])) for t in au['top']]
    for a in data['areas']:
        o = au.get('areas', {}).get(a['id'], {})
        for k in ('status', 'metric', 'metric_l', 'line', 'src', 'watch'): a[k] = o.get(k, a[k])
        if 'summary' in o: a['summary'] = [[x[0], x[1], x[2] if len(x) > 2 else sdate(x[1], x[0])] for x in o['summary']]
        a['src_d'] = sdate(a['src'])
    if 'demand_read' in au: data['demand']['read'] = au['demand_read']
    if 'demand_table' in au: data['demand']['table'] = au['demand_table']
    for x in data['supply']:
        o = au.get('supply', {}).get(x['g']);
        if o: x.update(o); x['d'] = sdate(x['src'])
    if 'power' in au: data['build']['power'] = [p[:3] + [sdate(p[1])] for p in au['power']]
json.dump(data, open(os.path.join(H, 'out/data.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
# page-database copies for the live Tech Daily AI tab: ai/overview, and ai_dp/<YYYY-MM-DD> (one doc per day, < 256 KiB)
PD = os.path.join(H, 'out/pagedb'); os.makedirs(os.path.join(PD, 'ai_dp'), exist_ok=True)
json.dump(dict(data, built_at=NOW), open(os.path.join(PD, 'ai_overview.json'), 'w'), ensure_ascii=False)
byday = collections.defaultdict(list)
for r in rows: byday[r[1][:10]].append(r)
for d, rs in byday.items():   # split busy days into parts so each doc stays under ~240 KB
    parts, cur, size = [], [], 0
    for r in rs:
        n = len(json.dumps(r, ensure_ascii=False).encode()) + 1
        if cur and size + n > 240000: parts.append(cur); cur, size = [], 0
        cur.append(r); size += n
    parts.append(cur)
    for i, ps in enumerate(parts):
        doc = dict(day=d, part=i, cols='id t tk a g imp sc ev src src2 st conf ed'.split(), rows=ps)
        open(os.path.join(PD, 'ai_dp', d + ('' if i == 0 else '_' + str(i)) + '.json'), 'w').write(json.dumps(doc, ensure_ascii=False, separators=(',', ':')))
print('asof', NOW, 'since', SINCE, '| 24h', data['n24'], '| 30d', data['n30'], '| ledger', len(led), '| ai_dp docs', len(os.listdir(os.path.join(PD, 'ai_dp'))))

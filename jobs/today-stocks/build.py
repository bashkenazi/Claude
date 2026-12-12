"""Today + Stocks prototype data. Inputs: D.json (Tech Daily embedded data, built 2026-11-30 23:26 UTC),
db/thesis_watch/*.json (page db), dpn.json (Supabase research_evidence, 30 days, the 15 Tier 1 names).
Nothing here is hand-written: every line is copied or computed from those sources."""
import json, os, re, math, glob, collections
H = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(H, 'D.json')))
NOW, SINCE, D7 = '2026-12-01T12:00', '2026-11-30T10:00', '2026-11-24T12:00'

C = [c for c in D['stocks']['companies'] if str(c.get('tier')) == '1']
norm = lambda t: re.sub(r'\s+(US|JP|JT)$', '', str(t or '').upper().replace('_', ' ')).strip()
MV = {norm(m['t']): m for m in D['daily']['moves']}
STO = {norm(k): v for k, v in D['daily']['stories'].items()}
IDX = {x['rid']: x for x in D['dp_index']['companies']}
UP = [u for u in D['prep']['upcoming'] if '2026-12-01' <= u['date'] <= '2026-12-07']
RID = {r: c['key'] for c in C for r in c['rids']}
KEYS = {norm(c['t']): c['key'] for c in C}

TIER = {'company': 3, 'sell_side': 2.2, 'independent_research': 2.2, 'news': 1.6, 'substack': 1.1, 'twitter': .7, 'email': 1.5}
CONF = {'high': 1, 'medium': .6, 'low': .2}
def size(ev):
    s = 0
    for v, u in re.findall(r'(\d+(?:\.\d+)?)\s?(GW|MW)\b', ev): s = max(s, math.log10(1 + float(v) / (1000 if u == 'MW' else 1) * 4))
    for v, u in re.findall(r'\$\s?(\d+(?:\.\d+)?)\s?(T|tn|B|bn|billion)\b', ev): s = max(s, math.log10(1 + float(v) * (1000 if u in ('T', 'tn') else 1)) * .9)
    for v in re.findall(r'(\d+(?:\.\d+)?)\s?%', ev): s = max(s, min(float(v), 200) / 100)
    return min(s, 2.5)
src = lambda ps: re.split(r", (?:20\d\d|')", (ps or '').strip())[0][:90]

rows = []
for r in json.load(open(os.path.join(H, 'dpn.json'))):
    k = RID.get(r['rid'])
    if not k: continue
    ev = (r['ev'] or '').strip().replace('**', '')
    if len(ev) >= 519: ev = ev.rsplit(' ', 1)[0] + '…'
    imp = {'positive': 'pos', 'negative': 'neg'}.get(r['imp'], 'mix')
    sc = round((TIER.get(r['st'], 1.2) + CONF.get(r['conf'], .5) + size(ev) + .5) * (1 if imp != 'mix' else .6), 2)
    rows.append([r['id'], r['t'], k, r['fk'] or '', imp, sc, ev, src(r['ps']), (r['ss'] or '')[:110], r['st'] or '', r['conf'] or '', r['ed'] or ''])
rows.sort(key=lambda x: x[1], reverse=True)

def bal(key, lo):
    xs = [r for r in rows if r[2] == key and r[1] >= lo]
    p = sum(r[5] for r in xs if r[4] == 'pos'); n = sum(r[5] for r in xs if r[4] == 'neg')
    return dict(b=round((p - n) / (p + n), 2) if p + n else 0, n=len(xs), pos=sum(r[4] == 'pos' for r in xs), neg=sum(r[4] == 'neg' for r in xs))

TW = []
for f in glob.glob(os.path.join(H, 'db/thesis_watch/*.json')):
    w = json.load(open(f)); k = KEYS.get(norm(w.get('ticker')))
    if not k or w.get('status') != 'open': continue
    TW.append(dict(id=os.path.basename(f)[:-5], k=k, d=w.get('date') or '', cr=(w.get('created') or '')[:16], h=w.get('headline') or '', tenet=w.get('tenet') or w.get('action') or '',
                   dir=w.get('direction') or '', s=w.get('strength') or 1, src=w.get('source') or '', why=w.get('why') or '', ra=w.get('read_across_from') or '', url=w.get('page_url') or ''))
TW.sort(key=lambda x: (x['cr'], x['s']), reverse=True)

conv = lambda s: (re.search(r'(\d+)\s*/\s*10', s or '') or [None, None])[1]
names = []
for c in C:
    th, db = c.get('thesis') or {}, c.get('debate') or {}
    ix = max((IDX[r] for r in c['rids'] if r in IDX), key=lambda x: x['count'], default=None)
    mv, st = MV.get(norm(c['t'])), STO.get(norm(c['t']))
    q = sorted({m['cq'] for m in c.get('metrics') or []})
    lastq = [m for m in c.get('metrics') or [] if q and m['cq'] == q[-1]]
    up = [u for u in UP if norm(u['ticker']) == norm(c['t'])]
    names.append(dict(
        k=c['key'], t=c['t'], n=c['name'], sec=c.get('sector'), sub=c.get('sub'),
        stance=re.split(r'[,—(]', (th.get('stance') or '').replace('Net: ', ''))[0].strip(), conv=conv(th.get('stance')), stance_full=th.get('stance') or '',
        url=th.get('url'), upd=th.get('updated'), pitch=(th.get('summary_pitch') or '')[:600],
        tenets=[dict(t=x.get('tenet'), c=x.get('conviction'), s=x.get('status'), w=x.get('why')) for x in th.get('tenets') or []],
        bull=db.get('bull') or [], bear=db.get('bear') or [], decides=db.get('decides') or [],
        mv=dict(c=float(mv['c']), c5=float(mv['c5']) if mv.get('c5') not in (None, '') else None) if mv and mv.get('c') not in (None, '') else None,
        why=dict(t=st['why'], s=[x['label'] for x in st.get('sources') or []]) if st else None,
        idx=dict(w=D['dp_index']['dates'][-26:], c=ix['c'][-26:], cnt=ix['count']) if ix else None,
        q=dict(fq=lastq[0]['fq'], d=lastq[0]['d'], m=[[m['metric'], m['actual'], m['street'], m['vs_st'], m['verdict']] for m in lastq if m['section'] == 'quarter'][:12]) if lastq else None,
        up=[[u['date'], u.get('time') or '', u.get('source') or ''] for u in up],
        b1=bal(c['key'], SINCE), b7=bal(c['key'], D7), b30=bal(c['key'], '2026-11-01T00:00'),
        tw_open=sum(1 for w in TW if w['k'] == c['key'])))

M = D['today']['market']
data = dict(asof=NOW, since=SINCE, built=D['built_at'],
            market=dict(asof=M.get('as_of'), headline=M.get('headline'), drivers=M.get('drivers') or [], under=M.get('under') or [], watch=M.get('watch') or [], sources=[s['label'] for s in M.get('sources') or []]),
            daily=dict(asof=D['daily']['as_of'], summary=D['daily']['summary']),
            names=names, tw=TW[:120], upcoming=[dict(t=u['ticker'], co=u['company'], d=u['date'], tm=u.get('time') or '', tier=u['tier'], src=u.get('source') or '', mine=norm(u['ticker']) in KEYS) for u in UP],
            n24=sum(r[1] >= SINCE for r in rows), n30=len(rows))
os.makedirs(os.path.join(H, 'site'), exist_ok=True)
json.dump(data, open(os.path.join(H, 'site/data.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump(dict(cols='id t k fk imp sc ev src src2 st conf ed'.split(), rows=rows), open(os.path.join(H, 'site/dp.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
print('names', len(names), 'rows', len(rows), '24h', data['n24'], 'tw', len(TW), 'up', len(UP), os.path.getsize(os.path.join(H, 'site/data.json')))
for n in names: print(n['t'], n['stance'], n['conv'], n['mv'], n['b1']['n'], n['b7'], n['tw_open'], bool(n['idx']), n['up'])

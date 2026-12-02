import json,sys,re
for f in sys.argv[1:]:
    d=json.load(open(f)); P=[p['label'] for p in d['periods']]; lr=d['last_reported']
    nxt=P.index(lr)+1 if lr in P else None
    out=[]
    for s in d['sections']:
        if s['name'] not in ('Revenue & guidance','EPS'): continue
        cur=None
        for r in s['rows']:
            if r['kind']=='main':
                cur=r['label']
                if s['name']=='EPS' and not re.search('eps',cur,re.I): cur=None
                if cur: out.append(f"[{s['name'][:3]}] {cur}")
            elif cur and re.search(r'\bva\b|consens',r['label'],re.I):
                v=r['v'][nxt] if nxt is not None and nxt<len(r['v']) else ''
                out.append(f"     va: {r['label']} next={v!r}")
    print(d['ticker'],lr,'|'.join(P)); print('  '+'\n  '.join(out[:14]))

import json,sys,os,re
W='/tmp/claude-0/-home-user-Claude/b413506f-b7be-5745-bccd-1f107e632235/scratchpad/qr_t3a'
for t in [l.split('\t')[0] for l in open(f'{W}/meta.tsv')]:
    f=f'{W}/raw/{t}.json'
    if not os.path.exists(f): print(t,'no doc'); continue
    d=json.load(open(f)); P=[p['label'] for p in d['periods']]; lr=d['last_reported']; i=P.index(lr) if lr in P else -1
    revs=[(s['name'],r['label'],r['v'][i]) for s in d['sections'] for r in s['rows'] if r['kind']=='main' and re.search(r'revenue|net sales|^sales',r['label'],re.I)][:2]
    eps=[(r['label'],r['v'][i]) for s in d['sections'] for r in s['rows'] if r['kind']=='main' and re.search(r'EPS',r['label'])][:1]
    va='';
    c=f'{W}/cons/{t}.json'
    if os.path.exists(c):
        for m in json.load(open(c))['metrics']:
            x=m['values'].get(lr,{}); va+=f" VA {m['metric'][:3]} {lr}: rep={x.get('reported')} | last_rep_end {m['last_rep_end']};"
    print(t,lr,'cut',d.get('rows_cut'),revs,eps,va)

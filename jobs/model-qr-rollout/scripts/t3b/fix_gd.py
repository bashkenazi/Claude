"""Rolled docs: roll_forward recomputes y/y and q/q under guidance (gd) rows from actuals. Restore those gd cells to the
model's own value for that period (from the unrolled extraction, matched by row id), so guide growth is not shown as actual growth."""
import json,sys
W='/tmp/claude-0/-home-user-Claude/b413506f-b7be-5745-bccd-1f107e632235/scratchpad/qr_t3b'
for t in sys.argv[1:]:
    d=json.load(open(f'{W}/docs/{t}.json')); u=json.load(open(f'{W}/docs/_{t}.json'))
    lr=d['last_reported']; P=[p['label'] for p in d['periods']]; Pu=[p['label'] for p in u['periods']]
    k=P.index(lr); ku=Pu.index(lr) if lr in Pu else None
    U={}
    for s in u['sections']:
        for r in s['rows']: U.setdefault(r['rid'],r)
    n=0
    for s in d['sections']:
        prev=None
        for r in s['rows']:
            if r['kind']=='gd' and not r.get('filed') and not r.get('calc') and any(x in r['label'].lower() for x in ('y/y','q/q')):
                old=U.get(r['rid']); ov=old['v'][ku] if (old and ku is not None) else ''
                if r['v'][k]!=ov: r['v'][k]=ov; n+=1
    json.dump(d,open(f'{W}/docs/{t}.json','w')); print(t,'restored',n)

import json,sys
d=json.load(open(sys.argv[1])); P=[p['label'] for p in d['periods']]
lr=d['last_reported']; i=P.index(lr) if lr in P else 7
cols=[i-4,i,i+1] + [j for j,p in enumerate(P) if p.startswith('FY')][-3:-2]
print(d['id'],'last',lr,'rows_cut',d['source'].get('rows_cut'),'|'.join(P[c] for c in cols if c<len(P)))
H=set(d.get('hidden') or [])
for s in d['sections']:
    print('==',s['name'])
    for r in s['rows']:
        if r['kind'] not in ('main','hdr') and len(sys.argv)<3: continue
        v=r.get('v') or []
        print(f" {'H' if r.get('rid') in H else ' '}{r['kind'][:3]} {r.get('level','') or ''} {r['label'][:50]:50}| "+' | '.join((v[c] if c<len(v) else '') for c in cols))

import json,sys
t=sys.argv[1]; secs=sys.argv[2].split(',') if len(sys.argv)>2 else None
d=json.load(open(f'docs/{t}.json')); P=[p['label'] for p in d['periods']]; lr=d['last_reported']; i=P.index(lr)
hid=set(d.get('hidden') or [])
print(t,'last',lr,'cut',d.get('rows_cut'),'notes:',(d.get('notes') or '')[:150])
for s in d['sections']:
    if secs and s['name'] not in secs: continue
    print(' [',s['name'],']')
    for r in s['rows']:
        if r.get('rid') in hid: continue
        v=r['v']; print(f"   {r['kind'][:2]} {('  '*r.get('indent',0))}{r['label'][:55]:<55} {' | '.join(v[max(0,i-1):i+2])}")

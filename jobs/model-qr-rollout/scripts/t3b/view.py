import json,sys,subprocess
SK='/root/.claude/plugins/synced/e475399f-38be-41b9-84c1-bbe8c7fa4e81_3a3fd3c4-4af0-49ea-8468-6e1372473a14/bobby-ashkenazi/skills/model-quarterly-review'
t=sys.argv[1]; secs=sys.argv[2].split(',') if len(sys.argv)>2 else None
f=sys.argv[3] if len(sys.argv)>3 else None
if not f:
    subprocess.run(['python3',SK+'/scripts/qr_extract.py',f'qr/{t}.txt','--ticker',t,'--file','x','--analyst','x','--saved','x','--folder','x','--name','x','--out','docs/_v.json'],capture_output=True); f='docs/_v.json'
d=json.load(open(f)); P=[p['label'] for p in d['periods']]
for s in d['sections']:
    if secs and not any(s['name'].startswith(x) for x in secs): continue
    print('##',s['name'])
    for r in s['rows']:
        v=r.get('v',{}) or {}; v=v if isinstance(v,dict) else dict(zip(P,v))
        def fm(x):
            if x is None: return '.'
            return f'{x:.3g}' if isinstance(x,(int,float)) else str(x)[:10]
        print(f"  {r.get('kind','')[:4]:4} {r['label'][:45]:45} "+' '.join(fm(v.get(p)) for p in P))

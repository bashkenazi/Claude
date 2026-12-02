import json,re
def doc(t): return json.load(open(f'docs/{t}.json'))
def rowv(d,label,section=None,nth=1,kind='main'):
    P=[p['label'] for p in d['periods']]; n=0
    for s in d['sections']:
        if section and s['name']!=section: continue
        for r in s['rows']:
            if r['kind']==kind and re.fullmatch(label,r['label'],re.I):
                n+=1
                if n==nth: return {p:v for p,v in zip(P,r['v']) if v not in ('',None)}
    raise KeyError(label)
def save(t,sup,cmap=None):
    json.dump(sup,open(f'supplements/{t}.json','w'),indent=1)
    if cmap: json.dump(cmap,open(f'cons_map/{t}.json','w'))

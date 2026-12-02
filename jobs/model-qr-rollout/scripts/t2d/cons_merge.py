import json,importlib.util
S='/root/.claude/plugins/synced/e475399f-38be-41b9-84c1-bbe8c7fa4e81_3a3fd3c4-4af0-49ea-8468-6e1372473a14/bobby-ashkenazi/skills/model-quarterly-review/scripts/qr_consensus.py'
spec=importlib.util.spec_from_file_location('qc',S); qc=importlib.util.module_from_spec(spec); spec.loader.exec_module(qc)
W='/tmp/claude-0/-home-user-Claude/b413506f-b7be-5745-bccd-1f107e632235/scratchpad/qr_t2d'
R='Revenue & guidance'
def m(rev=None,eps=None):
    l=[]
    if rev: l.append(('Total Revenue',R,rev,'money'))
    if eps: l.append(('EPS','EPS',eps,'eps'))
    return ('Total Revenue',l)
MAP={'SHOP':m(eps='PF Diluted EPS'),'SMCI':m(eps='PF Diluted EPS'),'SNDK':m('Total Revenue','PF Diluted EPS'),'SNOW':m(eps='PF Diluted EPS'),
 'VRT':m(eps='PF Diluted EPS'),'3436_JT':m('Total Revenue'),'6976_JT':m('Total Revenue','PF Diluted EPS')}
CUR={'3436_JT':'Y','6976_JT':'Y'}
qc.CONS=f'{W}/cons/'; qc.SUPP=f'{W}/supplements/'
for t,v in MAP.items():
    qc.MAP[t]=v
    if t in CUR: qc.CUR[t]=CUR[t]
    rows,miss=qc.build(t)
    for r in rows:
        r['src']=r['src'].replace('pulled 1-Dec-26','Snowflake VA view, pulled 2-Dec-26')
        if t=='SNDK' and 'EPS' in r['label']: r['src']+='; x8 to pre-split basis'
        if t in CUR and r['label']=='Consensus (VA)': r['src']+='; JPY bn'
    p=f'{W}/supplements/{t}.json'; sup=json.load(open(p))
    sup['rows']=[r for r in sup['rows'] if not r.get('cons')]+rows
    json.dump(sup,open(p,'w'),indent=1); print(t,len(rows),'cons rows; missing',miss)

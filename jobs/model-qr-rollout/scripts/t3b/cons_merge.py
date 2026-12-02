import json,importlib.util
S='/root/.claude/plugins/synced/e475399f-38be-41b9-84c1-bbe8c7fa4e81_3a3fd3c4-4af0-49ea-8468-6e1372473a14/bobby-ashkenazi/skills/model-quarterly-review/scripts/qr_consensus.py'
spec=importlib.util.spec_from_file_location('qc',S); qc=importlib.util.module_from_spec(spec); spec.loader.exec_module(qc)
W='/tmp/claude-0/-home-user-Claude/b413506f-b7be-5745-bccd-1f107e632235/scratchpad/qr_t3b'
R='Revenue & guidance'; E='PF Diluted EPS'
def m(rev=None,eps=None):
    l=[]
    if rev: l.append(('Total Revenue',R,rev,'money'))
    if eps: l.append(('EPS','EPS',eps,'eps'))
    return ('Total Revenue',l)
# only where the model lacks a consensus row
MAP={'TDC':m(r'Total Revenue \(LT 2021: 4B run rate\)',E),'TTAN':m('Total Revenue',E),'IT':m('Total Revenue',E),'NTSK':m('Total Revenue',E),
 'TEAM':m(eps=E),'GLBE':m(eps=E),'PCOR':m(eps=E),'VRNS':m(eps=E),'WIX':m(eps=E)}
qc.CONS=f'{W}/cons/'; qc.SUPP=f'{W}/supplements/'
for t,v in MAP.items():
    qc.MAP[t]=v
    rows,miss=qc.build(t)
    for r in rows: r['src']=r['src'].replace('SRS MCP, pulled 1-Dec-26','Snowflake VA view, pulled 2-Dec-26')
    p=f'{W}/supplements/{t}.json'; sup=json.load(open(p))
    sup['rows']=[r for r in sup['rows'] if not r.get('cons')]+rows
    json.dump(sup,open(p,'w'),indent=1); print(t,len(rows),'cons rows; missing',miss)

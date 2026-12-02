import sys,json,importlib.util
S='/root/.claude/plugins/synced/e475399f-38be-41b9-84c1-bbe8c7fa4e81_3a3fd3c4-4af0-49ea-8468-6e1372473a14/bobby-ashkenazi/skills/model-quarterly-review/scripts/qr_consensus.py'
spec=importlib.util.spec_from_file_location('qc',S); qc=importlib.util.module_from_spec(spec); spec.loader.exec_module(qc)
W='/tmp/claude-0/-home-user-Claude/b413506f-b7be-5745-bccd-1f107e632235/scratchpad/qr_t2b'
R='Revenue & guidance'
def m(rev,eps,do_rev=True,do_eps=True):
    l=[]
    if do_rev: l.append(('Total Revenue',R,rev,'money'))
    if do_eps: l.append(('EPS','EPS',eps,'eps'))
    return ('Total Revenue',l)
MAP={'688825_CH':m('Total Revenue','PF Diluted EPS'),'DDOG':m('Total Revenue','PF Diluted EPS \\(before income tax adjustments\\)'),
 'ENTG':m('Total Revenue','PF Diluted EPS'),'HPE':m('Total Revenue','PF Diluted EPS',do_rev=False),'HPQ':m('Total Revenue','PF Diluted EPS'),
 'IOT':m('Total Revenue','PF Diluted EPS'),'KLAC':m('Total Revenue \\(Target.*','PF Diluted EPS'),'IFX':m('Revenue \\(filed\\)','PF Diluted EPS'),
 '6920_JT':m('Total Revenue','x',do_eps=False),'GLW':m('Core net sales \\(filed\\)','PF Diluted EPS')}
CUR={'688825_CH':'RMB','IFX':'EUR','6920_JT':'Y'}
qc.CONS=f'{W}/cons/'; qc.SUPP=f'{W}/supplements/'
for t,v in MAP.items():
    qc.MAP[t]=v
    if t in CUR: qc.CUR[t]=CUR[t]
    rows,miss=qc.build(t)
    for r in rows: r['src']=r['src'].replace('pulled 1-Dec-26','pulled 2-Dec-26')
    p=f'{W}/supplements/{t}.json'; sup=json.load(open(p))
    sup['rows']=[r for r in sup['rows'] if not r.get('cons')]+rows
    json.dump(sup,open(p,'w'),indent=1); print(t,len(rows),'cons rows; missing',miss)

import sys,json,importlib.util
S='/root/.claude/plugins/synced/e475399f-38be-41b9-84c1-bbe8c7fa4e81_3a3fd3c4-4af0-49ea-8468-6e1372473a14/bobby-ashkenazi/skills/model-quarterly-review/scripts/qr_consensus.py'
spec=importlib.util.spec_from_file_location('qc',S); qc=importlib.util.module_from_spec(spec); spec.loader.exec_module(qc)
W='/tmp/claude-0/-home-user-Claude/b413506f-b7be-5745-bccd-1f107e632235/scratchpad/qr_t2c'
R='Revenue & guidance'
def m(rev,eps):
    l=[('Total Revenue',R,rev,'money')]
    if eps: l.append(('EPS','EPS',eps,'eps'))
    return ('Total Revenue',l)
E='PF Diluted EPS'
MAP={'LITE':m('Total Revenue',E),'MDB':m('Total Revenue',E),'MKSI':m('Total Revenue',E),'MPWR':m('Total Revenue',E),
 'MRVL':m(r'Total Revenue \(LT 15% - 20%\)',E),'MTSI':m(r'Total Revenue \(Mid-term Target : \$1bn\)',E),'2408_TT':m('Total Revenue',None),
 'NET':m(r'Total Revenue \(Target.*',E),'3110_JT':m('Total Revenue',r'PF Diluted EPS \(SRS\)'),'NOW':m('Total Revenue',E),
 'NTAP':m('Total Revenue LT - MSD',E),'NXPI':m(r'Total Revenue:.*',None),'ON':m(r'Total Revenue \(LT.*',None),'ONTO':m(r'Total Revenue\(LT.*',E),
 'ORCL':m('PF Revenue',E),'P':m('Total Revenue',None),'PANW':m('Total Revenue',E),'PLTR':m('Total Revenue',E),'QCOM':m('Total Revenue',None),
 'RBRK':m('Total Revenue',E),'RMBS':m('Total Revenue',E),'005930_KS':m('Total Revenue',E),
 '009150_KS':m(r'Total revenue \(filed\)',None)}
CUR={'005930_KS':'W','009150_KS':'W','2408_TT':'NT$','3110_JT':'Y'}
SCALE={'005930_KS':1e-3,'009150_KS':1e-3}   # VA KRW mn -> model KRW bn
for t,s in SCALE.items():
    p=f'{W}/cons/{t}.json'; c=json.load(open(p))
    for mm in c['metrics']:
        if mm['metric']=='Total Revenue' and not mm.get('scaled'):
            for v in mm['values'].values():
                for k in ('consensus','reported'):
                    if v.get(k) is not None: v[k]*=s
            mm['scaled']=True
    json.dump(c,open(p,'w'),indent=0)
qc.CONS=f'{W}/cons/'; qc.SUPP=f'{W}/supplements/'
for t,v in MAP.items():
    qc.MAP[t]=v
    if t in CUR: qc.CUR[t]=CUR[t]
    rows,miss=qc.build(t)
    for r in rows: r['src']=r['src'].replace('pulled 1-Dec-26','pulled 2-Dec-26')
    p=f'{W}/supplements/{t}.json'; sup=json.load(open(p))
    sup['rows']=[r for r in sup['rows'] if not r.get('cons')]+rows
    json.dump(sup,open(p,'w'),indent=1); print(t,len(rows),'cons rows; missing',miss)

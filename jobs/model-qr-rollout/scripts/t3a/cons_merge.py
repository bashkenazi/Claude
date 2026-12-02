import json,importlib.util
S='/root/.claude/plugins/synced/e475399f-38be-41b9-84c1-bbe8c7fa4e81_3a3fd3c4-4af0-49ea-8468-6e1372473a14/bobby-ashkenazi/skills/model-quarterly-review/scripts/qr_consensus.py'
spec=importlib.util.spec_from_file_location('qc',S); qc=importlib.util.module_from_spec(spec); spec.loader.exec_module(qc)
W='/tmp/claude-0/-home-user-Claude/b413506f-b7be-5745-bccd-1f107e632235/scratchpad/qr_t3a'
R='Revenue & guidance'; E='PF Diluted EPS'
def m(rev,eps,rsec=R):
    l=[('Total Revenue',rsec,rev,'money')]
    if eps: l.append(('EPS','EPS',eps,'eps'))
    return ('Total Revenue',l)
MAP={'5274_TT':('Total Revenue',[('EPS','EPS',E,'eps')]),'6669_TT':m('Total Revenue',E),'6981_JT':m(r'Total revenue \(filed\)',None),
 '8046_TT':m('Total Revenue',E),'ADBE':m('Total Revenue',r'PF EPS \(FY15-FY18 ~30%\)'),'ADSK':m(r'Total Revenue \(LT: 10-15%\)',None),
 'AKAM':m(r'Total Revenue \(3-5 yr Target ~10%\+ y/y\)',E),'CDW':m('Total Revenue',E),'CRM':m('PF Total Revenues',r'Dil EPS \(Non GAAP\)','Segments'),
 'DOCU':m('Total Revenue',E),'DT':m('Total Revenue',E),'DXC':m('Total Revenue',None),'ESTC':m(r'Total Revenue \(LT:2025: 2bn\+\)',E),
 'FIG':m('Total Revenue',E),'GLOB':m('Total Revenue',E),'NTNX':m('Total Revenue',r'PF Diluted EPS - REPORTED'),'PATH':m('Total Revenue',E),
 'PAYC':m('Total Revenue',E),'SOUN':m('Total Revenue',None),'Chroma':m('Total Revenue',E)}
CUR={'5274_TT':'NT$','6669_TT':'NT$','8046_TT':'NT$','Chroma':'NT$','6981_JT':'Y'}
SCALE={'6981_JT':1e-3}   # VA JPY -> model JPY bn (money() divides by 1e6)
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

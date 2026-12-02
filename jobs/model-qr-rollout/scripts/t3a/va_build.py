import json,collections
W='/tmp/claude-0/-home-user-Claude/b413506f-b7be-5745-bccd-1f107e632235/scratchpad/qr_t3a'
M={'5274 TT':'5274_TT','6669 TT':'6669_TT','6981 JP':'6981_JT','8046 TT':'8046_TT','2360 TT':'Chroma'}
for t in 'ADBE ADSK AKAM CDW CFLT CRM DOCU DT DXC ESTC FIG GLOB VRSN NTNX PATH PAYC SOUN'.split(): M[t+' US']=t
D=collections.defaultdict(dict)
for r in json.load(open(f'{W}/cons/va_raw.json'))['rows']:
    t=M[r['BBG']]; name='Total Revenue' if r['MET']=='rev' else 'EPS'
    d=D[t].setdefault(name,{'metric':name,'va_kpi':r['KPI'],'ccy':r['CCY'],'last_rep_end':r['LAST_REP_END'],'values':{}})
    for kv in r['VALS'].split(';'):
        p,v=kv.split('='); c,rep=v.split('/')
        c=float(c) if c else None; rep=float(rep) if rep else None
        x={'consensus':c,'reported':rep}
        if c not in (None,0) and rep is not None: x['beat_miss_pct']=(rep-c)/abs(c)
        d['values'][p]=x
for t,mm in D.items():
    json.dump({'ticker':t,'metrics':list(mm.values())},open(f'{W}/cons/{t}.json','w'),indent=0)
print(len(D),sorted(D))

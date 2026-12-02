"""cons/va_raw.json (one Snowflake VA query, rev + EPS) -> cons/<T>.json in qr_consensus format."""
import json,collections
W='/tmp/claude-0/-home-user-Claude/b413506f-b7be-5745-bccd-1f107e632235/scratchpad/qr_t3b'
D=collections.defaultdict(dict)
for r in json.load(open(f'{W}/cons/va_raw.json'))['rows']:
    t=r['BBG'].split()[0]; name='Total Revenue' if r['MET']=='rev' else 'EPS'
    d=D[t].setdefault(name,{'metric':name,'va_kpi':r['KPI'],'ccy':r['CCY'],'last_rep_end':r['LAST_REP_END'],'values':{}})
    for kv in r['VALS'].split(';'):
        p,v=kv.split('='); typ,yy=p.split(':'); c,rep=v.split('/')
        if typ=='FY': lab=f'FY{yy}'
        elif typ.startswith('QTR'): lab=f'{typ[3]}Q{yy}'
        else: continue
        c=float(c) if c else None; rep=float(rep) if rep else None
        x={'consensus':c,'reported':rep}
        if c not in (None,0) and rep is not None: x['beat_miss_pct']=(rep-c)/abs(c)
        d['values'][lab]=x
for t,mm in D.items():
    json.dump({'ticker':t,'metrics':list(mm.values())},open(f'{W}/cons/{t}.json','w'),indent=0)
print(len(D),sorted(D))

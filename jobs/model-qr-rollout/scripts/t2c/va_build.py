import json,collections
W='/tmp/claude-0/-home-user-Claude/b413506f-b7be-5745-bccd-1f107e632235/scratchpad/qr_t2c'
M={'LITE US':'LITE','MDB US':'MDB','MKSI US':'MKSI','MPWR US':'MPWR','MRVL US':'MRVL','MTSI US':'MTSI','2408 TT':'2408_TT','NET US':'NET','3110 JP':'3110_JT','NOW US':'NOW','NTAP US':'NTAP','NXPI US':'NXPI','ON US':'ON','ONTO US':'ONTO','ORCL US':'ORCL','P US':'P','PANW US':'PANW','PLTR US':'PLTR','QCOM US':'QCOM','RBRK US':'RBRK','RMBS US':'RMBS','005930 KS':'005930_KS','SANM US':'SANM','009150 KS':'009150_KS'}
D=collections.defaultdict(dict)
for r in json.load(open(f'{W}/cons/va_raw.json'))['rows']:
    t=M[r['BBG']]; name='Total Revenue' if r['MET']=='rev' else 'EPS'; sc=1e6 if r['MET']=='rev' else 1
    d=D[t].setdefault(name,{'metric':name,'va_kpi':r['KPI'],'ccy':r['CCY'],'last_rep_end':r['LAST_REP_END'],'values':{}})
    for kv in r['VALS'].split(';'):
        p,v=kv.split('='); c,rep=v.split('/')
        c=float(c)*sc if c else None; rep=float(rep)*sc if rep else None
        x={'consensus':c,'reported':rep}
        if c not in (None,0) and rep is not None: x['beat_miss_pct']=(rep-c)/abs(c)
        d['values'][p]=x
for t,mm in D.items():
    json.dump({'ticker':t,'metrics':list(mm.values())},open(f'{W}/cons/{t}.json','w'),indent=0)
print(len(D),sorted(D))

"""cons/va_raw.json (Snowflake VA rows) -> cons/<T>.json in qr_consensus format. SCALE per ticker so money() ($M) matches model units."""
import json,collections,sys
W='/tmp/claude-0/-home-user-Claude/b413506f-b7be-5745-bccd-1f107e632235/scratchpad/qr_t2d'
M={'3231 TT':'3231_TT','3436 JP':'3436_JT','6976 JP':'6976_JT','8035 JP':'8035_JT','SHOP US':'SHOP','SITM US':'SITM','SMCI US':'SMCI','SMTC US':'SMTC','SNDK US':'SNDK','SNOW US':'SNOW','SOI FP':'SOI_FP','STMPA FP':'STM','STX US':'STX','TCS IN':'TCS','TEL US':'TEL','TER US':'TER','TSEM US':'TSEM','TTMI US':'TTMI','TXN US':'TXN','VRT US':'VRT','VST US':'VST','WDC US':'WDC','WOLF US':'WOLF','WPRO IN':'WPRO','ZS US':'ZS'}
SCALE=json.load(open(f'{W}/cons/scale.json')) if len(sys.argv)>1 else {}
HALF={'SOI_FP'}
EPSSCALE={'SNDK':8}   # model EPS is pre 8-for-1 split; VA is split-adjusted
D=collections.defaultdict(dict)
for r in json.load(open(f'{W}/cons/va_raw.json'))['rows']:
    t=M[r['BBG']]; name='Total Revenue' if r['MET']=='rev' else 'EPS'
    sc=SCALE.get(t,1) if r['MET']=='rev' else EPSSCALE.get(t,1)
    d=D[t].setdefault(name,{'metric':name,'va_kpi':r['KPI'],'ccy':r['CCY'],'last_rep_end':r['LAST_REP_END'],'values':{}})
    for kv in r['VALS'].split(';'):
        p,v=kv.split('='); typ,yy=p.split(':'); c,rep=v.split('/')
        if typ=='FY': lab=f'FY{yy}'
        elif typ.startswith('QTR'):
            if t in HALF: continue
            lab=f'{typ[3]}Q{yy}'
        elif typ.startswith('HY'):
            if t not in HALF: continue
            lab=f"{2 if typ[2]=='1' else 4}Q{yy}"
        else: continue
        c=float(c)*sc if c else None; rep=float(rep)*sc if rep else None
        x={'consensus':c,'reported':rep}
        if c not in (None,0) and rep is not None: x['beat_miss_pct']=(rep-c)/abs(c)
        d['values'][lab]=x
for t,mm in D.items():
    json.dump({'ticker':t,'metrics':list(mm.values())},open(f'{W}/cons/{t}.json','w'),indent=0)
print(len(D),sorted(D))

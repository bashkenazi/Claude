"""va_raw.json (Snowflake VA rows) -> cons/<T>.json in qr_consensus format (metrics: Total Revenue, EPS)."""
import json,sys,collections
W=sys.argv[1]
M={'CIEN US':'CIEN','CSCO US':'CSCO','CTSH US':'CTSH','688825 CH':'688825_CH','DDOG US':'DDOG','DOCN US':'DOCN','ENTG US':'ENTG','FFIV US':'FFIV','FN US':'FN','FPS US':'FPS','5803 JP':'5803_JT','GEV US':'GEV','GFS US':'GFS','GLW US':'GLW','HCLT IN':'HCLT','HPE US':'HPE','HPQ US':'HPQ','HUT US':'HUT','IBM US':'IBM','IFX GR':'IFX','300308 CH':'300308_CH','INTU US':'INTU','IOT US':'IOT','KLAC US':'KLAC','6920 JP':'6920_JT'}
rows=json.load(open(f'{W}/cons/va_raw.json'))['rows']
D=collections.defaultdict(dict)
for r in rows:
    t=M[r['B']]; name='Total Revenue' if r['M']=='rev' else 'EPS'
    d=D[t].setdefault(name,{'metric':name,'va_kpi':r['KPI'],'values':{}})
    c,rep=r['CONS'],r['REP']
    v={'consensus':c,'reported':rep}
    if c not in (None,0) and rep is not None: v['beat_miss_pct']=(rep-c)/abs(c)
    d['values'][r['P']]=v
for t,mm in D.items():
    json.dump({'ticker':t,'metrics':list(mm.values())},open(f'{W}/cons/{t}.json','w'),indent=0)
    print(t,[(m['metric'],m['va_kpi'],len(m['values'])) for m in mm.values()])

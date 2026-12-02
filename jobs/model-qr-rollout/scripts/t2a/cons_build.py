"""Convert cons_raw/<T>.txt (metric|va_kpi|period|consensus|reported) into cons/<T>.json for qr_consensus.py.
Money in $M (scaled to units), EPS raw, % metrics (va_kpi containing '%') kept as %."""
import json,sys,os
W=sys.argv[1]; t=sys.argv[2]
M={}
for line in open(f'{W}/cons_raw/{t}.txt'):
    line=line.strip()
    if not line or line.startswith('#'): continue
    m,k,p,c,r=(line.split('|')+['',''])[:5]
    d=M.setdefault(m,{'metric':m,'va_kpi':k,'values':{}})
    pct='%' in k; eps='EPS' in k.upper() and not pct
    sc=1 if (pct or eps) else 1e6
    c=float(c)*sc if c.strip() else None; r=float(r)*sc if r.strip() else None
    v={'consensus':c,'reported':r}
    if c is not None and r is not None and c!=0:
        v['beat_miss_pct']=(r-c)/100 if pct else (r-c)/abs(c)
    d['values'][p]=v
os.makedirs(f'{W}/cons',exist_ok=True)
json.dump({'ticker':t,'metrics':list(M.values())},open(f'{W}/cons/{t}.json','w'),indent=1)
print(t,[ (m['metric'],len(m['values'])) for m in M.values()])

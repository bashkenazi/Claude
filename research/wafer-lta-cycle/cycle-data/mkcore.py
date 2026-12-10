import json, sys, datetime as dt
R=sys.argv[1]
t=json.load(open('tidy.json'))
ren={"FF_SALES":"SALES","FF_GROSS_INC":"GP","FF_EBIT_OPER":"EBIT","FF_CAPEX_FIX":"CAPEX","FF_OPER_CF":"CFO","FF_FREE_CF":"FCF"}
core={"A":{},"Q":{},"flags":{"A":{"WAFER":{}},"Q":{"WAFER":{}}}}
ext={"A":{},"Q":{}}
for f in "AQ":
  for m,byv in t[f].items():
    (core[f] if m in ren else ext[f])[ren.get(m,m)]=byv
  for v in ["SUMCO","GW","SILTRONIC"]:
    core["flags"][f]["WAFER"][v]={p:1 for p in core[f]["SALES"].get(v,{})}
# COGS check
bad=[]
for f in "AQ":
  for v,s in core[f]["SALES"].items():
    for p,x in s.items():
      gp=core[f]["GP"].get(v,{}).get(p); c=ext[f]["FF_COGS"].get(v,{}).get(p)
      if None not in (gp,c) and x and abs((x-gp)-c)/x>0.03: bad.append((f,v,p,round(x),round(gp),round(c)))
print("COGS mismatches:",bad[:20],len(bad))
# valuation
px=json.load(open(R+'/mcp-FactSet-FactSet_GlobalPrices-1796872285706-jminyc.txt'))['data']
sh=json.load(open(R+'/mcp-FactSet-FactSet_GlobalPrices-1796872290686-sz095k.txt'))['data']
eps={}
for k,fn in ((1,'7wvl4g'),(2,'npyj5y'),(3,'amy4u5')):
  import glob
  d=json.load(open(glob.glob(R+f'/mcp-FactSet-FactSet_EstimatesConsensus-*-{fn}.txt')[0]))['data']
  for r in d:
    eps.setdefault(r['requestId'],{}).setdefault(r['estimateDate'][:7],{})[k]=(r['mean'],r['fiscalEndDate'])
ids={"3436-JP":"SUMCO","6488-TW":"GW","WAF-DE":"SILTRONIC","4063-JP":"SHINETSU"}
months=sorted({r['date'][:7] for r in px})
mdate={r['date'][:7]:r['date'] for r in px}
val={"months":[mdate[m] for m in months],"px_usd":{},"mcap":{},"pb":{},"pe":{},"pe2":{},"by":{},"ey":{},"ey2":{},"f_WAFER":{}}
eq=t["Q"]["FF_COM_EQ"]
def qlab(d): return f"{(d.month-1)//3+1}Q{str(d.year)[2:]}"
for i,v in ids.items():
  P={r['date'][:7]:r['price'] for r in px if r['requestId']==i}
  S={r['date'][:7]:r['totalOutstanding'] for r in sh if r['requestId']==i}
  for k in val:
    if k not in("months",): val[k][v]=[]
  for m in months:
    p,s=P.get(m),S.get(m)
    mc=p*s if p and s else None
    d=dt.date(int(m[:4]),int(m[5:]),15)
    # equity known ~2 months after quarter end
    lag=d-dt.timedelta(days=60)
    e=eq.get(v,{}).get(qlab(lag - dt.timedelta(days=0) if lag.month%3==0 else lag))
    # use last completed quarter on lagged date
    qe=dt.date(lag.year,((lag.month-1)//3)*3+1,1)-dt.timedelta(days=1)
    e=eq.get(v,{}).get(qlab(qe))
    E=eps.get(i,{}).get(m,{})
    def ntm(a,b):
      if a not in E or b not in E or not p or E[a][0] is None or E[b][0] is None: return None
      end=dt.date.fromisoformat(E[a][1]); w=max(0,min(12,(end.year-d.year)*12+end.month-d.month))/12
      return (w*E[a][0]+(1-w)*E[b][0])/p
    ey,ey2=ntm(1,2),ntm(2,3)
    by=e/mc if e and mc else None
    val["px_usd"][v].append(p); val["mcap"][v].append(mc); val["by"][v].append(by)
    val["ey"][v].append(ey); val["ey2"][v].append(ey2)
    val["pb"][v].append(1/by if by and by>0 else None)
    val["pe"][v].append(1/ey if ey and ey>0 else None); val["pe2"][v].append(1/ey2 if ey2 and ey2>0 else None)
    val["f_WAFER"][v].append(1 if v!="SHINETSU" and mc else 0)
core["val"]=val
json.dump(core,open('core.json','w')); json.dump(ext,open('ext.json','w'))
for v in ids.values():
  print(v,"last pb/pe",val["pb"][v][-1],val["pe"][v][-1],"first mcap idx",next((j for j,x in enumerate(val["mcap"][v]) if x),None))

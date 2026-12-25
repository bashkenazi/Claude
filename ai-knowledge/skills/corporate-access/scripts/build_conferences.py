"""Build out/conferences.json from conf_src.json (+ optional ubs_cos.json-style lists).

Usage: python3 build_conferences.py <workdir> YYYY-MM-DD
<workdir>/universe.json  Companies DB rows (ticker, name)
<workdir>/conf_src.json  [{id,name,broker,start,end,city,venue,hotel,mode,due,due_note,status,team[],contact,
                           companies[ticker | {t,name}], submitted[{t,name?,who?,pri?}], granted[{t,date,time,fmt,people,who}],
                           not_granted[{t,reason}], pending, notes, src}]
                         a company list can also be given as "companies_file": "<file in workdir>" (list of {t,name})
Writes <workdir>/out/conferences.json; each company/request gains "u" = matching universe ticker (or null).
"""
import json,re,sys,os
wd=sys.argv[1]
u=json.load(open(wd+'/universe.json'));u=u['rows'] if isinstance(u,dict) else u
base={}
for r in u:
    base[r['ticker'].split()[0].upper()]=r['ticker']; base[r['name'].lower()]=r['ticker']
ALIAS={'2330':'TSM','TSMC':'TSM','285A':'285A JT','KIOXIA':'285A JT','6857':'6857 JT','ADVANTEST':'6857 JT','8035':'8035 JT','TOKYO ELECTRON':'8035 JT','TEL':'8035 JT',
 'SK HYNIX':'000660 KS','HYNIX':'000660 KS','SAMSUNG':'005930 KS','SAMSUNG ELEC':'005930 KS','SEMCO':'009150 KS','SUMCO':'Sumco','NITTOBO':'3110 JT','HITACHI':'6501 JT','9984':'Softbank','SOFTBANK':'Softbank',
 'HON HAI':'2317 TT','992':'992 HK','LENOVO':'992 HK','2059':'2059 TT','KING SLIDE':'2059 TT','AIXA':'AIXA GR','ASM':'ASM NA','SOI':'SOI','STMPA':'STM','STMICRO':'STM','IFX':'IFX','INFINEON':'IFX','TOWER SEMI':'TSEM',
 'DATABRICKS':'Databricks','OPENAI':'OAI','LIGHTMATTER':'Lightmatter','SAP':'SAP GR','DSY':'DSY FP','6415':'6415 TT','SILERGY':'6415 TT','SPACEX':'SPCX'}
def match(x):
    k=x.upper().strip()
    if k in ALIAS: return ALIAS[k]
    if k in base: return base[k]
    return base.get(x.lower())
def cos(lst): 
    out=[]
    for x in lst:
        if isinstance(x,dict): t,n=x['t'],x.get('name','')
        else: t,n=x,''
        m=match(t) or (match(n) if n else None)
        out.append({'t':t,'name':n,'u':m})
    return out
C=json.load(open(wd+'/conf_src.json'))

def where(mode="", location="", *extra):
    """Virtual | NY | Outside NY | TBD — Bobby attends all virtual, some NY, rarely outside NY (conferences aside)."""
    m = (mode or "").lower(); loc = (location or "").lower(); t = loc + " " + " ".join(x or "" for x in extra).lower()
    ny = re.search(r"\b(new york|nyc|manhattan|midtown|ny)\b", t)
    if "hybrid" in m and ny:
        return "NY"
    if "virtual" in m or re.search(r"\b(zoom|webinar|teams|webex|dial-in|virtual)\b", loc):
        return "Virtual"
    if ny:
        return "NY"
    return "Outside NY" if re.sub(r"[^a-z]", "", loc) else "TBD"
_LR = {"Virtual": 0, "NY": 1, "TBD": 2, "Outside NY": 3}

SEC=re.compile(r'^(Semis|Software & Services|Hardware & Equipment|Fintech / Financial Services|Internet, Consumer & Communication Services|Healthcare|Industrials)\s+')
for c in C:
    if c.get('companies_file'): c['companies']=json.load(open(os.path.join(wd,c.pop('companies_file'))))
    for x in c.get('companies',[]):
        if isinstance(x,dict) and x.get('name'): x['name']=SEC.sub('',x['name'])
    c['companies']=cos(c.get('companies',[]))
    c['loc']=c.get('loc') or where(c.get('mode',''), c.get('city',''))
    c['n_universe']=sum(1 for x in c['companies'] if x['u'])
    for k in ('submitted','granted','not_granted'):
        for s in c.get(k,[]): s['u']=match(s['t'])
import datetime as dt
D=dt.date.fromisoformat(sys.argv[2])
lo=(D-dt.timedelta(days=548)).isoformat(); hi=(D+dt.timedelta(days=366)).isoformat()
C=[c for c in C if c['end']>=lo and c['start']<=hi]   # rolling window: 18 months back, 12 months forward
os.makedirs(wd+'/out',exist_ok=True)
json.dump({'rows':C,'updated':sys.argv[2],'window':[lo,hi]},open(wd+'/out/conferences.json','w'))
print([(c['id'],len(c['companies']),c['n_universe']) for c in C])

import sys; sys.path.insert(0,'.')
from sites import S
from collections import defaultdict, OrderedDict
# ---------- company build ----------
# name: (aiGW27, $/GW27, other27, aiGW28, $/GW28, other28, srs27, srs28, cons27, cons28, srsGW27, srsGW28, cfo27, cfo28, us_share)
C=OrderedDict([
 ('MSFT', (4.0,46,41, 4.5,48,44, 255.9,324.5, 245.8,271.2, 5.8,7.1, 244.0,302.8, .65)),
 ('AMZN', (6.4,41,58, 7.2,43,60, 334.2,445.3, 303.5,342.4, 5.2,7.5, 257.9,338.4, .70)),
 ('GOOGL',(5.4,43,88, 6.5,45,92, 314.6,472.9, 326.3,372.2, 5.5,9.0, 276.2,354.2, .70)),
 ('META', (4.6,42,42, 4.9,44,44, 250.9,337.2, 226.7,218.1, 5.1,7.0, 170.3,215.0, .90)),
 ('ORCL', (3.4,None,None, 3.0,None,None, 97.97,124.6, 96.65,92.14, 3.4,3.4, 66.4,86.8, .85)),
 ('xAI/SPCX',(4.5,43,26, 4.0,45,35, 291.1,320.1, 296.8,329.7, 10.0,1.31, 113.2,193.5, .95)),
 ('CRWV', (1.2,37.5,0, 1.2,38.5,0, 76.98,151.6, 54.17,58.0, 1.15,1.67, 19.4,33.2, .95)),
 ('NBIS', (1.1,36,0, 0.85,35,0, 41.9,42.02, 41.06,40.96, None,None, 18.1,26.8, .50)),
])
ORCL_TOT=(round(5/12*92.5+7/12*95,1), round(5/12*95+7/12*70,1))   # FY27 92.5, FY28 95 (peak), FY29 70 (step-down)
rows=[]; T=defaultdict(float)
for k,v in C.items():
    g7,p7,o7,g8,p8,o8,s7,s8,c7,c8,sg7,sg8,f7,f8,us=v
    if k=='ORCL': t7,t8=ORCL_TOT; a7,a8=t7-12,t8-12
    else: a7=g7*p7; a8=g8*p8; t7=a7+o7; t8=a8+o8
    t7=round(t7/5)*5 if k not in('ORCL','NBIS','CRWV') else round(t7); t8=round(t8/5)*5 if k not in('ORCL','NBIS','CRWV') else round(t8)
    rows.append((k,g7,g8,sg7,sg8,a7,a8,t7,t8,s7,s8,c7,c8,f7,f8,us))
    for key,val in (('t7',t7),('t8',t8),('s7',s7),('s8',s8),('c7',c7),('c8',c8),('g7',g7),('g8',g8),('a7',a7),('a8',a8)): T[key]+=val
OTH=(5.5,44,7.0,46)
def pct(a,b): return f"{(a/b-1)*100:+.0f}%"
out=[]
out.append('| Company | My AI GW 27 / 28 | SRS AI GW 27 / 28 | **My capex 2027** | SRS 2027 | Cons. 2027 | Me vs cons. | **My capex 2028** | SRS 2028 | Cons. 2028 | Me vs cons. |')
out.append('|---|---|---|---|---|---|---|---|---|---|---|')
for r in rows:
    k,g7,g8,sg7,sg8,a7,a8,t7,t8,s7,s8,c7,c8,f7,f8,us=r
    sg=f"{sg7} / {sg8}" if sg7 is not None else 'n/a'
    out.append(f"| {k} | {g7} / {g8} | {sg} | **{t7:,.0f}** | {s7:,.0f} | {c7:,.0f} | {pct(t7,c7)} | **{t8:,.0f}** | {s8:,.0f} | {c8:,.0f} | {pct(t8,c8)} |")
out.append(f"| **Total, 8 companies** | {T['g7']:.1f} / {T['g8']:.1f} | | **{T['t7']:,.0f}** | {T['s7']:,.0f} | {T['c7']:,.0f} | {pct(T['t7'],T['c7'])} | **{T['t8']:,.0f}** | {T['s8']:,.0f} | {T['c8']:,.0f} | {pct(T['t8'],T['c8'])} |")
COMP='\n'.join(out)
# funding gap
fg=['| Company | CFO 2027 (cons.) | My gap 2027 | SRS gap 2027 | CFO 2028 (cons.) | My gap 2028 | SRS gap 2028 | Main market |','|---|---|---|---|---|---|---|---|']
mk={'MSFT':'None needed (self-funded); leases','AMZN':'IG bonds (AA)','GOOGL':'IG bonds (AA+)','META':'IG bonds + off-balance-sheet JVs (Hyperion, El Paso)','ORCL':'IG/BBB bonds, customer prepayments, vendor finance','xAI/SPCX':'Equity (IPO proceeds) + GPU-backed SPVs','CRWV':'Customer-backed term loans, HY, GPU ABS','NBIS':'Prepayments + IG asset-backed'}
G=defaultdict(float)
for r in rows:
    k,g7,g8,sg7,sg8,a7,a8,t7,t8,s7,s8,c7,c8,f7,f8,us=r
    fg.append(f"| {k} | {f7:,.0f} | {t7-f7:+,.0f} | {s7-f7:+,.0f} | {f8:,.0f} | {t8-f8:+,.0f} | {s8-f8:+,.0f} | {mk[k]} |")
    G['m7']+=max(t7-f7,0); G['m8']+=max(t8-f8,0); G['s7']+=max(s7-f7,0); G['s8']+=max(s8-f8,0)
fg.append(f"| **Sum of positive gaps** | | **{G['m7']:,.0f}** | {G['s7']:,.0f} | | **{G['m8']:,.0f}** | {G['s8']:,.0f} | |")
FUND='\n'.join(fg)
# industry AI capex
ai7=sum(r[5] for r in rows)+OTH[0]*OTH[1]; ai8=sum(r[6] for r in rows)+OTH[2]*OTH[3]
gw7=T['g7']+OTH[0]-0.4; gw8=T['g8']+OTH[2]-0.3
us7=sum(r[1]*r[15] for r in rows)+OTH[0]*.55-0.4; us8=sum(r[2]*r[15] for r in rows)+OTH[2]*.55-0.3
# ---------- states ----------
UNTR=OrderedDict([('TX',(1.0,0.8)),('VA',(1.6,1.6)),('GA',(1.0,1.0)),('AZ',(0.9,0.9)),('OH',(0.6,0.5)),('IN',(0.4,0.4)),('PA',(0.3,0.3)),('MS',(0.2,0.2)),('OK',(0.1,0.1)),('WV',(0,0)),('Other',(5.0,5.2))])
SRS=OrderedDict([('TX',(9.54,14.17,4.568)),('VA',(2.73,2.20,5.442)),('OH',(1.28,2.43,3.52)),('GA',(1.14,1.51,2.331)),('AZ',(0.82,1.82,1.845)),('MS',(3.29,0.87,1.699)),('PA',(0.69,1.49,0.209)),('IN',(0.65,1.24,1.344)),('OK',(0.50,1.25,0.317)),('WV',(0.15,0.93,0)),('Other',(10.53,11.43,11.73))])
tr=defaultdict(lambda:[0,0,0]); top=defaultdict(list)
for s in S:
    st=s[0] if s[0] in SRS else 'Other'
    tr[st][0]+=s[5]/1000; tr[st][1]+=s[6]/1000; tr[st][2]+=1
    if s[5]+s[6]>0: top[s[0]].append((s[5]+s[6],s[1],s[5],s[6]))
st=['| State | Tracked sites: 2027 / 2028 adds | Existing-campus allowance 27 / 28 | **My 2027 add** | SRS 2027 | **My 2028 add** | SRS 2028 | My cum. 27-28 vs SRS |','|---|---|---|---|---|---|---|---|']
TT=defaultdict(float)
for k,(s7,s8,base) in SRS.items():
    t7,t8,n=tr[k]; u7,u8=UNTR[k]; m7=t7+u7; m8=t8+u8
    st.append(f"| {k} | {t7:.2f} / {t8:.2f} | {u7:.1f} / {u8:.1f} | **{m7:.1f}** | {s7:.1f} | **{m8:.1f}** | {s8:.1f} | {m7+m8-s7-s8:+.1f} |")
    for a,b in (('t7',t7),('t8',t8),('u7',u7),('u8',u8),('m7',m7),('m8',m8),('s7',s7),('s8',s8)): TT[a]+=b
st.append(f"| **US total** | {TT['t7']:.1f} / {TT['t8']:.1f} | {TT['u7']:.1f} / {TT['u8']:.1f} | **{TT['m7']:.1f}** | {TT['s7']:.1f} | **{TT['m8']:.1f}** | {TT['s8']:.1f} | {TT['m7']+TT['m8']-TT['s7']-TT['s8']:+.1f} |")
STATE='\n'.join(st)
# other-state detail (tracked only)
od=defaultdict(lambda:[0,0])
for s in S:
    if s[0] not in SRS: od[s[0]][0]+=s[5]/1000; od[s[0]][1]+=s[6]/1000
OTHD=', '.join(f"{k} {v[0]:.2f}/{v[1]:.2f}" for k,v in sorted(od.items(),key=lambda x:-(x[1][0]+x[1][1])))
# site table
order=['TX','OH','PA','MI','IN','MS','TN','OK','AZ','LA','AL','MN','WI','ND','AR','GA','NC','VA','KY','WV','WY','NY','MO','SC','IL','NM','FL']
sl=['| State | Site | Capacity user | Tracker MW (basis) | 2027 add (IT MW) | 2028 add (IT MW) | Why (key datapoint) |','|---|---|---|---|---|---|---|']
for stt in order:
    for s in S:
        if s[0]!=stt: continue
        mw='n/d' if s[3] is None else f"{s[3]:,.0f} ({s[4]})"
        sl.append(f"| {s[0]} | {s[1]} | {s[2]} | {mw} | {s[5]:,} | {s[6]:,} | {s[7]} |")
SITES='\n'.join(sl)
if __name__=='__main__':
    print(COMP); print(); print(FUND); print(); print(f"industry AI capex 27 {ai7:,.0f} 28 {ai8:,.0f}; GW {gw7:.1f} {gw8:.1f}; US(company-implied) {us7:.1f} {us8:.1f}")
    for r in rows: print(r[0],'AIcapex',round(r[5]),round(r[6]),'tot',r[7],r[8])
    print(); print(STATE); print(); print(OTHD)

import json,os
W='/tmp/claude-0/-home-user-Claude/b413506f-b7be-5745-bccd-1f107e632235/scratchpad/qr_t2d'
R='Revenue & guidance'
SEG_IND={"section":"Segments","label":r"(?!(Total|Segment Total|PF Total)).*","level":1}
OPX_IND={"section":"Operating expenses","label":r"(?!.*(Total|Operating Expense|OPEX|Opex)).*","level":1}
JUNK=["Assumed Renewal Rate","LTM S&M","LTM PF S&M","Total Billings/PF S&M","PF S&M/Total Billings"]
def g(col,label,text,src,after=None,section=R,kind='gd'):
    r={"section":section,"kind":kind,"label":label,"v":{col:text},"src":src}
    if after: r["after"]=after
    return r
S={}
def add(t,notes,rows,hide=None,extra=None,ind=None):
    d={"notes":notes,"rows":rows,"hide":(hide or [])+JUNK,"indent":[SEG_IND,OPX_IND]+(ind or [])}
    if extra: d.update(extra)
    S[t]=d
add('SHOP',"No reporting change (merchant cash advance accounting change gave a temporary FCF lift). Q3 rev ~$3.7B (+32%), GMV $119B (+30% cc), GM 47.6%, FCF $816M (22%). Q4 guide: rev growth low-30s, GP $ growth high-20s, opex 29-30% of rev, FCF margin in line with 4Q25. No FY guide. ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: rev growth low-30s % (<1pt FX headwind); GP $ growth high-20s %; opex 29-30% of rev; FCF margin ~in line with 4Q25','Shopify Q3 26 call, 3-Nov-26')])
add('SITM',"Renesas Timing Products (TPD) consolidated from 1-Jul-26: Q3 TPD $86.3M shown separately this quarter only; combined basis from Q4. Q3 rev $298.7M (+257% y/y; ex-TPD $212.4M), GM 70.7%, OM 43%, EPS $4.01. Q4 guide rev $331-341M, GM ~70% +/-1pt, EPS ~$4.76. 3-for-1 split, split-adjusted trading from 7-Dec-26 (model and VA EPS are pre-split). ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $331-341M; GM ~70% +/-1pt; opex ~flat q/q; EPS ~$4.76 at mid (pre-split)','SiTime Q3 26 call, 4-Nov-26'),
  {"section":"Segments","kind":"main","label":"Timing Products Division (TPD, acquired)","v":{"3Q26":"86.3"},"src":"SiTime Q3 26 call (4-Nov-26): TPD $86.3M; ex-TPD $212.4M"}])
add('SMCI',"No segment change; two-class EPS from the mandatory convertible preferred (~$75M/qtr dividend). Q1 FY27 rev $19.9B (incl. $2.3B catch-up), GM 12.8%, OM 10.9%, EPS $1.81, FCF -$481M; top customer 44% of rev. Q2 guide rev $19.5-21.5B, GM 12-12.5%, EPS $1.66-1.90. FY27 raised to $72-82B (from $65-72B), GM 11.8-12.2%. ",
 [g('1Q27','Next-qtr guide (mgmt)','2Q27: rev $19.5-21.5B; GM 12-12.5%; non-GAAP EPS $1.66-1.90; capex $70-80M','Supermicro Q1 FY27 call, 3-Nov-26'),
  g('1Q27','FY guide (mgmt)','FY27: rev $72-82B (raised from $65-72B); GM 11.8-12.2%; AI 70-80% of rev','Supermicro Q1 FY27 call, 3-Nov-26')])
add('SMTC',"No recast; cellular modules held for sale (close expected 4Q FY27, included in guide). Q3 FY27 rev $423M (+58% y/y), adj GM 59.3%, OM 33.0%, EPS $1.17; data center $145M. Q4 (14-week) guide rev $480M +/-$5M, GM 58.9%, EPS $1.33 +/-$0.03. FY27 data center ~$520M, FY28 >$1B. ",
 [g('3Q27','Next-qtr guide (mgmt)','4Q27 (14 wks): rev $480M +/-$5M; adj GM 58.9% +/-50bp; opex $123M +/-$2M; EPS $1.33 +/-$0.03','Semtech Q3 FY27 call, 23-Nov-26'),
  g('3Q27','FY guide (mgmt)','FY27 data center ~$520M (>2.3x FY26); FY28 data center >$1B','Semtech Q3 FY27 call, 23-Nov-26')],hide=["27%"])
add('SNDK',"No recast (data center / edge / consumer). 8-for-1 split effective 20-Nov-26: model EPS is pre-split, VA EPS lines scaled x8 to match. The connector cut 126 of 197 rows, so segments are not in this read. Q1 FY27 rev $11.0B (DC $4.8B, edge $5.8B, consumer $397M), GM 85.1%, OM 80.4%, EPS $49.51, adj FCF $5.7B. Q2 guide rev $12.2-12.6B, GM 84.5-85.5%, EPS $55-57 pre-split ($6.88-7.13 split-adj). ",
 [g('1Q27','Next-qtr guide (mgmt)','2Q27: rev $12.2-12.6B; GM 84.5-85.5%; EPS $55-57 pre-split ($6.88-7.13 split-adjusted)','Sandisk Q1 FY27 call, 29-Oct-26')]+
 [{"section":"Segments","kind":"main","label":n,"v":{"1Q27":v},"src":"Sandisk Q1 FY27 call (29-Oct-26)"} for n,v in (("Data center","4,800"),("Edge","5,800"),("Consumer","397"))])
add('SNOW',"No recast (Observe ~1pt of FY growth). Q3 FY27 not yet reported as of 2-Dec-26. Q2 FY27 product rev $1.49B (+37%), OM 15%, NRR 126%, RPO $9B. Q3 guide product rev $1.588-1.593B, OM 15.5%. FY27 product rev $6.07B (+36%), product GM 74%, OM 14.5%, adj FCF 23%. ",
 [g('2Q27','Next-qtr guide (mgmt)','3Q27: product rev $1.588-1.593B (+37-38%); non-GAAP OM 15.5%','Snowflake Q2 FY27 call, 2-Sep-26'),
  g('2Q27','FY guide (mgmt)','FY27: product rev $6.07B (+36%); product GM 74%; OM 14.5% (from 13.5%); adj FCF margin 23%','Snowflake Q2 FY27 call, 2-Sep-26')],hide=["68.0%"])
add('SOI_FP',"Half-year model: columns are H1 (shown as 2Q) and H2 (shown as 4Q) of the March fiscal year; units EUR M. Model not rolled for H1 FY27 (reported 18-Nov-26). Tool useful life extended 8->10 yrs from FY27 (lower D&A). H1 FY27 rev EUR317M (+39% organic), GP EUR106M (33%), current OI EUR35M (11%), NI EUR30M, FCF EUR236M. FY27 guide rev ~+40% organic, GM slightly >30%, FCF ~EUR25M, Photonics-SOI >$300M. ",
 [g('2Q27','Reported H1 FY27','Rev EUR317M (+39% organic; Q2 EUR204M +50%); GP EUR106M (33%); current OI EUR35M (11%); current NI EUR30M; FCF EUR236M (EUR150M ex down payments); net cash EUR169M','Soitec H1 FY27 call, 18-Nov-26'),
  g('2Q27','FY guide (mgmt)','FY27: rev ~+40% organic; GM slightly >30%; FCF ~EUR25M; Photonics-SOI >$300M; Q3 rev ~+40% organic','Soitec H1 FY27 call, 18-Nov-26')])
add('STM',"New organization and reportable segments from 1-Jan-27 (no recast figures yet). Q3 rev $3.76B, GM 37.3%, non-GAAP OM 11.4%, EPS $0.37, FCF $351M; book-to-bill >2. Q4 guide rev $4.15B +/-350bp, GM ~39% +/-200bp; FY26 rev ~$14.5B, GM ~36.4%. ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $4.15B +/-350bp; GM ~39% +/-200bp; non-GAAP opex ~$1.035B','STMicro Q3 26 call, 29-Oct-26'),
  g('3Q26','FY guide (mgmt)','FY26: rev ~$14.5B (+22.8%); GM ~36.4%; opex slightly >$3.8B. 1Q27 rev and GM at least at consensus. DC ~$1.3B 2026, >$2B 2027','STMicro Q3 26 call, 29-Oct-26')])
add('STX',"No recast. Model label 'Total Revenue (LT:3-6% growth)' shortened in the read so it is treated as the revenue line. Q1 FY27 rev $4.2B (+61% y/y), GM 57.8%, OM 50.7%, EPS $7.68, FCF $1.5B. Q2 guide rev $4.8B +/-$100M, OM 50-55%, EPS $9.20 +/-$0.20. ",
 [g('1Q27','Next-qtr guide (mgmt)','2Q27: rev $4.8B +/-$100M; opex ~$300M; OM 50-55%; EPS $9.20 +/-$0.20','Seagate Q1 FY27 call, 27-Oct-26'),
  g('1Q27','FY guide (mgmt)','FY27: rev growth to meaningfully outpace FY26; GM up each qtr; capex 4-6% of rev; HAMR ~50% of NL EB exiting CY26','Seagate Q1 FY27 call, 27-Oct-26')])
add('3436_JT',"Claude-template model (header rewritten in the read); units JPY bn. Model not rolled since 1Q26 (2Q and 3Q 2026 reported). FST deconsolidated 30-Sep-26 (equity method; out of forecasts from Q4). Q3 sales Y117.5bn, OP Y2.0bn, NP Y5.4bn; 9M sales Y332.5bn, OP -Y4.4bn. FY26 forecast sales Y439.5bn, OP -Y3.3bn; Q4 (ex-FST) ~Y107bn, OP ~Y1bn. The connector cut 394 rows of the tab. ",
 [g('2Q26','Reported 2Q26','Sales ~Y113.6bn (VA reported 113.6); OP ~-Y1.1bn (derived from Q3 call)','Sumco Q3 26 call, 11-Nov-26'),
  g('3Q26','Reported 3Q26','Sales Y117.5bn; OP Y2.0bn; ordinary Y2.3bn; NP Y5.4bn; FST deconsolidated 30-Sep','Sumco Q3 26 call, 11-Nov-26'),
  g('3Q26','Next-qtr guide (mgmt)','4Q26 (ex-FST): sales ~Y107bn; OP ~Y1bn; ordinary ~Y4.5bn; NP ~Y4bn. FY26: sales Y439.5bn, OP -Y3.3bn, NP -Y3.4bn','Sumco Q3 26 call / report, 11-Nov-26')],
 ind=[{"section":R,"label":r"Net sales.*","level":1}])
add('6976_JT',"Claude-template model (header rewritten in the read); units JPY bn. Model not rolled for 2Q FY27 (reported 5-Nov-26). Integrated Modules & Devices folded into Others from H1 FY27 (old line hidden). 2Q sales Y112.1bn (+20.8% y/y): Capacitors 83.3, Inductors 18.8, Others 10.0; OP Y13.4bn. FY27 raised: sales Y436.0bn, OP Y54.0bn, NP Y35.0bn, EPS Y260.51. 3Q guide sales 0% to +4% q/q. Model estimate EPS cells look broken ($0.06). ",
 [g('2Q27','Reported 2Q27','Sales Y112.1bn (+20.8% y/y, +19.4% q/q): Capacitors 83.3, Inductors 18.8, Others 10.0; OP Y13.4bn (11.9%); NP Y5.6bn','Taiyo Yuden 2Q FY27 slides, 5-Nov-26'),
  g('2Q27','FY guide (mgmt)','FY27 (Mar-27) raised: sales Y436.0bn (from 424.0); OP Y54.0bn (from 45.0); NP Y35.0bn (from 29.0); EPS Y260.51. 3Q: sales 0% to +4% q/q','Taiyo Yuden 2Q FY27 slides / report, 5-Nov-26')],
 hide=["Net sales - Integrated modules & devices"],ind=[{"section":R,"label":r"Net sales.*","level":1}])
add('TCS',"No recast; new KPI annualized AI revenue $3.1B (>10% of rev). Q2 FY27 rev $7,642M (+2.8% y/y cc, +0.5% q/q cc), OM 24%, TCV $9.6B, headcount 598,056. No guidance; MHP acquisition ~50bp margin hit in H2. VA lines not added (model already carries USD and INR consensus). ",
 [g('2Q27','Outlook (mgmt)','No guidance. AI annualized rev $3.1B; MHP deal ~50bp H2 margin hit; LT margin 26-28%','TCS Q2 FY27 call, 8-Oct-26')])
add('TEL',"Model not rolled for 4Q FY26 (reported 28-Oct-26). The connector cut the segment rows. Q4 sales $5.3B (+13% organic), adj OM 22.1%, adj EPS $3.14, FCF $1.2B, orders $6.1B. FY26 sales ~$20B, EPS $11.52. Q1 FY27 guide sales $5.35B, EPS ~$3.30; FY27 double-digit organic growth. ",
 [g('4Q26','Reported 4Q26','Sales $5.3B (+13% organic; Industrial +20%, Transportation +7% org); adj OM 22.1%; adj EPS $3.14; FCF $1.2B; orders $6.1B (B2B 1.14)','TE Connectivity Q4 FY26 call, 28-Oct-26'),
  g('4Q26','Next-qtr guide (mgmt)','1Q27: sales ~$5.35B (+15%); adj EPS ~$3.30. FY27: double-digit organic growth (similar to FY26 12%)','TE Connectivity Q4 FY26 call, 28-Oct-26')])
add('TER',"No recast (MultiLane JV now in Product Test). Q3 rev >$1.3B (+70%), Semi Test >$1B, GM 59.1%, OM 31.6%, EPS $2.29. Q4 guide rev $1.25-1.35B, GM 57.5-58.5%, OM 28-30%, EPS $1.95-2.25. ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $1.25-1.35B; GM 57.5-58.5%; opex 28.5-29.5% of sales; OM 28-30%; EPS $1.95-2.25','Teradyne Q3 26 call, 28-Oct-26')])
add('8035_JT',"No recast; 5:1 split effective 1-Oct-26. Units JPY bn. Q2 FY27 sales Y935.0bn, GM 47.8%, OP Y295.3bn (31.6%), NP Y212.5bn. FY27 guide sales Y3,700bn, GP Y1,772bn, OP Y1,169bn; H2 sales >Y2tn. WFE ~$160bn CY26, >$210bn CY27. ",
 [g('2Q27','FY guide (mgmt)','FY27 (Mar-27): sales Y3,700bn; GP Y1,772bn; OP Y1,169bn; H2 sales >Y2tn, H2 GM +1pt vs H1. WFE ~$160bn CY26, >$210bn CY27','Tokyo Electron Q2 FY27 call, 30-Oct-26')])
add('TSEM',"No recast; SiPho revenue disclosed (~$240M in Q3). Q3 rev $526M (+33% y/y), OP $127M, EPS $1.05. Q4 guide ~$600M mid; FY26 ~$2B; Q1 27 >$2.4B annual run-rate. New LT model $3.6B rev, 45% GM, 38% OM. ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: rev ~$600M at mid; SiPho exit run-rate >$1.1B; FY26 ~$2B; 1Q27 >$2.4B run-rate','Tower Q3 26 call, 2-Nov-26')],hide=["10.4%"])
add('TTMI',"No recast; Epiq and Swiss Tech Group closed (in guide), Ophir Optics pending. Q3 rev $1.2B (+60%; DCN 41%), GM 24.8%, OM 17.4%, EPS $1.46. Q4 guide $1.42-1.44B, EPS $1.77-1.83. FY26 $4.47-4.49B, EPS $4.97-5.03. Prelim FY27 $6.5-6.75B, EPS $8.10-8.90. ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: sales $1.42-1.44B; EPS $1.77-1.83 (DCN ~49%, A&D ~31%)','TTM Q3 26 call, 22-Oct-26'),
  g('3Q26','FY guide (mgmt)','FY26: sales $4.47-4.49B, EPS $4.97-5.03. FY27 prelim: sales $6.5-6.75B, EPS $8.10-8.90, GM and EBITDA margin +>200bp','TTM Q3 26 call, 22-Oct-26')])
add('TXN',"No recast. Q3 rev $6.1B (+28% y/y), GM 64%, OM 47%, EPS $2.62. Q4 guide rev $5.8-6.3B, EPS $2.45-2.79. 2026 capex $2-3B. ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $5.8-6.3B; EPS $2.45-2.79; tax ~13%','TI Q3 26 call, 21-Oct-26')])
add('VRT',"Orders no longer disclosed (Q3 orders >100% organic). Q3 sales ~$4.3B (+61%), adj OM 25.2%, adj EPS $2.21, adj FCF $652M. Q4 guide sales ~$4.4B, OM 25.8%, EPS $2.25. FY26 raised: sales $14.65B, OM 24%, EPS $7.15, FCF $2.7B. ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: sales ~$4.4B (+53%); adj OM 25.8%; adj EPS $2.25','Vertiv Q3 26 call, 28-Oct-26'),
  g('3Q26','FY guide (mgmt)','FY26 (raised): sales $14.65B; adj OM 24%; adj EPS $7.15; adj FCF $2.7B','Vertiv Q3 26 call, 28-Oct-26')])
add('VST',"Model not rolled for 3Q26 (reported 6-Nov-26). Cogentrix closed 30-Oct. Q3 adj EBITDA $2.378B (Generation $2.280B, Retail ~$98M). 2026 adj EBITDA $7.1-7.5B, FCFbG $4.3-4.7B; 2027 initial adj EBITDA $7.7-8.5B, FCFbG $4.3-5.1B. ",
 [g('3Q26','Reported 3Q26','Adj EBITDA $2.378B (Generation $2.280B, Retail ~$98M); YTD ~$5.639B','Vistra Q3 26 call, 6-Nov-26'),
  g('3Q26','FY guide (mgmt)','2026: adj EBITDA $7.1-7.5B, FCFbG $4.3-4.7B (narrowed). 2027: adj EBITDA $7.7-8.5B, FCFbG $4.3-5.1B','Vistra Q3 26 call, 6-Nov-26')])
add('WDC',"No recast. The connector cut the segment rows. Q1 FY27 rev $4.4B (Cloud $3.9B), GM 58.1%, OM 49.1%, EPS $4.64, FCF $1.4B. Q2 guide rev $5.1B +/-$100M, GM 60-61%, EPS $5.80 +/-$0.20. ",
 [g('1Q27','Next-qtr guide (mgmt)','2Q27: rev $5.1B +/-$100M; GM 60-61%; opex $400-410M; EPS $5.80 +/-$0.20','Western Digital Q1 FY27 call, 22-Oct-26')]+
 [{"section":"Segments","kind":"main","label":n,"v":{"1Q27":v},"src":"Western Digital Q1 FY27 call (22-Oct-26)"} for n,v in (("Cloud","3,900"),("Client","320"),("Consumer","193"))])
add('3231_TT',"No recast. Units TWD M. Q3 rev NT$1,149,090M (+102% y/y), GM 5.90%, OM 4.24%, EPS NT$5.74; 1-3Q26 AI 80% of rev. No guidance. ",
 [g('3Q26','Reported 3Q26','Rev NT$1,149,090M (+28.3% q/q, +102.4% y/y); GM 5.90%; OI NT$48,672M (4.24%); EPS NT$5.74','Wistron Q3 26 slides, 12-Nov-26')])
add('WOLF',"STALE MODEL: last saved May-2024 (labelled Cree Inc), last reported 3Q FY24, before the Chapter 11 restructuring; history and estimates are on the old equity. Latest: Q1 FY27 rev $155M (Power ~$117M, Materials ~$38M), adj GM -12.8%, adj EBITDA -$55M; Q2 guide rev $155-175M, opex $65-69M. VA lines not added (old share base). Needs a new model. ",[])
add('WPRO',"No recast (Mindsprint 1 month). Model label for total revenue shortened in the read. IT services revenue (the guided line) sits in Segments. Q2 FY27 IT services rev $2.61B (+0.6% y/y cc), OM 16.5%, EPS INR 3.23. Q3 guide $2.571-2.625B (-1.5% to +0.5% cc q/q). VA lines not added (VA is INR; model is USD). ",
 [g('2Q27','Next-qtr guide (mgmt)','3Q27: IT services rev $2.571-2.625B (-1.5% to +0.5% cc q/q)','Wipro Q2 FY27 call, 15-Oct-26')])
add('ZS',"Model not rolled for 1Q27 (Oct-26 qtr). 23-Nov-26: CrowdStrike agreed to acquire Zscaler (~$43.9B; 1.135 CRWD shares per ZS share, ~$260/sh; close expected 2H CRWD FY28). Q1 FY27 reported rev $949.3M, EPS $1.23 (VA). FY27 guide (Sep-26): ARR $4.396-4.426B, rev $3.908-3.938B, OP $924-932M, EPS $4.86-4.90. ",
 [g('1Q27','Reported 1Q27','Rev $949.3M; EPS $1.23 (Visible Alpha reported)','Visible Alpha reported values via SRS Snowflake, pulled 2-Dec-26'),
  g('1Q27','Corporate action','CrowdStrike to acquire Zscaler, ~$43.9B all-stock (1.135x; ~$260.41/sh); close 2H CRWD FY28','CrowdStrike Q3 FY27 / M&A call, 23-Nov-26')])
for t,d in S.items():
    json.dump(d,open(f'{W}/supplements/{t}.json','w'),indent=1)
print(len(S),'supplements')

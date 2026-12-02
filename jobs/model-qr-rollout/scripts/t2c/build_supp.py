import json,os
W='/tmp/claude-0/-home-user-Claude/b413506f-b7be-5745-bccd-1f107e632235/scratchpad/qr_t2c'
R='Revenue & guidance'
SEG_IND={"section":"Segments","label":r"(?!(Total|Segment Total|PF Total)).*","level":1}
OPX_IND={"section":"Operating expenses","label":r"(?!.*(Total|Operating Expense|OPEX)).*","level":1}
def g(col,label,text,src,after=None,section=R,kind='gd'):
    r={"section":section,"kind":kind,"label":label,"v":{col:text},"src":src}
    if after: r["after"]=after
    return r
S={}
def add(t,notes,rows,hide=None,extra=None,ind=None):
    d={"notes":notes,"rows":rows,"hide":hide or [],"indent":[SEG_IND,OPX_IND]+(ind or [])}
    if extra: d.update(extra)
    S[t]=d
add('LITE',"No reporting change. Q2 FY27 guide rev $1.575-1.625B, non-GAAP OM 45-46%, EPS $5.90-6.20 (model 2Q27E $1,737M sits above the range). Marvell and Lumentum to combine (announced 2-Nov-26, all-stock; approvals targeted by end CY27). ",
 [g('1Q27','Next-qtr guide (mgmt)','2Q27: rev $1.575-1.625B (~+$350M q/q); non-GAAP OM 45-46%; EPS $5.90-6.20; no FY guide','Lumentum Q1 FY27 8-K, 2-Nov-26'),
  g('1Q27','Corporate (mgmt)','Marvell and Lumentum to combine (all-stock); regulatory approvals targeted by end CY27','Marvell / Lumentum merger deck, 2-Nov-26')])
add('MDB',"Rolled to 3Q27 from the 1-Dec-26 release (model flagged 1Q27/2Q27 as estimates though they equal reported). No reporting change. Q4 FY27 guide rev $814-819M, op inc $171.7-175.7M, EPS $1.75-1.79; FY27 raised to rev $3.055-3.060B, EPS $6.64-6.68. ",
 [g('3Q27','Next-qtr guide (mgmt)','4Q27: rev $814-819M; non-GAAP op inc $171.7-175.7M; EPS $1.75-1.79','MongoDB Q3 FY27 8-K, 1-Dec-26'),
  g('3Q27','FY guide (mgmt)','FY27 (raised): rev $3.055-3.060B; non-GAAP op inc $641.7-645.7M; EPS $6.64-6.68','MongoDB Q3 FY27 8-K, 1-Dec-26'),
  g('3Q27','Reported 3Q27 (mgmt)','Atlas +29% y/y (~77% of rev); customers 71,900+; FCF $169.2M','MongoDB Q3 FY27 8-K, 1-Dec-26')],
 extra={"roll":{"last_reported":"3Q27","src":"MongoDB Q3 FY27 8-K (1-Dec-26)","actuals":[
  {"label":"Total Revenue","v":{"3Q27":"781.7"}},{"label":"Subscription Revenue","v":{"3Q27":"757.7"}},{"label":"Services Revenue","v":{"3Q27":"24.0"}},
  {"label":"PF Gross Profit","v":{"3Q27":"583.0"}},{"label":"PF Operating Income","v":{"3Q27":"161.0"}},{"label":"PF Net Income","v":{"3Q27":"143.7"}},
  {"label":"PF Diluted EPS","v":{"3Q27":"$1.68"}},{"label":"Net Cash Flow from Operations","v":{"3Q27":"173.7"}},{"label":"FCF","v":{"3Q27":"169.2"}}]}})
add('MKSI',"No reporting change. Q4 guide rev $1,490M +/-$40M, GM 47.5% +/-1pt, non-GAAP opex $288M, EPS $5.00 +/-$0.38 (model 4Q26E EPS $4.35 sits below the range). The QR tab carries no segment block. ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $1,490M +/-$40M; GM 47.5% +/-1pt; non-GAAP opex $288M +/-$5M; EPS $5.00 +/-$0.38; adj EBITDA $461M +/-$29M (ex Ophir Optics sale)','MKS Q3 26 8-K, 4-Nov-26'),
  g('3Q26','Reported 3Q26 segments (mgmt)','Semiconductor $638M (+54% y/y); Electronics & Packaging +43% y/y; adj EBITDA $434M','MKS Q3 26 8-K, 4-Nov-26')])
add('MPWR',"No reporting change. Q4 guide rev $1,315-1,385M, non-GAAP GM 55.5-56.1%, opex $216.8-220.8M; no EPS guide. ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $1,315-1,385M; non-GAAP GM 55.5-56.1%; non-GAAP opex $216.8-220.8M; 48.9-49.3M shares','MPS Q3 26 8-K, 29-Oct-26'),
  g('3Q26','Capacity (mgmt)','$8B revenue capacity by 2H27, on the way to $10B; buyback authorization $1B','MPS Q3 26 8-K, 29-Oct-26')])
add('MRVL',"Rolled to 3Q27 from the 1-Dec-26 release. Two reported end markets (Data center; Communications & other); model sub-lines (custom, storage, carrier, enterprise, consumer, auto) are SRS estimates. Q4 FY27 guide rev $3.9B +/-5%, GM 59-60%, EPS $1.47 +/-$0.09. Lumentum combination targeted to close by end CY27. ",
 [g('3Q27','Next-qtr guide (mgmt)','4Q27: rev $3,900M +/-5%; non-GAAP GM 59-60%; opex ~$760M; EPS $1.47 +/-$0.09; DC to more than double y/y','Marvell Q3 FY27 8-K, 1-Dec-26'),
  g('3Q27','Multi-year (mgmt)','FY28 outlook raised again (no figure); FY31 combined (with Lumentum) EPS >$35 vs >$30 standalone; close targeted end CY27','Marvell Q3 FY27 8-K, 1-Dec-26')],
 extra={"roll":{"last_reported":"3Q27","src":"Marvell Q3 FY27 8-K (1-Dec-26)","actuals":[
  {"label":r"Total Revenue \(LT 15% - 20%\)","v":{"3Q27":"3,155"}},{"label":"Net revenue","v":{"3Q27":"3155"}},{"label":"Datacenter","v":{"3Q27":"2,650"}},
  {"label":"Communications & other","v":{"3Q27":"505"}},{"label":"PF Gross Profit","v":{"3Q27":"1,843"}},{"label":"Total PF Operating Expenses","v":{"3Q27":"659.7"}},
  {"label":r"PF Operating Profit \(LT 38-40%\)","v":{"3Q27":"1,183"}},{"label":"PF Diluted EPS","v":{"3Q27":"$1.11"}},{"label":"Diluted Shares","v":{"3Q27":"922"}},
  {"label":"Net Cash flow from Operations","v":{"3Q27":"775.5"}}]}})
add('MTSI',"Model not rolled since 3Q FY24 (Jun-24 quarter); FY24-FY26 and 4Q24-4Q26 reported since. Latest: Q4 FY26 (to 2-Oct-26) rev $424.8M (+62.7%), non-GAAP GM 61.3%, OM 38.2%, EPS $2.09; FY26 rev $1,327.6M, EPS $5.60. Q1 FY27 guide rev $450-460M, GM 62-63%, EPS $2.21-2.29. ",
 [g('3Q24','Latest reported (mgmt)','4Q FY26 (to 2-Oct-26): rev $424.8M (+62.7% y/y); non-GAAP GM 61.3%; OM 38.2%; EPS $2.09. FY26: rev $1,327.6M (+37.3%); EPS $5.60','MACOM Q4 FY26 8-K, 5-Nov-26'),
  g('3Q24','Next-qtr guide (mgmt)','1Q FY27: rev $450-460M; adj GM 62-63%; EPS $2.21-2.29 (6% tax, 79.0M shares)','MACOM Q4 FY26 8-K, 5-Nov-26')])
add('2408_TT',"No reporting change. Q3 GM 85.7%, OM 80%, EPS NT$25.4; ASP +>60% q/q, bits down MSD. No numeric guide: Q4 ASP may improve gradually; bits flat until new-fab output 2H27; 2026 capex NT$69.7B. ",
 [g('3Q26','Outlook (mgmt)','4Q26: ASP may improve gradually; bits flat for several quarters until new fab 2H27; 2026 bits +high teens; 2027 tight; capex 2026 NT$69.7B; LTA coverage 50-70%; AI/server >20% of rev','Nanya Q3 26 call, 12-Oct-26')])
add('NET',"No recast (restructuring for agentic AI-first operating model excluded from non-GAAP). Q4 guide rev $845-846M, op inc $156-157M, EPS $0.43; FY26 rev $2,963-2,964M, EPS $1.35. Model 4Q26E rev $786.6M is well below the guide (stale). ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $845.0-846.0M; non-GAAP op inc $156-157M; EPS $0.43','Cloudflare Q3 26 8-K, 5-Nov-26'),
  g('3Q26','FY guide (mgmt)','FY26: rev $2,963-2,964M; non-GAAP op inc $462-463M; EPS $1.35','Cloudflare Q3 26 8-K, 5-Nov-26')])
add('3110_JT',"No segment change (5:1 split 1-Jul-26). FY (Mar-27) forecast raised: sales Y143.0bn (was 141.0), OP Y34.0bn (was 30.0), NP Y24.0bn (was 20.0). The QR tab carries no segment block. ",
 [g('2Q27','FY guide (mgmt)','FY (Mar-27) raised: sales Y143,000M (was 141,000); OP Y34,000M (was 30,000); NP Y24,000M (was 20,000); DPS Y37','Nittobo 2Q FY26 slides, 5-Nov-26'),
  g('2Q27','Electronic Materials (mgmt)','2Q sales Y19,500M; 1H sales Y37,600M, OP Y14,700M; FY forecast sales Y80,200M, OP Y31,900M','Nittobo 2Q FY26 slides, 5-Nov-26')])
add('NOW',"No new revenue lines; prior periods adjusted for the 5:1 split and non-GAAP NI now excludes strategic-investment gains/losses. Header carried stray template labels (fixed in the read). Q4 guide subscription $4,245-4,255M, cRPO +18.5%, OM 32%; FY26 subscription $15,780-15,790M, OM 31.5%, FCF 36%. ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: subscription rev $4,245-4,255M (+22.5-23%); cRPO +18.5%; non-GAAP OM 32%; 1.05B shares','ServiceNow Q3 26 8-K, 28-Oct-26'),
  g('3Q26','FY guide (mgmt)','FY26: subscription rev $15,780-15,790M (+22.5%); sub GM 81%; OM 31.5%; FCF margin 36%; AI ACV target $1.7B','ServiceNow Q3 26 8-K, 28-Oct-26')])
add('NTAP',"Rolled to 2Q27 from the 1-Dec-26 release. No recast. Q3 FY27 guide rev $2,250-2,400M, GM 65.4-66.4%, OM 31-32%, EPS $2.85-2.95; FY27 raised to rev $8,925-9,175M, EPS $11.10-11.40. Model file v111 (newer than v109 in the index). ",
 [g('2Q27','Next-qtr guide (mgmt)','3Q27: rev $2,250-2,400M; non-GAAP GM 65.4-66.4%; OM 31-32%; EPS $2.85-2.95','NetApp Q2 FY27 8-K, 1-Dec-26'),
  g('2Q27','FY guide (mgmt)','FY27 (raised): rev $8,925-9,175M; GM 66.7-67.7%; OM 30.8-31.8%; EPS $11.10-11.40','NetApp Q2 FY27 8-K, 1-Dec-26')],
 extra={"roll":{"last_reported":"2Q27","src":"NetApp Q2 FY27 8-K (1-Dec-26)","actuals":[
  {"label":"Total Revenue LT - MSD","v":{"2Q27":"2,300"}},{"label":"Product Revenue","v":{"2Q27":"1,311"}},{"label":"Services","v":{"2Q27":"989"}},
  {"label":"Public Cloud Segment Net Rev","v":{"2Q27":"204"}},{"label":"Hybrid Cloud Segment Net Revenues","v":{"2Q27":"2,096"}},
  {"label":"All Flash Array Business quarterly","v":{"2Q27":"1,483"}},{"label":"Billings","v":{"2Q27":"2,292"}},{"label":"PF Gross Profit","v":{"2Q27":"1,529"}},
  {"label":"PF EBIT","v":{"2Q27":"714"}},{"label":"PF Diluted EPS","v":{"2Q27":"$2.84"}},{"label":"Net Cash flow from Operations","v":{"2Q27":"454"}},{"label":"FCF","v":{"2Q27":"347"}}]}},
 hide=["Q[1-4]"])
add('NXPI',"No recast. Q4 guide rev $3,750-3,950M, GM 58.5-59.5%, OM 36.6-38.3%, EPS $4.14-4.58; model 4Q26E (rev $3,599M, EPS $3.74) is below the range (stale). Model file v95 (newer than v94 in the index). VA has no EPS consensus series for NXPI in the SRS view. ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $3,750 / 3,850 / 3,950M; non-GAAP GM 58.5-59.5%; OM 36.6-38.3%; EPS $4.14 / 4.36 / 4.58','NXP Q3 26 8-K, 27-Oct-26')])
add('ON',"No recast (PSG/AMG/ISG). Q4 guide rev $1,715-1,815M, GM 41.5-43.5%, opex $303-318M, EPS $0.95-1.07. Synaptics deal revised to ~$5.7B cash; Ferric acquisition. VA has no EPS consensus series for ON in the SRS view. ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $1,715-1,815M; non-GAAP GM 41.5-43.5%; opex $303-318M; EPS $0.95-1.07 (392M shares)','onsemi Q3 26 8-K, 2-Nov-26'),
  g('3Q26','Corporate (mgmt)','Synaptics acquisition revised to ~$5.7B cash; Ferric acquisition lifts AI data center 2030 target to >$3B','onsemi Q3 26 8-K, 2-Nov-26')])
add('ONTO',"No recast (27% Rigaku stake closed Aug-26). Q4 guide rev $430-450M, GM 57.7-58.3%, OM 33.5-34.5%, EPS $2.59-2.79; FY26 growth >45%. Model 4Q26E (rev $399.9M, EPS $1.85) is below the range (stale). ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $430-450M; GM 57.7-58.3%; non-GAAP OM 33.5-34.5%; EPS $2.59-2.79; FY26 rev growth >45%; backlog >$1.3B','Onto Q3 26 8-K, 9-Nov-26')])
add('ORCL',"No recast. Q2 FY27 guide rev +30-34%, cloud +65-71%, EPS $1.85-1.93; FY27 rev >= $90B, EPS $8.10, capex $90-95B. Investor Day: FY30 rev $225B+, EPS $21+. Q2 FY27 print 14-Dec-26. ",
 [g('1Q27','Next-qtr guide (mgmt)','2Q27: rev +30-34% (USD); cloud rev +65-71%; EPS $1.85-1.93','Oracle Q1 FY27 call, 10-Sep-26'),
  g('1Q27','FY guide (mgmt)','FY27: rev >= $90B (+34%); EPS $8.10; capex $90-95B (net cash capex <= $70B)','Oracle Q1 FY27 call, 10-Sep-26'),
  g('1Q27','Investor Day (mgmt)','FY30: rev $225B+ (35% CAGR); OM 40%+; EPS $21+; FCF positive 2H FY28, >$30B FY29; RPO $664B','Oracle Investor Day, 28-Oct-26')])
add('P',"No recast (company now Everpure; 1touch acquisition). Q4 FY27 guide rev $1.50-1.52B, op inc $350-360M; FY27 raised to rev $5.20-5.21B (was $5.03-5.07B), op inc $1.08-1.09B. The QR tab has no EPS or cash-flow block. ",
 [g('3Q27','Next-qtr guide (mgmt)','4Q27: rev $1.50-1.52B (+42-43%); non-GAAP op inc $350-360M','Everpure Q3 FY27 8-K, 18-Nov-26'),
  g('3Q27','FY guide (mgmt)','FY27 (raised): rev $5.20-5.21B (was $5.03-5.07B); non-GAAP op inc $1.08-1.09B (was $940-960M); FY28 preliminary outlook reiterated','Everpure Q3 FY27 8-K, 18-Nov-26'),
  g('3Q27','Reported 3Q27 (mgmt)','Non-GAAP EPS $0.86; op inc $345M (23.6%); FCF $265M; sub ARR $2.2B (+20%); RPO $4.2B (+44%)','Everpure Q3 FY27 8-K, 18-Nov-26')])
add('PANW',"No recast (CyberArk in the numbers). Q2 FY27 guide rev $3.530-3.550B, NGS ARR $10.20-10.22B, EPS $1.01-1.03; FY27 raised to rev $14.52-14.57B, NGS ARR $11.475-11.525B, OM 29.5%, EPS $4.26-4.30, adj FCF 38%. ",
 [g('1Q27','Next-qtr guide (mgmt)','2Q27: rev $3.530-3.550B; NGS ARR $10.20-10.22B; RPO $21.5-21.6B; EPS $1.01-1.03','Palo Alto Networks Q1 FY27 8-K, 18-Nov-26'),
  g('1Q27','FY guide (mgmt)','FY27 (raised): rev $14.52-14.57B; NGS ARR $11.475-11.525B; RPO $25.3-25.5B; OM 29.5%; EPS $4.26-4.30; adj FCF 38%','Palo Alto Networks Q1 FY27 8-K, 18-Nov-26')])
add('PLTR',"No recast. Q4 guide rev $2.649-2.653B, adj op inc $1.640-1.644B; FY26 raised to rev $8.530-8.534B, US commercial >$3.559B, adj op inc $5.245-5.249B, adj FCF $4.8-5.0B. ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $2.649-2.653B; adj op inc $1.640-1.644B','Palantir Q3 26 8-K, 2-Nov-26'),
  g('3Q26','FY guide (mgmt)','FY26 (raised): rev $8.530-8.534B; US commercial >$3.559B (>=143%); adj op inc $5.245-5.249B; adj FCF $4.8-5.0B','Palantir Q3 26 8-K, 2-Nov-26')])
add('QCOM',"No segment recast; Q1 FY27 guide includes Data Center. Model revenue is non-GAAP (4Q26 $10,442M excludes a $120M legal-settlement payment; GAAP $10,322M, which VA uses). Q1 FY27 guide rev $10.4-11.2B, QCT $9.0-9.6B, QTL $1.3-1.5B, EPS $2.15-2.35. VA has no EPS consensus series for QCOM in the SRS view. ",
 [g('4Q26','Next-qtr guide (mgmt)','1Q27: rev $10.4-11.2B; QCT $9.0-9.6B; QTL $1.3-1.5B; non-GAAP EPS $2.15-2.35 (incl. Data Center)','Qualcomm Q4 FY26 8-K, 4-Nov-26')])
add('RBRK',"No recast (new adjusted net new Cloud ARR metric). Model already rolled for 3Q27 (ties the 30-Nov-26 release). Header typos (2Q27 labelled 2026 Q2, 4Q26 labelled 2025 Q4) fixed in the read. Q4 guide rev $456-458M, EPS $0.07-0.09; FY27 raised: sub ARR $1,900-1,904M, rev $1,732-1,734M, EPS $0.70-0.72, FCF $332-342M. ",
 [g('3Q27','Next-qtr guide (mgmt)','4Q27: rev $456-458M; sub ARR contribution margin ~17.5%; EPS $0.07-0.09','Rubrik Q3 FY27 8-K, 30-Nov-26'),
  g('3Q27','FY guide (mgmt)','FY27 (raised): sub ARR $1,900-1,904M; rev $1,732-1,734M; EPS $0.70-0.72; FCF $332-342M','Rubrik Q3 FY27 8-K, 30-Nov-26')])
add('RMBS',"No recast. Q4 guide rev $227-233M (product $127-133M, royalties $68-74M, contract $26-32M), EPS $0.84-0.92. ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $227-233M (product $127-133M; royalties $68-74M; contract & other $26-32M); non-GAAP costs $120-124M; EPS $0.84-0.92','Rambus Q3 26 8-K, 26-Oct-26')])
add('005930_KS',"No segment change. Q3 rev KRW195.3tn, OP KRW107.4tn (55%). Q4 outlook: DRAM bits +mid-high teens q/q, NAND +mid teens; 2027 record, HBM sold out; capex 2026E KRW84.4tn. ",
 [g('3Q26','Outlook (mgmt)','4Q26: DRAM bits +mid-high teens q/q; NAND +mid teens; foundry +double digit; MX down. 2027: record DS; HBM 2027 sold out; HBM4E ramp 2H27. Capex 2026E KRW84.4tn (DS 76.8tn)','Samsung Q3 26 call, 29-Oct-26')])
add('SANM',"Rolled to 4Q FY26 (Sep-26 quarter) from the 9-Nov-26 release; ZT Systems integrated, no segment split disclosed, so segment cells for 4Q26 are blank. Claude-template tab (header rewritten in the read; guidance-block rows hidden). FY27 guide rev $17.5-19.5B, OM 7.0-7.5%, EPS $15.50-17.50; Q1 FY27 rev $3.8-4.1B, EPS $3.50-3.85. The QR tab has no cash-flow block. ",
 [g('4Q26','Next-qtr guide (mgmt)','1Q27: rev $3,800-4,100M; non-GAAP OM 7.0-7.5%; EPS $3.50-3.85','Sanmina Q4 FY26 8-K, 9-Nov-26'),
  g('4Q26','FY guide (mgmt)','FY27: rev $17,500-19,500M; non-GAAP OM 7.0-7.5%; EPS $15.50-17.50','Sanmina Q4 FY26 8-K, 9-Nov-26'),
  g('4Q26','Reported 4Q26 (mgmt)','CFO $242M; FCF $83M; FY26 rev $14.53B (+79%), EPS $13.28','Sanmina Q4 FY26 8-K, 9-Nov-26')],
 hide=["not disclosed",r"\$ disclosed.*","yy bps","qq bps"],
 extra={"hide_main":[{"label":"Sales - ZT systems","nth":2},{"label":"Total Revenue","nth":2}],
  "roll":{"last_reported":"4Q26","src":"Sanmina Q4 FY26 8-K (9-Nov-26)","actuals":[
  {"label":"Total Revenue","nth":1,"v":{"4Q26":"3,858"}},{"label":"PF Operating Profit","v":{"4Q26":"348"}},{"label":"PF Diluted EPS","v":{"4Q26":"$4.43"}}]}},
 ind=[{"section":R,"label":"Sales.*","level":1}])
semco_tot={"4Q24":"2,492","1Q25":"2,739","2Q25":"2,785","3Q25":"2,889","4Q25":"2,902","1Q26":"3,209","2Q26":"3,457","3Q26":"3,763","FY24":"10,294","FY25":"11,314"}
add('009150_KS',"Rolled to 3Q26 from the 28-Oct-26 slides (Component KRW1,883.0bn, Package KRW939.0bn, Optics KRW941.3bn; total KRW3,763.3bn, OP KRW691.0bn). Claude-template tab carries segment revenue only (no total, margins or EPS); total revenue filed from reported figures. No segment change. ",
 [{"section":R,"kind":"main","label":"Total revenue","v":semco_tot,"src":"Samsung Electro-Mechanics reported sales (KRW bn; Visible Alpha actuals, 3Q26 per 28-Oct-26 slides)"},
  {"section":R,"kind":"sub","label":"Total revenue y/y","calc":{"op":"yy","of":r"Total revenue \(filed\)"},"after":r"Total revenue \(filed\)"},
  {"section":R,"kind":"sub","label":"Total revenue q/q","calc":{"op":"qq","of":r"Total revenue \(filed\)"},"after":r"Total revenue \(filed\)"},
  {"section":"Operating income","kind":"main","label":"Operating profit","v":{"3Q26":"691.0"},"src":"SEMCO Q3 26 slides (28-Oct-26): OP KRW691.0bn (18.4%)"},
  g('3Q26','Outlook (mgmt)','Qualitative: AI-datacenter MLCC and package-substrate demand strong; capacity adds on schedule; slim camera module for a flagship phone','SEMCO Q3 26 slides, 28-Oct-26',after=r"Total revenue \(filed\)")],
 hide=["not disclosed"],
 extra={"hide_main":[{"label":"Total revenue - Component solution","nth":2}],
  "roll":{"last_reported":"3Q26","src":"SEMCO Q3 26 slides (28-Oct-26)","actuals":[
  {"label":"Total revenue - Component solution","nth":1,"v":{"3Q26":"1,883"}},{"label":"Total revenue - Module solution","v":{"3Q26":"941"}},
  {"label":"Total revenue - Substrate solution","v":{"3Q26":"939"}}]}},
 ind=[{"section":R,"label":"Total revenue - [^-]*","level":1},{"section":R,"label":"Total revenue - .* - .*","level":2}])
for t,d in S.items():
    p=f'{W}/supplements/{t}.json'
    json.dump(d,open(p,'w'),indent=1)
print(len(S),'supplements')

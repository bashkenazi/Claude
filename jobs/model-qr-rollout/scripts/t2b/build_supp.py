import json,os
W='/tmp/claude-0/-home-user-Claude/b413506f-b7be-5745-bccd-1f107e632235/scratchpad/qr_t2b'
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
add('CIEN',"No reporting change (Q3 FY26 GM includes ~70bp one-time tariff refund). Q4 FY26 guide rev $1.75B +/-$50M, GM 45%, OM ~20%; FY26 rev mid $6.42B; FY27 prelim rev >=30% growth (>= $8.3-8.4B), GM 45-46%, OM 25-27%. Q4 FY26 print due mid-Dec. ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $1.75B +/-$50M; GM 45% +/-50bp; OM ~20% +/-50bp; opex ~$415M','Ciena Q3 FY26 call, 3-Sep-26'),
  g('3Q26','FY guide (mgmt)','FY26 rev mid $6.42B (+$120M); GM ~45%; OM 20-21%; FY27 prelim rev >=30% (>=$8.3-8.4B), GM 45-46%, OM 25-27%','Ciena Q3 FY26 call, 3-Sep-26')])
add('CSCO',"No reporting change. Q2 FY27 guide rev $18.0-18.2B, GM 65-66%, OM 36-37%, EPS $1.34-1.36; FY27 raised to rev $74.8-75.8B, EPS $5.47-5.53. ",
 [g('1Q27','Next-qtr guide (mgmt)','2Q27: rev $18.0-18.2B; GM 65-66%; OM 36-37%; EPS $1.34-1.36','Cisco Q1 FY27 call, 12-Nov-26'),
  g('1Q27','FY guide (mgmt)','FY27 (raised): rev $74.8-75.8B; EPS $5.47-5.53; OM ~36%; GM just under 65%','Cisco Q1 FY27 call, 12-Nov-26')])
add('CTSH',"Payer and provider businesses unified in Q3 (no recast). Q4 guide rev +3.2-4.7% cc (~200bp M&A); FY26 rev +4.0-4.4% cc (was 4-5.5%), adj OM ~16.1%, EPS $5.72-5.79. ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: rev +3.2-4.7% cc incl. ~200bp M&A','Cognizant Q3 26 call, 29-Oct-26'),
  g('3Q26','FY guide (mgmt)','FY26: rev +4.0-4.4% cc (was 4-5.5%); adj OM ~16.1%; EPS $5.72-5.79; 2027 guide early 2027','Cognizant Q3 26 call, 29-Oct-26')])
add('688825_CH',"Model not rolled since 1Q26 (Q2/Q3 2026 reported). Q3 2026 rev RMB118,714M (+613% y/y, +19.3% q/q), GM ~89.5%, NP RMB54,435M; 9M rev RMB269,024M. Model 2Q26E/3Q26E (63,242/54,275) far below actuals and VA. No company guidance. ",
 [{"section":R,"kind":"main","label":"Revenue as reported","v":{"1Q26":"50,800","2Q26":"99,510","3Q26":"118,714"},"src":"CXMT Q3 2026 report (30-Oct-26): Q3 RMB118,714.0M; 9M RMB269,024.1M; 2Q26 = 9M - Q3 - 1Q26 (RMB50,800.1M)","after":"Total Revenue"},
  g('3Q26','Reported 3Q26','GM ~89.5% (+1.9pt q/q); NP attrib RMB54,435M; NP ex-NRI RMB55,237M; 9M op. profit RMB216,184M','CXMT Q3 2026 report, 30-Oct-26')])
add('DDOG',"No reporting change. Q4 guide rev $1.19-1.20B, op inc $280-290M, EPS $0.69-0.71; FY26 rev $4.515-4.525B, op inc $1.095-1.105B, EPS $2.73-2.75; 2027 guide on Q4 call. ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $1.19-1.20B; op inc $280-290M (24%); EPS $0.69-0.71','Datadog Q3 26 call, 4-Nov-26'),
  g('3Q26','FY guide (mgmt)','FY26: rev $4.515-4.525B (~32%); op inc $1.095-1.105B; EPS $2.73-2.75','Datadog Q3 26 call, 4-Nov-26')])
add('DOCN',"No reporting change. Q4 guide rev $348-351M, EPS $0.30-0.32; FY26 rev $1.208-1.211B, EPS $1.60-1.62; FY27 rev growth >=60%. ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $348-351M (+44-45%); adj EBITDA 42-43%; EPS $0.30-0.32','DigitalOcean Q3 26 call, 3-Nov-26'),
  g('3Q26','FY guide (mgmt)','FY26: rev $1.208-1.211B; EBITDA 41-42%; FCF 20-22%; EPS $1.60-1.62. FY27: rev growth >=60%','DigitalOcean Q3 26 call, 3-Nov-26')],
 hide=["Assumed Renewal Rate","LTM S&M","LTM PF S&M","Total Billings/PF S&M","PF S&M/Total Billings"])
add('ENTG',"Model not rolled for Q3 2026 (last actual 2Q26). Q3 reported rev $1,006M (+25% y/y), adj GM 48.9%, EPS $1.23; Q4 guide rev $1.025-1.055B, GM 49.2-49.7%, EPS $1.32-1.40; 1Q27 rev down MSD q/q. No reporting change. ",
 [g('3Q26','Reported 3Q26','Rev $1,006M (+25% y/y, +14% q/q); adj GM 48.9%; adj EBITDA $303M (30.2%); EPS $1.23','Entegris Q3 26 call, 29-Oct-26'),
  g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $1.025-1.055B; GM 49.2-49.7%; EPS $1.32-1.40; EBITDA ~31%','Entegris Q3 26 call, 29-Oct-26'),
  g('3Q26','FY guide (mgmt)','No FY guide; 1Q27 rev down MSD q/q, >20% y/y; 2026 capex ~$200M','Entegris Q3 26 call, 29-Oct-26')])
add('FFIV',"No reporting change (bonus plan moved quarterly to annual in FY26). Q1 FY27 guide rev $875-895M, GM 81.5-82.5%, EPS $4.25-4.37; FY27 rev +8-9%, OM 33-35%, EPS $18.00-18.30. ",
 [g('4Q26','Next-qtr guide (mgmt)','1Q27: rev $875-895M; GM 81.5-82.5%; opex $420-432M; EPS $4.25-4.37','F5 Q4 FY26 call, 27-Oct-26'),
  g('4Q26','FY guide (mgmt)','FY27: rev +8-9%; GM 80.5-82.5%; OM 33-35%; EPS $18.00-18.30','F5 Q4 FY26 call, 27-Oct-26')])
add('FN',"No reporting change. Q2 FY27 guide rev $1.60-1.65B, EPS $4.77-4.92; no FY guide. ",
 [g('1Q27','Next-qtr guide (mgmt)','2Q27: rev $1.60-1.65B; EPS $4.77-4.92','Fabrinet Q1 FY27 call, 2-Nov-26')])
add('FPS',"No reporting change. Model header typo (2Q26 column labelled 2025 Q2) fixed in the read. Q2 FY27 guide rev $560-590M, adj EBITDA $127-137M; FY27 raised to rev $2.45-2.65B, EBITDA $587-637M, EPS $1.30-1.44. ",
 [g('1Q27','Next-qtr guide (mgmt)','2Q27: rev $560-590M; adj EBITDA $127-137M (~23%)','Forgent Q1 FY27 call, 12-Nov-26'),
  g('1Q27','FY guide (mgmt)','FY27 (raised): rev $2.45-2.65B; adj EBITDA $587-637M; adj EPS $1.30-1.44; ~40% of backlog beyond FY27','Forgent Q1 FY27 call, 12-Nov-26')])
add('5803_JT',"Some products moved from Electronics to Automotive from FY26 (1H sales impact Y8.5bn). 2Q FY26 (Jul-Sep 26) sales Y465.4bn, OP Y130.2bn (Telecom Y317.1bn / Y119.7bn). FY forecast revised: sales Y1,768.0bn (was 1,755.0), OP Y429.0bn (was 432.0), NP Y326.0bn; DPS Y80. The QR tab carries no segment lines: segments filed for 2Q27. ",
 [g('2Q27','FY guide (mgmt)','FY (Mar-27) revised: sales Y1,768.0bn (was 1,755.0); OP Y429.0bn (was 432.0); NP Y326.0bn unch; DPS Y80 (was 38)','Fujikura 2Q FY26 slides, 10-Nov-26')]+
 [{"section":"Segments","kind":"main","label":f"{n} sales","v":{"2Q27":s},"src":"Fujikura 2Q FY26 slides (10-Nov-26), Y bn converted to Y mn"} for n,s in (("Telecom","317,100"),("Electronics","45,600"),("Automotive","51,200"),("Power Systems","47,500"),("Real Estate","2,800"))]+
 [{"section":"Segments","kind":"main","label":f"{n} operating profit","v":{"2Q27":s},"src":"Fujikura 2Q FY26 slides (10-Nov-26), Y bn converted to Y mn"} for n,s in (("Telecom","119,700"),("Electronics","4,200"),("Automotive","600"),("Power Systems","5,300"),("Real Estate","1,400"))],
 hide=["\\(5.5%\\)"])
add('GEV',"No reporting change (Prolec in Electrification). Model header typo (3Q25 labelled 2024 Q3) fixed in the read. Q3 orders $29.3B (+96%), backlog $197B, FCF $5.4B. FY26 raised: rev $46.5-47.5B, adj EBITDA margin 13.5-14.5%, FCF $16-17B. ",
 [g('3Q26','FY guide (mgmt)','FY26 (raised): rev $46.5-47.5B; adj EBITDA margin 13.5-14.5%; FCF $16-17B. Power org +19-21%, margin 19-21%; Electrification rev $14.5-15B, margin high end of 18-20%; Wind down MSD, EBITDA loss $400-500M','GE Vernova Q3 26 call, 28-Oct-26'),
  g('3Q26','Orders / backlog (mgmt)','Orders $29.3B (+96%); backlog $197B; adj EBITDA $1.9B; FCF $5.4B','GE Vernova Q3 26 call, 28-Oct-26')],hide=["6%"])
add('GFS',"No reporting change. Q4 guide rev $2.0B +/-$25M, GM ~31.5%, OM 19.8%, EPS $0.59 +/-$0.05; 2027 net capex ~$4B, silicon photonics exit run-rate ~$1B. ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $2.0B +/-$25M; GM ~31.5% +/-100bp; OM 19.8% +/-170bp; EPS $0.59 +/-$0.05','GlobalFoundries Q3 26 call, 4-Nov-26'),
  g('3Q26','FY guide (mgmt)','2026: CI & DC +60-70%, auto LDD, smart mobile down low teens, IoT +10-15%; net capex 15-20% of rev; FCF ~10%. 2027: net capex ~$4B; ASP/mix ~+10%; SiPh exit ~$1B run-rate','GlobalFoundries Q3 26 call, 4-Nov-26')])
add('GLW',"Claude-template model (header rewritten to 3Q26A style in the read). Not rolled for Q3 2026 (last actual 2Q26). The connector cut the bottom 577 of 867 rows, so only segment sales and their guidance are shown; total sales, margins, EPS and cash flow are not in this read. Q3 core sales $5.1B (+19%), GM 40.5%, OM 22.7%, EPS $0.91; Q4 guide sales $5.2-5.3B, EPS $0.96-1.00. Display/Glass Innovations sales show a model number-format error (e.g. 95500.0%). ",
 [{"section":R,"kind":"main","label":"Core net sales","v":{"3Q26":"5,100"},"src":"Corning Q3 26 call (27-Oct-26): core sales $5.1B, +19%"},
  g('3Q26','Reported 3Q26','Core GM 40.5%; core OM 22.7%; core EPS $0.91; Optical $2.4B (+44%; Enterprise +84%, Carrier +4%); Glass Innovations $1.5B (-3%); Solar $436M','Corning Q3 26 call, 27-Oct-26',after='Core net sales \\(filed\\)'),
  g('3Q26','Next-qtr guide (mgmt)','4Q26: sales $5.2-5.3B (~+19%); EPS $0.96-1.00 (~+36%)','Corning Q3 26 call, 27-Oct-26',after='Core net sales \\(filed\\)'),
  g('3Q26','Springboard targets (mgmt)','Annualized sales run-rate $20B end-26, $30B end-28, $40B end-30 (19% CAGR 2027-30)','Corning Q3 26 call, 27-Oct-26',after='Core net sales \\(filed\\)')],
 hide=["not disclosed"],ind=[{"section":R,"label":"Net sales - .*","level":1}])
add('HCLT',"No segment recast (new multi-year subscription licence disclosure). Q2 FY27 rev $3,724M (+2.3% q/q, +2.6% y/y cc), EBIT 18.2% (19% ex restructuring). FY27 guide: services 3-4%, company 2.5-4% cc (now incl. inorganic), EBIT 17.5-18.5%. ",
 [g('2Q27','FY guide (mgmt)','FY27: services 3-4% cc; company 2.5-4% cc (incl. inorganic 62/87bp); EBIT 17.5-18.5% (unch)','HCLTech Q2 FY27 call, 12-Oct-26'),
  g('2Q27','Reported 2Q27 (mgmt)','Rev $3,724M (+2.3% q/q, +2.6% y/y cc); Services $3,442M; HCLSoftware $294M (-11.2% y/y); EBIT $377M (18.2%)','HCLTech Q2 FY27 call, 12-Oct-26')])
add('HPE',"No new recast (Juniper-normalized history from FY25; segments Networking, Cloud & AI). Q4 FY26 rev $14.5B (+50%), Networking $3.1B, Cloud & AI $11.3B, OM 16.9%, EPS $1.43. Q1 FY27 guide rev $14.0-14.6B, EPS $1.30-1.40; FY27 rev +27-35%, EPS $5.05-5.35, FCF >=$5.5B. Model segment rows are on the old (pre-Juniper) basis. ",
 [g('4Q26','Next-qtr guide (mgmt)','1Q27: rev $14.0-14.6B; EPS $1.30-1.40','HPE Q4 FY26 call, 23-Nov-26'),
  g('4Q26','FY guide (mgmt)','FY27: rev +27-35%; EPS $5.05-5.35; FCF >=$5.5B','HPE Q4 FY26 call, 23-Nov-26'),
  {"section":"Segments","kind":"main","label":"Networking","v":{"4Q26":"3,100"},"src":"HPE Q4 FY26 call (23-Nov-26): $3.1B, +12%"},
  {"section":"Segments","kind":"main","label":"Cloud and AI","v":{"4Q26":"11,300"},"src":"HPE Q4 FY26 call (23-Nov-26): $11.3B, +69%"}])
add('HPQ',"No segment change; SBC moves into non-GAAP from FY27 (non-GAAP tax 17%). Q4 FY26 rev $16.0B (+9%), PS OM 3%, Print $4.3B OM 19.7%, EPS $0.83 (incl ~$0.15 tariff refund). Q1 FY27 EPS $0.66-0.76; FY27 EPS $3.15-3.45, FCF $2.9-3.1B. ",
 [g('4Q26','Next-qtr guide (mgmt)','1Q27: EPS $0.66-0.76; FCF negative','HP Q4 FY26 call, 24-Nov-26'),
  g('4Q26','FY guide (mgmt)','FY27: EPS $3.15-3.45; FCF $2.9-3.1B (SBC now in non-GAAP)','HP Q4 FY26 call, 24-Nov-26')],
 ind=[{"section":R,"label":"Revenue - .*","level":1}])
add('HUT',"No reporting change (traditional cloud sold Aug-26). Model header typo (3Q25 labelled 2024 Q3) fixed in the read. Q3 rev $71.1M (Compute $68.4M), adj EBITDA $33M. 949 MW IT contracted, ~$27B contracted revenue; Texas 700 MW expected 1Q27; pipeline >6.4 GW. ",
 [g('3Q26','Contracted capacity (mgmt)','949 MW IT contracted, ~$27B contracted revenue; Beacon Point Ph2 lease 17 yrs; Texas 700 MW expected 1Q27; pipeline >6.4 GW','Hut 8 Q3 26 call, 4-Nov-26')],
 hide=["Assumed Renewal Rate"])
add('IBM',"No reporting change. Q3 rev +6% cc; Software +9% (~$7.6B), Consulting +2%, Infrastructure +5%. FY26 rev +4-5% cc, FCF growth >$1B; 2027 guide in January. ",
 [g('3Q26','FY guide (mgmt)','FY26: rev +4-5% cc (4% base case); FCF up >$1B; 2027 guide in January','IBM Q3 26 call, 21-Oct-26')],
 hide=["Systems \\(Old segment\\)","Transaction processing-old segment","Business Transformation-old segment","Technology Consulting-old segment","Application Operations-old segment"])
add('IFX',"Read incomplete: the connector returned only the top 34 of 245 rows (formula-heavy sheet), so the tab shows old-basis segment lines only. Model not rolled for Q4 FY26. New divisional setup from FY27 (Automotive, Edge Systems, Power Systems); Q4 FY26 was the last quarter on the old four divisions; backlog no longer disclosed. Q4 rev EUR4,706M, segment result 23.8%; FY26 EUR16,353M (19.7%). Q1 FY27 guide ~EUR4.6B, ~23%; FY27 ~EUR20B (>20%), margin mid-20s, investments EUR3-3.5B. ",
 [{"section":R,"kind":"main","label":"Revenue","v":{"4Q26":"4,706","FY26":"16,353"},"src":"Infineon Q4 FY26 call (10-Nov-26), EUR mn"},
  {"section":R,"kind":"sub","label":"Segment result margin","v":{"4Q26":"23.8%","FY26":"19.7%"},"src":"Infineon Q4 FY26 call (10-Nov-26)","after":"Revenue \\(filed\\)"},
  g('4Q26','Next-qtr guide (mgmt)','1Q27: rev ~EUR4.6B; segment result margin ~23%','Infineon Q4 FY26 call, 10-Nov-26',after='Revenue \\(filed\\)'),
  g('4Q26','FY guide (mgmt)','FY27: rev ~EUR20B (>20%); SR margin mid-20s; adj GM mid-high 40s; investments EUR3-3.5B; FCF ~EUR1.8B (adj ~2.2B)','Infineon Q4 FY26 call, 10-Nov-26',after='Revenue \\(filed\\)')]+
 [{"section":"Segments","kind":"main","label":f"{n} (Q4 FY26, old basis)","v":{"4Q26":v},"src":"Infineon Q4 FY26 call (10-Nov-26): revenue / segment result EUR mn"} for n,v in (("ATV","2,890 / 468"),("GIP","503 / 69"),("PSS","1,796 / 554"),("CSS","318 / 25"))],
 hide=["Old Automotive segment","Old Power & Sensor Systems.*"])
add('300308_CH',"No segment change. Q3 2026 rev RMB27,769M (+171.8%), NP attrib RMB8,587M (+173.7%); 9M rev RMB69,547M, NP RMB22,238M. No guidance. ",
 [g('3Q26','Reported 3Q26','Rev RMB27,769M (+171.8%); NP attrib RMB8,587M; NP ex-NRI RMB9,018M; 9M rev RMB69,547M, NP RMB22,238M','Zhongji Innolight Q3 2026 report, 29-Oct-26')],hide=["30%"])
add('INTU',"No segment change (refund-transfer processing moves ~$30M revenue from Q2 to Q3). Q2 FY27 guide rev +6-7%, EPS $3.17-3.22; FY27 rev $23.081-23.365B (+8-9%), GBS +13-14%, Consumer +2-4%, EPS $22.88-23.12 (ex Mailchimp sale). ",
 [g('1Q27','Next-qtr guide (mgmt)','2Q27: rev +6-7%; non-GAAP EPS $3.17-3.22 (GAAP $2.55-2.60)','Intuit Q1 FY27 call, 19-Nov-26'),
  g('1Q27','FY guide (mgmt)','FY27: rev $23.081-23.365B (+8-9%); GBS +13-14%; Consumer +2-4% (TurboTax 2-3%, CK 3-7%, ProTax ~2%); non-GAAP op inc +17-18%; EPS $22.88-23.12; excl. Mailchimp sale','Intuit Q1 FY27 call, 19-Nov-26')])
add('IOT',"No reporting change. Q3 FY27 guide rev $514-516M, OM 21%, EPS $0.18-0.19; FY27 rev $2.043-2.047B, OM 21%, EPS $0.76-0.78. Q3 FY27 print due early Dec. ",
 [g('2Q27','Next-qtr guide (mgmt)','3Q27: rev $514-516M; non-GAAP OM 21%; EPS $0.18-0.19','Samsara Q2 FY27 call, 3-Sep-26'),
  g('2Q27','FY guide (mgmt)','FY27: rev $2.043-2.047B; non-GAAP OM 21%; EPS $0.76-0.78','Samsara Q2 FY27 call, 3-Sep-26')])
add('KLAC',"No reporting change. Q2 FY27 guide rev $4.7B +/-$200M, GM 62.5% +/-1pt, EPS $1.44 +/-$0.11; WFE 2026 ~mid-$150B, 2027 >$200B. The QR tab has no EPS block. ",
 [g('1Q27','Next-qtr guide (mgmt)','2Q27: rev $4.7B +/-$200M; GM 62.5% +/-1pt; EPS $1.44 +/-$0.11','KLA Q1 FY27 call, 28-Oct-26'),
  g('1Q27','WFE outlook (mgmt)','WFE 2026 ~mid-$150B incl. adv. packaging; 2027 >$200B; adv. packaging PC ~$1.1B in 2026','KLA Q1 FY27 call, 28-Oct-26')])
add('6920_JT',"No reporting change. Q1 FY27 (Jul-Sep 26) sales Y40,369M, GM 59.5%, OP Y15,769M. FY27 (Jun-27) forecast unrevised: sales Y290,000M, OP Y125,000M, NP Y90,000M; orders outlook raised to Y400-500bn (from 300-400bn). Model VA revenue row is in the wrong units, hidden; fresh VA lines added. ",
 [g('1Q27','FY guide (mgmt)','FY27 (Jun-27): sales Y290,000M; OP Y125,000M; NP Y90,000M (unrevised); orders Y400-500bn (raised from 300-400bn)','Lasertec Q1 FY27 slides, 30-Oct-26')],
 extra={"hide_sub":[{"parent":"Total Revenue","section":R,"label":"VA"},{"parent":"Total Revenue","section":R,"label":"SRS vs VA \\(calc\\)"}]})
os.makedirs(f'{W}/supplements',exist_ok=True)
for t,d in S.items():
    p=f'{W}/supplements/{t}.json'
    json.dump(d,open(p,'w'),indent=1)
print(len(S),'supplements')

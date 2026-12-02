import json
W='/tmp/claude-0/-home-user-Claude/b413506f-b7be-5745-bccd-1f107e632235/scratchpad/qr_t3a'
R='Revenue & guidance'
SEG_IND={"section":"Segments","label":r"(?!(Total|Segment Total|PF Total)).*","level":1}
OPX_IND={"section":"Operating expenses","label":r"(?!.*(Total|Operating Expense|OPEX|Opex)).*","level":1}
def g(col,label,text,src,after=None,section=R,kind='gd'):
    r={"section":section,"kind":kind,"label":label,"v":{col:text},"src":src}
    if after: r["after"]=after
    return r
S={}
def add(t,notes,rows,hide=None,extra=None,ind=None):
    d={"notes":notes,"rows":rows,"hide":hide or [],"indent":[SEG_IND,OPX_IND]+(ind or [])}
    if extra: d.update(extra)
    S[t]=d
def roll(last,src,acts): return {"roll":{"last_reported":last,"src":src,"actuals":[{"label":l,"v":{last:v}} for l,v in acts]}}

add('5274_TT',"Rolled to 3Q26 from the 11-Nov-26 interim report (rev, GP, op inc, diluted EPS). Single segment; EPS restated for the 13-Jul-26 bonus shares. No guidance given. VA has EPS consensus only (no revenue series). ",
 [g('3Q26','Reported 3Q26','Rev NT$4,786.3M; GP NT$3,325.3M (69.5%); op inc NT$2,496.5M (52.2%); NI NT$2,001.4M; EPS basic NT$48.13 / diluted NT$48.09','Aspeed 3Q26 interim report, 11-Nov-26'),
  g('3Q26','Outlook (mgmt)','No numeric guidance; investor deck (13-Nov-26) shows BMC, SMC, SMC+eFPGA (AST1840), PRoT and I/O expander families','Aspeed investor deck, 13-Nov-26')],
 extra=roll('3Q26','Aspeed 3Q26 interim report (11-Nov-26)',[('Total Revenue','4,786'),('PF Gross Profit','3,325'),('PF EBIT','2,496'),('PF Diluted EPS','$48.09')]))
add('6669_TT',"No reporting change (one data-center segment; IFRS 18 early adopted, new operating-profit subtotal). No guidance. 3Q26 ties the filing: rev NT$434,617.7M, op inc NT$32,450.5M, diluted EPS NT$38.99 (VA EPS series is basic, NT$41.46). Prior EPS restated for the rights issue. ",
 [g('3Q26','Reported 3Q26','Rev NT$434,618M (+62.9% y/y, +56.3% q/q); GP NT$38,553M (8.9%); op inc NT$32,450M (7.5%); NI NT$23,364M; EPS basic NT$41.46 / diluted NT$38.99','Wiwynn 3Q26 interim report and deck, 9-Nov-26'),
  g('3Q26','Outlook (mgmt)','No next-quarter or full-year guidance in the deck or filing','Wiwynn 3Q26 deck, 9-Nov-26')])
murata_rev={"2Q25":"461.8","3Q25":"448.0","4Q25":"411.9","1Q26":"416.2","2Q26":"486.6","3Q26":"467.5","4Q26":"460.6","1Q27":"502.3","2Q27":"588.5","FY25":"1,743.4","FY26":"1,830.9"}
add('6981_JT',"Claude-template tab: only the product-revenue block is readable (516 rows cut; no total revenue, profit or EPS rows). Rolled to 2Q27 (Jul-Sep 26) for Capacitors and Inductors & EMI filters from the 30-Oct-26 deck; total revenue filed. FY (Mar-27) forecast raised to rev Y2,260bn, OP Y520bn, NP Y396bn; Capacitors Y1,276.2bn (+10.3% vs July plan). MLCC line is a VA estimate (not disclosed). Repeated guidance-block labels hidden. ",
 [{"section":R,"kind":"main","label":"Total revenue","v":murata_rev,"src":"Murata quarterly results (company reported, via Visible Alpha reported net sales); 2Q27 from 2Q FY26 deck 30-Oct-26"},
  {"section":R,"after":r"Total revenue \(filed\)","kind":"sub","label":"Total revenue y/y","calc":{"op":"yy","of":r"Total revenue \(filed\)"},"v":{},"src":"calc"},
  g('2Q27','Reported 2Q27','Rev Y588.5bn; OP Y147.5bn (25.1%); NP Y104.8bn; Capacitors Y323.1bn; Inductors/EMI Y70.7bn; HF & comms modules Y112.3bn; Battery & power Y43.9bn; Functional devices Y33.2bn; Others Y5.3bn','Murata 2Q FY26 results deck, 30-Oct-26'),
  g('2Q27','FY guide (mgmt)','FY Mar-27 (Oct forecast): rev Y2,260.0bn; OP Y520.0bn; NP Y396.0bn; Capacitors Y1,276.2bn; Inductors/EMI Y274.3bn; HF/comms Y379.7bn; Battery & power Y184.2bn; Functional Y122.0bn; FX 155 Y/$ from 3Q','Murata 2Q FY26 results deck, 30-Oct-26')],
 hide=["not disclosed"],
 extra={**roll('2Q27','Murata 2Q FY26 results deck (30-Oct-26)',[('Sales - Capacitors','323'),('Sales - Inductors and EMI filters','71')]),
        "hide_main":[{"label":r"Sales - Capacitors","nth":2},{"label":r"Sales - Multilayer ceramic capacitors \(MLCC\)","nth":2}]})
add('8046_TT',"Rolled to 3Q26 from the 5-Nov-26 interim report (rev, GP, op inc, EPS). Company now discloses revenue by application (9M26: Networking 50%, AI&HPC 18%, Computer 16%, Consumer 10%, Automotive 6%); no ABF/BT split. Qualitative Q4 outlook only. ",
 [g('3Q26','Reported 3Q26','Rev NT$16,378M (+20.6% q/q); GP NT$4,801M (29.3%); op inc NT$4,323M (26.4%); NI NT$3,298M; EPS NT$5.10','Nan Ya PCB 3Q26 interim report, 5-Nov-26'),
  g('3Q26','Application mix','9M26: Networking 50%, AI&HPC 18%, Computer 16%, Consumer 10%, Automotive 6% (2025: 49/16/17/12/6)','Nan Ya PCB 3Q26 briefing deck'),
  g('3Q26','Outlook (mgmt)','Q4: optimise mix, move into ASIC production; revenue momentum positive (no numeric guide)','Nan Ya PCB 3Q26 briefing deck')],
 extra=roll('3Q26','Nan Ya PCB 3Q26 interim report (5-Nov-26)',[('Total Revenue','16,378'),('PF Gross Profit','4,801'),('PF EBIT','4,323'),('PF Diluted EPS','$5.10')]))
add('ADBE',"No formal recast; model already carries the FY26 customer-group lines (BP&C and CMP subscription). AI-first ending ARR >$650M (>150% y/y). Q4 FY26 guide rev $6.80-6.85B, EPS $6.30-6.35, OM ~44%; FY26 raised to rev $26.576-26.626B, EPS $24.45-24.50. Old FX-impact memo rows hidden. ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $6.80-6.85B; BP&C sub $1.93-1.95B; CMP sub $4.665-4.695B; non-GAAP EPS $6.30-6.35 (GAAP $4.65-4.70); non-GAAP OM ~44%','Adobe Q3 FY26 call, 10-Sep-26'),
  g('3Q26','FY guide (mgmt)','FY26 (raised): rev $26.576-26.626B; BP&C sub $7.47-7.49B; CMP sub $18.242-18.272B; ending ARR book growth 10.2%; non-GAAP EPS $24.45-24.50; OM ~45%','Adobe Q3 FY26 call, 10-Sep-26'),
  g('3Q26','AI (mgmt)','AI-first ending ARR >$650M (>150% y/y); OCF record $2.52B','Adobe Q3 FY26 call, 10-Sep-26')],
 hide=[r"December 20\d\d FX.*"])
add('ADSK',"Minor revenue-presentation changes (simplified; MaintainX acquisition) per the Q3 FY27 slides. FY27 billings midpoint raised to $8.625B, revenue ~$8.368B, non-GAAP OM 39.2-39.3%, FCF $2.725-2.75B. Wide tab: 253 rows cut, so opex below G&A, EBIT, EPS and cash flow are not in the read. Revenue label shortened in the read (fix_lbl.py). ",
 [g('3Q27','FY guide (mgmt)','FY27: billings ~$8.625B (mid, raised); rev ~$8.368B (mid, raised); non-GAAP OM 39.2-39.3% (GAAP ~27%); FCF $2.725-2.75B; buyback $1.5B','Autodesk Q3 FY27 call, 24-Nov-26'),
  g('3Q27','Next-qtr guide (mgmt)','4Q27 revenue growth similar to 4Q FY26 (detail in slides); FY28 margin to improve modestly; FY29 41% OM on track','Autodesk Q3 FY27 call, 24-Nov-26'),
  g('3Q27','Reported 3Q27 (mgmt)','Rev +17% (+14% cc); billings +12%; non-GAAP OM 39% (GAAP 26%); FCF $505M','Autodesk Q3 FY27 call, 24-Nov-26')])
add('AKAM',"No recast (CIS, Security, Delivery & other cloud apps); will no longer announce every large CIS deal. Q4 guide rev $1.145-1.170B, OM ~24%, EPS $1.50-1.70, capex $2.445-2.645B; FY26 rev $4.44-4.465B, EPS $6.47-6.68, capex $3.462-3.662B. 31 rows cut at the bottom of the tab. ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $1.145-1.170B (+5-7%); cash GM ~70%; non-GAAP opex $368-378M; OM ~24%; EPS $1.50-1.70; capex $2.445-2.645B','Akamai Q3 26 call, 5-Nov-26'),
  g('3Q26','FY guide (mgmt)','FY26: rev $4.44-4.465B; OM ~25%; EPS $6.47-6.68; capex $3.462-3.662B','Akamai Q3 26 call, 5-Nov-26')])
add('CDW',"Rolled to 3Q26 (revenue and EPS from the reported figures; Q3 call 4-Nov-26). No recast (commercial, government, education; UK/Canada other); Lovelytics closed 25-Sep ($525M). Q3 GM 20.5%, non-GAAP op inc ~$620M (9.2%). FY26 raised: GP up MSD-HSD, EPS up LDD. 226 rows cut (wide tab). Revenue/EPS labels shortened in the read (fix_lbl.py). ",
 [g('3Q26','Reported 3Q26 (mgmt)','Net sales $6.8B (+18%); GP $1.4B (+10.3%), GM 20.5% (-140bps); non-GAAP op inc ~$620M (9.2%); EPS $3.26 (+20.4%); commercial +21%, intl +26%, government +10%, education +8%','CDW Q3 26 call, 4-Nov-26'),
  g('3Q26','Next-qtr guide (mgmt)','4Q26: GP up MSD y/y; non-GAAP SG&A up LSD; EPS up LDD y/y','CDW Q3 26 call, 4-Nov-26'),
  g('3Q26','FY guide (mgmt)','FY26 (raised): GP up MSD-HSD; GM down y/y; EPS up LDD; net interest $255-260M; US IT market HSD, CDW +300-400bps','CDW Q3 26 call, 4-Nov-26')],
 extra=roll('3Q26','CDW Q3 26 results (net sales $6,754.5M, EPS $3.26 as reported; call 4-Nov-26)',[('Total Revenue','6,754.5'),('PF Diluted EPS','$3.26')]))
add('CFLT',"Model final: Confluent stockholders approved the IBM merger (agreement 7-Dec-25) on 12-Feb-26; no reporting after Q4 2025 and no VA coverage. Last reported 4Q25. Revenue label shortened in the read (fix_lbl.py). ",
 [g('4Q25','Corporate','IBM merger agreement 7-Dec-25; stockholders approved 12-Feb-26 special meeting; no further earnings reports','Confluent special meeting transcript, 12-Feb-26')])
add('Chroma',"Model not rolled since 2Q25; five quarters reported since. Latest 3Q26: rev NT$17,926M (+180% y/y), GM 57.5%, op inc NT$7,167M (40.0%), diluted EPS NT$13.30. No formal guidance (GM held ~60%; ~30% of Q4 China battery-cell shipments pushed to 1Q27). 96 rows cut. ",
 [g('2Q25','Latest reported','3Q26 (to Sep-26): rev NT$17,926M (+180% y/y, +33% q/q); GP NT$10,308M (57.5%); op inc NT$7,167M (40.0%); NI NT$5,647M; EPS basic NT$13.33 / diluted NT$13.30; Test instruments & ATS 52%, semi & photonics 42% (~NT$6B)','Chroma 3Q26 interim report and call, 29-Oct-26'),
  g('2Q25','Outlook (mgmt)','No formal guidance; GM held ~60%; Q4 China battery-cell shipments lower (~30% pushed to 1Q27); high confidence for 2027 on orders','Chroma 3Q26 call, 29-Oct-26')])
add('CRM',"Header rebuilt in the read (year + month rows to 1Q27A style; fix_crm.py); revenue label shortened. Revenue lines now described as Agentforce apps and Headless platform, Data 360 and other (no recast figures yet). Q3 guide rev $11.42-11.50B; FY27 rev $46.1-46.4B (incl. $200M Contentful + Fin), OM ~34.3%. Braze acquisition ($47.50/sh cash, ~$5.66B EV) to close in FY28. Q3 print due early Dec. 138 rows cut. ",
 [g('2Q27','Next-qtr guide (mgmt)','3Q27: rev $11.42-11.50B (+11-12% cc); cRPO ~14% cc (ex Contentful, Fin)','Salesforce Q2 FY27 call, 26-Aug-26',section='Segments',after='PF Total Revenues'),
  g('2Q27','FY guide (mgmt)','FY27: rev $46.1-46.4B (incl. ~$200M Contentful + Fin); non-GAAP OM ~34.3% (GAAP ~20.1%); OCF/FCF growth ~4-5%','Salesforce Q2 FY27 call, 26-Aug-26',section='Segments',after='PF Total Revenues'),
  g('2Q27','Corporate (mgmt)','Braze: $47.50/share cash, ~$5.66B EV (~5x FY28 rev), cash-funded; close in FY28','Salesforce Braze call, 20-Oct-26',section='Segments',after='PF Total Revenues')])
add('DOCU',"No recast; billings de-emphasised, ARR the focus metric. Q3 guide rev $886-890M, GM 81.5-81.9%, OM 31.3-31.7%; FY27 rev $3.499-3.507B, OM 31.0-31.5%, ARR growth 8.5-9.0%. Q3 print due early Dec. ",
 [g('2Q27','Next-qtr guide (mgmt)','3Q27: rev $886-890M; non-GAAP GM 81.5-81.9%; OM 31.3-31.7%; 191-196M shares','DocuSign Q2 FY27 call, 3-Sep-26'),
  g('2Q27','FY guide (mgmt)','FY27: rev $3.499-3.507B; GM 81.5-82.0%; OM 31.0-31.5%; ARR growth 8.5-9.0%; IAM 18-19% of ARR exiting Q4','DocuSign Q2 FY27 call, 3-Sep-26')])
add('DT',"Arize acquired 1-Oct-26; guidance now split standalone vs total (no ARR definition change). Q3 guide revenue growth 15.5-16.5% (~130bps Arize), OM 26%, EPS $0.44-0.45; FY27 total ARR +17.5-18.5%, OM 28-28.25%, EPS $1.88-1.90. 14 rows cut. ",
 [g('2Q27','Next-qtr guide (mgmt)','3Q27: total and subscription rev growth 15.5-16.5% (~130bps Arize); non-GAAP OM 26% (~350bps Arize dilution); EPS $0.44-0.45','Dynatrace Q2 FY27 call, 3-Nov-26'),
  g('2Q27','FY guide (mgmt)','FY27: ARR standalone +15.5-16.5%, total +17.5-18.5%; rev +16%; OM 28-28.25%; EPS $1.88-1.90; adj FCF margin 26%','Dynatrace Q2 FY27 call, 3-Nov-26')])
add('DXC',"No recast (CES, GIS, Insurance). FY27 lowered: organic rev -5% to -5.5%, adj EBIT margin 5.75-6.25%, EPS $2.25-2.50, FCF ~$600M; Q3 organic ~-6%, EPS ~$0.55. VA has no EPS series. 113 rows cut. ",
 [g('2Q27','Next-qtr guide (mgmt)','3Q27: organic rev ~-6% (CES down MSD, GIS down HSD); adj EBIT margin ~6%; EPS ~$0.55','DXC Q2 FY27 call, 29-Oct-26'),
  g('2Q27','FY guide (mgmt)','FY27 (lowered): organic rev -5% to -5.5%; adj EBIT margin 5.75-6.25%; EPS $2.25-2.50; FCF ~$600M','DXC Q2 FY27 call, 29-Oct-26'),
  g('2Q27','Reported 2Q27 (mgmt)','Rev $3.0B (-4%); adj EBIT margin 6.2%; EPS $0.67; CES -3.3%, GIS -10%, Insurance +23% (one-off); book-to-bill 0.8 (TTM 1.0)','DXC Q2 FY27 call, 29-Oct-26')])
add('ESTC',"Reporting change from 1Q FY28: quarterly revenue as sales-led subscription, self-serve (monthly cloud) and professional services; cloud split annually on the Q4 call (no recast yet). Q3 guide rev $507.5-508.5M, sales-led sub $432-433M, OM ~21%, EPS $0.90-0.92; FY27 rev $2.000-2.008B, OM ~19.5%, EPS $3.35-3.41. ",
 [g('2Q27','Next-qtr guide (mgmt)','3Q27: rev $507.5-508.5M; sales-led subscription $432-433M; non-GAAP OM ~21%; EPS $0.90-0.92','Elastic Q2 FY27 call, 19-Nov-26'),
  g('2Q27','FY guide (mgmt)','FY27: rev $2.000-2.008B; sales-led sub $1.682-1.690B; OM ~19.5% (raised); EPS $3.35-3.41; adj FCF margin 21.5%','Elastic Q2 FY27 call, 19-Nov-26'),
  g('2Q27','Reporting change (mgmt)','From 1Q FY28: sales-led subscription, self-serve subscription (monthly cloud), professional services; cloud split of sales-led annually','Elastic Q2 FY27 call, 19-Nov-26')])
add('FIG',"Rolled to 3Q26 from the 4-Nov-26 call (rev $391.4M, GP $321M, op inc $47M, FCF $42M; EPS as reported). No KPI recast (credits repriced Aug). Q4 guide rev $402-404M; FY26 rev $1.497-1.499B, op inc $158-163M. NDR 131%. 30 rows cut. ",
 [g('3Q26','Reported 3Q26 (mgmt)','Rev $391M (+42-43%), $16M above guide high end; non-GAAP GM 82% (-3pts q/q, agent inference); op inc $47M (12%); FCF $42M; NDR 131%; +600 >$10K and +80 >$100K ARR customers','Figma Q3 26 call, 4-Nov-26'),
  g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $402-404M (+33% at mid)','Figma Q3 26 call, 4-Nov-26'),
  g('3Q26','FY guide (mgmt)','FY26 (raised): rev $1.497-1.499B (~42%); non-GAAP op inc $158-163M (11%)','Figma Q3 26 call, 4-Nov-26')],
 extra=roll('3Q26','Figma Q3 26 call (4-Nov-26) and reported figures',[('Total Revenue','391.4'),('PF Gross Profit','321'),('PF EBIT','47'),('PF Diluted EPS','$0.10'),('Adjusted FCF','42')]))
add('GLOB',"No recast; AI Pods / Glob.AI run rate $106.6M (vs $52.8M in June). Q4 guide rev $596-604M, adj OM 13.5-14.5%, EPS $1.43-1.53; FY26 rev $2,429-2,437M, EPS $5.77-5.87. Optimisation program complete ($59.7M). 81 rows cut. ",
 [g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $596-604M; adj OM 13.5-14.5%; adj EPS $1.43-1.53 (43.3M shares)','Globant Q3 26 call, 19-Nov-26'),
  g('3Q26','FY guide (mgmt)','FY26: rev $2,429-2,437M; adj OM 13.5-14.5%; adj EPS $5.77-5.87','Globant Q3 26 call, 19-Nov-26'),
  g('3Q26','AI (mgmt)','AI Pods run rate $106.6M (Jun $52.8M); rev +1.5% y/y ex new markets (-1% incl.)','Globant Q3 26 call, 19-Nov-26')])
add('VRSN',"No recast ($7.5M loss on assets held for sale, -$0.06 EPS). No quarterly guide; FY26 rev $1.755-1.760B, op inc $1.188-1.192B, domain base growth 6.5-7.0%, capex $55-65M. No VA coverage in the view. 67 rows cut. ",
 [g('3Q26','FY guide (mgmt)','FY26: rev $1.755-1.760B; op inc $1.188-1.192B; domain base growth 6.5-7.0% (raised); capex $55-65M; tax 22-25%','VeriSign Q3 26 call, 22-Oct-26'),
  g('3Q26','KPIs (mgmt)','Domain base 182.5M (+6.1%); new registrations 13.1M (record); renewal rate 74.3% (est.); FCF $261M','VeriSign Q3 26 call, 22-Oct-26')])
add('NTNX',"No recast. Q2 guide rev $820-830M, OM 27-28%; FY27 rev $3.18-3.23B (unchanged), OM 24.5-25.5% (+50bps), FCF $875-975M. Q1 ties: rev $772.4M, ARR $2.633B, EPS $0.73. ",
 [g('1Q27','Next-qtr guide (mgmt)','2Q27: rev $820-830M; non-GAAP OM 27-28%; ~295M shares','Nutanix Q1 FY27 call, 24-Nov-26'),
  g('1Q27','FY guide (mgmt)','FY27: rev $3.18-3.23B (unch); OM 24.5-25.5% (+50bps); FCF $875-975M (~29% margin at mid)','Nutanix Q1 FY27 call, 24-Nov-26')])
add('PATH',"No recast (FX impact now shown vs prior guide and y/y). Q3 guide rev $440-445M, ARR $1.992-1.997B, op inc ~$100M; FY27 rev $1.789-1.794B, ARR $2.065-2.070B, op inc ~$445M. Q3 print due early Dec. EBIT label shortened in the read (fix_lbl.py). ",
 [g('2Q27','Next-qtr guide (mgmt)','3Q27: rev $440-445M; ARR $1.992-1.997B; non-GAAP op inc ~$100M','UiPath Q2 FY27 call, 3-Sep-26'),
  g('2Q27','FY guide (mgmt)','FY27: rev $1.789-1.794B; ARR $2.065-2.070B; op inc ~$445M; adj FCF ~$425M; GM ~84%','UiPath Q2 FY27 call, 3-Sep-26')])
add('PAYC',"No recast. No Q4 guide; FY26 raised to rev $2.213-2.218B (~8%), recurring & other up nearly 9%, adj EBITDA $1.069-1.079B (48.5% at mid). ",
 [g('3Q26','FY guide (mgmt)','FY26 (raised): rev $2.213-2.218B; recurring & other +~9%; adj EBITDA $1.069-1.079B (48.5% mid); capex ~6% of rev; interest on funds ~$107M','Paycom Q3 26 call, 4-Nov-26'),
  g('3Q26','Reported 3Q26 (mgmt)','Rev $544M (+10%); recurring & other $519M (+11%); adj EBITDA $268M (49.3%); EPS $3.37','Paycom Q3 26 call, 4-Nov-26')])
add('SOUN',"LivePerson closed 4-Sep-26 (~$14M in Q3); revenue mix shifted to ~90% over-time. FY26 rev $250-260M (tightened); FY27 rev $350-400M (reaffirmed); adj EBITDA positive within 2H27; adj EBITDA a numeric guide metric from 2027. VA has no EPS series. ",
 [g('3Q26','FY guide (mgmt)','FY26 rev $250-260M (tightened from $230-260M); FY27 rev $350-400M (reaffirmed); adj EBITDA positive within 2H27; >=$120M annualised cost cuts','SoundHound Q3 26 call, 5-Nov-26'),
  g('3Q26','Reported 3Q26 (mgmt)','Rev $62.4M (+48%); non-GAAP GM 50.3% (-9pts y/y); cash >$200M; LivePerson ~26 days (~$14M)','SoundHound Q3 26 call, 5-Nov-26')])
for t,d in S.items():
    json.dump(d,open(f'{W}/supplements/{t}.json','w'),indent=1)
print(len(S),'supplements')

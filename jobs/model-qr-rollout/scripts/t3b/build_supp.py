"""Build supplements/<T>.json for batch t3b: filed guidance text rows, roll blocks, old-basis hides, notes (from filings.md)."""
import json,re,os
W='/tmp/claude-0/-home-user-Claude/b413506f-b7be-5745-bccd-1f107e632235/scratchpad/qr_t3b'
R='Revenue & guidance'
def g(col,label,text,src): return {'section':R,'kind':'gd','label':label,'v':{col:text},'src':src}
def act(label,v,section=None):
    a={'label':re.escape(label),'v':v}
    if section: a['section']=section
    return a
S={}
# ---- TDC: roll to 3Q26
src='Teradata Q3 2026 8-K, 5-Nov-26'
S['TDC']={'notes':"Rolled to 3Q26 from the 5-Nov-26 release (model last 2Q26). No reporting change. Q4 guide: recurring rev -2% to -4% y/y, total rev -4% to -6%, EPS $0.58-0.62. FY26: ARR +2-4% (reaffirmed), recurring +1-2%, EPS raised to $2.86-2.90, adj FCF $330-350M. Old Data & Analytics geography rows hidden. ",
 'roll':{'last_reported':'3Q26','src':src,'actuals':[act('Total Revenue (LT 2021: 4B run rate)',{'3Q26':'399.0'}),act('Recurring Revenue',{'3Q26':'359.0'}),
   act('PF Diluted EPS',{'3Q26':'$0.70'}),act('Net Cash flow from Operations',{'3Q26':'91.0'}),act('FCF (LT 2021: 600m run rate)',{'3Q26':'85.0'}),
   act('ARR',{'3Q26':'1,512'}),act('Public cloud ARR (Over $1bn Cloud ARR)',{'3Q26':'700'})]},
 'rows':[g('3Q26','Next-qtr guide (mgmt)','4Q26: recurring rev -2% to -4% y/y; total rev -4% to -6% y/y; EPS $0.58-0.62',src),
   g('3Q26','FY guide (mgmt)','FY26: total ARR +2-4% (reaffirmed); recurring rev +1-2%; total rev -1% to flat; EPS $2.86-2.90 (raised); adj FCF $330-350M',src),
   g('3Q26','Reported 3Q26 (mgmt)','Non-GAAP GM 60.7%; op margin 21.8%; adj FCF $96M',src)],
 'hide':['Data and Analytics','America-Data and Analytics','International- Data and Analytics','Cloud net expansion rate']}
src='Atlassian Q1 FY27 shareholder letter, 5-Nov-26'
S['TEAM']={'notes':"No reporting change (Server no longer shown). Q2 FY27 guide rev $1,825-1,835M, non-GAAP op margin 26.0%. FY27 raised: rev ~+13.75%, cloud ~+26%, op margin 25.5%. ",
 'rows':[g('1Q27','Next-qtr guide (mgmt)','2Q27: rev $1,825-1,835M; cloud ~+27%; DC ~-14%; non-GAAP GM 86.5%; op margin 26.0%',src),
   g('1Q27','FY guide (mgmt)','FY27 (raised): rev ~+13.75% (prior 13.0%); cloud ~+26% (25.5%); DC ~-16% (-17%); op margin 25.5% (25.0%); Sub ARR +18.5%',src),
   g('1Q27','Reported 1Q27 (mgmt)','Cloud $1,302.5M (+31%); DC $390.7M (+5%); Sub ARR $6,812M (+22.5%); RPO $4.7B (+44%); FCF $462.6M',src)]}
src='ServiceTitan Q2 FY27 8-K, 8-Sep-26'
S['TTAN']={'notes':"No reporting change. Q3 FY27 guide rev $285-287M, op inc $29-30M; FY27 rev $1,139-1,144M, op inc $152-154M. Q3 FY27 print due early Dec. ",
 'rows':[g('2Q27','Next-qtr guide (mgmt)','3Q27: rev $285-287M; non-GAAP op inc $29-30M',src),
   g('2Q27','FY guide (mgmt)','FY27: rev $1,139-1,144M; non-GAAP op inc $152-154M',src),
   g('2Q27','Reported 2Q27 (mgmt)','Platform rev $284.5M (+22%); usage $72.1M; GTV $26.8B (+17%); FCF $50.5M',src)]}
src='Synopsys Q3 FY26 8-K, 26-Aug-26'
S['SNPS']={'notes':"Two segments: Design Automation (incl. Ansys) and Design IP; Software Integrity discontinued, OSG/PowerArtist and Processor IP divested. Old-basis IP & System Integration and Software Integrity rows hidden. Q4 FY26 guide rev $2,530-2,580M, EPS $4.10-4.16; FY26 raised to rev $9,690-9,740M, EPS $15.04-15.10. ",
 'rows':[g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $2,530-2,580M; EPS $4.10-4.16',src),
   g('3Q26','FY guide (mgmt)','FY26 (raised): rev $9,690-9,740M; op margin ~41.5%; EPS $15.04-15.10; OCF ~$2.8B; FCF ~$2.6B',src),
   g('3Q26','Reported 3Q26 (mgmt)','Design Automation $2,003.0M (adj op margin 45.2%); Design IP $473.8M (26.5%); op margin 41.6%',src)],
 'hide':[r'IP & System Integration\(Old segmentation\)','Software Integrity']}
src='Fortinet Q3 2026 prepared remarks, 28-Oct-26'
S['FTNT']={'notes':"No recast (new SASE Firewall pillar disclosure, billings +31%). Q4 guide billings $2.775-2.925B, rev $2.155-2.245B, EPS $0.93-0.95; FY26 raised (billings $9.568-9.718B, rev $8.125-8.215B, EPS $3.54-3.58). 163 bottom rows of the wide tab cut by the connector. ",
 'rows':[g('3Q26','Next-qtr guide (mgmt)','4Q26: billings $2.775-2.925B; rev $2.155-2.245B; GM 78-80%; op margin 35.5-37.5%; EPS $0.93-0.95',src),
   g('3Q26','FY guide (mgmt)','FY26 (raised): billings $9.568-9.718B; rev $8.125-8.215B; service $5.15-5.17B; GM 79.7-80.3%; op margin 36.5-37.5%; EPS $3.54-3.58; capex $390-420M',src),
   g('3Q26','Reported 3Q26 (mgmt)','Billings $2.34B (+29%); product $765M (+37%); service $1.31B (+13%); FCF $865M',src)]}
src='GoDaddy Q3 2026 prepared remarks, 29-Oct-26'
S['GDDY']={'notes':"Segments A&C / Core Platform (no recast); old Domains / Business Applications / Hosting rows (model extrapolations) hidden. New KPI: Airo annualized bookings >$100M. No numeric Q4 guide; FY26 rev toward high end of $5.215-5.255B, NEBITDA margin >33%, FCF ~$1.8B. Investor Night 1-Dec-26 not reviewed. ",
 'rows':[g('3Q26','FY guide (mgmt)','FY26: rev toward high end of $5.215-5.255B; A&C ~+10%; Core ~+4%; NEBITDA margin >33% (reaffirmed); FCF ~$1.8B (reaffirmed). No numeric Q4 guide',src),
   g('3Q26','Reported 3Q26 (mgmt)','A&C $524M (+9%, seg EBITDA 47%); Core $818M (+4%, 33%); bookings $1.4B (+6%); NEBITDA $449M; FCF $481M; ARR $4.5B; Airo run-rate >$100M',src)],
 'hide':['Domains','Business Applications','Hosting and Presence']}
src='Global-E Q3 2026 6-K, 18-Nov-26'
S['GLBE']={'notes':"From 3Q26 adj EBITDA and non-GAAP NI exclude acquisition costs (Passport) and non-GAAP NI excludes the $49.0M valuation-allowance release. Q4 guide rev $464-488M, adj EBITDA $113.5-123.5M; FY26 midpoints raised. ",
 'rows':[g('3Q26','Next-qtr guide (mgmt)','4Q26: GMV $3,085-3,245M; rev $464-488M; adj EBITDA $113.5-123.5M',src),
   g('3Q26','FY guide (mgmt)','FY26 (raised): GMV $8,957-9,117M (prior 8,810-9,110); rev $1,329-1,353M (1,305-1,355); adj EBITDA $290-300M (278-300)',src),
   g('3Q26','Reported 3Q26 (mgmt)','GMV $2,042M (+35%); service fees $134.0M; fulfillment $180.1M; adj EBITDA $63.7M (20.3%); FCF $66.4M',src)]}
src='GitLab Q3 FY27 8-K, 1-Dec-26'
S['GTLB']={'notes':"Rolled to 3Q27 from the 1-Dec-26 release (model last 2Q27). No reporting change (ARR now includes Flex; ~$6M Flex rev-timing impact). Q4 FY27 guide rev $312-314M, op inc $33-35M, EPS $0.19-0.20; FY27 raised to rev $1,156-1,158M. RPO, cRPO and >$5k customers not in the release. VA not yet updated for 3Q27. ",
 'roll':{'last_reported':'3Q27','src':src,'actuals':[act('Total Revenue (MT target:1bn)',{'3Q27':'293.6'}),act('Subscription—self-managed and SaaS',{'3Q27':'273.6'}),
   act('License—self-managed and other',{'3Q27':'20.0'}),act('PF Gross Profit',{'3Q27':'249.4'}),act('PF S&M',{'3Q27':'102.8'}),act('PF R&D',{'3Q27':'60.7'}),
   act('PF G&A',{'3Q27':'42.4'}),act('PF Total OPEX',{'3Q27':'205.9'}),act('PF EBIT',{'3Q27':'43.4'}),act('PF Diluted EPS',{'3Q27':'$0.24'}),act('CFO',{'3Q27':'63.5'}),
   act('PF Adjusted FCF',{'3Q27':'51.0'}),act('$100k ARR Customers',{'3Q27':'1,643'}),act('Dollar-Based Net Retention Rate (DBNR)',{'3Q27':'119.0%'})]},
 'rows':[g('3Q27','Next-qtr guide (mgmt)','4Q27: rev $312-314M; non-GAAP op inc $33-35M; EPS $0.19-0.20',src),
   g('3Q27','FY guide (mgmt)','FY27 (raised): rev $1,156-1,158M; non-GAAP op inc $156-158M; EPS $0.90-0.91',src)]}
src='Guidewire Q4 FY26 8-K, 3-Sep-26; hx acquisition call, 27-Oct-26'
S['GWRE']={'notes':"Non-GAAP recast to exclude unrealized FX and acquisition holdback. Agreed 27-Oct-26 to buy hyperexponential (~$1.7B cash + up to $0.4B earn-out; close FQ2, >650 bps inorganic ARR growth in FY27; FY27 outlook update on Q1 call). Q1 FY27 guide rev $372-378M, op inc $64-70M; FY27 rev $1,707-1,727M, op inc $403-423M, ARR $1,450-1,460M. Q1 FY27 print due early Dec. ",
 'rows':[g('4Q26','Next-qtr guide (mgmt)','1Q27: ARR $1,253-1,259M; rev $372-378M; non-GAAP op inc $64-70M',src),
   g('4Q26','FY guide (mgmt)','FY27: ARR $1,450-1,460M; sub & support $1,240-1,246M; rev $1,707-1,727M; op inc $403-423M; OCF $445-465M (pre-hx deal)',src),
   g('4Q26','Reported 4Q26 (mgmt)','ARR $1,242M (+19% cc); fully ramped ARR $1,578M (+22%); FCF $276.7M',src)]}
src='Gartner Q3 2026 8-K, 3-Nov-26'
S['IT']={'notes':"Rolled to 3Q26 from the 3-Nov-26 release (model last 2Q26). Research segment now labelled Insights; Digital Markets divested Feb-26 (prior-year rev incl $55M). FY26 guide raised (ranges in IR supplement only, not filed). No quarterly guide. Opex sub-lines R&D and G&A are zero in the model and hidden. 126 bottom rows of the wide tab cut. ",
 'roll':{'last_reported':'3Q26','src':src,'actuals':[act('Total Revenue',{'3Q26':'1,504.8'}),act('Reported EBIT',{'3Q26':'281.1'}),act('PF Diluted EPS',{'3Q26':'$3.59'}),
   act('CFO',{'3Q26':'294.0'}),act('FCF',{'3Q26':'275.0'})]},
 'rows':[g('3Q26','FY guide (mgmt)','FY26: revenue, adj EBITDA, adj EPS and FCF guidance raised (ranges in IR supplement, not in release); no quarterly guide',src),
   g('3Q26','Reported 3Q26 (mgmt)','Insights $1,292.4M (+1.7%); Conferences $86.0M; Consulting $126.4M; adj EBITDA ~$364M; CV $5.3B (+2.5% FX-neutral; GTS $4.0B, GBS $1.3B)',src)],
 'hide':['PF R&D','PF G&A']}
src='Klaviyo Q3 2026 8-K, 4-Nov-26'
S['KVYO']={'notes':"No recast (new non-GAAP add-back for acquired-intangible amortization; new adj FCF). Q4 guide rev $421-425M, op inc $66.5-69.5M; FY26 rev raised to $1,537-1,541M. 88 bottom rows of the wide tab cut. ",
 'rows':[g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $421-425M; non-GAAP op inc $66.5-69.5M',src),
   g('3Q26','FY guide (mgmt)','FY26 (rev raised): rev $1,537-1,541M; non-GAAP op inc $233-236M',src),
   g('3Q26','Reported 3Q26 (mgmt)','Customers >211k; >$50k ARR 4,725 (+33%); NRR 108%; FCF $24.8M (adj $40.1M); 22% of ARR from 3+ product customers',src)]}
src='monday.com Q3 2026 6-K, 9-Nov-26'
S['MNDY']={'notes':"New KPI AI ARR ($36M); adj FCF now excludes restructuring cash (2026 Restructuring Plan). Q4 guide rev $380-382M (~14%), op inc $68-70M; FY26 rev $1,473-1,475M, op inc $268-270M, adj FCF $282-288M. ",
 'rows':[g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $380-382M (~14% y/y); non-GAAP op inc $68-70M',src),
   g('3Q26','FY guide (mgmt)','FY26: rev $1,473-1,475M; non-GAAP op inc $268-270M; adj FCF $282-288M',src),
   g('3Q26','Reported 3Q26 (mgmt)','AI ARR $36M; >$50k 5,038 (+26%); >$100k 2,127 (+33%); NDR 108%; FCF $15.8M (adj $63.0M)',src)]}
src='Netskope Q2 FY27 8-K, 2-Sep-26'
S['NTSK']={'notes':"No recast. Q3 FY27 guide rev $227-229M, op margin ~-8%; FY27 rev $888-892M, op margin ~-9%, FCF margin ~2%. Q3 FY27 print due early Dec. ",
 'rows':[g('2Q27','Next-qtr guide (mgmt)','3Q27: rev $227-229M; non-GAAP op margin ~(8)%; EPS $(0.03)-(0.04)',src),
   g('2Q27','FY guide (mgmt)','FY27: rev $888-892M; GM ~77%; op margin ~(9)%; EPS $(0.15); FCF margin ~2%',src),
   g('2Q27','Reported 2Q27 (mgmt)','ARR $899M (+27%); GM 77%; FCF $(29.8)M',src)]}
src='Okta Q3 FY27 8-K, 1-Dec-26'
S['OKTA']={'notes':"Rolled to 3Q27 from the 1-Dec-26 release (model last 2Q27). No reporting change (fixed 21% non-GAAP tax rate). Q4 FY27 guide rev $837-841M, op inc $206-210M, EPS $0.97-0.99; FY27 rev $3.241-3.245B, EPS $3.98-4.00. Non-GAAP opex lines and customer KPIs not in the release. VA not yet updated for 3Q27. ",
 'roll':{'last_reported':'3Q27','src':src,'actuals':[act('Total Revenue (LT: 2026 - 4bn)',{'3Q27':'834'}),act('Subscription Rev',{'3Q27':'819.0'}),
   act('PF Operating Profit',{'3Q27':'223.0'}),act('PF Diluted EPS',{'3Q27':'$1.04'}),act('Net Cash flow from Operations',{'3Q27':'230.0'}),act('FCF',{'3Q27':'225.0'}),
   act('Current RPO',{'3Q27':'2,671'}),act('Total RPO',{'3Q27':'5,019'})]},
 'rows':[g('3Q27','Next-qtr guide (mgmt)','4Q27: rev $837-841M (+10-11%); cRPO $2.818-2.828B; non-GAAP op inc $206-210M; EPS $0.97-0.99; FCF $238-248M',src),
   g('3Q27','FY guide (mgmt)','FY27: rev $3.241-3.245B (+11%); non-GAAP op inc $846-850M; EPS $3.98-4.00; FCF $960-970M',src),
   g('3Q27','Reported 3Q27 (mgmt)','Non-GAAP GM 82%; op margin 27%; RPO +17%; cRPO +15%',src)]}
src='Procore Q3 2026 8-K, 4-Nov-26'
S['PCOR']={'notes':"DroneDeploy acquired (2pts of Q3 growth, in Q4/FY guide); >$100k customer count now organic. Q4 guide rev $420-422M, op margin 15.5-16.0%; FY26 raised to rev $1,557-1,559M, op margin 19.0-19.5%; FY27 op margin target 25%. 143 bottom rows of the wide tab cut. ",
 'rows':[g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $420-422M (incl $19M DroneDeploy); non-GAAP op margin 15.5-16.0%',src),
   g('3Q26','FY guide (mgmt)','FY26 (raised): rev $1,557-1,559M; op margin 19.0-19.5%; FCF margin 18.0% (19.5% ex deal payments). FY27 op margin 25%',src),
   g('3Q26','Reported 3Q26 (mgmt)','RPO $1,809.7M (+28%); cRPO $1,174.2M (+29%); >$100k 2,968 (+14%); GRR 95%; FCF $73.0M',src)]}
src='Qualys Q3 2026 8-K, 9-Nov-26'
S['QLYS']={'notes':"No recast. Q4 guide rev $191-193M, EPS $2.05-2.12; FY26 raised to rev $736.9-738.9M, EPS $8.07-8.14. 90 bottom rows of the wide tab cut. ",
 'rows':[g('3Q26','Next-qtr guide (mgmt)','4Q26: rev $191-193M; non-GAAP EPS $2.05-2.12',src),
   g('3Q26','FY guide (mgmt)','FY26 (raised): rev $736.9-738.9M (prior 732-738); non-GAAP EPS $8.07-8.14 (prior 7.74-7.88)',src),
   g('3Q26','Reported 3Q26 (mgmt)','Adj EBITDA $89.9M (48%); calc current billings $211.9M (+14%); CFO $101.8M',src)]}
src='SentinelOne Q2 FY27 8-K, 27-Aug-26'
S['S']={'notes':"No recast (17% non-GAAP tax rate; adj FCF excludes ITA tax payments). Q3 FY27 guide rev $309-311M, op inc $38-40M; FY27 raised to rev $1.202-1.207B, op inc $124-128M. Q3 FY27 print due early Dec. QR read has no operating-income block (121 bottom rows cut). ",
 'rows':[g('2Q27','Next-qtr guide (mgmt)','3Q27: rev $309-311M; non-GAAP op inc $38-40M; EPS $0.08-0.09',src),
   g('2Q27','FY guide (mgmt)','FY27 (raised): rev $1.202-1.207B; non-GAAP op inc $124-128M; EPS $0.30-0.32',src),
   g('2Q27','Reported 2Q27 (mgmt)','ARR $1,218M (+22%); >$100k 1,715; non-GAAP op inc $30.5M (10%); FCF $(13.2)M',src)]}
src='SAP Q3 2026 quarterly statement, 21-Oct-26'
S['SAP']={'notes':"EUR m. No recast; from 2027 IFRS 18 plus two new non-IFRS adjustments (FX effects, tax-related interest). FY26 cloud rev toward upper end of EUR25.8-26.2bn cc and cloud & software toward upper end of EUR36.3-36.8bn (raised); non-IFRS op profit EUR11.8-12.2bn; FCF ~EUR10bn. QR read has no op profit / EPS block (183 bottom rows cut). ",
 'rows':[g('3Q26','FY guide (mgmt)','FY26: cloud rev toward upper end of EUR25.8-26.2bn cc (raised); cloud & software toward upper end of EUR36.3-36.8bn (raised); non-IFRS op profit EUR11.8-12.2bn; FCF ~EUR10bn; tax ~29%; CCB growth to slightly decelerate',src),
   g('3Q26','Reported 3Q26 (mgmt)','Cloud EUR6,668m (+26%); Cloud ERP Suite EUR5,924m (+29%); CCB EUR24,144m (+28%); non-IFRS op profit EUR3,030m (29.5%); non-IFRS EPS EUR1.89; FCF EUR1,718m',src)]}
src='Varonis Q3 2026 8-K, 3-Nov-26; merger proxy 16-Nov-26'
S['VRNS']={'notes':"Being acquired by Proofpoint (Thoma Bravo) at $49.75/share cash; vote 22-Dec-26, close 1H27. No guidance and no call. 133 bottom rows of the wide tab cut. ",
 'rows':[g('3Q26','FY guide (mgmt)','No guidance (pending Proofpoint acquisition at $49.75/sh; vote 22-Dec-26; close 1H27)',src),
   g('3Q26','Reported 3Q26 (mgmt)','SaaS rev $185.1M; SaaS ARR $774.6M (+42%, +24% ex conversions); non-GAAP op inc $7.6M',src)]}
src='Workday Q3 FY27 prepared remarks, 24-Nov-26'
S['WDAY']={'notes':"No recast; AI SKU ARR >$750M. Q4 FY27 guide subscription ~$2.6B (+10%), op margin 31.7%; FY27 raised to subscription $9.958B, op margin 31.5%; FY28 framework subscription ~+11%, op margin >=33%. ",
 'rows':[g('3Q27','Next-qtr guide (mgmt)','4Q27: subscription rev ~$2.6B (+10%); cRPO +10-11%; PS $155M; non-GAAP op margin 31.7%',src),
   g('3Q27','FY guide (mgmt)','FY27 (raised): subscription $9.958B (+13%); PS $694M; op margin 31.5%; OCF $3.45B; FCF $3.18B. FY28: subscription ~+11%, op margin >=33%',src),
   g('3Q27','Reported 3Q27 (mgmt)','Subscription $2,532M (+13%); cRPO $9,216M (+12.3%); op margin 31.4%; FCF $691M',src)]}
src='Wix Q3 2026 6-K, 10-Nov-26'
S['WIX']={'notes':"Rolled to 3Q26 from the 10-Nov-26 release (model last 2Q26). No segment recast (Base44 inside Creative Subscriptions). FY26 rev low-to-mid-teens and bookings low-teens growth maintained; FCF margin cut to ~16% (from high teens) on Base44 marketing; Q4 rev growth low double digits. Nir Zohar named co-CEO. ",
 'roll':{'last_reported':'3Q26','src':src,'actuals':[act('Total Revenue (2025: 2.5bn) (17% in LT)',{'3Q26':'570.2'}),act('Bookings (Collections (Billings Reported))',{'3Q26':'573.0'}),
   act('Creative Subscriptions Collection',{'3Q26':'407.0'}),act('Business Solutions  Collection',{'3Q26':'166.0'}),act('Creative Subscriptions Revenue',{'3Q26':'406.7'}),
   act('Business Solutions Revenue',{'3Q26':'163.5'}),act('Partner revenue mn',{'3Q26':'212.4'}),act('Transaction revenue mn',{'3Q26':'73.1'}),
   act('Non -GAAP - Creative Subscriptions GP',{'3Q26':'336.9'}),act('Non - GAAP - Business Solutions  GP',{'3Q26':'54.3'}),act('PF Gross Profit',{'3Q26':'391.2'}),
   act('PF Operating Profit',{'3Q26':'68.7'}),act('PF Diluted EPS',{'3Q26':'$1.42'}),act('Net Cash flow from Operations',{'3Q26':'78.3'})]},
 'rows':[g('3Q26','Next-qtr guide (mgmt)','4Q26: rev growth low double digits y/y; bookings growth to lag revenue',src),
   g('3Q26','FY guide (mgmt)','FY26: rev growth low-to-mid teens (maintained); bookings low teens (maintained); FCF margin ex deal/restructuring ~16% (cut from high teens)',src),
   g('3Q26','Reported 3Q26 (mgmt)','Total ARR $2,021.5M (+15%); Base44 ARR nearing $250M; FCF $74.5M',src)]}
for t,s in S.items():
    p=f'{W}/supplements/{t}.json'
    old=json.load(open(p)) if os.path.exists(p) else {}
    s['rows']=s.get('rows',[])+[r for r in old.get('rows',[]) if r.get('cons')]
    json.dump(s,open(p,'w'),indent=1)
print(len(S),'supplements written')

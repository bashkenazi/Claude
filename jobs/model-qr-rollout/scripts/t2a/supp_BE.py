from lib import *
d=doc('BE'); S='Segments'
src="Bloom Energy Q3 2026 earnings release (8-K, 22-Oct-26), Quartr"
g=lambda l,n=1: rowv(d,l,S,nth=n,kind='gd')
def upd(v,x): v=dict(v); v.update(x); return v
A=lambda sec,l,v,kind='main',**k: dict(section=sec,label=l,v=v,kind=kind,**k)
GP='PF Gross Profit'; EB='PF EBIT'
mv="SRS model guide row (moved from Segments); 3Q26 from "+src
rows=[A("Gross profit","Gd: FY gross profit (implied)",upd(g('A - Implied GP'),{"3Q26":"1,530"}),"gd",src=mv,after=GP),
 A("Gross profit","Gd: FY GM",upd(g('% Rev Reported'),{"3Q26":"34.0%"}),"gd",src=mv,after=GP),
 A("Operating income","Gd: FY EBIT low",upd(g('Low'),{"3Q26":"960"}),"gd",src=mv,after=EB),
 A("Operating income","Gd: FY EBIT high",upd(g('High'),{"3Q26":"1,030"}),"gd",src=mv,after=EB),
 A("Operating income","Gd: FY EBIT midpoint",upd(g('A - EBIT'),{"3Q26":"995"}),"gd",src=mv,after=EB),
 A("Segments","Product revenue",{"3Q26":"1,073.6"},src=src),A("Segments","Installation revenue",{"3Q26":"84.9"},src=src),
 A("Segments","Service revenue",{"3Q26":"67.6"},src=src),A("Segments","Electricity revenue",{"3Q26":"9.8"},src=src),
 A("Operating expenses","PF Total opex",{"3Q26":"140.5"},src=src),
 A("Commentary","Guidance · Q3 release",{"3Q26":"FY26 raised (3rd time): revenue $4.4-4.6B (+122% mid), non-GAAP GM ~34%, op. income $960M-1,030M, EPS $3.10-3.40; no Q4 or 2027 guide"},"note",src=src)]
sup={"notes":"The newest file in the folder, BE v26.xlsx, is a Marvell (MRVL) model saved under the BE name, so BE v23 is used. v23 was not rolled for 3Q26: rolled from the Q3 release (revenue $1,235.8M +138% y/y; product $1,073.6M; non-GAAP GM 34.5%; non-GAAP opex $140.5M, no S&M/R&D/G&A split; op. income $285.7M / 23.1%; EPS $0.94; CFO $(27.1)M on a $430M contract-asset build; FCF $(180.6)M = CFO less capex). FY26 guide raised to $4.4-4.6B, GM ~34%, op. income $960M-1,030M, EPS $3.10-3.40; model FY26E $4.11B is below the guide. No reporting-basis change. FY guide rows for GP and EBIT sat under placeholder rows in Segments and are moved. Model VA rows kept (older vintage).",
"roll":{"last_reported":"3Q26","src":src,"actuals":[
 A("Revenue & guidance","Total Revenue.*",{"3Q26":"1,235.8"}),
 A("Revenue & guidance","Low",{"3Q26":"4,400"},"gd",nth=2),A("Revenue & guidance","High",{"3Q26":"4,600"},"gd",nth=2),A("Revenue & guidance","A - Total Revenue",{"3Q26":"4,500"},"gd"),
 A("Gross profit","PF Gross Profit",{"3Q26":"426.2"}),
 A("Operating income","PF EBIT",{"3Q26":"285.7"}),
 A("EPS","PF Diluted EPS",{"3Q26":"$0.94"}),
 A("EPS","Low",{"3Q26":"3.10"},"gd"),A("EPS","High",{"3Q26":"3.40"},"gd"),A("EPS","A - PF EPS",{"3Q26":"3.25"},"gd"),
 A("Cash flow","CFO",{"3Q26":"(27.1)"}),A("Cash flow","FCF",{"3Q26":"(180.6)"})]},
"hide":["4Q","1Q","2Q","3Q"],
"hide_sub":[{"section":"Commentary","label":".*"},{"label":"SRS vs VA margin \\(calc\\)"}],
"rows":rows,
"headers":[{"section":S,"before":"Product revenue \\(filed\\)","label":"Revenue by type"}],
"indent":[{"section":S,"label":"(Product|Installation|Service|Electricity) revenue.*","level":1},{"section":"Operating expenses","label":"PF (S&M|R&D|G&A)","level":1}]}
save('BE',sup)

"""CRM QR header: year row (2007A..) + month row (Apr-06..) -> write fiscal labels (1Q07A / FY16A) into the month row.
FY ends Jan: Apr->Q1, Jul->Q2, Oct->Q3, Jan->Q4 of FY(year+1 for Apr/Jul/Oct). Actuals through LAST (e.g. Jul-26). Header labels only. usage: fix_crm.py file LAST"""
import re,sys
f,last=sys.argv[1],sys.argv[2]; L=open(f).read().split('\n')
mi=next(i for i,l in enumerate(L) if sum(1 for c in l.split('\t') if re.fullmatch(r'\s*[A-Z][a-z]{2}-\d\d\s*',c))>20)
c=L[mi].split('\t'); MQ={'Apr':1,'Jul':2,'Oct':3,'Jan':4}; M={'Jan':1,'Apr':4,'Jul':7,'Oct':10}
lm,ly=last.split('-'); lastkey=(int(ly),M[lm])
yr=L[mi-1].split('\t'); seen_gap=False; n=0
for j,x in enumerate(c):
    m=re.fullmatch(r'\s*([A-Z][a-z]{2})-(\d\d)\s*',x)
    if m and m.group(1) in MQ:
        y=int(m.group(2)); q=MQ[m.group(1)]; fy=y+1 if q<4 else y
        ae='A' if (y,M[m.group(1)])<=lastkey else 'E'
        c[j]=f"{q}Q{fy%100:02d}{ae}"; n+=1
# annual block: cells in the month row that are blank but year row has 20xxA/E after the quarterly block
for j,x in enumerate(yr):
    m=re.fullmatch(r'\s*20(\d\d)([AE])\s*',x)
    if m and j<len(c) and not c[j].strip(): c[j]=f"FY{m.group(1)}{m.group(2)}"; n+=1
L[mi]='\t'.join(c); L[mi-1]='\t'.join('' if re.fullmatch(r'\s*20\d\d[AE]\s*',x) else x for x in yr)
open(f,'w').write('\n'.join(L)); print('fixed',n,'cells in row',mi)
# (second pass applied in session: annual '2016A' cells in the same row -> 'FY16A')

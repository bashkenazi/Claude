"""Header row that mixes 1Q15A quarter labels with 2015A annual labels: rewrite the annual ones as FY15A. Header labels only. usage: fix_fy.py file"""
import re,sys
f=sys.argv[1]; L=open(f).read().split('\n')
for i,l in enumerate(L[:80]):
    c=l.split('\t')
    if sum(1 for x in c if re.fullmatch(r'\s*[1-4]Q\d\d[AE]\s*',x))>20:
        n=0
        for j,x in enumerate(c):
            m=re.fullmatch(r'\s*20(\d\d)\s*([AE])\s*',x)
            if m: c[j]=f"FY{m.group(1)}{m.group(2)}"; n+=1
        L[i]='\t'.join(c); print(f,'row',i,'fy cells',n); break
open(f,'w').write('\n'.join(L))

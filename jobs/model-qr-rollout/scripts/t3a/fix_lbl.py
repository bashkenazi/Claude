"""Shorten model labels whose comment text makes qr_extract misread a main line as a growth/guidance row. Labels only (exact cell match). usage: fix_lbl.py file"""
import sys
R={'Total Revenue (LT target- DD growth) (LT:10-15%)':'Total Revenue (LT: 10-15%)',
   'Total Rev (2021: US IT growth + 2-3% in cc)':'Total Revenue',
   'PF Diluted EPS (2020:~10% growth in constant currency)':'PF Diluted EPS',
   'Total Revenue (Midterm: ~30% sales growth)':'Total Revenue (Midterm: ~30%)',
   'PF EBIT (LT:30% margin)':'PF EBIT (LT: 30%)',
   'PF Total Revenues (FY24 $34- 35bn) (FY26 $50, 17% CAGR)':'PF Total Revenues'}
f=sys.argv[1]; L=open(f).read().split('\n'); n=0
for i,l in enumerate(L):
    c=l.split('\t'); ch=False
    for j,x in enumerate(c[:4]):
        if x.strip() in R: c[j]=R[x.strip()]; ch=True
    if ch: L[i]='\t'.join(c); n+=1
open(f,'w').write('\n'.join(L)); print(f,'relabelled',n)

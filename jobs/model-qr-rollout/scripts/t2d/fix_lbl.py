"""Shorten model labels whose comment text makes qr_extract misread a main line as a growth/guidance row. Labels only. usage: fix_lbl.py file"""
import sys
R={'Total Revenue (LT:3-6% growth)':'Total Revenue (LT: 3-6% gr.)','Total Revenue (2018 exit at industry level growth rate)':'Total Revenue'}
f=sys.argv[1]; L=open(f).read().split('\n'); n=0
for i,l in enumerate(L):
    c=l.split('\t')
    if c[0].strip() in R: c[0]=R[c[0].strip()]; L[i]='\t'.join(c); n+=1
open(f,'w').write('\n'.join(L)); print(f,'relabelled',n)

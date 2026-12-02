"""Shorten model labels whose comment text makes qr_extract misread a main line. Labels only. usage: fix_lbl.py TICKER"""
import sys
W='/tmp/claude-0/-home-user-Claude/b413506f-b7be-5745-bccd-1f107e632235/scratchpad/qr_t3b'
R={'GDDY':{'Total Revenue (2024-26: 6-8%)':'Total Revenue'},
   'SNPS':{'Total Revenue(LT: 15% CAGR':'Total Revenue'}}
t=sys.argv[1]; f=f'{W}/qr/{t}.txt'; L=open(f).read().split('\n'); n=0
for i,l in enumerate(L):
    c=l.split('\t')
    for k,v in R[t].items():
        if c[0].strip().startswith(k): c[0]=v; L[i]='\t'.join(c); n+=1
open(f,'w').write('\n'.join(L)); print(t,'relabelled',n)

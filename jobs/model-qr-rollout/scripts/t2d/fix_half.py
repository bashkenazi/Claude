"""Half-year models (H1'26 / H2'26 headers): relabel H1->2QyyA/E, H2->4QyyA/E using the Actual/Est row. Header only."""
import re,sys
f=sys.argv[1]; L=open(f).read().split('\n')
h=next(i for i,l in enumerate(L) if sum(1 for c in l.split('\t') if re.fullmatch(r"\s*H[12]'\d\d\s*",c))>4)
ae=next(i for i in range(h-1,max(0,h-6),-1) if 'Actual' in L[i])
A=L[ae].split('\t'); C=L[h].split('\t'); n=0
for j,c in enumerate(C):
    m=re.fullmatch(r"\s*H([12])'(\d\d)\s*",c)
    if m:
        fl='A' if j<len(A) and A[j].strip().lower().startswith('act') else 'E'
        C[j]=f"{2 if m.group(1)=='1' else 4}Q{m.group(2)}{fl}"; n+=1
    m=re.fullmatch(r"\s*(\d{4})\s*([AE])\s*",c)
    if m: C[j]=f"FY{m.group(1)[2:]}{m.group(2)}"; n+=1
L[h]='\t'.join(C); open(f,'w').write('\n'.join(L)); print('relabelled',n,'half-year headers in row',h)

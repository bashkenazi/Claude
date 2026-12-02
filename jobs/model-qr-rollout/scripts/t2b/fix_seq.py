"""Repair out-of-sequence quarter labels ('YYYY Qn') in a dump's period header row (header typos only). usage: fix_seq.py file"""
import re,sys
f=sys.argv[1]; L=open(f).read().split('\n'); rx=re.compile(r'^\s*(\d{4})\s*Q([1-4])\s*$')
best=max(range(min(len(L),80)),key=lambda i: sum(1 for c in L[i].split('\t') if rx.match(c)))
c=L[best].split('\t'); prev=None; fixes=[]
for j,x in enumerate(c):
    m=rx.match(x)
    if not m: continue
    y,q=int(m.group(1)),int(m.group(2))
    if prev:
        ey,eq=(prev[0],prev[1]+1) if prev[1]<4 else (prev[0]+1,1)
        if (y,q)!=(ey,eq):
            # only fix isolated typos: next cell continues the expected sequence
            nxt=next((rx.match(z) for z in c[j+1:] if rx.match(z)),None)
            ny,nq=(ey,eq+1) if eq<4 else (ey+1,1)
            if nxt and (int(nxt.group(1)),int(nxt.group(2)))==(ny,nq):
                fixes.append(f"{x.strip()}->{ey} Q{eq}"); c[j]=f"{ey} Q{eq}"; y,q=ey,eq
    prev=(y,q)
L[best]='\t'.join(c); open(f,'w').write('\n'.join(L)); print(f,fixes)

"""Rewrite Claude-template headers (1QFY26 / FY2026 + 'Actual / Estimate' row) to 3Q26A / FY26E so qr_extract finds them.
Only header labels change; no data cells are touched. usage: fix_hdr.py in out"""
import re,sys
L=open(sys.argv[1]).read().split('\n')
ae=next(i for i,l in enumerate(L) if l.startswith('Actual / Estimate'))
fp=next(i for i,l in enumerate(L) if l.startswith('Fiscal Period'))
A=L[ae].split('\t'); F=L[fp].split('\t')
for j,c in enumerate(F):
    f=(A[j].strip() if j<len(A) else '') or 'E'
    m=re.fullmatch(r'\s*([1-4])QFY(\d\d)\s*',c)
    if m: F[j]=f"{m.group(1)}Q{m.group(2)}{f}"; continue
    m=re.fullmatch(r'\s*FY(?:20)?(\d\d)\s*',c)
    if m: F[j]=f"FY{m.group(1)}{f}"
L[fp]='\t'.join(F); open(sys.argv[2],'w').write('\n'.join(L)); print('fixed row',fp)
# second pass: label repeated metric rows inside "Quarterly Guidance" / "Annual Guidance" blocks as "Q - x" / "A - x"
L=open(sys.argv[2]).read().split('\n'); seen=set(); mode=None; n=0
end=next((i for i,l in enumerate(L) if l.startswith('Formulas')),len(L))
for i in range(fp+1,end):
    c=L[i].split('\t'); lab=c[0].strip()
    if not lab: continue
    if re.match(r'quarterly guidance',lab,re.I): mode='Q'; continue
    if re.match(r'annual guidance',lab,re.I): mode='A'; continue
    if re.match(r'(yy|qq|y/y|q/q|%|low|high|not disclosed|consensus|srs|guidance|2h|4q|incremental|\s)',lab,re.I) or lab.startswith('['): continue
    if lab in seen and mode:
        c[0]=f"{mode} - {lab}"; L[i]='\t'.join(c); n+=1
    else:
        seen.add(lab); mode=None
open(sys.argv[2],'w').write('\n'.join(L)); print('relabelled',n)

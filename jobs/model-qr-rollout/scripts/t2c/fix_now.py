"""NOW: blank stray template 'YYYY Qn' labels in the period header row (header labels only) so the 1Q16A-style labels are used."""
import re,sys
f=sys.argv[1]; L=open(f).read().split('\n'); s=next(i for i,l in enumerate(L) if l.startswith('## Sheet'))
c=L[s+5].split('\t'); n=0
for j,x in enumerate(c):
    if re.fullmatch(r'\s*\d{4} Q[1-4]\s*',x): c[j]=''; n+=1
L[s+5]='\t'.join(c); open(f,'w').write('\n'.join(L)); print('blanked',n)

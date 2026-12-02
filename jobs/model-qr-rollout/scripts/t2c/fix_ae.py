"""Header-only fix: set the Actual/Estimate flag row so quarters up to LASTQ (label 'YYYY Qn') and years up to LASTY ('YYYY A/E') read Actual. usage: fix_ae.py file 'YYYY Qn' YYYY"""
import re,sys
f,lq,ly=sys.argv[1],sys.argv[2],int(sys.argv[3]); L=open(f).read().split('\n'); s=next(i for i,l in enumerate(L) if l.startswith('## Sheet'))
hi=next(i for i in range(s,s+12) if sum(1 for x in L[i].split('\t') if re.fullmatch(r'\s*\d{4} Q[1-4]\s*',x))>10)
ai=next(i for i in range(s,hi) if 'Actual' in L[i])
H=L[hi].split('\t'); A=L[ai].split('\t'); A+=['']*(len(H)-len(A))
ly_,lq_=int(lq[:4]),int(lq[-1])
for j,x in enumerate(H):
    m=re.fullmatch(r'\s*(\d{4}) Q([1-4])\s*',x)
    if m: A[j]='Actual' if (int(m.group(1)),int(m.group(2)))<=(ly_,lq_) else 'Est. '; continue
    m=re.fullmatch(r'\s*(\d{4}) ([AE])\s*',x)
    if m:
        a=int(m.group(1))<=ly; A[j]='Actual' if a else 'Est. '; H[j]=f"{m.group(1)} {'A' if a else 'E'}"
L[ai]='\t'.join(A); L[hi]='\t'.join(H); open(f,'w').write('\n'.join(L)); print('fixed rows',ai,hi)

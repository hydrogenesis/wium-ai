"""Offline tests for Theorems 4 and 5. Run without Python optimization."""
if not __debug__: raise RuntimeError("Enable assertions for these tests")
from itertools import product,permutations,accumulate,combinations_with_replacement
from math import factorial
def sr(w):
    sums=list(accumulate(w,initial=0))
    return sums[-1],-min(sums)
def mul(a,b):return a[0]+b[0],max(a[1],b[1]-a[0])
def direct(w,b):
    debt=peak=0
    for z in w:
        b+=z
        if b<0:
            debt+=-b
            b=0
        else:
            repay=min(b,debt)
            b-=repay
            debt-=repay
        peak=max(peak,debt)
    return b,debt,peak
n=ident=exchange=stage=0
for length in range(1,7):
 for group in combinations_with_replacement(range(-2,3),length):
    P=sum(-q for q in group if q<0)
    R=sum(q for q in group if q>0)
    states={k:[] for k in range(5)}
    for word in set(permutations(group)):
        s,r=sr(word)
        assert s==R-P
        n+=1
        for pos in range(length+1):
            x=sr(word[:pos]);y=sr(word[pos:])
            assert mul(x,y)==(s,r)
            assert mul(y,x)==sr(word[pos:]+word[:pos])
            assert (mul(x,y)==mul(y,x))==(max(x[1],y[1]-x[0])==max(y[1],x[1]-y[0]))
            ident+=1
            if x[0]==y[0]==0:
                assert mul(x,y)==mul(y,x)==(0,max(x[1],y[1]))
                exchange+=1
        for b in states:
            cash,debt,h=direct(word,b)
            assert cash-debt==b+s and h==max(0,r-b)
            states[b].append(h)
    for b,peaks in states.items():
        lo,hi=min(peaks),max(peaks)
        assert lo==max(0,P-R-b) and hi==max(0,P-b)
        assert hi-lo==min(R,hi)
        for H in range(0,14):
            a=[v<=H for v in peaks]
            assert (not any(a))==(H<lo)
            assert (any(a) and not all(a))==(lo<=H<hi)
            assert all(a)==(H>=hi)
            stage+=1
print('All checks passed:',n,'ordered flows;',ident,'products;',exchange,'balanced swaps;',stage,'cash and capacity settings')

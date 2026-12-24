"""AI Money I, v1.7 restatement. Exact finite checks, Python 3.9+.
These are regression tests for the paper's examples. They do not attempt to
verify the external wire-length bound or identify any empirical causal effect.
"""
from fractions import Fraction as Q
from itertools import product
from math import log, exp, log2
from collections import Counter
def check(x):
    if not x:
        raise AssertionError('Numerical or combinatorial check failed')
def gain(ms):
    n=len(ms)
    return min(sum(max(d,0) for d in ms),sum(max(-d,0) for d in ms))*Q(1,n)

# Settlement and information. A signal-only change commutes with either
# payment, but it may fail to commute with a branch-selection rule.
check((Q(100-20,2),Q(100,2)-20)==(40,30))
for u,v,s,r in product(range(-2,3),range(-2,3),(0,1),(0,1)):
    choose=lambda signal:u if signal else v
    check(choose(r)-choose(s)==(r-s)*(u-v))
check(gain((3,-1,2))==Q(1,3) and gain((3,-1,2))-Q(1,5)==Q(2,15))
print('PASS 1-3. Two bills, 100 selector checks, gross 1/3 and net 2/15.')
# Use separate liquidity.py for extended enumeration.
check((max(0,100-70-20),max(0,100-20))==(10,80))
check(10<=30<80 and 80-10==70)
print('PASS 4-5. Peaks 10 and 80, headroom 30, additional unused line 70.')
count=0
for capacity,price in product(range(13),range(1,11)):
    for reserve in range(capacity+1):
        remaining=capacity-reserve
        first_failure=price*(remaining+1)
        safe=first_failure-1
        check(safe//price==remaining and (safe+1)//price>remaining)
        for amount in range(18):
            check((amount+reserve>=capacity+1)==(amount>=remaining+1))
        count+=1
print('PASS 6.',count,'one-resource integer budget and reservation cases.')
# T7, x -> x+t vs x -> exp(t)x. For f(x)=x^2/2 the paths are
# 1/2*(x+t)^2*exp(2t) and 1/2*(x*exp(t)+t)^2.
# The difference is tx*(exp(2t)-exp(t)) + t^2/2*(exp(2t)-1).
xvals=(-1,1)
def path_difference(x,t):
    f=lambda z:z*z/2
    return f((x+t)*exp(t))-f(exp(t)*x+t)
for k in (-1,1):
    for den in (50,100,1000,10000):
        t=k/den
        ds=[path_difference(x,t) for x in xvals]
        for x,d in zip(xvals,ds):
            check(abs(d/t**2-x)<3*abs(t))
        check(abs(gain(ds)/t**2-0.5)<1.6*abs(t))
check(gain(xvals)==Q(1,2))
print('PASS 7. Both signs of t, affine pullback example, limiting gain coefficient 1/2.')
# T8: compute the graph chromatic number and the minimum set of deterministic
# binary answers that can cover all three signal profiles, allowing ties.
answers=list(product((-1,1),repeat=2))
def coding(rows):
    edges=[(i,j) for i in range(3) for j in range(i) if any(u*v<0 for u,v in zip(rows[i],rows[j]))]
    chromatic=next(k for k in (1,2,3) if any(all(col[i]!=col[j] for i,j in edges)
                                              for col in product(range(k),repeat=3)))
    def covered(ans):return all(any(all(m*a>=0 for m,a in zip(row,one)) for one in ans) for row in rows)
    alphabet=next(k for k in (1,2,3) if any(covered(a) for a in product(answers,repeat=k)))
    check(chromatic==alphabet)
    check((chromatic>1)==any(gain(col)>0 for col in zip(*rows)))
    return chromatic
counts=Counter(coding(rows) for rows in product(list(product((-1,0,1),repeat=2)),repeat=3))
check(sum(counts.values())==729 and coding([(1,1),(1,-1),(-1,1)])==3)
check(round(1.5*log2(3),3)==2.377)
print('PASS 8. All 729 two-question, three-signal sign tables. Minimum alphabets',dict(sorted(counts.items())))
# Compare adaptive policy, incumbent and fixed benchmark on two states.
a,b=(1,0),(0,1)
fixed=max(sum(a),sum(b))*Q(1,2)
perfect=sum(map(max,zip(a,b)))*Q(1,2)
check((fixed,perfect)==(Q(1,2),1))
check(gain((1,-1))==perfect-fixed and gain((0,0))==0)
check(1200*(perfect-Q(1,10)-fixed)-200==280)
check(1200*(Q(9,10)-Q(1,2))-200==280)
check(gain((1,1))==0)
for catchup,net in ((0,1000),(1,400),(2,-200)):
    check((2-catchup)*120*5-200==net)
print('PASS supply scenarios. Timing alone 1,000 or -200 with complete catch-up. Separate AI comparison 280.')
check(round(100000*(exp(.007)-1),2)==702.46 and round((1-1/1.01)*100,2)==.99)
check(round(log(1/.8),3)==.223 and 72-70-3==-1)
print('PASS identity 9 and corollary 10 examples. See macro.py for symbolic arithmetic checks.')
# Integral of a survival function evaluated on all unit intervals.
n=0
for a,b in product(range(8),repeat=2):
    for q in (Q(1,4),Q(1,2),Q(9,10),Q(1)):
        tot=0
        for k in range(1,8):
            aa,ab=int(a>=k),int(b>=k)
            aj=q*max(aa,ab)+(1-q)*min(aa,ab)
            check(2*aj-aa-ab==(2*q-1)*int(min(a,b)<k<=max(a,b)))
            tot+=aj
        check(tot==q*max(a,b)+(1-q)*min(a,b))
        n+=1
print('PASS',n,'quote schedules including ties and threshold equality.')


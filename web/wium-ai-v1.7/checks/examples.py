"""Independent, offline checks for the v1.7 reading examples. Python 3.9+."""
from fractions import Fraction as F
from itertools import product
from math import log2, log
from random import Random
def test(ok):
    if not ok: raise AssertionError("An arithmetic check did not pass.")
def right(x): return max(0,x)
def debit(x,step):return x/2 if step=="half" else right(x-step)
def run(x,ops):
    for op in ops: x=debit(x,op)
    return x
test([run(F(100),ops) for ops in [[20,"half"],["half",20]]]==[40,30])
test([run(F(100),ops) for ops in [[20,30],[30,20]]]==[50,50])
test([c for c in range(0,101) if (60>=c)!=(70>=c)]==list(range(61,71)))
test([(min(K,1-1+2),min(K,1+2)-1) for K in [2,3]]==[(2,1),(2,2)])
test((F(80-50,100)*20,F(80-50,100)*8)==(6,F(12,5)))
test(8*(1-F(4,5))==F(8,5))
for x in range(161):
    actual=[run(F(x),[20]*i+['half']+[20]*(2-i)) for i in range(3)]
    test(actual==[right(F(x,2)-40+10*i) for i in range(3)])
    if x in (40,60,100): test(len(set(actual))=={40:1,60:2,100:3}[x])
test(round(1.5*log2(3),3)==2.377)
print('PASS repair, billing, meals, storage and all 161 label examples')
# Direct policy enumeration versus min(E m+, E m-). Include unequal weights.
ng=0
for x in product(range(-4,5),repeat=3):
    for weights in [(1,1,1),(1,2,5),(4,0,3)]:
        y=[F(a*b,sum(weights)) for a,b in zip(x,weights)]
        best=max(sum(v*k for v,k in zip(y,policy)) for policy in product([0,1],repeat=3))
        fixed=max(0,sum(y))
        test(best-fixed==min(sum(right(v) for v in y),sum(right(-v) for v in y)))
        if x==(3,-1,2) and weights==(1,1,1):test(best-fixed==F(1,3))
        ng+=1
print('PASS information gain in',ng,'three-signal scenarios')
def peak(cash,seq):
    low=0
    for payment in seq:
        cash+=payment
        low=min(low,cash)
    return -low
for b,P,R in product(range(12),repeat=3):
    test(peak(b,[-P,R])==right(P-b))
    test(peak(b,[R,-P])==right(P-R-b))
test([peak(20,o) for o in [[-100,70],[70,-100]]]==[80,10])
print('PASS 1728 liquidity paths in both orders')
def bounds(B,c,al,ah,cap,qL,qH,fee):
    return right(B-al),min(c,(qH*min(cap,ah-B)-fee)/qL)
n=0
for c,al,ah,cap,qL,qH,fee in product([0,2,4],[99,101,102,104,105],[102,104,106,108],[0,3,6],[F(1,5),F(3,5)],[F(2,5),F(1,4)],[0,F(1,2)]):
    B=100+c
    lo,hi=bounds(B,c,al,ah,cap,qL,qH,fee)
    for u in {F(i,2) for i in range(-2,11)}|{lo,hi}:
        v=(qL*u+fee)/qH
        legal=(0<=u<=c and 0<=v<=cap and B-u<=al and B+v<=ah)
        test((lo<=u<=hi)==legal)
        test(qL*(B-u)+qH*(B+v)-fee==(qL+qH)*B)
        n+=1
test(bounds(104,4,102,108,6,F(3,5),F(2,5),0)==(2,F(8,3)))
test(104-2==102 and 104+2*F(3,2)==107)
test(round(970/5234.6*100,2)==18.53)
print('PASS fiscal ratio, two-state price and bounds in',n,'including empty and endpoint cases')
for j in range(0,121):
    subtotal=min(20+j,100)*F(1,4)
    creator=subtotal+F(1,5)*(100-subtotal)
    others=F(4,5)*(100-subtotal)
    test(creator+others==100 and creator-24==F(min(j,80),5))
test(F(40,5)==8)
choices=[(80,20),(30,70)]
test(sum(max(k) for k in zip(*choices))-max(map(sum,choices))==50)
test(100*F(1,5)*F(1,2)-2==8)
test([(2-days)*120*5-200 for days in (0,1,2)]==[1000,400,-200])
test(round(100*(1-1/1.01),2)==0.99 and log(1.01)>.007)
test(72-max(60,70)-3==-1)
# The 3-quote acceptance example. Discrete support, no field observations.
population=[(0,0,2),(1,2,1),(2,2,2),(3,1,1),(3,2,1),(3,3,3)]
acc=[]
for cash in (1,2,3):
    a=sum(F(w,10)*(v>=cash) for v,t,w in population)
    b=sum(F(w,10)*(t>=cash) for v,t,w in population)
    j=sum(F(w,100)*(9*(max(v,t)>=cash)+(min(v,t)>=cash)) for v,t,w in population)
    acc.append((100*a,100*b,100*j))
test(acc==[(80,80,80),(70,70,78),(50,30,48)])
x,y,z=map(sum,zip(*acc))
test(z-max(x,y)==6 and z-(x+y)/2==16)
print('PASS 121 equity checks, joint claims, production and randomized quote examples')
# Cross-check growth targets using exact positive factors. Growth and inflation
# log rates are compared through their exponential factors (strictly positive).
rng=Random(160)
for _ in range(5000):
    ap,bp,at,bt,mp,np,mt,nt,g,p=[F(rng.randint(1,60),rng.randint(1,30)) for i in range(10)]
    g0=at/ap;g1=bt/bp
    p0=(mt/at)/(mp/ap);p1=(nt/bt)/(np/bp)
    increase=(bt/at)/(bp/ap)
    eta=(nt/mt)/(np/mp)
    h=max(g/g0,p0*eta/p)
    test((g1>=g and p1<=p)==(increase>=h)==(bt-at>=at*((bp/ap)*h-1)))
for _ in range(500):
    rho=F(rng.randint(1,9),10)
    ratios=[]
    for j in range(13):
        cap=rng.randint(1,120)
        a=cap*(rho+(1-rho)*F(rng.randrange(11),10))
        b=cap*F(rng.randrange(1,11),10)
        ratios.append(b/a)
    d=F(1)
    for x,y in zip(ratios,ratios[1:]): d*=y/x
    test(d==ratios[-1]/ratios[0] and d<=1/rho/ratios[0])
print('PASS 5000 joint-target and 500 finite-horizon checks with exact fractions')


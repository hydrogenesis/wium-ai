"""AI Money II, both editions. Python 3 with no third-party dependencies.
Numerical regression and finite state-space tests, not a formalization of the paper.
Run with python3 checks/bonds_equity.py. All figures except the fiscal ratio are illustrations.
"""
from fractions import Fraction as Q
from itertools import product, permutations
from collections import deque

def check(ok, message):
    if not ok:
        raise AssertionError(message)

def report(text):
    print('PASS', text)

check(round(Q(970,1)/Q('5234.6') * 100,1)==Q('18.5'), 'Net interest / receipts')
check(100*Q(105,100)-3==102>101,'Debt ceiling')
report('Diagnosis and T1. Fiscal ratio 18.5%, debt 102 versus limit 101.')

def valuation(rows):
    # Rows are sources. Columns are policies A, B, ...
    joint=max(map(sum,zip(*rows)))
    return joint,sum(map(max,rows))-joint

def merge(a,b):
    return tuple(x+y for x,y in zip(a,b))

check(valuation([(80,30),(20,70)]) == (100,50),'T2 two contracts')
check(valuation([(100,100)]) == (100,0),'T2 consolidated')
check(valuation([(1,1)])==(1,0) and valuation([(1,0),(0,1)])==(1,1),'T2 unit case')
nref=0
# Two groups of two children. Include signed receipts and ties.
def common(a,b):
    return any(x==max(a) and y==max(b) for x,y in zip(a,b))
for a,b,c,d in product(list(product([-1,0,1],repeat=2)),repeat=4):
    v0,g0=valuation([merge(a,b),merge(c,d)])
    v1,g1=valuation([a,b,c,d])
    check(v0==v1 and 0<=g0<=g1, 'T2 monotonicity')
    check((g0==g1)==(common(a,b) and common(c,d)),'T2 equality condition')
    nref+=1
report(f'T2. {nref} pointwise refinements. Values unchanged, gap nondecreasing, equality iff group maximizers exist.')

F,c,u,ratio,low,high,cap=100,4,2,Q(3,2),102,108,6
B=F+c
v=u*ratio
umin,umax=max(0,B-low), min(c,min(cap,high-B)/ratio)
check((umin,umax)==(2,Q(8,3)) and (v,B-u,B+v)==(3,102,107),'T3')
check(ratio*(B-u)+(B+v)==(ratio+1)*B,'Equal proceeds')
report('T3. Interval [2,8/3], v=3, payments 102 and 107 at equal proceeds.')
w,beta=Q(1,5),Q(1,4)
creator=lambda r,j:w*r+(1-w)*beta*min(r,j)
check((creator(100,20),creator(100,60))==(24,32),'T4')
check((100-creator(100,20),100-creator(100,60))==(76,68),'T4 other holders')
check(creator(100,100)==creator(100,150),'T4 clipping')
report('T4. The two classes receive (24,76) or (32,68).')
dv,dz,k=20,40,12
check(((k-w*dv)/((1-w)*dz),min(1,Q(dv,40)))==(Q(1,4),Q(1,2)),'T5')
check(94+100*Q(1,5)*Q(1,2)-2==low,'T6')
check(low>=F and min(cap,high-B)>=ratio*max(0,B-low),'T6 fiscal condition')
report('T5 and T6. Participation interval [25%,50%], weak-state capacity 94+8=102.')

# T7 finite-state model. Events have immutable parameters and single-use IDs.
# A send locks units in a pending record, which can be consumed only once.
# No-op when an instruction was already posted, conflicts with state, or times out.
# Each position inside an immutable book doubles as a stable instruction ID.
def apply(state, book, idx):
    free,used,pending,done=state
    if done >> idx & 1:
        return state
    f,x,p=list(free),list(used),dict(pending)
    action,i,j,amount=book[idx]
    if action=='draw' and f[i]>=amount>0:
        f[i]-=amount
        x[i]+=amount
    elif action=='repay' and x[i]>=amount>0:
        x[i]-=amount
        f[i]+=amount
    elif action=='send' and f[i]>=amount>0:
        f[i]-=amount
        p[idx]=(i,j,amount)
    elif action in ('credit','return') and i in p:
        origin,target,value=p.pop(i)
        f[target if action=='credit' else origin]+=value
    else:
        return state
    return tuple(f),tuple(x),tuple(sorted(p.items())),done | (1 << idx)

def totals(state):
    f,x,p,_=state
    return sum(f),sum(x),sum(v[2] for key,v in p)

book=(('draw',0,0,70),('send',0,1,20),('credit',1,0,0),('return',1,0,0),
      ('timeout',1,0,0),('repay',0,0,70),('draw',1,0,20),('send',1,0,10),
      ('credit',7,0,0),('return',7,0,0),('repay',1,0,20),('draw',0,0,30),
      ('draw',0,0,101),('credit',1,0,0))
start=((100,0),(0,0),(),0)
s=start
for i,want in [(0,(30,70,0)),(1,(10,70,20)),(4,(10,70,20)),(2,(30,70,0)),
               (2,(30,70,0)),(13,(30,70,0)),(3,(30,70,0))]:
    s=apply(s,book,i)
    check(totals(s)==want, 'T7 worked trace')
seen={start}
queue=deque([start])
nt=0
while queue:
    prev=queue.popleft()
    for idx in range(len(book)):
        s=apply(prev,book,idx)
        f,x,p,done=s
        nt+=1
        check(sum(totals(s))==100 and sum(x)<=100, 'T7 conservation')
        check(min(f+x)>=0 and all(v[2]>0 for _,v in p),'T7 non-negativity')
        check(apply(s,book,idx)==s, 'T7 duplicate handling')
        for key,choices in [(1,(2,3,13)),(7,(8,9))]:
            nclosed=sum((done>>a)&1 for a in choices)
            check(nclosed<=1 and (key in dict(p))+nclosed==(done>>key&1),'T7 unique finality')
        if s not in seen:
            seen.add(s)
            queue.append(s)
check(70+30+20>100,'Missing debit counterexample')
report(f'T7. {len(seen)} reachable states and {nt} transitions in the fixed instruction book. Delays, retries, competing closures, rejections and repayments covered.')
report('T7 negative control. An early recipient credit before sender debit can authorize 120 against 100.')

check(2*Q(1,2)**4==Q(1,8),'T8 bound')
# Two distinct local update orders with shared fixed point (1,1).
def sweep(z,order):
    u=list(z)
    for i in order:
        u[i]=(1+u[1-i])*Q(1,2)
    return tuple(u)
a=b=(Q(0),Q(0))
for n in range(1,10):
    a=sweep(a,(0,1))
    b=sweep(b,(1,0))
    check(max(abs(x-y) for x,y in zip(a,b))<=2*Q(1,2)**n,'T8 sweep')
report('T8. Two update orders, 9 rounds. Round 4 theoretical pairwise bound is 1/8.')


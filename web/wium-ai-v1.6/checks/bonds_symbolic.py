"""AI Money II, T2 and T7. Run with z3-solver 4.13.3.0.
All arithmetic is over reals. The transfer protocol assumes serializable commits,
unique closed records, and adequate funds. These checks do not model network faults.
"""
from z3 import Reals, If, Or, And, Not, Solver, unsat

def holds(name, assumptions, result):
    s=Solver()
    s.add(*assumptions, Not(result))
    ans=s.check()
    if ans!=unsat:
        raise ValueError((name,ans))
    print("UNSAT",name)

# T2, two child sources, two candidate policies. Arbitrary real-valued payoffs.
def maximum(a,b):
    return If(a>=b,a,b)
a,b,c,d=Reals('a b c d')
gap=maximum(a,b)+maximum(c,d)-maximum(a+c,b+d)
holds('T2: split of one source, two children and two policies',[],gap>=0)
holds('T2: equality iff common maximizer for those two children',[],
      (gap==0)==Or(And(a>=b,c>=d),And(b>=a,d>=c)))

# T7: inductive step on aggregate totals follows the atomic guards of the paper.
M,f,x,p,v=Reals('M free used pending amount')
def invariant(free,used,pending):
    return And(free>=0,used>=0,pending>=0,free+used+pending==M,used<=M)
holds('T7: initial ledger',[M>=0],invariant(M,0,0))
for action,capacity,after in [
    ('draw',f,(f-v,x+v,p)),
    ('repayment',x,(f+v,x-v,p)),
    ('send',f,(f-v,x,p+v)),
    ('receipt',p,(f+v,x,p-v)),
    ('refund',p,(f+v,x,p-v))
]:
    holds('T7: '+action,[invariant(f,x,p),v>0,v<=capacity],invariant(*after))
holds('T7: rejected, invalid, duplicate or delayed',[invariant(f,x,p)],invariant(f,x,p))
print('No counterexample for these arithmetic claims under the stated guards.')


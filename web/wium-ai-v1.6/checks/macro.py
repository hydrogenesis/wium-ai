"""Algebraic verification of the two macro claims in AI Money I, p. 8.

Use python3 checks/macro.py with z3-solver 4.13.3.0. No data or network is used.
Real log levels are free variables. For the level conversion, strictly positive
real factors stand for exponentials. The logarithm laws and the monotonicity
of exp and log are mathematical premises, not an implementation of transcendental
functions in the solver. The finite-horizon identity is checked by induction.
This checks the accounting argument, not a causal effect of payment timing.
"""
from z3 import Reals, Real, If, Solver, Not, And, Or, unsat, get_version_string

def prove(name, assumptions, statement):
    s=Solver()
    s.set(timeout=15000)
    s.add(*assumptions)
    s.add(Not(statement))
    result=s.check()
    if result != unsat:
        raise AssertionError((name, result, s.reason_unknown() if str(result)=="unknown" else s.model()))
    print("UNSAT",name,"(no counterexample)")

print("Z3",get_version_string())
# A = baseline, B = new rule. p = preceding date, t = current date.
ya,yb,Ya,Yb,na,nb,Na,Nb,gmin,pimax=Reals("ya yb Ya Yb na nb Na Nb gmin pimax")
ga,gb=Ya-ya,Yb-yb
pa,pb=(Na-Ya)-(na-ya),(Nb-Yb)-(nb-yb)
eta=(Nb-Na)-(nb-na)
prev,now=yb-ya,Yb-Ya
delta=now-prev
left,right=gmin-ga,pa-pimax+eta
h=If(left>=right,left,right)
prove("Identity 9 real log growth and deflator differences",[],And(gb-ga==delta,pb-pa==eta-delta))
prove("Identity 9 two targets iff delta reaches the larger threshold",[],
      And(gb>=gmin,pb<=pimax)==(delta>=h))
# For positive production, exponentiate the log inequality
# b_t >= b_(t-1)+h. Let a,b be output today, r = exp(b_prev), k = exp(h).
a,b,r,k=Reals("a b r k")
prove("Identity 9 level form including equality",[a>0,b>0,r>0,k>0],
      (b/a>=r*k)==(b-a>=a*(r*k-1)))
# Independent direct test in levels. Target factors are exp(g*) and exp(pi*).
# growth constraint b/b0 >= G, deflator constraint (n/b)/(n0/b0) <= P.
# The two factors exp(g*-gA) and exp(piA-pi*+eta) simplify to
# G*a0/a and (a0/a)*(n/n0)/P. r = b0/a0.
a0,b0,n0,n,G,P=Reals("a0 b0 n0 n G P")
positive=[x>0 for x in [a,b,a0,b0,n0,n,G,P]]
gterm=G*a0/a
pterm=(a0/a)*(n/n0)/P
hfactor=If(gterm>=pterm,gterm,pterm)
prove("Identity 9 direct real production and nominal spending in levels",positive,
      And(b/b0>=G,(n/b)/(n0/b0)<=P)==(b-a>=a*((b0/a0)*hfactor-1)))
# Corollary 10. The time 0 sum is 0. Verify the unbounded induction step.
binit,partial,gap,util,cap=Reals("binit partial gap util cap")
prove("Corollary 10 zero periods",[prev==binit],prev-binit==0)
prove("Corollary 10 telescoping step",[partial==prev-binit],
      partial+gb-ga==now-binit)
# cap is log of common capacity and util is log(rho).
prove("Corollary 10 capacity upper bound",[Ya>=cap+util,Yb<=cap,util<=0],
      now-binit<=-util-binit)
rho,capacity=Reals('rho capacity')
prove("Corollary 10 output ratio in levels",[capacity>0,a>0,b>0,rho>0,rho<=1,
      a>=rho*capacity,b<=capacity],b/a<=1/rho)
# Recurrence of the lower bound T*gap, checked for the next step.
N=Real("N")
prove("Corollary 10 persistent positive premium induction step",
      [N>=0,gap>0,partial>=N*gap,gb-ga>=gap],partial+(gb-ga)>=(N+1)*gap)
# For any positive gap choose an integer horizon T > (-util-binit)/gap.
# Such a finite T exists by the Archimedean property. The inequality conflicts
# with the capacity bound. The solver test covers all real N, hence integers.
prove("Corollary 10 long-horizon contradiction",[gap>0,N>=0,N*gap>-util-binit,
      partial>=N*gap],partial>-util-binit)
print("PASS. Accounting only. Positive levels, the log laws and the Archimedean property are assumed.")


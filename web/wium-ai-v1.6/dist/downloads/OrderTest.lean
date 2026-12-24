import Std

/-!
AI Money: Noncommutative Monetary Theory (v1.4). Jia Tian.
Finite counts for the one-quote identity and the adjacent-quote construction.
Probabilities may be cleared to integer counts on a common denominator.
The policy's chance of choosing the higher value is q / n. No rounding.
The main text proves the unrestricted probability result and glues the steps.
-/

namespace PaymentOrder

/-- Both accept in b cases. Only one accepts in x+y cases.
    Policy numerator, measured with denominator n times the population size. -/
def guided (b x y q n : Int) := n*b + q*(x+y)

theorem identity (b x y q n : Int) :
    2*guided b x y q n - n*((b+x)+(b+y)) = (2*q-n)*(x+y) := by
  simp only [guided,Int.mul_add,Int.sub_mul,Int.mul_assoc]
  omega

/-- Marginal counts l and r, population m, switching count d.
    The four cell expressions on the right are twice the cell counts. -/
theorem pointwise (m l r d : Int) :
    (l-r ≤ d ∧ r-l ≤ d ∧ d ≤ l+r ∧ d ≤ 2*m-l-r) ↔
    (0 ≤ l+r-d ∧ 0 ≤ d+l-r ∧ 0 ≤ d-l+r ∧ 0 ≤ 2*m-l-r-d) := by
  omega

/-- Larger quote changes the sum of fixed acceptance counts s to t
    and switching count d to e. The two tests are monotonicity of
    the intersection and of the union, each scaled by two. -/
theorem adjacent (s t d e : Int) :
    (e-d ≤ s-t ∧ d-e ≤ s-t) ↔ (t-e ≤ s-d ∧ t+e ≤ s+d) := by
  omega

def need (x y : Int) := max (y-x) 0

/-- Start with counts (b,x,y) for 11,10,01. End with (c,u,v).
    Reserve c cases of 11, then supply any singleton deficits from 11.
    All surplus may drop to 00. The four inequalities are exactly the
    capacity conditions. -/
theorem capacity (b x y c u v : Int) :
    (c ≤ b ∧ c+u ≤ b+x ∧ c+v ≤ b+y ∧ c+u+v ≤ b+x+y) ↔
    need x u + need y v ≤ b-c := by
  unfold need
  omega

/-- A nonnegative flow on the nine allowed edges, with the existing
    00 count carried forward, realizing both sets of marginals. -/
theorem step (b x y z c u v w : Int)
    (h : 0 ≤ b ∧ 0 ≤ x ∧ 0 ≤ y ∧ 0 ≤ z ∧ 0 ≤ c ∧ 0 ≤ u ∧ 0 ≤ v ∧ 0 ≤ w)
    (same : b+x+y+z = c+u+v+w)
    (ord : c ≤ b ∧ c+u ≤ b+x ∧ c+v ≤ b+y ∧ c+u+v ≤ b+x+y) :
    ∃ bx byv bz xx xz yy yz : Int,
      (0 ≤ bx ∧ 0 ≤ byv ∧ 0 ≤ bz ∧ 0 ≤ xx ∧ 0 ≤ xz ∧ 0 ≤ yy ∧ 0 ≤ yz) ∧
      (b=c+bx+byv+bz ∧ x=xx+xz ∧ y=yy+yz) ∧
      (u=xx+bx ∧ v=yy+byv ∧ w=bz+xz+yz+z) := by
  have cap := (capacity b x y c u v).mp ord
  refine ⟨need x u, need y v, b-c-need x u-need y v, u-need x u,
          x-u+need x u, v-need y v, y-v+need y v, ?_⟩
  unfold need at *
  omega

/-- The example uses g=(0,16,16) in percent. If q is a percentage,
    theta=(2q-100)/100. The first adjacent lower bound and the last
    pointwise upper bound force q=90. -/
theorem sharp_example (q : Int)
    (cross : 16*100 ≤ (2*q-100)*(160-140))
    (last : (2*q-100)*(50-30) ≤ 16*100) : q = 90 := by
  omega

end PaymentOrder
#print axioms PaymentOrder.identity
#print axioms PaymentOrder.pointwise
#print axioms PaymentOrder.adjacent
#print axioms PaymentOrder.capacity
#print axioms PaymentOrder.step
#print axioms PaymentOrder.sharp_example


import Std

/-!
AI Money: Noncommutative Monetary Theory, v1.3
Jia Tian, Wium.ai. Lean 4.19.0, Std only.
Two uniform blocks. The head of the list is closest to the only door.
Scores are in silver units, scaled by 100 where the route is uncertain.
Probability inputs p and q are whole percentage points.
-/
namespace Fruit

inductive Lot where
 | apple | pear
 deriving DecidableEq, Repr
open Lot

abbrev Truck := List Lot
def load (s : Truck) (x : Lot) : Truck := x :: s
def pair (x y : Lot) := load (load [] x) y
def face (s : Truck) (x : Lot) : Bool := s.head? == some x
def cargo (s : Truck) : Nat := 5000 * s.length
def deduction (s : Truck) (x : Lot) (loss : Int) :=
  if face s x then (0 : Int) else loss

theorem last_outcome (x y t : Lot) : face (pair x y) t = true ↔ y = t := by
  cases x <;> cases y <;> cases t <;> decide

theorem gross_equal (x y : Lot) :
    cargo (pair x y) = cargo (pair y x) ∧ cargo (pair x y) = 10000 := by
  simp [cargo,pair,load]

theorem observable (x y : Lot) (ne : x ≠ y) :
    pair x y ≠ pair y x ∧ face (pair x y) y = true ∧
    face (pair y x) y = false := by
  cases x <;> cases y <;> first | contradiction | decide

theorem costly (x y : Lot) (ne : x ≠ y) (k : Int) :
    deduction (pair x y) y k = 0 ∧ deduction (pair y x) y k = k := by
  simp [deduction,(observable x y ne).2.1,(observable x y ne).2.2]

/-- A record formed only by a commutative fold on the two lots loses the door test. -/
theorem no_commutative_readout {S : Type} (combine : S → S → S)
    (comm : ∀ a b, combine a b = combine b a) (encode : Lot → S) :
    ¬ ∃ read : S → Bool, ∀ x y : Lot,
        read (combine (encode x) (encode y)) = face (pair x y) apple := by
  rintro ⟨read,h⟩
  have a := h apple pear
  have b := h pear apple
  rw [comm, b] at a
  contradiction

def ticket (d : Lot) := match d with
  | apple => pair pear apple
  | pear => pair apple pear

theorem one_label_suffices (d need : Lot) :
    face (ticket d) need = true ↔ d = need := by
  cases d <;> cases need <;> decide

def other (t : Lot) : Lot := match t with
  | apple => pear
  | pear => apple

/-- p-weighted amount realized after handling. Units: silver x 100. -/
def amount (r d : Lot) (p k : Int) :=
  p * (10000 - deduction (ticket d) r k) +
  (100-p) * (10000 - deduction (ticket d) (other r) k)
def hi (p k : Int) := 1000000 - (100-p)*k
def lo (p k : Int) := 1000000 - p*k

theorem delivery_to_value (r d : Lot) (p k : Int) :
    amount r d p k = if r = d then hi p k else lo p k := by
  cases r <;> cases d <;>
    simp [amount, ticket, other, deduction, face, pair, load, hi, lo,
      Int.mul_sub,Int.sub_mul] <;> omega

theorem width (p k : Int) : hi p k - lo p k = (2*p-100)*k := by
  simp only [hi,lo,Int.sub_mul,Int.mul_assoc]
  omega

theorem ordered (p k : Int) (hp : 50 ≤ p) (hk : 0 ≤ k) :
    lo p k ≤ hi p k := by
  have h : 0 ≤ (2*p-100)*k := Int.mul_nonneg (by omega) hk
  rw [← width] at h
  omega

def first (a b c q : Int) : Int :=
  (if c ≤ a then q else 0) + (if c ≤ b then 100-q else 0)

theorem window (a b c q : Int) (h : b ≤ a) :
    first a b c q - first a b c 50 = if b < c ∧ c ≤ a then q-50 else 0 := by
  unfold first
  by_cases ha : c ≤ a <;> by_cases hb : c ≤ b <;> simp [ha,hb] <;> omega

theorem accept (r : Lot) (p k c q : Int) (hp : 50 ≤ p) (hk : 0 ≤ k) :
    first (amount r r p k) (amount r (other r) p k) c q -
    first (amount r r p k) (amount r (other r) p k) c 50 =
    if lo p k < c ∧ c ≤ hi p k then q-50 else 0 := by
  have ne : r ≠ other r := by cases r <;> decide
  simp only [delivery_to_value, ne, ↓reduceIte]
  exact window _ _ _ _ (ordered p k hp hk)

/-- Gross value of an offered receipt, scaled by 10000. -/
def offered (p k q : Int) := q*hi p k + (100-q)*lo p k

theorem gain (p k q : Int) :
    offered p k q - offered p k 50 = (q-50)*((2*p-100)*k) := by
  rw [← width]
  unfold offered
  simp only [Int.sub_mul,Int.mul_sub]
  omega

theorem direct (p q k fee : Int) :
    (100-p)*k - ((100-q)*k+100*fee) = (q-p)*k - 100*fee := by
  simp only [Int.sub_mul]
  omega

/-- Expected count of accepted lots with no extra handling, per 10000 offers. -/
def cleared (p k c q : Int) :=
  (if c ≤ hi p k then q*p else 0) +
  (if c ≤ lo p k then (100-q)*(100-p) else 0)

theorem all_cleared_gain (p k c q : Int) (ha : c ≤ hi p k) (hb : c ≤ lo p k) :
    cleared p k c q - cleared p k c 50 = (q-50)*(2*p-100) := by
  simp only [cleared,ha,hb,↓reduceIte,Int.mul_sub,Int.sub_mul,
    Int.mul_comm 2 p,← Int.mul_assoc]
  omega

theorem selective_cleared_gain (p k c q : Int) (ha : c ≤ hi p k) (hb : lo p k < c) :
    cleared p k c q - cleared p k c 50 = (q-50)*p := by
  have hn : ¬ c ≤ lo p k := by omega
  simp [cleared,ha,hn,Int.sub_mul]

/-- Expected loss multipliers, scaled by 10000, at successive decision dates. -/
theorem timing (p q : Int) :
    (100-q)*(2*p-100)+100*(100-p) = q*(100-p)+(100-q)*p := by
  simp only [Int.sub_mul,Int.mul_sub,Int.mul_comm 2 p,← Int.mul_assoc]
  omega


/-- Increment relative to taking cash at both nodes. Scale is 10000.
The two thresholds a,b and cash c are in silver x 100. -/
def premium (a b c q : Int) :=
    q * max (a-c) 0 + (100-q) * max (b-c) 0

theorem exercise_gain (a b c q : Int) :
    premium a b c q - premium a b c 50 =
    (q-50) * (max (a-c) 0 - max (b-c) 0) := by
  simp only [premium, Int.mul_sub,Int.sub_mul]
  omega

theorem middle_premium (a b c q : Int) (ha : c ≤ a) (hb : b < c) :
    premium a b c q - premium a b c 50 = (q-50)*(a-c) := by
  rw [exercise_gain]
  congr 1
  omega

theorem cash_worked :
    premium (hi 80 10) (lo 80 10) 999500 90 = 27000 ∧
    premium (hi 80 10) (lo 80 10) 999500 50 = 15000 ∧
    premium (hi 80 10) (lo 80 10) 999800 90 = 0 ∧
    first (hi 80 10) (lo 80 10) 999800 90 = 90 ∧
    first (hi 80 10) (lo 80 10) 999200 90 = 100 := by decide

theorem worked :
    hi 80 10 = 999800 ∧ lo 80 10 = 999200 ∧
    offered 80 10 90 - offered 80 10 50 = 24000 ∧
    first (hi 80 10) (lo 80 10) 999500 90 = 90 ∧
    first (hi 80 10) (lo 80 10) 999500 50 = 50 ∧
    cleared 80 10 999500 90 = 7200 ∧ cleared 80 10 999500 50 = 4000 ∧
    cleared 80 10 999000 90 = 7400 ∧ cleared 80 10 999000 50 = 5000 ∧
    offered 100 10 90 - offered 100 10 50 = 40000 := by decide
end Fruit

#print axioms Fruit.last_outcome
#print axioms Fruit.gross_equal
#print axioms Fruit.observable
#print axioms Fruit.costly
#print axioms Fruit.no_commutative_readout
#print axioms Fruit.one_label_suffices
#print axioms Fruit.delivery_to_value
#print axioms Fruit.width
#print axioms Fruit.ordered
#print axioms Fruit.window
#print axioms Fruit.accept
#print axioms Fruit.gain
#print axioms Fruit.direct
#print axioms Fruit.all_cleared_gain
#print axioms Fruit.selective_cleared_gain
#print axioms Fruit.timing
#print axioms Fruit.worked

#print axioms Fruit.exercise_gain
#print axioms Fruit.middle_premium
#print axioms Fruit.cash_worked

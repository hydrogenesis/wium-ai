import Std

/-!
AI Money: Noncommutative Monetary Theory (v1.4) | Jia Tian
Words describe instruction types. Actual execution requires a fresh, funded
instance of each letter. Contexts are prefix and suffix words. Observations
are supplied by the user of the model and can collect many common tests.
-/
namespace Settlement

section Words
variable {A B X : Type}
def run (step : A → X → X) (s : X) : List A → X
  | [] => s
  | u :: rest => run step (step u s) rest

theorem sequential (step : A → X → X) (s : X) (u v : List A) :
    run step s (u ++ v) = run step (run step s u) v := by
  induction u generalizing s with
  | nil => rfl
  | cons a l ih => exact ih (step a s)

def Eqv (read : List A → B) (u v : List A) :=
  ∀ l r : List A, read (l ++ u ++ r) = read (l ++ v ++ r)

variable (read : List A → B)
theorem eqv_refl (u : List A) : Eqv read u u := fun _ _ => rfl
theorem eqv_sym {u v : List A} (h : Eqv read u v) : Eqv read v u :=
  fun l r => (h l r).symm
theorem eqv_trans {u v w : List A} (h : Eqv read u v) (g : Eqv read v w) :
    Eqv read u w := fun l r => (h l r).trans (g l r)

theorem surround {u v : List A} (h : Eqv read u v) (a b : List A) :
    Eqv read (a ++ u ++ b) (a ++ v ++ b) := by
  intro l r
  simpa only [List.append_assoc] using h (l ++ a) (b ++ r)

theorem compose {u v s t : List A} (h : Eqv read u v) (g : Eqv read s t) :
    Eqv read (u ++ s) (v ++ t) := by
  have left : Eqv read (u ++ s) (v ++ s) := by
    simpa only [List.nil_append] using surround read h [] s
  have right : Eqv read (v ++ s) (v ++ t) := by
    simpa only [List.append_nil] using surround read g v []
  exact eqv_trans read left right

/-- A commutative inventory preserves all tests exactly when every adjacent
    exchange is invisible in every prefix and suffix. -/
theorem permutation_test :
    (∀ a b : A, Eqv read [a,b] [b,a]) ↔
    (∀ u v : List A, u.Perm v → Eqv read u v) := by
  constructor
  · intro h u v p
    induction p with
    | nil => exact eqv_refl read []
    | cons a _ ih => exact compose read (eqv_refl read [a]) ih
    | swap x y l => exact compose read (h y x) (eqv_refl read l)
    | trans _ _ ih jh => exact eqv_trans read ih jh
  · intro h a b
    exact h _ _ (List.Perm.swap b a [])
end Words

/-- A fresh right has one holder. A successful redemption leaves none.
A missing title cannot transfer or redeem. -/
abbrev Title := Option Nat
def pass (s : Title) (i j : Nat) : Title := if s = some i then some j else s
def redeem (s : Title) (i : Nat) : Title × Bool :=
  if s = some i then (none,true) else (s,false)
theorem title_moves (i j : Nat) : pass (some i) i j = some j := by simp [pass]
theorem old_holder (i j : Nat) (ne : i ≠ j) :
    (redeem (pass (some i) i j) i).2 = false := by
  simp [title_moves, redeem, Ne.symm ne]
theorem burn (i j k : Nat) :
    redeem (pass (redeem (some i) i).1 j k) k = (none,false) := by
  simp [redeem,pass]

/-- Face-to-face decision at a common cash alternative. Ties accept. -/
def take (value cash : Int) := decide (cash ≤ value)
theorem window (hi lo cash : Int) (h : lo ≤ hi) :
    take hi cash ≠ take lo cash ↔ lo < cash ∧ cash ≤ hi := by
  unfold take
  by_cases a : cash ≤ hi <;> by_cases b : cash ≤ lo <;> simp [a,b] <;> omega

/-- Repair example. Amounts are integral yuan, and half-bills round down
    in this discrete model. The worked bills divide exactly. -/
def fixed (k due : Nat) := due-k
def half (due : Nat) := due/2
theorem cash_commutes (a b due : Nat) :
    fixed a (fixed b due) = fixed b (fixed a due) := by
  unfold fixed
  omega
theorem repair_gap (n k : Nat) (enough : 2*k ≤ n) :
    half (fixed (2*k) (2*n)) = fixed (2*k) (half (2*n)) + k := by
  unfold fixed half
  omega
theorem repair_values :
    100 - half (fixed 20 100) = 60 ∧ 100 - fixed 20 (half 100) = 70 ∧
    take 60 65 = false ∧ take 70 65 = true := by decide

/-- Capacity, charge and wash are measured in kWh. A wash is feasible
    for the states used here. -/
def charge (cap x : Nat) := min cap (x+2)
def wash (x : Nat) := x-1
theorem energy_balance (cap x : Nat) :
    charge cap x + (x+2-cap) = x+2 := by unfold charge; omega
theorem ample_capacity (cap x : Nat) (has : 1 ≤ x) (room : x+2 ≤ cap) :
    charge cap (wash x) = wash (charge cap x) := by
  unfold charge wash
  omega
theorem battery_values :
    charge 2 (wash 1) = 2 ∧ wash (charge 2 1) = 1 ∧
    charge 3 (wash 1) = 2 ∧ wash (charge 3 1) = 2 := by decide

/-- Cafeteria pass. true is East and false West. The second day always
    uses the other location. Each granted meal is worth 10. -/
def lunch (dayOne card : Bool) : Nat :=
  (if dayOne = card then 10 else 0) + (if (!dayOne) = (!card) then 10 else 0)
theorem either_day (dayOne : Bool) :
    lunch dayOne dayOne = 20 ∧ lunch dayOne (!dayOne) = 0 := by
  cases dayOne <;> decide
theorem flexible (dayOne : Bool) :
    max (lunch dayOne true) (lunch dayOne false) = 20 := by
  cases dayOne <;> decide
/-- q in whole percentage points. Output gains in hundredths of a yuan. -/
theorem meal_gain (q : Int) :
    20*q - 20*50 = 20*(q-50) ∧
    (20-12)*q - (20-12)*50 = 8*(q-50) := by omega
theorem meal_values :
    (20:Nat)*80 - 20*50 = 600 ∧ 8*80 - 8*50 = 240 := by decide

/-- Integer reserves for the two counters. The first failed basket costs three. -/
theorem lunch_capacity (i j : Nat) (h : i+j ≤ 2) :
    (i ≤ 3 ∧ j ≤ 2) ∧ ¬ ((0:Nat) ≤ 3 ∧ (3:Nat) ≤ 2) := by omega

theorem reserve_one_west (i j : Nat) :
    (i ≥ 4 ∨ j+1 ≥ 3) ↔ (i ≥ 4 ∨ j ≥ 2) := by omega

/-- Twice the remaining bill in the unclipped region for n fixed credits,
    each of size k, i of them before halving. -/
def twiceDue (bill n k i : Int) := (bill-i*k)-2*((n-i)*k)
theorem position_formula (bill n k i : Int) :
    twiceDue bill n k i = bill-2*(n*k)+i*k := by
  simp only [twiceDue,Int.sub_mul]
  omega
theorem distinct_positions (bill n k i j : Int) (hk : k > 0) (h : i < j) :
    twiceDue bill n k i < twiceDue bill n k j := by
  rw [position_formula, position_formula]
  have edge := Int.mul_lt_mul_of_pos_right h hk
  omega
theorem three_labels :
    twiceDue 100 2 20 0 = 20 ∧ twiceDue 100 2 20 1 = 40 ∧
    twiceDue 100 2 20 2 = 60 := by decide

/-- Before and after are the aggregate fixed credits on each side of
the half. Balances are doubled so no rounding is imposed. -/
theorem clipped (bill beforeAmt afterAmt : Int) (h : 0 ≤ afterAmt) :
    max (max (bill-beforeAmt) 0 - 2*afterAmt) 0 =
      max (bill-beforeAmt-2*afterAmt) 0 := by omega
theorem positions_at_sixty :
    max (twiceDue 60 2 20 0) 0 = 0 ∧ max (twiceDue 60 2 20 1) 0 = 0 ∧
    max (twiceDue 60 2 20 2) 0 = 20 := by decide


end Settlement

#print axioms Settlement.sequential
#print axioms Settlement.eqv_refl
#print axioms Settlement.eqv_sym
#print axioms Settlement.eqv_trans
#print axioms Settlement.surround
#print axioms Settlement.compose
#print axioms Settlement.permutation_test
#print axioms Settlement.title_moves
#print axioms Settlement.old_holder
#print axioms Settlement.burn
#print axioms Settlement.window
#print axioms Settlement.cash_commutes
#print axioms Settlement.repair_gap
#print axioms Settlement.repair_values
#print axioms Settlement.energy_balance
#print axioms Settlement.ample_capacity
#print axioms Settlement.battery_values
#print axioms Settlement.either_day
#print axioms Settlement.flexible
#print axioms Settlement.meal_gain
#print axioms Settlement.meal_values
#print axioms Settlement.lunch_capacity
#print axioms Settlement.reserve_one_west
#print axioms Settlement.position_formula
#print axioms Settlement.distinct_positions
#print axioms Settlement.three_labels

#print axioms Settlement.clipped
#print axioms Settlement.positions_at_sixty

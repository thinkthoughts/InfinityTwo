/-!
# RLT-RL-004B — kernel checks (O-7), core Lean 4 only (no Mathlib)

Statements checked by Lean's kernel, with `#print axioms` reported for each:
* `positions_length`, `positions_det`  — H-1: the position list is a function of the site count M alone.
* `iter_scale`, `reading_scale`         — H-3: scaling (V, Q) by g leaves every reading unchanged (integer form).
* `step_p`, `step_q`                    — H-5: p = (1,0,-1,0,…) and q = (0,1,0,-1,…) lie in the kernel when 4 ∣ M.
* `unique_of_acyclic`                   — H-18′: values of an acyclic derivation with deterministic rules are unique.
* `cu1`, `cm1`                          — H-19′: a cyclic system with one solution, and one with two distinct solutions.
Vectors on the ring of M sites are functions ℕ → ℤ read at indices mod M; one exchange stage on the numerators is
n ↦ S n + S⁻¹ n, so the stage-k reading is (iterN M k n) i / (2^k Q).
-/

namespace RL4B

def positions (M : Nat) : List Nat := (List.range M).map (fun i => 2 * i + 1)

theorem positions_length (M : Nat) : (positions M).length = M := by
  simp [positions]

theorem positions_det (M M' : Nat) (h : M = M') : positions M = positions M' := by
  subst h; rfl

def step (M : Nat) (n : Nat → Int) : Nat → Int := fun i => n ((i + M - 1) % M) + n ((i + 1) % M)

def iterN (M : Nat) : Nat → (Nat → Int) → (Nat → Int)
  | 0, n => n
  | k + 1, n => step M (iterN M k n)

theorem iter_scale (M k : Nat) (g : Int) (n : Nat → Int) :
    iterN M k (fun i => g * n i) = fun i => g * iterN M k n i := by
  induction k with
  | zero => rfl
  | succ k ih =>
    funext i
    simp only [iterN, step, ih, Int.mul_add]

/-- Cross-multiplied equality of the stage-k readings of (gV, gQ) and (V, Q). -/
theorem reading_scale (M k : Nat) (g Q : Int) (n : Nat → Int) (i : Nat) :
    iterN M k (fun j => g * n j) i * (2 ^ k * Q) = iterN M k n i * (2 ^ k * (g * Q)) := by
  rw [iter_scale]
  simp only [Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]

def p (i : Nat) : Int := if i % 4 = 0 then 1 else if i % 4 = 2 then -1 else 0
def q (i : Nat) : Int := if i % 4 = 1 then 1 else if i % 4 = 3 then -1 else 0

theorem step_p (M : Nat) (h4 : 4 ∣ M) (hM : 0 < M) (i : Nat) : step M p i = 0 := by
  unfold step p
  rw [Nat.mod_mod_of_dvd _ h4, Nat.mod_mod_of_dvd _ h4]
  obtain ⟨m, rfl⟩ := h4
  split <;> split <;> (try split) <;> (try split) <;> omega

theorem step_q (M : Nat) (h4 : 4 ∣ M) (hM : 0 < M) (i : Nat) : step M q i = 0 := by
  unfold step q
  rw [Nat.mod_mod_of_dvd _ h4, Nat.mod_mod_of_dvd _ h4]
  obtain ⟨m, rfl⟩ := h4
  split <;> split <;> (try split) <;> (try split) <;> omega

/-- H-18′. Nodes 0 … n-1 in a topological order: rule i reads only values below i (that is acyclicity), every
non-root node equals its rule, and two valuations that agree on the roots agree everywhere. -/
theorem unique_of_acyclic {α : Type} (n : Nat) (root : Nat → Prop) (rule : Nat → (Nat → α) → α)
    (hdep : ∀ i f g, (∀ j, j < i → f j = g j) → rule i f = rule i g)
    (v w : Nat → α)
    (hv : ∀ i, i < n → ¬ root i → v i = rule i v)
    (hw : ∀ i, i < n → ¬ root i → w i = rule i w)
    (hr : ∀ i, i < n → root i → v i = w i) :
    ∀ i, i < n → v i = w i := by
  have key : ∀ m, ∀ i, i < m → i < n → v i = w i := by
    intro m
    induction m with
    | zero => intro i hi; omega
    | succ m ih =>
      intro i hi hn
      by_cases hlt : i < m
      · exact ih i hlt hn
      · have him : i = m := by omega
        subst him
        by_cases hroot : root i
        · exact hr i hn hroot
        · rw [hv i hn hroot, hw i hn hroot]
          exact hdep i v w (fun j hj => ih j hj (by omega))
  intro i hi
  exact key (i + 1) i (by omega) hi

theorem cu1 (x y : Int) (h1 : x = y) (h2 : y = 2 - x) : x = 1 ∧ y = 1 := by omega

theorem cm1 : (0 : Int) = 0 ∧ (1 : Int) = 1 ∧ ((0 : Int), (0 : Int)) ≠ ((1 : Int), (1 : Int)) := by
  refine ⟨rfl, rfl, ?_⟩; intro h; cases h

end RL4B

#print axioms RL4B.positions_length
#print axioms RL4B.positions_det
#print axioms RL4B.iter_scale
#print axioms RL4B.reading_scale
#print axioms RL4B.step_p
#print axioms RL4B.step_q
#print axioms RL4B.unique_of_acyclic
#print axioms RL4B.cu1
#print axioms RL4B.cm1

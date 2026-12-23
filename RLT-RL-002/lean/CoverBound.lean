import Mathlib
/-! RLT-RL-002B, L-2. For m disjoint positive three-literal clauses, any family of cubes that covers every model and on
each of which every clause holds has at least 7^m / 4^m members. No variable order and no disjointness is assumed.
Variables are grouped by clause: an assignment is `Fin m → (Fin 3 → Bool)`. -/
namespace CoverBound
open Finset

abbrev Blk := Fin 3 → Bool
abbrev Cube3 := Fin 3 → Option Bool

/-- The values one variable may take in a cube: `none` leaves it free, `some b` fixes it. -/
def opt : Option Bool → Finset Bool | none => univ | some b => {b}

/-- The points of a cube on one clause's three variables. -/
def blkPts (c : Cube3) : Finset Blk := Fintype.piFinset fun i => opt (c i)

/-- The points of a cube on all m clauses. -/
def pts {m : ℕ} (c : Fin m → Cube3) : Finset (Fin m → Blk) := Fintype.piFinset fun j => blkPts (c j)

/-- The block assignments satisfying the positive clause x₁ ∨ x₂ ∨ x₃. -/
def good : Finset Blk := univ.filter fun b => ∃ i, b i = true

/-- The models of the m clauses. -/
def models (m : ℕ) : Finset (Fin m → Blk) := Fintype.piFinset fun _ => good

theorem good_card : good.card = 7 := by decide

theorem models_card (m : ℕ) : (models m).card = 7 ^ m := by
  simp [models, Fintype.card_piFinset, good_card]

/-- On one clause: a cube on which the clause holds fixes a variable to true, so it has at most 4 points. -/
theorem opt_card_le (o : Option Bool) : (opt o).card ≤ 2 := by cases o <;> simp [opt]

theorem blk_card_le (c : Cube3) (h : blkPts c ⊆ good) : (blkPts c).card ≤ 4 := by
  -- some variable is fixed to true: otherwise the all-false point is in the cube and falsifies the clause
  have key : ∃ i, c i = some true := by
    by_contra hn
    push Not at hn
    have hmem : (fun _ => false) ∈ blkPts c := by
      refine Fintype.mem_piFinset.2 fun i => ?_
      have hi := hn i
      cases hc : c i with
      | none => simp [opt]
      | some b => cases b <;> simp_all [opt]
    have := h hmem
    simp [good] at this
  obtain ⟨i, hi⟩ := key
  rw [blkPts, Fintype.card_piFinset, Fin.prod_univ_three]
  have a := opt_card_le (c 0); have b := opt_card_le (c 1); have d := opt_card_le (c 2)
  fin_cases i <;> simp only [Fin.zero_eta, Fin.mk_one, Fin.reduceFinMk] at hi <;> simp only [hi, opt, card_singleton]
  · calc 1 * (opt (c 1)).card * (opt (c 2)).card ≤ 1 * 2 * 2 := Nat.mul_le_mul (Nat.mul_le_mul le_rfl b) d
      _ = 4 := rfl
  · calc (opt (c 0)).card * 1 * (opt (c 2)).card ≤ 2 * 1 * 2 := Nat.mul_le_mul (Nat.mul_le_mul a le_rfl) d
      _ = 4 := rfl
  · calc (opt (c 0)).card * (opt (c 1)).card * 1 ≤ 2 * 2 * 1 := Nat.mul_le_mul (Nat.mul_le_mul a b) le_rfl
      _ = 4 := rfl

theorem blkPts_nonempty (c : Cube3) : (blkPts c).Nonempty := by
  refine Fintype.piFinset_nonempty.2 fun i => ?_
  cases c i <;> simp [opt]

/-- If every point of a cube is a model, every block of it satisfies its clause. -/
theorem block_good {m : ℕ} (c : Fin m → Cube3) (h : pts c ⊆ models m) (j : Fin m) : blkPts (c j) ⊆ good := by
  intro b hb
  choose x hx using fun k => blkPts_nonempty (c k)
  have hmem : Function.update x j b ∈ pts c := by
    refine Fintype.mem_piFinset.2 fun k => ?_
    by_cases hk : k = j
    · subst hk; simpa using hb
    · simpa [Function.update_of_ne hk] using hx k
  have := Fintype.mem_piFinset.1 (h hmem) j
  simpa using this

/-- A cube on which every clause holds has at most 4^m points. -/
theorem cube_card_le {m : ℕ} (c : Fin m → Cube3) (h : pts c ⊆ models m) : (pts c).card ≤ 4 ^ m := by
  rw [pts, Fintype.card_piFinset]
  calc ∏ j, (blkPts (c j)).card ≤ ∏ _j : Fin m, 4 := Finset.prod_le_prod fun j _ => blk_card_le _ (block_good c h j)
    _ = 4 ^ m := by simp

/-- **L-2.** Any cover of the models by such cubes has at least 7^m / 4^m members. -/
theorem cover_bound {m : ℕ} (R : Finset (Fin m → Cube3)) (cover : models m ⊆ R.biUnion pts)
    (sound : ∀ c ∈ R, pts c ⊆ models m) : 7 ^ m ≤ R.card * 4 ^ m := by
  calc 7 ^ m = (models m).card := (models_card m).symm
    _ ≤ (R.biUnion pts).card := card_le_card cover
    _ ≤ ∑ c ∈ R, (pts c).card := card_biUnion_le
    _ ≤ ∑ _c ∈ R, 4 ^ m := sum_le_sum fun c hc => cube_card_le c (sound c hc)
    _ = R.card * 4 ^ m := by simp

end CoverBound

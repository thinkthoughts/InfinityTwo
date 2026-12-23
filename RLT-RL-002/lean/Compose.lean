import Mathlib
/-! RLT-RL-002, Amendment 002 §3.
L-1: an executable Lean model of the 3SAT archive's `compose` in natural order (`order_given`), and the count
3 · 7^(m−1) of its regions on m disjoint positive clauses, for every m ≥ 1.
L-3: an explicit ordered, reduced decision diagram with 3m + 2 nodes computing the same formula, for every m.
C-E1 (CE-3): the relevant-variable descent returns exactly 3^m regions on the same family. -/
namespace Compose

/-! ## The model of `compose` -/

/-- A literal: a variable index (0-based, natural order) and its polarity. -/
abbrev Lit := ℕ × Bool
abbrev Clause := List Lit

/-- The literal holds in the region (the prefix `p` fixes variables 0 … p.length − 1). -/
def litTrue (p : List Bool) (l : Lit) : Bool := match p[l.1]? with | some b => b == l.2 | none => false
/-- The literal is fixed false. -/
def litFalse (p : List Bool) (l : Lit) : Bool := match p[l.1]? with | some b => b != l.2 | none => false

/-- `barred`: the region fixes some literal of the clause to true. -/
def barred (p : List Bool) (c : Clause) : Bool := c.any (litTrue p)
/-- `at_residual`: the region fixes every literal of the clause to false. -/
def atResidual (p : List Bool) (c : Clause) : Bool := c.all (litFalse p)
/-- The band: the depth at which the last variable of the clause is fixed, in natural order. -/
def band (c : Clause) : ℕ := (c.map Prod.fst).foldr max 0

/-- `go` of `compose`: emit the region when every clause is barred; otherwise split the next variable, true sector
first, and do not enter a sector at the residual terminus of a clause whose band is this depth. -/
def go (n : ℕ) (cs : List Clause) : ℕ → ℕ → List Bool → List (List Bool)
  | 0, _, _ => []
  | f + 1, d, p =>
    if cs.all (barred p) then [p]
    else if d = n then []
    else ([true, false].filterMap fun b =>
      if (cs.filter (fun c => band c = d)).any (atResidual (p ++ [b])) then none else some (p ++ [b])).flatMap (go n cs f (d + 1))

/-- `compose`: a clause with empty support stands at its residual terminus at genesis and the family is empty. -/
def compose (n : ℕ) (cs : List Clause) : List (List Bool) :=
  if cs.any List.isEmpty then [] else go n cs (n + 1) 0 []

/-- The disjoint positive family: clause j is x_{3j} ∨ x_{3j+1} ∨ x_{3j+2}. -/
def blk (j : ℕ) : Clause := [(3 * j, true), (3 * j + 1, true), (3 * j + 2, true)]
def disj (m : ℕ) : List Clause := (List.range m).map blk

def sh (c : Clause) : Clause := c.map fun l => (l.1 + 3, l.2)

theorem blk_succ (j : ℕ) : blk (j + 1) = sh (blk j) := by simp [blk, sh]; omega

theorem disj_succ (m : ℕ) : disj (m + 1) = blk 0 :: (disj m).map sh := by
  simp only [disj, List.range_succ_eq_map, List.map_cons, List.map_map, Function.comp_def, blk_succ]

/-! ### Shifting by one block -/

theorem litTrue_sh (a q : List Bool) (ha : a.length = 3) (l : Lit) : litTrue (a ++ q) (l.1 + 3, l.2) = litTrue q l := by
  simp only [litTrue]; rw [List.getElem?_append_right (by omega)]; simp [ha]

theorem litFalse_sh (a q : List Bool) (ha : a.length = 3) (l : Lit) : litFalse (a ++ q) (l.1 + 3, l.2) = litFalse q l := by
  simp only [litFalse]; rw [List.getElem?_append_right (by omega)]; simp [ha]

theorem barred_sh (a q : List Bool) (ha : a.length = 3) (c : Clause) : barred (a ++ q) (sh c) = barred q c := by
  simp only [barred, sh, List.any_map]; congr 1; funext l; exact litTrue_sh a q ha l

theorem atResidual_sh (a q : List Bool) (ha : a.length = 3) (c : Clause) : atResidual (a ++ q) (sh c) = atResidual q c := by
  simp only [atResidual, sh, List.all_map]; congr 1; funext l; exact litFalse_sh a q ha l

theorem foldr_max_shift (l : List ℕ) (hl : l ≠ []) : (l.map (· + 3)).foldr max 0 = l.foldr max 0 + 3 := by
  induction l with
  | nil => exact absurd rfl hl
  | cons x l ih =>
    by_cases h : l = []
    · subst h; simp
    · simp only [List.map_cons, List.foldr_cons]; rw [ih h]; omega

theorem band_sh (c : Clause) (hc : c ≠ []) : band (sh c) = band c + 3 := by
  simp only [band, sh, List.map_map]
  have := foldr_max_shift (c.map Prod.fst) (by simpa using hc)
  simpa [List.map_map, Function.comp_def] using this

theorem band_blk0 : band (blk 0) = 2 := by decide

theorem barred_a_blk0 (a q : List Bool) (ha : a.length = 3) (hs : barred a (blk 0) = true) : barred (a ++ q) (blk 0) = true := by
  simp only [barred, blk, List.any_cons, List.any_nil, Bool.or_false, litTrue] at hs ⊢
  rw [List.getElem?_append_left (by omega), List.getElem?_append_left (by omega), List.getElem?_append_left (by omega)]; exact hs

/-- The shift lemma: once the first block is fixed by `a` and satisfied, the descent on blk 0 :: (cs shifted) is the
descent on cs, with `a` in front. -/
theorem go_sh (n : ℕ) (cs : List Clause) (hne : ∀ c ∈ cs, c ≠ []) (a : List Bool) (ha : a.length = 3)
    (hs : barred a (blk 0) = true) :
    ∀ (f d : ℕ) (q : List Bool), go (n + 3) (blk 0 :: cs.map sh) f (d + 3) (a ++ q) = (go n cs f d q).map (a ++ ·) := by
  intro f
  induction f with
  | zero => intro d q; rfl
  | succ f ih =>
    intro d q
    have hall : (blk 0 :: cs.map sh).all (barred (a ++ q)) = cs.all (barred q) := by
      simp only [List.all_cons, barred_a_blk0 a q ha hs, Bool.true_and, List.all_map]
      congr 1; funext c; exact barred_sh a q ha c
    have hf : (blk 0 :: cs.map sh).filter (fun c => band c = d + 3) = (cs.filter (fun c => band c = d)).map sh := by
      rw [List.filter_cons_of_neg (by rw [band_blk0]; simp), List.filter_map]
      congr 1
      apply List.filter_congr; intro c hc; simp only [Function.comp, band_sh c (hne c hc)]; simp
    have hfilt : ∀ b : Bool, ((blk 0 :: cs.map sh).filter (fun c => band c = d + 3)).any (atResidual (a ++ q ++ [b])) =
        (cs.filter (fun c => band c = d)).any (atResidual (q ++ [b])) := by
      intro b; rw [hf, List.any_map]; congr 1; funext c; simp only [Function.comp, List.append_assoc]
      exact atResidual_sh a (q ++ [b]) ha c
    rw [go, go, hall]
    by_cases h1 : cs.all (barred q) = true
    · simp [h1]
    · by_cases h2 : d = n
      · simp [h1, h2]
      · have h3 : ¬ (d + 3 = n + 3) := by omega
        have e : d + 3 + 1 = (d + 1) + 3 := by omega
        simp only [h1, h2, h3, if_false, Bool.false_eq_true]
        simp only [List.filterMap_cons, List.filterMap_nil, hfilt, e]
        split_ifs <;> simp [List.append_assoc, ← ih, List.map_append]

theorem len_split (n : ℕ) (cs : List Clause) (f d : ℕ) (p : List Bool) (h1 : cs.all (barred p) = false) (h2 : ¬ d = n)
    (ht : (cs.filter (fun c => band c = d)).any (atResidual (p ++ [true])) = false)
    (hf : (cs.filter (fun c => band c = d)).any (atResidual (p ++ [false])) = false) :
    (go n cs (f + 1) d p).length = (go n cs f (d + 1) (p ++ [true])).length + (go n cs f (d + 1) (p ++ [false])).length := by
  rw [go]; simp only [h1, h2, ht, hf, Bool.false_eq_true, if_false, List.filterMap_cons, List.filterMap_nil,
    List.flatMap_cons, List.flatMap_nil, List.append_nil, List.length_append]

theorem len_prune (n : ℕ) (cs : List Clause) (f d : ℕ) (p : List Bool) (h1 : cs.all (barred p) = false) (h2 : ¬ d = n)
    (ht : (cs.filter (fun c => band c = d)).any (atResidual (p ++ [true])) = false)
    (hf : (cs.filter (fun c => band c = d)).any (atResidual (p ++ [false])) = true) :
    (go n cs (f + 1) d p).length = (go n cs f (d + 1) (p ++ [true])).length := by
  rw [go]; simp only [h1, h2, ht, hf, Bool.false_eq_true, if_false, if_true, List.filterMap_cons, List.filterMap_nil,
    List.flatMap_cons, List.flatMap_nil, List.append_nil, List.length_append]

theorem go_count_disj (m : ℕ) (hm : 1 ≤ m) :
    (go (3 * (m + 1)) (disj (m + 1)) (3 * (m + 1) + 1) 0 []).length = 7 * (go (3 * m) (disj m) (3 * m + 1) 0 []).length := by
  have hne : ∀ c ∈ disj m, c ≠ [] := by
    intro c hc; simp only [disj, List.mem_map] at hc; obtain ⟨j, -, rfl⟩ := hc; simp [blk]
  have hmem : sh (blk 0) ∈ (disj m).map sh := List.mem_map_of_mem (by simp only [disj, List.mem_map, List.mem_range]; exact ⟨0, hm, rfl⟩)
  have hnot : ∀ p : List Bool, p.length ≤ 2 → (blk 0 :: (disj m).map sh).all (barred p) = false := by
    intro p hp
    rw [Bool.eq_false_iff]; intro h
    have h' := List.all_eq_true.1 h (sh (blk 0)) (List.mem_cons_of_mem _ hmem)
    simp only [barred, sh, blk, litTrue, List.map_cons, List.map_nil, List.any_cons, List.any_nil] at h'
    rw [List.getElem?_eq_none (by omega), List.getElem?_eq_none (by omega), List.getElem?_eq_none (by omega)] at h'
    simp at h'
  have hband : ∀ c ∈ (disj m).map sh, 3 ≤ band c := by
    intro c hc; obtain ⟨c0, hc0, rfl⟩ := List.mem_map.1 hc; rw [band_sh c0 (hne c0 hc0)]; omega
  have hrest : ∀ d, d ≤ 2 → ((disj m).map sh).filter (fun c => band c = d) = [] := by
    intro d hd; rw [List.filter_eq_nil_iff]; intro c hc; have := hband c hc; simp; omega
  have hf01 : ∀ d, d < 2 → (blk 0 :: (disj m).map sh).filter (fun c => band c = d) = [] := by
    intro d hd; rw [List.filter_cons_of_neg (by rw [band_blk0]; simp; omega), hrest d (by omega)]
  have hf2 : (blk 0 :: (disj m).map sh).filter (fun c => band c = 2) = [blk 0] := by
    rw [List.filter_cons_of_pos (by rw [band_blk0]; simp), hrest 2 le_rfl]
  have hsh : ∀ a : List Bool, a.length = 3 → barred a (blk 0) = true →
      (go (3 * m + 3) (blk 0 :: (disj m).map sh) (3 * m + 1) 3 a).length = (go (3 * m) (disj m) (3 * m + 1) 0 []).length := by
    intro a ha hs
    have := go_sh (3 * m) (disj m) hne a ha hs (3 * m + 1) 0 []
    simp only [List.append_nil, Nat.zero_add] at this; rw [this, List.length_map]
  have n0 : ∀ p, ((blk 0 :: (disj m).map sh).filter (fun c => band c = 0)).any (atResidual p) = false := by
    intro p; rw [hf01 0 (by omega)]; rfl
  have n1 : ∀ p, ((blk 0 :: (disj m).map sh).filter (fun c => band c = 1)).any (atResidual p) = false := by
    intro p; rw [hf01 1 (by omega)]; rfl
  have n2 : ∀ p, ((blk 0 :: (disj m).map sh).filter (fun c => band c = 2)).any (atResidual p) = atResidual p (blk 0) := by
    intro p; rw [hf2]; simp
  rw [disj_succ, show 3 * (m + 1) = 3 * m + 3 by ring, show 3 * m + 3 + 1 = (3 * m + 1) + 1 + 1 + 1 by ring]
  rw [len_split _ _ _ _ _ (hnot [] (by simp)) (by omega) (n0 _) (n0 _)]
  simp only [List.nil_append, Nat.zero_add]
  rw [len_split _ _ _ _ _ (hnot [true] (by simp)) (by omega) (n1 _) (n1 _),
    len_split _ _ _ _ _ (hnot [false] (by simp)) (by omega) (n1 _) (n1 _)]
  simp only [List.cons_append, List.nil_append, show (1 : ℕ) + 1 = 2 by rfl]
  rw [len_split _ _ _ _ _ (hnot [true, true] (by simp)) (by omega) (by rw [n2]; decide) (by rw [n2]; decide),
    len_split _ _ _ _ _ (hnot [true, false] (by simp)) (by omega) (by rw [n2]; decide) (by rw [n2]; decide),
    len_split _ _ _ _ _ (hnot [false, true] (by simp)) (by omega) (by rw [n2]; decide) (by rw [n2]; decide),
    len_prune _ _ _ _ _ (hnot [false, false] (by simp)) (by omega) (by rw [n2]; decide) (by rw [n2]; decide)]
  simp only [List.cons_append, List.nil_append, show (2 : ℕ) + 1 = 3 by rfl]
  rw [hsh [true, true, true] rfl (by decide), hsh [true, true, false] rfl (by decide), hsh [true, false, true] rfl (by decide),
    hsh [true, false, false] rfl (by decide), hsh [false, true, true] rfl (by decide), hsh [false, true, false] rfl (by decide),
    hsh [false, false, true] rfl (by decide)]
  ring

theorem compose_disj_one : (compose 3 (disj 1)).length = 3 := by decide

/-- **L-1.** On m ≥ 1 disjoint positive clauses, the model of `compose` returns 3 · 7^(m−1) regions. -/
theorem l1 (m : ℕ) (hm : 1 ≤ m) : (compose (3 * m) (disj m)).length = 3 * 7 ^ (m - 1) := by
  have hc : ∀ k, (compose (3 * k) (disj k)) = go (3 * k) (disj k) (3 * k + 1) 0 [] := by
    intro k; simp only [compose]; rw [if_neg]; simp [disj, blk]
  induction m with
  | zero => omega
  | succ k ih =>
    rcases Nat.eq_zero_or_pos k with rfl | hk
    · exact compose_disj_one
    · rw [hc, go_count_disj k hk, ← hc, ih hk]
      obtain ⟨j, rfl⟩ : ∃ j, k = j + 1 := ⟨k - 1, by omega⟩
      simp [pow_succ]; ring

/-! ## L-3: an ordered, reduced decision diagram with 3m + 2 nodes -/

inductive Node where
  | leaf (b : Bool)
  | br (v lo hi : ℕ)
  deriving DecidableEq

/-- Node i of D_m. Nodes 0 and 1 are the leaves false and true. Block k (k < m) holds clause j = m − 1 − k in nodes
2 + 3k (variable 3j + 2), 3 + 3k (3j + 1) and 4 + 3k (3j); every true edge goes to the root of the rest, node 1 for the
last clause and node 3k + 1 otherwise. -/
def dnode (m i : ℕ) : Node :=
  if i = 0 then .leaf false else if i = 1 then .leaf true else
  if (i - 2) % 3 = 0 then .br (3 * (m - 1 - (i - 2) / 3) + 2) 0 (if (i - 2) / 3 = 0 then 1 else 3 * ((i - 2) / 3) + 1)
  else if (i - 2) % 3 = 1 then .br (3 * (m - 1 - (i - 2) / 3) + 1) (i - 1) (if (i - 2) / 3 = 0 then 1 else 3 * ((i - 2) / 3) + 1)
  else .br (3 * (m - 1 - (i - 2) / 3)) (i - 1) (if (i - 2) / 3 = 0 then 1 else 3 * ((i - 2) / 3) + 1)

def dnodes (m : ℕ) : List Node := (List.range (3 * m + 2)).map (dnode m)
def droot (m : ℕ) : ℕ := if m = 0 then 1 else 3 * m + 1

/-- Evaluation by following edges from a node, with fuel. -/
def evF (nd : ℕ → Node) (x : ℕ → Bool) : ℕ → ℕ → Bool
  | 0, _ => false
  | f + 1, i => match nd i with
    | .leaf b => b
    | .br v lo hi => if x v then evF nd x f hi else evF nd x f lo

def clauseVal (x : ℕ → Bool) (j : ℕ) : Bool := x (3 * j) || x (3 * j + 1) || x (3 * j + 2)
/-- The formula on the clauses j, j + 1, …, m − 1. -/
def rest (m : ℕ) (x : ℕ → Bool) (j : ℕ) : Bool := (List.range (m - j)).all fun i => clauseVal x (j + i)

theorem rest_end (m : ℕ) (x : ℕ → Bool) : rest m x m = true := by simp [rest]

theorem rest_step (m : ℕ) (x : ℕ → Bool) (j : ℕ) (hj : j < m) : rest m x j = (clauseVal x j && rest m x (j + 1)) := by
  simp only [rest]
  obtain ⟨r, hr⟩ : ∃ r, m - j = r + 1 := ⟨m - j - 1, by omega⟩
  rw [hr, show m - (j + 1) = r by omega, List.range_succ_eq_map]
  simp [Function.comp_def, Nat.add_comm, Nat.add_left_comm]

theorem evF_br {nd : ℕ → Node} {x : ℕ → Bool} {f i v lo hi : ℕ} (h : nd i = .br v lo hi) :
    evF nd x (f + 1) i = if x v then evF nd x f hi else evF nd x f lo := by simp only [evF, h]

theorem dnode_eq (m i : ℕ) (n : Node) (h : dnode m i = n) : dnode m i = n := h

/-- The node 4 + 3k (variable 3(m − 1 − k)) computes the clauses from m − 1 − k on. -/
theorem ev_block (m : ℕ) (x : ℕ → Bool) : ∀ k, k < m → ∀ f, 3 * k + 5 ≤ f → evF (dnode m) x f (3 * k + 4) = rest m x (m - 1 - k) := by
  have h1 : ∀ g, evF (dnode m) x (g + 1) 1 = true := fun g => by simp [evF, dnode]
  have h0 : ∀ g, evF (dnode m) x (g + 1) 0 = false := fun g => by simp [evF, dnode]
  intro k
  induction k with
  | zero =>
    intro hk f hf
    obtain ⟨g, rfl⟩ : ∃ g, f = g + 1 + 1 + 1 + 1 := ⟨f - 4, by omega⟩
    have e1 : dnode m 4 = .br (3 * (m - 1)) 3 1 := by simp [dnode]
    have e2 : dnode m 3 = .br (3 * (m - 1) + 1) 2 1 := by simp [dnode]
    have e3 : dnode m 2 = .br (3 * (m - 1) + 2) 0 1 := by simp [dnode]
    simp only [Nat.mul_zero, Nat.zero_add, Nat.sub_zero]
    rw [rest_step m x (m - 1) (by omega), show m - 1 + 1 = m by omega, rest_end, Bool.and_true]
    rw [evF_br e1, evF_br e2, evF_br e3]
    simp only [h1, h0, clauseVal]
    cases x (3 * (m - 1)) <;> cases x (3 * (m - 1) + 1) <;> cases x (3 * (m - 1) + 2) <;> rfl
  | succ k ih =>
    intro hk f hf
    obtain ⟨g, rfl⟩ : ∃ g, f = g + 1 + 1 + 1 + 1 := ⟨f - 4, by omega⟩
    have e1 : dnode m (3 * (k + 1) + 4) = .br (3 * (m - 1 - (k + 1))) (3 * (k + 1) + 3) (3 * k + 4) := by
      rw [dnode, if_neg (by omega), if_neg (by omega), if_neg (by omega), if_neg (by omega), if_neg (by omega)]
      congr 1 <;> omega
    have e2 : dnode m (3 * (k + 1) + 3) = .br (3 * (m - 1 - (k + 1)) + 1) (3 * (k + 1) + 2) (3 * k + 4) := by
      rw [dnode, if_neg (by omega), if_neg (by omega), if_neg (by omega), if_pos (by omega), if_neg (by omega)]
      congr 1 <;> omega
    have e3 : dnode m (3 * (k + 1) + 2) = .br (3 * (m - 1 - (k + 1)) + 2) 0 (3 * k + 4) := by
      rw [dnode, if_neg (by omega), if_neg (by omega), if_pos (by omega), if_neg (by omega)]
      congr 1 <;> omega
    have hr : ∀ g, 3 * k + 5 ≤ g → evF (dnode m) x g (3 * k + 4) = rest m x (m - 1 - k) := fun g hg => ih (by omega) g hg
    rw [rest_step m x (m - 1 - (k + 1)) (by omega), show m - 1 - (k + 1) + 1 = m - 1 - k by omega]
    rw [evF_br e1, evF_br e2, evF_br e3, h0, hr (g + 1 + 1 + 1) (by omega), hr (g + 1 + 1) (by omega), hr (g + 1) (by omega)]
    simp only [clauseVal]
    cases x (3 * (m - 1 - (k + 1))) <;> cases x (3 * (m - 1 - (k + 1)) + 1) <;> cases x (3 * (m - 1 - (k + 1)) + 2) <;> simp

/-- **L-3, correctness.** D_m computes the formula, for every m and every assignment. -/
theorem l3_correct (m : ℕ) (x : ℕ → Bool) :
    evF (dnode m) x (3 * m + 2) (droot m) = (List.range m).all fun j => clauseVal x j := by
  rcases Nat.eq_zero_or_pos m with rfl | hm
  · simp [evF, dnode, droot]
  · have := ev_block m x (m - 1) (by omega) (3 * m + 2) (by omega)
    rw [show 3 * (m - 1) + 4 = 3 * m + 1 by omega, show m - 1 - (m - 1) = 0 by omega] at this
    simp only [droot, if_neg (by omega : m ≠ 0), this, rest, Nat.sub_zero, Nat.zero_add]

/-- **L-3, size.** D_m has 3m + 2 nodes. -/
theorem l3_size (m : ℕ) : (dnodes m).length = 3 * m + 2 := by simp [dnodes]

/-- **L-3, ordered.** Each branch node points to earlier nodes, and to a leaf or a node of larger variable. -/
theorem l3_ordered (m i v lo hi : ℕ) (hi' : i < 3 * m + 2) (h : dnode m i = .br v lo hi) :
    lo < i ∧ hi < i ∧ (∀ v' a b, dnode m lo = .br v' a b → v < v') ∧ (∀ v' a b, dnode m hi = .br v' a b → v < v') := by
  unfold dnode at h
  split_ifs at h with h0 h1 h2 h3 h4 h5 <;> simp only [Node.br.injEq] at h <;> obtain ⟨rfl, rfl, rfl⟩ := h
  all_goals
    refine ⟨by omega, by omega, ?_, ?_⟩ <;> intro v' a b hb <;> unfold dnode at hb <;>
      split_ifs at hb <;> simp only [Node.br.injEq, reduceCtorEq] at hb <;> omega

/-- **L-3, reduced (1).** No branch node has equal children. -/
theorem l3_no_redundant (m i v lo hi : ℕ) (h : dnode m i = .br v lo hi) : lo ≠ hi := by
  unfold dnode at h
  split_ifs at h <;> simp only [Node.br.injEq] at h <;> omega

/-- **L-3, reduced (2).** No two nodes are equal: no two have the same variable and children. -/
theorem l3_nodup (m : ℕ) : (dnodes m).Nodup := by
  refine List.Nodup.map_on ?_ List.nodup_range
  intro i hi j hj h
  simp only [List.mem_range] at hi hj
  unfold dnode at h
  split_ifs at h <;> simp only [Node.br.injEq, Node.leaf.injEq, reduceCtorEq] at h <;> omega

/-! ## C-E1 (CE-3): the relevant-variable descent gives 3^m regions -/

/-- Regions of the relevant-variable descent are partial assignments. -/
abbrev PA := ℕ → Option Bool
def litT (ρ : PA) (l : Lit) : Bool := ρ l.1 == some l.2
def litF (ρ : PA) (l : Lit) : Bool := ρ l.1 == some (!l.2)
def satC (ρ : PA) (c : Clause) : Bool := c.any (litT ρ)
def falC (ρ : PA) (c : Clause) : Bool := c.all (litF ρ)
def upd (ρ : PA) (v : ℕ) (b : Bool) : PA := fun i => if i = v then some b else ρ i

/-- Drop a falsified region; emit a region satisfying every clause; otherwise split the first free variable, in literal
order, of the first unsatisfied clause, in clause order, true sector first. -/
def rgo (cs : List Clause) : ℕ → PA → List PA
  | 0, _ => []
  | f + 1, ρ =>
    if cs.any (falC ρ) then [] else
    match cs.find? (fun c => !satC ρ c) with
    | none => [ρ]
    | some c => match c.find? (fun l => ρ l.1 == none) with
      | none => []
      | some l => rgo cs f (upd ρ l.1 true) ++ rgo cs f (upd ρ l.1 false)

theorem find_range (q : ℕ → Bool) (j : ℕ) (hq : ∀ i < j, q i = false) (hj : q j = true) :
    ∀ m, j < m → (List.range m).find? q = some j := by
  intro m
  induction m with
  | zero => intro h; omega
  | succ m ih =>
    intro h
    rw [List.range_succ, List.find?_append]
    rcases Nat.lt_or_ge j m with h' | h'
    · rw [ih h']; rfl
    · obtain rfl : j = m := by omega
      rw [List.find?_eq_none.2 (fun i hi => by simp only [List.mem_range] at hi; simp [hq i hi])]
      simp [hj]

/-- The invariant: the clauses before j are satisfied and every variable from 3j on is free. -/
def Inv (j : ℕ) (ρ : PA) : Prop := (∀ i < j, satC ρ (blk i) = true) ∧ ∀ v, 3 * j ≤ v → ρ v = none

theorem satC_upd_lt (ρ : PA) (i v : ℕ) (b : Bool) (h : 3 * i + 2 < v) : satC (upd ρ v b) (blk i) = satC ρ (blk i) := by
  simp only [satC, blk, litT, upd, List.any_cons, List.any_nil]
  rw [if_neg (by omega), if_neg (by omega), if_neg (by omega)]

theorem falC_free (ρ : PA) (i : ℕ) (h : ρ (3 * i) = none) : falC ρ (blk i) = false := by
  simp [falC, blk, litF, h]

theorem not_fal_of_sat (ρ : PA) (c : Clause) (h : satC ρ c = true) : falC ρ c = false := by
  simp only [satC, falC, List.any_eq_true, List.all_eq_false] at h ⊢
  obtain ⟨l, hl, ht⟩ := h; refine ⟨l, hl, ?_⟩; simp only [litT, litF, beq_iff_eq] at ht ⊢; rw [ht]; cases l.2 <;> simp

theorem mem_disj {c : Clause} {m : ℕ} (h : c ∈ disj m) : ∃ i < m, c = blk i := by
  simp only [disj, List.mem_map, List.mem_range] at h; obtain ⟨i, hi, rfl⟩ := h; exact ⟨i, hi, rfl⟩

/-- One block of the descent: from a state with clauses < j satisfied and clause j untouched. -/
theorem rgo_count (m : ℕ) : ∀ r j (ρ : PA) f, j + r = m → Inv j ρ → 3 * r + 1 ≤ f → (rgo (disj m) f ρ).length = 3 ^ r := by
  intro r
  induction r with
  | zero =>
    intro j ρ f hjm hI hf
    obtain ⟨g, rfl⟩ : ∃ g, f = g + 1 := ⟨f - 1, by omega⟩
    have hsat : ∀ c ∈ disj m, satC ρ c = true := by
      intro c hc; obtain ⟨i, hi, rfl⟩ := mem_disj hc; exact hI.1 i (by omega)
    have hnf : (disj m).any (falC ρ) = false := by
      rw [Bool.eq_false_iff]; intro h; obtain ⟨c, hc, hf⟩ := List.any_eq_true.1 h
      rw [not_fal_of_sat ρ c (hsat c hc)] at hf; exact absurd hf (by simp)
    have hfind : (disj m).find? (fun c => !satC ρ c) = none :=
      List.find?_eq_none.2 (fun c hc => by simp [hsat c hc])
    simp [rgo, hnf, hfind]
  | succ r ih =>
    intro j ρ f hjm hI hf
    obtain ⟨g, rfl⟩ : ∃ g, f = g + 1 + 1 + 1 := ⟨f - 3, by omega⟩
    have hj : j < m := by omega
    have hfree : ∀ k, k < 3 → ρ (3 * j + k) = none := fun k hk => hI.2 _ (by omega)
    have f0 : ρ (3 * j) = none := hI.2 _ (by omega)
    have f1 : ρ (3 * j + 1) = none := hI.2 _ (by omega)
    have f2 : ρ (3 * j + 2) = none := hI.2 _ (by omega)
    -- the three states inside block j
    let ρ1 := upd ρ (3 * j) false
    let ρ2 := upd ρ1 (3 * j + 1) false
    let ρ3 := upd ρ2 (3 * j + 2) false
    -- every state that sets one of the block's variables true satisfies clauses 0 … j and leaves 3j + 3 on free
    have inv_next : ∀ (σ : PA) (k : ℕ), k < 3 → (∀ i < j, satC σ (blk i) = true) → (∀ v, 3 * j + 3 ≤ v → σ v = none) →
        Inv (j + 1) (upd σ (3 * j + k) true) := by
      intro σ k hk hs hn
      refine ⟨fun i hi => ?_, fun v hv => ?_⟩
      · rcases Nat.lt_or_ge i j with h | h
        · rw [satC_upd_lt σ i _ _ (by omega)]; exact hs i h
        · obtain rfl : i = j := by omega
          simp only [satC, blk, litT, upd, List.any_cons, List.any_nil]
          interval_cases k <;> simp
      · simp only [upd]; rw [if_neg (by omega)]; exact hn v (by omega)
    have hs_lt : ∀ (σ : PA) (vs : List ℕ), (∀ v ∈ vs, 3 * j ≤ v) → ∀ i < j, satC σ (blk i) = true → True := fun _ _ _ _ _ _ => trivial
    have s1 : ∀ i < j, satC ρ1 (blk i) = true := fun i hi => by rw [satC_upd_lt ρ i _ _ (by omega)]; exact hI.1 i hi
    have s2 : ∀ i < j, satC ρ2 (blk i) = true := fun i hi => by rw [satC_upd_lt ρ1 i _ _ (by omega)]; exact s1 i hi
    have n0 : ∀ v, 3 * j + 3 ≤ v → ρ v = none := fun v hv => hI.2 v (by omega)
    have n1 : ∀ v, 3 * j + 3 ≤ v → ρ1 v = none := fun v hv => by simp only [ρ1, upd]; rw [if_neg (by omega)]; exact n0 v hv
    have n2 : ∀ v, 3 * j + 3 ≤ v → ρ2 v = none := fun v hv => by simp only [ρ2, upd]; rw [if_neg (by omega)]; exact n1 v hv
    -- in each of ρ, ρ1, ρ2 no clause is falsified, and the first unsatisfied clause is j
    have later : ∀ (σ : PA), (∀ v, 3 * j + 3 ≤ v → σ v = none) → ∀ i, j < i → i < m → satC σ (blk i) = false ∧ falC σ (blk i) = false := by
      intro σ hσ i hi _; refine ⟨by simp [satC, blk, litT, hσ (3 * i) (by omega), hσ (3 * i + 1) (by omega), hσ (3 * i + 2) (by omega)],
        falC_free σ i (hσ _ (by omega))⟩
    have step : ∀ (σ : PA) (x : ℕ), (∀ i < j, satC σ (blk i) = true) → (∀ v, 3 * j + 3 ≤ v → σ v = none) →
        satC σ (blk j) = false → falC σ (blk j) = false →
        (blk j).find? (fun l => σ l.1 == none) = some (x, true) →
        ∀ g, rgo (disj m) (g + 1) σ = rgo (disj m) g (upd σ x true) ++ rgo (disj m) g (upd σ x false) := by
      intro σ x hs hn hsj hfj hx g
      have hnf : (disj m).any (falC σ) = false := by
        rw [Bool.eq_false_iff]; intro h; obtain ⟨c, hc, hf⟩ := List.any_eq_true.1 h
        obtain ⟨i, hi, rfl⟩ := mem_disj hc
        rcases Nat.lt_trichotomy i j with h' | rfl | h'
        · rw [not_fal_of_sat σ _ (hs i h')] at hf; exact absurd hf (by simp)
        · rw [hfj] at hf; exact absurd hf (by simp)
        · rw [(later σ hn i h' hi).2] at hf; exact absurd hf (by simp)
      have hfind : (disj m).find? (fun c => !satC σ c) = some (blk j) := by
        rw [disj, List.find?_map]
        rw [find_range _ j (fun i hi => by simp [Function.comp, hs i hi]) (by simp [Function.comp, hsj]) m hj]; rfl
      simp only [rgo, hnf, Bool.false_eq_true, if_false, hfind, hx]
    have sj0 : satC ρ (blk j) = false := by simp [satC, blk, litT, f0, f1, f2]
    have fj0 : falC ρ (blk j) = false := falC_free ρ j f0
    have x0 : (blk j).find? (fun l => ρ l.1 == none) = some (3 * j, true) := by simp [blk, f0]
    have sj1 : satC ρ1 (blk j) = false := by simp [ρ1, satC, blk, litT, upd, f1, f2]
    have fj1 : falC ρ1 (blk j) = false := by simp [ρ1, falC, blk, litF, upd, f1]
    have x1 : (blk j).find? (fun l => ρ1 l.1 == none) = some (3 * j + 1, true) := by simp [ρ1, blk, upd, f1]
    have sj2 : satC ρ2 (blk j) = false := by simp [ρ2, ρ1, satC, blk, litT, upd, f2]
    have fj2 : falC ρ2 (blk j) = false := by simp [ρ2, ρ1, falC, blk, litF, upd, f2]
    have x2 : (blk j).find? (fun l => ρ2 l.1 == none) = some (3 * j + 2, true) := by simp [ρ2, ρ1, blk, upd, f2]
    have dead : ∀ g, rgo (disj m) (g + 1) ρ3 = [] := by
      intro g
      have : falC ρ3 (blk j) = true := by simp [ρ3, ρ2, ρ1, falC, blk, litF, upd]
      have h : (disj m).any (falC ρ3) = true := List.any_eq_true.2 ⟨blk j, by simp [disj]; exact ⟨j, hj, rfl⟩, this⟩
      simp [rgo, h]
    have I0 := inv_next ρ 0 (by omega) hI.1 n0
    have I1 := inv_next ρ1 1 (by omega) s1 n1
    have I2 := inv_next ρ2 2 (by omega) s2 n2
    simp only [Nat.add_zero] at I0
    rw [step ρ (3 * j) hI.1 n0 sj0 fj0 x0, List.length_append, ih (j + 1) _ _ (by omega) I0 (by omega),
      step ρ1 (3 * j + 1) s1 n1 sj1 fj1 x1, List.length_append, ih (j + 1) _ _ (by omega) I1 (by omega),
      step ρ2 (3 * j + 2) s2 n2 sj2 fj2 x2, List.length_append, ih (j + 1) _ _ (by omega) I2 (by omega)]
    obtain ⟨g', rfl⟩ : ∃ g', g = g' + 1 := ⟨g - 1, by omega⟩
    rw [dead]; simp; ring

/-- **CE-3.** On m disjoint positive clauses the relevant-variable descent returns exactly 3^m regions. -/
theorem ce3 (m : ℕ) : (rgo (disj m) (3 * m + 1) (fun _ => none)).length = 3 ^ m :=
  rgo_count m m 0 _ _ (by omega) ⟨fun i hi => absurd hi (by omega), fun _ _ => rfl⟩ le_rfl

end Compose

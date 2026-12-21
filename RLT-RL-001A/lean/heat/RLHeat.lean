import Mathlib.Algebra.BigOperators.Field
import Mathlib.Analysis.Calculus.DerivativeTest
import Mathlib.Analysis.SpecialFunctions.Trigonometric.Deriv
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.Complex.Trigonometric
import Mathlib.Analysis.Real.Pi.Bounds
import Mathlib.Topology.Order.Compact
import RLCore

/-!
# RLT-RL-001A — the finite exchange and the classical heat equation

Registered claims: F-3, C-2, C-3, C-4, C-5, and the wave and Laplace rows of C-6.
Finite statements are about `RL.stages` (exact rationals); analytic ones about real functions.
-/
open Real Set Filter Topology

namespace RL

/-! ## F-3: the residue-folded reading of `exchange_core.heat_read` -/

theorem choose_eq : ∀ n k, choose n k = n.choose k
  | _, 0 => by simp [choose]
  | 0, _ + 1 => by simp [choose]
  | n + 1, k + 1 => by simp [choose, choose_eq n k, choose_eq n (k + 1), Nat.choose_succ_succ]

theorem sumTo_eq (f : ℕ → ℚ) : ∀ n, sumTo f n = ∑ j ∈ Finset.range (n + 1), f j
  | 0 => by simp [sumTo]
  | n + 1 => by rw [sumTo, sumTo_eq f n, Finset.sum_range_succ _ (n + 1)]

/-- The loop of `path_weights`: state is (the count at each residue, the running binomial `b`) after `j` passes. -/
def loop (M : ℕ) (k : ℕ) : ℕ → (ℤ → ℕ) × ℕ
  | 0 => (fun _ => 0, 1)
  | j + 1 =>
    let c := (loop M k j).1
    let b := (loop M k j).2
    (fun d => c d + (if (2 * (j : ℤ) - k) % M = d then b else 0)
        + (if j ≠ k - j then (if ((k : ℤ) - 2 * j) % M = d then b else 0) else 0),
     b * (k - j) / (j + 1))

theorem loop_snd (M k : ℕ) : ∀ j, (loop M k j).2 = k.choose j
  | 0 => by simp [loop]
  | j + 1 => by
      show (loop M k j).2 * (k - j) / (j + 1) = _
      rw [loop_snd M k j, ← Nat.choose_succ_right_eq, Nat.mul_div_cancel _ (Nat.succ_pos j)]

/-- The number of paths of `k` transfers whose displacement is `d` modulo `M`. -/
def folded (M k : ℕ) (d : ℤ) : ℕ :=
  ∑ j ∈ Finset.range (k + 1), if (2 * (j : ℤ) - k) % M = d then k.choose j else 0

theorem loop_fst (M k : ℕ) (d : ℤ) : ∀ n, 2 * n ≤ k + 1 →
    (loop M k n).1 d = ∑ j ∈ Finset.range n, ((if (2 * (j : ℤ) - k) % M = d then k.choose j else 0)
      + (if (2 * ((k - j : ℕ) : ℤ) - k) % M = d then k.choose (k - j) else 0))
  | 0, _ => by simp [loop]
  | n + 1, h => by
      rw [Finset.sum_range_succ, ← loop_fst M k d n (by omega)]
      show _ + _ + _ = _
      rw [loop_snd, ite_eq_left (by omega : n ≠ k - n), Nat.choose_symm (by omega : n ≤ k),
        show (2 * ((k - n : ℕ) : ℤ) - k) = (k : ℤ) - 2 * n by omega, add_assoc]

theorem sum_reflect_half (f : ℕ → ℕ) (k n : ℕ) (h : 2 * n ≤ k + 1) :
    ∑ j ∈ Finset.range n, (f j + f (k - j)) + ∑ j ∈ Finset.Ico n (k + 1 - n), f j = ∑ j ∈ Finset.range (k + 1), f j := by
  rw [Finset.sum_add_distrib]
  have h1 : ∑ j ∈ Finset.range n, f (k - j) = ∑ j ∈ Finset.Ico (k + 1 - n) (k + 1), f j := by
    rw [Finset.range_eq_Ico, Finset.sum_Ico_reflect f 0 (by omega : n ≤ k + 1)]; simp
  rw [h1, Finset.range_eq_Ico, Finset.range_eq_Ico, add_right_comm,
    Finset.sum_Ico_consecutive f (Nat.zero_le _) (by omega), Finset.sum_Ico_consecutive f (Nat.zero_le _) (by omega)]

/-- `path_weights` runs its loop `k // 2 + 1` times; what it accumulates is the folded path count. -/
theorem loop_eq_folded (M k : ℕ) (d : ℤ) : (loop M k (k / 2 + 1)).1 d = folded M k d := by
  set f : ℕ → ℕ := fun j => if (2 * (j : ℤ) - k) % M = d then k.choose j else 0 with hf
  rcases Nat.even_or_odd' k with ⟨m, rfl | rfl⟩
  · rw [show 2 * m / 2 = m by omega]
    show (loop M (2 * m) m).1 d + _ + _ = _
    rw [loop_fst M (2 * m) d m (by omega), ite_eq_right (by omega : ¬ m ≠ 2 * m - m), loop_snd]
    have := sum_reflect_half f (2 * m) m (by omega)
    rw [show 2 * m + 1 - m = m + 1 by omega, Nat.Ico_succ_singleton, Finset.sum_singleton] at this
    simpa [hf, folded] using this
  · rw [show (2 * m + 1) / 2 + 1 = m + 1 by omega, loop_fst M (2 * m + 1) d (m + 1) (by omega)]
    have := sum_reflect_half f (2 * m + 1) (m + 1) (by omega)
    rw [show 2 * m + 1 + 1 - (m + 1) = m + 1 by omega, Finset.Ico_self, Finset.sum_empty, add_zero] at this
    simpa [hf, folded] using this

theorem periodic_mul {M : ℕ} {u : Config} (h : Periodic M u) (i : ℤ) : ∀ n : ℤ, u (i + M * n) = u i := by
  have : Function.Periodic u (M : ℤ) := h
  intro n; have := this.int_mul n i; simpa [mul_comm] using this

/-- **F-3.** On a ring, the exchange after `k` stages is `Σ_d w_d V_{i+d}` with `w_d` the count accumulated by the
archive's loop, over `2^k`. (Grouping the mirrored weights, as `heat_read` does, reorders this sum.) -/
theorem heat_read_correct {M : ℕ} (hM : 0 < M) {u : Config} (h : Periodic M u) (k : ℕ) (i : ℤ) :
    stages k u i = ∑ d ∈ Finset.range M, ((loop M k (k / 2 + 1)).1 d : ℚ) / 2 ^ k * u ((i + d) % M) := by
  have hM0 : (M : ℤ) ≠ 0 := by exact_mod_cast hM.ne'
  have red : ∀ z : ℤ, u (z % M) = u z := fun z => by
    conv_rhs => rw [← Int.emod_add_mul_ediv z M]
    rw [periodic_mul h]
  simp only [loop_eq_folded, red]
  rw [stages_eq_pathSum, pathSum, sumTo_eq]
  have e : ∀ j ∈ Finset.range (k + 1), (choose k j : ℚ) * u (i + (2 * (j : ℤ) - k)) =
      ∑ d ∈ Finset.range M, (if (2 * (j : ℤ) - k) % M = d then (k.choose j : ℚ) else 0) * u (i + d) := by
    intro j _
    have h0 := Int.emod_nonneg (2 * (j : ℤ) - k) hM0
    have h1 := Int.emod_lt_of_pos (2 * (j : ℤ) - k) (by exact_mod_cast hM : (0 : ℤ) < M)
    rw [Finset.sum_eq_single_of_mem ((2 * (j : ℤ) - k) % M).toNat (by simp; omega)]
    · rw [ite_eq_left (by omega), choose_eq]; congr 1
      rw [Int.toNat_of_nonneg h0, ← red (i + _), ← red (i + (2 * (j : ℤ) - k) % M), Int.add_emod_emod]
    · intro d _ hd; rw [ite_eq_right (by omega), zero_mul]
  rw [Finset.sum_congr rfl e, Finset.sum_comm, Finset.sum_div]
  refine Finset.sum_congr rfl fun d _ => ?_
  rw [← Finset.sum_mul, folded, Nat.cast_sum, mul_div_right_comm]
  congr 2
  refine Finset.sum_congr rfl fun j _ => ?_
  split <;> simp

/-! ## Classical solutions -/

/-- `u x t` is a classical solution of `u_t = κ u_xx` on the circle of circumference `2π`, continuous down to `t = 0`. -/
structure HeatSolution (κ : ℝ) (u : ℝ → ℝ → ℝ) : Prop where
  cont : ContinuousOn (fun p : ℝ × ℝ => u p.1 p.2) (univ ×ˢ Ici 0)
  periodic : ∀ x t, 0 ≤ t → u (x + 2 * π) t = u x t
  pde : ∃ ut ux uxx : ℝ → ℝ → ℝ, ∀ x t, 0 < t →
    HasDerivAt (fun s => u x s) (ut x t) t ∧ HasDerivAt (fun y => u y t) (ux x t) x ∧
    HasDerivAt (fun y => ux y t) (uxx x t) x ∧ ut x t = κ * uxx x t

/-- At a global maximum the second derivative is not positive. -/
theorem second_deriv_nonpos {f f' : ℝ → ℝ} {f'' x₀ : ℝ} (h1 : ∀ x, HasDerivAt f (f' x) x)
    (h2 : HasDerivAt f' f'' x₀) (hmax : ∀ x, f x ≤ f x₀) : f'' ≤ 0 := by
  by_contra hpos
  push Not at hpos
  have hd : deriv f = f' := funext fun x => (h1 x).deriv
  have hloc : IsLocalMax f x₀ := Eventually.of_forall hmax
  have hmin : IsLocalMin f x₀ := by
    refine isLocalMin_of_deriv_deriv_pos ?_ hloc.deriv_eq_zero (h1 x₀).continuousAt
    rw [hd, h2.deriv]; exact hpos
  have hconst : f =ᶠ[𝓝 x₀] fun _ => f x₀ := by
    filter_upwards [hmin] with x hx using le_antisymm (hmax x) hx
  have : deriv (deriv f) x₀ = 0 := by
    rw [hconst.deriv.deriv_eq]; simp
  rw [hd, h2.deriv] at this; linarith

/-- A left maximum in time has a non-negative time derivative. -/
theorem time_deriv_nonneg {g : ℝ → ℝ} {g' t₀ : ℝ} (ht : 0 < t₀) (h : HasDerivAt g g' t₀)
    (hmax : ∀ s, 0 ≤ s → s ≤ t₀ → g s ≤ g t₀) : 0 ≤ g' := by
  have hs := (hasDerivAt_iff_tendsto_slope.1 h).mono_left (nhdsWithin_mono t₀ (fun x (hx : x ∈ Iio t₀) => ne_of_lt hx))
  refine ge_of_tendsto hs ?_
  filter_upwards [Ioo_mem_nhdsLT ht] with s hs'
  rw [slope_def_field]
  exact div_nonneg_of_nonpos (by linarith [hmax s hs'.1.le hs'.2.le]) (by linarith [hs'.2])

theorem HeatSolution.sub {κ : ℝ} {u v : ℝ → ℝ → ℝ} (hu : HeatSolution κ u) (hv : HeatSolution κ v) :
    HeatSolution κ (fun x t => u x t - v x t) := by
  obtain ⟨ut, ux, uxx, hu'⟩ := hu.pde
  obtain ⟨vt, vx, vxx, hv'⟩ := hv.pde
  refine ⟨hu.cont.sub hv.cont, fun x t ht => by rw [hu.periodic x t ht, hv.periodic x t ht],
    fun x t => ut x t - vt x t, fun x t => ux x t - vx x t, fun x t => uxx x t - vxx x t, fun x t ht => ?_⟩
  obtain ⟨a1, a2, a3, a4⟩ := hu' x t ht
  obtain ⟨b1, b2, b3, b4⟩ := hv' x t ht
  exact ⟨a1.sub b1, a2.sub b2, a3.sub b3, by simp only [a4, b4]; ring⟩

/-- **Weak maximum principle:** zero initial data stay non-positive. -/
theorem HeatSolution.nonpos {κ : ℝ} (hκ : 0 ≤ κ) {w : ℝ → ℝ → ℝ} (hw : HeatSolution κ w)
    (h0 : ∀ x, w x 0 = 0) : ∀ x t, 0 ≤ t → w x t ≤ 0 := by
  intro x₁ t₁ ht₁
  by_contra hpos
  push Not at hpos
  have ht : 0 < t₁ := lt_of_le_of_ne ht₁ (fun h => by rw [← h, h0] at hpos; exact lt_irrefl _ hpos)
  have h2π : (0 : ℝ) < 2 * π := by positivity
  set ε := w x₁ t₁ / (2 * t₁) with hε
  have hεpos : 0 < ε := by positivity
  have hεt : ε * t₁ = w x₁ t₁ / 2 := by rw [hε]; field_simp
  -- the maximum of `w - ε t` over one period and `[0, t₁]`
  have hK : IsCompact (Icc (0 : ℝ) (2 * π) ×ˢ Icc (0 : ℝ) t₁) := isCompact_Icc.prod isCompact_Icc
  have hcont : ContinuousOn (fun p : ℝ × ℝ => w p.1 p.2 - ε * p.2) (Icc (0 : ℝ) (2 * π) ×ˢ Icc (0 : ℝ) t₁) :=
    (hw.cont.mono (Set.prod_mono (subset_univ _) Icc_subset_Ici_self)).sub (by fun_prop)
  obtain ⟨⟨x₀, t₀⟩, ⟨hx₀, ht₀⟩, hmaxK⟩ := hK.exists_isMaxOn
    ⟨(0, 0), ⟨le_refl _, h2π.le⟩, ⟨le_refl _, ht₁⟩⟩ hcont
  have hmax : ∀ x t, 0 ≤ t → t ≤ t₁ → w x t - ε * t ≤ w x₀ t₀ - ε * t₀ := by
    intro x t h1 h2
    have hp : Function.Periodic (fun y => w y t) (2 * π) := fun y => hw.periodic y t h1
    obtain ⟨y, hy, hxy⟩ := hp.exists_mem_Ico₀ h2π x
    have := hmaxK (show (y, t) ∈ _ from ⟨⟨hy.1, hy.2.le⟩, h1, h2⟩)
    have e : w x t = w y t := hxy
    rw [e]; exact this
  have hbig := hmax x₁ t₁ ht₁ le_rfl
  have ht₀pos : 0 < t₀ := by
    refine lt_of_le_of_ne ht₀.1 (fun h => ?_)
    rw [← h, h0] at hbig; linarith
  obtain ⟨wt, wx, wxx, hpde⟩ := hw.pde
  have hxx : wxx x₀ t₀ ≤ 0 := by
    refine second_deriv_nonpos (f := fun y => w y t₀) (f' := fun y => wx y t₀)
      (fun x => (hpde x t₀ ht₀pos).2.1) (hpde x₀ t₀ ht₀pos).2.2.1 (fun x => ?_)
    have := hmax x t₀ ht₀.1 ht₀.2; linarith
  have htime : 0 ≤ wt x₀ t₀ - ε * 1 := by
    refine time_deriv_nonneg (g := fun s => w x₀ s - ε * s) ht₀pos
      ((hpde x₀ t₀ ht₀pos).1.sub ((hasDerivAt_id t₀).const_mul ε)) (fun s h1 h2 => ?_)
    exact hmax x₀ s h1 (h2.trans ht₀.2)
  rw [(hpde x₀ t₀ ht₀pos).2.2.2] at htime
  have := mul_nonpos_of_nonneg_of_nonpos hκ hxx
  linarith

/-- **Uniqueness** of the classical solution with given initial data. -/
theorem HeatSolution.unique {κ : ℝ} (hκ : 0 ≤ κ) {u v : ℝ → ℝ → ℝ} (hu : HeatSolution κ u) (hv : HeatSolution κ v)
    (h0 : ∀ x, u x 0 = v x 0) : ∀ x t, 0 ≤ t → u x t = v x t := by
  intro x t ht
  have a := (hu.sub hv).nonpos hκ (fun x => by simp [h0 x]) x t ht
  have b := (hv.sub hu).nonpos hκ (fun x => by simp [h0 x]) x t ht
  linarith

/-- `1 + e^{-m²κt} cos(m x)`. -/
noncomputable def wave1 (m : ℕ) (κ x t : ℝ) : ℝ := 1 + exp (-((m : ℝ) ^ 2 * κ * t)) * cos (m * x)

theorem wave1_solution (m : ℕ) (κ : ℝ) : HeatSolution κ (wave1 m κ) := by
  refine ⟨?_, ?_, fun x t => -((m : ℝ) ^ 2 * κ) * exp (-((m : ℝ) ^ 2 * κ * t)) * cos (m * x),
    fun x t => exp (-((m : ℝ) ^ 2 * κ * t)) * (-sin (m * x) * m),
    fun x t => exp (-((m : ℝ) ^ 2 * κ * t)) * (-(cos (m * x) * m) * m), fun x t _ => ⟨?_, ?_, ?_, by ring⟩⟩
  · unfold wave1; fun_prop
  · intro x t _; unfold wave1
    rw [show (m : ℝ) * (x + 2 * π) = m * x + m * (2 * π) by ring, cos_add_nat_mul_two_pi]
  · have h : HasDerivAt (fun s : ℝ => -((m : ℝ) ^ 2 * κ * s)) (-((m : ℝ) ^ 2 * κ * 1)) t :=
      ((hasDerivAt_id t).const_mul _).neg
    refine ((h.exp.mul_const (cos (m * x))).const_add 1).congr_deriv ?_; ring
  · have h : HasDerivAt (fun y : ℝ => (m : ℝ) * y) (m * 1) x := (hasDerivAt_id x).const_mul _
    refine ((h.cos.const_mul _).const_add 1).congr_deriv ?_; ring
  · have h : HasDerivAt (fun y : ℝ => (m : ℝ) * y) (m * 1) x := (hasDerivAt_id x).const_mul _
    refine ((h.sin.neg.mul_const (m : ℝ)).const_mul _).congr_deriv ?_; ring

/-- The `i`-th of `2m` equally spaced sites on the circle. -/
noncomputable def node (m : ℕ) (i : ℤ) : ℝ := i * (2 * π / (2 * m))

theorem cos_node {m : ℕ} (hm : 0 < m) (i : ℤ) : cos (m * node m i) = (alt i : ℝ) := by
  have hm' : (m : ℝ) ≠ 0 := by exact_mod_cast hm.ne'
  rw [show (m : ℝ) * node m i = i * π by unfold node; field_simp]
  rw [Real.cos_int_mul_pi]
  unfold alt
  rcases Int.even_or_odd i with h | h
  · rw [ite_eq_left (Int.even_iff.1 h), h.neg_one_zpow]; simp
  · rw [ite_eq_right (by have := Int.odd_iff.1 h; omega), h.neg_one_zpow]; simp

/-- The six samples of the proposal: `(2,0,2,0,2,0)`. -/
theorem samples_initial {m : ℕ} (hm : 0 < m) (κ : ℝ) (i : ℤ) :
    wave1 m κ (node m i) 0 = ((1 + 1 * alt i : ℚ) : ℝ) := by
  unfold wave1; rw [cos_node hm]; push_cast; simp

/-- **C-2, C-3.** On `2m` sites, let `u` be any classical solution with initial function `1 + cos(m x)`, `κ > 0`.
Its samples start as the finite configuration does, and at no later time do they equal any stage of the exchange:
site `0` alone already separates them. -/
theorem no_stage_matches {m : ℕ} (hm : 0 < m) {κ : ℝ} (hκ : 0 < κ) {u : ℝ → ℝ → ℝ} (hu : HeatSolution κ u)
    (h0 : ∀ x, u x 0 = 1 + cos (m * x)) :
    (∀ i : ℤ, u (node m i) 0 = ((1 + 1 * alt i : ℚ) : ℝ)) ∧
    ∀ t, 0 < t → ∀ k : ℕ, u (node m 0) t ≠ ((stages k (fun i => 1 + 1 * alt i) 0 : ℚ) : ℝ) := by
  have key := hu.unique hκ.le (wave1_solution m κ) (fun x => by rw [h0]; simp [wave1])
  refine ⟨fun i => by rw [key _ _ le_rfl, samples_initial hm], fun t ht k h => ?_⟩
  rw [key _ _ ht.le, wave1, cos_node hm, stages_alt] at h
  have a0 : alt 0 = 1 := by simp [alt]
  have hm' : (0 : ℝ) < m := by exact_mod_cast hm
  have hlt : exp (-((m : ℝ) ^ 2 * κ * t)) < 1 := by rw [exp_lt_one_iff]; have : 0 < (m : ℝ) ^ 2 * κ * t := by positivity
                                                    linarith
  have hpos := exp_pos (-((m : ℝ) ^ 2 * κ * t))
  rw [a0] at h
  split at h <;> push_cast at h <;> linarith

/-- The proposal's case: six sites, `cos 3x`. -/
theorem six_sites {κ : ℝ} (hκ : 0 < κ) {u : ℝ → ℝ → ℝ} (hu : HeatSolution κ u) (h0 : ∀ x, u x 0 = 1 + cos (3 * x)) :
    ∀ t, 0 < t → ∀ k : ℕ, ¬ ∀ i : ℤ, u (node 3 i) t = ((stages k (fun i => 1 + 1 * alt i) i : ℚ) : ℝ) :=
  fun t ht k h => (no_stage_matches (m := 3) (by norm_num) hκ hu (by simpa using h0)).2 t ht k (h 0)

/-! ## C-4: convergence under refinement -/

/-- The exchange on real configurations. -/
noncomputable def stepR (u : ℤ → ℝ) : ℤ → ℝ := fun i => (u (i - 1) + u (i + 1)) / 2

theorem stepR_cast (u : Config) (i : ℤ) : stepR (fun j => (u j : ℝ)) i = (step u i : ℚ) := by
  rw [step_eq, stepR]; push_cast; ring

/-- A sampled mode is multiplied by `cos(n h)` at every stage (the archive's mode-wise reading, E.10). -/
theorem stepR_mode (n h φ : ℝ) (k : ℕ) (i : ℤ) :
    (stepR^[k] fun j => sin (n * (j * h) + φ)) i = cos (n * h) ^ k * sin (n * (i * h) + φ) := by
  induction k generalizing i with
  | zero => simp
  | succ k ih =>
    rw [Function.iterate_succ_apply', stepR, ih, ih]
    push_cast
    rw [show n * ((i - 1) * h) + φ = (n * (i * h) + φ) - n * h by ring,
      show n * ((i + 1) * h) + φ = (n * (i * h) + φ) + n * h by ring, sin_sub (n * (i * h) + φ), sin_add (n * (i * h) + φ) (n * h)]; ring

theorem cos_sub_exp {θ : ℝ} (h : |θ| ≤ 1) : |cos θ - exp (-(θ ^ 2 / 2))| ≤ θ ^ 4 / 3 := by
  have h1 := cos_bound h
  have hsq : θ ^ 2 ≤ 1 := by rw [← sq_abs]; exact pow_le_one₀ (abs_nonneg _) h
  have h2 := abs_exp_sub_one_sub_id_le (x := -(θ ^ 2 / 2)) (by rw [abs_neg, abs_of_nonneg (by positivity)]; linarith)
  have h4 : |θ| ^ 4 = θ ^ 4 := by rw [show (4 : ℕ) = 2 * 2 by norm_num, pow_mul, pow_mul, sq_abs]
  rw [h4] at h1
  have e : (-(θ ^ 2 / 2)) ^ 2 = θ ^ 4 / 4 := by ring
  rw [e] at h2
  have hn : 0 ≤ θ ^ 4 := by positivity
  rw [abs_le] at h1 h2 ⊢
  constructor <;> linarith [h1.1, h1.2, h2.1, h2.2]

theorem pow_sub_pow_le {a b : ℝ} (ha : |a| ≤ 1) (hb : |b| ≤ 1) : ∀ k : ℕ, |a ^ k - b ^ k| ≤ k * |a - b|
  | 0 => by simp
  | k + 1 => by
      have ih := pow_sub_pow_le ha hb k
      have e : a ^ (k + 1) - b ^ (k + 1) = a * (a ^ k - b ^ k) + (a - b) * b ^ k := by ring
      rw [e]
      have hbk : |b ^ k| ≤ 1 := by rw [abs_pow]; exact pow_le_one₀ (abs_nonneg _) hb
      calc |a * (a ^ k - b ^ k) + (a - b) * b ^ k|
          ≤ |a| * |a ^ k - b ^ k| + |a - b| * |b ^ k| := by rw [← abs_mul, ← abs_mul]; exact abs_add_le _ _
        _ ≤ 1 * (k * |a - b|) + |a - b| * 1 := by gcongr
        _ = ((k + 1 : ℕ) : ℝ) * |a - b| := by push_cast; ring

/-- **C-4.** With site spacing `h` and `t = k h²/2`, the exchange of a sampled mode `n` differs from the classical
solution `e^{-n²t} sin(n x + φ)` at every site by at most `(2/3) n⁴ t h²`, whenever `|n h| ≤ 1`. -/
theorem mode_convergence (n h φ : ℝ) (hnh : |n * h| ≤ 1) (k : ℕ) (i : ℤ) :
    |(stepR^[k] fun j => sin (n * (j * h) + φ)) i - exp (-(n ^ 2 * (k * h ^ 2 / 2))) * sin (n * (i * h) + φ)|
      ≤ 2 / 3 * n ^ 4 * (k * h ^ 2 / 2) * h ^ 2 := by
  rw [stepR_mode, ← sub_mul, abs_mul]
  have e : exp (-(n ^ 2 * (k * h ^ 2 / 2))) = exp (-((n * h) ^ 2 / 2)) ^ k := by
    rw [← exp_natCast_mul]; congr 1; ring
  have hb : |exp (-((n * h) ^ 2 / 2))| ≤ 1 := by
    rw [abs_of_pos (exp_pos _), exp_le_one_iff]; have : 0 ≤ (n * h) ^ 2 / 2 := by positivity
    linarith
  rw [e]
  calc |cos (n * h) ^ k - exp (-((n * h) ^ 2 / 2)) ^ k| * |sin (n * (i * h) + φ)|
      ≤ |cos (n * h) ^ k - exp (-((n * h) ^ 2 / 2)) ^ k| * 1 := by gcongr; exact abs_sin_le_one _
    _ ≤ k * |cos (n * h) - exp (-((n * h) ^ 2 / 2))| := by rw [mul_one]; exact pow_sub_pow_le (abs_cos_le_one _) hb k
    _ ≤ k * ((n * h) ^ 4 / 3) := by gcongr; exact cos_sub_exp hnh
    _ = 2 / 3 * n ^ 4 * (k * h ^ 2 / 2) * h ^ 2 := by ring

/-! ## C-5: no coefficient makes a radius-one rule equal to sampled heat flow -/

/-- `T_r` on real configurations. -/
noncomputable def TR (r : ℝ) (u : ℤ → ℝ) : ℤ → ℝ := fun i => u i - r * (2 * u i - u (i - 1) - u (i + 1))

/-- **C-5.** On six sites, no `r` and no elapsed time `τ = κ t > 0` make one application of `T_r` equal to the
heat flow on the modes 1, 2 and 3 together. -/
theorem no_exact_coefficient (r τ : ℝ) (hτ : 0 < τ)
    (h : ∀ n : ℕ, n ∈ ({1, 2, 3} : Finset ℕ) →
      TR r (fun i => cos (n * node 3 i)) 0 = exp (-((n : ℝ) ^ 2 * τ)) * cos (n * node 3 0)) : False := by
  have c1 : cos (π / 3) = 1 / 2 := cos_pi_div_three
  have c2 : cos (2 * (π / 3)) = -1 / 2 := by rw [cos_two_mul, c1]; norm_num
  have c3 : cos (3 * (π / 3)) = -1 := by rw [show 3 * (π / 3) = π by ring, cos_pi]
  have h1 := h 1 (by simp); have h2 := h 2 (by simp); have h3 := h 3 (by simp)
  have nd1 : node 3 (0 + 1) = π / 3 := by unfold node; push_cast; ring
  have nd0 : node 3 0 = 0 := by simp [node]
  have ndm : node 3 (0 - 1) = -(π / 3) := by unfold node; push_cast; ring
  set q := exp (-τ) with hq
  have q0 : 0 < q := exp_pos _
  have q1 : q < 1 := by rw [hq, exp_lt_one_iff]; linarith
  have e2 : exp (-((2 : ℝ) ^ 2 * τ)) = q ^ 4 := by rw [hq, ← exp_natCast_mul]; congr 1; push_cast; ring
  have e3 : exp (-((3 : ℝ) ^ 2 * τ)) = q ^ 9 := by rw [hq, ← exp_natCast_mul]; congr 1; push_cast; ring
  simp only [TR, nd1, nd0, ndm, mul_neg, cos_neg, mul_zero, cos_zero, Nat.cast_one, one_mul, Nat.cast_ofNat, c1, c2, c3,
    e2, e3, one_pow, ← hq] at h1 h2 h3
  -- 1 - r = q,  1 - 3r = q⁴,  1 - 4r = q⁹
  have r1 : r = 1 - q := by linarith
  have a : q ^ 4 = 3 * q - 2 := by rw [r1] at h2; linarith
  have b : q ^ 9 = 4 * q - 3 := by rw [r1] at h3; linarith
  have c : (q - 1) * (q ^ 3 + q ^ 2 + q - 2) = 0 := by linear_combination a
  have d : q ^ 3 + q ^ 2 + q - 2 = 0 := by
    rcases mul_eq_zero.1 c with h | h
    · linarith
    · exact h
  have e : q ^ 9 = 9 * q ^ 3 - 12 * q ^ 2 + 4 * q := by
    have : q ^ 9 = q * (q ^ 4) ^ 2 := by ring
    rw [this, a]; ring
  -- 9q³ - 12q² + 3 = 0 has q = 1 as a factor: 3(q - 1)(3q² - q - 1) = 0
  have f : (q - 1) * (3 * q ^ 2 - q - 1) = 0 := by rw [b] at e; linear_combination -e / 3
  have g : 3 * q ^ 2 - q - 1 = 0 := by
    rcases mul_eq_zero.1 f with h | h
    · linarith
    · exact h
  nlinarith [q0, q1, d, g]

/-! ## C-6: two rows where the correspondence is exact -/

/-- Any `f(x - t) + g(x + t)`, sampled at `x = i h`, `t = k h`, obeys the archive's wave relation exactly. -/
theorem wave_relation_exact (f g : ℝ → ℝ) (h : ℝ) (i k : ℤ) :
    let U := fun (i k : ℤ) => f (i * h - k * h) + g (i * h + k * h)
    U i (k + 1) + U i (k - 1) = U (i + 1) k + U (i - 1) k := by
  simp only; push_cast
  rw [show (i : ℝ) * h - (k + 1) * h = (i - 1) * h - k * h by ring, show (i : ℝ) * h + (k + 1) * h = (i + 1) * h + k * h by ring,
    show (i : ℝ) * h - (k - 1) * h = (i + 1) * h - k * h by ring, show (i : ℝ) * h + (k - 1) * h = (i - 1) * h + k * h by ring]
  ring

/-- The affine solution of `u'' = 0` with ends `A`, `B`, sampled at `N` interior sites, is the archive's Laplace reading. -/
theorem laplace_exact (A B ℓ : ℝ) (hℓ : ℓ ≠ 0) (N i : ℕ) :
    A + (B - A) * (i * (ℓ / (N + 1))) / ℓ = (A * (N + 1 - i) + B * i) / (N + 1) := by
  have : (N : ℝ) + 1 ≠ 0 := by positivity
  field_simp; ring

end RL

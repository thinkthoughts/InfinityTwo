/-!
# RLT-RL-001A — the finite exchange rule, in core Lean (no Mathlib)

A configuration is a function `u : Int → Rat`; a ring of `M` sites is a configuration with `Periodic M u`.
`step` is the archive's exchange `u - (1/2) L u` with `(L u)_i = 2u_i - u_{i-1} - u_{i+1}`.
Registered claims: F-1, F-2, F-4, U-1 … U-6, C-1.
-/
namespace RL

abbrev Config := Int → Rat

/-- The archive's operator, `(L u)_i = 2u_i - u_{i-1} - u_{i+1}`. -/
def lap (u : Config) : Config := fun i => 2 * u i - u (i - 1) - u (i + 1)

/-- One stage of exchange: `u - (1/2) L u`. -/
def step (u : Config) : Config := fun i => u i - 1 / 2 * lap u i

/-- `k` stages. -/
def stages : Nat → Config → Config
  | 0, u => u
  | k + 1, u => step (stages k u)

def Periodic (M : Nat) (u : Config) : Prop := ∀ i, u (i + M) = u i

/-- Each count divides equally across its two adjacencies. -/
theorem step_eq (u : Config) (i : Int) : step u i = (u (i - 1) + u (i + 1)) / 2 := by
  simp only [step, lap]; grind

/-! ## F-1: the path-count formula -/

def choose : Nat → Nat → Nat
  | _, 0 => 1
  | 0, _ + 1 => 0
  | n + 1, k + 1 => choose n k + choose n (k + 1)

/-- `f 0 + … + f n`. -/
def sumTo (f : Nat → Rat) : Nat → Rat
  | 0 => f 0
  | n + 1 => sumTo f n + f (n + 1)

/-- The sum over path counts: `C(k,j)` paths displace by `2j - k`. -/
def pathSum (k : Nat) (u : Config) (i : Int) : Rat :=
  sumTo (fun j => (choose k j : Rat) * u (i + (2 * (j : Int) - k))) k

theorem choose_self_succ : ∀ n m, n < m → choose n m = 0
  | 0, m + 1, _ => by simp [choose]
  | n + 1, m + 1, h => by
      simp [choose, choose_self_succ n m (by omega), choose_self_succ n (m + 1) (by omega)]

theorem sumTo_congr {f g : Nat → Rat} : ∀ n, (∀ j, j ≤ n → f j = g j) → sumTo f n = sumTo g n
  | 0, h => by simpa [sumTo] using h 0 (by omega)
  | n + 1, h => by
      simp only [sumTo]
      rw [sumTo_congr n (fun j hj => h j (by omega)), h (n + 1) (by omega)]

theorem sumTo_add (f g : Nat → Rat) : ∀ n, sumTo (fun j => f j + g j) n = sumTo f n + sumTo g n
  | 0 => rfl
  | n + 1 => by simp only [sumTo, sumTo_add f g n]; grind

theorem sumTo_zero_tail (f : Nat → Rat) (n : Nat) (h : f (n + 1) = 0) : sumTo f (n + 1) = sumTo f n := by
  simp only [sumTo, h]; grind

/-- Splitting off the first term. -/
theorem sumTo_shift (f : Nat → Rat) : ∀ n, sumTo f (n + 1) = f 0 + sumTo (fun j => f (j + 1)) n
  | 0 => rfl
  | n + 1 => by
      have := sumTo_shift f n
      simp only [sumTo] at this ⊢; grind

/-- Pascal's rule carried through the sum. -/
theorem pathSum_succ (k : Nat) (u : Config) (i : Int) :
    pathSum (k + 1) u i = pathSum k u (i - 1) + pathSum k u (i + 1) := by
  have hL : pathSum k u (i - 1) =
      sumTo (fun j => (choose k j : Rat) * u (i + (2 * (j : Int) - (k + 1 : Nat)))) (k + 1) := by
    rw [sumTo_zero_tail _ _ (by rw [choose_self_succ k (k + 1) (by omega)]; grind)]
    refine sumTo_congr k (fun j _ => ?_)
    show _ * u _ = _ * u _
    rw [show i - 1 + (2 * (j : Int) - k) = i + (2 * (j : Int) - (k + 1 : Nat)) by omega]
  have hR : pathSum k u (i + 1) =
      sumTo (fun j => (choose k j : Rat) * u (i + (2 * ((j + 1 : Nat) : Int) - (k + 1 : Nat)))) k := by
    refine sumTo_congr k (fun j _ => ?_)
    show _ * u _ = _ * u _
    rw [show i + 1 + (2 * (j : Int) - k) = i + (2 * ((j + 1 : Nat) : Int) - (k + 1 : Nat)) by omega]
  rw [hL, hR, pathSum, sumTo_shift, sumTo_shift]
  have : sumTo (fun j => (choose (k + 1) (j + 1) : Rat) * u (i + (2 * ((j + 1 : Nat) : Int) - (k + 1 : Nat)))) k
      = sumTo (fun j => (choose k (j + 1) : Rat) * u (i + (2 * ((j + 1 : Nat) : Int) - (k + 1 : Nat)))) k
      + sumTo (fun j => (choose k j : Rat) * u (i + (2 * ((j + 1 : Nat) : Int) - (k + 1 : Nat)))) k := by
    rw [← sumTo_add]
    refine sumTo_congr k (fun j _ => ?_)
    have : (choose (k + 1) (j + 1) : Rat) = choose k j + choose k (j + 1) := by
      simp only [choose]; exact Rat.natCast_add _ _
    simp only [this]; grind
  rw [this]
  have h0 : choose (k + 1) 0 = choose k 0 := by cases k <;> rfl
  simp only [h0]; grind

/-- **F-1.** `k` stages of exchange equal the binomial path sum over `2^k`, for every configuration. -/
theorem stages_eq_pathSum (u : Config) : ∀ k i, stages k u i = pathSum k u i / 2 ^ k
  | 0, i => by simp [stages, pathSum, sumTo, choose]; grind
  | k + 1, i => by
      rw [stages, step_eq, stages_eq_pathSum u k, stages_eq_pathSum u k, pathSum_succ]
      have : (2 : Rat) ^ (k + 1) = 2 ^ k * 2 := Rat.pow_succ _ _
      rw [this]
      have : (2 : Rat) ^ k ≠ 0 := by
        have : (0 : Rat) < 2 ^ k := Rat.pow_pos (by decide)
        grind
      grind

/-! ## F-2: invariants -/

/-- Composition across stages: a configuration read at stage `m`, taken as a boundary, reads on as the first does. -/
theorem stages_add (u : Config) (m : Nat) : ∀ k, stages (k + m) u = stages k (stages m u)
  | 0 => by simp [stages]
  | k + 1 => by rw [show k + 1 + m = (k + m) + 1 by omega, stages, stages_add u m k, stages]

theorem step_periodic {M : Nat} {u : Config} (h : Periodic M u) : Periodic M (step u) := by
  intro i
  rw [step_eq, step_eq, show i + (M : Int) - 1 = i - 1 + M by omega, show i + (M : Int) + 1 = i + 1 + M by omega, h, h]

theorem stages_periodic {M : Nat} {u : Config} (h : Periodic M u) : ∀ k, Periodic M (stages k u)
  | 0 => h
  | k + 1 => step_periodic (stages_periodic h k)

/-- `u 0 + … + u (M-1)`: the ring total. -/
def total : Nat → Config → Rat
  | 0, _ => 0
  | M + 1, u => total M u + u M

theorem total_shift (u : Config) : ∀ M, total M (fun i => u (i + 1)) = total M u + u M - u 0
  | 0 => by simp [total]; grind
  | M + 1 => by
      simp only [total, total_shift u M]
      have : ((M + 1 : Nat) : Int) = (M : Int) + 1 := by omega
      rw [this]; grind

theorem total_step_aux (u : Config) : ∀ M, total M (step u) =
    (total M (fun i => u (i - 1)) + total M (fun i => u (i + 1))) / 2
  | 0 => by simp [total]; try grind
  | M + 1 => by simp only [total, total_step_aux u M, step_eq]; grind

/-- One stage keeps the ring total. -/
theorem total_step {M : Nat} {u : Config} (h : Periodic M u) : total M (step u) = total M u := by
  have h1 := total_shift u M
  have h2 := total_shift (fun i => u (i - 1)) M
  have e : (fun i : Int => (fun i => u (i - 1)) (i + 1)) = u := by
    funext i; show u (i + 1 - 1) = u i; rw [show i + 1 - 1 = i by omega]
  rw [e] at h2
  have p0 : u (M : Int) = u 0 := by have := h 0; rwa [show (0 : Int) + M = M by omega] at this
  have p1 : u ((M : Int) - 1) = u (0 - 1) := by
    have := h (0 - 1); rwa [show (0 : Int) - 1 + M = M - 1 by omega] at this
  have h2' : total M u = total M (fun i => u (i - 1)) + u ((M : Int) - 1) - u (0 - 1) := h2
  rw [total_step_aux]; grind

/-- **Conservation** at every stage. -/
theorem total_stages {M : Nat} {u : Config} (h : Periodic M u) : ∀ k, total M (stages k u) = total M u
  | 0 => rfl
  | k + 1 => by rw [stages, total_step (stages_periodic h k), total_stages h k]

/-- **Bounds** at every stage. -/
theorem stages_bounds {u : Config} {a b : Rat} (h : ∀ i, a ≤ u i ∧ u i ≤ b) : ∀ k i, a ≤ stages k u i ∧ stages k u i ≤ b
  | 0, i => h i
  | k + 1, i => by
      have l := stages_bounds h k (i - 1); have r := stages_bounds h k (i + 1)
      rw [stages, step_eq]; constructor <;> grind

def reflect (u : Config) : Config := fun i => u (-i)

/-- **Reflection covariance.** -/
theorem stages_reflect (u : Config) : ∀ k, stages k (reflect u) = reflect (stages k u)
  | 0 => rfl
  | k + 1 => by
      funext i
      rw [stages, stages_reflect u k]
      show step (reflect (stages k u)) i = step (stages k u) (-i)
      rw [step_eq, step_eq]
      show (stages k u (-(i - 1)) + stages k u (-(i + 1))) / 2 = _
      rw [show -(i - 1) = -i + 1 by omega, show -(i + 1) = -i - 1 by omega]; grind

/-! ## F-4: the configurations read the same at every stage are the uniform ones -/

theorem fixed_iff_const {M : Nat} (hM : 0 < M) {u : Config} (hp : Periodic M u) :
    step u = u ↔ ∀ i, u i = u 0 := by
  constructor
  · intro h
    -- differences are constant, and a constant difference on a ring vanishes
    have hd : ∀ i, u (i + 1) - u i = u i - u (i - 1) := by
      intro i; have := congrFun h i; rw [step_eq] at this; grind
    have hn : ∀ n : Nat, u (n : Int) = u 0 + n * (u 1 - u 0) ∧ u ((n : Int) + 1) = u 0 + (n + 1) * (u 1 - u 0) := by
      intro n
      induction n with
      | zero => constructor <;> simp <;> grind
      | succ n ih =>
        have e := hd ((n : Int) + 1)
        rw [show (n : Int) + 1 - 1 = n by omega] at e
        have c : ((n + 1 : Nat) : Int) = (n : Int) + 1 := by omega
        have c' : ((n + 1 : Nat) : Rat) = (n : Rat) + 1 := Rat.natCast_add _ _
        rw [c, c']; constructor <;> grind
    have h0 : u (M : Int) = u 0 := by have := hp 0; rwa [show (0 : Int) + M = M by omega] at this
    have hM' : (M : Rat) ≠ 0 := by
      intro e; have : M = 0 := by exact_mod_cast e
      omega
    have hz : u 1 - u 0 = 0 := by have := (hn M).1; grind
    have hall : ∀ n : Nat, ∀ i, u (i + n * (M : Int)) = u i := by
      intro n; induction n with
      | zero => intro i; simp
      | succ n ih =>
        intro i
        rw [show i + ((n + 1 : Nat) : Int) * (M : Int) = (i + M) + n * (M : Int) by
          rw [show ((n + 1 : Nat) : Int) = (n : Int) + 1 by omega, Int.add_mul]; omega, ih, hp]
    intro i
    have hi : 0 ≤ i + (i.natAbs : Int) * (M : Int) := by
      have : (i.natAbs : Int) * 1 ≤ (i.natAbs : Int) * (M : Int) := Int.mul_le_mul_of_nonneg_left (by omega) (by omega)
      omega
    rw [← hall i.natAbs i]
    obtain ⟨n, hn'⟩ := Int.eq_ofNat_of_zero_le hi
    rw [hn', (hn n).1, hz]; grind
  · intro h; funext i; rw [step_eq, h (i - 1), h (i + 1), h i]; grind

/-! ## U: which premises fix the coefficient -/

/-- A linear, uniform, radius-one rule. -/
def rule (a b c : Rat) (u : Config) : Config := fun i => a * u i + b * u (i - 1) + c * u (i + 1)

/-- The conservative symmetric family `T_r = I - r L`. -/
def T (r : Rat) (u : Config) : Config := fun i => u i - r * lap u i

theorem T_half : T (1 / 2) = step := rfl

theorem T_eq_rule (r : Rat) : T r = rule (1 - 2 * r) r r := by
  funext u i; simp only [T, rule, lap]; grind

/-- One unit at each site congruent to `0` modulo `M`. -/
def spike (M : Nat) : Config := fun i => if i % (M : Int) = 0 then 1 else 0

theorem spike_periodic (M : Nat) : Periodic M (spike M) := by intro i; simp [spike]

/-- **U-1.** On a ring of at least three sites the action determines the three coefficients. -/
theorem rule_injective {M : Nat} (hM : 3 ≤ M) {a b c a' b' c' : Rat}
    (h : ∀ u, Periodic M u → rule a b c u = rule a' b' c' u) : a = a' ∧ b = b' ∧ c = c' := by
  have hs := h _ (spike_periodic M)
  have s0 : spike M 0 = 1 := by simp [spike]
  have s1 : spike M 1 = 0 := by simp only [spike]; rw [Int.emod_eq_of_lt (by omega) (by omega)]; simp
  have s2 : spike M 2 = 0 := by simp only [spike]; rw [Int.emod_eq_of_lt (by omega) (by omega)]; simp
  have m1 : spike M (-1) = 0 := by
    have := spike_periodic M (-1); rw [← this]; simp only [spike]
    rw [Int.emod_eq_of_lt (by omega) (by omega)]; rw [ite_eq_right (by omega)]
  have m2 : spike M (-2) = 0 := by
    have := spike_periodic M (-2); rw [← this]; simp only [spike]
    rw [Int.emod_eq_of_lt (by omega) (by omega)]; rw [ite_eq_right (by omega)]
  have e0 := congrFun hs 0; have e1 := congrFun hs 1; have e2 := congrFun hs (-1)
  simp only [rule, show (0 : Int) - 1 = -1 by rfl, show (0 : Int) + 1 = 1 by rfl, show (1 : Int) - 1 = 0 by rfl,
    show (1 : Int) + 1 = 2 by rfl, show (-1 : Int) - 1 = -2 by rfl, show (-1 : Int) + 1 = 0 by rfl, s0, s1, s2, m1, m2] at e0 e1 e2
  refine ⟨?_, ?_, ?_⟩ <;> grind

/-- The three structural premises, each stated on a ring of `M` sites. -/
def KeepsConstants (M : Nat) (F : Config → Config) : Prop :=
  ∀ u, Periodic M u → (∀ i, u i = u 0) → F u = u
def ReflectionCovariant (M : Nat) (F : Config → Config) : Prop :=
  ∀ u, Periodic M u → F (reflect u) = reflect (F u)
/-- No count stays where it is: a unit alone on its site leaves nothing there. -/
def RetainsNothing (M : Nat) (F : Config → Config) : Prop := F (spike M) 0 = 0
def KeepsTotal (M : Nat) (F : Config → Config) : Prop := ∀ u, Periodic M u → total M (F u) = total M u
def KeepsBounds (F : Config → Config) : Prop :=
  ∀ u a b, (∀ i, a ≤ u i ∧ u i ≤ b) → ∀ i, a ≤ F u i ∧ F u i ≤ b

theorem reflect_periodic {M : Nat} {u : Config} (h : Periodic M u) : Periodic M (reflect u) := by
  intro i; show u (-(i + M)) = u (-i); have := h (-(i + M)); rw [← this]; congr 1; omega

/-- **U-2.** Constants and reflection leave exactly the one-parameter family `T_r`. -/
theorem family_iff {M : Nat} (hM : 3 ≤ M) (a b c : Rat) :
    (KeepsConstants M (rule a b c) ∧ ReflectionCovariant M (rule a b c)) ↔ ∃ r, rule a b c = T r := by
  constructor
  · rintro ⟨hc, hr⟩
    have one := congrFun (hc (fun _ => 1) (fun _ => rfl) (fun _ => rfl)) 0
    simp only [rule] at one
    have sw : ∀ u, Periodic M u → rule a b c u = rule a c b u := by
      intro u hu; funext i
      have := congrFun (hr _ (reflect_periodic hu)) (i)
      simp only [rule, reflect, Int.neg_neg, show -(-i - 1) = i + 1 by omega, show -(-i + 1) = i - 1 by omega] at this ⊢
      grind
    obtain ⟨-, hbc, -⟩ := rule_injective hM sw
    refine ⟨b, ?_⟩
    rw [T_eq_rule]; congr 1 <;> grind
  · rintro ⟨r, h⟩
    rw [h]
    refine ⟨fun u _ hu => ?_, fun u _ => ?_⟩
    · funext i; simp only [T, lap, hu i, hu (i - 1), hu (i + 1)]; grind
    · funext i; simp only [T, lap, reflect, show -(i - 1) = -i + 1 by omega, show -(i + 1) = -i - 1 by omega]; grind

theorem T_retains {M : Nat} (hM : 2 ≤ M) (r : Rat) : T r (spike M) 0 = 1 - 2 * r := by
  have s0 : spike M 0 = 1 := by simp [spike]
  have s1 : spike M 1 = 0 := by simp only [spike]; rw [Int.emod_eq_of_lt (by omega) (by omega)]; simp
  have m1 : spike M (-1) = 0 := by
    have := spike_periodic M (-1); rw [← this]; simp only [spike]
    rw [Int.emod_eq_of_lt (by omega) (by omega)]; rw [ite_eq_right (by omega)]
  simp only [T, lap, show (0 : Int) - 1 = -1 by rfl, show (0 : Int) + 1 = 1 by rfl, s0, s1, m1]; grind

/-- **U-3.** With `RetainsNothing` added, the rule is the archive's exchange and no other; and the exchange has all three. -/
theorem exchange_unique {M : Nat} (hM : 3 ≤ M) (a b c : Rat) :
    (KeepsConstants M (rule a b c) ∧ ReflectionCovariant M (rule a b c) ∧ RetainsNothing M (rule a b c))
      ↔ rule a b c = step := by
  constructor
  · rintro ⟨h1, h2, h3⟩
    obtain ⟨r, hr⟩ := (family_iff hM a b c).1 ⟨h1, h2⟩
    rw [hr] at h3 ⊢
    have : (1 : Rat) - 2 * r = 0 := by rw [← T_retains (by omega : 2 ≤ M) r]; exact h3
    rw [← T_half]; congr 1; grind
  · intro h
    obtain ⟨h1, h2⟩ := (family_iff hM a b c).2 ⟨1 / 2, by rw [h, T_half]⟩
    refine ⟨h1, h2, ?_⟩
    rw [h, ← T_half]; show T (1 / 2) (spike M) 0 = 0
    rw [T_retains (by omega)]; grind

theorem total_const (c : Rat) : ∀ N, total N (fun _ => c) = N * c
  | 0 => by simp [total]
  | N + 1 => by
      have : ((N + 1 : Nat) : Rat) = (N : Rat) + 1 := Rat.natCast_add _ _
      simp only [total, total_const c N, this]; grind

/-- For uniform linear rules, keeping the ring total already gives constants, so it can replace that premise in U-3. -/
theorem constants_of_total {M : Nat} (hM : 0 < M) {a b c : Rat} (h : KeepsTotal M (rule a b c)) :
    KeepsConstants M (rule a b c) := by
  have h1 := h (fun _ => 1) (fun _ => rfl)
  have e : rule a b c (fun _ => 1) = fun _ => a + b + c := by funext i; simp only [rule]; grind
  rw [e, total_const, total_const] at h1
  have hM' : (M : Rat) ≠ 0 := by
    intro e; have : M = 0 := by exact_mod_cast e
    omega
  have hs : a + b + c = 1 := by grind
  intro u _ hu; funext i; simp only [rule, hu i, hu (i - 1), hu (i + 1)]
  have : a * u 0 + b * u 0 + c * u 0 = (a + b + c) * u 0 := by grind
  rw [this, hs]; grind

theorem T_total {M : Nat} (r : Rat) {u : Config} (hu : Periodic M u) : total M (T r u) = total M u := by
  have key : ∀ N, total N (T r u) = (1 - 2 * r) * total N u + 2 * r * total N (step u) := by
    intro N; induction N with
    | zero => simp [total]; try grind
    | succ N ih => simp only [total, ih]; simp only [T, step, lap]; grind
  rw [key, total_step hu]; grind

theorem T_bounds {r : Rat} (h0 : 0 ≤ r) (h1 : r ≤ 1 / 2) : KeepsBounds (T r) := by
  intro u a b h i
  have hi := h i; have hl := h (i - 1); have hr := h (i + 1)
  have e : T r u i = (1 - 2 * r) * u i + r * u (i - 1) + r * u (i + 1) := by simp only [T, lap]; grind
  have p : ∀ x : Rat, a ≤ x ∧ x ≤ b → ∀ s : Rat, 0 ≤ s → s * a ≤ s * x ∧ s * x ≤ s * b := fun x hx s hs =>
    ⟨Rat.mul_le_mul_of_nonneg_left hx.1 hs, Rat.mul_le_mul_of_nonneg_left hx.2 hs⟩
  have q0 := p _ hi (1 - 2 * r) (by grind)
  have q1 := p _ hl r h0
  have q2 := p _ hr r h0
  rw [e]; constructor <;> grind

/-- **U-4.** Every `r` in `[0, 1/2]` keeps constants, total, reflection and bounds. -/
theorem family_admissible {M : Nat} (hM : 3 ≤ M) {r : Rat} (h0 : 0 ≤ r) (h1 : r ≤ 1 / 2) :
    KeepsConstants M (T r) ∧ KeepsTotal M (T r) ∧ ReflectionCovariant M (T r) ∧ KeepsBounds (T r) := by
  have := (family_iff hM (1 - 2 * r) r r).2 ⟨r, (T_eq_rule r).symm⟩
  rw [← T_eq_rule] at this
  exact ⟨this.1, fun _ hu => T_total r hu, this.2, T_bounds h0 h1⟩

/-- Those four premises do not select the exchange: `r = 1/4` has them all and is another rule. -/
theorem four_premises_insufficient {M : Nat} (hM : 3 ≤ M) :
    (KeepsConstants M (T (1 / 4)) ∧ KeepsTotal M (T (1 / 4)) ∧ ReflectionCovariant M (T (1 / 4)) ∧ KeepsBounds (T (1 / 4)))
      ∧ T (1 / 4) ≠ step := by
  refine ⟨family_admissible hM (by grind) (by grind), fun h => ?_⟩
  have := congrFun (congrFun h (spike M)) 0
  rw [← T_half, T_retains (by omega), T_retains (by omega)] at this
  grind

/-- A symmetric rule of radius two: `(u_{i-2} + u_{i+2}) / 2`. -/
def radiusTwo (u : Config) : Config := fun i => (u (i - 2) + u (i + 2)) / 2

/-- **U-5.** Each premise is needed: without it another rule has all the others (on a ring of 5 sites). -/
theorem premises_needed :
    -- without constants: twice the exchange
    (ReflectionCovariant 5 (rule 0 1 1) ∧ RetainsNothing 5 (rule 0 1 1) ∧ rule 0 1 1 ≠ step) ∧
    -- without reflection: transport one way
    (KeepsConstants 5 (rule 0 1 0) ∧ RetainsNothing 5 (rule 0 1 0) ∧ rule 0 1 0 ≠ step) ∧
    -- without zero retention: half of each count stays
    (KeepsConstants 5 (rule (1/2) (1/4) (1/4)) ∧ ReflectionCovariant 5 (rule (1/2) (1/4) (1/4)) ∧ rule (1/2) (1/4) (1/4) ≠ step) ∧
    -- without radius one: exchange across two adjacencies
    (KeepsConstants 5 radiusTwo ∧ ReflectionCovariant 5 radiusTwo ∧ RetainsNothing 5 radiusTwo ∧ radiusTwo ≠ step) := by
  have ne : ∀ F : Config → Config, F (spike 5) 1 ≠ 1 / 2 → F ≠ step := by
    intro F h e; apply h; rw [e, step_eq]; decide +kernel
  refine ⟨⟨?_, by unfold RetainsNothing; decide +kernel, ne _ (by decide +kernel)⟩,
          ⟨?_, by unfold RetainsNothing; decide +kernel, ne _ (by decide +kernel)⟩,
          ⟨?_, ?_, ne _ (by decide +kernel)⟩, ⟨?_, ?_, by unfold RetainsNothing; decide +kernel, ne _ (by decide +kernel)⟩⟩
  · intro u _; funext i; simp only [rule, reflect, show -(i - 1) = -i + 1 by omega, show -(i + 1) = -i - 1 by omega]; grind
  · intro u _ h; funext i; simp only [rule, h i, h (i - 1)]; grind
  · intro u _ h; funext i; simp only [rule, h i, h (i - 1), h (i + 1)]; grind
  · intro u _; funext i; simp only [rule, reflect, show -(i - 1) = -i + 1 by omega, show -(i + 1) = -i - 1 by omega]; grind
  · intro u _ h; funext i; simp only [radiusTwo, h i, h (i - 2), h (i + 2)]; grind
  · intro u _; funext i; simp only [radiusTwo, reflect, show -(i - 2) = -i + 2 by omega, show -(i + 2) = -i - 2 by omega]; grind

/-! ## C-1 and U-6: the alternating configuration -/

/-- `+1` on even sites, `-1` on odd sites. -/
def alt : Config := fun i => if i % 2 = 0 then 1 else -1

theorem alt_periodic (m : Nat) : Periodic (2 * m) alt := by
  intro i; simp only [alt]; rw [show (i + ((2 * m : Nat) : Int)) % 2 = i % 2 by omega]

theorem alt_pred (i : Int) : alt (i - 1) = -alt i := by
  simp only [alt]; split <;> split <;> first | grind | omega

theorem alt_succ (i : Int) : alt (i + 1) = -alt i := by
  simp only [alt]; split <;> split <;> first | grind | omega

/-- On the alternating configuration `T_r` multiplies by `1 - 4r`. -/
theorem T_alt (r : Rat) (i : Int) : T r alt i = (1 - 4 * r) * alt i := by
  simp only [T, lap, alt_pred, alt_succ]; grind

/-- **U-6.** Exact sign reversal of the alternating configuration is equivalent to `r = 1/2`. -/
theorem reversal_iff_half (r : Rat) : (∀ i, T r alt i = -alt i) ↔ r = 1 / 2 := by
  constructor
  · intro h; have := h 0; rw [T_alt] at this; simp only [alt] at this; grind
  · intro h i; rw [T_alt, h]; grind

/-- A mean plus an alternating part of any amplitude: after `k` stages only the sign has changed. -/
theorem stages_alt (m a : Rat) : ∀ k i, stages k (fun i => m + a * alt i) i = m + (if k % 2 = 0 then a else -a) * alt i
  | 0, i => by simp [stages]
  | k + 1, i => by
      rw [stages, step_eq, stages_alt m a k, stages_alt m a k, alt_pred, alt_succ]
      split <;> split <;> first | grind | omega

/-- **C-1.** Period two, with no decay, on every even ring. -/
theorem alternating_persists (m a : Rat) (k : Nat) :
    stages (k + 2) (fun i => m + a * alt i) = stages k (fun i => m + a * alt i) := by
  funext i; rw [stages_alt, stages_alt, show (k + 2) % 2 = k % 2 by omega]

/-- The proposal's example: `(2,0,2,0,2,0) → (0,2,0,2,0,2) → (2,0,2,0,2,0)`. -/
theorem six_site_example :
    (List.range 6).map (fun i : Nat => stages 1 (fun i => 1 + 1 * alt i) (i : Int)) = [0, 2, 0, 2, 0, 2] ∧
    (List.range 6).map (fun i : Nat => stages 2 (fun i => 1 + 1 * alt i) (i : Int)) = [2, 0, 2, 0, 2, 0] := by
  constructor <;> decide +kernel

end RL

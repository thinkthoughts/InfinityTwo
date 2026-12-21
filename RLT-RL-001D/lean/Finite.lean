import Witness
/-! RLT-RL-001D. The link between `RL.six_site_example` (accepted, 001A) and `W.six_enumerated` (001B), and the
composition law over an arbitrary counter. Neither accepted module is changed. -/
namespace F
open W

/-! ## Part 1 -/

def pos : Site → Int | .s0 => 0 | .s1 => 1 | .s2 => 2 | .s3 => 3 | .s4 => 4 | .s5 => 5
def val : Val → Rat | .zero => 0 | .one => 1 | .two => 2

/-- `U` has period 6 and carries the value `u i` at the position of every site `i`. -/
def Encodes (U : RL.Config) (u : Site → Val) : Prop := RL.Periodic 6 U ∧ ∀ i, U (pos i) = val (u i)

/-- S-1 -/
theorem pos_injective : ∀ i j, pos i = pos j → i = j := by
  intro i j h; cases i <;> cases j <;> first | rfl | exact absurd h (by decide)
theorem pos_range (n : Int) : (∃ i, pos i = n) ↔ 0 ≤ n ∧ n < 6 := by
  constructor
  · rintro ⟨i, rfl⟩; cases i <;> decide
  · rintro ⟨h0, h1⟩
    have : n = 0 ∨ n = 1 ∨ n = 2 ∨ n = 3 ∨ n = 4 ∨ n = 5 := by omega
    rcases this with rfl | rfl | rfl | rfl | rfl | rfl
    · exact ⟨.s0, rfl⟩
    · exact ⟨.s1, rfl⟩
    · exact ⟨.s2, rfl⟩
    · exact ⟨.s3, rfl⟩
    · exact ⟨.s4, rfl⟩
    · exact ⟨.s5, rfl⟩
theorem val_injective : ∀ a b, val a = val b → a = b := by
  intro a b h; cases a <;> cases b <;> first | rfl | exact absurd h (by decide +kernel)

/-- S-2. The table is the arithmetic mean, in all 27 cases. -/
theorem mean_exact (a b c : Val) : Mean a b c ↔ (val a + val b) / 2 = val c := by
  constructor
  · intro h; cases h <;> decide +kernel
  · intro h; cases a <;> cases b <;> cases c <;> first | constructor | exact absurd h (by decide +kernel)

/-- S-3 -/
theorem left_mod (i : Site) : pos (left i) = (pos i - 1) % 6 := by cases i <;> decide
theorem right_mod (i : Site) : pos (right i) = (pos i + 1) % 6 := by cases i <;> decide

theorem read_left {U : RL.Config} (h : RL.Periodic 6 U) (i : Site) : U (pos i - 1) = U (pos (left i)) := by
  cases i <;> first | rfl | exact (h (-1)).symm
theorem read_right {U : RL.Config} (h : RL.Periodic 6 U) (i : Site) : U (pos i + 1) = U (pos (right i)) := by
  cases i <;> first | rfl | exact h 0

/-- S-4. **Simulation.** On an encoded configuration, a table stage is exactly a stage of the accepted exchange. -/
theorem simulation {U : RL.Config} {u : Site → Val} (h : Encodes U u) (v : Site → Val) :
    Stage u v ↔ Encodes (RL.step U) v := by
  have key : ∀ i, RL.step U (pos i) = (val (u (left i)) + val (u (right i))) / 2 := by
    intro i; rw [RL.step_eq, read_left h.1, read_right h.1, h.2, h.2]
  constructor
  · intro s; exact ⟨RL.step_periodic h.1, fun i => by rw [key]; exact (mean_exact _ _ _).1 (s i)⟩
  · intro e i; exact (mean_exact _ _ _).2 (by rw [← key]; exact e.2 i)

/-- S-5. A period-6 configuration with values 0, 1, 2 has exactly one encoding. -/
theorem encoding_unique {U : RL.Config} {u v : Site → Val} (hu : Encodes U u) (hv : Encodes U v) : ∀ i, u i = v i :=
  fun i => val_injective _ _ ((hu.2 i).symm.trans (hv.2 i))
theorem encoding_exists {U : RL.Config} (h : RL.Periodic 6 U) (r : ∀ i, U (pos i) = 0 ∨ U (pos i) = 1 ∨ U (pos i) = 2) :
    ∃ u, Encodes U u := by
  have pick : ∀ i, ∃ a, U (pos i) = val a := fun i => by
    rcases r i with e | e | e
    · exact ⟨.zero, e⟩
    · exact ⟨.one, e⟩
    · exact ⟨.two, e⟩
  obtain ⟨a0, h0⟩ := pick .s0; obtain ⟨a1, h1⟩ := pick .s1; obtain ⟨a2, h2⟩ := pick .s2
  obtain ⟨a3, h3⟩ := pick .s3; obtain ⟨a4, h4⟩ := pick .s4; obtain ⟨a5, h5⟩ := pick .s5
  refine ⟨fun | .s0 => a0 | .s1 => a1 | .s2 => a2 | .s3 => a3 | .s4 => a4 | .s5 => a5, h, fun i => ?_⟩
  cases i <;> assumption

/-- S-6. The finite system is partial: next to 0 and 1 the mean is 1/2, which the table lacks. -/
theorem table_partial : ∃ u : Site → Val, ∀ v, ¬ Stage u v :=
  ⟨fun | .s1 => .one | _ => .zero, fun v h => by
    have : Mean .zero .one (v .s2) ∨ Mean .one .zero (v .s2) := Or.inr (h .s2)
    rcases this with h | h <;> cases h⟩

/-- The accepted initial configuration, `(2,0,2,0,2,0)` continued with period 6. -/
def start : RL.Config := fun i => 1 + 1 * RL.alt i
theorem start_encodes : Encodes start even :=
  ⟨fun i => by show 1 + 1 * RL.alt (i + ((2 * 3 : Nat) : Int)) = 1 + 1 * RL.alt i; rw [RL.alt_periodic 3 i],
   fun i => by cases i <;> decide +kernel⟩

/-- Reading an encoded configuration at 0 … 5 gives its six values. -/
theorem read_six {U : RL.Config} {u : Site → Val} (h : Encodes U u) :
    (List.range 6).map (fun i : Nat => U (i : Int)) = [val (u .s0), val (u .s1), val (u .s2), val (u .s3), val (u .s4), val (u .s5)] := by
  rw [← h.2, ← h.2, ← h.2, ← h.2, ← h.2, ← h.2]; rfl

/-- The accepted statement, copied word for word from `RL.six_site_example`. -/
def Accepted : Prop :=
    (List.range 6).map (fun i : Nat => RL.stages 1 (fun i => 1 + 1 * RL.alt i) (i : Int)) = [0, 2, 0, 2, 0, 2] ∧
    (List.range 6).map (fun i : Nat => RL.stages 2 (fun i => 1 + 1 * RL.alt i) (i : Int)) = [2, 0, 2, 0, 2, 0]

theorem accepted_of_finite (h : Stage even odd ∧ Stage odd even) : Accepted := by
  have e1 := (simulation start_encodes _).1 h.1
  have e2 := (simulation e1 _).1 h.2
  exact ⟨read_six e1, read_six e2⟩

theorem finite_of_accepted (h : Accepted) : Stage even odd ∧ Stage odd even := by
  have get : ∀ (U : RL.Config) (a b c d e f : Rat), (List.range 6).map (fun i : Nat => U (i : Int)) = [a, b, c, d, e, f] →
      U 0 = a ∧ U 1 = b ∧ U 2 = c ∧ U 3 = d ∧ U 4 = e ∧ U 5 = f := by
    intro U a b c d e f h
    have h' : [U 0, U 1, U 2, U 3, U 4, U 5] = [a, b, c, d, e, f] := h
    injection h' with h0 h'; injection h' with h1 h'; injection h' with h2 h'; injection h' with h3 h'
    injection h' with h4 h'; injection h' with h5 _
    exact ⟨h0, h1, h2, h3, h4, h5⟩
  obtain ⟨a0, a1, a2, a3, a4, a5⟩ := get _ _ _ _ _ _ _ h.1
  obtain ⟨b0, b1, b2, b3, b4, b5⟩ := get _ _ _ _ _ _ _ h.2
  have e1 : Encodes (RL.step start) odd := ⟨RL.step_periodic start_encodes.1, fun i => by cases i <;> assumption⟩
  have e2 : Encodes (RL.step (RL.step start)) even := ⟨RL.step_periodic e1.1, fun i => by cases i <;> assumption⟩
  exact ⟨(simulation start_encodes _).2 e1, (simulation e1 _).2 e2⟩

/-- S-7. The accepted statement, obtained from the finite one. -/
theorem six_site_from_finite :
    (List.range 6).map (fun i : Nat => RL.stages 1 (fun i => 1 + 1 * RL.alt i) (i : Int)) = [0, 2, 0, 2, 0, 2] ∧
    (List.range 6).map (fun i : Nat => RL.stages 2 (fun i => 1 + 1 * RL.alt i) (i : Int)) = [2, 0, 2, 0, 2, 0] :=
  accepted_of_finite six_enumerated
/-- S-8. The finite statement, obtained from the accepted one. -/
theorem finite_from_six_site : Stage even odd ∧ Stage odd even := finite_of_accepted RL.six_site_example

/-- F-4. The period is needed: values at the six positions alone leave the neighbour of site 0 open. -/
theorem period_needed : ∃ (U : RL.Config) (u v : Site → Val), (∀ i, U (pos i) = val (u i)) ∧ Stage u v ∧
    ¬ ∀ i, RL.step U (pos i) = val (v i) :=
  ⟨fun i => if i = -1 then 2 else 0, fun _ => .zero, fun _ => .zero, fun i => by cases i <;> decide +kernel,
   fun _ => .z, fun h => absurd (h .s0) (by decide +kernel)⟩

/-! ## Part 2: the composition law -/

/-- T-2. Composition of stages over any counter that has a zero, a successor, the two addition equations and induction. -/
theorem iter_law {N α : Type} (z : N) (s : N → N) (add : N → N → N) (add_z : ∀ m, add z m = m)
    (add_s : ∀ k m, add (s k) m = s (add k m)) (ind : ∀ P : N → Prop, P z → (∀ k, P k → P (s k)) → ∀ k, P k)
    (f : α → α) (g : N → α → α) (g_z : ∀ x, g z x = x) (g_s : ∀ k x, g (s k) x = f (g k x)) (m : N) (x : α) :
    ∀ k, g (add k m) x = g k (g m x) :=
  ind _ ((congrArg (fun n => g n x) (add_z m)).trans (g_z _).symm)
    (fun k ih => ((congrArg (fun n => g n x) (add_s k m)).trans (g_s _ _)).trans ((congrArg f ih).trans (g_s _ _).symm))

/-- T-3. A counter with two elements, for the configuration that alternates with period two. -/
inductive Parity | even | odd
def flip : Parity → Parity | .even => .odd | .odd => .even
def padd : Parity → Parity → Parity | .even, m => m | .odd, m => flip m
def conf : Parity → Site → Val | .even => W.even | .odd => W.odd
theorem conf_stage : ∀ p, Stage (conf p) (conf (flip p)) | .even => six_enumerated.1 | .odd => six_enumerated.2
theorem parity_law (m x : Parity) : ∀ k, padd (padd k m) x = padd k (padd m x) :=
  iter_law .even flip padd (fun _ => rfl) (fun k m => by cases k <;> cases m <;> rfl)
    (fun P h0 hs k => by cases k; exact h0; exact hs _ h0) flip padd (fun _ => rfl)
    (fun k x => by cases k <;> cases x <;> rfl) m x

/-- T-4. The `Nat` law of 001B is one instance. -/
theorem iter_add_instance {α : Type} (f : α → α) (g : Nat → α → α) (h0 : ∀ x, g 0 x = x)
    (hs : ∀ k x, g (k + 1) x = f (g k x)) (m : Nat) (x : α) : ∀ k, g (k + m) x = g k (g m x) :=
  iter_law 0 Nat.succ Nat.add Nat.zero_add Nat.succ_add (fun _ h0 hs k => Nat.rec h0 hs k) f g h0 hs m x

def run {N : Type} (z : N) (s : N → N) : Nat → N | 0 => z | n + 1 => s (run z s n)

/-- T-5. If the map is injective and never returns to `x₀`, all stages of the counter are distinct. -/
theorem counter_forced {N α : Type} (z : N) (s : N → N) (f : α → α) (g : N → α → α) (g_z : ∀ x, g z x = x)
    (g_s : ∀ k x, g (s k) x = f (g k x)) (inj : ∀ x y, f x = f y → x = y) (x₀ : α) (miss : ∀ y, f y ≠ x₀) :
    ∀ a b, run z s a = run z s b → a = b := by
  have t : ∀ n, g (run z s (n + 1)) x₀ = f (g (run z s n) x₀) := fun n => g_s _ _
  have t0 : g (run z s 0) x₀ = x₀ := g_z _
  have main : ∀ a b, g (run z s a) x₀ = g (run z s b) x₀ → a = b := by
    intro a; induction a with
    | zero => intro b h; cases b with
      | zero => rfl
      | succ b => exact absurd ((t b).symm.trans (h.symm.trans t0)) (miss _)
    | succ a ih => intro b h; cases b with
      | zero => exact absurd ((t a).symm.trans (h.trans t0)) (miss _)
      | succ b => exact congrArg Nat.succ (ih b (inj _ _ ((t a).symm.trans (h.trans (t b)))))
  exact fun a b h => main a b (congrArg (fun n => g n x₀) h)

/-- The hypotheses of T-5 are met, by the successor on `Nat`. -/
theorem counter_forced_nonvacuous : ∃ (f : Nat → Nat) (x₀ : Nat), (∀ x y, f x = f y → x = y) ∧ ∀ y, f y ≠ x₀ :=
  ⟨Nat.succ, 0, fun _ _ h => Nat.succ.inj h, fun _ h => Nat.noConfusion h⟩
end F

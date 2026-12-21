import RLCore
import Fractions
/-! RLT-RL-001D2, the correspondence. Everything here lives in the larger theory: `Int`, `Rat` and `RL.step`. -/
namespace QC
open Q

def pos : Site → Int | .s0 => 0 | .s1 => 1 | .s2 => 2 | .s3 => 3 | .s4 => 4 | .s5 => 5
def nat : Num → Nat | .n0 => 0 | .n1 => 1 | .n2 => 2 | .n3 => 3 | .n4 => 4 | .n5 => 5 | .n6 => 6 | .n7 => 7 | .n8 => 8
def natD : Den → Nat | .d1 => 1 | .d2 => 2 | .d4 => 4 | .d8 => 8

/-! ## A. The rules, apart from any trajectory -/

/-- R-1 -/
theorem plus_exact (a b c : Num) : Plus a b c ↔ nat a + nat b = nat c := by
  constructor
  · intro h; cases h <;> rfl
  · intro h; cases a <;> cases b <;> cases c <;> first | exact absurd h (by decide) | constructor
/-- R-2 -/
theorem twice_exact (d e : Den) : Twice d e ↔ natD e = 2 * natD d := by
  constructor
  · intro h; cases h <;> rfl
  · intro h; cases d <;> cases e <;> first | exact absurd h (by decide) | constructor
/-- R-3 -/
theorem left_exact (i : Site) : pos (left i) = (pos i - 1) % 6 := by cases i <;> decide
theorem right_exact (i : Site) : pos (right i) = (pos i + 1) % 6 := by cases i <;> decide

/-- C-6. Limits of the tables. -/
theorem sum_limit : ∀ c, ¬ Plus .n8 .n1 c := fun c h => by
  have := (plus_exact _ _ _).1 h; cases c <;> exact absurd this (by decide)
theorem denominator_limit : ∀ e, ¬ Twice .d8 e := fun e h => by
  have := (twice_exact _ _).1 h; cases e <;> exact absurd this (by decide)

/-! ## C. The correspondence -/

/-- The fraction `a / d`. -/
def frac (a : Num) (d : Den) : Rat := (nat a : Rat) / (natD d : Rat)
/-- `U` has period 6 and equals `u i / d` at the position of every site. -/
def Encodes (U : RL.Config) (u : Row) (d : Den) : Prop := RL.Periodic 6 U ∧ ∀ i, U (pos i) = frac (u i) d

theorem den_pos (d : Den) : (natD d : Rat) ≠ 0 := by cases d <;> decide +kernel
theorem cast_plus (a b c : Num) : Plus a b c ↔ (nat a : Rat) + nat b = nat c := by
  rw [plus_exact]; constructor
  · intro h; rw [← h]; exact (Rat.natCast_add _ _).symm
  · intro h; rw [← Rat.natCast_add] at h; exact_mod_cast h
theorem cast_twice {d e : Den} (h : Twice d e) : (natD e : Rat) = 2 * natD d := by cases h <;> decide +kernel

/-- Averaging two fractions over `d` is adding numerators over the doubled denominator. -/
theorem mean_exact {d e : Den} (h : Twice d e) (a b c : Num) : Plus a b c ↔ (frac a d + frac b d) / 2 = frac c e := by
  have hd := den_pos d; have he := cast_twice h
  rw [cast_plus]; unfold frac; rw [he]; constructor <;> intro k <;> grind
/-- C-2, at one site. -/
theorem half_exact {d e : Den} (h : Twice d e) (a b : Num) : Plus b b a ↔ frac a e = frac b d := by
  have hd := den_pos d; have he := cast_twice h
  rw [cast_plus]; unfold frac; rw [he]; constructor <;> intro k <;> grind

theorem read_left {U : RL.Config} (h : RL.Periodic 6 U) (i : Site) : U (pos i - 1) = U (pos (left i)) := by
  cases i <;> first | rfl | exact (h (-1)).symm
theorem read_right {U : RL.Config} (h : RL.Periodic 6 U) (i : Site) : U (pos i + 1) = U (pos (right i)) := by
  cases i <;> first | rfl | exact h 0

/-- C-1. **Simulation.** A finite exchange, with the denominator doubled, is exactly one stage of the accepted rule. -/
theorem exchange_exact {U : RL.Config} {u : Row} {d e : Den} (h : Encodes U u d) (t : Twice d e) (v : Row) :
    Exchange u v ↔ Encodes (RL.step U) v e := by
  have key : ∀ i, RL.step U (pos i) = (frac (u (left i)) d + frac (u (right i)) d) / 2 := by
    intro i; rw [RL.step_eq, read_left h.1, read_right h.1, h.2, h.2]
  constructor
  · intro s; exact ⟨RL.step_periodic h.1, fun i => by rw [key]; exact (mean_exact t _ _ _).1 (s i)⟩
  · intro s i; exact (mean_exact t _ _ _).2 (by rw [← key]; exact s.2 i)
/-- C-2. Reducing keeps the encoded configuration, and only reducing does. -/
theorem reduces_exact {U : RL.Config} {u : Row} {d e : Den} (h : Encodes U u e) (t : Twice d e) (v : Row) :
    Reduces u v ↔ Encodes U v d := by
  constructor
  · intro s; exact ⟨h.1, fun i => (h.2 i).trans ((half_exact t _ _).1 (s i))⟩
  · intro s i; exact (half_exact t _ _).2 ((h.2 i).symm.trans (s.2 i))

/-- `c` at every site congruent to 0 modulo 6, and 0 elsewhere. -/
def single (c : Rat) : RL.Config := fun i => c * RL.spike 6 i
theorem single_periodic (c : Rat) : RL.Periodic 6 (single c) := fun i => congrArg (c * ·) (RL.spike_periodic 6 i)
theorem eight_encodes : Encodes (single 8) e0 .d1 := ⟨single_periodic 8, fun i => by cases i <;> decide +kernel⟩
theorem one_encodes : Encodes (single 1) o0 .d1 := ⟨single_periodic 1, fun i => by cases i <;> decide +kernel⟩

/-- The six sites, read from an integer-indexed configuration. -/
def ring (U : RL.Config) : List Rat := (List.range 6).map (fun i : Nat => U (i : Int))

/-- Three stages of the accepted rule from (8,0,0,0,0,0). -/
def RationalEight : Prop :=
  ring (RL.stages 1 (single 8)) = [0, 4, 0, 0, 0, 4] ∧ ring (RL.stages 2 (single 8)) = [4, 0, 2, 0, 2, 0] ∧ ring (RL.stages 3 (single 8)) = [0, 3, 0, 2, 0, 3]
/-- Three stages of the accepted rule from (1,0,0,0,0,0). -/
def RationalOne : Prop :=
  ring (RL.stages 1 (single 1)) = [0, 1/2, 0, 0, 0, 1/2] ∧ ring (RL.stages 2 (single 1)) = [1/2, 0, 1/4, 0, 1/4, 0] ∧ ring (RL.stages 3 (single 1)) = [0, 3/8, 0, 1/4, 0, 3/8]

theorem ring_iff {U : RL.Config} (h : RL.Periodic 6 U) (u : Row) (d : Den) :
    Encodes U u d ↔ ring U = [frac (u .s0) d, frac (u .s1) d, frac (u .s2) d, frac (u .s3) d, frac (u .s4) d, frac (u .s5) d] := by
  constructor
  · intro e; rw [← e.2, ← e.2, ← e.2, ← e.2, ← e.2, ← e.2]; rfl
  · intro e
    have e' : [U 0, U 1, U 2, U 3, U 4, U 5] = _ := e
    injection e' with h0 e'; injection e' with h1 e'; injection e' with h2 e'; injection e' with h3 e'
    injection e' with h4 e'; injection e' with h5 _
    exact ⟨h, fun i => by cases i <;> assumption⟩

/-- C-3 -/
theorem rational_of_finite_eight (p : PathEight) : RationalEight := by
  obtain ⟨t, ⟨x1, y1⟩, ⟨x2, y2⟩, ⟨x3, y3⟩⟩ := p
  have a1 := (reduces_exact ((exchange_exact eight_encodes t _).1 x1) t _).1 y1
  have a2 := (reduces_exact ((exchange_exact a1 t _).1 x2) t _).1 y2
  have a3 := (reduces_exact ((exchange_exact a2 t _).1 x3) t _).1 y3
  exact ⟨((ring_iff a1.1 _ _).1 a1).trans (by decide +kernel), ((ring_iff a2.1 _ _).1 a2).trans (by decide +kernel), ((ring_iff a3.1 _ _).1 a3).trans (by decide +kernel)⟩
theorem rational_of_finite_one (p : PathOne) : RationalOne := by
  obtain ⟨⟨h1, x1⟩, ⟨h2, x2⟩, ⟨h3, x3⟩⟩ := p
  have a1 := (exchange_exact one_encodes h1 _).1 x1
  have a2 := (exchange_exact a1 h2 _).1 x2
  have a3 := (exchange_exact a2 h3 _).1 x3
  exact ⟨((ring_iff a1.1 _ _).1 a1).trans (by decide +kernel), ((ring_iff a2.1 _ _).1 a2).trans (by decide +kernel), ((ring_iff a3.1 _ _).1 a3).trans (by decide +kernel)⟩

/-- C-4 -/
theorem finite_of_rational_eight (h : RationalEight) : PathEight := by
  have p : ∀ k, RL.Periodic 6 (RL.stages k (single 8)) := RL.stages_periodic (single_periodic 8)
  have a1 : Encodes (RL.step (single 8)) e1 .d1 := (ring_iff (p 1) _ _).2 (h.1.trans (by decide +kernel))
  have b1 : Encodes (RL.step (single 8)) r1 .d2 := (ring_iff (p 1) _ _).2 (h.1.trans (by decide +kernel))
  have a2 : Encodes (RL.step (RL.step (single 8))) e2 .d1 := (ring_iff (p 2) _ _).2 (h.2.1.trans (by decide +kernel))
  have b2 : Encodes (RL.step (RL.step (single 8))) r2 .d2 := (ring_iff (p 2) _ _).2 (h.2.1.trans (by decide +kernel))
  have a3 : Encodes (RL.step (RL.step (RL.step (single 8)))) e3 .d1 := (ring_iff (p 3) _ _).2 (h.2.2.trans (by decide +kernel))
  have b3 : Encodes (RL.step (RL.step (RL.step (single 8)))) r3 .d2 := (ring_iff (p 3) _ _).2 (h.2.2.trans (by decide +kernel))
  exact ⟨.t1, ⟨(exchange_exact eight_encodes .t1 _).2 b1, (reduces_exact b1 .t1 _).2 a1⟩,
    ⟨(exchange_exact a1 .t1 _).2 b2, (reduces_exact b2 .t1 _).2 a2⟩, ⟨(exchange_exact a2 .t1 _).2 b3, (reduces_exact b3 .t1 _).2 a3⟩⟩
theorem finite_of_rational_one (h : RationalOne) : PathOne := by
  have p : ∀ k, RL.Periodic 6 (RL.stages k (single 1)) := RL.stages_periodic (single_periodic 1)
  have a1 : Encodes (RL.step (single 1)) o1 .d2 := (ring_iff (p 1) _ _).2 (h.1.trans (by decide +kernel))
  have a2 : Encodes (RL.step (RL.step (single 1))) o2 .d4 := (ring_iff (p 2) _ _).2 (h.2.1.trans (by decide +kernel))
  have a3 : Encodes (RL.step (RL.step (RL.step (single 1)))) o3 .d8 := (ring_iff (p 3) _ _).2 (h.2.2.trans (by decide +kernel))
  exact ⟨⟨.t1, (exchange_exact one_encodes .t1 _).2 a1⟩, ⟨.t2, (exchange_exact a1 .t2 _).2 a2⟩, ⟨.t4, (exchange_exact a2 .t4 _).2 a3⟩⟩

theorem rational_eight : RationalEight := rational_of_finite_eight finite_eight
theorem rational_one : RationalOne := rational_of_finite_one finite_one

/-! ## Rounding: why the second start is needed (N-7) -/

/-- The accepted average, rounded down. -/
def floorStep (u : RL.Config) : RL.Config := fun i => (((u (i - 1) + u (i + 1)) / 2).floor : Rat)
/-- On the first start, rounding goes unnoticed through all three stages. -/
theorem rounding_hidden : ring (floorStep (single 8)) = ring (RL.stages 1 (single 8)) ∧ ring (floorStep (floorStep (single 8))) = ring (RL.stages 2 (single 8)) ∧
    ring (floorStep (floorStep (floorStep (single 8)))) = ring (RL.stages 3 (single 8)) := by
  refine ⟨?_, ?_, ?_⟩ <;> decide +kernel
/-- On the second start it shows at once. -/
theorem rounding_seen : ring (floorStep (single 1)) ≠ ring (RL.stages 1 (single 1)) := by decide +kernel
end QC

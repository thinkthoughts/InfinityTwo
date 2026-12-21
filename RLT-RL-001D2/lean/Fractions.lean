/-! RLT-RL-001D2, the finite system. Core Lean only; the correspondence with `RL.step` is in `Correspondence.lean`.
A configuration is six numerators over one shared denominator. No division and no rounding occurs anywhere. -/
namespace Q

inductive Site | s0 | s1 | s2 | s3 | s4 | s5
inductive Num | n0 | n1 | n2 | n3 | n4 | n5 | n6 | n7 | n8
inductive Den | d1 | d2 | d4 | d8

def left : Site → Site | .s0 => .s5 | .s1 => .s0 | .s2 => .s1 | .s3 => .s2 | .s4 => .s3 | .s5 => .s4
def right : Site → Site | .s0 => .s1 | .s1 => .s2 | .s2 => .s3 | .s3 => .s4 | .s4 => .s5 | .s5 => .s0

/-- Numerators add: every sum up to 8. -/
inductive Plus : Num → Num → Num → Prop
  | p00 : Plus .n0 .n0 .n0 | p01 : Plus .n0 .n1 .n1 | p02 : Plus .n0 .n2 .n2 | p03 : Plus .n0 .n3 .n3 | p04 : Plus .n0 .n4 .n4 | p05 : Plus .n0 .n5 .n5 | p06 : Plus .n0 .n6 .n6 | p07 : Plus .n0 .n7 .n7 | p08 : Plus .n0 .n8 .n8
  | p10 : Plus .n1 .n0 .n1 | p11 : Plus .n1 .n1 .n2 | p12 : Plus .n1 .n2 .n3 | p13 : Plus .n1 .n3 .n4 | p14 : Plus .n1 .n4 .n5 | p15 : Plus .n1 .n5 .n6 | p16 : Plus .n1 .n6 .n7 | p17 : Plus .n1 .n7 .n8
  | p20 : Plus .n2 .n0 .n2 | p21 : Plus .n2 .n1 .n3 | p22 : Plus .n2 .n2 .n4 | p23 : Plus .n2 .n3 .n5 | p24 : Plus .n2 .n4 .n6 | p25 : Plus .n2 .n5 .n7 | p26 : Plus .n2 .n6 .n8
  | p30 : Plus .n3 .n0 .n3 | p31 : Plus .n3 .n1 .n4 | p32 : Plus .n3 .n2 .n5 | p33 : Plus .n3 .n3 .n6 | p34 : Plus .n3 .n4 .n7 | p35 : Plus .n3 .n5 .n8
  | p40 : Plus .n4 .n0 .n4 | p41 : Plus .n4 .n1 .n5 | p42 : Plus .n4 .n2 .n6 | p43 : Plus .n4 .n3 .n7 | p44 : Plus .n4 .n4 .n8
  | p50 : Plus .n5 .n0 .n5 | p51 : Plus .n5 .n1 .n6 | p52 : Plus .n5 .n2 .n7 | p53 : Plus .n5 .n3 .n8
  | p60 : Plus .n6 .n0 .n6 | p61 : Plus .n6 .n1 .n7 | p62 : Plus .n6 .n2 .n8
  | p70 : Plus .n7 .n0 .n7 | p71 : Plus .n7 .n1 .n8
  | p80 : Plus .n8 .n0 .n8

/-- The denominator doubles. -/
inductive Twice : Den → Den → Prop
  | t1 : Twice .d1 .d2 | t2 : Twice .d2 .d4 | t4 : Twice .d4 .d8

abbrev Row := Site → Num
def six (a b c d e f : Num) : Row | .s0 => a | .s1 => b | .s2 => c | .s3 => d | .s4 => e | .s5 => f

/-- New numerators are the sums of the two neighbours. With the denominator doubled, this is the average. -/
def Exchange (u v : Row) : Prop := ∀ i, Plus (u (left i)) (u (right i)) (v i)
/-- `v` has half of each numerator of `u`. With the denominator halved, the value is the same. -/
def Reduces (u v : Row) : Prop := ∀ i, Plus (v i) (v i) (u i)

/-! (8,0,0,0,0,0), over 1; each exchange gives a row over 2, reduced to a row over 1. -/
def e0 := six .n8 .n0 .n0 .n0 .n0 .n0
def r1 := six .n0 .n8 .n0 .n0 .n0 .n8
def e1 := six .n0 .n4 .n0 .n0 .n0 .n4
def r2 := six .n8 .n0 .n4 .n0 .n4 .n0
def e2 := six .n4 .n0 .n2 .n0 .n2 .n0
def r3 := six .n0 .n6 .n0 .n4 .n0 .n6
def e3 := six .n0 .n3 .n0 .n2 .n0 .n3

/-! (1,0,0,0,0,0), over 1, then over 2, 4 and 8. -/
def o0 := six .n1 .n0 .n0 .n0 .n0 .n0
def o1 := six .n0 .n1 .n0 .n0 .n0 .n1
def o2 := six .n2 .n0 .n1 .n0 .n1 .n0
def o3 := six .n0 .n3 .n0 .n2 .n0 .n3

def PathEight : Prop := Twice .d1 .d2 ∧ (Exchange e0 r1 ∧ Reduces r1 e1) ∧ (Exchange e1 r2 ∧ Reduces r2 e2) ∧ (Exchange e2 r3 ∧ Reduces r3 e3)
def PathOne : Prop := (Twice .d1 .d2 ∧ Exchange o0 o1) ∧ (Twice .d2 .d4 ∧ Exchange o1 o2) ∧ (Twice .d4 .d8 ∧ Exchange o2 o3)

/-- T-1 -/
theorem finite_eight : PathEight := by
  refine ⟨.t1, ⟨?_, ?_⟩, ⟨?_, ?_⟩, ⟨?_, ?_⟩⟩ <;> intro i <;> cases i <;> constructor
theorem finite_one : PathOne := by
  refine ⟨⟨.t1, ?_⟩, ⟨.t2, ?_⟩, ⟨.t4, ?_⟩⟩ <;> intro i <;> cases i <;> constructor
end Q

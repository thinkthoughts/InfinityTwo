import Witness
/-! RLT-RL-001C controls. Instruments only. H-1, H-2, H-8 to H-11 reuse the 001B witnesses. -/
namespace C
/-- H-3 -/
def Hidden : Prop := ∃ t : W.Tally, t = t
theorem hidden : Hidden := ⟨.none, rfl⟩
/-- H-4 -/
def ForAllTypes : Prop := ∀ (α : Type) (x : α), x = x
theorem hidden_universe : ForAllTypes := fun _ _ => rfl
/-- H-4b, added during implementation: a type stored as a field of an inductive type. -/
inductive Packed | mk (α : Type) (x : α)
theorem packed (p : Packed) : p = p := rfl
/-- H-5: a numerical domain with no recursive type; 0 and 1 already differ. -/
def Church : Type 1 := ∀ α : Type, (α → α) → α → α
def czero : Church := fun _ _ x => x
def cone : Church := fun _ f x => f x
theorem church_distinct : czero ≠ cone := fun h =>
  absurd (congrFun (congrFun (congrFun h Bool) not) true) (by decide)
/-- H-6 -/
inductive Rose | node (l : List Rose)
theorem rose (r : Rose) : r = r := rfl
mutual
inductive A | stop | toB (b : B)
inductive B | toA (a : A)
end
theorem mutual_pair (a : A) : a = a := rfl
/-- H-7: recursive, and empty. -/
inductive Loop | next (l : Loop)
theorem loop_empty (l : Loop) : False := by induction l; assumption
/-- H-14 -/
theorem admitted : ∀ b : Bool, (b && false) = false := by sorry
end C

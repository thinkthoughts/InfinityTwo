import RLCore
/-! RLT-RL-001B audit witnesses. They extend none of the accepted modules. -/
namespace W

/-- E-5: an injective self-map that misses a value. Only an infinite type has one. -/
theorem infinite_type_exists : ∃ (α : Type) (f : α → α) (z : α), (∀ x y, f x = f y → x = y) ∧ ∀ x, f x ≠ z :=
  ⟨Nat, Nat.succ, Nat.zero, fun _ _ h => Nat.noConfusion h id, fun _ h => Nat.noConfusion h⟩

/-- E-6: no small type `A` indexes all small types. No recursive inductive type is used. -/
theorem no_small_index (A : Type) (F : A → Type) : ¬ ∀ B : Type, ∃ a, F a = B := by
  intro h
  obtain ⟨a, e⟩ := h ((Σ a, F a) → Prop)
  -- `F a` sits inside `Σ a, F a`; were it that type's whole power type, Cantor's diagonal would apply
  have key : ∀ (S T : Type) (inc : T → S) (_ : ∀ x y, inc x = inc y → x = y), T = (S → Prop) → False := by
    intro S T inc inj e; subst e
    let D : S → Prop := fun p => ∃ X : S → Prop, inc X = p ∧ ¬ X p
    have n : ¬ D (inc D) := fun ⟨X, hX, hn⟩ => hn (by rw [inj X D hX]; exact ⟨X, hX, hn⟩)
    exact n ⟨D, rfl, n⟩
  exact key _ (F a) (fun x => ⟨a, x⟩) (fun x y h => by cases h; rfl) e

/-- E-7: composition across stages. This proof cites no axiom itself. Prediction missed: `#print axioms` still lists
three, because core's `Rat.add` and `Rat.mul`, which the statement mentions, contain proofs that use them. -/
theorem stages_add_plain (u : RL.Config) (m : Nat) : ∀ k, RL.stages (k + m) u = RL.stages k (RL.stages m u)
  | 0 => congrArg (fun n => RL.stages n u) (Nat.zero_add m)
  | k + 1 => (congrArg (fun n => RL.stages n u) (Nat.succ_add k m)).trans (congrArg RL.step (stages_add_plain u m k))

/-- Added after E-7 missed: the same law for any iterated map on any type has no axiom at all. -/
theorem iter_add {α : Type} (f : α → α) (g : Nat → α → α) (h0 : ∀ x, g 0 x = x) (hs : ∀ k x, g (k + 1) x = f (g k x))
    (m : Nat) (x : α) : ∀ k, g (k + m) x = g k (g m x)
  | 0 => (congrArg (fun n => g n x) (Nat.zero_add m)).trans (h0 _).symm
  | k + 1 => ((congrArg (fun n => g n x) (Nat.succ_add k m)).trans (hs _ _)).trans
      ((congrArg f (iter_add f g h0 hs m x k)).trans (hs _ _).symm)

/-! E-8 / K-1: the six-site example over enumerated types. -/
inductive Site | s0 | s1 | s2 | s3 | s4 | s5
inductive Val | zero | one | two
def left : Site → Site | .s0 => .s5 | .s1 => .s0 | .s2 => .s1 | .s3 => .s2 | .s4 => .s3 | .s5 => .s4
def right : Site → Site | .s0 => .s1 | .s1 => .s2 | .s2 => .s3 | .s3 => .s4 | .s4 => .s5 | .s5 => .s0
/-- `Mean a b c`: c is the mean of a and b, as a finite table. -/
inductive Mean : Val → Val → Val → Prop
  | z : Mean .zero .zero .zero
  | o : Mean .one .one .one
  | t : Mean .two .two .two
  | zt : Mean .zero .two .one
  | tz : Mean .two .zero .one
def Stage (u v : Site → Val) : Prop := ∀ i, Mean (u (left i)) (u (right i)) (v i)
def even : Site → Val | .s0 => .two | .s1 => .zero | .s2 => .two | .s3 => .zero | .s4 => .two | .s5 => .zero
def odd : Site → Val | .s0 => .zero | .s1 => .two | .s2 => .zero | .s3 => .two | .s4 => .zero | .s5 => .two
theorem six_enumerated : Stage even odd ∧ Stage odd even :=
  ⟨fun i => by cases i <;> constructor, fun i => by cases i <;> constructor⟩

/-- K-2: a finite statement with a detour through `Nat` in its proof. -/
theorem detour : ∀ b : Bool, (b && false) = false :=
  fun b => (fun (_ : (2 : Nat) + 2 = 4) => by cases b <;> rfl) rfl

/-- K-3: the natural numbers under another name. -/
inductive Tally | none | more (t : Tally)
theorem tally_refl (t : Tally) : t = t := rfl

/-- K-4: infinity by explicit axiom. -/
axiom Stock : Type
axiom next : Stock → Stock
axiom first : Stock
axiom next_inj : ∀ x y, next x = next y → x = y
axiom next_ne : ∀ x, next x ≠ first
theorem stock_infinite : ∃ (f : Stock → Stock) (z : Stock), (∀ x y, f x = f y → x = y) ∧ ∀ x, f x ≠ z :=
  ⟨next, first, next_inj, next_ne⟩

/-- E-9: Q1 and Q2 give such a map on every model. -/
theorem q1_q2_force (D : Type) (S : D → D) (z : D) (q1 : ∀ x y, S x = S y → x = y) (q2 : ∀ x, z ≠ S x) :
    ∃ (f : D → D) (z : D), (∀ x y, f x = f y → x = y) ∧ ∀ x, f x ≠ z :=
  ⟨S, z, q1, fun x h => q2 x h.symm⟩
end W

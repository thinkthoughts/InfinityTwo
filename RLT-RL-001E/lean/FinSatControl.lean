import FinSat
/-! RLT-RL-001E control: saturating arithmetic does not satisfy plain injectivity, so this must be rejected. -/
open FinSat
theorem control_inj (ρ : ℕ → (Sat 1).D) : inj.sat (Sat 1) ρ := by
  intro x y h
  apply Fin.ext
  have := congrArg Fin.val h
  simp only [Fm.sat, Tm.ev, scons_zero, scons_succ] at this ⊢
  omega

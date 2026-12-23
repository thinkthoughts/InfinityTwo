import Mathlib
/-! RLT-RL-001E, Amendment 002 §1. FIN-SAT(t): a deep embedding of first-order arithmetic, its Tarski semantics,
a natural-deduction calculus, soundness, and the obligations ET-1′, ET-2′, ET-2a, ET-2c, ET-3a, ET-3b, EC-5, EC-6. -/
namespace FinSat

/-! ## Syntax -/

inductive Tm where
  | var : ℕ → Tm
  | zero : Tm
  | succ : Tm → Tm
  | add : Tm → Tm → Tm
  | mul : Tm → Tm → Tm
  deriving DecidableEq

inductive Fm where
  | eq : Tm → Tm → Fm
  | fal : Fm
  | imp : Fm → Fm → Fm
  | and : Fm → Fm → Fm
  | or : Fm → Fm → Fm
  | all : Fm → Fm
  | ex : Fm → Fm
  deriving DecidableEq

def Fm.neg (φ : Fm) : Fm := .imp φ .fal

/-- `scons d ρ` extends an environment by a new variable 0. -/
def scons {α : Type*} (d : α) (ρ : ℕ → α) : ℕ → α
  | 0 => d
  | n + 1 => ρ n

@[simp] theorem scons_zero {α : Type*} (d : α) (ρ : ℕ → α) : scons d ρ 0 = d := rfl
@[simp] theorem scons_succ {α : Type*} (d : α) (ρ : ℕ → α) (n : ℕ) : scons d ρ (n + 1) = ρ n := rfl

/-! ## Renaming and substitution -/

def Tm.ren (r : ℕ → ℕ) : Tm → Tm
  | var i => var (r i)
  | zero => zero
  | succ t => succ (t.ren r)
  | add t u => add (t.ren r) (u.ren r)
  | mul t u => mul (t.ren r) (u.ren r)

def upr (r : ℕ → ℕ) : ℕ → ℕ := scons 0 (fun i => r i + 1)

def Fm.ren : (ℕ → ℕ) → Fm → Fm
  | r, eq t u => eq (t.ren r) (u.ren r)
  | _, fal => fal
  | r, imp φ ψ => imp (φ.ren r) (ψ.ren r)
  | r, and φ ψ => and (φ.ren r) (ψ.ren r)
  | r, or φ ψ => or (φ.ren r) (ψ.ren r)
  | r, all φ => all (φ.ren (upr r))
  | r, ex φ => ex (φ.ren (upr r))

def Tm.subst (σ : ℕ → Tm) : Tm → Tm
  | var i => σ i
  | zero => zero
  | succ t => succ (t.subst σ)
  | add t u => add (t.subst σ) (u.subst σ)
  | mul t u => mul (t.subst σ) (u.subst σ)

def ups (σ : ℕ → Tm) : ℕ → Tm := scons (.var 0) (fun i => (σ i).ren Nat.succ)

def Fm.subst : (ℕ → Tm) → Fm → Fm
  | σ, eq t u => eq (t.subst σ) (u.subst σ)
  | _, fal => fal
  | σ, imp φ ψ => imp (φ.subst σ) (ψ.subst σ)
  | σ, and φ ψ => and (φ.subst σ) (ψ.subst σ)
  | σ, or φ ψ => or (φ.subst σ) (ψ.subst σ)
  | σ, all φ => all (φ.subst (ups σ))
  | σ, ex φ => ex (φ.subst (ups σ))

/-- Instantiate variable 0 by `t`, lowering the others. -/
def inst (t : Tm) : ℕ → Tm := scons t Tm.var

def Fm.shift (φ : Fm) : Fm := φ.ren Nat.succ

/-! ## Semantics -/

structure Str where
  D : Type
  z : D
  s : D → D
  a : D → D → D
  m : D → D → D

def Tm.ev (M : Str) (ρ : ℕ → M.D) : Tm → M.D
  | var i => ρ i
  | zero => M.z
  | succ t => M.s (t.ev M ρ)
  | add t u => M.a (t.ev M ρ) (u.ev M ρ)
  | mul t u => M.m (t.ev M ρ) (u.ev M ρ)

def Fm.sat (M : Str) : (ℕ → M.D) → Fm → Prop
  | ρ, eq t u => t.ev M ρ = u.ev M ρ
  | _, fal => False
  | ρ, imp φ ψ => φ.sat M ρ → ψ.sat M ρ
  | ρ, and φ ψ => φ.sat M ρ ∧ ψ.sat M ρ
  | ρ, or φ ψ => φ.sat M ρ ∨ ψ.sat M ρ
  | ρ, all φ => ∀ d, φ.sat M (scons d ρ)
  | ρ, ex φ => ∃ d, φ.sat M (scons d ρ)

theorem Tm.ev_ren (M : Str) (r : ℕ → ℕ) (ρ : ℕ → M.D) (t : Tm) : (t.ren r).ev M ρ = t.ev M (ρ ∘ r) := by
  induction t <;> simp_all [Tm.ren, Tm.ev]

theorem scons_comp_upr {α : Type*} (d : α) (ρ : ℕ → α) (r : ℕ → ℕ) : scons d ρ ∘ upr r = scons d (ρ ∘ r) := by
  funext i; cases i <;> rfl

theorem Fm.sat_ren (M : Str) (φ : Fm) : ∀ (r : ℕ → ℕ) (ρ : ℕ → M.D), (φ.ren r).sat M ρ ↔ φ.sat M (ρ ∘ r) := by
  induction φ with
  | eq t u => intro r ρ; simp [Fm.ren, Fm.sat, Tm.ev_ren]
  | fal => intro r ρ; simp [Fm.ren, Fm.sat]
  | imp φ ψ h1 h2 => intro r ρ; simp [Fm.ren, Fm.sat, h1, h2]
  | and φ ψ h1 h2 => intro r ρ; simp [Fm.ren, Fm.sat, h1, h2]
  | or φ ψ h1 h2 => intro r ρ; simp [Fm.ren, Fm.sat, h1, h2]
  | all φ h => intro r ρ; simp only [Fm.ren, Fm.sat, h, scons_comp_upr]
  | ex φ h => intro r ρ; simp only [Fm.ren, Fm.sat, h, scons_comp_upr]

theorem Tm.ev_subst (M : Str) (σ : ℕ → Tm) (ρ : ℕ → M.D) (t : Tm) :
    (t.subst σ).ev M ρ = t.ev M (fun i => (σ i).ev M ρ) := by
  induction t <;> simp_all [Tm.subst, Tm.ev]

theorem ev_ups (M : Str) (σ : ℕ → Tm) (d : M.D) (ρ : ℕ → M.D) :
    (fun i => (ups σ i).ev M (scons d ρ)) = scons d (fun i => (σ i).ev M ρ) := by
  funext i; cases i with
  | zero => rfl
  | succ n => simp [ups, Tm.ev_ren]; rfl

theorem Fm.sat_subst (M : Str) (φ : Fm) : ∀ (σ : ℕ → Tm) (ρ : ℕ → M.D),
    (φ.subst σ).sat M ρ ↔ φ.sat M (fun i => (σ i).ev M ρ) := by
  induction φ with
  | eq t u => intro σ ρ; simp [Fm.subst, Fm.sat, Tm.ev_subst]
  | fal => intro σ ρ; simp [Fm.subst, Fm.sat]
  | imp φ ψ h1 h2 => intro σ ρ; simp [Fm.subst, Fm.sat, h1, h2]
  | and φ ψ h1 h2 => intro σ ρ; simp [Fm.subst, Fm.sat, h1, h2]
  | or φ ψ h1 h2 => intro σ ρ; simp [Fm.subst, Fm.sat, h1, h2]
  | all φ h => intro σ ρ; simp only [Fm.subst, Fm.sat, h, ev_ups]
  | ex φ h => intro σ ρ; simp only [Fm.subst, Fm.sat, h, ev_ups]

theorem ev_inst (M : Str) (t : Tm) (ρ : ℕ → M.D) : (fun i => (inst t i).ev M ρ) = scons (t.ev M ρ) ρ := by
  funext i; cases i <;> rfl

theorem sat_inst (M : Str) (φ : Fm) (t : Tm) (ρ : ℕ → M.D) :
    (φ.subst (inst t)).sat M ρ ↔ φ.sat M (scons (t.ev M ρ) ρ) := by
  rw [Fm.sat_subst, ev_inst]

theorem sat_shift (M : Str) (φ : Fm) (d : M.D) (ρ : ℕ → M.D) : φ.shift.sat M (scons d ρ) ↔ φ.sat M ρ := by
  rw [Fm.shift, Fm.sat_ren]; rfl

/-! ## Natural deduction -/

inductive Pf : List Fm → Fm → Prop
  | hyp {Γ φ} : φ ∈ Γ → Pf Γ φ
  | impI {Γ φ ψ} : Pf (φ :: Γ) ψ → Pf Γ (.imp φ ψ)
  | impE {Γ φ ψ} : Pf Γ (.imp φ ψ) → Pf Γ φ → Pf Γ ψ
  | andI {Γ φ ψ} : Pf Γ φ → Pf Γ ψ → Pf Γ (.and φ ψ)
  | andE1 {Γ φ ψ} : Pf Γ (.and φ ψ) → Pf Γ φ
  | andE2 {Γ φ ψ} : Pf Γ (.and φ ψ) → Pf Γ ψ
  | orI1 {Γ φ ψ} : Pf Γ φ → Pf Γ (.or φ ψ)
  | orI2 {Γ φ ψ} : Pf Γ ψ → Pf Γ (.or φ ψ)
  | orE {Γ φ ψ χ} : Pf Γ (.or φ ψ) → Pf (φ :: Γ) χ → Pf (ψ :: Γ) χ → Pf Γ χ
  | falE {Γ φ} : Pf Γ .fal → Pf Γ φ
  | raa {Γ φ} : Pf (φ.neg :: Γ) .fal → Pf Γ φ
  | allI {Γ φ} : Pf (Γ.map Fm.shift) φ → Pf Γ (.all φ)
  | allE {Γ φ} (t : Tm) : Pf Γ (.all φ) → Pf Γ (φ.subst (inst t))
  | exI {Γ φ} (t : Tm) : Pf Γ (φ.subst (inst t)) → Pf Γ (.ex φ)
  | exE {Γ φ χ} : Pf Γ (.ex φ) → Pf (φ :: Γ.map Fm.shift) χ.shift → Pf Γ χ
  | refl {Γ} (t : Tm) : Pf Γ (.eq t t)
  | leib {Γ s u} (φ : Fm) : Pf Γ (.eq s u) → Pf Γ (φ.subst (inst s)) → Pf Γ (φ.subst (inst u))

/-- **SND.** Soundness: every derivable formula holds wherever its hypotheses hold. -/
theorem soundness {Γ : List Fm} {φ : Fm} (h : Pf Γ φ) :
    ∀ (M : Str) (ρ : ℕ → M.D), (∀ ψ ∈ Γ, ψ.sat M ρ) → φ.sat M ρ := by
  induction h with
  | hyp hm => exact fun M ρ hΓ => hΓ _ hm
  | impI _ ih => exact fun M ρ hΓ hφ => ih M ρ (by simp only [List.mem_cons]; rintro ψ (rfl | hψ) <;> simp_all)
  | impE _ _ ih1 ih2 => exact fun M ρ hΓ => ih1 M ρ hΓ (ih2 M ρ hΓ)
  | andI _ _ ih1 ih2 => exact fun M ρ hΓ => ⟨ih1 M ρ hΓ, ih2 M ρ hΓ⟩
  | andE1 _ ih => exact fun M ρ hΓ => (ih M ρ hΓ).1
  | andE2 _ ih => exact fun M ρ hΓ => (ih M ρ hΓ).2
  | orI1 _ ih => exact fun M ρ hΓ => Or.inl (ih M ρ hΓ)
  | orI2 _ ih => exact fun M ρ hΓ => Or.inr (ih M ρ hΓ)
  | orE _ _ _ ih ih1 ih2 =>
    intro M ρ hΓ
    rcases ih M ρ hΓ with h | h
    · exact ih1 M ρ (by simp only [List.mem_cons]; rintro ψ (rfl | hψ) <;> simp_all)
    · exact ih2 M ρ (by simp only [List.mem_cons]; rintro ψ (rfl | hψ) <;> simp_all)
  | falE _ ih => exact fun M ρ hΓ => (ih M ρ hΓ).elim
  | raa _ ih =>
    intro M ρ hΓ
    by_contra hn
    exact ih M ρ (by simp only [List.mem_cons]; rintro ψ (rfl | hψ) <;> simp_all [Fm.neg, Fm.sat])
  | allI _ ih =>
    intro M ρ hΓ d
    exact ih M (scons d ρ) (by
      intro ψ hψ; obtain ⟨χ, hχ, rfl⟩ := List.mem_map.1 hψ; exact (sat_shift M χ d ρ).2 (hΓ χ hχ))
  | allE t _ ih => exact fun M ρ hΓ => (sat_inst M _ t ρ).2 (ih M ρ hΓ _)
  | exI t _ ih => exact fun M ρ hΓ => ⟨_, (sat_inst M _ t ρ).1 (ih M ρ hΓ)⟩
  | exE _ _ ih1 ih2 =>
    intro M ρ hΓ
    obtain ⟨d, hd⟩ := ih1 M ρ hΓ
    refine (sat_shift M _ d ρ).1 (ih2 M (scons d ρ) ?_)
    simp only [List.mem_cons]; rintro ψ (rfl | hψ)
    · exact hd
    · obtain ⟨χ, hχ, rfl⟩ := List.mem_map.1 hψ; exact (sat_shift M χ d ρ).2 (hΓ χ hχ)
  | refl t => exact fun _ _ _ => rfl
  | leib φ _ _ ih1 ih2 =>
    intro M ρ hΓ
    have e := ih1 M ρ hΓ; have h2 := ih2 M ρ hΓ
    rw [sat_inst] at h2 ⊢; simp only [Fm.sat] at e; rw [← e]; exact h2

/-! ## Closedness, composition of substitutions -/

def Tm.cl (n : ℕ) : Tm → Prop
  | var i => i < n
  | zero => True
  | succ t => t.cl n
  | add t u => t.cl n ∧ u.cl n
  | mul t u => t.cl n ∧ u.cl n

def Fm.cl : ℕ → Fm → Prop
  | n, eq t u => t.cl n ∧ u.cl n
  | _, fal => True
  | n, imp φ ψ => φ.cl n ∧ ψ.cl n
  | n, and φ ψ => φ.cl n ∧ ψ.cl n
  | n, or φ ψ => φ.cl n ∧ ψ.cl n
  | n, all φ => φ.cl (n + 1)
  | n, ex φ => φ.cl (n + 1)

theorem Tm.subst_congr (t : Tm) (n : ℕ) (h : t.cl n) (σ τ : ℕ → Tm) (e : ∀ i < n, σ i = τ i) :
    t.subst σ = t.subst τ := by
  induction t <;> simp_all [Tm.cl, Tm.subst]

theorem ups_congr (n : ℕ) (σ τ : ℕ → Tm) (e : ∀ i < n, σ i = τ i) : ∀ i < n + 1, ups σ i = ups τ i := by
  intro i hi; cases i with
  | zero => rfl
  | succ k => simp only [ups, scons_succ]; rw [e k (by omega)]

theorem Fm.subst_congr (φ : Fm) : ∀ (n : ℕ) (σ τ : ℕ → Tm), φ.cl n → (∀ i < n, σ i = τ i) → φ.subst σ = φ.subst τ := by
  induction φ with
  | eq t u => intro n σ τ h e; simp only [Fm.subst, Fm.cl] at *; rw [t.subst_congr n h.1 σ τ e, u.subst_congr n h.2 σ τ e]
  | fal => intro _ _ _ _ _; rfl
  | imp φ ψ h1 h2 => intro n σ τ h e; simp only [Fm.subst, Fm.cl] at *; rw [h1 n σ τ h.1 e, h2 n σ τ h.2 e]
  | and φ ψ h1 h2 => intro n σ τ h e; simp only [Fm.subst, Fm.cl] at *; rw [h1 n σ τ h.1 e, h2 n σ τ h.2 e]
  | or φ ψ h1 h2 => intro n σ τ h e; simp only [Fm.subst, Fm.cl] at *; rw [h1 n σ τ h.1 e, h2 n σ τ h.2 e]
  | all φ ih => intro n σ τ h e; simp only [Fm.subst, Fm.cl] at *; rw [ih (n + 1) _ _ h (ups_congr n σ τ e)]
  | ex φ ih => intro n σ τ h e; simp only [Fm.subst, Fm.cl] at *; rw [ih (n + 1) _ _ h (ups_congr n σ τ e)]

theorem Tm.subst_var (t : Tm) : t.subst Tm.var = t := by induction t <;> simp_all [Tm.subst]

theorem ups_var : ups Tm.var = Tm.var := by funext i; cases i <;> rfl

theorem Fm.subst_var (φ : Fm) : φ.subst Tm.var = φ := by
  induction φ <;> simp_all [Fm.subst, Tm.subst_var, ups_var]

theorem Fm.subst_closed (φ : Fm) (h : φ.cl 0) (σ : ℕ → Tm) : φ.subst σ = φ := by
  rw [φ.subst_congr 0 σ Tm.var h (by simp), Fm.subst_var]

theorem Tm.ren_eq_subst (r : ℕ → ℕ) (t : Tm) : t.ren r = t.subst (fun i => .var (r i)) := by
  induction t <;> simp_all [Tm.ren, Tm.subst]

theorem ups_ren (r : ℕ → ℕ) : ups (fun i => Tm.var (r i)) = fun i => Tm.var (upr r i) := by
  funext i; cases i <;> rfl

theorem Fm.ren_eq_subst (φ : Fm) : ∀ r : ℕ → ℕ, φ.ren r = φ.subst (fun i => .var (r i)) := by
  induction φ with
  | eq t u => intro r; simp [Fm.ren, Fm.subst, Tm.ren_eq_subst]
  | fal => intro r; rfl
  | imp φ ψ h1 h2 => intro r; simp [Fm.ren, Fm.subst, h1, h2]
  | and φ ψ h1 h2 => intro r; simp [Fm.ren, Fm.subst, h1, h2]
  | or φ ψ h1 h2 => intro r; simp [Fm.ren, Fm.subst, h1, h2]
  | all φ h => intro r; simp only [Fm.ren, Fm.subst, h, ups_ren]
  | ex φ h => intro r; simp only [Fm.ren, Fm.subst, h, ups_ren]

theorem Tm.subst_subst (σ τ : ℕ → Tm) (t : Tm) : (t.subst σ).subst τ = t.subst (fun i => (σ i).subst τ) := by
  induction t <;> simp_all [Tm.subst]

theorem ups_comp (σ τ : ℕ → Tm) : (fun i => (ups σ i).subst (ups τ)) = ups (fun i => (σ i).subst τ) := by
  funext i; cases i with
  | zero => rfl
  | succ k =>
    simp only [ups, scons_succ, Tm.ren_eq_subst, Tm.subst_subst]
    congr 1

theorem Fm.subst_subst (φ : Fm) : ∀ σ τ : ℕ → Tm, (φ.subst σ).subst τ = φ.subst (fun i => (σ i).subst τ) := by
  induction φ with
  | eq t u => intro σ τ; simp [Fm.subst, Tm.subst_subst]
  | fal => intro σ τ; rfl
  | imp φ ψ h1 h2 => intro σ τ; simp [Fm.subst, h1, h2]
  | and φ ψ h1 h2 => intro σ τ; simp [Fm.subst, h1, h2]
  | or φ ψ h1 h2 => intro σ τ; simp [Fm.subst, h1, h2]
  | all φ h => intro σ τ; simp only [Fm.subst, h, ups_comp]
  | ex φ h => intro σ τ; simp only [Fm.subst, h, ups_comp]

/-- Shifting and then instantiating variable 0 gives back the term. -/
theorem Tm.shift_inst (t x : Tm) : (t.ren Nat.succ).subst (inst x) = t := by
  rw [Tm.ren_eq_subst, Tm.subst_subst]; exact t.subst_var

@[simp] theorem Tm.shift_scons (t x : Tm) : (t.ren Nat.succ).subst (scons x Tm.var) = t := Tm.shift_inst t x

theorem Fm.shift_inst (φ : Fm) (x : Tm) : φ.shift.subst (inst x) = φ := by
  rw [Fm.shift, Fm.ren_eq_subst, Fm.subst_subst]; exact φ.subst_var

theorem Fm.shift_closed (φ : Fm) (h : φ.cl 0) : φ.shift = φ := by
  rw [Fm.shift, Fm.ren_eq_subst, φ.subst_closed h]

/-! ## Derived rules -/

theorem Pf.weak {Γ : List Fm} {φ : Fm} (h : Pf Γ φ) : ∀ {Δ : List Fm}, Γ ⊆ Δ → Pf Δ φ := by
  induction h with
  | hyp hm => exact fun hs => .hyp (hs hm)
  | impI _ ih => exact fun hs => .impI (ih (List.cons_subset_cons _ hs))
  | impE _ _ ih1 ih2 => exact fun hs => .impE (ih1 hs) (ih2 hs)
  | andI _ _ ih1 ih2 => exact fun hs => .andI (ih1 hs) (ih2 hs)
  | andE1 _ ih => exact fun hs => .andE1 (ih hs)
  | andE2 _ ih => exact fun hs => .andE2 (ih hs)
  | orI1 _ ih => exact fun hs => .orI1 (ih hs)
  | orI2 _ ih => exact fun hs => .orI2 (ih hs)
  | orE _ _ _ ih ih1 ih2 => exact fun hs => .orE (ih hs) (ih1 (List.cons_subset_cons _ hs)) (ih2 (List.cons_subset_cons _ hs))
  | falE _ ih => exact fun hs => .falE (ih hs)
  | raa _ ih => exact fun hs => .raa (ih (List.cons_subset_cons _ hs))
  | allI _ ih => exact fun hs => .allI (ih (List.map_subset _ hs))
  | allE t _ ih => exact fun hs => .allE t (ih hs)
  | exI t _ ih => exact fun hs => .exI t (ih hs)
  | exE _ _ ih1 ih2 => exact fun hs => .exE (ih1 hs) (ih2 (List.cons_subset_cons _ (List.map_subset _ hs)))
  | refl t => exact fun _ => .refl t
  | leib φ _ _ ih1 ih2 => exact fun hs => .leib φ (ih1 hs) (ih2 hs)

theorem Pf.wk1 {Γ : List Fm} {φ : Fm} (ψ : Fm) (h : Pf Γ φ) : Pf (ψ :: Γ) φ := h.weak (List.subset_cons_self _ _)

theorem Pf.leib' {Γ : List Fm} {s u : Tm} (φ : Fm) {A B : Fm} (hA : A = φ.subst (inst s)) (hB : B = φ.subst (inst u))
    (h : Pf Γ (.eq s u)) (ha : Pf Γ A) : Pf Γ B := by
  subst hA hB; exact .leib φ h ha

/-- Congruence for a term context `r` whose hole is variable 0. -/
theorem Pf.cong {Γ : List Fm} {s u : Tm} (r : Tm) (h : Pf Γ (.eq s u)) :
    Pf Γ (.eq (r.subst (inst s)) (r.subst (inst u))) :=
  Pf.leib' (A := .eq (r.subst (inst s)) (r.subst (inst s))) (.eq ((r.subst (inst s)).ren Nat.succ) r)
    (by simp [Fm.subst, Tm.shift_inst]) (by simp [Fm.subst, Tm.shift_inst]) h (.refl _)

theorem Pf.symm {Γ : List Fm} {s u : Tm} (h : Pf Γ (.eq s u)) : Pf Γ (.eq u s) :=
  Pf.leib' (.eq (.var 0) (s.ren Nat.succ)) (by simp [Fm.subst, Tm.subst, inst])
    (by simp [Fm.subst, Tm.subst, inst]) h (.refl s)

theorem Pf.trans {Γ : List Fm} {s u w : Tm} (h1 : Pf Γ (.eq s u)) (h2 : Pf Γ (.eq u w)) : Pf Γ (.eq s w) :=
  Pf.leib' (.eq (s.ren Nat.succ) (.var 0)) (by simp [Fm.subst, Tm.subst, inst])
    (by simp [Fm.subst, Tm.subst, inst]) h2 h1

theorem Pf.congSucc {Γ : List Fm} {s u : Tm} (h : Pf Γ (.eq s u)) : Pf Γ (.eq (.succ s) (.succ u)) :=
  Pf.cong (.succ (.var 0)) h

theorem Pf.congAdd {Γ : List Fm} {s u s' u' : Tm} (h : Pf Γ (.eq s u)) (h' : Pf Γ (.eq s' u')) :
    Pf Γ (.eq (.add s s') (.add u u')) := by
  have a : Pf Γ (.eq (.add s s') (.add u s')) := by
    simpa [Tm.subst, inst, Tm.shift_inst] using Pf.cong (.add (.var 0) (s'.ren Nat.succ)) h
  have b : Pf Γ (.eq (.add u s') (.add u u')) := by
    simpa [Tm.subst, inst, Tm.shift_inst] using Pf.cong (.add (u.ren Nat.succ) (.var 0)) h'
  exact a.trans b

theorem Pf.congMul {Γ : List Fm} {s u s' u' : Tm} (h : Pf Γ (.eq s u)) (h' : Pf Γ (.eq s' u')) :
    Pf Γ (.eq (.mul s s') (.mul u u')) := by
  have a : Pf Γ (.eq (.mul s s') (.mul u s')) := by
    simpa [Tm.subst, inst, Tm.shift_inst] using Pf.cong (.mul (.var 0) (s'.ren Nat.succ)) h
  have b : Pf Γ (.eq (.mul u s') (.mul u u')) := by
    simpa [Tm.subst, inst, Tm.shift_inst] using Pf.cong (.mul (u.ren Nat.succ) (.var 0)) h'
  exact a.trans b

def bigOr : List Fm → Fm
  | [] => .fal
  | φ :: l => .or φ (bigOr l)

theorem Pf.bigOr_elim {Γ : List Fm} {χ : Fm} : ∀ (l : List Fm), Pf Γ (bigOr l) → (∀ φ ∈ l, Pf (φ :: Γ) χ) → Pf Γ χ
  | [], h, _ => .falE h
  | φ :: l, h, hc => .orE h (hc φ (List.mem_cons_self ..))
      (Pf.bigOr_elim l (.hyp (List.mem_cons_self ..)) (fun ψ hψ => (hc ψ (List.mem_cons_of_mem _ hψ)).weak
        (List.cons_subset_cons _ (List.subset_cons_self _ _))))

theorem Pf.bigOr_intro {Γ : List Fm} : ∀ (l : List Fm) (φ : Fm), φ ∈ l → Pf Γ φ → Pf Γ (bigOr l)
  | [], _, h, _ => by simp at h
  | ψ :: l, φ, h, hp => by
    rcases List.mem_cons.1 h with rfl | h
    · exact .orI1 hp
    · exact .orI2 (Pf.bigOr_intro l φ h hp)

theorem sat_bigOr (M : Str) (ρ : ℕ → M.D) : ∀ l : List Fm, (bigOr l).sat M ρ ↔ ∃ φ ∈ l, φ.sat M ρ
  | [] => by simp [bigOr, Fm.sat]
  | φ :: l => by simp [bigOr, Fm.sat, sat_bigOr M ρ l]

theorem bigOr_subst (σ : ℕ → Tm) : ∀ l : List Fm, (bigOr l).subst σ = bigOr (l.map (Fm.subst σ))
  | [] => rfl
  | φ :: l => by simp [bigOr, Fm.subst, bigOr_subst σ l]

theorem bigOr_ren (r : ℕ → ℕ) : ∀ l : List Fm, (bigOr l).ren r = bigOr (l.map (Fm.ren r))
  | [] => rfl
  | φ :: l => by simp [bigOr, Fm.ren, bigOr_ren r l]

/-! ## Numerals and FIN-SAT(t) -/

def num : ℕ → Tm
  | 0 => .zero
  | n + 1 => .succ (num n)

@[simp] theorem num_subst (σ : ℕ → Tm) (k : ℕ) : (num k).subst σ = num k := by
  induction k <;> simp_all [num, Tm.subst]

@[simp] theorem num_ren (r : ℕ → ℕ) (k : ℕ) : (num k).ren r = num k := by
  induction k <;> simp_all [num, Tm.ren]

theorem num_cl (n k : ℕ) : (num k).cl n := by induction k <;> simp_all [num, Tm.cl]

/-- N: the numerals 0 … t are distinct. -/
def nAx (t : ℕ) : List Fm :=
  (List.range (t + 1)).flatMap fun j => (List.range j).map fun i => (Fm.eq (num i) (num j)).neg

/-- F1: every element is one of the numerals 0 … t. -/
def f1Body (t : ℕ) : Fm := bigOr ((List.range (t + 1)).map fun k => .eq (.var 0) (num k))
def f1 (t : ℕ) : Fm := .all (f1Body t)
/-- F2: saturation at t. -/
def f2 (t : ℕ) : Fm := .eq (.succ (num t)) (num t)
/-- F3′: S is injective except into the top. -/
def f3 (t : ℕ) : Fm :=
  .all (.all (.imp (.eq (.succ (.var 1)) (.succ (.var 0))) (.or (.eq (.var 1) (.var 0)) (.eq (.succ (.var 1)) (num t)))))
def q2 : Fm := .all (Fm.eq .zero (.succ (.var 0))).neg
def addZ : Fm := .all (.eq (.add (.var 0) .zero) (.var 0))
def addS : Fm := .all (.all (.eq (.add (.var 1) (.succ (.var 0))) (.succ (.add (.var 1) (.var 0)))))
def mulZ : Fm := .all (.eq (.mul (.var 0) .zero) .zero)
def mulS : Fm := .all (.all (.eq (.mul (.var 1) (.succ (.var 0))) (.add (.mul (.var 1) (.var 0)) (.var 1))))
/-- The plain injectivity of S: the registered F3, which Amendment 001 found inconsistent. -/
def inj : Fm := .all (.all (.imp (.eq (.succ (.var 1)) (.succ (.var 0))) (.eq (.var 1) (.var 0))))

/-- N, F1, F2 and the recursion equations. -/
def core (t : ℕ) : List Fm := nAx t ++ [f1 t, f2 t, addZ, addS, mulZ, mulS]
/-- FIN-SAT(t) of Amendment 001 §2. -/
def full (t : ℕ) : List Fm := core t ++ [f3 t, q2]
/-- FIN-SAT(t) without F1 (EC-5). -/
def noF1 (t : ℕ) : List Fm := nAx t ++ [f2 t, addZ, addS, mulZ, mulS, f3 t, q2]

theorem mem_nAx (t : ℕ) (φ : Fm) : φ ∈ nAx t ↔ ∃ i j, i < j ∧ j ≤ t ∧ φ = (Fm.eq (num i) (num j)).neg := by
  simp only [nAx, List.mem_flatMap, List.mem_range, List.mem_map]
  constructor
  · rintro ⟨j, hj, i, hi, rfl⟩; exact ⟨i, j, hi, by omega, rfl⟩
  · rintro ⟨i, j, hi, hj, rfl⟩; exact ⟨j, by omega, i, hi, rfl⟩

theorem nAx_shift (t : ℕ) : ∀ φ ∈ nAx t, φ.shift = φ := by
  intro φ h; obtain ⟨i, j, -, -, rfl⟩ := (mem_nAx t φ).1 h; simp [Fm.shift, Fm.neg, Fm.ren]

theorem f1_shift (t : ℕ) : (f1 t).shift = f1 t := by
  simp only [f1, f1Body, Fm.shift, Fm.ren, bigOr_ren, List.map_map]
  congr 2; apply List.map_congr_left; intro k _; simp [Fm.ren, Tm.ren, upr]

theorem core_shift (t : ℕ) : (core t).map Fm.shift = core t := by
  suffices hs : ∀ φ ∈ core t, φ.shift = φ by
    calc (core t).map Fm.shift = (core t).map id := List.map_congr_left hs
      _ = core t := List.map_id _
  intro φ h
  simp only [core, List.mem_append, List.mem_cons, List.not_mem_nil, or_false] at h
  rcases h with h | rfl | rfl | rfl | rfl | rfl | rfl
  · exact nAx_shift t φ h
  · exact f1_shift t
  all_goals simp [Fm.shift, Fm.ren, Tm.ren, upr, f2, addZ, addS, mulZ, mulS]

theorem core_shift_mem (t : ℕ) : ∀ φ ∈ core t, φ.shift = φ := by
  intro φ h
  have := core_shift t
  have hm : φ.shift ∈ (core t).map Fm.shift := List.mem_map_of_mem h
  -- membership alone does not give the equation; recompute it elementwise
  simp only [core, List.mem_append, List.mem_cons, List.not_mem_nil, or_false] at h
  rcases h with h | rfl | rfl | rfl | rfl | rfl | rfl
  · exact nAx_shift t φ h
  · exact f1_shift t
  all_goals simp [Fm.shift, Fm.ren, Tm.ren, upr, f2, addZ, addS, mulZ, mulS]

/-! ## Saturating arithmetic on {0 … t} -/

def satS (t : ℕ) (x : Fin (t + 1)) : Fin (t + 1) := ⟨min (x.val + 1) t, by omega⟩
def satA (t : ℕ) (x y : Fin (t + 1)) : Fin (t + 1) := ⟨min (x.val + y.val) t, by omega⟩
def satM (t : ℕ) (x y : Fin (t + 1)) : Fin (t + 1) := ⟨min (x.val * y.val) t, by omega⟩

/-- The saturating structure Sat_t. -/
def Sat (t : ℕ) : Str := ⟨Fin (t + 1), 0, satS t, satA t, satM t⟩

theorem ev_num_sat (t k : ℕ) (ρ : ℕ → (Sat t).D) : ((num k).ev (Sat t) ρ).val = min k t := by
  induction k with
  | zero => show (0 : Fin (t + 1)).val = _; simp
  | succ k ih => show (satS t _).val = _; simp only [satS]; rw [ih]; omega

theorem msat (x y t : ℕ) (hy : y ≤ t) : min (x * min (y + 1) t) t = min (min (x * y) t + x) t := by
  rcases Nat.lt_or_ge y t with h | h
  · rw [min_eq_left (by omega : y + 1 ≤ t), Nat.mul_succ]; generalize x * y = p; omega
  · obtain rfl : y = t := by omega
    rw [min_eq_right (by omega : y ≤ y + 1)]
    rcases Nat.eq_zero_or_pos x with rfl | hx
    · simp
    · have : y ≤ x * y := Nat.le_mul_of_pos_left y hx
      generalize x * y = p at *; omega

theorem mem_core {t : ℕ} {φ : Fm} (h : φ ∈ [f1 t, f2 t, addZ, addS, mulZ, mulS]) : φ ∈ core t := by
  simp only [core, List.mem_append]; exact Or.inr h

/-- **ET-1′.** For t ≥ 1, saturating arithmetic on {0 … t} satisfies every axiom of FIN-SAT(t). -/
theorem et1 (t : ℕ) (ht : 1 ≤ t) (ρ : ℕ → (Sat t).D) : ∀ φ ∈ full t, φ.sat (Sat t) ρ := by
  intro φ h
  simp only [full, core, List.mem_append, List.mem_cons, List.not_mem_nil, or_false] at h
  rcases h with (h | rfl | rfl | rfl | rfl | rfl | rfl) | rfl | rfl
  · obtain ⟨i, j, hij, hj, rfl⟩ := (mem_nAx t φ).1 h
    simp only [Fm.neg, Fm.sat]; intro e
    have := congrArg Fin.val e; rw [ev_num_sat, ev_num_sat] at this; omega
  · intro d; rw [f1Body, sat_bigOr]
    refine ⟨.eq (.var 0) (num d.val), List.mem_map.2 ⟨d.val, List.mem_range.2 d.isLt, rfl⟩, ?_⟩
    simp only [Fm.sat, Tm.ev, scons_zero]; apply Fin.ext; rw [ev_num_sat]; have := d.isLt; omega
  · simp only [f2, Fm.sat]; apply Fin.ext; show (satS t _).val = _; simp only [satS]; rw [ev_num_sat]; omega
  · intro x; apply Fin.ext; show min (x.val + (0 : Fin (t + 1)).val) t = x.val; have := x.isLt; simp; omega
  · intro x y; apply Fin.ext; show min (x.val + min (y.val + 1) t) t = min (min (x.val + y.val) t + 1) t; omega
  · intro x; apply Fin.ext; show min (x.val * (0 : Fin (t + 1)).val) t = (0 : Fin (t + 1)).val; simp
  · intro x y; apply Fin.ext; show min (x.val * min (y.val + 1) t) t = min (min (x.val * y.val) t + x.val) t
    exact msat _ _ _ (by have := y.isLt; omega)
  · intro x y e
    have e' : min (x.val + 1) t = min (y.val + 1) t := congrArg Fin.val e
    simp only [Fm.sat, Tm.ev, scons_zero, scons_succ]
    by_cases hx : x.val + 1 < t
    · left; apply Fin.ext; show x.val = y.val; omega
    · right; apply Fin.ext; show min (x.val + 1) t = ((num t).ev (Sat t) _).val; rw [ev_num_sat]; omega
  · intro x e
    have e' : (0 : Fin (t + 1)).val = min (x.val + 1) t := congrArg Fin.val e
    simp at e'; omega

/-- **ET-2a.** FIN-SAT(0) has no model. -/
theorem et2a (M : Str) (ρ : ℕ → M.D) : ¬ ∀ φ ∈ full 0, φ.sat M ρ := by
  intro h
  have h2 := h (f2 0) (by simp [full, core])
  have hq := h q2 (by simp [full, core])
  simp only [f2, num, Fm.sat, Tm.ev] at h2
  simp only [q2, Fm.neg, Fm.sat, Tm.ev, scons_zero] at hq
  exact hq M.z h2.symm

/-! ## Every model is the saturating one -/

def nv (M : Str) (k : ℕ) : M.D := M.s^[k] M.z

theorem ev_num (M : Str) (ρ : ℕ → M.D) (k : ℕ) : (num k).ev M ρ = nv M k := by
  induction k with
  | zero => rfl
  | succ k ih => simp only [num, Tm.ev, ih, nv, Function.iterate_succ_apply']

structure Facts (t : ℕ) (M : Str) : Prop where
  N : ∀ i j, i < j → j ≤ t → nv M i ≠ nv M j
  F1 : ∀ d, ∃ k ≤ t, d = nv M k
  F2 : M.s (nv M t) = nv M t
  aZ : ∀ x, M.a x M.z = x
  aS : ∀ x y, M.a x (M.s y) = M.s (M.a x y)
  mZ : ∀ x, M.m x M.z = M.z
  mS : ∀ x y, M.m x (M.s y) = M.a (M.m x y) x

theorem facts {t : ℕ} {M : Str} {ρ : ℕ → M.D} (h : ∀ φ ∈ core t, φ.sat M ρ) : Facts t M where
  N i j hij hj := by
    have := h _ (by simp only [core, List.mem_append]; exact Or.inl ((mem_nAx t _).2 ⟨i, j, hij, hj, rfl⟩))
    simpa [Fm.neg, Fm.sat, ev_num] using this
  F1 d := by
    have := h (f1 t) (mem_core (by simp)) d
    rw [f1Body, sat_bigOr] at this
    obtain ⟨φ, hφ, hs⟩ := this
    obtain ⟨k, hk, rfl⟩ := List.mem_map.1 hφ
    exact ⟨k, Nat.lt_succ_iff.1 (List.mem_range.1 hk), by simpa [Fm.sat, Tm.ev, ev_num] using hs⟩
  F2 := by simpa [f2, Fm.sat, Tm.ev, ev_num] using h (f2 t) (mem_core (by simp))
  aZ x := by simpa [addZ, Fm.sat, Tm.ev] using h addZ (mem_core (by simp)) x
  aS x y := by simpa [addS, Fm.sat, Tm.ev] using h addS (mem_core (by simp)) x y
  mZ x := by simpa [mulZ, Fm.sat, Tm.ev] using h mulZ (mem_core (by simp)) x
  mS x y := by simpa [mulS, Fm.sat, Tm.ev] using h mulS (mem_core (by simp)) x y

theorem Facts.succ_nv {t : ℕ} {M : Str} (F : Facts t M) (k : ℕ) (hk : k ≤ t) : M.s (nv M k) = nv M (min (k + 1) t) := by
  rcases Nat.lt_or_ge k t with h | h
  · rw [min_eq_left (by omega)]; simp only [nv, Function.iterate_succ_apply']
  · obtain rfl : k = t := by omega
    rw [min_eq_right (by omega)]; exact F.F2

theorem Facts.add_nv {t : ℕ} {M : Str} (F : Facts t M) (i : ℕ) (hi : i ≤ t) :
    ∀ j ≤ t, M.a (nv M i) (nv M j) = nv M (min (i + j) t)
  | 0, _ => by rw [show min (i + 0) t = i by omega]; exact F.aZ _
  | j + 1, hj => by
    have e : nv M (j + 1) = M.s (nv M j) := by simp only [nv, Function.iterate_succ_apply']
    rw [e, F.aS, F.add_nv i hi j (by omega), F.succ_nv _ (by omega)]; congr 1; omega

theorem Facts.mul_nv {t : ℕ} {M : Str} (F : Facts t M) (i : ℕ) (hi : i ≤ t) :
    ∀ j ≤ t, M.m (nv M i) (nv M j) = nv M (min (i * j) t)
  | 0, _ => by rw [show min (i * 0) t = 0 by simp]; exact F.mZ _
  | j + 1, hj => by
    have e : nv M (j + 1) = M.s (nv M j) := by simp only [nv, Function.iterate_succ_apply']
    rw [e, F.mS, F.mul_nv i hi j (by omega), F.add_nv _ (by omega) _ hi]
    congr 1
    have := msat i j t (by omega); rw [min_eq_left (by omega : j + 1 ≤ t)] at this; omega

/-- **ET-2′.** Every model of N, F1, F2 and the recursion equations, hence every model of FIN-SAT(t), is isomorphic to
saturating arithmetic on {0 … t}. -/
theorem et2 (t : ℕ) (M : Str) (ρ : ℕ → M.D) (h : ∀ φ ∈ core t, φ.sat M ρ) :
    ∃ e : Fin (t + 1) ≃ M.D, e 0 = M.z ∧ (∀ x, e (satS t x) = M.s (e x)) ∧
      (∀ x y, e (satA t x y) = M.a (e x) (e y)) ∧ (∀ x y, e (satM t x y) = M.m (e x) (e y)) := by
  have F := facts h
  let f : Fin (t + 1) → M.D := fun x => nv M x.val
  have inj : Function.Injective f := by
    intro x y hxy
    by_contra hne
    have hv : x.val ≠ y.val := fun e => hne (Fin.ext e)
    rcases Nat.lt_or_gt_of_ne hv with hl | hl
    · exact F.N _ _ hl (by have := y.isLt; omega) hxy
    · exact F.N _ _ hl (by have := x.isLt; omega) hxy.symm
  have surj : Function.Surjective f := by
    intro d; obtain ⟨k, hk, rfl⟩ := F.F1 d; exact ⟨⟨k, by omega⟩, rfl⟩
  refine ⟨Equiv.ofBijective f ⟨inj, surj⟩, rfl, ?_, ?_, ?_⟩
  · intro x; show nv M (min (x.val + 1) t) = M.s (nv M x.val); rw [F.succ_nv _ (by have := x.isLt; omega)]
  · intro x y; show nv M (min (x.val + y.val) t) = M.a (nv M x.val) (nv M y.val)
    rw [F.add_nv _ (by have := x.isLt; omega) _ (by have := y.isLt; omega)]
  · intro x y; show nv M (min (x.val * y.val) t) = M.m (nv M x.val) (nv M y.val)
    rw [F.mul_nv _ (by have := x.isLt; omega) _ (by have := y.isLt; omega)]

/-- So every model has exactly t + 1 elements; in particular none is infinite. -/
theorem et2_card (t : ℕ) (M : Str) (ρ : ℕ → M.D) (h : ∀ φ ∈ core t, φ.sat M ρ) : Nat.card M.D = t + 1 := by
  obtain ⟨e, -⟩ := et2 t M ρ h; rw [← Nat.card_congr e]; simp

theorem et2_full (t : ℕ) (M : Str) (ρ : ℕ → M.D) (h : ∀ φ ∈ full t, φ.sat M ρ) : Nat.card M.D = t + 1 :=
  et2_card t M ρ (fun φ hφ => h φ (by simp only [full, List.mem_append]; exact Or.inl hφ))

/-- **EC-6.** With F3′ replaced by plain injectivity, FIN-SAT(t) has no model, for every t ≥ 1. -/
theorem ec6 (t : ℕ) (ht : 1 ≤ t) (M : Str) (ρ : ℕ → M.D) (h : ∀ φ ∈ core t, φ.sat M ρ) : ¬ inj.sat M ρ := by
  intro hi
  have F := facts h
  have e1 : M.s (nv M (t - 1)) = nv M t := by
    have : t = (t - 1) + 1 := by omega
    conv_rhs => rw [this]
    simp only [nv, Function.iterate_succ_apply']
  have := hi (nv M (t - 1)) (nv M t) (by simp only [Fm.sat, Tm.ev, scons_zero, scons_succ]; rw [e1, F.F2])
  simp only [Fm.sat, Tm.ev, scons_zero, scons_succ] at this
  exact F.N (t - 1) t (by omega) le_rfl this

/-! ## Finitary completeness: ET-3b -/

/-- Numerals for an environment of Sat_t. -/
def nu (t : ℕ) (σ : ℕ → (Sat t).D) : ℕ → Tm := fun i => num (σ i).val

theorem hypc {t : ℕ} {φ : Fm} (h : φ ∈ [f1 t, f2 t, addZ, addS, mulZ, mulS]) : Pf (core t) φ := .hyp (mem_core h)

theorem succ_num (t k : ℕ) (hk : k ≤ t) : Pf (core t) (.eq (.succ (num k)) (num (min (k + 1) t))) := by
  rcases Nat.lt_or_ge k t with h | h
  · rw [min_eq_left (by omega)]; exact .refl _
  · obtain rfl : k = t := by omega
    rw [min_eq_right (by omega)]; exact hypc (by simp [f2])

theorem addZ_inst (t : ℕ) (x : Tm) : Pf (core t) (.eq (.add x .zero) x) := by
  simpa [addZ, Fm.subst, Tm.subst, inst] using Pf.allE x (hypc (t := t) (φ := addZ) (by simp))

theorem addS_inst (t : ℕ) (x y : Tm) : Pf (core t) (.eq (.add x (.succ y)) (.succ (.add x y))) := by
  have h := Pf.allE y (Pf.allE x (hypc (t := t) (φ := addS) (by simp)))
  simpa [addS, Fm.subst, Tm.subst, inst, ups] using h

theorem mulZ_inst (t : ℕ) (x : Tm) : Pf (core t) (.eq (.mul x .zero) .zero) := by
  simpa [mulZ, Fm.subst, Tm.subst, inst] using Pf.allE x (hypc (t := t) (φ := mulZ) (by simp))

theorem mulS_inst (t : ℕ) (x y : Tm) : Pf (core t) (.eq (.mul x (.succ y)) (.add (.mul x y) x)) := by
  have h := Pf.allE y (Pf.allE x (hypc (t := t) (φ := mulS) (by simp)))
  simpa [mulS, Fm.subst, Tm.subst, inst, ups] using h

theorem add_num (t i : ℕ) (hi : i ≤ t) : ∀ j ≤ t, Pf (core t) (.eq (.add (num i) (num j)) (num (min (i + j) t)))
  | 0, _ => by rw [show min (i + 0) t = i by omega]; exact addZ_inst t (num i)
  | j + 1, hj => by
    have s1 := addS_inst t (num i) (num j)
    have s2 := Pf.congSucc (add_num t i hi j (by omega))
    have s3 := succ_num t (min (i + j) t) (by omega)
    rw [show min (i + (j + 1)) t = min (min (i + j) t + 1) t by omega]
    exact (s1.trans s2).trans s3

theorem mul_num (t i : ℕ) (hi : i ≤ t) : ∀ j ≤ t, Pf (core t) (.eq (.mul (num i) (num j)) (num (min (i * j) t)))
  | 0, _ => by rw [show min (i * 0) t = 0 by simp]; exact mulZ_inst t (num i)
  | j + 1, hj => by
    have s1 := mulS_inst t (num i) (num j)
    have s2 := Pf.congAdd (mul_num t i hi j (by omega)) (.refl (num i))
    have s3 := add_num t (min (i * j) t) (by omega) i hi
    have e := msat i j t (by omega); rw [min_eq_left (by omega : j + 1 ≤ t)] at e
    rw [e]; exact (s1.trans s2).trans s3

/-- Every closed instance of a term provably equals the numeral of its value in Sat_t. -/
theorem tm_num (t : ℕ) (σ : ℕ → (Sat t).D) : ∀ s : Tm, Pf (core t) (.eq (s.subst (nu t σ)) (num (s.ev (Sat t) σ).val))
  | .var i => .refl _
  | .zero => by
    have : ((Tm.zero).ev (Sat t) σ).val = 0 := rfl
    rw [this]; exact .refl _
  | .succ s => by
    have e : ((Tm.succ s).ev (Sat t) σ).val = min ((s.ev (Sat t) σ).val + 1) t := rfl
    rw [e]; exact (Pf.congSucc (tm_num t σ s)).trans (succ_num t _ (by have := (s.ev (Sat t) σ).isLt; omega))
  | .add s u => by
    have e : ((Tm.add s u).ev (Sat t) σ).val = min ((s.ev (Sat t) σ).val + (u.ev (Sat t) σ).val) t := rfl
    rw [e]
    exact (Pf.congAdd (tm_num t σ s) (tm_num t σ u)).trans
      (add_num t _ (by have := (s.ev (Sat t) σ).isLt; omega) _ (by have := (u.ev (Sat t) σ).isLt; omega))
  | .mul s u => by
    have e : ((Tm.mul s u).ev (Sat t) σ).val = min ((s.ev (Sat t) σ).val * (u.ev (Sat t) σ).val) t := rfl
    rw [e]
    exact (Pf.congMul (tm_num t σ s) (tm_num t σ u)).trans
      (mul_num t _ (by have := (s.ev (Sat t) σ).isLt; omega) _ (by have := (u.ev (Sat t) σ).isLt; omega))

theorem neq_num (t a b : ℕ) (hab : a ≠ b) (ha : a ≤ t) (hb : b ≤ t) : Pf (core t) (Fm.eq (num a) (num b)).neg := by
  have mem : ∀ i j, i < j → j ≤ t → Pf (core t) (Fm.eq (num i) (num j)).neg := fun i j hij hj =>
    .hyp (by simp only [core, List.mem_append]; exact Or.inl ((mem_nAx t _).2 ⟨i, j, hij, hj, rfl⟩))
  rcases Nat.lt_or_gt_of_ne hab with h | h
  · exact mem a b h hb
  · exact .impI (.impE ((mem b a h ha).wk1 _) (Pf.symm (.hyp (List.mem_cons_self ..))))

theorem inst_num (t : ℕ) (φ : Fm) (σ : ℕ → (Sat t).D) (k : (Sat t).D) :
    (φ.subst (ups (nu t σ))).subst (inst (num k.val)) = φ.subst (nu t (scons k σ)) := by
  rw [Fm.subst_subst]; congr 1; funext i; cases i with
  | zero => rfl
  | succ n => simp [ups, nu, inst]

theorem inst_var0 (t : ℕ) (φ : Fm) (σ : ℕ → (Sat t).D) :
    (φ.subst (ups (nu t σ))).subst (inst (.var 0)) = φ.subst (ups (nu t σ)) := by
  rw [Fm.subst_subst]; congr 1; funext i; cases i with
  | zero => rfl
  | succ n => simp [ups, nu, inst]

theorem f1Body_inst0 (t : ℕ) : (f1Body t).subst (inst (.var 0)) = f1Body t := by
  simp only [f1Body, bigOr_subst, List.map_map]; congr 1; apply List.map_congr_left; intro k _
  simp [Fm.subst, Tm.subst, inst]

theorem f1_var0 (t : ℕ) : Pf (core t) (f1Body t) := by
  have h := Pf.allE (.var 0) (hypc (t := t) (φ := f1 t) (by simp)); rwa [f1Body_inst0] at h

/-- The heart of ET-3b: every instance of a formula by numerals is provable from N, F1, F2 and the recursion
equations when it is true in Sat_t, and refutable when it is false. By induction on the formula; F1 turns each
quantifier into a finite case analysis. -/
theorem compl (t : ℕ) : ∀ (φ : Fm) (σ : ℕ → (Sat t).D),
    (φ.sat (Sat t) σ → Pf (core t) (φ.subst (nu t σ))) ∧ (¬ φ.sat (Sat t) σ → Pf (core t) (φ.subst (nu t σ)).neg) := by
  intro φ
  induction φ with
  | eq s u =>
    intro σ
    have hs := tm_num t σ s; have hu := tm_num t σ u
    refine ⟨fun h => ?_, fun h => ?_⟩
    · have e : (s.ev (Sat t) σ).val = (u.ev (Sat t) σ).val := by simp only [Fm.sat] at h; rw [h]
      rw [e] at hs; exact hs.trans hu.symm
    · have hne : (s.ev (Sat t) σ).val ≠ (u.ev (Sat t) σ).val := fun e => h (Fin.ext e)
      have hn := neq_num t _ _ hne (by have := (s.ev (Sat t) σ).isLt; omega) (by have := (u.ev (Sat t) σ).isLt; omega)
      refine .impI (.impE (hn.wk1 _) ?_)
      exact ((hs.wk1 _).symm.trans (.hyp (List.mem_cons_self ..))).trans (hu.wk1 _)
  | fal => intro σ; exact ⟨fun h => h.elim, fun _ => .impI (.hyp (List.mem_cons_self ..))⟩
  | imp φ ψ ih1 ih2 =>
    intro σ
    refine ⟨fun h => ?_, fun h => ?_⟩
    · by_cases hφ : φ.sat (Sat t) σ
      · exact .impI (((ih2 σ).1 (h hφ)).wk1 _)
      · exact .impI (.falE (.impE (((ih1 σ).2 hφ).wk1 _) (.hyp (List.mem_cons_self ..))))
    · simp only [Fm.sat, not_imp] at h
      exact .impI (.impE (((ih2 σ).2 h.2).wk1 _) (.impE (.hyp (List.mem_cons_self ..)) (((ih1 σ).1 h.1).wk1 _)))
  | and φ ψ ih1 ih2 =>
    intro σ
    refine ⟨fun h => .andI ((ih1 σ).1 h.1) ((ih2 σ).1 h.2), fun h => ?_⟩
    simp only [Fm.sat, not_and_or] at h
    rcases h with h | h
    · exact .impI (.impE (((ih1 σ).2 h).wk1 _) (.andE1 (.hyp (List.mem_cons_self ..))))
    · exact .impI (.impE (((ih2 σ).2 h).wk1 _) (.andE2 (.hyp (List.mem_cons_self ..))))
  | or φ ψ ih1 ih2 =>
    intro σ
    refine ⟨fun h => ?_, fun h => ?_⟩
    · rcases h with h | h
      · exact .orI1 ((ih1 σ).1 h)
      · exact .orI2 ((ih2 σ).1 h)
    · simp only [Fm.sat, not_or] at h
      have w : ∀ {χ : Fm}, Pf (core t) χ → ∀ ψ', Pf (ψ' :: Fm.or (φ.subst (nu t σ)) (ψ.subst (nu t σ)) :: core t) χ :=
        fun hc ψ' => (hc.wk1 _).wk1 _
      exact .impI (.orE (.hyp (List.mem_cons_self ..)) (.impE (w ((ih1 σ).2 h.1) _) (.hyp (List.mem_cons_self ..)))
        (.impE (w ((ih2 σ).2 h.2) _) (.hyp (List.mem_cons_self ..))))
  | all φ ih =>
    intro σ
    have hk : ∀ k : (Sat t).D, (φ.subst (ups (nu t σ))).subst (inst (num k.val)) = φ.subst (nu t (scons k σ)) :=
      inst_num t φ σ
    refine ⟨fun h => ?_, fun h => ?_⟩
    · show Pf (core t) (.all (φ.subst (ups (nu t σ))))
      refine .allI ?_
      rw [core_shift]
      refine Pf.bigOr_elim _ (f1_var0 t) ?_
      intro c hc
      obtain ⟨k, hkr, rfl⟩ := List.mem_map.1 hc
      have hkt : k < t + 1 := List.mem_range.1 hkr
      have p := (ih (scons ⟨k, hkt⟩ σ)).1 (h ⟨k, hkt⟩)
      rw [← hk ⟨k, hkt⟩] at p
      exact Pf.leib' (φ.subst (ups (nu t σ))) rfl (inst_var0 t φ σ).symm
        (Pf.symm (.hyp (List.mem_cons_self ..))) (p.wk1 _)
    · simp only [Fm.sat, not_forall] at h
      obtain ⟨d, hd⟩ := h
      have p := (ih (scons d σ)).2 hd
      rw [← hk d] at p
      exact .impI (.impE (p.wk1 _) (.allE (num d.val) (.hyp (List.mem_cons_self ..))))
  | ex φ ih =>
    intro σ
    have hk : ∀ k : (Sat t).D, (φ.subst (ups (nu t σ))).subst (inst (num k.val)) = φ.subst (nu t (scons k σ)) :=
      inst_num t φ σ
    refine ⟨fun h => ?_, fun h => ?_⟩
    · obtain ⟨d, hd⟩ := h
      have p := (ih (scons d σ)).1 hd
      rw [← hk d] at p
      exact .exI (num d.val) p
    · simp only [Fm.sat, not_exists] at h
      let ψ0 := φ.subst (ups (nu t σ))
      let Δ := ψ0 :: (Fm.ex ψ0 :: core t).map Fm.shift
      have hcΔ : core t ⊆ Δ := by
        intro x hx
        exact List.mem_cons_of_mem _ (List.mem_map.2 ⟨x, List.mem_cons_of_mem _ hx, core_shift_mem t x hx⟩)
      refine .impI (.exE (.hyp (List.mem_cons_self ..)) ?_)
      show Pf Δ .fal
      refine Pf.bigOr_elim _ ((f1_var0 t).weak hcΔ) ?_
      intro c hc
      obtain ⟨k, hkr, rfl⟩ := List.mem_map.1 hc
      have hkt : k < t + 1 := List.mem_range.1 hkr
      have p := (ih (scons ⟨k, hkt⟩ σ)).2 (h ⟨k, hkt⟩)
      rw [← hk ⟨k, hkt⟩] at p
      have q : Pf (Fm.eq (.var 0) (num k) :: Δ) (ψ0.subst (inst (num k))) :=
        Pf.leib' ψ0 (inst_var0 t φ σ).symm rfl (.hyp (List.mem_cons_self ..))
          (.hyp (List.mem_cons_of_mem _ (List.mem_cons_self ..)))
      exact .impE ((p.weak hcΔ).wk1 _) q

/-- **ET-3b**, completeness half: a sentence true in Sat_t is provable from N, F1, F2 and the recursion equations. -/
theorem et3b_complete (t : ℕ) (φ : Fm) (hφ : φ.cl 0) (σ : ℕ → (Sat t).D) (h : φ.sat (Sat t) σ) : Pf (core t) φ := by
  have p := (compl t φ σ).1 h; rwa [φ.subst_closed hφ] at p

/-- A sentence false in Sat_t is refutable from them. -/
theorem et3b_refute (t : ℕ) (φ : Fm) (hφ : φ.cl 0) (σ : ℕ → (Sat t).D) (h : ¬ φ.sat (Sat t) σ) : Pf (core t) φ.neg := by
  have p := (compl t φ σ).2 h; rwa [φ.subst_closed hφ] at p

theorem core_sub_full (t : ℕ) : core t ⊆ full t := List.subset_append_left _ _

/-- **ET-3b.** For t ≥ 1 and every sentence φ: FIN-SAT(t) proves φ exactly when Sat_t satisfies φ. -/
theorem et3b (t : ℕ) (ht : 1 ≤ t) (φ : Fm) (hφ : φ.cl 0) (σ : ℕ → (Sat t).D) : Pf (full t) φ ↔ φ.sat (Sat t) σ :=
  ⟨fun h => soundness h (Sat t) σ (et1 t ht σ), fun h => (et3b_complete t φ hφ σ h).weak (core_sub_full t)⟩

/-- And FIN-SAT(t) refutes every sentence it does not prove: it is complete. -/
theorem et3b_neg (t : ℕ) (ht : 1 ≤ t) (φ : Fm) (hφ : φ.cl 0) (σ : ℕ → (Sat t).D) : Pf (full t) φ ∨ Pf (full t) φ.neg := by
  by_cases h : φ.sat (Sat t) σ
  · exact Or.inl ((et3b t ht φ hφ σ).2 h)
  · exact Or.inr ((et3b_refute t φ hφ σ h).weak (core_sub_full t))

/-- **ET-2c.** Q2 and F3′ are provable from N, F1, F2 and the recursion equations alone. -/
theorem et2c (t : ℕ) (ht : 1 ≤ t) : Pf (core t) q2 ∧ Pf (core t) (f3 t) := by
  let σ : ℕ → (Sat t).D := fun _ => (Sat t).z
  have h1 := et1 t ht σ
  refine ⟨et3b_complete t q2 (by simp [q2, Fm.neg, Fm.cl, Tm.cl]) σ (h1 q2 (by simp [full])),
    et3b_complete t (f3 t) (by simp [f3, Fm.cl, Tm.cl, num_cl]) σ (h1 (f3 t) (by simp [full]))⟩

/-! ## ET-3a: semantic agreement on bounded sentences that do not overflow -/

/-- The standard model ℕ. -/
abbrev NatS : Str := ⟨ℕ, 0, Nat.succ, (· + ·), (· * ·)⟩

/-- Bounded sentences: quantifiers bounded by numerals, as in Amendment 001 §3. -/
inductive BF where
  | eq : Tm → Tm → BF
  | neg : BF → BF
  | and : BF → BF → BF
  | or : BF → BF → BF
  | imp : BF → BF → BF
  | ball : ℕ → BF → BF
  | bex : ℕ → BF → BF

/-- x = 0 ∨ … ∨ x = b, for variable 0. -/
def bnd (b : ℕ) : Fm := bigOr ((List.range (b + 1)).map fun k => .eq (.var 0) (num k))

/-- ∀x≤b φ abbreviates ∀x ((x = 0 ∨ … ∨ x = b) → φ); ∃x≤b φ abbreviates ∃x ((x = 0 ∨ … ∨ x = b) ∧ φ). -/
def BF.toFm : BF → Fm
  | eq s u => .eq s u
  | neg φ => φ.toFm.neg
  | and φ ψ => .and φ.toFm ψ.toFm
  | or φ ψ => .or φ.toFm ψ.toFm
  | imp φ ψ => .imp φ.toFm ψ.toFm
  | ball b φ => .all (.imp (bnd b) φ.toFm)
  | bex b φ => .ex (.and (bnd b) φ.toFm)

def evN (ρ : ℕ → ℕ) (s : Tm) : ℕ := s.ev NatS ρ

/-- Every subterm has value at most t in ℕ. -/
def Tm.small (t : ℕ) (ρ : ℕ → ℕ) : Tm → Prop
  | var i => ρ i ≤ t
  | zero => True
  | succ s => s.small t ρ ∧ evN ρ s + 1 ≤ t
  | add s u => s.small t ρ ∧ u.small t ρ ∧ evN ρ s + evN ρ u ≤ t
  | mul s u => s.small t ρ ∧ u.small t ρ ∧ evN ρ s * evN ρ u ≤ t

/-- No overflow at t: every bound is at most t, and for every choice of the bound variables within their bounds every
subterm has value at most t in ℕ. -/
def BF.nof (t : ℕ) : (ℕ → ℕ) → BF → Prop
  | ρ, eq s u => s.small t ρ ∧ u.small t ρ
  | ρ, neg φ => φ.nof t ρ
  | ρ, and φ ψ => φ.nof t ρ ∧ ψ.nof t ρ
  | ρ, or φ ψ => φ.nof t ρ ∧ ψ.nof t ρ
  | ρ, imp φ ψ => φ.nof t ρ ∧ ψ.nof t ρ
  | ρ, ball b φ => b ≤ t ∧ ∀ k ≤ b, φ.nof t (scons k ρ)
  | ρ, bex b φ => b ≤ t ∧ ∀ k ≤ b, φ.nof t (scons k ρ)

theorem ev_small (t : ℕ) (ρ : ℕ → ℕ) (e : ℕ → (Sat t).D) (he : ∀ i, (e i).val = min (ρ i) t) :
    ∀ s : Tm, s.small t ρ → (s.ev (Sat t) e).val = evN ρ s
  | .var i, h => by show (e i).val = ρ i; rw [he]; exact min_eq_left h
  | .zero, _ => rfl
  | .succ s, h => by
    show min ((s.ev (Sat t) e).val + 1) t = evN ρ s + 1
    rw [ev_small t ρ e he s h.1]; exact min_eq_left h.2
  | .add s u, h => by
    show min ((s.ev (Sat t) e).val + (u.ev (Sat t) e).val) t = evN ρ s + evN ρ u
    rw [ev_small t ρ e he s h.1, ev_small t ρ e he u h.2.1]; exact min_eq_left h.2.2
  | .mul s u, h => by
    show min ((s.ev (Sat t) e).val * (u.ev (Sat t) e).val) t = evN ρ s * evN ρ u
    rw [ev_small t ρ e he s h.1, ev_small t ρ e he u h.2.1]; exact min_eq_left h.2.2

theorem nv_nat (k : ℕ) : nv NatS k = k := by
  induction k with
  | zero => rfl
  | succ k ih => simp only [nv, Function.iterate_succ_apply'] at ih ⊢; rw [ih]

theorem nv_sat (t k : ℕ) : (nv (Sat t) k).val = min k t := by
  rw [← ev_num (Sat t) (fun _ => (Sat t).z), ev_num_sat]

theorem sat_bnd (M : Str) (b : ℕ) (d : M.D) (ρ : ℕ → M.D) : (bnd b).sat M (scons d ρ) ↔ ∃ k ≤ b, d = nv M k := by
  rw [bnd, sat_bigOr]
  constructor
  · rintro ⟨φ, hφ, hs⟩
    obtain ⟨k, hk, rfl⟩ := List.mem_map.1 hφ
    exact ⟨k, Nat.lt_succ_iff.1 (List.mem_range.1 hk), by simpa [Fm.sat, Tm.ev, ev_num] using hs⟩
  · rintro ⟨k, hk, rfl⟩
    exact ⟨_, List.mem_map.2 ⟨k, List.mem_range.2 (by omega), rfl⟩, by simp [Fm.sat, Tm.ev, ev_num]⟩

theorem sat_bnd_nat (b x : ℕ) (ρ : ℕ → ℕ) : (bnd b).sat NatS (scons x ρ) ↔ ∃ k ≤ b, k = x := by
  have := sat_bnd NatS b x ρ; simp only [nv_nat] at this; rw [this]; simp only [eq_comm]

theorem env_scons (t : ℕ) (ρ : ℕ → ℕ) (e : ℕ → (Sat t).D) (he : ∀ i, (e i).val = min (ρ i) t)
    (k : ℕ) (d : (Sat t).D) (hd : d.val = k) (hk : k ≤ t) : ∀ i, (scons d e i).val = min (scons k ρ i) t := by
  intro i; cases i with
  | zero => show d.val = min k t; omega
  | succ n => exact he n

/-- **ET-3a.** For every bounded formula that does not overflow at t, ℕ and Sat_t agree on it. -/
theorem et3a (t : ℕ) : ∀ (φ : BF) (ρ : ℕ → ℕ) (e : ℕ → (Sat t).D), (∀ i, (e i).val = min (ρ i) t) → φ.nof t ρ →
    (φ.toFm.sat NatS ρ ↔ φ.toFm.sat (Sat t) e) := by
  intro φ
  induction φ with
  | eq s u =>
    intro ρ e he h
    have h1 := ev_small t ρ e he s h.1; have h2 := ev_small t ρ e he u h.2
    show evN ρ s = evN ρ u ↔ s.ev (Sat t) e = u.ev (Sat t) e
    exact ⟨fun hh => Fin.ext (h1.trans (hh.trans h2.symm)), fun hh => h1.symm.trans ((congrArg Fin.val hh).trans h2)⟩
  | neg φ ih => intro ρ e he h; simp only [BF.toFm, Fm.neg, Fm.sat]; rw [ih ρ e he h]
  | and φ ψ ih1 ih2 => intro ρ e he h; simp only [BF.toFm, Fm.sat]; rw [ih1 ρ e he h.1, ih2 ρ e he h.2]
  | or φ ψ ih1 ih2 => intro ρ e he h; simp only [BF.toFm, Fm.sat]; rw [ih1 ρ e he h.1, ih2 ρ e he h.2]
  | imp φ ψ ih1 ih2 => intro ρ e he h; simp only [BF.toFm, Fm.sat]; rw [ih1 ρ e he h.1, ih2 ρ e he h.2]
  | ball b φ ih =>
    intro ρ e he h
    have hbt : b ≤ t := h.1
    show (∀ x : ℕ, (bnd b).sat NatS (scons x ρ) → φ.toFm.sat NatS (scons x ρ)) ↔
      (∀ d : (Sat t).D, (bnd b).sat (Sat t) (scons d e) → φ.toFm.sat (Sat t) (scons d e))
    constructor
    · intro hN d hd
      obtain ⟨k, hk, rfl⟩ := (sat_bnd (Sat t) b d e).1 hd
      have hv : (nv (Sat t) k).val = k := by rw [nv_sat]; omega
      exact (ih (scons k ρ) (scons (nv (Sat t) k) e) (env_scons t ρ e he k _ hv (le_trans hk hbt)) (h.2 k hk)).1
        (hN k ((sat_bnd_nat b k ρ).2 ⟨k, hk, rfl⟩))
    · intro hS x hx
      obtain ⟨k, hk, rfl⟩ := (sat_bnd_nat b x ρ).1 hx
      have hv : (nv (Sat t) k).val = k := by rw [nv_sat]; omega
      exact (ih (scons k ρ) (scons (nv (Sat t) k) e) (env_scons t ρ e he k _ hv (le_trans hk hbt)) (h.2 k hk)).2
        (hS _ ((sat_bnd (Sat t) b _ e).2 ⟨k, hk, rfl⟩))
  | bex b φ ih =>
    intro ρ e he h
    have hbt : b ≤ t := h.1
    show (∃ x : ℕ, (bnd b).sat NatS (scons x ρ) ∧ φ.toFm.sat NatS (scons x ρ)) ↔
      (∃ d : (Sat t).D, (bnd b).sat (Sat t) (scons d e) ∧ φ.toFm.sat (Sat t) (scons d e))
    constructor
    · rintro ⟨x, hx, hφ⟩
      obtain ⟨k, hk, rfl⟩ := (sat_bnd_nat b x ρ).1 hx
      have hv : (nv (Sat t) k).val = k := by rw [nv_sat]; omega
      exact ⟨_, (sat_bnd (Sat t) b _ e).2 ⟨k, hk, rfl⟩,
        (ih (scons k ρ) (scons (nv (Sat t) k) e) (env_scons t ρ e he k _ hv (le_trans hk hbt)) (h.2 k hk)).1 hφ⟩
    · rintro ⟨d, hd, hφ⟩
      obtain ⟨k, hk, rfl⟩ := (sat_bnd (Sat t) b d e).1 hd
      have hv : (nv (Sat t) k).val = k := by rw [nv_sat]; omega
      exact ⟨k, (sat_bnd_nat b k ρ).2 ⟨k, hk, rfl⟩,
        (ih (scons k ρ) (scons (nv (Sat t) k) e) (env_scons t ρ e he k _ hv (le_trans hk hbt)) (h.2 k hk)).2 hφ⟩

/-- ET-3a and ET-3b together: for a bounded sentence that does not overflow at t ≥ 1, FIN-SAT(t) proves it exactly
when it is true in ℕ. -/
theorem et3_bounded (t : ℕ) (ht : 1 ≤ t) (φ : BF) (hcl : φ.toFm.cl 0) (h : φ.nof t (fun _ => 0)) :
    Pf (full t) φ.toFm ↔ φ.toFm.sat NatS (fun _ => 0) := by
  rw [et3b t ht _ hcl (fun _ => (Sat t).z), et3a t φ (fun _ => 0) (fun _ => (Sat t).z) (fun _ => by simp [Sat]) h]

/-! ## EC-5: without F1, models of every size from t + 1, and an infinite one -/

section Ext
variable (t : ℕ) (E : Type) [LinearOrder E]

def eS : Fin (t + 1) ⊕ E → Fin (t + 1) ⊕ E
  | .inl x => .inl (satS t x)
  | .inr e => .inr e

def eA : Fin (t + 1) ⊕ E → Fin (t + 1) ⊕ E → Fin (t + 1) ⊕ E
  | .inl x, .inl y => .inl (satA t x y)
  | .inl _, .inr f => .inr f
  | .inr e, .inl _ => .inr e
  | .inr e, .inr f => .inr (max e f)

def eM : Fin (t + 1) ⊕ E → Fin (t + 1) ⊕ E → Fin (t + 1) ⊕ E
  | .inl x, .inl y => .inl (satM t x y)
  | .inl x, .inr f => if x.val = 0 then .inl 0 else .inr f
  | .inr e, .inl y => if y.val = 0 then .inl 0 else .inr e
  | .inr e, .inr f => .inr (max e f)

/-- Saturating arithmetic on {0 … t} with the points of E added as fixed points of S. -/
def Ext : Str := ⟨Fin (t + 1) ⊕ E, .inl 0, eS t E, eA t E, eM t E⟩

theorem ev_num_ext (k : ℕ) (ρ : ℕ → (Ext t E).D) : (num k).ev (Ext t E) ρ = .inl ⟨min k t, by omega⟩ := by
  induction k with
  | zero => show (Sum.inl 0 : Fin (t + 1) ⊕ E) = _; congr
  | succ k ih =>
    show eS t E ((num k).ev (Ext t E) ρ) = _; rw [ih]; show Sum.inl (satS t _) = _; congr 1; apply Fin.ext
    show min (min k t + 1) t = min (k + 1) t; omega

/-- **EC-5.** For t ≥ 1 and any linearly ordered E, Ext t E satisfies every axiom of FIN-SAT(t) except F1. -/
theorem ec5 (ht : 1 ≤ t) (ρ : ℕ → (Ext t E).D) : ∀ φ ∈ noF1 t, φ.sat (Ext t E) ρ := by
  intro φ h
  simp only [noF1, List.mem_append, List.mem_cons, List.not_mem_nil, or_false] at h
  rcases h with h | rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · obtain ⟨i, j, hij, hj, rfl⟩ := (mem_nAx t φ).1 h
    show (num i).ev (Ext t E) ρ = (num j).ev (Ext t E) ρ → False
    rw [ev_num_ext, ev_num_ext]; intro e
    have h' : min i t = min j t := congrArg Fin.val (Sum.inl.inj e)
    omega
  · show (Ext t E).s ((num t).ev (Ext t E) ρ) = (num t).ev (Ext t E) ρ
    rw [ev_num_ext]; apply congrArg Sum.inl; apply Fin.ext; show min (min t t + 1) t = min t t; omega
  · intro x; rcases x with x | x
    · show Sum.inl (satA t x 0) = Sum.inl x; apply congrArg Sum.inl; apply Fin.ext
      show min (x.val + (0 : Fin (t + 1)).val) t = x.val; have := x.isLt; simp; omega
    · rfl
  · intro x y; rcases x with x | x <;> rcases y with y | y
    · show Sum.inl (satA t x (satS t y)) = Sum.inl (satS t (satA t x y)); apply congrArg Sum.inl; apply Fin.ext
      show min (x.val + min (y.val + 1) t) t = min (min (x.val + y.val) t + 1) t; omega
    · rfl
    · rfl
    · rfl
  · intro x; rcases x with x | x
    · show Sum.inl (satM t x 0) = Sum.inl 0; apply congrArg Sum.inl; apply Fin.ext
      show min (x.val * (0 : Fin (t + 1)).val) t = (0 : Fin (t + 1)).val; simp
    · show (if (0 : Fin (t + 1)).val = 0 then Sum.inl 0 else Sum.inr x) = (Sum.inl 0 : Fin (t + 1) ⊕ E); simp
  · intro x y; rcases x with x | x <;> rcases y with y | y
    · show Sum.inl (satM t x (satS t y)) = Sum.inl (satA t (satM t x y) x); apply congrArg Sum.inl; apply Fin.ext
      exact msat _ _ _ (by have := y.isLt; omega)
    · show (if x.val = 0 then Sum.inl 0 else Sum.inr y) = eA t E (if x.val = 0 then Sum.inl 0 else Sum.inr y) (Sum.inl x)
      by_cases hx : x.val = 0
      · rw [if_pos hx]; show Sum.inl 0 = Sum.inl (satA t 0 x); apply congrArg Sum.inl; apply Fin.ext
        show (0 : Fin (t + 1)).val = min ((0 : Fin (t + 1)).val + x.val) t; simp [hx]
      · rw [if_neg hx]; rfl
    · show (if (satS t y).val = 0 then Sum.inl 0 else Sum.inr x) = eA t E (if y.val = 0 then Sum.inl 0 else Sum.inr x) (Sum.inr x)
      have h1 : (satS t y).val ≠ 0 := by show min (y.val + 1) t ≠ 0; omega
      rw [if_neg h1]
      by_cases hy : y.val = 0
      · rw [if_pos hy]; rfl
      · rw [if_neg hy]; show Sum.inr x = Sum.inr (max x x); rw [max_self]
    · show Sum.inr (max x y) = Sum.inr (max (max x y) x); rw [max_eq_left (le_max_left x y)]
  · intro x y e
    rcases x with x | x <;> rcases y with y | y
    · have e' : min (x.val + 1) t = min (y.val + 1) t := congrArg Fin.val (Sum.inl.inj e)
      by_cases hx : x.val + 1 < t
      · left; show Sum.inl x = Sum.inl y; apply congrArg Sum.inl; apply Fin.ext; omega
      · right; show Sum.inl (satS t x) = (num t).ev (Ext t E) _; rw [ev_num_ext]; apply congrArg Sum.inl; apply Fin.ext
        show min (x.val + 1) t = min t t; omega
    · exact (Sum.inl_ne_inr (show Sum.inl (satS t x) = (Sum.inr y : Fin (t + 1) ⊕ E) from e)).elim
    · exact (Sum.inr_ne_inl (show Sum.inr x = (Sum.inl (satS t y) : Fin (t + 1) ⊕ E) from e)).elim
    · left; show (Sum.inr x : Fin (t + 1) ⊕ E) = Sum.inr y; exact e
  · intro x e
    rcases x with x | x
    · have e' : (0 : Fin (t + 1)).val = min (x.val + 1) t := congrArg Fin.val (Sum.inl.inj e)
      simp at e'; omega
    · exact Sum.inl_ne_inr (show (Sum.inl 0 : Fin (t + 1) ⊕ E) = Sum.inr x from e)

/-- F1 fails as soon as E has a point. -/
theorem ec5_not_f1 (e₀ : E) (ρ : ℕ → (Ext t E).D) : ¬ (f1 t).sat (Ext t E) ρ := by
  intro h
  have := h (Sum.inr e₀)
  rw [f1Body, sat_bigOr] at this
  obtain ⟨φ, hφ, hs⟩ := this
  obtain ⟨k, -, rfl⟩ := List.mem_map.1 hφ
  have hs' : (Sum.inr e₀ : (Ext t E).D) = (num k).ev (Ext t E) _ := hs
  rw [ev_num_ext] at hs'; exact Sum.inr_ne_inl hs'

end Ext

/-- An infinite model of every axiom but F1. -/
theorem ec5_infinite (t : ℕ) (ht : 1 ≤ t) :
    Infinite (Ext t ℕ).D ∧ (∀ ρ, ∀ φ ∈ noF1 t, φ.sat (Ext t ℕ) ρ) ∧ ∀ ρ, ¬ (f1 t).sat (Ext t ℕ) ρ :=
  ⟨show Infinite (Fin (t + 1) ⊕ ℕ) from inferInstance, fun ρ => ec5 t ℕ ht ρ, fun ρ => ec5_not_f1 t ℕ 0 ρ⟩

/-- Models of every finite size t + 1 + k. -/
theorem ec5_sizes (t k : ℕ) (ht : 1 ≤ t) :
    Nat.card (Ext t (Fin k)).D = t + 1 + k ∧ ∀ ρ, ∀ φ ∈ noF1 t, φ.sat (Ext t (Fin k)) ρ :=
  ⟨show Nat.card (Fin (t + 1) ⊕ Fin k) = _ by simp, fun ρ => ec5 t (Fin k) ht ρ⟩

end FinSat

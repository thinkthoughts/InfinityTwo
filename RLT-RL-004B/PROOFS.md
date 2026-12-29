# RLT-RL-004B — written proofs (evidence class `PROOF`)

Notation: the ring has M ≥ 3 sites; S is the shift (SV)ᵢ = Vᵢ₋₁; T = (S + S⁻¹)/2; A = S + S⁻¹ = 2T. The stage-k reading
of an instance (V, Q) is u = TᵏV / Q. Indices are read mod M. Statements checked by Lean's kernel are named; the
others rest on these proofs, with the finite checks named beside them.

**P-H2.** The registered constructor sets M = len(V) and builds P from M, so M = len(V) on every boundary it builds.
Under E-PUB and E-SD the list V carries its length, so M is a function of V; under E-FIX the task fixes M, so it costs
0 bits. ∎

**P-H3.** Tᵏ is linear, so for g ≠ 0, Tᵏ(gV)/(gQ) = g TᵏV/(gQ) = TᵏV/Q: the output depends on (V, Q) only through
V/Q, and (V/g, Q/g) decodes to the same output (Lean: `iter_scale`, `reading_scale`, in cross-multiplied integer
form). Q is indispensable on T-4: V = e₀ with Q = 1 and Q = 2 gives outputs that differ by a factor 2, nonzero because
Tᵏe₀ has a positive entry. ∎

**P-H4.** With V = e₀, the stage-0 output is e₀ and the stage-1 output is (e₋₁ + e₁)/2; they differ for M ≥ 3. ∎

**P-H5.** T is a real symmetric circulant. Its eigenvectors are the Fourier modes and its eigenvalues are
cos(2πn/M), n = 0 … M − 1; Tᵏ has eigenvalues cosᵏ(2πn/M) on the same modes. So ker Tᵏ = ker T for k ≥ 1, spanned by
the modes with cos(2πn/M) = 0, that is 2πn/M = π/2 + jπ, that is 4n = M(1 + 2j). An integer n solves this exactly when
4 ∣ M, with n ∈ {M/4, 3M/4}. Hence ker T = {0} when 4 ∤ M, and when 4 ∣ M it is the real span of cos(πi/2) and
sin(πi/2), which are p = (1, 0, −1, 0, …) and q = (0, 1, 0, −1, …) (Lean: `step_p`, `step_q`, for every M with 4 ∣ M).
An integer vector ap + bq has coordinates a and b at positions 0 and 1, so ker T ∩ ℤᴹ = ℤp + ℤq, a lattice of rank 2,
and ℤᴹ/(ker T ∩ ℤᴹ) is free of rank M − 2. Two inputs give equal stage-k outputs (k ≥ 1) exactly when they differ by
an element of ker T, so the class of V is sufficient and the representative V − V₀p − V₁q, with zeros at positions 0
and 1, determines it. For k = 0, T⁰ is the identity and V is indispensable. Finite check: O-6 ranks for M = 3 … 128. ∎

**P-H6.** For one fixed request I, the map x ↦ (u_i(x))_{i∈I} is the required output itself, so storing it is
sufficient, with |I| values; a scheme for that single request needs no more than the output. ∎

**P-H7 (H-7, H-7′).** Let N be the number of output classes. A sufficient scheme separates every two inputs in
different classes, so it uses at least N distinct codewords.
*FL:* 2ᴸ ≥ N, so L ≥ ⌈log₂ N⌉.
*UD:* McMillan's inequality gives Σ 2^(−ℓ) ≤ 1 over the codewords. If every ℓ ≤ ⌈log₂ N⌉ − 1, the sum is at least
N · 2^(1 − ⌈log₂ N⌉) > 1, since 2^(⌈log₂ N⌉ − 1) < N; so the longest codeword is at least ⌈log₂ N⌉. With classes
weighted by their instance counts pₓ, Gibbs' inequality and the Kraft sum give Σ pₓ ℓₓ ≥ H(p); Huffman's code is optimal
among prefix codes, and by McMillan every UD code has a prefix code with the same lengths, so the Huffman mean is the
minimum among UD codes.
*ED:* there are 2^(ℓ+1) − 1 binary strings of length at most ℓ, so N distinct codewords need a longest length
ℓ ≥ ⌈log₂ (N + 1)⌉ − 1.
E-RANK stores an index of exactly ⌈log₂ N⌉ bits, attaining the FL bound in instance bits; its decoder holds the class
table or an unranking rule as shared information. Finite checks: P-5 and P-10. ∎

**P-H9.** For 4 ∣ M and k ≥ 1, the class of V is (V + ℤp + ℤq) ∩ B(M, b). Its members V + ap + bq have coordinates
V₀ + a and V₁ + b at positions 0 and 1, each confined to the 2ᵇ values of the box, so at most 2²ᵇ members. The 2ᴹᵇ points
of the box therefore fall into N ≥ 2^(Mb − 2b) classes, and log₂ N ≥ Mb − 2b; the same bound holds for the longest
codeword of every FL and UD code by P-H7. ∎

**P-H11.** On B(M, b) with 4 ∤ M or k = 0, the reading is injective (P-H5), so N = 2ᴹᵇ and ⌈log₂ N⌉ = Mb, which R-INT's
E-FIX instance bits attain. With 4 ∣ M, R-KER stores M − 2 coordinates Vᵢ ± V₀ or Vᵢ ± V₁, each in a range of
2ᵇ⁺¹ − 1 values, so b + 1 bits each; (M − 2)(b + 1) − (Mb − 2b) = M − 2. ∎

**P-H18 (H-18, H-18′).** Order the nodes topologically, so each rule reads only earlier nodes. *Uniqueness:* two
valuations that satisfy every rule and agree on the roots agree on every node, by induction along the order (Lean:
`unique_of_acyclic`). *Existence:* evaluating each node once, in that order, defines a valuation satisfying every rule,
provided every rule is defined on the values reaching it (otherwise that node is UNDEFINED). ∎

**P-H19′.** *C-U1:* x = y and y = 2 − x give x = y = 1 (Lean: `cu1`). *C-U2:* I − T/2 has eigenvalues
1 − cos(2πn/M)/2 ∈ [1/2, 3/2], all nonzero, so u = Tu/2 + V has exactly one solution for each V. *C-M1:* every (t, t)
solves x = y, y = x (Lean: `cm1`, two distinct solutions). *C-M2:* T − I has eigenvalue 0 exactly at n = 0 (cos = 1),
so the solutions of u = Tu are the constants, a line. *C-N1:* T preserves the sum of entries (each entry is split
equally between two neighbours), so summing the M equations of u = Tu + c𝟙 gives Σu = Σu + Mc, impossible for c ≠ 0.
Finite check: O-6 ranks for every registered M. Hence acyclicity of a derivation is sufficient for uniqueness of value,
and a cyclic specification may have one solution, a line of solutions or none: its uniqueness is decided by its
solution set. ∎

**P-H22′ (item 1).** Every σ-determined node is computed from the constant σ by deterministic rules, so its value is
the same on every task and instance and carries zero bits about them. A derivation of a sufficient representation
separates the N output classes, so the roots outside σ carry at least ⌈log₂ N⌉ bits (P-H7). Items 2 and 3 are checked
on the registered instances (`tools/graphs4b.py`). ∎

**P-H25 (H-25, H-25′, H-25″).** T_a(R) − T_b(R) = (C_a + R s_a) − (C_b + R s_b) = ΔC − RΔs. For Δs ≠ 0 the sign
changes only at R = x = ΔC/Δs; equality at an integer R ≥ 1 needs x to be that integer; the strict side follows from
the signs of ΔC and Δs, which gives the nine rows of Amendment 002, B-3. The first count with a strictly lower is
⌊x⌋ + 1 in the (+, +) row: if x is an integer, R = x is equality and R = x + 1 the first strict saving; otherwise
⌊x⌋ + 1 = ⌈x⌉. ∎

**P-H26.** A finite check on the six frozen published boundaries: each P equals its rule (2i + 1 for the ring
boundaries, 1 … N for the held-end ones), so P is a function of the site count; every other component is a given count
list, a given parameter or the site count itself. ∎

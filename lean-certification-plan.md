# Prospective Full-Manuscript Lean 4 Certification Plan (`P026` / `S038`)

This document defines the prospective formalization target for *Zero-Premise Binary-Carry $U^3$, Branching-Program, Valid-Balanced-Semiprime $\mathsf{AC}^0[q_0]$, and Cross-Modulus Factoring Bounds for a Total Ordinary $\mathrm{BQP}$ Quartic-Residue Language*. **Formal coverage is currently zero.** Nothing in this repository is Lean-verified; this plan is a C1-first scope specification for PaperMill story `S038`.

## 1. Theorem-to-Target Map

1. **Section 1 (Order-independent canonical $\pi_N$ and total $\mathrm{BQP}$ membership):**
   - Formalize Gaussian prime splitting in $\mathbb{Z}[i]$, unique first-octant slope minimization for $k \in \{2, 3\}$ distinct split primes, primary-associate rotation, Gaussian quartic reciprocity, and total $\mathrm{BQP}$ membership (explicitly pinning the Shor factoring import and Cornacchia/reciprocity bit-cost bounds).
2. **Theorem 1 (Four-coset RSR invariant, Proth primality certificates, and doubled monomial-splitting degree bounds):**
   - Formalize $H_N(yr^2) = J(r) H_N(y)$, $T_{\mathrm{RSR}}(C) = \frac{1}{4}\sum_{D \in G/Q}\rho_D^2$, and the exact square-only counterexample.
   - Formalize Proth's primality theorem and verify the concrete $512$-, $1024$-, and $4096$-bit certificates.
   - Formalize the rank bound $\operatorname{rank}(P) \le R_u(d)$, the Hankel DFT/Schur spectral norm bound $\|A\|_{\mathrm{op}} \le B$, Forster's sign-rank import, and the orthogonal-projection approximate-degree bound $R_u(d) \ge (1-\varepsilon^2)D^2/B^2$.
3. **Theorem 2 (Zero-premise single-variable binary-carry $U^3(\mathbb{F}_2^m)$):**
   - Formalize the subgroup Cauchy–Schwarz restriction inequality on $\mathbb{F}_2^m = H_{\mathrm{low}} \oplus H_{\mathrm{high}}$, degenerate-triple counting ($3/L$), Pólya–Vinogradov interval completion, CRT factorization, and the explicit Fu–Wan (2014, Theorem 4.6) / Weil distinct-root character-sum import.
4. **Theorem 3 (Single-variable total influence, Gram-matrix Nečiporuk, and low-bit-spine branching programs):**
   - Formalize the two-case inner/outer arithmetic-progression influence bound, Boppana/Tal and Khrapchenko imports, the Gram-matrix rank-trace inequality $s_i \ge D/(1 + (D-1)E_b(2d)^2)$ with integer arithmetic, and the trace-moment union bound for $\|A_t\|_{\mathrm{op}} \le 2^{3s/4}$ together with the BRS (1993) and BSSV (2003, Corollary 5.4) imports.
5. **Theorem 4 (Valid balanced-semiprime $y < N$ $\mathsf{AC}^0[q_0]$ lower bound):**
   - Formalize the CRT disjoint-block digit encoding, non-wrapping probability bound, two-shift quadratic character collision bound ($\le 1/2$), balanced split-semiprime density import (PNT in progressions), Razborov–Smolensky polynomial approximation import, and the direct-product monomial-degree shift counting argument.
6. **Theorem 5 (Cross-modulus angle-switch factoring reduction and many-factor `PARTITION`):**
   - Formalize the exact switching-angle formula $t_* = (\theta+\phi)/2$, invariance of $H_N(y)$ under global conjugation on Jacobi-positive units $J(y) = +1$, exact agreement ($100\%$ vs. $50\%$) on CRT lifts, Legendre continued-fraction reconstruction $\gcd(u^2+v^2, N)$, the Stucky (2020, Theorem 1.1) narrow-sector Gaussian prime import, and the many-factor `PARTITION` angle-sum reduction.

## 2. First Falsifier & Stop Conditions

- First falsifier: any conjugation ambiguity in $\pi_N$, any carry-overlap or $y \ge N$ violation in Theorem 4, any dropped constant in Theorem 2/3 character-sum completions, any mismatch in the imported Fu–Wan / BRS / BSSV / Stucky hypotheses, or any failure of the $J(y)=+1$ real-character invariance in Theorem 5.
- Allowed axioms: standard Lean 4 / Mathlib axioms (`propext`, `Classical.choice`, `Quot.sound`) only, with external deep analytic/complexity imports explicitly axiomatized at C1 and tracked separately.
- Execution status: QUEUED (C1 first, unranked in PaperMill); no compiler job is dispatched from manuscript preparation.

# Zero-Premise Binary-Carry U3, Branching-Program, Valid-Balanced-Semiprime AC0[q0], and Cross-Modulus Factoring Bounds for a Total Ordinary BQP Quartic-Residue Language

**Author:** Daniel Fredriksen (Quantyra Inc., ORCID [0009-0002-9123-7435](https://orcid.org/0009-0002-9123-7435)) · [Manuscript](manuscript.pdf) · [LaTeX source](manuscript.tex) · [Prospective Lean plan](lean-certification-plan.md) · DOI: [10.5281/zenodo.25136198](https://doi.org/10.5281/zenodo.25136198)

## Summary

This standalone preprint package defines an order-independent total ordinary $\mathrm{BQP}$ quartic-residue decision language $L_{H_4}(N,y)$ on constant-factor split moduli (together with its three-prime probe language $L_{H_4}^{\mathrm{probe}}(N,r,y)$) and establishes five zero-premise results:

1. **Canonical character, coset-RSR invariant, Proth certificates, and monomial-splitting degree bounds (Theorem 1):** Fixes global conjugation unambiguously on the first octant, proves the exact four-coset RSR invariant $T_{\mathrm{RSR}}(C) = \frac{1}{4}\sum_{D \in G/Q}\rho_D^2$ for $N=pq$ (showing $T_{\mathrm{RSR}}=1$ alone does not ensure uncalibrated majority recovery), and proves two-input monomial-splitting polynomial degree bounds (a $2\times$ improvement over naive single-side monomial rank counting) on deterministic Proth-certified semiprimes (`512b`: `114 / 57 / 466 / 470`; `1024b`: `228 / 114 / 959 / 965`).
2. **Zero-premise single-variable binary-carry $U^3(\mathbb{F}_2^m)$ (Theorem 2):** Proves $\|f_N\|_{U^3(\mathbb{F}_2^m)} = O(m^{1/12} 2^{-m/24})$ on the fixed-modulus single-variable binary slice $f_N\colon \mathbb{F}_2^m \to \{\pm 1\}$ (certifying $< 2^{-168.89}$ at $4096$ bits in outward-rounded exact rational arithmetic).
3. **Single-variable total influence, Gram Nečiporuk, and exponential branching programs (Theorem 3):** Proves random-sign-scale total influence $I(f_N) = \frac{m}{2} + O(\log m)$ (giving $2^{\Omega(m^{1/(d-1)})}$ $\mathsf{AC}^0_d$ and outward-rounded $L_{\mathrm{DM}} \ge 247{,}679$ Khrapchenko bounds at $1024$ bits (by integrality from $I^2 > 247{,}678.41$)), integer-only Gram-matrix Nečiporuk bounds via shifted interval completion ($L_{B_2} \ge 227{,}430$ and $\mathrm{BPsize} \ge 60{,}016$ at $4096$ bits), and a simultaneous low-bit-spine spectral lemma yielding $2^{\Omega_k(m)}$ lower bounds against fixed-order stochastic read-$k$, adaptive syntactic read-$k$ deterministic/nondeterministic (BRS), and linear-query-time bounded-error branching programs (BSSV; also covering bounded-error syntactic read-$k$).
4. **Valid balanced-semiprime ($y < N$) $\mathsf{AC}^0[q_0]$ separation (Theorem 4):** Proves size $\exp(\Omega_{q_0,d}((\sqrt{n}/\log^4 n)^{1/d}))$ for any $\mathsf{AC}^0[q_0]$ circuit agreeing with $L_{H_4}(N,y)$ on valid balanced split semiprimes with $y < N$ (arbitrary outputs permitted on invalid moduli), via padded CRT ternary Legendre weight encoding and Razborov–Smolensky direct-product monomial counting (`verify.py` includes a toy 2-group ternary CRT encoding and reciprocity check).
5. **Cross-modulus factoring equivalence and many-factor `PARTITION` (Theorem 5):** Proves a worst-case randomized polynomial-time equivalence between factoring promised distinct split semiprimes $N = pq$ and deciding the total Boolean three-prime probe language $L_{H_4}^{\mathrm{probe}}(N,r,y)$ via exact switching-angle detection $t_* = (\theta+\phi)/2$, provable narrow-sector Gaussian-prime sampling (Stucky 2021, Theorem 1.1), and continued-fraction reconstruction $\gcd(u^2+v^2, N)$ (demonstrated live with a fast heuristic sampler up to $33$-bit $N = 4{,}296{,}409{,}109$), and proves randomized $\mathrm{NP}$-hardness of unrestricted many-factor minimal reduced-angle selection (`MinAngle-GF`) from `PARTITION`.

## Explicit Scope & Non-Claims

- **Ordinary BPP versus BQP remains strictly open.** Every unconditional lower bound targets restricted classical models, not general $\mathrm{P}/\mathrm{poly}$ or $\mathrm{BPP}$; Theorem 5 establishes cross-modulus equivalence with promised split-semiprime factoring, not an unconditional factoring lower bound.
- **Informal AI-assisted preprint:** Proofs, exposition, and executable checks were developed with AI assistance; this package is **not** Lean-formalized (see [`lean-certification-plan.md`](lean-certification-plan.md)) and has **not** undergone external human peer review.

## Reproducibility

Requires Python 3.10+ (standard library only, zero external packages; runtime is machine-dependent, typically ~30–120 seconds):

```bash
python -B -W error verify.py
```

`verify.py` separates checks explicitly into (1) exact integer / `Fraction` checks (including exact Euler-vs-reciprocity agreement, exact outward-rounded `Fraction` $U^3$ and influence certificates, exact Sylvester SPD test `512*I - (A A^T)^2 > 0` for the $N=11009$ spine audit, exact rational switching slopes, and deterministic 13-base Miller–Rabin `< 3.317e24` per Sorenson–Webster 2017) and (2) double-precision cross-checks and finite demonstrations (toy ternary CRT check, live 33-bit factoring demo with a heuristic prime sampler, and finite `PARTITION` witnesses).

To rebuild `manuscript.pdf` deterministically with Tectonic 0.17.0 using its default TeXLive 2022.0 bundle (`SOURCE_DATE_EPOCH=1797033600`; SHA-256 `A60AF1C1B977005568663DA5894FAC4E3E87C84ACC0383365A4F550493D5F3B3`, reproducible bit-for-bit on the same TeX bundle):

```bash
SOURCE_DATE_EPOCH=1797033600 tectonic manuscript.tex
```

On Windows PowerShell:

```powershell
$env:SOURCE_DATE_EPOCH="1797033600"; tectonic manuscript.tex
```

## License

Released under [CC BY 4.0](LICENSE).

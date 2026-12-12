# Zero-Premise Binary-Carry U3, Branching-Program, Valid-Balanced-Semiprime AC0[q0], and Cross-Modulus Factoring Bounds for a Total Ordinary BQP Quartic-Residue Language

**Author:** Daniel Fredriksen (Quantyra Inc., ORCID [0009-0002-9123-7435](https://orcid.org/0009-0002-9123-7435)) · [Manuscript](manuscript.pdf) · [LaTeX source](manuscript.tex) · [Prospective Lean plan](lean-certification-plan.md)

## Summary

This standalone preprint package defines an order-independent total ordinary $\mathrm{BQP}$ quartic-residue decision language $L_{H_4}$ on constant-factor split moduli and establishes five zero-premise results:

1. **Canonical character, coset-RSR invariant, Proth certificates, and doubled degree bounds (Theorem 1):** Fixes global conjugation unambiguously on the first octant, proves the exact four-coset RSR invariant $T_{\mathrm{RSR}}(C) = \frac{1}{4}\sum_{D \in G/Q}\rho_D^2$ (with an explicit square-only counterexample), and doubles two-input threshold- and approximate-degree bounds via monomial splitting on deterministic Proth-certified semiprimes (`512b`: `114 / 57 / 466 / 470`; `1024b`: `228 / 114 / 959 / 965`).
2. **Zero-premise single-variable binary-carry $U^3(\mathbb{F}_2^m)$ (Theorem 2):** Proves $\|f_N\|_{U^3(\mathbb{F}_2^m)} = O(m^{1/12} 2^{-m/24})$ directly on the raw binary representation of a single integer $y < N$ (certifying $< 2^{-168}$ at $4096$ bits).
3. **Single-variable total influence, Gram Nečiporuk, and exponential branching programs (Theorem 3):** Proves $I(f_N) = (\frac{1}{2}-o(1))m$ (optimal $2^{\Omega(m^{1/(d-1)})}$ $\mathsf{AC}^0_d$ and $\Omega(m^2)$ Khrapchenko bounds), integer-only Gram-matrix Nečiporuk bounds ($L_{B_2} \ge 227{,}430$ and $\mathrm{BPsize} \ge 60{,}016$ at $4096$ bits), and a simultaneous low-bit-spine spectral bound yielding $2^{\Omega_k(m)}$ lower bounds against fixed read-$k$, syntactic read-$k$ (BRS), and linear-query-time bounded-error branching programs (BSSV).
4. **Valid balanced-semiprime ($y < N$) $\mathsf{AC}^0[q_0]$ separation (Theorem 4):** Proves size $\exp(\Omega_{q_0,d}((\sqrt{n}/\log^4 n)^{1/d}))$ for any $\mathsf{AC}^0[q_0]$ circuit computing $f_N(y)$ on valid balanced split semiprimes with $y < N$ (arbitrary outputs permitted on invalid moduli), via CRT ternary Legendre weight encoding.
5. **Cross-modulus factoring equivalence and many-factor `PARTITION` (Theorem 5):** Proves a randomized polynomial-time reduction from splitting $N = pq$ to black-box queries of $(N, r, y) \mapsto H_{Nr}(y)$ via exact switching-angle detection $t_* = (\theta+\phi)/2$ on Jacobi-positive CRT lifts and continued-fraction reconstruction $\gcd(u^2+v^2, N)$ (live-verified up to $33$-bit $N = 4{,}296{,}409{,}109$), alongside a many-factor `PARTITION` witness justifying the constant-factor $\mathrm{BQP}$ scope.

## Explicit Scope & Non-Claims

- **Ordinary BPP versus BQP remains strictly open.** Every unconditional lower bound targets restricted classical models, not general $\mathrm{P}/\mathrm{poly}$ or $\mathrm{BPP}$; Theorem 5 establishes cross-modulus equivalence with factoring, not an unconditional factoring lower bound.
- **Informal AI-assisted preprint:** Proofs, exposition, and executable checks were developed with AI assistance; this package is **not** Lean-formalized (see [`lean-certification-plan.md`](lean-certification-plan.md)) and has **not** undergone external human peer review.

## Reproducibility

Requires Python 3.10+ (standard library only, zero external packages; runtime ~20 seconds):

```bash
python -B -W error verify.py
```

To rebuild `manuscript.pdf` deterministically with Tectonic 0.17.0:

```bash
SOURCE_DATE_EPOCH=1796688000 tectonic manuscript.tex
```

## License

Released under [CC BY 4.0](LICENSE).

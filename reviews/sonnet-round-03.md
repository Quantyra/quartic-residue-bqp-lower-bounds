# Round-03 review — quartic-residue-bqp-lower-bounds — lens: PROOFS AND QUANTIFIERS (sonnet)

Frozen commit checked: `3b0e9f598bae0ef76c94fd6970faa335a1bb9b90`. It matches `git rev-parse HEAD`.

## Verdict: GO-WITH-NOTES

All six claimed fixes (M1–M5 and the Lean-plan/CITATION alignment) are present in the repository. I found no error in any of them. There are no blockers and no majors. I have two minor items, both disclosure or consistency polish, and a few notes. I could not check the Stucky and BSSV statements against the papers themselves.

## Findings

### BLOCKER
None.

### MAJOR
None.

### MINOR

**m1. The non-effective `X_0` is disclosed only inside the proof of Theorem 5.**
- The proof (`manuscript.tex` ~l.305) now says Stucky's threshold is non-effective. It says this establishes only the *existence* of a worst-case randomized polynomial-time sampler with an absolute constant `X_0` hardwired.
- The Theorem 5(1) statement says "a worst-case randomized polynomial-time algorithm recovers `{p,q}`… (unconditionally using Stucky…)".
- Neither the README summary nor the §6 scope list repeats the caveat. The README says "provable narrow-sector Gaussian-prime sampling".
- The inference is correct, since a hardwired constant is still polynomial time. But a reader of the abstract or README could take the algorithm to be constructive.
- Suggested fix: add "(existence-only; the Stucky threshold is non-effective)" to the Theorem 5(1) statement or to Scope item 2.

**m2. Equation (t-star) keeps a case split that the M2 fix makes vacuous.**
- The first case still reads `α+β ≤ π/4`, but the M2 argument now excludes `α+β = π/4`.
- Both branches give correct values, so this is harmless. Use `<` and `≥` or `>` to match the strict `φ<π/4` argument.

### NOTE

**n1. M1, Stucky normalization (checked for internal consistency only).**
- The sector `(φ, φ+δ] ⊂ (0, π/4)` has full width `δ = arctan(hi) − arctan(lo) ∈ [w/2, w]`. The derivative bound `1/(1+z²) ∈ [1/2, 1]` on `[0,1]` is correct.
- Ideals are counted with angle taken mod `π/2`, which matches the Hecke characters `e^{4ikθ}`. A prime ideal `(π)` has angle α, and its conjugate `(π̄)` has angle `π/2−α`, which lies in `(π/4, π/2)`. So each split prime is counted exactly once in `(0, π/4)`.
- The density is `δ/(π/2) = 2δ/π`, which matches `ψ ~ 2δx^ϑ/π`.
- The `[7/4, 9/4]·δx/π` window is `(1 ± 1/8)` times the main term `2δx/π`, so it is valid for large `x`.
- The annulus bound is correct: `7/4 − 9/8 = 5/8`, giving `5δX/(8π)`.
- The side conditions all follow from `X ≥ (8/w)^4`:
  - `δX ≥ (w/2)X ≥ 4X^{3/4}`.
  - `δ(X/2) ≥ (w/4)X ≥ 2X^{3/4} > (X/2)^{3/4}`.
  - `7/10 + 1/20 = 3/4`.
- The sheared-box sampler also checks out:
  - Every point of `R_lat` has `u ≥ u_0`, because `v < u` forces `u > √X/2`.
  - `j ≤ J` holds.
  - The sample space is `Θ(wX)`.
  - The per-trial success probability is `Ω(1/log X)`.
- What I could not confirm without the paper text:
  - Theorem 1.1 allows `ϑ = 1`. The manuscript says only `ϑ > 7/10`.
  - The `o(1)` is uniform in both `φ` and `δ`. The manuscript argues uniformity in `φ` explicitly, and uniformity in `δ` through the hypothesis `δx^ϑ ≥ x^{7/10+ε}`.
  - The "full width `δ`" convention matches Stucky's own text.
- I recommend a human cross-check of these three points against Stucky's Theorem 1.1.

**n2. M2 is correct.**
- `φ = min(α+β, π/2−α−β) = π/4` iff `α+β = π/4`. That would make `z = x(1+i)` and `N = 2x²`, which is impossible for odd `N`.
- Hence `0 < θ < φ < π/4`.
- `θ+φ ≤ π/2 − 2β < π/2`.
- The three-regime comparison of the sum branches versus `min(|t−θ|, |t−φ|)` holds.
- `t_*` evaluates to `α` or `π/4 − β`.
- The no-coincidence argument for `t_*` is sound: `(a−b)/(a+b)` is in lowest terms with odd entries, and matching it would force `r = 2(a²+b²)`, which is even.
- The Legendre continued-fraction step is sound: `1/(16N) < 1/(2u²)` since `u² < 2N`.

**n3. M3 is correct and consistent across files.**
- `497.673² = 247,678.4149…`, so `I > 497.673` gives `I² > 247,678.41`.
- `L_DM` is an integer leaf count, so `L_DM ≥ 247,679`.
- The Khrapchenko step is valid: `|E| = 2^{m−1}I`, `|A||B| ≤ 2^{2m−2}`, so `L ≥ I²`. This applies on the full cube `F_2^m`, because `M < N`.
- `README.md`, `.zenodo.json` and the abstract all say `247,679`.
- `verify.py:823` asserts `I1024_q > 497673/1000` and `K1024_q > 247678`. The code defines `K = I²` exactly (`verify.py:471`).
- The `K > 247678` assertion is weaker than the manuscript's `247,678.41` but suffices for integrality. For literal parity you could assert `K > Fraction(24767841, 100)`. This is cosmetic.

**n4. M4 is correct.**
- The BSSV parameter is now `k_B(C) ≥ 8`, kept separate from the syntactic read-`k`.
- The base error `≤ 1/3` is stated explicitly.
- Hoeffding gives `exp(−2T(1/6)²) = exp(−T/18)`. With `T_amp ≥ 20 ln(160k_B) + 1` this is `< 1/(160k_B)`.
- The size blowup is at most `T_amp²`, since the tally is at most `T(T+1)/2` states.
- The length bound `(20C+1)T_amp ℓ ≤ (k_B−2)ℓ` is satisfiable because `T_amp = O(log k_B)`.
- BSSV hypotheses:
  - `η = 2^{−50k_B} ≤ 2^{−40k_B−8}` holds.
  - `γ = η^{2k_B²}/2` is a constant fixed before `t`, so there is no circularity.
- The bias chain `|1_Uᵀ A_t 1_V| / (|U||V|) ≤ 2^{−s/4}/√(αβ) ≤ 4·2^{−(1/4−√η)s + B_log r}` is algebraically right. It yields `B_log·r ≥ s/8 − log₂5`.
- I did not check the stated form of BSSV Cor. 5.4 (the parameter ranges and the `9/10` agreement) against the source.

**n5. M5 is correct.**
- The `h=0` term has `|ŵ(0)| = L_j`, which cancels the `1/L_j`.
- The `ℓ1`-norm of the 4-term expansion is `(1/√2)²·4 = 2`.
- The pure multiplicative Weil bound gives `√p·√q = √N` for the two-root sum (`d−1 = 1` per prime). Dividing by `N` gives `2/√N`.
- The polynomials `u(u+Δ)^e` with `e ∈ {1,3}` have two distinct roots mod `p` and mod `q`, because `Δ = 2^j` is a unit. They are not fourth powers, so the hypotheses of Fu–Wan Thm 4.5 hold.
- The `h ≠ 0` parts (including partial `p | h`) are covered by the `2√p` per-prime mixed bound, since `√p ≤ 2√p`.
- The constants `1/2[2/√N + 8√N/L_j·(…) + 4/min(p,q) + 4/L_j]` match eq. (inf-j) and `verify.py:445-471`.
- In `verify.py`, clipping negative per-bit contributions at 0 is valid because `Inf_j ≥ 0`.

**n6. The Nečiporuk numbers are consistent.**
- `315 × 722 = 227,430`, with `4^{2r−1} ≥ s` first holding at `r = 722`. This matches the `1 << (4r−2)` loop.
- `341 × 176 = 60,016`, with `(r+2)^{2r+1}` first reaching `2^{2631}` at `r = 176`. Roughly, `178^{353} ≈ 2^{2639}` and `177^{351} ≈ 2^{2622}`.
- `Y = (2d)²·2^d·8192² + 8d` matches `E_b(2d)·X/√N`, using `2n = 8192`.
- The Lean plan now lists `L_DM ≥ I²`, `4^{2r−1}` and `(r+2)^{2r+1}` as in-scope obligations.

**n7. Cross-file metadata is consistent.**
- Numeric claims match across the abstract, README, `.zenodo.json` and `verify.py`: `114/57/466/470`, `228/114/959/965`, `2^{−168.89}`, `227,430`, `60,016` and `247,679`.
- `65537·65557 = 4,296,409,109`. It is a 33-bit number with both primes `≡ 1 mod 4`.
- "Strictly open" appears in the abstract, README, and `CITATION.cff` `message` and `notes`, and it is present in `.zenodo.json` as well.
- Version `0.9.0-draft` and date `2026-12-12` agree across files.
- The `.zenodo.json` DOIs match the bibliography entries for Fu–Wan, Stucky and Sorenson–Webster.
- Suggestion: add a line in the Lean plan's Theorem 5 item, or in its stop conditions, noting that the non-effective `X_0` and the `[7/4, 9/4]` uniformity are part of the Stucky import.

## Verification scope

**Done**
- Read the full `manuscript.tex`, `README.md`, `CITATION.cff`, `.zenodo.json` and `lean-certification-plan.md`.
- Read the relevant parts of `verify.py`: the influence and Khrapchenko certificate, the Gram–Nečiporuk integer certificate, and the assertions at ~l.790–830.
- Re-derived by hand:
  - The Stucky annulus and sampler algebra.
  - The `θ, φ, t_*` angle analysis and the `φ < π/4` justification.
  - The `h=0` Weil term and the Inf-j constants.
  - The Khrapchenko edge count.
  - The `I² > 247,678.41` arithmetic and integrality.
  - The `T_amp` Hoeffding constants.
  - The BSSV instantiation and bias inequality.
  - The spine Markov and union-bound exponents.
  - The `315 × 722` and `341 × 176` Nečiporuk totals.
  - The MinAngle-GF perturbation bounds.
- Cross-checked metadata and numbers across all files.

**Not done**
- I did not execute `verify.py`, because the task was read-only with no command execution. I did not build the PDF either.
- I did not open `reviews/`, to keep this review independent.
- I did not read all 942 lines of `verify.py`. In particular I did not audit the Theorem 1, 2 and 4 checks.
- I did not re-audit proofs that were unchanged since Round-02. I re-read Theorem 4, the Theorem 1 degree bounds and the Theorem 2 Weil constants only for consistency with the revisions.

**Limitations**
- Stucky Thm 1.1, Fu–Wan Thms 4.5 and 4.6, BSSV Cor. 5.4 and BRS Thm 1 were evaluated only as the manuscript states them. I did not compare them with the original papers.
- The uniformity of Stucky's asymptotic in `(φ, δ)`, and its validity at `ϑ = 1`, rests on the manuscript's reading of the theorem (see n1).

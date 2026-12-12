I'll verify the frozen preprint against Stucky's Theorem 1.1 and the cited primary sources, reading only the package files you named and published literature.

The package layout is small. Next I’ll read the Stucky derivation and the citation wrappers, then check them against the published theorem.

# Round-03 review — quartic-residue-bqp-lower-bounds — lens: ADVERSARIAL SCOPE AND PRIMARY LITERATURE (grok)

## Verdict: GO-WITH-NOTES

The Stucky annulus derivation on the frozen text is faithful to Theorem 1.1 in the full-width convention. The scale \(X=\lceil(8/w)^4\rceil\), the band \([7/4,9/4]\cdot\delta x/\pi\), and the subtraction \(5\delta X/(8\pi)\) match the published main term. No new citation, attribution, or scope defect showed up in the Stucky passage or in the wrappers.

## Findings

No BLOCKER, MAJOR, or MINOR findings.

### NOTE

- **Theorem 1.1 matches the full-width convention used in the proof.** Stucky, arXiv:2008.11325v2 (25 Jan 2021), defines
  \[
  \psi(x,y;\varphi,\delta)=\sum_{\substack{x-y<N\mathfrak{a}\le x\\ \varphi<\arg\mathfrak{a}\le\varphi+\delta}}\Lambda(\mathfrak{a})
  \]
  with \(0<\delta\le\pi/2\) and \(\arg\) modulo \(\pi/2\). Theorem 1.1 states: for every \(\varepsilon>0\), every \(\varphi\in\mathbb{R}\), \(x\) sufficiently large, \(\theta>7/10\), and \(\delta x^\theta\ge x^{7/10+\varepsilon}\),
  \[
  \psi(x,x^\theta,\varphi,\delta)\sim\frac{2\delta x^\theta}{\pi}.
  \]
  The sector is the half-open interval \((\varphi,\varphi+\delta]\) of full width \(\delta\), with radii \(\sqrt{x-x^\theta}\) and \(\sqrt{x}\). Bibliographic record: Joshua Stucky, Q. J. Math. 72 (2021), no. 4, 1357–1377, DOI `10.1093/qmath/haab009`. The manuscript’s \(\varphi:=\arctan(\mathrm{lo})\), \(\delta:=\arctan(\mathrm{hi})-\arctan(\mathrm{lo})\), target \((\varphi,\varphi+\delta]\subseteq(0,\pi/4)\), and main term \(2\delta x^\vartheta/\pi\) agree with that statement. The old half-width interval \([\varphi-\delta,\varphi+\delta]\) is gone.

- **The \(\varepsilon=1/20\) specialization and the annulus arithmetic are valid corollaries, not misquotes.** For \(\vartheta=1\), \(7/10+1/20=3/4\), so Stucky’s hypothesis is \(\delta x\ge x^{3/4}\). On \([0,1]\), \(\frac{d}{dz}\arctan z\in[1/2,1]\), hence \(\delta\in[w/2,w]\) (the derivative image on \((0,1)\) is the open interval; the proof only uses \(\delta\ge w/2\)). The choice \(X\ge(8/w)^4\) gives
  \[
  \delta X\ge\frac{w}{2}X\ge 4X^{3/4}>X^{3/4},\qquad
  \delta\cdot\frac{X}{2}\ge\frac{w}{4}X\ge 2X^{3/4}>\Bigl(\frac{X}{2}\Bigr)^{3/4}.
  \]
  Both disc sectors meet the hypothesis once \(x\ge X_0/2\). The main term is \(2\delta x/\pi\), so the band \([7/4,9/4]\cdot\delta x/\pi\) is the \(\pm 1/8\) relative neighborhood of that main term. Subtracting the upper bound at \(X/2\) from the lower bound at \(X\) yields
  \[
  \frac74-\frac98=\frac58,\qquad
  \psi(X,X;\varphi,\delta)-\psi(X/2,X/2;\varphi,\delta)\ge\frac{5\delta X}{8\pi}.
  \]
  Windows nest: the difference is the norm annulus \(X/2<N\mathfrak{a}\le X\), which is the region written for \(R_{\mathrm{lat}}\). Boundary rays and prime-power ideals are \(O(\sqrt{X}\log X)=o(\delta X)\) under \(\delta X\ge 4X^{3/4}\). Dividing the remaining prime-ideal weight by \(\log X\) is the correct lower bound because each prime ideal in \((X/2,X]\) contributes \(\Lambda(\mathfrak{p})=\log N\mathfrak{p}\le\log X\). Inert ideals sit at argument \(0\) modulo \(\pi/2\), outside \((0,\pi/4)\). One first-octant generator \(u+iv\) corresponds to one ideal, so there is no factor-of-four associate overcount. The sheared power-of-two box has size \(\Theta(wX)=\Theta(\delta X)\) and covers \(R_{\mathrm{lat}}\), so the hit probability is \(\Omega(1/\log X)\).

- **Non-effectivity is stated where the constant is introduced.** Stucky gives only \(x\) sufficiently large. The proof’s absolute \(X_0>0\), depending only on \(\varepsilon=1/20\) and uniform in \(\varphi\), is an existence claim. The sentence that attributes that uniformity to “Hecke \(L\)-function explicit-formula error terms” and \(|e^{-4ik\varphi}|=1\) describes the method loosely: the argument in arXiv v2 is Heath-Brown’s identity in \(\mathbb{Z}[i]\), a Hecke Fourier expansion, and large-value estimates. Those estimates are uniform in \(\varphi\) because \(|\lambda^m|=1\) and the Fourier-coefficient bounds depend on \(\delta\), not on the base angle. The mathematical claim matches Theorem 1.1; the method label is the loose part. README, `.zenodo.json`, and `lean-certification-plan.md` still describe an existential sampler from two applications of Theorem 1.1 (the two full-disc sectors), and they keep the BPP-versus-BQP, non-Lean, and non-peer-reviewed limits.

- **Symbol reuse is unambiguous in context.** Inside the same proof, \(\delta\) is defined again as Stucky’s angular width, while Theorem 5(2) sets \(\delta:=1/(8W)\). Part (2) then writes \(\gamma_i:=\delta w_i\in(0,1/8]\), which is the partition scale. The sector base \(\varphi=\arctan(\mathrm{lo})\) is likewise reused for the representation angle \(\phi\). The two bindings do not overlap in a way that changes the inequalities.

- **Wrappers and the executable sampler do not over-claim the theorem.** `verify.py` labels the running sampler as heuristic (\(u=\Theta(1/w)\), norm \(O(1/w^2)\)) and states that the proved Stucky scale is \(X=\Theta(1/w^4)\). `.zenodo.json` says the annulus comes from subtracting two full-disc sector counts. `CITATION.cff` marks the work unpublished and repeats the BPP-versus-BQP and non-Lean limits. Stucky’s journal DOI and arXiv DOI are the related identifiers `10.1093/qmath/haab009` and `10.48550/arXiv.2008.11325`.

- **Adjacent citations checked while scanning for a new attribution error.** Fu–Wan, Q. J. Math. 65 (2014), no. 4, 1195–1211, DOI `10.1093/qmath/hau012`, arXiv:1303.3650; the 2025 arXiv note corrects the trace hypothesis in Theorem 4.6, which is what the Lean plan’s “corrected Theorems 4.5–4.6” is pointing at. The body cites Theorem 4.5 for the completed multiplicative Weil bound. Sorenson–Webster, Math. Comp. 86 (2017), no. 304, 985–1003: Theorem 1.1 gives \(\psi_{13}=3317044064679887385961981\). The manuscript’s printed \(3.317\times 10^{24}\) is that constant rounded down; `verify.py` uses the exact integer. The 13-base test is the \(\psi_{13}\) clause of that theorem, not a mis-count of the twelve-base title.

## Verification scope

### Done

- Read `manuscript.tex` (abstract, scope section, Theorem 5 and its proof, remark, bibliography), `README.md`, `CITATION.cff`, `.zenodo.json`, `lean-certification-plan.md`, and the header plus Theorem 5 sampler docstrings in `verify.py`.
- Checked Stucky’s definition of \(\psi\), the sector \((\varphi,\varphi+\delta]\), the coefficient \(2\delta/\pi\), the hypotheses \(\theta>7/10\) and \(\delta x^\theta\ge x^{7/10+\varepsilon}\), and the \(\theta=1\) disc case, against arXiv:2008.11325v2.
- Recomputed \(7/10+1/20=3/4\), the inequalities coming from \(X\ge(8/w)^4\) at both \(X\) and \(X/2\), and \((7/4-9/8)=5/8\).
- Checked that the norm windows nest, that the boundary and prime-power errors are \(o(\delta X)\), and that the first-octant ideal-to-generator step does not multiply by four.
- Checked Stucky, Fu–Wan, and Sorenson–Webster bibliographic identities against the journal and arXiv records.
- Checked scope language across the manuscript, README, `CITATION.cff`, `.zenodo.json`, and the Lean plan.

### Not done

- Did not open `reviews/`, did not run a shell or `verify.py`, and did not fetch any `github.com/Quantyra/...` URL.
- Did not re-derive Theorems 1–4 or the switching-angle and `PARTITION` geometry beyond the Stucky sampler they call.
- Did not compare a journal page image with arXiv v2.

### Limitations

- The paywalled QJM PDF was not opened. The theorem text used here is arXiv:2008.11325v2 (25 Jan 2021), the author version immediately before publication (journal version received in revised form 6 Jan 2021, published 15 Feb 2021). Volume, issue, pages, and DOI match the Oxford record, and that arXiv text already uses full width \(\delta\) on \((\varphi,\varphi+\delta]\).
- Shell use was out of bounds, so this is a reading of the frozen tree, not a `git show` of `3b0e9f598bae0ef76c94fd6970faa335a1bb9b90`.

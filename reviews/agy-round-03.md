# Round-03 review — quartic-residue-bqp-lower-bounds — lens: EXECUTION, REPRODUCIBILITY, AND PACKAGING HYGIENE (agy-gemini)

## Verdict: GO

All five Round-03 verification gates passed without a single error, warning, byte-hygiene defect, secret/path leak, or cross-file metadata discrepancy on frozen commit `3b0e9f598bae0ef76c94fd6970faa335a1bb9b90`.

## Findings

No blocking, minor, or hygiene defects were found. All required checks passed cleanly:

1. **Git freeze and working-tree integrity — PASS**
   - `git rev-parse HEAD` returned `3b0e9f598bae0ef76c94fd6970faa335a1bb9b90` (exact match to target commit).
   - `git status --short` returned only `?? reviews/` both before and after running `verify.py` (zero tracked modifications; zero stray files or `__pycache__`).
   - Tracked manifest (`git ls-files`, 10 files): `.gitattributes`, `.gitignore`, `.zenodo.json`, `CITATION.cff`, `LICENSE`, `README.md`, `lean-certification-plan.md`, `manuscript.pdf`, `manuscript.tex`, `verify.py`.

2. **Strict `verify.py` execution & numeric reconciliation — PASS**
   - Command: `python -u -B -W error verify.py` directly inside the repository (`Python 3.14.10`, standard library only).
   - Exit code: `0` (zero warnings under `-W error`).
   - Runtime: `66.893 s` internal (`time.perf_counter()`), `68.017 s` (`68016 ms`) wall-clock (within the `README.md` ~30–120 s range).
   - `__pycache__` absent (`Test-Path '__pycache__' == False`).
   - Exact numeric match against `manuscript.tex`, `README.md`, and `.zenodo.json`:

| Check / Theorem | `verify.py` Observed Output | `manuscript.tex` / `README.md` / `.zenodo.json` | Status |
| :--- | :--- | :--- | :--- |
| Check 1 (Thm 1): canonical $\pi_{85}$ | `(-9, -2)`, Euler === Reciprocity on 4 moduli (`65, 85, 221, 493`), 4-coset RSR `Fraction` PASS | $\pi_{85}=-9-2i$ (Sec. 1.1), 4-coset RSR (Thm 1(1)) | Exact match |
| Check 1 (Thm 1): Proth 512b (`u=510`) | `PTF >= 114`, `rat >= 57`, `approx(Bool/sign 1/3) >= 466/470` | `114 / 57 / 466 / 470` (Thm 1 table, `README.md`, `.zenodo.json`) | Exact match |
| Check 1 (Thm 1): Proth 1024b (`u=1022`) | `PTF >= 228`, `rat >= 114`, `approx(Bool/sign 1/3) >= 959/965` | `228 / 114 / 959 / 965` (Thm 1 table, `README.md`, `.zenodo.json`) | Exact match |
| Check 2 (Thm 2): FWHT $U^3$ (`N=65,85,221,493,1073`) | Exact $U^3 \le \mathrm{RHS}$ on all 5 moduli (`0.82887..0.53619`) | Remark 1 (`N in {65,85,221,493,1073}`) | Exact match |
| Check 2 (Thm 2): Outward-rounded Proth $U^3$ | `512b < 2^{-19.78}`, `1024b < 2^{-41.03}`, `4096b < 2^{-168.89}` (`B_8^{25}*2^{33778}<1`) | `< 2^{-168.89}` at 4096b (Abstract, Thm 2, Remark 1, `README.md`, `.zenodo.json`) | Exact match |
| Check 3 (Thm 3): Influence & Khrapchenko | `512b I > 242.670`; `1024b I > 497.673` (`I^2 > 247,678.41`, `L_DM >= 247,679`) | `I > 497.673`, `I^2 > 247,678.41`, `L_DM >= 247,679` (Abstract, Thm 3(1), `README.md`, `.zenodo.json`) | Exact match |
| Check 3 (Thm 3): 4096b integer Gram Nečiporuk | `L_{B_2} >= 227,430` (`b=13,d=545, s_i > 2^{2884}`), `BPsize >= 60,016` (`b=12,d=672, s_i > 2^{2631}`) | Exact values in Abstract, Thm 3(2), `README.md`, `.zenodo.json` | Exact match |
| Check 3 (Thm 3): Exact SPD spine audit | `N=11009` (`ell=6, s=3`, 20 splits): `2/128` prefixes `< 2^{9/4}` (`512I-(AA^T)^2 > 0`, emp best `4.643`) | Exact values in Remark 2, `README.md` | Exact match |
| Check 4 (Thm 4): Bit-OR & Toy Ternary CRT | Bit-OR `1024/1024` exact (`N=85,221, m_0=10`); toy CRT `12` primes, `81/81` words, codes `[5, 5]` | Exact match to Sec. 4 & `README.md` | Exact match |
| Check 5 (Thm 5): Switching slope $z_*$ | `4,224/4,224` split-prime triples (`<=12` $J^+$ units/triple): 100% PASS; exhaustive `24/24` vs `12/24` (`N=65`), `32/32` vs `16/32` (`N=85`) | Exact values in Remark 2 | Exact match |
| Check 5 (Thm 5): Live factoring & PARTITION | `10/10` factored up to 33b `N=4,296,409,109 -> 65557` (`37` primes / `1,126` calls); YES `0.000161 < 0.000893`, NO `0.008043 > 0.007500` | Exact values in Abstract, Remark 2, `README.md`, `.zenodo.json` | Exact match |

3. **Isolated deterministic Tectonic rebuild — PASS**
   - Engine: `<redacted-local-path>` (`Tectonic 0.17.0`, matching `README.md`).
   - Isolated build directory: `%TEMP%\p026-tectonic-r03-ab61f3220de84d8e94e95e3684ffdf07` (copied `manuscript.tex` only; deleted immediately afterward, verified `Test-Path == False`).
   - Command: `SOURCE_DATE_EPOCH=1797033600` + `tectonic.exe -X compile manuscript.tex --keep-logs`.
   - Exit code: `0` (elapsed `9.670 s`, 2 TeX passes + `xdvipdfmx`; benign Windows stderr notice `Fontconfig error: Cannot load default config file: No such file: (null)` only).
   - Output: `16 pages`, `239,580 bytes`.
   - `manuscript.log` (430 lines): `0` TeX/LaTeX warnings, `0` overfull/underfull hboxes or vboxes, `0` missing characters, `0` undefined references/citations, `0` errors (excluding `Package: infwarerr`).
   - Bit-for-bit SHA-256 verification (4-way exact match):
     - Rebuilt `manuscript.pdf`: `A60AF1C1B977005568663DA5894FAC4E3E87C84ACC0383365A4F550493D5F3B3`
     - Repo `manuscript.pdf`:    `A60AF1C1B977005568663DA5894FAC4E3E87C84ACC0383365A4F550493D5F3B3`
     - `README.md` L30:          `A60AF1C1B977005568663DA5894FAC4E3E87C84ACC0383365A4F550493D5F3B3`
     - Expected target:          `A60AF1C1B977005568663DA5894FAC4E3E87C84ACC0383365A4F550493D5F3B3`

4. **Byte-level encoding, line-ending, mojibake, and leak hygiene — PASS**
   - All 8 requested tracked text files (plus tracked `.gitattributes`, 9 text files total) passed every byte check:

| File | Bytes | Valid UTF-8 | UTF-8 BOM | CRLF / CR | Trailing LF | Mojibake | Leaks | Non-ASCII Inventory |
| :--- | ---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `manuscript.tex` | 75,267 | Yes | 0 | 0 / 0 | Yes | 0 | 0 | Pure ASCII |
| `verify.py` | 39,372 | Yes | 0 | 0 / 0 | Yes | 0 | 0 | `—` (U+2014) ×5 |
| `README.md` | 5,590 | Yes | 0 | 0 / 0 | Yes | 0 | 0 | `·` ×3, `č` ×2, `–` ×4 |
| `CITATION.cff` | 1,273 | Yes | 0 | 0 / 0 | Yes | 0 | 0 | Pure ASCII |
| `.zenodo.json` | 3,562 | Yes | 0 | 0 / 0 | Yes | 0 | 0 | Pure ASCII (valid JSON) |
| `lean-certification-plan.md` | 5,878 | Yes | 0 | 0 / 0 | Yes | 0 | 0 | `ó` ×1, `č` ×2, `–` ×10 |
| `LICENSE` | 163 | Yes | 0 | 0 / 0 | Yes | 0 | 0 | Pure ASCII |
| `.gitignore` | 37 | Yes | 0 | 0 / 0 | Yes | 0 | 0 | Pure ASCII |
| `.gitattributes` (extra) | 32 | Yes | 0 | 0 / 0 | Yes | 0 | 0 | Pure ASCII |

   - Secret & local-path patterns scanned (`<redacted-user>`, `<local-home>`, `<local-home>`, `<token-prefix>`, `<token-prefix>`, `<token-prefix>`, `<token-prefix>`, `QuantyraTools`, `AppData`, plus generic drive/home path regex): `0` matches across all 9 tracked text files.
   - `manuscript.pdf` (`239,580` bytes):
     - Raw byte scan: `0` leaks.
     - Zlib stream scan: `79/79` streams decompressed cleanly (`737,925` total decompressed bytes, `0` non-zlib streams), `0` leaks.
     - Compressed PDF Info metadata (Object Stream 77): `/Title` matches exact title, `/Author` = `Daniel Fredriksen`, `/Creator` = `LaTeX with hyperref`, `/Producer` = `xdvipdfmx (0.1)`, `/CreationDate` = `D:20261212000000-00'00'` (matching `SOURCE_DATE_EPOCH=1797033600` = `2026-12-12T00:00:00Z`).

5. **Cross-file metadata & disclosure harmony — PASS**
   - **Title:** Identical across `manuscript.tex` (`\title` & `pdftitle`), `manuscript.pdf` (`/Title`), `README.md`, `CITATION.cff` (`title` & `preferred-citation.title`), `.zenodo.json`, `verify.py` docstring, and `lean-certification-plan.md`.
   - **Author & affiliation:** `Daniel Fredriksen`, `Quantyra Inc.` consistent across `manuscript.tex`, `manuscript.pdf`, `README.md`, `CITATION.cff`, `.zenodo.json`, and `LICENSE`.
   - **ORCID:** `0009-0002-9123-7435` (`https://orcid.org/0009-0002-9123-7435` in `manuscript.tex`, `README.md`, `CITATION.cff`; bare schema-compliant ID in `.zenodo.json`).
   - **License:** `CC-BY-4.0` / Creative Commons Attribution 4.0 International across `LICENSE`, `README.md`, `CITATION.cff`, and `.zenodo.json`.
   - **Version & Date:** `0.9.0-draft` in both `CITATION.cff` and `.zenodo.json`; release/publication date `2026-12-12` (`December 12, 2026`) aligned with `SOURCE_DATE_EPOCH=1797033600` (`2026-12-12T00:00:00+00:00`) and PDF `/CreationDate` (`D:20261212000000-00'00'`).
   - **`"strictly open"` disclosure:** Explicitly present verbatim (`Ordinary BPP versus BQP remains strictly open` / `ordinary BPP versus BQP remains strictly open`) in `manuscript.tex` (Abstract & Section 6), `README.md`, `CITATION.cff` (`message` & `preferred-citation.notes`), and `.zenodo.json`.
   - **Non-Lean / non-peer-reviewed / AI-assisted disclosures:** Explicitly present and harmonious across `manuscript.tex` (Abstract & Section 6), `README.md`, `CITATION.cff`, `.zenodo.json`, and `lean-certification-plan.md` ("Formal coverage is currently zero. Nothing in this repository is Lean-verified").
   - **Related identifiers:** All 4 DOIs in `.zenodo.json` (`10.48550/arXiv.1303.3650`, `10.48550/arXiv.2008.11325`, `10.1093/qmath/haab009`, `10.48550/arXiv.1509.00864`) match exact bibliography entries in `manuscript.tex`.

## Verification scope

- **Repository audited (strictly read-only):** `<redacted-local-path>` at frozen commit `3b0e9f598bae0ef76c94fd6970faa335a1bb9b90`.
- **Commands & tools executed:**
  - `git rev-parse HEAD`, `git status --short`, `git ls-files`, PowerShell `Get-FileHash -Algorithm SHA256`.
  - `python -u -B -W error verify.py` (`Python 3.14.10`, zero external dependencies).
  - Isolated `%TEMP%` rebuild with `<redacted-local-path> -X compile manuscript.tex --keep-logs` (`Tectonic 0.17.0`, `SOURCE_DATE_EPOCH=1797033600`) followed by log inspection and cleanup.
  - Custom Python byte/UTF-8/BOM/CRLF/mojibake/leak audit across all 9 tracked text files and all 79 zlib-decompressed streams plus raw bytes and compressed PDF Info objects of `manuscript.pdf`.
  - Full read-through of `manuscript.tex`, `verify.py`, `README.md`, `CITATION.cff`, `.zenodo.json`, `lean-certification-plan.md`, `LICENSE`, `.gitignore`, and `.gitattributes` for numeric and metadata cross-checks.
- **Out of scope for Lens 3:** Deep mathematical proof refereeing (covered by other review lenses); external network link/DOI resolution; Lean 4 formalization execution (formal coverage is explicitly zero).

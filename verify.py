r"""
Self-contained verification script for:
  "Zero-Premise Binary-Carry U3, Branching-Program, Valid-Balanced-Semiprime AC0[q0],
   and Cross-Modulus Factoring Bounds for a Total Ordinary BQP Quartic-Residue Language"

Pure Python 3 standard library only (zero external packages).
Run with:
    python -B -W error verify.py

Checks performed (categorized by arithmetic exactness):

1. Exact integer and rational (Fraction) checks:
   - Theorem 1: Exact canonical orientation pi_85 == (-9, -2) (factor-order independent),
     exact agreement of Gaussian Euclidean quartic reciprocity with local Euler symbols on
     all units of N in {65, 85, 221, 493}, exact 50/50 balance on Z_N^*, exact fiber law
     H_N(x^2) = (x/N), exact Fraction verification of the 4-coset RSR invariant
     T_RSR(C) = (1/4) sum rho_D^2 on random predictors and the square-only counterexample
     (T_RSR = 1, 0% non-square accuracy); deterministic Proth primality certificates
     (with distinctness & balancedness checks) at 512b, 1024b, and 4096b; exact integer
     monomial-splitting degree bounds at 512b (114/57/466/470) and 1024b (228/114/959/965).
   - Theorem 2: Exact integer FWHT + Fraction verification of the subgroup U^3 inequality
     on N in {65, 85, 221, 493, 1073} (with exact expected random-sign 8th moment); exact
     outward-rounded Fraction certificate proving ||f_N||_{U^3(F_2^{4095})} < 2^{-168.89}
     on the Proth 4096b semiprime (B_8^{25} * 2^{33778} < 1).
   - Theorem 3: Exact outward-rounded Fraction certificate proving single-variable total
     influence I(f_N) > 497.673 and Khrapchenko L_DM >= 247,679 at 1024b (and I > 242.67
     at 512b); exact integer Gram-matrix Neciporuk certificates at 4096b (L_{B_2} >= 227,430
     with s_lb > 2^{2884} at b=13, d=545; BPsize >= 60,016 with s_lb > 2^{2631} at b=12, d=672);
     exact Fraction Sylvester positive-definiteness test (512*I - (A A^T)^2 > 0) certifying
     EXACTLY 2/128 good prefixes on N = 11009 (ell=6, s=3, all 20 complementary 3-vs-3 splits).
   - Theorem 4: Exact zero-overlap bit-OR projection (N=85 h=8, N=221 h=24, 1024/1024 words)
     and toy 2-group ternary CRT encoding & quadratic reciprocity check (12 primes, 81/81 words,
     5/5 distinct Legendre codes per group).
   - Theorem 5: Exhaustive Jacobi-positive CRT agreement tables on N=65 and N=85 (24/24 vs 12/24
     and 32/32 vs 16/32); exact rational switching-slope comparison across 4,224 split-prime
     triples (testing up to 12 Jacobi-positive units per triple); deterministic 13-base
     Miller-Rabin primality (certified < 3.317e24 via Sorenson-Webster 2017, Thm. 1.1) throughout live factoring;
     outward-rounded rational arctan Taylor interval certificates for the PARTITION witnesses.

2. Double-precision cross-checks & finite demonstrations:
   - Polya-Vinogradov constant & single-prime Weil character-sum checks;
   - Exact Fraction all-bit influences on small balanced semiprimes N in {493, 1073, 3233, 11009};
   - Live seeded black-box sign-oracle factoring (heuristic norm scale u = Theta(1/w)) of
     10/10 balanced semiprimes up to 33-bit N = 65537 * 65557 = 4,296,409,109.
"""

import math
import time
from fractions import Fraction
from itertools import combinations, product
from random import Random


# =============================================================================
# PART 1: NUMBER THEORY, CANONICAL GAUSSIAN QUARTIC RECIPROCITY, & PROTH CERTS
# =============================================================================

# Sorenson-Webster proven deterministic threshold for the first 13 prime bases:
MR_13_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41)
MR_13_LIMIT = 3317044064679887385961981


def jacobi_symbol(a, n):
    assert n > 0 and (n & 1) == 1
    a %= n
    res = 1
    while a != 0:
        while (a & 1) == 0:
            a >>= 1
            if (n & 7) in (3, 5):
                res = -res
        a, n = n, a
        if (a & 3) == 3 and (n & 3) == 3:
            res = -res
        a %= n
    return res if n == 1 else 0


def is_prime_small(n):
    if n < 2:
        return False
    if n in (2, 3):
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    d = 5
    while d * d <= n:
        if n % d == 0 or n % (d + 2) == 0:
            return False
        d += 6
    return True


def is_prime_mr_13(n):
    """Deterministic primality test for all n < 3,317,044,064,679,887,385,961,981 (first 13 prime bases)."""
    assert n < MR_13_LIMIT, f"Candidate {n} exceeds proven 13-base deterministic Miller-Rabin limit"
    if n < 2:
        return False
    for pr in MR_13_BASES:
        if n == pr:
            return True
        if n % pr == 0:
            return False
    d, s = n - 1, 0
    while (d & 1) == 0:
        d >>= 1
        s += 1
    for a in MR_13_BASES:
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def verify_proth_prime(s, j):
    """Deterministic Proth primality certificate for P = (3*2^{s-2} + j)*2^s + 1 (base a = 3)."""
    k = 3 * (1 << (s - 2)) + j
    assert (k & 1) == 1 and 0 < k < (1 << s)
    P = k * (1 << s) + 1
    assert (P & 3) == 1
    assert pow(3, (P - 1) >> 1, P) == P - 1
    return P


def assert_distinct_balanced_split_semiprime(p, q):
    assert p != q and (p & 3) == 1 and (q & 3) == 1
    N = p * q
    # Balancedness: sqrt(N)/2 <= p, q <= 2*sqrt(N) <=> N <= 4*p^2 and p^2 <= 4*N (and same for q)
    assert N <= 4 * p * p and p * p <= 4 * N
    assert N <= 4 * q * q and q * q <= 4 * N
    return N


def gauss_norm(z):
    return z[0] * z[0] + z[1] * z[1]


def gauss_mul(z1, z2):
    return (z1[0] * z2[0] - z1[1] * z2[1], z1[0] * z2[1] + z1[1] * z2[0])


def gauss_rem(a, b):
    nb = gauss_norm(b)
    re = a[0] * b[0] + a[1] * b[1]
    im = a[1] * b[0] - a[0] * b[1]
    q0 = (2 * re + nb) // (2 * nb) if re >= 0 else -((-2 * re + nb) // (2 * nb))
    q1 = (2 * im + nb) // (2 * nb) if im >= 0 else -((-2 * im + nb) // (2 * nb))
    return (a[0] - (q0 * b[0] - q1 * b[1]), a[1] - (q0 * b[1] + q1 * b[0]))


def make_primary(z):
    a, b = z
    for k in range(4):
        if (a & 1) == 1 and (b & 1) == 0 and ((a + b) & 3) == 1:
            return (a, b), k
        a, b = b, -a
    raise RuntimeError(f"Not odd Gaussian integer: {z}")


def quartic_jacobi_gaussian(alpha, pi):
    """Exact Gaussian Euclidean quartic reciprocity symbol (alpha / pi)_4 in {0, 1, i, -1, -i}."""
    pi, _ = make_primary(pi)
    res_pow = 0
    a = gauss_rem(alpha, pi)
    while True:
        if a == (0, 0):
            return 0
        k_1pi = 0
        while ((a[0] + a[1]) & 1) == 0:
            a = ((a[0] + a[1]) // 2, (a[1] - a[0]) // 2)
            k_1pi += 1
        if k_1pi:
            p0, p1 = pi
            exp_1pi = ((p0 - p1 - 1 - p1 * p1) // 4) & 3
            res_pow = (res_pow + k_1pi * exp_1pi) & 3
        a_prim, u = make_primary(a)
        if u:
            exp_i = ((gauss_norm(pi) - 1) // 4) & 3
            res_pow = (res_pow + u * exp_i) & 3
        if a_prim == (1, 0):
            return (1, 1j, -1, -1j)[res_pow]
        if (((gauss_norm(a_prim) - 1) // 4) & 1) and (((gauss_norm(pi) - 1) // 4) & 1):
            res_pow = (res_pow + 2) & 3
        a = gauss_rem(pi, a_prim)
        pi = a_prim


def cornacchia_gaussian_prime(p):
    """
    Finite-demonstration Cornacchia helper returning unique first-octant (a, b) with
    a > b > 0, a^2+b^2=p. Uses sequential search for sqrt(-1) mod p on small primes;
    note Section 1's asymptotic BQP algorithm uses randomized nonresidue search.
    """
    e = (p - 1) >> 2
    r = 0
    for a in range(2, p):
        cand = pow(a, e, p)
        if (cand * cand) % p == p - 1:
            r = cand
            break
    if r > p - r:
        r = p - r
    x, y = p, r
    lim = math.isqrt(p)
    while y > lim:
        x, y = y, x % y
    b = math.isqrt(p - y * y)
    assert y * y + b * b == p
    return (max(y, b), min(y, b))


def canonical_constant_factor_pi(factors):
    """
    Order-independent canonical primary Gaussian factor of N = prod(factors) for k in {2, 3}
    distinct split primes p_i === 1 (mod 4). Returns (primary_pi, min_slope_Fraction, prime_factors_used).
    """
    oct_primes = [cornacchia_gaussian_prime(r) for r in sorted(factors)]
    k = len(oct_primes)
    best_oct = None
    best_slope = None
    best_local = None
    for signs in product((1, -1), repeat=k - 1):
        xr, yr = oct_primes[0]
        local_list = [oct_primes[0]]
        for (a, b), sg in zip(oct_primes[1:], signs):
            bb = b if sg == 1 else -b
            local_list.append((a, bb))
            xr, yr = xr * a - yr * bb, xr * bb + yr * a
        # Map (xr, yr) into first octant (X > Y > 0) recording whether conjugation was used:
        # Note: if |xr| >= |yr| and xr*yr > 0 -> unit rotation only; if xr*yr < 0 -> conjugate + unit rotation.
        # If |yr| > |xr|: multiplying by i maps (xr, yr) -> (-yr, xr); check parity of flips!
        # More cleanly: check directly whether (xr, yr) or (xr, -yr) is an associate of (X, Y)!
        X, Y = max(abs(xr), abs(yr)), min(abs(xr), abs(yr))
        slope = Fraction(Y, X)
        if best_slope is None or slope < best_slope:
            best_slope = slope
            best_oct = (X, Y)
            # Determine if (X, Y) is an associate of (xr, yr) or its conjugate (xr, -yr):
            is_assoc = any(
                gauss_mul((xr, yr), u) == (X, Y)
                for u in ((1, 0), (-1, 0), (0, 1), (0, -1))
            )
            if is_assoc:
                best_local = local_list
            else:
                best_local = [(a, -b) for (a, b) in local_list]
    X, Y = best_oct
    prim, _ = make_primary((X, Y))
    return prim, best_slope, best_local


def euler_quartic_mod_p(y, pi_p):
    """Exact local quartic symbol (y / pi_p)_4 via Euler's criterion in Z[i]/(pi_p)."""
    p = gauss_norm(pi_p)
    a, b = pi_p
    # In Z[i]/(a + b i), a + b i === 0 => i === -a * b^{-1} (mod p)
    i_mod_p = (-a * pow(b, -1, p)) % p
    val = pow(y, (p - 1) >> 2, p)
    if val == 1:
        return 1
    if val == p - 1:
        return -1
    if val == i_mod_p:
        return 1j
    if val == (p - i_mod_p) % p:
        return -1j
    raise RuntimeError(val)


def eval_H_N(y, N, pi_N):
    if math.gcd(y, N) != 1:
        return 0
    qj = quartic_jacobi_gaussian((y, 0), pi_N)
    return int(round(qj.real + qj.imag))


def is_spd_exact_fraction(mat_int):
    """
    Exact Sylvester's criterion in Fraction arithmetic for an n x n symmetric integer matrix:
    returns True iff all leading principal minors (and Gaussian elimination pivots) are strictly positive.
    """
    n = len(mat_int)
    A = [[Fraction(v) for v in row] for row in mat_int]
    for k in range(n):
        piv = A[k][k]
        if piv <= 0:
            return False
        for i in range(k + 1, n):
            factor = A[i][k] / piv
            for j in range(k + 1, n):
                A[i][j] -= factor * A[k][j]
    return True


def exact_op_norm_lt_2_to_9_4(mat_pm1):
    """
    Exact integer/rational test for ||A||_op < 2^{9/4} on an 8x8 matrix A:
      ||A||_op < 2^{9/4} <=> ||A A^T||_op^2 < 512 <=> 512*I - (A A^T)^2 is strictly positive definite!
    """
    n = len(mat_pm1)
    # G = A A^T (integer symmetric)
    G = [[sum(mat_pm1[i][k] * mat_pm1[j][k] for k in range(n)) for j in range(n)] for i in range(n)]
    # G2 = G^2
    G2 = [[sum(G[i][k] * G[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
    M = [[(512 if i == j else 0) - G2[i][j] for j in range(n)] for i in range(n)]
    return is_spd_exact_fraction(M)


def power_iter_op_norm(M_rows, n_iter=25):
    """Empirical double-precision estimate of ||M||_op = sqrt(lambda_max(M^T M)) (for reporting only)."""
    M = len(M_rows)
    rng = Random(262)
    v = [rng.uniform(-1.0, 1.0) for _ in range(M)]
    nv = math.sqrt(sum(x * x for x in v))
    v = [x / nv for x in v]
    lam = 0.0
    for _ in range(n_iter):
        w = [sum(M_rows[i][j] * v[j] for j in range(M)) for i in range(M)]
        u = [sum(M_rows[i][j] * w[i] for i in range(M)) for j in range(M)]
        nu = math.sqrt(sum(x * x for x in u))
        if nu == 0.0:
            return 0.0
        lam = math.sqrt(nu)
        v = [x / nu for x in u]
    return lam


def exact_u3_f2_pow8_fraction(arr):
    """Exact integer FWHT + exact Fraction Gowers ||f||_{U^3(F_2^m)}^8."""
    M = len(arr)
    tot = 0
    for h1 in range(M):
        g = [arr[x] * arr[x ^ h1] for x in range(M)]
        step = 1
        while step < M:
            for i in range(0, M, step << 1):
                for j in range(i, i + step):
                    u, v = g[j], g[j + step]
                    g[j] = u + v
                    g[j + step] = u - v
            step <<= 1
        tot += sum(v * v * v * v for v in g)
    return Fraction(tot, M ** 5)


# =============================================================================
# PART 2: THEOREM 1..5 CERTIFICATE FUNCTIONS
# =============================================================================

def exact_doubled_ptf_and_approx_deg(p, q):
    N = p * q
    n = N.bit_length()
    u = n - 2
    D = 1 << u
    B = math.isqrt(2 * N) + 1 + (D + p - 1) // p + (D + q - 1) // q

    def R_u(d):
        return sum(math.comb(u, j) for j in range(d // 2 + 1)) + sum(math.comb(u, j) for j in range((d + 1) // 2))

    d_ptf = 1
    while R_u(d_ptf) * B < D:
        d_ptf += 1
    d_rat = (d_ptf + 1) // 2
    d_app_bool = 1
    while 9 * R_u(d_app_bool) * B * B < 5 * D * D:
        d_app_bool += 1
    d_app_sign = 1
    while 9 * R_u(d_app_sign) * B * B < 8 * D * D:
        d_app_sign += 1
    return u, d_ptf, d_rat, d_app_bool, d_app_sign


def verify_subgroup_u3_inequality_exact(N, pi_N, ell):
    m = N.bit_length() - 1
    M = 1 << m
    L = 1 << ell
    T = M >> ell
    f = [1 if eval_H_N(y, N, pi_N) == 1 else -1 for y in range(M)]
    u3_exact_8 = exact_u3_f2_pow8_fraction(f)
    rhs_num = 0
    for s in range(L):
        for a in range(L):
            for b in range(L):
                v0, v1, v2, v3 = s, s ^ a, s ^ b, s ^ a ^ b
                acc = 0
                for t in range(T):
                    base = t << ell
                    acc += f[base | v0] * f[base | v1] * f[base | v2] * f[base | v3]
                rhs_num += acc * acc
    rhs_exact = Fraction(rhs_num, (T * T) * (L * L * L))
    assert u3_exact_8 <= rhs_exact
    rand8 = Fraction(1) - Fraction(M - 1, M) * Fraction(M - 2, M) * Fraction(M - 4, M)
    return m, float(u3_exact_8) ** 0.125, float(rhs_exact) ** 0.125, float(rand8) ** 0.125


def certified_binary_u3_bound_exact_fraction(p, q, ell):
    """
    Outward-rounded exact Fraction upper bound on B_8 = ||f_N||_{U^3(F_2^m)}^8 from Theorem 2:
      B_8 <= 3/L + [64*sqrt(N)*(2 + ln N)/T + 4/p + 4/q + 8/T]^2
    Uses conservative upper bounds: sqrt(N) <= isqrt(N) + 1, ln(2) < 69314719/100000000,
    ln(N) <= N.bit_length() * ln_2_hi.
    """
    N = p * q
    m = N.bit_length() - 1
    assert (1 << ell) < min(p, q)
    L = 1 << ell
    T = 1 << (m - ell)
    sqrtN_hi = math.isqrt(N) + 1
    assert sqrtN_hi * sqrtN_hi > N
    ln2_hi = Fraction(69314719, 100000000)  # strictly > ln(2) = 0.6931471805599...
    lnN_hi = N.bit_length() * ln2_hi
    bracket = (
        Fraction(64 * sqrtN_hi, T) * (2 + lnN_hi)
        + Fraction(4, p)
        + Fraction(4, q)
        + Fraction(8, T)
    )
    B8 = Fraction(3, L) + bracket * bracket
    return B8


def exact_bit_influences(N, pi_N):
    m = N.bit_length() - 1
    M = 1 << m
    tot = [1 if eval_H_N(y, N, pi_N) == 1 else -1 for y in range(M)]
    infs = []
    half = M >> 1
    for j in range(m):
        bit = 1 << j
        flips = sum(1 for y in range(M) if not (y & bit) and tot[y] != tot[y | bit])
        infs.append(Fraction(flips, half))
    pos = sum(1 for v in tot if v == 1)
    neg = M - pos
    I_tot = sum(infs, Fraction(0))
    khrap = (I_tot * I_tot) * Fraction(M * M, 4 * pos * neg)
    return m, infs, I_tot, khrap


def proven_total_influence_lb_exact_fraction(p, q):
    """
    Outward-rounded exact Fraction lower bound on I(f_N) and L_DM(f_N) >= I(f_N)^2 from Theorem 3(1):
      uses sqrt(N) >= isqrt(N) in 2/sqrt(N), sqrt(N) <= isqrt(N)+1 in 8*sqrt(N)/L_j,
      ln(2) < 69314719/100000000, pi > 31415926/10000000.
    """
    N = p * q
    m = N.bit_length() - 1
    sqrtN_lo = math.isqrt(N)
    sqrtN_hi = sqrtN_lo + 1
    assert sqrtN_lo * sqrtN_lo <= N < sqrtN_hi * sqrtN_hi
    ln2_hi = Fraction(69314719, 100000000)
    pi_lo = Fraction(31415926, 10000000)
    pv_hi = Fraction(2, 1) / pi_lo * (N.bit_length() * ln2_hi) + 1
    t1 = Fraction(2, sqrtN_lo)
    t3 = Fraction(4, min(p, q))
    total_lb = Fraction(0)
    for j in range(m):
        exp_L = max(j, m - 1 - j)
        L_j = 1 << exp_L
        t2 = Fraction(8 * sqrtN_hi, L_j) * pv_hi
        t4 = Fraction(4, L_j)
        eps_j = Fraction(1, 2) * (t1 + t2 + t3 + t4)
        contrib = Fraction(1, 2) - eps_j
        if contrib > 0:
            total_lb += contrib
    return m, total_lb, total_lb * total_lb


def gram_neciporuk_integer_cert_4096(b, d):
    # Valid uniformly for every 4096-bit balanced split semiprime N < 2^{4096} (sqrt(N)/2^{4095-b} < 2^{-(2047-b)}):
    assert 1 <= d <= (1 << b) and (1 << b) < (1 << 2046)
    D = math.comb(1 << b, d)
    X = 1 << (2047 - b)
    Y = (2 * d) ** 2 * (1 << d) * (8192 ** 2) + 8 * d
    s_lb = (D * X * X) // (X * X + (D - 1) * Y * Y)
    log2_s = s_lb.bit_length() - 1
    r_b2 = 1
    while (1 << (4 * r_b2 - 2)) < s_lb:
        r_b2 += 1
    r_bp = 1
    while (r_bp + 2) ** (2 * r_bp + 1) < s_lb:
        r_bp += 1
    K = 4095 // b
    return s_lb, log2_s, r_b2, r_bp, K, K * r_b2, K * r_bp


def verify_toy_crt_ternary_encoding():
    """Toy 2-group ternary CRT encoding & quadratic reciprocity check (12 primes, 81 words, 5/5 codes)."""
    primes = [p for p in range(11, 80) if is_prime_small(p)][:12]
    assert len(primes) == 12
    P = 1
    for p in primes:
        P *= p
    B = P.bit_length() + 10
    rng = Random(20261217)
    block_info = []
    for idx in range(4):
        e = 2 + B * idx
        V = 1 << e
        grp = idx // 2
        d = 0
        for k, p in enumerate(primes):
            if (k // 6) == grp:
                Mp = P // p
                inv_term = pow((Mp * V) % p, -1, p)
                d = (d + Mp * inv_term) % P
        A = rng.randrange(0, (1 << B) - 3 * P)
        block_info.append((A, d, V, e))

    def encode_N(x):
        val = 1 + (1 << (2 + 4 * B))
        for xi, (A, d, V, _) in zip(x, block_info):
            blk = A + d * xi
            assert 0 <= blk < (1 << B)
            val += blk * V
        return val

    N0 = encode_N((0, 0, 0, 0))
    assert (N0 & 3) == 1
    code_sizes = []
    for grp in (0, 1):
        g_primes = primes[6 * grp : 6 * grp + 6]
        codes = {tuple(jacobi_symbol(N0 + w, p) for p in g_primes) for w in range(5)}
        code_sizes.append(len(codes))
        assert len(codes) == 5
    for x in product((0, 1, 2), repeat=4):
        Nx = encode_N(x)
        W = (x[0] + x[1], x[2] + x[3])
        for k, p in enumerate(primes):
            grp = k // 6
            assert (Nx - (N0 + W[grp])) % p == 0
            assert jacobi_symbol(p, Nx) == jacobi_symbol(N0 + W[grp], p)
    return len(primes), code_sizes


def exact_switching_slope(p, q):
    """
    Exact rational switching slope z_* = tan(t_*) in (0, 1) for distinct split primes p, q:
      Let (a1, b1), (a2, b2) be the first-octant Gaussian prime coordinates with b1/a1 > b2/a2.
      Then alpha + beta <= pi/4 <=> tan(alpha + beta) <= 1 <=> (b1*a2 + a1*b2) <= (a1*a2 - b1*b2).
      If alpha + beta <= pi/4: z_* = b1/a1; else z_* = (a2 - b2)/(a2 + b2).
    """
    ap, bp = cornacchia_gaussian_prime(p)
    aq, bq = cornacchia_gaussian_prime(q)
    if bp * aq < bq * ap:
        ap, bp, aq, bq = aq, bq, ap, bp
    # Now alpha = atan(bp/ap) > beta = atan(bq/aq)
    if bp * aq + ap * bq <= ap * aq - bp * bq:
        return Fraction(bp, ap)
    return Fraction(aq - bq, aq + bq)


def find_gaussian_prime_in_slope_interval_heuristic(lo_frac, hi_frac, forbidden, rng):
    """
    Fast finite-demonstration sampler (heuristic scale u = Theta(1/w), norm O(1/w^2);
    note Theorem 5's provable asymptotic Stucky sampler uses norm scale X = Theta(1/w^4)).
    Uses deterministic 13-base Miller-Rabin (certified < 3.317e24).
    """
    width = hi_frac - lo_frac
    u_min = max(4, int(math.ceil(4.0 / float(width))))
    u_max = max(u_min + 20, 3 * u_min)
    for _ in range(5000):
        u = rng.randint(u_min, u_max)
        v_lo = (lo_frac.numerator * u) // lo_frac.denominator + 1
        v_hi = (hi_frac.numerator * u - 1) // hi_frac.denominator
        if v_lo > v_hi:
            u_min *= 2
            u_max *= 2
            continue
        v = rng.randint(v_lo, v_hi)
        if ((u ^ v) & 1) == 0 or math.gcd(u, v) != 1:
            continue
        r = u * u + v * v
        if r not in forbidden and is_prime_mr_13(r):
            return r, Fraction(v, u)
    raise RuntimeError("Failed to sample Gaussian prime in wedge")


def eval_probe_oracle(p, q, r, y):
    if r == 1:
        pi_N, _, _ = canonical_constant_factor_pi([p, q])
        return eval_H_N(y % (p * q), p * q, pi_N)
    pi_Nr, _, _ = canonical_constant_factor_pi([p, q, r])
    Nr = p * q * r
    return eval_H_N(y % Nr, Nr, pi_Nr)


def factor_semiprime_from_sign_oracle(N, sign_oracle, rng):
    """Finite demonstration of Theorem 5(1) using 28 Jacobi-positive probes per stage."""
    lo, hi = Fraction(0, 1), Fraction(1, 1)
    prime_probes = 0
    oracle_calls = 0
    while (hi - lo) * (8 * N) >= 1:
        mid_lo = lo + (hi - lo) * Fraction(1, 3)
        mid_hi = lo + (hi - lo) * Fraction(2, 3)
        r, slope_r = find_gaussian_prime_in_slope_interval_heuristic(mid_lo, mid_hi, {N}, rng)
        if N % r == 0:
            return r, prime_probes, oracle_calls
        prime_probes += 1
        inv_r_mod_N = pow(r, -1, N)
        switched = False
        trials = 0
        while trials < 28:
            y = rng.randrange(1, N)
            g = math.gcd(y, N)
            if 1 < g < N:
                return g, prime_probes, oracle_calls
            if g != 1 or jacobi_symbol(y, N) != 1:
                continue
            trials += 1
            y_lift = 1 + r * (((y - 1) * inv_r_mod_N) % N)
            oracle_calls += 2
            if sign_oracle(1, y) != sign_oracle(r, y_lift):
                switched = True
                break
        if switched:
            hi = slope_r
        else:
            lo = slope_r

    x = (lo + hi) * Fraction(1, 2)
    p0, p1 = 0, 1
    q0, q1 = 1, 0
    num, den = x.numerator, x.denominator
    while den != 0:
        a = num // den
        num, den = den, num - a * den
        p0, p1 = p1, a * p1 + p0
        q0, q1 = q1, a * q1 + q0
        g = math.gcd(p1 * p1 + q1 * q1, N)
        if 1 < g < N:
            return g, prime_probes, oracle_calls
    raise RuntimeError(f"Factor reconstruction failed on N={N}")


def arctan_rational_interval(q_frac, n_terms=10):
    """
    Exact outward-rounded rational interval [lo, hi] containing arctan(q_frac) for 0 < q_frac < 1,
    using the alternating Gregory-Leibniz series sum_{k=0}^{m} (-1)^k q^{2k+1}/(2k+1).
    """
    assert Fraction(0) < q_frac < Fraction(1)
    s = Fraction(0)
    q2 = q_frac * q_frac
    p_num = q_frac
    prev = Fraction(0)
    for k in range(2 * n_terms):
        term = p_num / (2 * k + 1)
        prev = s
        s = s + term if (k % 2 == 0) else s - term
        p_num *= q2
    return (min(prev, s), max(prev, s))


def verify_partition_encoding_witness():
    rng = Random(20261218)
    results = {}
    for label, weights in [("YES", [3, 4, 7]), ("NO", [3, 4, 8])]:
        t = len(weights)
        delta_q = Fraction(1, 8 * sum(weights))
        tol_q = delta_q / (10 * t)
        delta = float(delta_q)
        primes_g = []
        used = set()
        for w in weights:
            ang_lo = float(delta_q * w - tol_q)
            ang_hi = float(delta_q * w + tol_q)
            lo_q = Fraction(math.ceil(math.tan(ang_lo) * 10**7), 10**7)
            hi_q = Fraction(math.floor(math.tan(ang_hi) * 10**7), 10**7)
            assert lo_q < hi_q
            r, _ = find_gaussian_prime_in_slope_interval_heuristic(lo_q, hi_q, used, rng)
            used.add(r)
            a, b = cornacchia_gaussian_prime(r)
            # Outward-rounded exact rational interval certification of |arctan(b/a) - delta*w| < delta/(10t):
            a_lo, a_hi = arctan_rational_interval(Fraction(b, a), n_terms=10)
            assert delta_q * w - tol_q < a_lo and a_hi < delta_q * w + tol_q
            primes_g.append((r, a, b))
        best_slope_q = None
        for signs in product((1, -1), repeat=t - 1):
            xr, yr = primes_g[0][1], primes_g[0][2]
            for (_, a, b), sg in zip(primes_g[1:], signs):
                bb = b if sg == 1 else -b
                xr, yr = xr * a - yr * bb, xr * bb + yr * a
            sl_q = Fraction(min(abs(xr), abs(yr)), max(abs(xr), abs(yr)))
            if best_slope_q is None or sl_q < best_slope_q:
                best_slope_q = sl_q
        min_lo, min_hi = arctan_rational_interval(best_slope_q, n_terms=10)
        if label == "YES":
            assert min_hi < delta_q / 10 and best_slope_q < delta_q / 2
        else:
            assert min_lo > 9 * delta_q / 10 and best_slope_q > delta_q / 2
        results[label] = (delta, float(min_lo + min_hi) * 0.5, [x[0] for x in primes_g])
    return results


def main():
    t0 = time.perf_counter()
    rng = Random(20261219)
    print("=" * 100)
    print("VERIFICATION SUITE: Zero-Premise Binary-Carry U3, Branching-Program, Valid-Balanced")
    print("                    AC0[q0], & Cross-Modulus Factoring Bounds for Quartic-Residue BQP")
    print("=" * 100)

    # -------------------------------------------------------------------------
    # CHECK 1: Theorem 1 — Canonical pi_N, Euler Agreement, Coset-RSR, Proth, Degree Bounds
    # -------------------------------------------------------------------------
    print("\n[CHECK 1] Theorem 1: Canonical Quartic Character, Euler Match, Coset-RSR, Proth & Degree Bounds")
    pi85_a, _, _ = canonical_constant_factor_pi([5, 17])
    pi85_b, _, _ = canonical_constant_factor_pi([17, 5])
    assert pi85_a == pi85_b == (-9, -2)
    assert eval_H_N(2, 85, (-9, 2)) != eval_H_N(2, 85, (-9, -2))

    # Exact Gaussian quartic reciprocity === product of local Euler symbols, 50/50 balance, fiber law:
    for p, q in [(5, 13), (5, 17), (13, 17), (17, 29)]:
        N = p * q
        pi_N, _, local_pis = canonical_constant_factor_pi([p, q])
        units = [u for u in range(1, N) if math.gcd(u, N) == 1]
        H_vals = {}
        for y in units:
            qj = quartic_jacobi_gaussian((y, 0), pi_N)
            eu = euler_quartic_mod_p(y % p, local_pis[0]) * euler_quartic_mod_p(y % q, local_pis[1])
            assert qj == eu, f"Reciprocity vs Euler mismatch at N={N}, y={y}"
            H_vals[y] = int(round(qj.real + qj.imag))
        assert sum(H_vals.values()) == 0
        for x in units:
            assert H_vals[(x * x) % N] == jacobi_symbol(x, N)

    # Exact Fraction check of 4-coset RSR invariant T_RSR(C) = (1/4) sum rho_D^2 (bad + random predictors):
    pi65, _, _ = canonical_constant_factor_pi([5, 13])
    units65 = [u for u in range(1, 65) if math.gcd(u, 65) == 1]
    sq65 = {(r * r) % 65 for r in units65}
    H65 = {y: eval_H_N(y, 65, pi65) for y in units65}
    # Partition units65 into the 4 square cosets:
    cosets65 = []
    seen_u = set()
    for u in units65:
        if u not in seen_u:
            cos = {(u * s) % 65 for s in sq65}
            cosets65.append(cos)
            seen_u |= cos
    assert len(cosets65) == 4
    C_bad = {y: (H65[y] if y in sq65 else -H65[y]) for y in units65}
    predictors = [C_bad] + [{y: rng.choice((-1, 1)) for y in units65} for _ in range(3)]
    for idx_p, C in enumerate(predictors):
        lhs = Fraction(
            sum(jacobi_symbol(r, 65) * C[y] * C[(y * r * r) % 65] for y in units65 for r in units65),
            len(units65) ** 2,
        )
        rhos = [Fraction(sum(C[z] * H65[z] for z in cos), len(cos)) for cos in cosets65]
        rhs = Fraction(1, 4) * sum(rho * rho for rho in rhos)
        assert lhs == rhs
        if idx_p == 0:
            assert lhs == Fraction(1, 1)
            assert sum(1 for y in units65 if y not in sq65 and C[y] == H65[y]) == 0

    # Deterministic Proth primality certificates (with distinctness & balancedness checks):
    p512_a, p512_b = verify_proth_prime(128, 1315), verify_proth_prime(128, 1639)
    p1024_a, p1024_b = verify_proth_prime(256, 1519), verify_proth_prime(256, 1999)
    p4096_a, p4096_b = verify_proth_prime(1024, 853), verify_proth_prime(1024, 10453)
    assert assert_distinct_balanced_split_semiprime(p512_a, p512_b).bit_length() == 512
    assert assert_distinct_balanced_split_semiprime(p1024_a, p1024_b).bit_length() == 1024
    assert assert_distinct_balanced_split_semiprime(p4096_a, p4096_b).bit_length() == 4096
    res512 = exact_doubled_ptf_and_approx_deg(p512_a, p512_b)
    res1024 = exact_doubled_ptf_and_approx_deg(p1024_a, p1024_b)
    assert res512[1:] == (114, 57, 466, 470)
    assert res1024[1:] == (228, 114, 959, 965)
    print(f"  * Exact pi_85 = {pi85_a}, Euler===Reciprocity on 4 moduli, & 4-coset RSR Fraction check PASS")
    print(f"  * Proth 512b (u={res512[0]}): PTF >= {res512[1]}, rat >= {res512[2]}, approx(Bool/sign 1/3) >= {res512[3]}/{res512[4]}")
    print(f"  * Proth 1024b (u={res1024[0]}): PTF >= {res1024[1]}, rat >= {res1024[2]}, approx(Bool/sign 1/3) >= {res1024[3]}/{res1024[4]}")

    # -------------------------------------------------------------------------
    # CHECK 2: Theorem 2 — Exact Integer FWHT Subgroup U^3 & Exact Outward-Rounded Proth Certs
    # -------------------------------------------------------------------------
    print("\n[CHECK 2] Theorem 2: Exact Integer FWHT Subgroup U^3 & Outward-Rounded Proth U^3 Certs")
    for p, q, ell in [(5, 13, 2), (5, 17, 2), (13, 17, 2), (17, 29, 3), (29, 37, 3)]:
        N = p * q
        pi_N, _, _ = canonical_constant_factor_pi([p, q])
        m, u3_ex, u3_sub, rand_ex = verify_subgroup_u3_inequality_exact(N, pi_N, ell)
        print(f"  * Exact FWHT N={N:4d} (m={m:2d}, ell={ell}): exact U^3 = {u3_ex:.5f} <= RHS = {u3_sub:.5f} (E[rand^8]^{{1/8}}={rand_ex:.5f})")
    B8_512 = certified_binary_u3_bound_exact_fraction(p512_a, p512_b, 160)
    B8_1024 = certified_binary_u3_bound_exact_fraction(p1024_a, p1024_b, 330)
    B8_4096 = certified_binary_u3_bound_exact_fraction(p4096_a, p4096_b, 1353)
    # Exact outward-rounded rational inequalities:
    #   B8_512 < 2^{-8*19.78}  <=> B8_512^50 * 2^{7912} < 1
    #   B8_1024 < 2^{-8*41.03} <=> B8_1024^50 * 2^{16412} < 1
    #   B8_4096 < 2^{-8*168.89} <=> B8_4096^25 * 2^{33778} < 1
    assert (B8_512 ** 50) * (1 << 7912) < 1
    assert (B8_1024 ** 50) * (1 << 16412) < 1
    assert (B8_4096 ** 25) * (1 << 33778) < 1
    print("  * Exact outward-rounded Fraction Proth U^3 certs: 512b < 2^{-19.78} | 1024b < 2^{-41.03} | 4096b < 2^{-168.89} PASS")

    # -------------------------------------------------------------------------
    # CHECK 3: Theorem 3 — Exact Outward-Rounded Influence, Gram Neciporuk, & Exact SPD Spine Audit
    # -------------------------------------------------------------------------
    print("\n[CHECK 3] Theorem 3: Outward-Rounded Influence, Gram Neciporuk, & Exact SPD Spine Audit")
    for N_pv in (15, 65, 221, 493, 1073):
        pv_ex = sum(1.0 / math.sin(math.pi * h / N_pv) for h in range(1, N_pv)) / N_pv
        assert pv_ex <= (2.0 / math.pi) * math.log(N_pv) + 1.0
    for p_w in (5, 13, 17, 29, 37, 53, 61, 101):
        g = 2
        while any(pow(g, (p_w - 1) // d, p_w) == 1 for d in range(2, p_w) if (p_w - 1) % d == 0):
            g += 1
        chi = [0j] * p_w
        v = 1
        for k in range(p_w - 1):
            chi[v] = (1j) ** (k & 3)
            v = (v * g) % p_w
        assert abs(sum(chi[u] * chi[(u + 1) % p_w] for u in range(p_w))) <= math.sqrt(p_w) + 1e-12
        assert abs(abs(sum(chi[u] * chi[(u + 1) % p_w].conjugate() for u in range(p_w))) - 1.0) < 1e-12
    for p, q in [(17, 29), (29, 37), (53, 61), (101, 109)]:
        N = p * q
        pi_N, _, _ = canonical_constant_factor_pi([p, q])
        m, infs, I_tot, khrap = exact_bit_influences(N, pi_N)
        assert Fraction(9, 20) <= I_tot / m <= Fraction(11, 20) and khrap >= I_tot * I_tot

    m512, I512_q, K512_q = proven_total_influence_lb_exact_fraction(p512_a, p512_b)
    m1024, I1024_q, K1024_q = proven_total_influence_lb_exact_fraction(p1024_a, p1024_b)
    assert I512_q > Fraction(24267, 100)
    assert I1024_q > Fraction(497673, 1000) and K1024_q > 247678

    s13, l2_13, rb2_13, _, K13, tot_b2, _ = gram_neciporuk_integer_cert_4096(13, 545)
    s12, l2_12, _, rbp_12, K12, _, tot_bp = gram_neciporuk_integer_cert_4096(12, 672)
    assert s13 > (1 << 2884) and tot_b2 == 227430
    assert s12 > (1 << 2631) and tot_bp == 60016

    N_sp = 101 * 109
    pi_sp, _, _ = canonical_constant_factor_pi([101, 109])
    f_sp = [1 if eval_H_N(y, N_sp, pi_sp) == 1 else -1 for y in range(1 << 13)]
    ell_sp, s_sp = 6, 3
    good_ts_exact = 0
    best_op_emp = 1e9
    for t_hi in range(1 << (13 - ell_sp)):
        base = t_hi << ell_sp
        all_lt = True
        mx_op_emp = 0.0
        for r_bits in combinations(range(ell_sp), s_sp):
            c_bits = [b for b in range(ell_sp) if b not in r_bits]
            mat = [[f_sp[base | sum(((ri >> k) & 1) << r_bits[k] for k in range(3))
                              | sum(((ci >> k) & 1) << c_bits[k] for k in range(3))]
                    for ci in range(8)] for ri in range(8)]
            if not exact_op_norm_lt_2_to_9_4(mat):
                all_lt = False
            op_emp = power_iter_op_norm(mat, 25)
            if op_emp > mx_op_emp:
                mx_op_emp = op_emp
        if all_lt:
            good_ts_exact += 1
        if mx_op_emp < best_op_emp:
            best_op_emp = mx_op_emp
    assert good_ts_exact == 2
    print(f"  * Exact Fraction Influence & Khrapchenko: 512b I > {float(I512_q):.3f} | 1024b I > {float(I1024_q):.3f} (L_DM >= 247,679)")
    print(f"  * Exact 4096b integer Gram Neciporuk: L_{{B_2}} >= {tot_b2:,} (s_i > 2^{l2_13}) | BPsize >= {tot_bp:,} (s_i > 2^{l2_12})")
    print(f"  * Exact SPD spine audit (N=11009, ell=6, s=3, all 20 splits): {good_ts_exact}/128 prefixes < 2^{{9/4}} (emp best={best_op_emp:.3f})")

    # -------------------------------------------------------------------------
    # CHECK 4: Theorem 4 — Zero-Overlap Projection & Toy Ternary CRT Check
    # -------------------------------------------------------------------------
    print("\n[CHECK 4] Theorem 4: Zero-Overlap Bit-OR Projection & Toy Ternary CRT Reciprocity Check")
    for p, q, h, mod_p in [(5, 17, 8, 5), (13, 17, 24, 13)]:
        N = p * q
        pi_N, _, _ = canonical_constant_factor_pi([p, q])
        res_tab = {w: (1 if eval_H_N(1 + 17 * w, N, pi_N) == 1 else -1) for w in range(mod_p)}
        for x in range(1 << 10):
            y = 1
            for j in range(10):
                if (x >> j) & 1:
                    bit_mask = (1 << (h * (j + 1))) | (1 << (h * (j + 1) + 4))
                    assert (y & bit_mask) == 0
                    y |= bit_mask
            assert (1 if eval_H_N(y % N, N, pi_N) == 1 else -1) == res_tab[x.bit_count() % mod_p]
    n_pr, code_sz = verify_toy_crt_ternary_encoding()
    print("  * Zero-overlap bit-OR projection (N=85 h=8, N=221 h=24, m_0=10): 1024/1024 exact matches with 0 carries")
    print(f"  * Toy 2-group ternary CRT encoding & reciprocity ({n_pr} primes, 81/81 words): distinct Legendre codes = {code_sz}")

    # -------------------------------------------------------------------------
    # CHECK 5: Theorem 5 — Exact Rational Switching Slope, Live Factoring, & PARTITION Witness
    # -------------------------------------------------------------------------
    print("\n[CHECK 5] Theorem 5: Cross-Modulus Angle-Switch Factoring & Many-Factor PARTITION Witness")
    for p, q, r_list, exp_ag in [
        (5, 13, [37, 41], [(24, 24), (12, 24)]),
        (5, 17, [37, 41], [(32, 32), (16, 32)]),
    ]:
        N = p * q
        jpos = [y for y in range(1, N) if math.gcd(y, N) == 1 and jacobi_symbol(y, N) == 1]
        for r, (ea, et) in zip(r_list, exp_ag):
            inv_r = pow(r, -1, N)
            ag = sum(1 for y in jpos if eval_probe_oracle(p, q, 1, y) == eval_probe_oracle(p, q, r, 1 + r * (((y - 1) * inv_r) % N)))
            assert (ag, len(jpos)) == (ea, et)

    split_pr = [p for p in range(5, 300) if p % 4 == 1 and is_prime_small(p)]
    triple_checks = 0
    for i in range(len(split_pr)):
        for j in range(i + 1, min(len(split_pr), i + 12)):
            p, q = split_pr[i], split_pr[j]
            z_star = exact_switching_slope(p, q)
            N = p * q
            for k_idx in range(min(len(split_pr), 18)):
                r = split_pr[k_idx]
                if r == p or r == q:
                    continue
                ar, br = cornacchia_gaussian_prime(r)
                z_r = Fraction(br, ar)
                assert z_r != z_star, "Exact slope tie impossible for distinct odd prime r"
                inv_r = pow(r, -1, N)
                obs_switch = False
                seen = 0
                for y in range(2, N):
                    if math.gcd(y, N) == 1 and jacobi_symbol(y, N) == 1:
                        y_lift = 1 + r * (((y - 1) * inv_r) % N)
                        if eval_probe_oracle(p, q, 1, y) != eval_probe_oracle(p, q, r, y_lift):
                            obs_switch = True
                            break
                        seen += 1
                        if seen >= 12:
                            break
                assert obs_switch == (z_r > z_star)
                triple_checks += 1

    factored = []
    for p, q in [(5, 13), (5, 17), (13, 17), (17, 29), (29, 37), (53, 61), (101, 109), (229, 233), (1009, 1013), (65537, 65557)]:
        N = p * q
        fac, n_prb, n_qry = factor_semiprime_from_sign_oracle(N, lambda r, y, pp=p, qq=q: eval_probe_oracle(pp, qq, r, y), rng)
        assert fac in (p, q)
        factored.append((N, fac, n_prb, n_qry))

    part_res = verify_partition_encoding_witness()
    print(f"  * Exact rational switching slope z_* tested across {triple_checks:,} split-prime triples (<=12 J+ units/triple): 100% PASS")
    print(f"  * Live black-box sign-oracle factoring: {len(factored)}/10 PASS (33b N={factored[-1][0]:,} -> {factored[-1][1]} in {factored[-1][2]} primes / {factored[-1][3]} oracle calls)")
    print(f"  * Many-factor PARTITION reduced-angle witness: YES theta_min={part_res['YES'][1]:.6f} < {part_res['YES'][0]/10:.6f} | NO theta_min={part_res['NO'][1]:.6f} > {9*part_res['NO'][0]/10:.6f}")

    elapsed = time.perf_counter() - t0
    print("\n" + "=" * 100)
    print(f"[ALL CHECKS PASSED] quartic-residue-bqp-lower-bounds verified cleanly in {elapsed:.3f} s.")
    print("=" * 100)


if __name__ == "__main__":
    main()

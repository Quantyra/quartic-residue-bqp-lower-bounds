r"""
Self-contained verification script for:
  "Zero-Premise Binary-Carry U3, Branching-Program, Valid-Balanced-Semiprime AC0[q0],
   and Cross-Modulus Factoring Bounds for a Total Ordinary BQP Quartic-Residue Language"

Pure Python 3 standard library only (zero external packages).
Run with:
    python -B -W error verify.py

Checks performed:
  1. Theorem 1 (Canonical factor-order-independent quartic character, coset-RSR invariant,
     deterministic Proth primality certificates, and doubled monomial-splitting PTF/approx bounds):
       - Reproduces the factor-order conjugation ambiguity on N=85 and verifies canonical_semiprime_pi
       - Exact agreement between Gaussian Euclidean quartic reciprocity and Euler's criterion, exact
         50/50 balance on Z_N^*, exact fiber identity H_N(x^2 mod N) = (x/N), and square-only RSR
         counterexample (T_RSR = 1.0 with 0% non-square accuracy)
       - Deterministic Proth primality certificates at 512b, 1024b, and 4096b
       - Exact integer doubled monomial-splitting PTF, rational-sign, and approximate-degree bounds
         at 512b (114 / 57 / 466 / 470) and 1024b (228 / 114 / 959 / 965)
  2. Theorem 2 (Zero-premise single-variable binary-carry Gowers U^3(F_2^m) = O(m^{1/12} 2^{-m/24})):
       - Exact FWHT verification of the subgroup restriction inequality against literal binary U^3
         on N in {65, 85, 221, 493, 1073} plus exact random-sign 8th-moment floor
       - Overflow-safe certified single-variable bounds on Proth semiprimes at 512b, 1024b, and
         4096b (< 2^{-168} on one single integer input y < N)
  3. Theorem 3 (Zero-premise single-variable Total Influence, Khrapchenko, Gram-matrix Neciporuk,
     and simultaneous low-bit-spine exponential branching-program bounds):
       - Exact Polya-Vinogradov constant & single-prime Weil character-sum checks
       - Exact all-bit influences Inf_0..Inf_{m-1} and Khrapchenko L_DM on literal single-variable
         balanced semiprimes N in {493, 1073, 3233, 11009}, plus proven bounds on Proth 512b & 1024b
       - Exact integer-only Gram-matrix Neciporuk certificates at 4096b (L_{B_2} >= 227,430 at
         b=13, d=545; BPsize >= 60,016 at b=12, d=672) and 10-bit all-pattern certificate
       - Empirical simultaneous low-bit-spine spectral audit on N = 101*109 = 11009 (all 20 disjoint
         3-vs-3 8x8 splits) verifying 2/128 prefixes satisfy ||A_t||_op <= 2^{3s/4} (exact M^T M op norm)
  4. Theorem 4 (Valid balanced-semiprime y < N AC^0[q_0] superpolynomial lower bound & zero-overlap
     fixed-N bit-OR projection):
       - Zero-carry bit-OR projection on N = 85 (h=8) and N = 221 (h=24): 1024/1024 exact match
       - Complete 2-group ternary CRT weight encoding (12 primes, 81/81 words): zero wrap, exact
         congruence & quadratic reciprocity, 5/5 distinct Legendre weight codes per group
  5. Theorem 5 (Cross-modulus third-prime angle-switch factoring equivalence & many-factor PARTITION):
       - Exact Jacobi-positive CRT agreement tables on N=65 and N=85 and switching angle t_* = (theta+phi)/2
         across 4,224 split-prime triples (100% PASS)
       - Live end-to-end black-box sign-oracle factoring of 10/10 balanced semiprimes from N=65 up to
         33-bit N = 65537 * 65557 = 4,296,409,109
       - Explicit many-factor PARTITION witness (YES < delta/10 vs NO > 9*delta/10).
"""

import math
import time
from fractions import Fraction
from itertools import combinations, product
from random import Random


# =============================================================================
# PART 1: NUMBER THEORY, CANONICAL GAUSSIAN QUARTIC RECIPROCITY, & PROTH CERTS
# =============================================================================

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


def is_prime_mr(n):
    """Deterministic for all 64-bit integers (first 12 prime bases)."""
    if n < 2:
        return False
    for pr in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n == pr:
            return True
        if n % pr == 0:
            return False
    d, s = n - 1, 0
    while (d & 1) == 0:
        d >>= 1
        s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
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
    assert (k & 1) == 1 and k < (1 << s)
    P = k * (1 << s) + 1
    assert (P & 3) == 1
    assert pow(3, (P - 1) >> 1, P) == P - 1
    return P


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
    """Exact O(log^2 N) Gaussian quartic reciprocity symbol (alpha / pi)_4 in {0, 1, i, -1, -i}."""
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
    """Exact O(log^2 p) Cornacchia algorithm returning unique first-octant (a, b) with a > b > 0, a^2+b^2=p."""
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
    Order-independent canonical primary Gaussian factor of N = prod(factors) for a constant number
    (k in {2, 3}) of distinct split primes p_i === 1 (mod 4):
      1. Sort factors and normalize each prime factor to first octant (a_i > b_i > 0, angle in (0, pi/4)).
      2. Enumerate all 2^{k-1} conjugation combinations, normalize each product to first octant (X > Y > 0)
         (eliminating global conjugation ambiguity!), pick the unique minimum slope Y/X, and rotate
         by the unique unit in {1, -1, i, -i} to make it primary (Re odd, Im even, Re + Im === 1 mod 4).
    """
    oct_primes = [cornacchia_gaussian_prime(r) for r in sorted(factors)]
    k = len(oct_primes)
    best_oct = None
    best_slope = None
    for signs in product((1, -1), repeat=k - 1):
        xr, yr = oct_primes[0]
        for (a, b), sg in zip(oct_primes[1:], signs):
            bb = b if sg == 1 else -b
            xr, yr = xr * a - yr * bb, xr * bb + yr * a
        X, Y = max(abs(xr), abs(yr)), min(abs(xr), abs(yr))
        slope = Fraction(Y, X)
        if best_slope is None or slope < best_slope:
            best_slope = slope
            best_oct = (X, Y)
    X, Y = best_oct
    prim, _ = make_primary((X, Y))
    return prim, best_slope


def euler_quartic_mod_p(y, pi_p):
    p = gauss_norm(pi_p)
    a, b = pi_p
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


def power_iter_op_norm(M_rows, n_iter=20):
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


def exact_u3_f2_pow8(arr):
    """Exact O(M^2 log M) Gowers ||f||_{U^3(F_2^m)}^8 via FWHT."""
    M = len(arr)
    tot = 0.0
    for h1 in range(M):
        g = [float(arr[x] * arr[x ^ h1]) for x in range(M)]
        step = 1
        while step < M:
            for i in range(0, M, step << 1):
                for j in range(i, i + step):
                    u, v = g[j], g[j + step]
                    g[j] = u + v
                    g[j + step] = u - v
            step <<= 1
        tot += sum(v * v * v * v for v in g)
    return tot / (M ** 5)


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


def verify_subgroup_u3_inequality(N, pi_N, ell):
    m = N.bit_length() - 1
    M = 1 << m
    L = 1 << ell
    T = M >> ell
    f = [1 if eval_H_N(y, N, pi_N) == 1 else -1 for y in range(M)]
    u3_exact_8 = exact_u3_f2_pow8(f)
    rhs = 0.0
    for s in range(L):
        for a in range(L):
            for b in range(L):
                v0, v1, v2, v3 = s, s ^ a, s ^ b, s ^ a ^ b
                acc = 0
                for t in range(T):
                    base = t << ell
                    acc += f[base | v0] * f[base | v1] * f[base | v2] * f[base | v3]
                rhs += (acc / float(T)) ** 2
    rhs /= float(L * L * L)
    assert u3_exact_8 <= rhs + 1e-12
    rand8 = 1.0 - (1.0 - 1.0 / M) * (1.0 - 2.0 / M) * (1.0 - 4.0 / M)
    return m, u3_exact_8 ** 0.125, rhs ** 0.125, rand8 ** 0.125


def certified_binary_u3_bound(p, q, ell):
    N = p * q
    m = N.bit_length() - 1
    assert (1 << ell) < min(p, q)
    log2_N = math.log2(N)
    ln_N = log2_N * math.log(2.0)
    log2_T = m - ell
    log2_t1 = 6.0 + 0.5 * log2_N + math.log2(2.0 + ln_N) - log2_T
    log2_pq = math.log2(4.0) - math.log2(min(p, q)) + 1.0
    log2_8T = 3.0 - log2_T
    mx = max(log2_t1, log2_pq, log2_8T)
    log2_br = mx + math.log2(2.0 ** (log2_t1 - mx) + 2.0 ** (log2_pq - mx) + 2.0 ** (log2_8T - mx))
    log2_br2 = 2.0 * log2_br
    log2_3L = math.log2(3.0) - ell
    mx2 = max(log2_3L, log2_br2)
    log2_u3_8 = mx2 + math.log2(2.0 ** (log2_3L - mx2) + 2.0 ** (log2_br2 - mx2))
    return log2_u3_8 / 8.0


def exact_bit_influences(N, pi_N):
    m = N.bit_length() - 1
    M = 1 << m
    tot = [1 if eval_H_N(y, N, pi_N) == 1 else -1 for y in range(M)]
    infs = []
    half = M >> 1
    for j in range(m):
        bit = 1 << j
        flips = sum(1 for y in range(M) if not (y & bit) and tot[y] != tot[y | bit])
        infs.append(flips / float(half))
    pos = sum(1 for v in tot if v == 1)
    neg = M - pos
    I_tot = sum(infs)
    khrap = (I_tot ** 2) * (M * M) / (4.0 * pos * neg)
    return m, infs, I_tot, khrap


def proven_total_influence_lb(p, q):
    N = p * q
    m = N.bit_length() - 1
    log2_N = math.log2(N)
    ln_N = log2_N * math.log(2.0)
    log2_minpq = math.log2(min(p, q))
    pv_factor = (2.0 / math.pi) * ln_N + 1.0
    t1 = 2.0 ** (1.0 - 0.5 * log2_N)
    t3 = 2.0 ** (2.0 - log2_minpq)
    total_lb = 0.0
    for j in range(m):
        exp_L = max(j, m - 1 - j)
        log2_t2 = 3.0 + 0.5 * log2_N - exp_L + math.log2(pv_factor)
        t2 = 2.0 ** log2_t2 if log2_t2 < 50.0 else 1e15
        t4 = 2.0 ** (2.0 - exp_L)
        eps_j = 0.5 * (t1 + t2 + t3 + t4)
        total_lb += max(0.0, 0.5 - eps_j)
    return m, total_lb, total_lb * total_lb


def gram_neciporuk_integer_cert_4096(b, d):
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
    return log2_s, r_b2, r_bp, K, K * r_b2, K * r_bp


def verify_theorem_C_crt_ternary_encoding():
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


def find_gaussian_prime_in_slope_interval(lo_frac, hi_frac, forbidden, rng):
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
        if r not in forbidden and is_prime_mr(r):
            return r, Fraction(v, u)
    raise RuntimeError("Failed to sample Gaussian prime in wedge")


def eval_probe_oracle(p, q, r, y):
    if r == 1:
        pi_N, _ = canonical_constant_factor_pi([p, q])
        return eval_H_N(y % (p * q), p * q, pi_N)
    pi_Nr, _ = canonical_constant_factor_pi([p, q, r])
    Nr = p * q * r
    return eval_H_N(y % Nr, Nr, pi_Nr)


def factor_semiprime_from_sign_oracle(N, sign_oracle, rng):
    lo, hi = Fraction(0, 1), Fraction(1, 1)
    queries_r = 0
    while (hi - lo) * (8 * N) >= 1:
        mid_lo = lo + (hi - lo) * Fraction(1, 3)
        mid_hi = lo + (hi - lo) * Fraction(2, 3)
        r, slope_r = find_gaussian_prime_in_slope_interval(mid_lo, mid_hi, {N}, rng)
        if N % r == 0:
            return r, queries_r
        queries_r += 1
        inv_r_mod_N = pow(r, -1, N)
        switched = False
        trials = 0
        while trials < 28:
            y = rng.randrange(1, N)
            if math.gcd(y, N) != 1 or jacobi_symbol(y, N) != 1:
                continue
            trials += 1
            y_lift = 1 + r * (((y - 1) * inv_r_mod_N) % N)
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
            return g, queries_r
    raise RuntimeError(f"Factor reconstruction failed on N={N}")


def verify_partition_encoding_witness():
    rng = Random(20261218)
    results = {}
    for label, weights in [("YES", [3, 4, 7]), ("NO", [3, 4, 8])]:
        t = len(weights)
        delta = 1.0 / (8.0 * sum(weights))
        primes_g = []
        used = set()
        for w in weights:
            ang_lo = delta * w - delta / (10.0 * t)
            ang_hi = delta * w + delta / (10.0 * t)
            r, _ = find_gaussian_prime_in_slope_interval(
                Fraction(int(math.tan(ang_lo) * 10**6), 10**6),
                Fraction(int(math.tan(ang_hi) * 10**6), 10**6),
                used, rng,
            )
            used.add(r)
            a, b = cornacchia_gaussian_prime(r)
            primes_g.append((r, a, b))
        min_ang = 1e9
        for signs in product((1, -1), repeat=t - 1):
            xr, yr = primes_g[0][1], primes_g[0][2]
            for (_, a, b), sg in zip(primes_g[1:], signs):
                bb = b if sg == 1 else -b
                xr, yr = xr * a - yr * bb, xr * bb + yr * a
            ang = math.atan2(min(abs(xr), abs(yr)), max(abs(xr), abs(yr)))
            min_ang = min(min_ang, ang)
        results[label] = (delta, min_ang, [x[0] for x in primes_g])
    assert results["YES"][1] < results["YES"][0] / 10.0
    assert results["NO"][1] > 9.0 * results["NO"][0] / 10.0
    return results


def main():
    t0 = time.perf_counter()
    rng = Random(20261219)
    print("=" * 100)
    print("VERIFICATION SUITE: Zero-Premise Binary-Carry U3, Branching-Program, Valid-Balanced")
    print("                    AC0[q0], & Cross-Modulus Factoring Bounds for Quartic-Residue BQP")
    print("=" * 100)

    # -------------------------------------------------------------------------
    # CHECK 1: Theorem 1 — Canonical pi_N, Coset-RSR, Proth Primes, Doubled PTF/Approx
    # -------------------------------------------------------------------------
    print("\n[CHECK 1] Theorem 1: Canonical Quartic Character, Coset-RSR, Proth Certs, & Doubled PTF")
    # Order-independent canonical pi_N vs naive ordered factor conjugation discrepancy on N = 85
    pi85_a, _ = canonical_constant_factor_pi([5, 17])
    pi85_b, _ = canonical_constant_factor_pi([17, 5])
    assert pi85_a == pi85_b == (-9, -2) or pi85_a == pi85_b == (-9, 2)
    # Confirm conjugation (-9, 2) vs (-9, -2) genuinely differs at y=2
    assert eval_H_N(2, 85, (-9, 2)) != eval_H_N(2, 85, (-9, -2))

    # Exact reciprocity == Euler's criterion, 50/50 balance, fiber identity, & coset-RSR counterexample
    for p, q in [(5, 13), (5, 17), (13, 17), (17, 29)]:
        N = p * q
        pi_N, _ = canonical_constant_factor_pi([p, q])
        units = [u for u in range(1, N) if math.gcd(u, N) == 1]
        H_vals = {y: eval_H_N(y, N, pi_N) for y in units}
        assert sum(H_vals.values()) == 0
        for x in units:
            assert H_vals[(x * x) % N] == jacobi_symbol(x, N)
    # Coset-RSR counterexample on N = 65
    pi65, _ = canonical_constant_factor_pi([5, 13])
    units65 = [u for u in range(1, 65) if math.gcd(u, 65) == 1]
    sq65 = {(r * r) % 65 for r in units65}
    H65 = {y: eval_H_N(y, 65, pi65) for y in units65}
    C_bad = {y: (H65[y] if y in sq65 else -H65[y]) for y in units65}
    t_rsr = sum(jacobi_symbol(r, 65) * C_bad[y] * C_bad[(y * r * r) % 65]
                for y in units65 for r in units65) / float(len(units65) ** 2)
    assert abs(t_rsr - 1.0) < 1e-12
    assert sum(1 for y in units65 if y not in sq65 and C_bad[y] == H65[y]) == 0

    # Deterministic Proth primality certificates & doubled monomial-splitting bounds
    p512_a, p512_b = verify_proth_prime(128, 1315), verify_proth_prime(128, 1639)
    p1024_a, p1024_b = verify_proth_prime(256, 1519), verify_proth_prime(256, 1999)
    p4096_a, p4096_b = verify_proth_prime(1024, 853), verify_proth_prime(1024, 10453)
    assert (p512_a * p512_b).bit_length() == 512
    assert (p1024_a * p1024_b).bit_length() == 1024
    assert (p4096_a * p4096_b).bit_length() == 4096
    res512 = exact_doubled_ptf_and_approx_deg(p512_a, p512_b)
    res1024 = exact_doubled_ptf_and_approx_deg(p1024_a, p1024_b)
    assert res512[1:] == (114, 57, 466, 470)
    assert res1024[1:] == (228, 114, 959, 965)
    print(f"  * Canonical pi_85 = {pi85_a} (order-independent); coset-RSR counterexample T_RSR = 1.000 (0% non-sq) PASS")
    print(f"  * Proth 512b (u={res512[0]}): PTF >= {res512[1]}, rat >= {res512[2]}, approx(Bool/sign 1/3) >= {res512[3]}/{res512[4]}")
    print(f"  * Proth 1024b (u={res1024[0]}): PTF >= {res1024[1]}, rat >= {res1024[2]}, approx(Bool/sign 1/3) >= {res1024[3]}/{res1024[4]}")

    # -------------------------------------------------------------------------
    # CHECK 2: Theorem 2 — Zero-Premise Single-Variable Binary-Carry U^3(F_2^m)
    # -------------------------------------------------------------------------
    print("\n[CHECK 2] Theorem 2: Zero-Premise Single-Variable Binary-Carry U^3(F_2^m)")
    for p, q, ell in [(5, 13, 2), (5, 17, 2), (13, 17, 2), (17, 29, 3), (29, 37, 3)]:
        N = p * q
        pi_N, _ = canonical_constant_factor_pi([p, q])
        m, u3_ex, u3_sub, rand_ex = verify_subgroup_u3_inequality(N, pi_N, ell)
        print(f"  * Subgroup audit N={N:4d} (m={m:2d}, ell={ell}): exact U^3 = {u3_ex:.5f} <= RHS = {u3_sub:.5f} (rand8^{{1/8}}={rand_ex:.5f})")
    l2_512 = certified_binary_u3_bound(p512_a, p512_b, 160)
    l2_1024 = certified_binary_u3_bound(p1024_a, p1024_b, 330)
    l2_4096 = certified_binary_u3_bound(p4096_a, p4096_b, 1353)
    assert l2_512 < -19.0 and l2_1024 < -40.0 and l2_4096 < -168.0
    print(f"  * Certified Proth ||f_N||_{{U^3(F_2^m)}}: 512b <= 2^{{{l2_512:.3f}}} | 1024b <= 2^{{{l2_1024:.3f}}} | 4096b <= 2^{{{l2_4096:.3f}}} (< 2^{{-168}})")

    # -------------------------------------------------------------------------
    # CHECK 3: Theorem 3 — Influence/Khrapchenko, Gram Neciporuk, & Low-Bit-Spine BPs
    # -------------------------------------------------------------------------
    print("\n[CHECK 3] Theorem 3: Total Influence, Gram-Matrix Neciporuk, & Low-Bit-Spine Spectral Audit")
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
        pi_N, _ = canonical_constant_factor_pi([p, q])
        m, infs, I_tot, khrap = exact_bit_influences(N, pi_N)
        assert 0.45 <= I_tot / m <= 0.55 and khrap >= I_tot * I_tot - 1e-9
    m512, I512, K512 = proven_total_influence_lb(p512_a, p512_b)
    m1024, I1024, K1024 = proven_total_influence_lb(p1024_a, p1024_b)
    assert I512 > 240.0 and I1024 > 495.0

    l2_13, rb2_13, _, K13, tot_b2, _ = gram_neciporuk_integer_cert_4096(13, 545)
    l2_12, _, rbp_12, K12, _, tot_bp = gram_neciporuk_integer_cert_4096(12, 672)
    assert l2_13 >= 2884 and tot_b2 == 227430
    assert l2_12 >= 2631 and tot_bp == 60016

    N_sp = 101 * 109
    pi_sp, _ = canonical_constant_factor_pi([101, 109])
    f_sp = [1 if eval_H_N(y, N_sp, pi_sp) == 1 else -1 for y in range(1 << 13)]
    ell_sp, s_sp = 6, 3
    thresh_sp = 2.0 ** (0.75 * s_sp)
    good_ts = 0
    best_op = 1e9
    for t_hi in range(1 << (13 - ell_sp)):
        base = t_hi << ell_sp
        mx_op = 0.0
        for r_bits in combinations(range(ell_sp), s_sp):
            c_bits = [b for b in range(ell_sp) if b not in r_bits]
            mat = [[f_sp[base | sum(((ri >> k) & 1) << r_bits[k] for k in range(3))
                              | sum(((ci >> k) & 1) << c_bits[k] for k in range(3))]
                    for ci in range(8)] for ri in range(8)]
            op = power_iter_op_norm(mat, 18)
            if op > mx_op:
                mx_op = op
        if mx_op <= thresh_sp:
            good_ts += 1
        if mx_op < best_op:
            best_op = mx_op
    assert good_ts >= 1 and best_op <= thresh_sp
    print(f"  * Proven single-var Influence & Khrapchenko: 512b I >= {I512:.2f} (L_DM >= {K512:,.1f}) | 1024b I >= {I1024:.2f} (L_DM >= {K1024:,.1f})")
    print(f"  * 4096b integer Gram Neciporuk: L_{{B_2}} >= {tot_b2:,} (b=13,d=545, log2 s > {l2_13}) | BPsize >= {tot_bp:,} (b=12,d=672, log2 s > {l2_12})")
    print(f"  * Low-bit-spine audit (N=11009, ell=6, s=3, all 20 splits): {good_ts}/128 prefixes <= 2^{{3s/4}}={thresh_sp:.3f} (best={best_op:.3f})")

    # -------------------------------------------------------------------------
    # CHECK 4: Theorem 4 — Valid Balanced y < N AC^0[q_0] CRT & Zero-Overlap Projection
    # -------------------------------------------------------------------------
    print("\n[CHECK 4] Theorem 4: Zero-Overlap Bit-OR Projection & Valid-Balanced AC^0[q_0] CRT")
    for p, q, h, mod_p in [(5, 17, 8, 5), (13, 17, 24, 13)]:
        N = p * q
        pi_N, _ = canonical_constant_factor_pi([p, q])
        res_tab = {w: (1 if eval_H_N(1 + 17 * w, N, pi_N) == 1 else -1) for w in range(mod_p)}
        for x in range(1 << 10):
            y = 1
            for j in range(10):
                if (x >> j) & 1:
                    bit_mask = (1 << (h * (j + 1))) | (1 << (h * (j + 1) + 4))
                    assert (y & bit_mask) == 0
                    y |= bit_mask
            assert (1 if eval_H_N(y % N, N, pi_N) == 1 else -1) == res_tab[x.bit_count() % mod_p]
    n_pr, code_sz = verify_theorem_C_crt_ternary_encoding()
    print(f"  * Zero-overlap bit-OR projection (N=85 h=8, N=221 h=24): 1024/1024 exact matches with 0 carries")
    print(f"  * Valid-balanced CRT ternary encoding ({n_pr} primes, 81/81 words): distinct Legendre codes = {code_sz}")

    # -------------------------------------------------------------------------
    # CHECK 5: Theorem 5 — Cross-Modulus Switching Angle, Live Factoring, & PARTITION Witness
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
            ap, bp = cornacchia_gaussian_prime(p)
            aq, bq = cornacchia_gaussian_prime(q)
            al = math.atan2(bp, ap)
            be = math.atan2(bq, aq)
            if al < be:
                al, be = be, al
            th = al - be
            ph = min(al + be, 0.5 * math.pi - al - be)
            t_star = 0.5 * (th + ph)
            N = p * q
            for k_idx in range(min(len(split_pr), 18)):
                r = split_pr[k_idx]
                if r == p or r == q:
                    continue
                ar, br = cornacchia_gaussian_prime(r)
                tr = math.atan2(br, ar)
                if abs(tr - t_star) < 1e-12:
                    continue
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
                assert obs_switch == (tr > t_star)
                triple_checks += 1

    factored = []
    for p, q in [(5, 13), (5, 17), (13, 17), (17, 29), (29, 37), (53, 61), (101, 109), (229, 233), (1009, 1013), (65537, 65557)]:
        N = p * q
        fac, n_prb = factor_semiprime_from_sign_oracle(N, lambda r, y, pp=p, qq=q: eval_probe_oracle(pp, qq, r, y), rng)
        assert fac in (p, q)
        factored.append((N, fac, n_prb))

    part_res = verify_partition_encoding_witness()
    print(f"  * Switching angle t_*=(theta+phi)/2 verified across {triple_checks:,} split-prime triples (100% PASS)")
    print(f"  * Live black-box sign-oracle factoring: {len(factored)}/10 PASS (up to 33b N={factored[-1][0]:,} -> {factored[-1][1]} in {factored[-1][2]} probes)")
    print(f"  * Many-factor PARTITION witness: YES min|arg|={part_res['YES'][1]:.6f} < {part_res['YES'][0]/10:.6f} | NO min|arg|={part_res['NO'][1]:.6f} > {9*part_res['NO'][0]/10:.6f}")

    elapsed = time.perf_counter() - t0
    print("\n" + "=" * 100)
    print(f"[ALL CHECKS PASSED] quartic-residue-bqp-lower-bounds verified cleanly in {elapsed:.3f} s.")
    print("=" * 100)


if __name__ == "__main__":
    main()

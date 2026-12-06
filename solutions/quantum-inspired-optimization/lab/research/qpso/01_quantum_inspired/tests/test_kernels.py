"""
Mathematical and numerical correctness of the seven jump kernels (src/qiopt/kernels.py).

  1. quantile accuracy against 50-digit mpmath references for u from 1 - 2^-53 down to 1e-16 (both ends included):
     relative error <= 1e-12, except for u > 0.999 where an absolute error <= 4e-16 is also accepted (the jump is
     then below 1e-12; the historical Laplace expression log(1./u) loses relative accuracy there);
  1b. continuity and monotonicity across the boundaries between tables and closed forms, and across changes of the
     node formulas;
  2. normalization: J_K(1/2) = ln 2 for every kernel;
  3. distribution: Kolmogorov-Smirnov test of J_K(u), u ~ U(0,1), against the exact CDF;
  4. tails: empirical exceedance of the exact 1e-3 and 1e-4 upper quantiles (2e6 samples);
  5. symmetry of signed jumps s * J (independent sign);
  6. monotonicity of J_K(u) in u;
  7. common random numbers: kernels draw no random numbers;
  8. Laplace kernel equals the historical expression log(1./u) (to 1 ulp of NumPy's log).

Run: python tests/test_kernels.py      (or pytest)
"""
import math
import os
import sys

import mpmath as mp
import numpy as np
from numba import njit
from scipy.special import airy, erfc
from scipy.stats import kstest, ks_2samp

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from qiopt import kernels as K  # noqa: E402

mp.mp.dps = 50
TOL_REL = 1e-12

# ------------------------------------------------------------------ 40-digit references of Q_K(u)
_A1P = mp.airyaizero(1, derivative=1)
_AN = -_A1P * mp.airyai(_A1P) ** 2
_Z = mp.findroot(lambda z: z * mp.tan(z) - mp.sqrt(4 - z * z), 1.03)
_KAP = mp.sqrt(4 - _Z * _Z)
_C2 = mp.cos(_Z) ** 2
_SN = mp.mpf(1) / 2 + mp.sin(2 * _Z) / (4 * _Z) + _C2 / (2 * _KAP)


def S_mp(k, t):
    t = mp.mpf(t)
    if k == 0:
        return mp.exp(-t)
    if k == 1:
        return mp.erfc(t / mp.sqrt(2))
    if k == 2:
        x = t + _A1P
        return (mp.airyai(x, 1) ** 2 - x * mp.airyai(x) ** 2) / _AN
    if k == 3:
        return 2 / (1 + mp.exp(2 * t))
    if k == 4:
        if t >= 1:
            return _C2 * mp.exp(-2 * _KAP * (t - 1)) / (2 * _KAP) / _SN
        return ((1 - t) / 2 + (mp.sin(2 * _Z) - mp.sin(2 * _Z * t)) / (4 * _Z) + _C2 / (2 * _KAP)) / _SN
    if k == 5:                                   # stable form: phi = 2 atan(1/t), S = (phi - sin phi) / pi
        phi = 2 * mp.atan(1 / t) if t > 0 else mp.pi
        return (phi - mp.sin(phi)) / mp.pi
    return 1 - 2 / mp.pi * mp.atan(t)


def Q_mp(k, u, guess):
    u = mp.mpf(u)
    if k == 0:
        return mp.log(1 / u)
    if k == 3:
        return mp.log((2 - u) / u) / 2
    if k == 6:
        return mp.cot(mp.pi * u / 2)
    t = mp.findroot(lambda t: mp.log(S_mp(k, t)) - mp.log(u), mp.mpf(guess))
    assert abs(mp.log(S_mp(k, t)) - mp.log(u)) < mp.mpf(10) ** -30
    return t


# ------------------------------------------------------------------ exact CDFs in double precision (for KS)
def S_np(k, t):
    t = np.asarray(t, float)
    if k == 0:
        return np.exp(-t)
    if k == 1:
        return erfc(t / math.sqrt(2))
    if k == 2:
        x = t + K.A1P
        ai, aip, _, _ = airy(x)
        return np.clip((aip ** 2 - x * ai ** 2) / K.AIRY_N, 0, 1)
    if k == 3:
        return 2 / (1 + np.exp(2 * t))
    if k == 4:
        z, kap, N, c2 = K.SQUARE_Z, K.SQUARE_KAPPA, K.SQUARE_N, K.SQUARE_C2
        inside = ((1 - t) / 2 + (np.sin(2 * z) - np.sin(2 * z * t)) / (4 * z) + c2 / (2 * kap)) / N
        outside = c2 * np.exp(-2 * kap * (t - 1)) / (2 * kap) / N
        return np.where(t >= 1, outside, inside)
    if k == 5:
        return 1 - 2 / np.pi * (t / (1 + t * t) + np.arctan(t))
    return 1 - 2 / np.pi * np.arctan(t)


def cdf_J(k):
    return lambda j: 1 - S_np(k, np.asarray(j) / K.SCALE[k])


U_MAIN = np.clip(np.concatenate([10.0 ** -np.linspace(0.0005, 15.95, 160), np.random.default_rng(3).random(160)]),
                 1e-16, 0.999)
EPS = 2.0 ** -53
U_NEAR1 = np.array([1 - EPS, 1 - 2 * EPS, 1 - 3 * EPS, 1 - 10 * EPS, 1 - 1e3 * EPS, 1 - 1e6 * EPS, 1 - 1e9 * EPS,
                    1 - 1e-6, 1 - 1e-5, 1 - 1e-4, 0.9995])
U_GRID = np.concatenate([U_MAIN, U_NEAR1])


def test_quantile_accuracy():
    worst, near1 = {}, {}
    for k in range(len(K.KERNELS)):
        err, err1, abs1 = 0.0, 0.0, 0.0
        for u in U_GRID:
            q = K.isf(k, float(u))
            ref = Q_mp(k, float(u), q if q > 0 else 1e-17)
            rel = float(abs(q - ref) / ref)
            if u <= 0.999:
                err = max(err, rel)
                assert rel < TOL_REL, f"{K.KERNELS[k]}: u = {u!r}: relative error {rel:.2e}"
            else:
                err1, abs1 = max(err1, rel), max(abs1, float(abs(q - ref)))
                assert rel < TOL_REL or abs(q - ref) <= 4e-16, f"{K.KERNELS[k]}: u = {u!r}: {rel:.2e}"
        worst[K.KERNELS[k]] = err
        near1[K.KERNELS[k]] = (err1, abs1)
    test_quantile_accuracy.report = worst
    test_quantile_accuracy.report_near1 = near1


def _dense_check(k, centre, width=1e-6, n=2001):
    u = np.linspace(centre * (1 - width), centre * (1 + width), n)
    q = K.jumps(k, u) / K.SCALE[k] if k else K.jumps(k, u)
    assert np.all(np.diff(q) <= 0), f"{K.KERNELS[k]}: not monotone near u = {centre}"
    for uu in (centre * (1 - 1e-12), centre, centre * (1 + 1e-12)):
        ref = Q_mp(k, float(uu), K.isf(k, float(uu)))
        assert abs(K.isf(k, float(uu)) - ref) / ref < TOL_REL, f"{K.KERNELS[k]}: inaccurate at boundary {centre}"


def test_boundaries():
    _dense_check(4, K.SQUARE_S1)                                   # square: table / closed-form tail
    _dense_check(1, float(math.erfc(0.5 / math.sqrt(2))))         # gauss: change of the node formula at t = 0.5
    _dense_check(5, 0.5 - 1 / math.pi)                             # t3: change of node formula and spacing at t = 1
    _dense_check(2, float(S_mp(2, 1)))                             # airy: small-t integral / closed form at t = 1
    for k, W in [(1, K.GAUSS_W), (2, K.AIRY_W), (5, K.T3_W)]:      # table ends lie beyond the reachable u >= 2^-53
        assert W[-1] > -math.log(2.0 ** -53) + 3, K.KERNELS[k]
    q_lo = K.isf(4, math.nextafter(K.SQUARE_S1, 0.0)); q_hi = K.isf(4, math.nextafter(K.SQUARE_S1, 1.0))
    assert 0 <= q_lo - q_hi < 1e-14, (q_lo, q_hi)


def test_median_normalization():
    for k in range(len(K.KERNELS)):
        assert abs(K.jump(k, 0.5) - K.LN2) <= 2e-16, K.KERNELS[k]


def test_ks_distribution():
    u = np.random.RandomState(12345).rand(200000)
    ps = {}
    for k in range(len(K.KERNELS)):
        p = kstest(K.jumps(k, u), cdf_J(k)).pvalue
        ps[K.KERNELS[k]] = p
        assert p > 1e-3, f"{K.KERNELS[k]}: KS p = {p:.2e}"
    test_ks_distribution.report = ps


def test_tail_quantiles():
    n = 2_000_000
    u = np.random.RandomState(777).rand(n)
    for k in range(len(K.KERNELS)):
        J = K.jumps(k, u)
        for p in (1e-3, 1e-4):
            q = K.jump(k, p)                             # exact upper p-quantile of J
            emp = (J > q).mean()
            sd = math.sqrt(p * (1 - p) / n)
            assert abs(emp - p) < 4 * sd, f"{K.KERNELS[k]}: exceedance {emp:.2e} vs {p:.0e}"


def test_symmetry():
    r = np.random.RandomState(99)
    u, s = r.rand(100000), np.where(r.rand(100000) < 0.5, 1.0, -1.0)
    for k in range(len(K.KERNELS)):
        Y = s * K.jumps(k, u)
        p = ks_2samp(Y, -Y).pvalue
        assert p > 1e-3, f"{K.KERNELS[k]}: signed jumps not symmetric (p = {p:.2e})"


def test_monotone():
    u = np.concatenate([np.linspace(2.0 ** -53, 1e-6, 20001), np.linspace(1e-12, 1 - 1e-12, 200001), 1 - np.arange(1, 2000) * 2.0 ** -53])
    u.sort()
    for k in range(len(K.KERNELS)):
        J = K.jumps(k, u)
        assert np.all(np.diff(J) <= 0), K.KERNELS[k]


@njit
def _draws(seed, n, call_kernels):
    np.random.seed(seed)
    out = np.empty(n)
    for i in range(n):
        out[i] = np.random.random()
        if call_kernels:
            for k in range(7):
                K.jump(k, out[i])
    return out


def test_no_extra_random_draws():
    assert _draws(5, 1000, True).tobytes() == _draws(5, 1000, False).tobytes()


def test_laplace_is_historical_expression():
    u = np.random.RandomState(0).rand(1_000_000)
    J = K.jumps(0, u)
    ref = np.log(1. / u)
    ulps = np.abs(J.view(np.int64) - ref.view(np.int64))
    assert ulps.max() <= 1
    test_laplace_is_historical_expression.report = f"identical {100 * (ulps == 0).mean():.2f}%, max 1 ulp"


if __name__ == "__main__":
    failed = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                rep = getattr(fn, "report", "")
                if isinstance(rep, dict):
                    rep = ", ".join(f"{a}: {b:.1e}" for a, b in rep.items())
                print("PASS ", name, ("  [" + rep + "]") if rep else "")
            except AssertionError as e:
                failed += 1
                print("FAIL ", name, "->", e)
    print("near u = 1 (u > 0.999): max relative / absolute error:",
          ", ".join(f"{a}: {b[0]:.1e} / {b[1]:.1e}" for a, b in getattr(test_quantile_accuracy, "report_near1", {}).items()))
    print("constants: medians m_K =", dict(zip(K.KERNELS, np.round(K.MEDIANS, 12))))
    print(f"           square well z = {K.SQUARE_Z:.15f}, kappa = {K.SQUARE_KAPPA:.15f}, P(outside) = {K.SQUARE_S1:.6f}")
    print("ALL PASSED" if not failed else f"{failed} FAILED")
    sys.exit(1 if failed else 0)

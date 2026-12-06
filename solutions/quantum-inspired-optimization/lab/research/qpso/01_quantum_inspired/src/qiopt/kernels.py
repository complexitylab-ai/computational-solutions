"""
Jump-length kernels of the QPSO family.

In QPSO a coordinate moves to  x' = p +/- alpha * |x - mbest| * J,  where J >= 0 is the jump length in units of
|x - mbest|. In the historical algorithm J = ln(1/u), u ~ U(0,1): the jump |y| = |x' - p| then follows |psi_0|^2 of
the ground state of a delta potential well. Here J may come from other kernels K:

  id  name      mathematical source                                    density of the jump y (scale 1)
  0   laplace   delta well, position representation                    exp(-2|y|)            (historical)
  1   gauss     harmonic oscillator                                    exp(-y^2/2)
  2   airy      linear potential V ~ |y|, even ground state            Ai(|y| + a1')^2,  a1' = first zero of Ai'
  3   logistic  Poschl-Teller well, lambda = 1                         sech^2(y)
  4   square    finite square well, z0 = 2 (width 2, depth via z0)    cos^2(z y) inside, cos^2 z exp(-2 kappa(|y|-1)) outside
  5   t3        delta well, MOMENTUM representation |phi_0(k)|^2        (1 + y^2)^-2   (Student t, 3 d.o.f., scaled)
  6   cauchy    external control (not a bound state)                   (1 + y^2)^-1

Normalization (protocol): every kernel has median(J) = ln 2, the median of the historical ln(1/u). Hence the
median jump is alpha * |x - mbest| * ln 2 for every kernel and alpha keeps its historical meaning.

Common random numbers: J is a deterministic, decreasing function of the same u ~ U(0,1) for all kernels,
J_K(u) = (ln 2 / m_K) * Q_K(u), where Q_K is the inverse SURVIVAL function of |Z| (P(|Z| > Q_K(u)) = u, so no 1 - u
is formed) and m_K = Q_K(1/2). No kernel draws random numbers of its own. For the Laplace kernel the historical
expression log(1./u) is used unchanged. u = 0 (probability 2^-53) gives J = inf for every kernel.

Implementation: closed forms for laplace, logistic, cauchy and the tail of the square well; quintic Hermite tables in
w = -ln u for gauss, airy, t3 and the inside of the square well (nodes from exact forward formulas).
Accuracy (tests/test_kernels.py): compared with 50-digit mpmath references for u from 1 - 2^-53 down to 1e-16.
"""
import math

import numpy as np
from numba import njit
from scipy.optimize import brentq
from scipy.special import airy, ai_zeros, erf, erfc

KERNELS = ["laplace", "gauss", "airy", "logistic", "square", "t3", "cauchy"]
QM_KERNELS = KERNELS[:6]
LN2 = math.log(2.0)
SQRT_PI = math.sqrt(math.pi)

# ----------------------------------------------------------------------------- tabulated inverse survival functions
# For gauss, airy, t3 and the inside of the square well, Q_K(u) is interpolated in w = -ln u (= -ln S) with quintic
# Hermite polynomials. Nodes are placed in t; w(t), dt/dw = S/f and d2t/dw2 = -(S/f)(1 + S f'/f^2) are computed
# from exact forward formulas (no inversion), in forms that keep full relative accuracy both for small w (S near
# 1, via log1p) and in the tails. f is the density of |Z|.


def _derivs(S, f, fp):
    D = S / f
    return D, -D * (1.0 + S * fp / (f * f))


_NB = 8192


def _buckets(W):
    """Index of the cell containing the left edge of each of _NB equal buckets of [0, W[-1]] (speeds up the search)."""
    edges = np.linspace(0.0, W[-1], _NB + 1)
    idx = np.clip(np.searchsorted(W, edges, side="right") - 1, 0, W.shape[0] - 2).astype(np.int64)
    return idx, _NB / W[-1]


@njit(error_model="numpy")
def _hermite5(w, W, T, D, E, BK, inv_bw):
    """Quintic Hermite interpolation of t(w) on the nodes W (increasing). w must lie in [W[0], W[-1]]."""
    b = int(w * inv_bw)
    if b >= BK.shape[0] - 1:
        b = BK.shape[0] - 2
    lo, hi = BK[b], min(BK[b + 1] + 1, W.shape[0] - 1)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if W[mid] <= w:
            lo = mid
        else:
            hi = mid
    h = W[hi] - W[lo]
    s = (w - W[lo]) / h
    s2 = s * s; s3 = s2 * s; s4 = s3 * s; s5 = s4 * s
    return ((1 - 10 * s3 + 15 * s4 - 6 * s5) * T[lo] + (s - 6 * s3 + 8 * s4 - 3 * s5) * h * D[lo]
            + 0.5 * (s2 - 3 * s3 + 3 * s4 - s5) * h * h * E[lo]
            + (10 * s3 - 15 * s4 + 6 * s5) * T[hi] + (-4 * s3 + 7 * s4 - 3 * s5) * h * D[hi]
            + 0.5 * (s3 - 2 * s4 + s5) * h * h * E[hi])


# ---- gauss: |Z| half-normal, S(t) = erfc(t / sqrt 2)
_t = np.linspace(0.0, 9.5, 19001)
_S = erfc(_t / math.sqrt(2.0))
GAUSS_W = -np.log(_S)
GAUSS_W[_t < 0.5] = -np.log1p(-erf(_t[_t < 0.5] / math.sqrt(2.0)))
_f = math.sqrt(2.0 / math.pi) * np.exp(-0.5 * _t * _t)
GAUSS_T = _t.copy()
GAUSS_D, GAUSS_E = _derivs(_S, _f, -_t * _f)
assert np.all(np.diff(GAUSS_W) > 0) and GAUSS_W[-1] > 40.0
GAUSS_BK, GAUSS_IBW = _buckets(GAUSS_W)


@njit(error_model="numpy")
def _isf_gauss(u):
    if u <= 0.0:
        return np.inf
    if u >= 1.0:
        return 0.0
    return _hermite5(-math.log(u), GAUSS_W, GAUSS_T, GAUSS_D, GAUSS_E, GAUSS_BK, GAUSS_IBW)


# ---- airy: |Z| = t >= 0 with density ~ Ai(t + a1')^2. With x = t + a1':
# int_t^inf Ai(s + a1')^2 ds = Ai'(x)^2 - x Ai(x)^2,  N = -a1' Ai(a1')^2.  For t <= 1, S = 1 - G/N with
# G(t) = int_0^t Ai(s + a1')^2 ds accumulated with 8-point Gauss-Legendre per cell.
A1P = float(ai_zeros(1)[1][0])                     # -1.0187929716474710890...
_t = np.linspace(0.0, 12.0, 24001)
_ai, _aip, _, _ = airy(_t + A1P)
AIRY_N = -A1P * _ai[0] ** 2
_gx, _gw = np.polynomial.legendre.leggauss(8)
_mid, _half = 0.5 * (_t[1:] + _t[:-1]), 0.5 * (_t[1:] - _t[:-1])
_cell = _half * (airy(_mid[:, None] + _half[:, None] * _gx[None, :] + A1P)[0] ** 2 @ _gw)
_G = np.concatenate([[0.0], np.cumsum(_cell)])
_I_closed = _aip ** 2 - (_t + A1P) * _ai ** 2
_small = _t <= 1.0
_I = np.where(_small, AIRY_N - _G, _I_closed)
AIRY_W = np.where(_small, -np.log1p(-_G / AIRY_N), -np.log(np.maximum(_I_closed, 1e-300) / AIRY_N))
AIRY_T = _t.copy()
_f = _ai ** 2 / AIRY_N
_fp = 2.0 * _ai * _aip / AIRY_N
AIRY_D, AIRY_E = _derivs(_I / AIRY_N, _f, _fp)
assert np.all(np.diff(AIRY_W) > 0) and AIRY_W[-1] > 40.0
AIRY_BK, AIRY_IBW = _buckets(AIRY_W)
assert abs(_I_closed[_small][-1] / (AIRY_N - _G[_small][-1]) - 1) < 1e-12   # both forms agree at t = 1


@njit(error_model="numpy")
def _isf_airy(u):
    if u <= 0.0:
        return np.inf
    if u >= 1.0:
        return 0.0
    return _hermite5(-math.log(u), AIRY_W, AIRY_T, AIRY_D, AIRY_E, AIRY_BK, AIRY_IBW)


# ---- logistic (Poschl-Teller, lambda = 1): S(t) = 2 / (1 + e^{2t}), closed form


@njit(error_model="numpy")
def _isf_logistic(u):
    if u <= 0.0:
        return np.inf
    if u < 0.5:
        return 0.5 * math.log((2.0 - u) / u)
    return 0.5 * math.log1p(2.0 * (1.0 - u) / u)


# ---- finite square well, z0 = 2, half-width 1: closed form outside (|y| > 1), table inside
SQUARE_Z0 = 2.0
SQUARE_Z = brentq(lambda z: z * math.tan(z) - math.sqrt(SQUARE_Z0 ** 2 - z * z), 1e-12, math.pi / 2 - 1e-12,
                  xtol=1e-17, rtol=8.9e-16, maxiter=200)
SQUARE_KAPPA = math.sqrt(SQUARE_Z0 ** 2 - SQUARE_Z ** 2)
SQUARE_C2 = math.cos(SQUARE_Z) ** 2
SQUARE_N = 0.5 + math.sin(2 * SQUARE_Z) / (4 * SQUARE_Z) + SQUARE_C2 / (2 * SQUARE_KAPPA)
SQUARE_S1 = SQUARE_C2 / (2 * SQUARE_KAPPA * SQUARE_N)     # P(|Z| > 1): probability outside the well
_t = np.linspace(0.0, 1.0, 4001)
_G = _t / 2 + np.sin(2 * SQUARE_Z * _t) / (4 * SQUARE_Z)
SQUARE_W = -np.log1p(-_G / SQUARE_N)
SQUARE_T = _t.copy()
SQUARE_D, SQUARE_E = _derivs(1.0 - _G / SQUARE_N, np.cos(SQUARE_Z * _t) ** 2 / SQUARE_N,
                             -SQUARE_Z * np.sin(2 * SQUARE_Z * _t) / SQUARE_N)
assert np.all(np.diff(SQUARE_W) > 0) and abs(SQUARE_W[-1] + math.log(SQUARE_S1)) < 1e-14
SQUARE_BK, SQUARE_IBW = _buckets(SQUARE_W)


@njit(error_model="numpy")
def _isf_square(u):
    if u <= 0.0:
        return np.inf
    if u <= SQUARE_S1:                              # exponential tail outside the well, closed form
        return 1.0 + math.log(SQUARE_S1 / u) / (2.0 * SQUARE_KAPPA)
    if u >= 1.0:
        return 0.0
    w = -math.log(u)
    if w >= SQUARE_W[-1]:                           # u within rounding of S1: continue the tail form
        return 1.0 + (w - SQUARE_W[-1]) / (2.0 * SQUARE_KAPPA)
    return _hermite5(w, SQUARE_W, SQUARE_T, SQUARE_D, SQUARE_E, SQUARE_BK, SQUARE_IBW)


# ---- t3 (momentum representation of the delta-well ground state): density ~ (1 + t^2)^-2.
# S(t) = 1 - (2/pi)(t/(1+t^2) + atan t); for t > 1 the stable form S = (phi - sin phi)/pi, phi = 2 atan(1/t).
def _phi_minus_sin_np(p):
    p2 = p * p
    series = p * p2 * (1.0 / 6 - p2 * (1.0 / 120 - p2 * (1.0 / 5040 - p2 * (1.0 / 362880 - p2 / 39916800.0))))
    return np.where(p < 0.25, series, p - np.sin(p))


_t = np.concatenate([np.linspace(0.0, 1.0, 10001), np.exp(np.linspace(0.0, math.log(5e5), 26246))[1:]])
_G = 2.0 / math.pi * (_t / (1 + _t * _t) + np.arctan(_t))
_phi = 2.0 * np.arctan(1.0 / np.maximum(_t, 1e-300))
_S = np.where(_t <= 1.0, 1.0 - _G, _phi_minus_sin_np(_phi) / math.pi)
T3_W = -np.log(_S)
T3_W[_t <= 1.0] = -np.log1p(-_G[_t <= 1.0])
T3_T = _t.copy()
_f = 4.0 / math.pi / (1 + _t * _t) ** 2
T3_D, T3_E = _derivs(_S, _f, -16.0 / math.pi * _t / (1 + _t * _t) ** 3)
assert np.all(np.diff(T3_W) > 0) and T3_W[-1] > 40.0
T3_BK, T3_IBW = _buckets(T3_W)
del _t, _S, _f, _fp, _G, _phi, _ai, _aip, _I, _cell, _mid, _half, _I_closed, _small


@njit(error_model="numpy")
def _isf_t3(u):
    if u <= 0.0:
        return np.inf
    if u >= 1.0:
        return 0.0
    return _hermite5(-math.log(u), T3_W, T3_T, T3_D, T3_E, T3_BK, T3_IBW)


# ----------------------------------------------------------------------------- cauchy: S(t) = (2/pi) arctan(1/t)


@njit(error_model="numpy")
def _isf_cauchy(u):
    if u > 0.5:                                     # cot(pi u / 2) = tan(pi (1 - u) / 2); 1 - u is exact here
        return math.tan(0.5 * math.pi * (1.0 - u))
    return 1.0 / math.tan(0.5 * math.pi * u)


@njit(error_model="numpy")
def isf(kernel, u):
    """Inverse survival function Q_K(u) of |Z| for kernel K (unnormalised scale)."""
    if kernel == 0:
        return math.log(1.0 / u)
    elif kernel == 1:
        return _isf_gauss(u)
    elif kernel == 2:
        return _isf_airy(u)
    elif kernel == 3:
        return _isf_logistic(u)
    elif kernel == 4:
        return _isf_square(u)
    elif kernel == 5:
        return _isf_t3(u)
    else:
        return _isf_cauchy(u)


MEDIANS = np.array([isf(k, 0.5) for k in range(len(KERNELS))])
SCALE = LN2 / MEDIANS                               # J_K(u) = SCALE[K] * Q_K(u); SCALE[0] is not used
SCALE[0] = 1.0


@njit(error_model="numpy")
def jump(kernel, u):
    """Jump length J_K(u) with median ln 2. Laplace: the historical expression log(1./u), unchanged."""
    if kernel == 0:
        return math.log(1.0 / u)
    return SCALE[kernel] * isf(kernel, u)


@njit(error_model="numpy")
def jumps(kernel, u):
    """Vectorised jump() for an array of u (tests and figures)."""
    out = np.empty(u.shape[0])
    for i in range(u.shape[0]):
        out[i] = jump(kernel, u[i])
    return out

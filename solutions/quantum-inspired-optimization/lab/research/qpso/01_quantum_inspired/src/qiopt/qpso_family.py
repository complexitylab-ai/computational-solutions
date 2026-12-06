"""
QPSO family for the Step 1 experiments (numba, official BBOB functions through complexitylab).

Two base architectures, each combined with any jump kernel K of qiopt.kernels:

  BASE_HISTORICAL = 0   the Step 0 algorithm (00_original/QPSO.py): canonical axes, ONE sign per particle,
                        arithmetic mbest, asynchronous gbest, clipping. With K = laplace it is the same algorithm,
                        the same random stream and the same floating-point expressions as QPSO.py; NumPy's log and
                        the log used here may differ by 1 ulp (see tests/test_step0_equivalence.py).
  BASE_NOQPSO = 1       corrected NO-QPSO: adaptive choice between the canonical basis and the PCA basis of the
                        pbest scatter (success rates, forgetting 0.99, probability in [0.1, 0.9]), an independent
                        sign per coordinate, arithmetic mbest, fixed alpha.

Update of coordinate j of particle i:  x' = p +/- alpha * |x - mbest| * J_K(u),  then clipping to [lo, hi].

Random numbers come from numba's Mersenne Twister seeded inside the compiled code (same stream as
numpy.random.RandomState(seed)). They are drawn in blocks, one block per iteration, in the per-particle order
  historical:  fi (d), u (d), sign (1)                 -- exactly the order of QPSO.py
  NO-QPSO:     basis choice (1), fi (d), u (d), sign (d)
The kernel only transforms u (common random numbers): the stream does not depend on the kernel.

Budget: all evaluations count, including initialization; iterations run while a full iteration fits in the
budget; a run stops when f - f_opt <= 1e-8 (last target). Targets are registered at the evaluation that reaches
them, including during initialization (Step 1.1a correction; the search itself is unchanged). Output: evaluation count at which each of the 51
targets f_opt + 10^[2..-8] was first reached (-1 if never).
"""
import math

import numpy as np
from numba import njit

from complexitylab.analysis.measures import TARGETS, record_hits
from complexitylab.benchmarks.bbob import feval
from .kernels import jump

BASE_HISTORICAL = 0
BASE_NOQPSO = 1
BASES = ["historical", "noqpso"]


@njit(error_model="numpy")
def _restrict(v, lo, hi):
    """Same three operations as QPSO.restrict (sign * min(|v|, M) around the centre)."""
    c = (hi + lo) / 2
    M = (hi - lo) / 2
    v = v - c
    if v != v:
        return v                                   # NaN stays NaN, as with np.sign / np.minimum
    s = 1.0 if v > 0 else (-1.0 if v < 0 else 0.0)
    v = s * min(abs(v), M)
    return v + c


def block_size(base, d):
    return 2 * d + 1 if base == BASE_HISTORICAL else 3 * d + 1


@njit(error_model="numpy")
def iterate(prob, fopt, x, pbest, f_pbest, gbest, fg, mbest, R, alpha, kernel, base, lo, hi,
            stats, qmin, forget, targets, hit, cnt):
    """One QPSO iteration with the random block R (modifies the state arrays in place).

    fg: array(1) with f(gbest); mbest: output (mean best of this iteration); stats: array(4) success statistics
    (natural basis s, n; canonical s, n) for NO-QPSO; cnt: array(2) int64 = [evaluations, next target index].
    Returns False when the last target was reached (run finished)."""
    N, d = x.shape
    y = np.zeros(1)
    for j in range(d):                             # mbest = sum(pbest)/popsize, rows added in order
        s = 0.0
        for i in range(N):
            s += pbest[i, j]
        mbest[j] = s / N
    if base == BASE_NOQPSO:
        S = np.zeros((d, d))
        for i in range(N):
            dv = pbest[i] - mbest
            S += np.outer(dv, dv)
        ev, Bf = np.linalg.eigh(S)
        B = np.ascontiguousarray(Bf)
        zg = np.dot(gbest, B)
        zm = np.dot(mbest, B)
        zx = np.empty(d); zp = np.empty(d); zn = np.empty(d)
        blk = 3 * d + 1
    else:
        blk = 2 * d + 1
    for i in range(N):
        r = i * blk
        if base == BASE_HISTORICAL:
            plus = R[r + 2 * d] < 0.5
            for j in range(d):
                fi = R[r + j]
                p = fi * pbest[i, j] + (1 - fi) * gbest[j]
                step = alpha * abs(x[i, j] - mbest[j]) * jump(kernel, R[r + d + j])
                v = p + step if plus else p - step
                x[i, j] = _restrict(v, lo, hi)
            use_pca = False
        else:
            rn = stats[0] / stats[1]; rc = stats[2] / stats[3]
            q = (rn + 1e-12) / (rn + rc + 2e-12)
            q = min(max(q, qmin), 1.0 - qmin)
            use_pca = R[r] < q
            if use_pca:
                zx[:] = np.dot(x[i], B)
                zp[:] = np.dot(pbest[i], B)
                for j in range(d):
                    fi = R[r + 1 + j]
                    p = fi * zp[j] + (1 - fi) * zg[j]
                    step = alpha * abs(zx[j] - zm[j]) * jump(kernel, R[r + 1 + d + j])
                    zn[j] = p + step if R[r + 1 + 2 * d + j] < 0.5 else p - step
                xn = np.dot(B, zn)
                for j in range(d):
                    x[i, j] = _restrict(xn[j], lo, hi)
            else:
                for j in range(d):
                    fi = R[r + 1 + j]
                    p = fi * pbest[i, j] + (1 - fi) * gbest[j]
                    step = alpha * abs(x[i, j] - mbest[j]) * jump(kernel, R[r + 1 + d + j])
                    v = p + step if R[r + 1 + 2 * d + j] < 0.5 else p - step
                    x[i, j] = _restrict(v, lo, hi)
        f_x = feval(prob, x[i], y)
        cnt[0] += 1
        succ = 1.0 if f_x < f_pbest[i] else 0.0
        if f_x < f_pbest[i]:
            pbest[i, :] = x[i, :]
            f_pbest[i] = f_x
        if f_pbest[i] < fg[0]:
            gbest[:] = pbest[i, :]
            fg[0] = f_pbest[i]
            if base == BASE_NOQPSO:
                zg[:] = np.dot(gbest, B)
            cnt[1] = record_hits(fg[0] - fopt, cnt[0], targets, hit, cnt[1])
        if base == BASE_NOQPSO:
            if use_pca:
                stats[0] = forget * stats[0] + succ; stats[1] = forget * stats[1] + 1.0
            else:
                stats[2] = forget * stats[2] + succ; stats[3] = forget * stats[3] + 1.0
        if cnt[1] >= targets.shape[0]:
            return False
    return True


@njit(error_model="numpy")
def run(prob, fopt, lo, hi, d, N, maxevals, seed, kernel, base, alpha, qmin=0.1, forget=0.99):
    """One run; returns (hits[51], final f - f_opt, evaluations used)."""
    np.random.seed(seed)
    targets = TARGETS
    hit = np.full(targets.shape[0], -1, dtype=np.int64)
    cnt = np.zeros(2, dtype=np.int64)
    y = np.zeros(1)
    x = np.empty((N, d))
    for i in range(N):
        for j in range(d):
            x[i, j] = (hi - lo) * np.random.random() + lo
    pbest = x.copy()
    f_pbest = np.empty(N)
    best = np.inf
    for i in range(N):
        f_pbest[i] = feval(prob, x[i], y)
        cnt[0] += 1
        if f_pbest[i] < best:                        # targets are registered at the evaluation that reaches them
            best = f_pbest[i]
            cnt[1] = record_hits(best - fopt, cnt[0], targets, hit, cnt[1])
    g = np.argmin(f_pbest)
    gbest = pbest[g, :].copy()
    fg = np.array([f_pbest[g]])
    blk = 2 * d + 1 if base == BASE_HISTORICAL else 3 * d + 1
    R = np.empty(N * blk)
    mbest = np.empty(d)
    stats = np.array([1.0, 2.0, 1.0, 2.0])
    while cnt[0] + N <= maxevals and cnt[1] < targets.shape[0]:
        for t in range(R.shape[0]):
            R[t] = np.random.random()
        if not iterate(prob, fopt, x, pbest, f_pbest, gbest, fg, mbest, R, alpha, kernel, base, lo, hi,
                       stats, qmin, forget, targets, hit, cnt):
            break
    return hit, fg[0] - fopt, cnt[0]


@njit
def numba_stream(seed, n):
    """First n numbers of numba's generator after np.random.seed(seed) inside compiled code."""
    np.random.seed(seed)
    out = np.empty(n)
    for i in range(n):
        out[i] = np.random.random()
    return out

"""
Tests of natorb.qpso_no (Step 2).

  1. link with Step 1 (sample): without add-ons, V4 = Step 1 NO-QPSO, layout 'historical' = Step 1 historical QPSO
     (N = 100 and N = 40), bit for bit; the full check on the training instances is the linkage block
     (experiments/step2/linkage.py);
  2. V2 never and V3 always uses the natural basis: their runs do not depend on qmin; V4's do;
  3. E1: radius distribution of the quantum jump (r^2 / sigma^2 ~ chi^2 with d + 2n degrees of freedom), of the
     Gaussian control (per-coordinate variance sigma^2 (d + 2n) / d) and equal mean squared radius;
  4. E2: distribution of m; an E2 move changes exactly m canonical coordinates (control) or at most m natural-orbital
     coordinates (quantum);
  5. E3: width update rule (direction, step c^(1/2), tie, kinetic and entropy terms, IQR fallback, clipping);
  6. common random numbers inside a pair: quantum add-on and its control fire on the same moves;
  7. budget and determinism with add-ons.

Run: python tests/test_natorb.py
"""
import math
import os
import sys

import numpy as np
from numba import njit
from scipy import stats as st

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "01_quantum_inspired", "src"))
from complexitylab.analysis import TARGETS  # noqa: E402
from complexitylab.benchmarks.bbob import Problem  # noqa: E402
from natorb import qpso_no as NO  # noqa: E402
from qiopt import qpso_family as QF  # noqa: E402

OFF = (0, 0.0, 0, 0.0, 0, 0.0)


def run(P, d, N, maxevals, seed, alpha, layout, basis, qmin=0.1, addons=OFF):
    return NO.run(P.ptr, P.fopt, P.lower, P.upper, d, N, maxevals, seed, alpha, layout, basis, qmin, 0.99, *addons)


def same(a, b):
    return a[0].tobytes() == b[0].tobytes() and a[1] == b[1] and a[2] == b[2]


def test_link_with_step1_sample():
    n = 0
    for d in (5, 20):
        for f in (2, 8, 12, 17, 22):
            for inst in (6, 9):
                seed = 7_000_003 * f + 1009 * d + inst
                with Problem(f, d, inst) as P:
                    for base, N, layout, basis in ((1, 40, 1, 2), (0, 100, 0, 0), (0, 40, 0, 0)):
                        a = QF.run(P.ptr, P.fopt, P.lower, P.upper, d, N, 1500 * d, seed, 0, base, 0.75)
                        b = run(P, d, N, 1500 * d, seed, 0.75, layout, basis)
                        assert same(a, b), (f, d, inst, base, N)
                        n += 1
    test_link_with_step1_sample.report = f"{n} runs bit for bit"


def test_basis_modes():
    with Problem(10, 5, 6) as P:
        for basis, should_depend in ((0, False), (1, False), (2, True)):
            a = run(P, 5, 40, 6000, 3, 0.75, 1, basis, qmin=0.1)
            b = run(P, 5, 40, 6000, 3, 0.75, 1, basis, qmin=0.45)
            assert same(a, b) != should_depend, basis
        v2 = run(P, 5, 40, 6000, 3, 0.75, 1, 0)
        v3 = run(P, 5, 40, 6000, 3, 0.75, 1, 1)
        assert not same(v2, v3)


@njit
def _e1_samples(seed, e1, d, K):
    np.random.seed(seed)
    g = np.empty(d); w = np.empty(d)
    r2 = np.empty(K); lev = np.empty(K, dtype=np.int64); w0 = np.empty(K)
    for k in range(K):
        lev[k] = NO.e1_draw(e1, d, g, w)
        s = 0.0
        for j in range(d):
            s += w[j] * w[j]
        r2[k] = s
        w0[k] = w[0]
    return r2, lev, w0


def test_e1_distribution():
    s2 = NO.SIGMA_E1 ** 2
    out = []
    for d in (5, 20):
        rq, nq, _ = _e1_samples(5, 1, d, 60000)
        rc, nc, w0 = _e1_samples(5, 2, d, 60000)
        assert np.array_equal(nq, nc)                                   # same levels (common random numbers)
        assert set(np.unique(nq)) == {1, 2, 3}
        for n in (1, 2, 3):
            sel = nq == n
            assert abs(sel.mean() - 1 / 3) < 0.01
            pq = st.kstest(rq[sel] / s2, st.chi2(d + 2 * n).cdf).pvalue
            pc = st.kstest(w0[sel] / math.sqrt(s2 * (d + 2 * n) / d), st.norm.cdf).pvalue
            assert pq > 1e-3 and pc > 1e-3, (d, n, pq, pc)
            mq, mc = rq[sel].mean() / s2, rc[sel].mean() / s2
            assert abs(mq / (d + 2 * n) - 1) < 0.02 and abs(mc / (d + 2 * n) - 1) < 0.02, (mq, mc)
            out.append(f"d{d} n{n}: E[r2]/s2 {mq:.2f}/{mc:.2f} (exp {d + 2 * n})")
    test_e1_distribution.report = "; ".join(out[:3]) + " ..."


@njit
def _e2_samples(seed, d, K):
    np.random.seed(seed)
    idx = np.empty(d, dtype=np.int64)
    ms = np.empty(K, dtype=np.int64); first = np.empty(K, dtype=np.int64); distinct = True
    for k in range(K):
        m = NO.e2_draw(d, idx)
        ms[k] = m; first[k] = idx[0]
        for a in range(m):
            for b in range(a + 1, m):
                if idx[a] == idx[b]:
                    distinct = False
    return ms, first, distinct


def test_e2_draw():
    ms, first, distinct = _e2_samples(9, 5, 200000)
    assert distinct
    freq = [float((ms == m).mean()) for m in (1, 2, 3)]
    assert abs(freq[0] - 0.60) < 0.005 and abs(freq[1] - 0.28) < 0.005 and abs(freq[2] - 0.12) < 0.005, freq
    cnt = np.bincount(first, minlength=5) / first.size
    assert np.all(np.abs(cnt - 0.2) < 0.005), cnt
    test_e2_draw.report = "m freq %.3f %.3f %.3f" % tuple(freq)


def _one_iteration(P, d, e2, seed=4, N=40, alpha=0.3):
    np.random.seed(seed)
    x = P.lower + (P.upper - P.lower) * np.random.rand(N, d)
    pbest = x.copy(); fpb = np.array([P(v) for v in x]); g = int(np.argmin(fpb))
    gbest = pbest[g].copy(); fg = np.array([fpb[g]])
    mbest = np.empty(d); R = np.random.rand(N * (3 * d + 1)); stats = np.array([1.0, 2.0, 1.0, 2.0])
    hit = np.full(51, -1, dtype=np.int64); cnt = np.array([N, 0], dtype=np.int64)
    pb0 = pbest.copy(); m0 = pb0.mean(axis=0)
    S = sum(np.outer(p - m0, p - m0) for p in pb0)
    B = np.linalg.eigh(S)[1]
    diag = np.zeros(NO.N_DIAG)
    NO.iterate(P.ptr, P.fopt, x, pbest, fpb, gbest, fg, mbest, R, alpha, 1, 2, P.lower, P.upper, stats, 0.1, 0.99,
               TARGETS, hit, cnt, 0, 0.0, e2, 1.0, 0, np.ones(N), np.empty(N), diag)
    return x, pb0, B, diag


def test_e2_moves():
    d = 10                                           # a BBOB dimension (2, 3, 5, 10, 20, 40)
    with Problem(15, d, 6) as P:
        x, pb0, B, diag = _one_iteration(P, d, 2)
        changed = (x != pb0).sum(axis=1)
        assert diag[1] == 40 and np.all((changed >= 1) & (changed <= 3)), changed
        x, pb0, B, diag = _one_iteration(P, d, 1)
        inside = np.all((x > P.lower) & (x < P.upper), axis=1)
        z = np.abs((x - pb0) @ B)
        nz = (z > 1e-9 * (1 + np.abs(pb0 @ B))).sum(axis=1)
        assert diag[1] == 40 and np.all(nz[inside] <= 3) and np.all(nz[inside] >= 1), nz
        test_e2_moves.report = f"canonical changed coords {np.bincount(changed)[1:].tolist()}, " \
                               f"natural nonzero orbitals {np.bincount(nz[inside])[1:].tolist()}"


def test_e3_update():
    c = NO.C_E3
    f = np.arange(40, dtype=np.float64)
    half = np.array([0] * 20 + [1] * 20)                                  # 'up' half (kappa c) has lower f
    assert math.isclose(NO.kappa_update(1.0, f, half, 3, 0.0, 100, 1000), math.sqrt(c))
    assert math.isclose(NO.kappa_update(1.0, f, 1 - half, 3, 0.0, 100, 1000), 1 / math.sqrt(c))
    flat = np.ones(40)
    assert NO.kappa_update(2.0, flat, half, 3, 0.0, 100, 1000) == 2.0     # no spread: no update
    tie = np.array([0.0, 1.0] * 20)
    assert NO.kappa_update(2.0, tie, np.array([0, 1] * 10 + [1, 0] * 10), 3, 0.0, 100, 1000) == 2.0   # equal means
    # kinetic term favours the wider half: with the up half worse by a little, a large hbar still moves kappa up
    ff = np.concatenate([np.full(20, 0.1), np.zeros(20)]) + np.tile([0.0, 1.0], 20)
    assert NO.kappa_update(1.0, ff, half, 3, 0.0, 0, 1000) < 1.0
    assert NO.kappa_update(1.0, ff, half, 1, 1.0, 0, 1000) > 1.0
    assert NO.kappa_update(1.0, ff, half, 1, 1.0, 1000, 1000) < 1.0      # hbar_t = 0 at the end of the budget
    assert NO.kappa_update(1.0, ff, half, 2, 1.0, 0, 1000) > 1.0          # entropy term also favours width
    # IQR fallback: IQR = 0 but standard deviation > 0
    g = np.zeros(40); g[0] = -5.0; g[39] = 5.0
    assert NO.kappa_update(1.0, g, half, 3, 0.0, 0, 1000) > 1.0
    assert NO.kappa_update(9.9, f, half, 3, 0.0, 0, 1000) == NO.KAPPA_MAX
    assert NO.kappa_update(0.105, f, 1 - half, 3, 0.0, 0, 1000) == NO.KAPPA_MIN


def test_common_random_numbers_in_pairs():
    d = 5
    with Problem(15, d, 6) as P:                                           # not solved: same number of iterations
        a = run(P, d, 40, 20000, 7, 0.75, 1, 2, addons=(1, 0.2, 0, 0.0, 0, 0.0))
        b = run(P, d, 40, 20000, 7, 0.75, 1, 2, addons=(2, 0.2, 0, 0.0, 0, 0.0))
        assert a[2] == b[2] == 20000 and a[3][0] == b[3][0] > 0, (a[3], b[3])
        a = run(P, d, 40, 20000, 7, 0.75, 1, 2, addons=(0, 0.0, 1, 0.3, 0, 0.0))
        b = run(P, d, 40, 20000, 7, 0.75, 1, 2, addons=(0, 0.0, 2, 0.3, 0, 0.0))
        assert a[2] == b[2] == 20000 and a[3][1] == b[3][1] > 0, (a[3], b[3])
        ks = [run(P, d, 40, 20000, 7, 0.75, 1, 2, addons=(0, 0.0, 0, 0.0, e3, 0.3))[3] for e3 in (1, 2, 3)]
        assert all(0.1 <= k[3] <= k[2] <= k[4] <= 10 for k in ks)
        test_common_random_numbers_in_pairs.report = f"kappa final {[round(k[2], 3) for k in ks]}"


def test_budget_and_determinism():
    for f, d in ((1, 5), (8, 20), (21, 5)):
        with Problem(f, d, 7) as P:
            for addons in ((1, 0.1, 0, 0.0, 0, 0.0), (0, 0.0, 1, 0.2, 0, 0.0), (0, 0.0, 0, 0.0, 1, 0.3),
                           (1, 0.1, 1, 0.2, 1, 0.3), (2, 0.1, 2, 0.2, 2, 0.3)):
                a = run(P, d, 40, 3000 * d, 11, 0.75, 1, 2, addons=addons)
                b = run(P, d, 40, 3000 * d, 11, 0.75, 1, 2, addons=addons)
                assert same(a, b) and a[3].tobytes() == b[3].tobytes()
                assert a[2] <= 3000 * d
                h = a[0]
                assert np.all(np.diff(h[h >= 0]) >= 0)
                if h[-1] < 0:
                    assert a[2] > 3000 * d - 40


if __name__ == "__main__":
    failed = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("PASS ", name, getattr(fn, "report", ""))
            except AssertionError as e:
                failed += 1
                print("FAIL ", name, "->", e)
    print("ALL PASSED" if not failed else f"{failed} FAILED")
    sys.exit(1 if failed else 0)

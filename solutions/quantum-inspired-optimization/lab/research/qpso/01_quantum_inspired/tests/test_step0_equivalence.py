"""
Equivalence of the fast numba implementation (src/qiopt/qpso_family.py, base 'historical', kernel 'laplace')
with the Step 0 baseline (00_original/QPSO.py), on official BBOB functions (training instance 6).

Level I    random stream: numba's generator seeded inside compiled code produces the same numbers as
           numpy.random.RandomState(seed).
Level II   local dynamics, lockstep: for every iteration of a QPSO.py run, the numba iteration is started from
           the recorded Python state and fed the same random numbers. Then
             - mbest is bitwise identical;
             - if every log(1/u) of the iteration is bitwise identical in NumPy and in numba, the whole new state
               (x, pbest, f_pbest, gbest, f_gbest) is bitwise identical;
             - otherwise positions differ only by rounding: |dx| <= 1e-12 * (hi - lo), with the same pbest/gbest
               decisions (a decision may only flip on an exact near-tie, which is counted and reported).
Level III  global behaviour: complete runs of QPSO.py and of the numba implementation (same seeds, 24 functions,
           d = 5 and 20, 20 seeds, 20 particles, 100 iterations). This level detects differences; it is not a formal
           equivalence test (no equivalence margin). Acceptance criteria, fixed in advance:
             - no function with a Holm-significant difference (paired Wilcoxon on log10 final error, alpha 0.05);
             - pooled mean difference of the score (fraction of the 51 targets reached) with a 95% cluster
               bootstrap CI that contains 0 and |mean difference| < 0.01.
           Trajectories are expected to separate after the first 1-ulp difference of log; this level checks that
           the separation does not change the behaviour of the algorithm.

Run: python tests/test_step0_equivalence.py
"""
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "00_original"))
import QPSO  # noqa: E402  (Step 0 baseline, unchanged)
from complexitylab.analysis import TARGETS, compare_paired, holm, wilcoxon_paired  # noqa: E402
from complexitylab.benchmarks.bbob import Problem  # noqa: E402
from qiopt import kernels  # noqa: E402
from qiopt import qpso_family as QF  # noqa: E402

LO, HI, ALPHA, INST = -5.0, 5.0, 0.75, 6
NEVER = np.array([-np.inf])        # target that is never reached: lockstep iterations never stop early
REPORT = {}


def test_level1_stream():
    for seed in (0, 1, 2, 42, 2026, 123456789):
        a = QF.numba_stream(seed, 200000)
        b = np.random.RandomState(seed).rand(200000)
        assert a.tobytes() == b.tobytes(), f"seed {seed}: streams differ"


def _lockstep(fid, d, seed, N=20, T=30):
    P = Problem(fid, d, INST)
    res = QPSO.qpso(func=P, popsize=N, maxiter=T, dimension=d, irange_l=-5, irange_r=5, xmin=-5, xmax=5,
                    alpha=ALPHA, seed=seed, record=True)
    rs = np.random.RandomState(seed)
    rs.rand(N * d)                                         # initialization draws
    blk = 2 * d + 1
    out = dict(iters=0, identical_log_iters=0, bitwise_ok=0, max_dx=0.0, decision_flips=0)
    for n in range(T):
        Rn = rs.rand(N * blk)
        st = res.initial if n == 0 else res.trace[n - 1]
        x, pbest = st["x"].copy(), st["pbest"].copy()
        f_pbest, gbest = st["f_pbest"].copy(), np.array(st["gbest"], dtype=float).copy()
        fg = np.array([st["f_gbest"]], dtype=float)
        mbest = np.empty(d)
        QF.iterate(P.ptr, P.fopt, x, pbest, f_pbest, gbest, fg, mbest, Rn, ALPHA, 0, QF.BASE_HISTORICAL, LO, HI,
                   np.array([1.0, 2.0, 1.0, 2.0]), 0.1, 0.99, NEVER, np.full(1, -1, dtype=np.int64),
                   np.zeros(2, dtype=np.int64))
        ref = res.trace[n]
        assert mbest.tobytes() == np.asarray(ref["mbest"], float).tobytes(), f"f{fid} d{d} s{seed} it{n}: mbest"
        u = Rn.reshape(N, blk)[:, d:2 * d].ravel()
        logs_equal = kernels.jumps(0, u).tobytes() == np.log(1. / u).tobytes()
        same = all(np.asarray(a, float).tobytes() == np.asarray(b, float).tobytes()
                   for a, b in [(x, ref["x"]), (pbest, ref["pbest"]), (f_pbest, ref["f_pbest"]),
                                (gbest, ref["gbest"]), (fg[0], ref["f_gbest"])])
        out["iters"] += 1
        if logs_equal:
            out["identical_log_iters"] += 1
            assert same, f"f{fid} d{d} s{seed} it{n}: logs identical but states differ"
            out["bitwise_ok"] += 1
        else:
            dx = np.abs(x - ref["x"]).max()
            out["max_dx"] = max(out["max_dx"], dx)
            assert dx <= 1e-12 * (HI - LO), f"f{fid} d{d} s{seed} it{n}: |dx| = {dx:.2e}"
            moved_py = ref["f_pbest"] != st["f_pbest"]
            moved_nb = f_pbest != st["f_pbest"]
            out["decision_flips"] += int((moved_py != moved_nb).sum())
    P.free()
    return out


def test_level2_lockstep():
    tot = dict(iters=0, identical_log_iters=0, bitwise_ok=0, max_dx=0.0, decision_flips=0)
    for fid, d in [(1, 2), (8, 5), (15, 5), (21, 5), (10, 20), (16, 20)]:
        for seed in (0, 1, 2):
            r = _lockstep(fid, d, seed)
            for k in tot:
                tot[k] = max(tot[k], r[k]) if k == "max_dx" else tot[k] + r[k]
    assert tot["decision_flips"] <= 0.001 * tot["iters"] * 20, tot
    REPORT["level2"] = tot


def test_level3_statistical(seeds=20, N=20, T=100):
    t0 = time.time()
    pvals, rows = [], []
    S_py, S_nb, n_bitwise = [], [], 0
    for d in (5, 20):
        for fid in range(1, 25):
            P = Problem(fid, d, INST)
            e_py, e_nb = [], []
            for s in range(seeds):
                res = QPSO.qpso(func=P, popsize=N, maxiter=T, dimension=d, irange_l=-5, irange_r=5,
                                xmin=-5, xmax=5, alpha=ALPHA, seed=s)
                _, err_nb, _ = QF.run(P.ptr, P.fopt, LO, HI, d, N, N + N * T, s, 0, QF.BASE_HISTORICAL, ALPHA)
                e_py.append(max(res.f_gbest - P.fopt, 1e-8)); e_nb.append(max(err_nb, 1e-8))
                n_bitwise += int(res.f_gbest - P.fopt == err_nb)
            P.free()
            e_py, e_nb = np.array(e_py), np.array(e_nb)
            pvals.append(wilcoxon_paired(np.log10(e_py), np.log10(e_nb)))
            S_py.append((TARGETS[None, :] >= e_py[:, None]).mean(axis=1))
            S_nb.append((TARGETS[None, :] >= e_nb[:, None]).mean(axis=1))
    adj, rej = holm(pvals)
    c = compare_paired(np.array(S_py), np.array(S_nb), n_boot=10000)
    REPORT["level3"] = dict(functions_tested=len(pvals), holm_rejections=int(rej.sum()), min_adj_p=float(adj.min()),
                            mean_score_diff=c["mean_diff"], ci=(c["ci_low"], c["ci_high"]),
                            final_errors_identical=f"{n_bitwise}/{len(pvals) * seeds}", seconds=round(time.time() - t0))
    assert rej.sum() == 0, REPORT["level3"]
    assert c["ci_low"] <= 0 <= c["ci_high"] and abs(c["mean_diff"]) < 0.01, REPORT["level3"]


if __name__ == "__main__":
    import platform
    print(f"Python {platform.python_version()}, NumPy {np.__version__}, {platform.machine()}, {platform.system()}")
    failed = 0
    for name, fn in [("level I   random stream", test_level1_stream),
                     ("level II  lockstep local dynamics", test_level2_lockstep),
                     ("level III global behaviour: no detected difference", test_level3_statistical)]:
        try:
            fn()
            print("PASS ", name)
        except AssertionError as e:
            failed += 1
            print("FAIL ", name, "->", e)
    for k, v in REPORT.items():
        print(f"  {k}: {v}")
    print("ALL PASSED" if not failed else f"{failed} FAILED")
    sys.exit(1 if failed else 0)

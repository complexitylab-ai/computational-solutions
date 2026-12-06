"""
Bookkeeping of qpso_family.run (Step 1.1a).

  1. targets reached during initialization are registered at the evaluation that reaches them;
  2. the budget is never exceeded and a run stops at the last target;
  3. determinism: the same seed gives bitwise identical output;
  4. common random numbers: the initial swarm does not depend on the kernel.

Run: python tests/test_qpso_family.py
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
from complexitylab.analysis import TARGETS  # noqa: E402
from complexitylab.benchmarks.bbob import Problem  # noqa: E402
from qiopt import qpso_family as QF  # noqa: E402


def expected_init_hits(P, d, N, seed):
    r = np.random.RandomState(seed).rand(N * d).reshape(N, d)
    x = (P.upper - P.lower) * r + P.lower
    hit = np.full(51, -1); best = np.inf; k = 0
    for i in range(N):
        f = P(x[i])
        if f < best:
            best = f
            while k < 51 and best - P.fopt <= TARGETS[k]:
                hit[k] = i + 1; k += 1
    return hit


def test_initial_targets():
    n_checked = 0
    for fid, d in [(1, 2), (5, 2), (21, 2), (1, 5)]:
        with Problem(fid, d, 6) as P:
            for seed in range(5):
                for base, N in ((0, 100), (1, 40)):
                    hit, _, ev = QF.run(P.ptr, P.fopt, P.lower, P.upper, d, N, N, seed, 0, base, 0.75)
                    assert ev == N
                    exp = expected_init_hits(P, d, N, seed)
                    assert np.array_equal(hit, exp), (fid, d, seed, base, hit[:8], exp[:8])
                    n_checked += int((exp > 0).sum())
    assert n_checked > 50                      # the check covered many targets reached during initialization
    test_initial_targets.report = f"{n_checked} targets reached during initialization checked"


def test_budget_and_stop():
    for fid, d in [(1, 5), (3, 5), (21, 20)]:
        with Problem(fid, d, 7) as P:
            for kernel in range(7):
                for base, N in ((0, 100), (1, 40)):
                    B = 5000
                    hit, err, ev = QF.run(P.ptr, P.fopt, P.lower, P.upper, d, N, B, 3, kernel, base, 0.75)
                    assert ev <= B
                    assert np.all(np.diff(hit[hit >= 0]) >= 0)          # hits are non-decreasing
                    if hit[-1] >= 0:                                     # stop right after the last target
                        assert ev == hit[-1] or (hit[-1] <= N and ev == N), (ev, hit[-1])
                    else:                                                # otherwise: all full iterations used
                        assert ev % N == 0 and ev + N > B, (ev, B)


def test_determinism_and_crn():
    with Problem(15, 5, 8) as P:
        for kernel in range(7):
            for base in (0, 1):
                a = QF.run(P.ptr, P.fopt, P.lower, P.upper, 5, 40, 4000, 11, kernel, base, 0.9)
                b = QF.run(P.ptr, P.fopt, P.lower, P.upper, 5, 40, 4000, 11, kernel, base, 0.9)
                assert a[0].tobytes() == b[0].tobytes() and a[1] == b[1] and a[2] == b[2]
        # initial swarm (budget = N, no iteration) identical for all kernels
        ref = QF.run(P.ptr, P.fopt, P.lower, P.upper, 5, 40, 40, 11, 0, 1, 0.9)
        for kernel in range(1, 7):
            r = QF.run(P.ptr, P.fopt, P.lower, P.upper, 5, 40, 40, 11, kernel, 1, 0.9)
            assert r[0].tobytes() == ref[0].tobytes() and r[1] == ref[1]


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

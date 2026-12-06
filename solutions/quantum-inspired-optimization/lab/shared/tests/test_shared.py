"""Tests of the shared package.   Run: python tests/test_shared.py   (or pytest)"""
import sys

import numpy as np


def test_bbob_matches_cocoex():
    try:
        import cocoex  # noqa: F401
    except ImportError:
        test_bbob_matches_cocoex.report = "SKIPPED: cocoex not installed (pip install coco-experiment==2.8.4)"
        return
    from complexitylab.benchmarks.bbob import verify_against_cocoex
    n, maxdiff = verify_against_cocoex(dims=(2, 5, 20), instances=(1, 6, 10, 71, 81, 95), n_points=3)
    assert n == 24 * 3 * 6 and maxdiff == 0.0, (n, maxdiff)


def test_bbob_instance_sets_distinct():
    from complexitylab.benchmarks.bbob import Problem, TRAINING_INSTANCES, HOLDOUT_INSTANCES, HISTORICAL_INSTANCES
    assert not set(TRAINING_INSTANCES) & set(HOLDOUT_INSTANCES)
    assert not set(TRAINING_INSTANCES) & set(HISTORICAL_INSTANCES)
    assert not set(HOLDOUT_INSTANCES) & set(HISTORICAL_INSTANCES)
    x = np.full(5, 0.3)
    for fid in (1, 15, 21):
        vals = set()
        for inst in TRAINING_INSTANCES + HOLDOUT_INSTANCES + HISTORICAL_INSTANCES:
            with Problem(fid, 5, inst) as P:
                vals.add((round(P.fopt, 12), round(P(x), 9)))
        assert len(vals) == 35, f"f{fid}: instances not distinct"


def test_measures():
    from complexitylab.analysis import TARGETS, score, auc, ecdf_curve
    assert TARGETS.size == 51 and TARGETS[0] == 100.0 and abs(TARGETS[-1] - 1e-8) < 1e-22
    h = np.full(51, -1); h[:10] = 5; h[10:20] = 50000
    assert score(h) == 20 / 51
    d = 5
    expect = (10 * (1 - np.log10(1) / 4) + 10 * (1 - np.log10(10000) / 4)) / 51
    assert abs(auc(h, d) - expect) < 1e-15
    xs, y = ecdf_curve(h, d, np.array([0.0, 3.99, 4.0]))
    assert np.allclose(y, [10 / 51, 10 / 51, 20 / 51])


def test_holm():
    from complexitylab.analysis import holm
    adj, rej = holm([0.01, 0.04, 0.03, 0.005])
    assert np.allclose(adj, [0.03, 0.06, 0.06, 0.02]) and list(rej) == [True, False, False, True]


def test_signflip_exact():
    import itertools
    from complexitylab.analysis import signflip_exact
    rng = np.random.default_rng(7)
    for F in (1, 2, 5, 10, 13):
        for _ in range(5):
            a = rng.integers(0, 52, size=(F, 3)); b = rng.integers(0, 52, size=(F, 3))
            D = (b - a).sum(axis=1); T = abs(D.sum())
            brute = sum(abs(np.dot(s, D)) >= T for s in itertools.product((-1, 1), repeat=F)) / 2 ** F
            assert signflip_exact(a, b) == brute, (F, D)
    a = np.zeros((24, 15), dtype=np.int64); b = a + 1                      # all functions better: p = 2 / 2^24
    assert signflip_exact(a, b) == 2 / 2 ** 24
    assert signflip_exact(a, a) == 1.0


def test_paired_stats():
    from complexitylab.analysis import compare_paired
    rng = np.random.default_rng(1)
    a = rng.random((24, 15))
    r = compare_paired(a, a + 0.05, n_boot=2000)             # constant shift: degenerate CI at 0.05
    assert abs(r["mean_diff"] - 0.05) < 1e-12 and abs(r["ci_low"] - 0.05) < 1e-12 and abs(r["ci_high"] - 0.05) < 1e-12
    assert r["p_wilcoxon"] < 1e-6 and r["n_better"] == 360 and r["p_signflip"] == 2 / 2 ** 24
    b = a + 0.02 + 0.1 * rng.standard_normal((24, 1))            # function-level noise: CI must widen
    r2 = compare_paired(a, b, n_boot=4000)
    assert r2["ci_high"] - r2["ci_low"] > 0.04 and r2["ci_low"] < r2["mean_diff"] < r2["ci_high"]
    r0 = compare_paired(a, a.copy(), n_boot=2000)
    assert r0["mean_diff"] == 0 and r0["p_wilcoxon"] == 1.0


if __name__ == "__main__":
    failed = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn(); print("PASS ", name, getattr(fn, "report", ""))
            except AssertionError as e:
                failed += 1; print("FAIL ", name, "->", e)
    print("ALL PASSED" if not failed else f"{failed} FAILED")
    sys.exit(1 if failed else 0)

"""
Statistical link between the new NO-QPSO implementation (qpso_family, base 'noqpso', kernel 'laplace', alpha 0.75,
N = 40) and the previous implementation used in the 2026-12-02 BBOB ablation (configuration "B2-coord-unif-fix",
results in data/qpso/raw/2026-12-02_bbob_ablation/).

The two implementations draw random numbers in a different order, so runs are not identical. Historical instances
(1-5, 71-80), budget 1e4*d, one run per instance, as before. Acceptance (fixed in advance): paired Wilcoxon p >= 0.01
on the per-instance score and a 95% cluster-bootstrap CI of the mean score difference that contains 0. A pass means
that no statistically significant difference was detected; it is NOT a test of equivalence (no margin was set).

Run: python tests/test_noqpso_vs_previous.py [5] [20]      (default: d = 5)
"""
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
from complexitylab.analysis import compare_paired, score  # noqa: E402
from complexitylab.benchmarks.bbob import HISTORICAL_INSTANCES, Problem  # noqa: E402
from qiopt import qpso_family as QF  # noqa: E402

DATA = os.path.join(HERE, "..", "..", "..", "..", "..", "data", "qpso", "raw", "2026-12-02_bbob_ablation")


def run_dim(d):
    old = np.load(os.path.join(DATA, f"bbob_qpso_d{d}.npy"), allow_pickle=True).item()["H"]["B2-coord-unif-fix"]
    new = np.full_like(old, -1)
    t0 = time.time()
    for f in range(1, 25):
        for k, inst in enumerate(HISTORICAL_INSTANCES):
            with Problem(f, d, inst) as P:
                hit, _, _ = QF.run(P.ptr, P.fopt, P.lower, P.upper, d, 40, 10000 * d, 7_000_003 * f + 1009 * d + inst,
                                   0, QF.BASE_NOQPSO, 0.75)
            new[f - 1, k] = hit
    c = compare_paired(score(old), score(new))
    return c, time.time() - t0


if __name__ == "__main__":
    dims = [int(a) for a in sys.argv[1:]] or [5]
    failed = 0
    for d in dims:
        c, sec = run_dim(d)
        ok = c["p_wilcoxon"] >= 0.01 and c["ci_low"] <= 0 <= c["ci_high"]
        failed += not ok
        print(("PASS " if ok else "FAIL ") + f"d={d}: mean score new - previous = {c['mean_diff']:+.4f} "
              f"[95% CI {c['ci_low']:+.4f}, {c['ci_high']:+.4f}], Wilcoxon p = {c['p_wilcoxon']:.3f}, "
              f"better/worse/equal {c['n_better']}/{c['n_worse']}/{c['n_equal']}  ({sec:.0f}s)")
    print("ALL PASSED" if not failed else f"{failed} FAILED")
    sys.exit(1 if failed else 0)

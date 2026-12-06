"""
Pure functions of the Step 1.2 analysis (tested in tests/test_step1_2_analysis.py).

Data unit: for one configuration (base, kernel, alpha, dimension) and a set of instances, an integer array
counts[function, instance] = number of the 51 targets reached within the budget (score = counts / 51).
"""
import numpy as np

from complexitylab.analysis import auc, compare_paired, holm
from config import N_TARGETS


def counts_and_auc(results, d):
    """results: list (functions) of lists (instances) of run results -> (int counts, float auc), arrays F x I."""
    hits = np.array([[r["hits"] for r in row] for row in results], dtype=np.int64)
    return (hits >= 0).sum(axis=-1).astype(np.int64), auc(hits, d)


def select_alpha(rows):
    """Series-B tuning rule (protocol §5, Amendment 1; integer criterion as requested in the review of 1.1a).
    rows: list of dicts with keys alpha, targets (int, total over training runs), auc (float, total).
    Highest total targets; ties -> highest total AUC; remaining ties -> smallest alpha."""
    return sorted(rows, key=lambda r: (-r["targets"], -r["auc"], r["alpha"]))[0]


def family(reference, others, labels, alpha_fwer=0.05, n_boot=10000):
    """One Holm family: each of `others` vs `reference` (int count arrays F x I).
    Primary: exact sign-flip test over functions; Holm within the family. Effects in score units (fraction of
    targets): mean paired difference with function-cluster bootstrap CI."""
    out = []
    for lab, arr in zip(labels, others):
        c = compare_paired(reference, arr, n_boot=n_boot)
        out.append(dict(label=lab, mean_diff=c["mean_diff"] / N_TARGETS, ci_low=c["ci_low"] / N_TARGETS,
                        ci_high=c["ci_high"] / N_TARGETS, p_signflip=c["p_signflip"], p_wilcoxon=c["p_wilcoxon"],
                        n_better=c["n_better"], n_worse=c["n_worse"], n_equal=c["n_equal"]))
    adj, rej = holm([r["p_signflip"] for r in out], alpha=alpha_fwer)
    for r, a, j in zip(out, adj, rej):
        r["p_holm"] = float(a)
        r["significant"] = bool(j)
    return out

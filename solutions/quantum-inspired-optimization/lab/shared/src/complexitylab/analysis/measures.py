"""
Target-based performance measures (COCO style).

A run is summarised by `hits`: for each target f_opt + 10^k, k = 2, 1.8, ..., -8 (51 targets), the number of
function evaluations at which the best-so-far value first reached the target, or -1 if never reached.

  score(hits)   fraction of the 51 targets reached within the budget          (primary measure of the study)
  auc(hits, d)  area under the run's ECDF over log10(evaluations / d) in [0, log10(budget/d)], normalised to 1
  ecdf_curve    fraction of (run, target) pairs reached as a function of evaluations / d
"""
import numpy as np
from numba import njit

TARGETS = 10.0 ** np.linspace(2, -8, 51)


@njit
def record_hits(best_minus_fopt, evals, targets, hit, k):
    """Update `hit` after a new best-so-far value; returns the index of the next unreached target."""
    while k < targets.shape[0] and best_minus_fopt <= targets[k]:
        hit[k] = evals
        k += 1
    return k


def score(hits):
    """Fraction of targets reached; hits has shape (..., 51)."""
    return (np.asarray(hits) >= 0).mean(axis=-1)


def auc(hits, d, budget_multiplier=1e4):
    """Normalised area under the per-run ECDF on log10(evals/d) in [0, log10(budget_multiplier)]."""
    h = np.asarray(hits)
    L = np.log10(budget_multiplier)
    v = np.where(h >= 0, np.clip(1.0 - np.log10(np.maximum(h, 1) / d) / L, 0.0, 1.0), 0.0)
    return v.mean(axis=-1)


def ecdf_curve(hits, d, xs=None):
    """xs: grid of log10(evals/d); returns (xs, fraction of (run, target) pairs reached by evals = d*10^x)."""
    h = np.asarray(hits).ravel()
    if xs is None:
        xs = np.linspace(0, 4, 401)
    lg = np.where(h >= 0, np.log10(np.maximum(h, 1) / d), np.inf)
    lg.sort()
    return xs, np.searchsorted(lg, xs, side="right") / lg.size

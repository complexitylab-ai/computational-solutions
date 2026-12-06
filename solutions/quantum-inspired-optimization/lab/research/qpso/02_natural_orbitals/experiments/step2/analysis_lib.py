"""
Pure functions of the Step 2 selection and analysis (tested in tests/test_step2_analysis.py).

Data unit: for one configuration and dimension, integer counts[function, instance] = number of the 51 targets
reached within the budget (score = counts / 51), and auc[function, instance].

  counts_and_auc              results -> (counts, auc)
  select_best                 selection rule of Step 1.2: total targets -> total AUC -> smaller parameter value
  signflip_exact_greater      one-sided exact sign-flip test over functions (gate)
  stratified_signflip_mc      two-sided Monte Carlo sign-flip over instances, stratified by function (F3)
  family                      one Holm family of two-sided paired comparisons, as in Step 1.2 (F1, F2, F4, F5)
  gate_decision               the pass rule of the gate (protocol, Section 5, step 4)
"""
import numpy as np

from complexitylab.analysis import auc, compare_paired, holm
from complexitylab.analysis.stats import cluster_bootstrap_ci
from config import N_TARGETS


def counts_and_auc(results, d):
    """results: list (functions) of lists (instances) of run results -> (int counts, float auc), arrays F x I."""
    hits = np.array([[r["hits"] for r in row] for row in results], dtype=np.int64)
    return (hits >= 0).sum(axis=-1).astype(np.int64), auc(hits, d)


def select_best(rows):
    """rows: dicts with keys value (parameter; None allowed only if it is the only row), targets (int total),
    auc (float total). Highest total targets; ties -> highest total AUC; remaining ties -> smaller value."""
    if len(rows) == 1:
        return rows[0]
    return sorted(rows, key=lambda r: (-r["targets"], -r["auc"], r["value"]))[0]


def _all_sums(v):
    sums = np.zeros(1, dtype=np.int64)
    for x in v:
        sums = np.concatenate([sums + x, sums - x])
    return sums


def signflip_exact_greater(a, b):
    """One-sided exact sign-flip test of H1: b > a. a, b: integer arrays (functions, instances).
    D_f = sum over instances of (b - a); T = sum_f D_f; p = #{s in {-1,1}^F : sum_f s_f D_f >= T} / 2^F."""
    D = (np.asarray(b, dtype=np.int64) - np.asarray(a, dtype=np.int64))
    if D.ndim == 1:
        D = D[:, None]
    D = D.sum(axis=1)
    F = D.shape[0]
    if F > 30:
        raise ValueError("exact enumeration supports up to 30 clusters")
    T = int(D.sum())
    h = F // 2
    A = _all_sums(D[:h])
    B = np.sort(_all_sums(D[h:]))
    ge = B.size - np.searchsorted(B, T - A, side="left")
    return float(ge.sum()) / float(2 ** F)


def stratified_signflip_mc(a, b, draws, seed, chunk=20000):
    """Two-sided Monte Carlo sign-flip test over instance-level paired differences, stratified by function (each
    function's instance differences are flipped independently). a, b: arrays (functions, instances).
    T = |sum of all differences|; p = (1 + #{|T*| >= T}) / (1 + draws)."""
    d = (np.asarray(b, dtype=np.int64) - np.asarray(a, dtype=np.int64)).ravel()
    T = abs(int(d.sum()))
    if T == 0:
        return 1.0
    rng = np.random.default_rng(seed)
    hits, done = 0, 0
    while done < draws:
        n = min(chunk, draws - done)
        s = rng.integers(0, 2, size=(n, d.size), dtype=np.int8) * 2 - 1
        hits += int((np.abs(s.astype(np.int64) @ d) >= T).sum())
        done += n
    return (1 + hits) / (1 + draws)


def family(reference, others, labels, alpha_fwer=0.05, n_boot=10000):
    """One Holm family (as in Step 1.2): each of `others` vs `reference` (int count arrays F x I). Primary: exact
    two-sided sign-flip test over functions; Holm within the family. Effects in score units: mean paired difference
    with function-cluster bootstrap CI."""
    out = []
    for lab, arr in zip(labels, others):
        c = compare_paired(reference, arr, n_boot=n_boot)
        out.append(dict(label=lab, mean_diff=c["mean_diff"] / N_TARGETS, ci_low=c["ci_low"] / N_TARGETS,
                        ci_high=c["ci_high"] / N_TARGETS, p_signflip=c["p_signflip"], p_wilcoxon=c["p_wilcoxon"],
                        n_better=c["n_better"], n_worse=c["n_worse"], n_equal=c["n_equal"]))
    adj, rej = holm([r["p_signflip"] for r in out], alpha=alpha_fwer)
    for r, p, j in zip(out, adj, rej):
        r["p_holm"] = float(p)
        r["significant"] = bool(j)
    return out


def function_counts(a, b):
    """Functions with a higher / lower / equal total count of b vs a."""
    D = (np.asarray(b, dtype=np.int64) - np.asarray(a, dtype=np.int64)).sum(axis=1)
    return int((D > 0).sum()), int((D < 0).sum()), int((D == 0).sum())


def gate_tests(pairs, alpha_fwer, n_boot=10000):
    """pairs: {(add-on, d): (counts V4, counts V4 + add-on)}. One-sided exact sign-flip over functions, Holm over
    the whole gate family. Returns {(add-on, d): dict(mean_diff, ci, p, p_holm, significant, ...)}."""
    keys = sorted(pairs)
    out = {}
    for k in keys:
        a, b = pairs[k]
        mean, lo, hi = cluster_bootstrap_ci(a, b, n_boot=n_boot)
        nb, nw, ne = function_counts(a, b)
        out[k] = dict(mean_diff=mean / N_TARGETS, ci_low=lo / N_TARGETS, ci_high=hi / N_TARGETS,
                      p_one_sided=signflip_exact_greater(a, b), functions_better=nb, functions_worse=nw,
                      functions_equal=ne)
    adj, rej = holm([out[k]["p_one_sided"] for k in keys], alpha=alpha_fwer)
    for k, p, j in zip(keys, adj, rej):
        out[k]["p_holm"] = float(p)
        out[k]["significant"] = bool(j)
    return out


def gate_decision(tests, addon, dims, min_improvement, max_harm):
    """Pass rule: in at least one dimension mean improvement >= min_improvement and Holm-significant, and in every
    other dimension the observed mean change >= max_harm."""
    for d in dims:
        t = tests[(addon, d)]
        if t["mean_diff"] >= min_improvement and t["significant"]:
            others = [tests[(addon, e)]["mean_diff"] >= max_harm for e in dims if e != d]
            if all(others):
                return True, d
    return False, None

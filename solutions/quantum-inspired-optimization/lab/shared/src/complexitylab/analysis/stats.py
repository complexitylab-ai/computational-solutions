"""
Paired statistics for benchmark comparisons.

Observations are paired by problem instance: arrays of shape (n_functions, n_instances), the same layout for
both algorithms. Differences are taken as B - A.

  signflip_exact        PRIMARY test: exact sign-flip permutation test on the per-function sums of paired
                        differences (functions are the independent units; instances of one function are not).
                        Statistic T = |sum_f D_f|, all 2^F sign vectors enumerated (meet-in-the-middle), integer
                        arithmetic when the inputs are integer counts. Validity assumes that under H0 the joint
                        distribution of (D_1..D_F) is invariant to independent sign changes; equality of means alone
                        is not sufficient. Conclusions concern these F functions, not arbitrary problems.
  wilcoxon_paired       secondary: Wilcoxon signed-rank on all paired differences (zero differences split)
  cluster_bootstrap_ci  CI of the mean paired difference; functions resampled with replacement with all their instances
  holm                  Holm-Bonferroni adjustment within ONE family of p-values
  compare_paired        all of the above for one comparison
"""
import numpy as np
from scipy.stats import wilcoxon


def signflip_exact(a, b):
    """Exact two-sided sign-flip test. a, b: arrays (functions, instances) of the same shape (or 1-D per function).
    D_f = sum over instances of (b - a); T = |sum_f D_f|; p = #{s in {-1,1}^F : |sum_f s_f D_f| >= T} / 2^F."""
    a = np.asarray(a); b = np.asarray(b)
    d = b - a
    if d.ndim == 1:
        d = d[:, None]
    D = d.sum(axis=1)
    if np.all(np.asarray(D) == np.round(D)):
        D = np.round(D).astype(np.int64)          # exact integer arithmetic (e.g. counts of reached targets)
        T = abs(int(D.sum()))
    else:                                         # floats: sums in different order may differ by rounding;
        D = D.astype(np.float64)                  # a relative tolerance keeps ties counted
        T = abs(D.sum())
        T = T - 1e-12 * max(np.abs(D).sum(), 1e-300) if T > 0 else T
    F = D.shape[0]
    if F > 40:
        raise ValueError("exact enumeration supports up to 40 clusters")
    h = F // 2

    def all_sums(v):
        sums = np.zeros(1, dtype=v.dtype)
        for x in v:
            sums = np.concatenate([sums + x, sums - x])
        return sums

    A = all_sums(D[:h])
    B = np.sort(all_sums(D[h:]))
    # count pairs with A_i + B_j >= T or A_i + B_j <= -T
    if T == 0:
        return 1.0
    ge = B.size - np.searchsorted(B, T - A, side="left")
    le = np.searchsorted(B, -T - A, side="right")
    return float((ge + le).sum()) / float(2 ** F)


def wilcoxon_paired(a, b):
    d = (np.asarray(b, float) - np.asarray(a, float)).ravel()
    if np.all(d == 0):
        return 1.0
    return float(wilcoxon(d, zero_method="zsplit").pvalue)


def cluster_bootstrap_ci(a, b, n_boot=10000, level=0.95, seed=0):
    """Mean paired difference (b - a) and its percentile CI from a bootstrap over functions (rows)."""
    d = np.asarray(b, float) - np.asarray(a, float)
    if d.ndim == 1:
        d = d[:, None]
    rng = np.random.default_rng(seed)
    n_f = d.shape[0]
    row_means = d.mean(axis=1)
    idx = rng.integers(0, n_f, size=(n_boot, n_f))
    boot = row_means[idx].mean(axis=1)          # equal instances per function -> mean of row means
    lo, hi = np.quantile(boot, [(1 - level) / 2, (1 + level) / 2])
    return float(d.mean()), float(lo), float(hi)


def holm(pvalues, alpha=0.05):
    """Holm-adjusted p-values and rejection decisions (same order as the input)."""
    p = np.asarray(pvalues, float)
    m = p.size
    order = np.argsort(p)
    adj = np.empty(m)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (m - rank) * p[i])
        adj[i] = min(1.0, running)
    return adj, adj <= alpha


def compare_paired(a, b, n_boot=10000, seed=0):
    """Summary of one paired comparison b vs a (arrays functions x instances). p_signflip is the primary p-value
    (pass integer counts, e.g. numbers of reached targets, for exact arithmetic); p_wilcoxon is secondary."""
    d = (np.asarray(b, float) - np.asarray(a, float)).ravel()
    mean, lo, hi = cluster_bootstrap_ci(a, b, n_boot=n_boot, seed=seed)
    n_clusters = np.asarray(a).shape[0]
    p_sf = signflip_exact(a, b) if n_clusters <= 40 else None    # exact enumeration up to 40 clusters
    return dict(mean_diff=mean, ci_low=lo, ci_high=hi, p_signflip=p_sf,
                p_wilcoxon=wilcoxon_paired(a, b),
                n_better=int((d > 0).sum()), n_worse=int((d < 0).sum()), n_equal=int((d == 0).sum()))

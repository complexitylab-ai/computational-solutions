"""Performance measures and paired statistics for benchmark experiments."""
from .measures import TARGETS, record_hits, score, auc, ecdf_curve
from .stats import holm, signflip_exact, wilcoxon_paired, cluster_bootstrap_ci, compare_paired

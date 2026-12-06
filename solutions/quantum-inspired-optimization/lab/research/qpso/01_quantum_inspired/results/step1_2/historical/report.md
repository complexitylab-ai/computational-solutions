# Step 1.2 — analysis (historical)

Secondary, descriptive: series B (tuned α) on the historical instances 1–5, 71–80 (used earlier to develop NO-QPSO; no inference).

Instances: 1–80 (15 per function), 24 BBOB functions, budget 10⁴·d. Score = fraction of the 51 targets reached. Primary test: exact sign-flip over the 24 functions (Holm within each family of 6 comparisons with Laplace); Wilcoxon over all instances is secondary. Δ = mean paired score difference (kernel − Laplace) with a function-cluster bootstrap 95% CI.

## Mean score, series B (tuned α)

| base | d | laplace | gauss | airy | logistic | square | t3 | cauchy | IPOP-CMA-ES |
|---|---|---|---|---|---|---|---|---|---|
| historical | 5 | 0.406 (α=0.6) | 0.399 (α=0.75) | 0.393 (α=0.75) | 0.426 (α=0.9) | 0.406 (α=0.9) | 0.422 (α=0.75) | 0.413 (α=0.3) | 0.828 |
| historical | 20 | 0.259 (α=0.75) | 0.249 (α=1.05) | 0.246 (α=1.05) | 0.253 (α=0.75) | 0.234 (α=1.2) | 0.260 (α=0.75) | 0.278 (α=0.3) | 0.693 |
| noqpso | 5 | 0.673 (α=0.75) | 0.661 (α=0.9) | 0.681 (α=1.05) | 0.690 (α=1.05) | 0.676 (α=1.05) | 0.682 (α=0.75) | 0.654 (α=0.6) | 0.828 |
| noqpso | 20 | 0.437 (α=0.75) | 0.450 (α=0.9) | 0.436 (α=0.9) | 0.439 (α=0.75) | 0.437 (α=0.9) | 0.433 (α=0.6) | 0.429 (α=0.3) | 0.693 |

## Function groups, series B (mean score; descriptive)

### historical, d = 5

| group | laplace | gauss | airy | logistic | square | t3 | cauchy | IPOP-CMA-ES |
|---|---|---|---|---|---|---|---|---|
| separable f1-5 | 0.711 | 0.695 | 0.684 | 0.740 | 0.710 | 0.724 | 0.808 | 0.716 |
| moderate conditioning f6-9 | 0.461 | 0.445 | 0.460 | 0.481 | 0.483 | 0.508 | 0.443 | 1.000 |
| ill-conditioned f10-14 | 0.254 | 0.243 | 0.238 | 0.255 | 0.245 | 0.258 | 0.232 | 1.000 |
| multimodal, adequate structure f15-19 | 0.261 | 0.278 | 0.281 | 0.273 | 0.270 | 0.269 | 0.269 | 0.886 |
| multimodal, weak structure f20-24 | 0.355 | 0.343 | 0.315 | 0.392 | 0.338 | 0.366 | 0.320 | 0.574 |

### historical, d = 20

| group | laplace | gauss | airy | logistic | square | t3 | cauchy | IPOP-CMA-ES |
|---|---|---|---|---|---|---|---|---|
| separable f1-5 | 0.637 | 0.633 | 0.627 | 0.618 | 0.609 | 0.634 | 0.648 | 0.642 |
| moderate conditioning f6-9 | 0.148 | 0.130 | 0.123 | 0.138 | 0.106 | 0.160 | 0.208 | 1.000 |
| ill-conditioned f10-14 | 0.197 | 0.188 | 0.184 | 0.203 | 0.175 | 0.198 | 0.194 | 1.000 |
| multimodal, adequate structure f15-19 | 0.139 | 0.139 | 0.135 | 0.133 | 0.136 | 0.138 | 0.132 | 0.642 |
| multimodal, weak structure f20-24 | 0.151 | 0.130 | 0.135 | 0.148 | 0.121 | 0.150 | 0.196 | 0.241 |

### noqpso, d = 5

| group | laplace | gauss | airy | logistic | square | t3 | cauchy | IPOP-CMA-ES |
|---|---|---|---|---|---|---|---|---|
| separable f1-5 | 0.760 | 0.735 | 0.719 | 0.752 | 0.731 | 0.753 | 0.780 | 0.716 |
| moderate conditioning f6-9 | 0.931 | 0.922 | 0.986 | 0.986 | 0.946 | 0.958 | 0.958 | 1.000 |
| ill-conditioned f10-14 | 0.967 | 0.955 | 0.858 | 0.835 | 0.873 | 0.976 | 0.883 | 1.000 |
| multimodal, adequate structure f15-19 | 0.432 | 0.413 | 0.499 | 0.485 | 0.482 | 0.405 | 0.363 | 0.886 |
| multimodal, weak structure f20-24 | 0.325 | 0.332 | 0.407 | 0.449 | 0.401 | 0.375 | 0.348 | 0.574 |

### noqpso, d = 20

| group | laplace | gauss | airy | logistic | square | t3 | cauchy | IPOP-CMA-ES |
|---|---|---|---|---|---|---|---|---|
| separable f1-5 | 0.637 | 0.635 | 0.636 | 0.627 | 0.635 | 0.619 | 0.646 | 0.642 |
| moderate conditioning f6-9 | 0.761 | 0.773 | 0.790 | 0.680 | 0.737 | 0.678 | 0.694 | 1.000 |
| ill-conditioned f10-14 | 0.523 | 0.547 | 0.506 | 0.618 | 0.541 | 0.613 | 0.584 | 1.000 |
| multimodal, adequate structure f15-19 | 0.169 | 0.176 | 0.175 | 0.173 | 0.175 | 0.159 | 0.143 | 0.642 |
| multimodal, weak structure f20-24 | 0.158 | 0.182 | 0.146 | 0.144 | 0.158 | 0.143 | 0.133 | 0.241 |

## AUC and CPU time per run, series B (descriptive)

| base | d | laplace | gauss | airy | logistic | square | t3 | cauchy |
|---|---|---|---|---|---|---|---|---|
| historical | 5 | AUC 0.175 · 0.03 s | AUC 0.171 · 0.04 s | AUC 0.168 · 0.04 s | AUC 0.165 · 0.03 s | AUC 0.166 · 0.03 s | AUC 0.171 · 0.04 s | AUC 0.173 · 0.03 s |
| historical | 20 | AUC 0.108 · 0.42 s | AUC 0.095 · 0.61 s | AUC 0.093 · 0.61 s | AUC 0.107 · 0.46 s | AUC 0.078 · 0.58 s | AUC 0.108 · 0.68 s | AUC 0.115 · 0.48 s |
| noqpso | 5 | AUC 0.251 · 0.04 s | AUC 0.243 · 0.05 s | AUC 0.215 · 0.05 s | AUC 0.213 · 0.05 s | AUC 0.221 · 0.05 s | AUC 0.256 · 0.05 s | AUC 0.222 · 0.05 s |
| noqpso | 20 | AUC 0.136 · 0.69 s | AUC 0.148 · 0.84 s | AUC 0.136 · 0.86 s | AUC 0.162 · 0.68 s | AUC 0.148 · 0.79 s | AUC 0.161 · 0.84 s | AUC 0.150 · 0.69 s |

Runs used: 10800; scientific digest `9bb6766c4977f5fae240debb18e3ce5470551b814b4632241dd6595fe1465857`. Computational identity of the run keys: freeze.json (SHA-256 `41e5a86569e74443e805f36334c185d08ca917d8944ffc979b9649f1f738da6a`).

Figures: `ecdf_series_B.png`.

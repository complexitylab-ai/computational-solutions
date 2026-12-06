# Step 1.2 — analysis (training)

**PIPELINE TEST — training instances 6–10, in-sample (the same data were used to tune α). These numbers are not results of the study.**

Instances: 6–10 (5 per function), 24 BBOB functions, budget 10⁴·d. Score = fraction of the 51 targets reached. Primary test: exact sign-flip over the 24 functions (Holm within each family of 6 comparisons with Laplace); Wilcoxon over all instances is secondary. Δ = mean paired score difference (kernel − Laplace) with a function-cluster bootstrap 95% CI.

## Mean score, series B (tuned α)

| base | d | laplace | gauss | airy | logistic | square | t3 | cauchy |
|---|---|---|---|---|---|---|---|---|
| historical | 5 | 0.425 (α=0.6) | 0.420 (α=0.75) | 0.415 (α=0.75) | 0.434 (α=0.9) | 0.414 (α=0.9) | 0.412 (α=0.75) | 0.424 (α=0.3) |
| historical | 20 | 0.254 (α=0.75) | 0.249 (α=1.05) | 0.248 (α=1.05) | 0.254 (α=0.75) | 0.254 (α=1.2) | 0.260 (α=0.75) | 0.270 (α=0.3) |
| noqpso | 5 | 0.692 (α=0.75) | 0.669 (α=0.9) | 0.665 (α=1.05) | 0.694 (α=1.05) | 0.669 (α=1.05) | 0.690 (α=0.75) | 0.667 (α=0.6) |
| noqpso | 20 | 0.442 (α=0.75) | 0.417 (α=0.9) | 0.443 (α=0.9) | 0.453 (α=0.75) | 0.438 (α=0.9) | 0.442 (α=0.6) | 0.433 (α=0.3) |

## Series B: tuned kernel vs tuned Laplace (4 families)

### historical, d = 5

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | -0.0054 | [-0.0480, +0.0306] | 0.820 | 1.000 | no | 0.741 | 41 / 36 |
| airy | -0.0100 | [-0.0497, +0.0248] | 0.640 | 1.000 | no | 0.802 | 38 / 33 |
| logistic | +0.0085 | [-0.0163, +0.0356] | 0.547 | 1.000 | no | 0.340 | 33 / 43 |
| square | -0.0113 | [-0.0377, +0.0134] | 0.418 | 1.000 | no | 0.294 | 34 / 43 |
| t3 | -0.0134 | [-0.0606, +0.0243] | 0.636 | 1.000 | no | 0.410 | 35 / 42 |
| cauchy | -0.0010 | [-0.0302, +0.0266] | 0.956 | 1.000 | no | 0.761 | 38 / 41 |

### historical, d = 20

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | -0.0054 | [-0.0185, +0.0054] | 0.469 | 1.000 | no | 0.151 | 23 / 36 |
| airy | -0.0065 | [-0.0237, +0.0083] | 0.506 | 1.000 | no | 0.106 | 27 / 44 |
| logistic | +0.0002 | [-0.0136, +0.0199] | 1.000 | 1.000 | no | 0.019 | 22 / 43 |
| square | -0.0007 | [-0.0377, +0.0425] | 0.982 | 1.000 | no | 9.27e-04 | 21 / 58 |
| t3 | +0.0056 | [-0.0003, +0.0119] | 0.107 | 0.642 | no | 0.697 | 28 / 28 |
| cauchy | +0.0154 | [-0.0038, +0.0395] | 0.237 | 1.000 | no | 0.100 | 38 / 25 |

### noqpso, d = 5

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | -0.0227 | [-0.0559, +0.0078] | 0.192 | 1.000 | no | 0.078 | 17 / 31 |
| airy | -0.0266 | [-0.0889, +0.0340] | 0.415 | 1.000 | no | 0.221 | 22 / 31 |
| logistic | +0.0028 | [-0.0583, +0.0680] | 0.937 | 1.000 | no | 0.404 | 21 / 29 |
| square | -0.0225 | [-0.0587, +0.0116] | 0.243 | 1.000 | no | 0.561 | 26 / 29 |
| t3 | -0.0013 | [-0.0515, +0.0475] | 0.967 | 1.000 | no | 0.776 | 23 / 26 |
| cauchy | -0.0247 | [-0.0894, +0.0364] | 0.473 | 1.000 | no | 0.148 | 21 / 32 |

### noqpso, d = 20

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | -0.0248 | [-0.0616, +0.0020] | 0.186 | 1.000 | no | 0.682 | 27 / 29 |
| airy | +0.0010 | [-0.0247, +0.0253] | 0.973 | 1.000 | no | 0.365 | 29 / 24 |
| logistic | +0.0109 | [-0.0123, +0.0441] | 0.652 | 1.000 | no | 0.997 | 31 / 32 |
| square | -0.0042 | [-0.0232, +0.0111] | 0.725 | 1.000 | no | 0.346 | 34 / 27 |
| t3 | -0.0003 | [-0.0407, +0.0469] | 0.995 | 1.000 | no | 0.223 | 29 / 41 |
| cauchy | -0.0092 | [-0.0343, +0.0149] | 0.493 | 1.000 | no | 0.340 | 26 / 33 |

## Series A: kernel vs Laplace at a common α (8 families)

### historical, d = 5, α = 0.5

Mean scores: laplace 0.373 · gauss 0.348 · airy 0.367 · logistic 0.363 · square 0.361 · t3 0.389 · cauchy 0.404

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | -0.0242 | [-0.0673, +0.0109] | 0.275 | 1.000 | no | 0.363 | 43 / 43 |
| airy | -0.0052 | [-0.0377, +0.0265] | 0.764 | 1.000 | no | 0.417 | 36 / 44 |
| logistic | -0.0093 | [-0.0547, +0.0297] | 0.720 | 1.000 | no | 0.536 | 40 / 43 |
| square | -0.0114 | [-0.0663, +0.0377] | 0.703 | 1.000 | no | 0.198 | 38 / 48 |
| t3 | +0.0165 | [-0.0067, +0.0448] | 0.258 | 1.000 | no | 0.963 | 43 / 43 |
| cauchy | +0.0310 | [-0.0028, +0.0704] | 0.120 | 0.718 | no | 0.008 | 55 / 30 |

### historical, d = 5, α = 0.75

Mean scores: laplace 0.406 · gauss 0.420 · airy 0.415 · logistic 0.419 · square 0.404 · t3 0.412 · cauchy 0.409

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | +0.0139 | [-0.0059, +0.0366] | 0.239 | 1.000 | no | 0.550 | 39 / 37 |
| airy | +0.0093 | [-0.0208, +0.0407] | 0.579 | 1.000 | no | 0.378 | 42 / 32 |
| logistic | +0.0132 | [-0.0047, +0.0343] | 0.214 | 1.000 | no | 0.715 | 37 / 37 |
| square | -0.0015 | [-0.0188, +0.0178] | 0.895 | 1.000 | no | 0.037 | 25 / 43 |
| t3 | +0.0059 | [-0.0222, +0.0386] | 0.742 | 1.000 | no | 0.779 | 37 / 34 |
| cauchy | +0.0033 | [-0.0361, +0.0467] | 0.890 | 1.000 | no | 0.334 | 36 / 47 |

### historical, d = 20, α = 0.5

Mean scores: laplace 0.161 · gauss 0.076 · airy 0.081 · logistic 0.088 · square 0.075 · t3 0.169 · cauchy 0.253

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | -0.0856 | [-0.1650, -0.0261] | 2.38e-06 | 1.43e-05 | yes | 7.60e-12 | 12 / 73 |
| airy | -0.0806 | [-0.1578, -0.0237] | 7.63e-06 | 3.81e-05 | yes | 2.02e-11 | 10 / 67 |
| logistic | -0.0737 | [-0.1467, -0.0193] | 1.05e-05 | 3.81e-05 | yes | 2.31e-09 | 11 / 61 |
| square | -0.0863 | [-0.1663, -0.0265] | 8.11e-06 | 3.81e-05 | yes | 8.17e-14 | 7 / 76 |
| t3 | +0.0078 | [-0.0077, +0.0340] | 0.941 | 0.941 | no | 0.661 | 34 / 29 |
| cauchy | +0.0913 | [+0.0335, +0.1595] | 0.003 | 0.007 | yes | 2.04e-09 | 74 / 22 |

### historical, d = 20, α = 0.75

Mean scores: laplace 0.254 · gauss 0.235 · airy 0.246 · logistic 0.254 · square 0.231 · t3 0.260 · cauchy 0.192

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | -0.0188 | [-0.0417, +0.0018] | 0.111 | 0.528 | no | 8.18e-06 | 17 / 56 |
| airy | -0.0078 | [-0.0221, +0.0100] | 0.406 | 0.811 | no | 6.01e-04 | 21 / 52 |
| logistic | +0.0002 | [-0.0136, +0.0199] | 1.000 | 1.000 | no | 0.019 | 22 / 43 |
| square | -0.0232 | [-0.0511, +0.0020] | 0.106 | 0.528 | no | 4.43e-05 | 21 / 57 |
| t3 | +0.0056 | [-0.0003, +0.0119] | 0.107 | 0.528 | no | 0.697 | 28 / 28 |
| cauchy | -0.0618 | [-0.1193, -0.0141] | 0.017 | 0.104 | no | 9.28e-10 | 15 / 78 |

### noqpso, d = 5, α = 0.5

Mean scores: laplace 0.547 · gauss 0.373 · airy 0.401 · logistic 0.473 · square 0.359 · t3 0.538 · cauchy 0.666

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | -0.1742 | [-0.2706, -0.0913] | 3.96e-05 | 2.37e-04 | yes | 1.07e-08 | 15 / 64 |
| airy | -0.1461 | [-0.2373, -0.0699] | 8.20e-05 | 4.10e-04 | yes | 2.87e-07 | 18 / 60 |
| logistic | -0.0739 | [-0.1288, -0.0255] | 0.007 | 0.020 | yes | 1.59e-04 | 20 / 51 |
| square | -0.1882 | [-0.2958, -0.0967] | 1.92e-04 | 7.67e-04 | yes | 6.56e-08 | 19 / 61 |
| t3 | -0.0092 | [-0.0461, +0.0257] | 0.652 | 0.652 | no | 0.300 | 22 / 30 |
| cauchy | +0.1194 | [+0.0263, +0.2248] | 0.028 | 0.056 | no | 0.002 | 43 / 21 |

### noqpso, d = 5, α = 0.75

Mean scores: laplace 0.692 · gauss 0.616 · airy 0.615 · logistic 0.627 · square 0.608 · t3 0.690 · cauchy 0.600

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | -0.0755 | [-0.1355, -0.0235] | 0.009 | 0.044 | yes | 0.002 | 11 / 33 |
| airy | -0.0765 | [-0.1422, -0.0204] | 0.017 | 0.066 | no | 0.001 | 12 / 35 |
| logistic | -0.0645 | [-0.1346, -0.0036] | 0.064 | 0.128 | no | 0.077 | 15 / 27 |
| square | -0.0837 | [-0.1534, -0.0258] | 0.007 | 0.040 | yes | 0.004 | 16 / 37 |
| t3 | -0.0013 | [-0.0515, +0.0475] | 0.967 | 0.967 | no | 0.776 | 23 / 26 |
| cauchy | -0.0920 | [-0.1696, -0.0209] | 0.024 | 0.071 | no | 9.64e-05 | 19 / 51 |

### noqpso, d = 20, α = 0.5

Mean scores: laplace 0.275 · gauss 0.099 · airy 0.115 · logistic 0.125 · square 0.104 · t3 0.314 · cauchy 0.308

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | -0.1761 | [-0.3003, -0.0734] | 8.11e-06 | 4.86e-05 | yes | 1.33e-16 | 8 / 91 |
| airy | -0.1605 | [-0.2838, -0.0593] | 5.72e-05 | 2.29e-04 | yes | 2.24e-13 | 12 / 79 |
| logistic | -0.1505 | [-0.2678, -0.0539] | 6.10e-05 | 2.29e-04 | yes | 4.67e-13 | 8 / 72 |
| square | -0.1712 | [-0.2966, -0.0690] | 2.77e-05 | 1.38e-04 | yes | 8.95e-16 | 10 / 90 |
| t3 | +0.0389 | [+0.0028, +0.0889] | 0.049 | 0.049 | yes | 0.051 | 38 / 25 |
| cauchy | +0.0325 | [+0.0065, +0.0601] | 0.024 | 0.049 | yes | 4.69e-05 | 56 / 22 |

### noqpso, d = 20, α = 0.75

Mean scores: laplace 0.442 · gauss 0.345 · airy 0.401 · logistic 0.453 · square 0.352 · t3 0.437 · cauchy 0.144

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | -0.0975 | [-0.2103, -0.0096] | 0.062 | 0.247 | no | 1.26e-04 | 21 / 52 |
| airy | -0.0407 | [-0.1083, +0.0090] | 0.260 | 0.780 | no | 0.051 | 27 / 42 |
| logistic | +0.0109 | [-0.0123, +0.0441] | 0.652 | 1.000 | no | 0.997 | 31 / 32 |
| square | -0.0899 | [-0.1930, -0.0109] | 0.047 | 0.237 | no | 4.99e-05 | 21 / 54 |
| t3 | -0.0047 | [-0.0253, +0.0080] | 0.964 | 1.000 | no | 0.692 | 26 / 23 |
| cauchy | -0.2982 | [-0.4528, -0.1551] | 3.34e-05 | 2.00e-04 | yes | 7.38e-17 | 5 / 88 |

## Function groups, series B (mean score; descriptive)

### historical, d = 5

| group | laplace | gauss | airy | logistic | square | t3 | cauchy |
|---|---|---|---|---|---|---|---|
| separable f1-5 | 0.805 | 0.729 | 0.735 | 0.784 | 0.769 | 0.723 | 0.771 |
| moderate conditioning f6-9 | 0.526 | 0.470 | 0.490 | 0.529 | 0.459 | 0.534 | 0.478 |
| ill-conditioned f10-14 | 0.238 | 0.272 | 0.246 | 0.256 | 0.248 | 0.274 | 0.253 |
| multimodal, adequate structure f15-19 | 0.277 | 0.271 | 0.322 | 0.292 | 0.289 | 0.249 | 0.259 |
| multimodal, weak structure f20-24 | 0.300 | 0.367 | 0.298 | 0.326 | 0.313 | 0.304 | 0.370 |

### historical, d = 20

| group | laplace | gauss | airy | logistic | square | t3 | cauchy |
|---|---|---|---|---|---|---|---|
| separable f1-5 | 0.631 | 0.637 | 0.627 | 0.619 | 0.610 | 0.633 | 0.644 |
| moderate conditioning f6-9 | 0.166 | 0.139 | 0.131 | 0.146 | 0.107 | 0.174 | 0.218 |
| ill-conditioned f10-14 | 0.192 | 0.187 | 0.184 | 0.205 | 0.195 | 0.213 | 0.185 |
| multimodal, adequate structure f15-19 | 0.138 | 0.133 | 0.144 | 0.128 | 0.139 | 0.139 | 0.133 |
| multimodal, weak structure f20-24 | 0.127 | 0.126 | 0.129 | 0.152 | 0.187 | 0.124 | 0.158 |

### noqpso, d = 5

| group | laplace | gauss | airy | logistic | square | t3 | cauchy |
|---|---|---|---|---|---|---|---|
| separable f1-5 | 0.740 | 0.704 | 0.710 | 0.728 | 0.724 | 0.739 | 0.766 |
| moderate conditioning f6-9 | 0.958 | 0.958 | 0.958 | 0.958 | 0.957 | 1.000 | 1.000 |
| ill-conditioned f10-14 | 0.983 | 0.971 | 0.865 | 0.877 | 0.945 | 0.998 | 0.913 |
| multimodal, adequate structure f15-19 | 0.483 | 0.417 | 0.465 | 0.509 | 0.452 | 0.422 | 0.365 |
| multimodal, weak structure f20-24 | 0.347 | 0.352 | 0.385 | 0.453 | 0.325 | 0.355 | 0.357 |

### noqpso, d = 20

| group | laplace | gauss | airy | logistic | square | t3 | cauchy |
|---|---|---|---|---|---|---|---|
| separable f1-5 | 0.637 | 0.636 | 0.638 | 0.624 | 0.633 | 0.617 | 0.648 |
| moderate conditioning f6-9 | 0.789 | 0.660 | 0.753 | 0.785 | 0.745 | 0.677 | 0.739 |
| ill-conditioned f10-14 | 0.557 | 0.529 | 0.545 | 0.623 | 0.558 | 0.631 | 0.578 |
| multimodal, adequate structure f15-19 | 0.169 | 0.175 | 0.171 | 0.168 | 0.180 | 0.162 | 0.130 |
| multimodal, weak structure f20-24 | 0.129 | 0.136 | 0.171 | 0.132 | 0.135 | 0.169 | 0.131 |

## AUC and CPU time per run, series B (descriptive)

| base | d | laplace | gauss | airy | logistic | square | t3 | cauchy |
|---|---|---|---|---|---|---|---|---|
| historical | 5 | AUC 0.174 · 0.03 s | AUC 0.171 · 0.04 s | AUC 0.169 · 0.04 s | AUC 0.162 · 0.03 s | AUC 0.161 · 0.04 s | AUC 0.166 · 0.04 s | AUC 0.175 · 0.03 s |
| historical | 20 | AUC 0.106 · 0.53 s | AUC 0.096 · 0.72 s | AUC 0.093 · 0.72 s | AUC 0.107 · 0.56 s | AUC 0.080 · 0.70 s | AUC 0.107 · 0.77 s | AUC 0.112 · 0.50 s |
| noqpso | 5 | AUC 0.255 · 0.04 s | AUC 0.251 · 0.05 s | AUC 0.215 · 0.06 s | AUC 0.216 · 0.05 s | AUC 0.223 · 0.06 s | AUC 0.255 · 0.06 s | AUC 0.227 · 0.06 s |
| noqpso | 20 | AUC 0.136 · 0.73 s | AUC 0.142 · 0.99 s | AUC 0.138 · 0.92 s | AUC 0.163 · 0.79 s | AUC 0.148 · 0.91 s | AUC 0.164 · 0.94 s | AUC 0.148 · 0.71 s |

Runs used: 8880; scientific digest `92d880703e108b4aee74cc7d974ec58466b02c4be0c10b2516c7f64bce5d03b3`. Computational identity of the run keys: recorded in tuned_alpha.json.

Figures: `ecdf_series_B.png`, `effects_series_B.png`.

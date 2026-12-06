# Step 1.2 — analysis (holdout)

Primary analysis on the holdout instances 81–95.

Instances: 81–95 (15 per function), 24 BBOB functions, budget 10⁴·d. Score = fraction of the 51 targets reached. Primary test: exact sign-flip over the 24 functions (Holm within each family of 6 comparisons with Laplace); Wilcoxon over all instances is secondary. Δ = mean paired score difference (kernel − Laplace) with a function-cluster bootstrap 95% CI.

## Mean score, series B (tuned α)

| base | d | laplace | gauss | airy | logistic | square | t3 | cauchy | IPOP-CMA-ES |
|---|---|---|---|---|---|---|---|---|---|
| historical | 5 | 0.400 (α=0.6) | 0.396 (α=0.75) | 0.403 (α=0.75) | 0.414 (α=0.9) | 0.401 (α=0.9) | 0.420 (α=0.75) | 0.415 (α=0.3) | 0.838 |
| historical | 20 | 0.266 (α=0.75) | 0.259 (α=1.05) | 0.260 (α=1.05) | 0.264 (α=0.75) | 0.237 (α=1.2) | 0.269 (α=0.75) | 0.272 (α=0.3) | 0.699 |
| noqpso | 5 | 0.650 (α=0.75) | 0.653 (α=0.9) | 0.677 (α=1.05) | 0.656 (α=1.05) | 0.678 (α=1.05) | 0.649 (α=0.75) | 0.675 (α=0.6) | 0.838 |
| noqpso | 20 | 0.438 (α=0.75) | 0.435 (α=0.9) | 0.430 (α=0.9) | 0.446 (α=0.75) | 0.446 (α=0.9) | 0.448 (α=0.6) | 0.430 (α=0.3) | 0.699 |

## Series B: tuned kernel vs tuned Laplace (4 families)

### historical, d = 5

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | -0.0045 | [-0.0210, +0.0104] | 0.605 | 1.000 | no | 0.783 | 108 / 105 |
| airy | +0.0022 | [-0.0150, +0.0216] | 0.865 | 1.000 | no | 0.171 | 101 / 124 |
| logistic | +0.0134 | [-0.0092, +0.0432] | 0.432 | 1.000 | no | 0.545 | 119 / 109 |
| square | +0.0009 | [-0.0140, +0.0141] | 0.914 | 1.000 | no | 0.903 | 107 / 106 |
| t3 | +0.0199 | [-0.0038, +0.0513] | 0.183 | 1.000 | no | 0.013 | 133 / 95 |
| cauchy | +0.0145 | [-0.0149, +0.0539] | 0.523 | 1.000 | no | 0.721 | 113 / 117 |

### historical, d = 20

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | -0.0072 | [-0.0194, +0.0045] | 0.271 | 1.000 | no | 4.32e-04 | 75 / 125 |
| airy | -0.0055 | [-0.0221, +0.0146] | 0.593 | 1.000 | no | 9.14e-06 | 64 / 130 |
| logistic | -0.0015 | [-0.0110, +0.0095] | 0.812 | 1.000 | no | 1.23e-04 | 65 / 123 |
| square | -0.0293 | [-0.0523, -0.0084] | 0.014 | 0.082 | no | 2.77e-13 | 59 / 175 |
| t3 | +0.0032 | [-0.0031, +0.0100] | 0.420 | 1.000 | no | 0.973 | 79 / 78 |
| cauchy | +0.0065 | [-0.0065, +0.0217] | 0.427 | 1.000 | no | 0.003 | 122 / 78 |

### noqpso, d = 5

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | +0.0029 | [-0.0196, +0.0290] | 0.842 | 1.000 | no | 0.655 | 75 / 68 |
| airy | +0.0267 | [-0.0389, +0.0962] | 0.469 | 1.000 | no | 0.503 | 89 / 82 |
| logistic | +0.0059 | [-0.0576, +0.0664] | 0.862 | 1.000 | no | 0.560 | 76 / 86 |
| square | +0.0278 | [-0.0260, +0.0845] | 0.355 | 1.000 | no | 0.456 | 81 / 72 |
| t3 | -0.0013 | [-0.0282, +0.0221] | 0.928 | 1.000 | no | 0.978 | 71 / 71 |
| cauchy | +0.0242 | [-0.0246, +0.0697] | 0.343 | 1.000 | no | 0.542 | 85 / 78 |

### noqpso, d = 20

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | -0.0036 | [-0.0208, +0.0079] | 0.915 | 1.000 | no | 0.549 | 81 / 71 |
| airy | -0.0086 | [-0.0285, +0.0074] | 0.418 | 1.000 | no | 0.795 | 79 / 83 |
| logistic | +0.0083 | [-0.0333, +0.0587] | 0.730 | 1.000 | no | 0.982 | 88 / 91 |
| square | +0.0074 | [-0.0042, +0.0211] | 0.298 | 1.000 | no | 0.457 | 83 / 74 |
| t3 | +0.0098 | [-0.0220, +0.0526] | 0.760 | 1.000 | no | 0.056 | 78 / 108 |
| cauchy | -0.0080 | [-0.0408, +0.0306] | 0.701 | 1.000 | no | 0.411 | 88 / 95 |

## Series A: kernel vs Laplace at a common α (12 families)

### historical, d = 5, α = 0.5

Mean scores: laplace 0.378 · gauss 0.339 · airy 0.345 · logistic 0.358 · square 0.345 · t3 0.371 · cauchy 0.417

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | -0.0389 | [-0.0682, -0.0158] | 8.77e-04 | 0.004 | yes | 6.68e-06 | 92 / 151 |
| airy | -0.0328 | [-0.0572, -0.0143] | 6.43e-04 | 0.004 | yes | 9.24e-07 | 86 / 158 |
| logistic | -0.0198 | [-0.0430, -0.0013] | 0.078 | 0.155 | no | 0.003 | 100 / 143 |
| square | -0.0329 | [-0.0614, -0.0095] | 0.011 | 0.044 | yes | 2.62e-07 | 81 / 155 |
| t3 | -0.0065 | [-0.0183, +0.0041] | 0.290 | 0.290 | no | 0.887 | 104 / 107 |
| cauchy | +0.0391 | [+0.0081, +0.0774] | 0.030 | 0.089 | no | 2.19e-05 | 150 / 94 |

### historical, d = 5, α = 0.75

Mean scores: laplace 0.416 · gauss 0.396 · airy 0.403 · logistic 0.408 · square 0.403 · t3 0.420 · cauchy 0.388

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | -0.0204 | [-0.0498, +0.0022] | 0.144 | 0.727 | no | 0.272 | 109 / 120 |
| airy | -0.0138 | [-0.0334, +0.0011] | 0.121 | 0.727 | no | 0.216 | 103 / 121 |
| logistic | -0.0082 | [-0.0328, +0.0154] | 0.527 | 0.949 | no | 0.533 | 107 / 117 |
| square | -0.0133 | [-0.0411, +0.0074] | 0.367 | 0.949 | no | 0.394 | 111 / 120 |
| t3 | +0.0040 | [-0.0028, +0.0114] | 0.316 | 0.949 | no | 0.205 | 108 / 93 |
| cauchy | -0.0279 | [-0.0652, +0.0054] | 0.145 | 0.727 | no | 1.00e-05 | 97 / 167 |

### historical, d = 5, α = 1.0

Mean scores: laplace 0.395 · gauss 0.408 · airy 0.409 · logistic 0.412 · square 0.415 · t3 0.398 · cauchy 0.349

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | +0.0127 | [-0.0092, +0.0368] | 0.320 | 0.639 | no | 0.004 | 139 / 97 |
| airy | +0.0138 | [-0.0006, +0.0326] | 0.107 | 0.334 | no | 0.004 | 138 / 94 |
| logistic | +0.0170 | [+0.0009, +0.0377] | 0.084 | 0.334 | no | 0.007 | 132 / 97 |
| square | +0.0199 | [+0.0019, +0.0413] | 0.059 | 0.294 | no | 1.13e-04 | 147 / 86 |
| t3 | +0.0031 | [-0.0055, +0.0121] | 0.526 | 0.639 | no | 0.776 | 117 / 113 |
| cauchy | -0.0465 | [-0.0853, -0.0144] | 0.007 | 0.041 | yes | 1.14e-13 | 72 / 192 |

### historical, d = 20, α = 0.5

Mean scores: laplace 0.164 · gauss 0.078 · airy 0.081 · logistic 0.086 · square 0.077 · t3 0.168 · cauchy 0.262

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | -0.0863 | [-0.1720, -0.0246] | 4.77e-06 | 1.91e-05 | yes | 4.22e-36 | 28 / 227 |
| airy | -0.0830 | [-0.1680, -0.0221] | 2.86e-06 | 1.43e-05 | yes | 7.22e-37 | 22 / 225 |
| logistic | -0.0777 | [-0.1598, -0.0184] | 1.91e-06 | 1.14e-05 | yes | 3.32e-30 | 30 / 202 |
| square | -0.0865 | [-0.1729, -0.0241] | 8.82e-06 | 2.65e-05 | yes | 2.60e-36 | 27 / 227 |
| t3 | +0.0039 | [-0.0033, +0.0125] | 0.408 | 0.408 | no | 0.595 | 93 / 104 |
| cauchy | +0.0981 | [+0.0430, +0.1646] | 2.86e-04 | 5.72e-04 | yes | 1.61e-27 | 223 / 57 |

### historical, d = 20, α = 0.75

Mean scores: laplace 0.266 · gauss 0.237 · airy 0.248 · logistic 0.264 · square 0.231 · t3 0.269 · cauchy 0.193

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | -0.0289 | [-0.0487, -0.0112] | 0.005 | 0.018 | yes | 8.09e-14 | 52 / 160 |
| airy | -0.0181 | [-0.0340, -0.0053] | 0.012 | 0.036 | yes | 4.25e-08 | 66 / 148 |
| logistic | -0.0015 | [-0.0110, +0.0095] | 0.812 | 0.840 | no | 1.23e-04 | 65 / 123 |
| square | -0.0347 | [-0.0557, -0.0162] | 7.67e-04 | 0.004 | yes | 5.40e-18 | 43 / 168 |
| t3 | +0.0032 | [-0.0031, +0.0100] | 0.420 | 0.840 | no | 0.973 | 79 / 78 |
| cauchy | -0.0726 | [-0.1263, -0.0306] | 2.29e-04 | 0.001 | yes | 2.04e-28 | 45 / 226 |

### historical, d = 20, α = 1.0

Mean scores: laplace 0.242 · gauss 0.262 · airy 0.263 · logistic 0.259 · square 0.261 · t3 0.245 · cauchy 0.119

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | +0.0197 | [+0.0031, +0.0390] | 0.036 | 0.145 | no | 6.85e-10 | 159 / 56 |
| airy | +0.0204 | [+0.0027, +0.0439] | 0.040 | 0.145 | no | 3.86e-09 | 144 / 56 |
| logistic | +0.0168 | [+0.0035, +0.0346] | 0.022 | 0.112 | no | 4.43e-07 | 137 / 59 |
| square | +0.0183 | [+0.0011, +0.0383] | 0.066 | 0.145 | no | 1.06e-08 | 155 / 61 |
| t3 | +0.0028 | [-0.0014, +0.0084] | 0.365 | 0.365 | no | 0.111 | 80 / 56 |
| cauchy | -0.1229 | [-0.2319, -0.0438] | 3.81e-06 | 2.29e-05 | yes | 2.85e-43 | 9 / 229 |

### noqpso, d = 5, α = 0.5

Mean scores: laplace 0.581 · gauss 0.397 · airy 0.411 · logistic 0.469 · square 0.385 · t3 0.568 · cauchy 0.661

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | -0.1840 | [-0.2850, -0.0995] | 1.76e-05 | 8.82e-05 | yes | 2.20e-22 | 50 / 192 |
| airy | -0.1700 | [-0.2611, -0.0936] | 3.10e-05 | 1.24e-04 | yes | 5.11e-20 | 54 / 184 |
| logistic | -0.1120 | [-0.1786, -0.0571] | 3.43e-05 | 1.24e-04 | yes | 6.67e-13 | 55 / 153 |
| square | -0.1959 | [-0.2987, -0.1104] | 8.34e-06 | 5.01e-05 | yes | 3.86e-25 | 48 / 201 |
| t3 | -0.0129 | [-0.0472, +0.0151] | 0.525 | 0.525 | no | 0.049 | 65 / 94 |
| cauchy | +0.0807 | [+0.0002, +0.1688] | 0.081 | 0.162 | no | 5.96e-05 | 112 / 63 |

### noqpso, d = 5, α = 0.75

Mean scores: laplace 0.650 · gauss 0.627 · airy 0.632 · logistic 0.658 · square 0.622 · t3 0.649 · cauchy 0.606

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | -0.0237 | [-0.0656, +0.0124] | 0.276 | 1.000 | no | 0.243 | 66 / 80 |
| airy | -0.0181 | [-0.0487, +0.0094] | 0.252 | 1.000 | no | 0.071 | 66 / 90 |
| logistic | +0.0077 | [-0.0281, +0.0450] | 0.696 | 1.000 | no | 0.321 | 62 / 79 |
| square | -0.0285 | [-0.0767, +0.0162] | 0.254 | 1.000 | no | 0.008 | 61 / 98 |
| t3 | -0.0013 | [-0.0282, +0.0221] | 0.928 | 1.000 | no | 0.978 | 71 / 71 |
| cauchy | -0.0447 | [-0.1213, +0.0226] | 0.258 | 1.000 | no | 2.28e-04 | 80 / 130 |

### noqpso, d = 5, α = 1.0

Mean scores: laplace 0.643 · gauss 0.687 · airy 0.688 · logistic 0.687 · square 0.678 · t3 0.649 · cauchy 0.392

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | +0.0435 | [+0.0119, +0.0776] | 0.018 | 0.054 | no | 1.00e-06 | 121 / 53 |
| airy | +0.0446 | [+0.0149, +0.0781] | 0.012 | 0.049 | yes | 1.68e-07 | 124 / 51 |
| logistic | +0.0440 | [+0.0197, +0.0716] | 0.002 | 0.009 | yes | 4.73e-06 | 114 / 53 |
| square | +0.0351 | [-0.0019, +0.0800] | 0.119 | 0.238 | no | 4.98e-07 | 123 / 49 |
| t3 | +0.0063 | [-0.0102, +0.0229] | 0.479 | 0.479 | no | 0.181 | 93 / 71 |
| cauchy | -0.2507 | [-0.3577, -0.1466] | 7.34e-05 | 4.41e-04 | yes | 1.60e-42 | 26 / 266 |

### noqpso, d = 20, α = 0.5

Mean scores: laplace 0.267 · gauss 0.103 · airy 0.115 · logistic 0.125 · square 0.095 · t3 0.314 · cauchy 0.317

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | -0.1633 | [-0.2828, -0.0646] | 3.34e-06 | 1.67e-05 | yes | 9.59e-44 | 22 / 247 |
| airy | -0.1520 | [-0.2700, -0.0546] | 6.44e-06 | 2.57e-05 | yes | 9.04e-40 | 23 / 232 |
| logistic | -0.1414 | [-0.2532, -0.0493] | 9.54e-06 | 2.86e-05 | yes | 1.07e-35 | 24 / 215 |
| square | -0.1716 | [-0.2923, -0.0718] | 1.91e-06 | 1.14e-05 | yes | 1.83e-47 | 16 / 261 |
| t3 | +0.0476 | [+0.0108, +0.0922] | 0.003 | 0.006 | yes | 1.55e-07 | 127 / 62 |
| cauchy | +0.0503 | [+0.0207, +0.0809] | 0.003 | 0.006 | yes | 4.68e-16 | 177 / 63 |

### noqpso, d = 20, α = 0.75

Mean scores: laplace 0.438 · gauss 0.363 · airy 0.380 · logistic 0.446 · square 0.356 · t3 0.427 · cauchy 0.146

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | -0.0754 | [-0.1686, -0.0053] | 0.067 | 0.308 | no | 7.83e-09 | 70 / 145 |
| airy | -0.0585 | [-0.1374, -0.0045] | 0.062 | 0.308 | no | 6.68e-07 | 66 / 134 |
| logistic | +0.0083 | [-0.0333, +0.0587] | 0.730 | 0.771 | no | 0.982 | 88 / 91 |
| square | -0.0825 | [-0.1834, -0.0053] | 0.074 | 0.308 | no | 2.36e-10 | 63 / 152 |
| t3 | -0.0115 | [-0.0349, +0.0060] | 0.385 | 0.771 | no | 0.899 | 83 / 80 |
| cauchy | -0.2926 | [-0.4422, -0.1555] | 5.25e-06 | 3.15e-05 | yes | 3.44e-48 | 19 / 269 |

### noqpso, d = 20, α = 1.0

Mean scores: laplace 0.175 · gauss 0.357 · airy 0.337 · logistic 0.320 · square 0.376 · t3 0.182 · cauchy 0.109

| kernel | Δ score vs Laplace | 95% CI | p (sign-flip) | p (Holm) | significant | p (Wilcoxon, 360) | better / worse |
|---|---|---|---|---|---|---|---|
| gauss | +0.1816 | [+0.0904, +0.2862] | 9.54e-06 | 2.86e-05 | yes | 1.91e-44 | 242 / 11 |
| airy | +0.1618 | [+0.0764, +0.2639] | 3.81e-06 | 1.53e-05 | yes | 2.21e-43 | 239 / 12 |
| logistic | +0.1446 | [+0.0618, +0.2455] | 1.91e-06 | 9.54e-06 | yes | 2.23e-38 | 216 / 15 |
| square | +0.2005 | [+0.1060, +0.3071] | 1.19e-06 | 7.15e-06 | yes | 2.15e-45 | 250 / 13 |
| t3 | +0.0061 | [-0.0063, +0.0174] | 0.346 | 0.346 | no | 2.44e-07 | 104 / 39 |
| cauchy | -0.0669 | [-0.1009, -0.0369] | 1.53e-05 | 3.05e-05 | yes | 9.83e-41 | 12 / 220 |

## Function groups, series B (mean score; descriptive)

### historical, d = 5

| group | laplace | gauss | airy | logistic | square | t3 | cauchy | IPOP-CMA-ES |
|---|---|---|---|---|---|---|---|---|
| separable f1-5 | 0.690 | 0.708 | 0.720 | 0.743 | 0.706 | 0.753 | 0.782 | 0.716 |
| moderate conditioning f6-9 | 0.474 | 0.472 | 0.477 | 0.466 | 0.477 | 0.485 | 0.465 | 1.000 |
| ill-conditioned f10-14 | 0.245 | 0.252 | 0.244 | 0.245 | 0.246 | 0.256 | 0.223 | 1.000 |
| multimodal, adequate structure f15-19 | 0.282 | 0.281 | 0.273 | 0.279 | 0.277 | 0.295 | 0.261 | 0.899 |
| multimodal, weak structure f20-24 | 0.326 | 0.282 | 0.313 | 0.347 | 0.315 | 0.326 | 0.353 | 0.605 |

### historical, d = 20

| group | laplace | gauss | airy | logistic | square | t3 | cauchy | IPOP-CMA-ES |
|---|---|---|---|---|---|---|---|---|
| separable f1-5 | 0.633 | 0.633 | 0.631 | 0.618 | 0.608 | 0.632 | 0.648 | 0.644 |
| moderate conditioning f6-9 | 0.157 | 0.133 | 0.130 | 0.160 | 0.110 | 0.177 | 0.199 | 1.000 |
| ill-conditioned f10-14 | 0.204 | 0.190 | 0.181 | 0.201 | 0.173 | 0.195 | 0.197 | 1.000 |
| multimodal, adequate structure f15-19 | 0.138 | 0.137 | 0.139 | 0.132 | 0.135 | 0.135 | 0.133 | 0.652 |
| multimodal, weak structure f20-24 | 0.176 | 0.175 | 0.195 | 0.190 | 0.132 | 0.187 | 0.169 | 0.260 |

### noqpso, d = 5

| group | laplace | gauss | airy | logistic | square | t3 | cauchy | IPOP-CMA-ES |
|---|---|---|---|---|---|---|---|---|
| separable f1-5 | 0.736 | 0.713 | 0.724 | 0.715 | 0.719 | 0.711 | 0.767 | 0.716 |
| moderate conditioning f6-9 | 0.931 | 0.945 | 0.973 | 0.986 | 0.986 | 0.919 | 0.959 | 1.000 |
| ill-conditioned f10-14 | 0.973 | 0.962 | 0.848 | 0.832 | 0.882 | 0.967 | 0.877 | 1.000 |
| multimodal, adequate structure f15-19 | 0.361 | 0.352 | 0.504 | 0.454 | 0.477 | 0.366 | 0.419 | 0.899 |
| multimodal, weak structure f20-24 | 0.307 | 0.353 | 0.395 | 0.361 | 0.388 | 0.336 | 0.409 | 0.605 |

### noqpso, d = 20

| group | laplace | gauss | airy | logistic | square | t3 | cauchy | IPOP-CMA-ES |
|---|---|---|---|---|---|---|---|---|
| separable f1-5 | 0.638 | 0.636 | 0.634 | 0.624 | 0.634 | 0.619 | 0.645 | 0.644 |
| moderate conditioning f6-9 | 0.775 | 0.746 | 0.708 | 0.699 | 0.761 | 0.762 | 0.678 | 1.000 |
| ill-conditioned f10-14 | 0.521 | 0.524 | 0.516 | 0.615 | 0.544 | 0.603 | 0.568 | 1.000 |
| multimodal, adequate structure f15-19 | 0.167 | 0.170 | 0.175 | 0.174 | 0.169 | 0.152 | 0.140 | 0.652 |
| multimodal, weak structure f20-24 | 0.157 | 0.159 | 0.172 | 0.170 | 0.183 | 0.167 | 0.170 | 0.260 |

## AUC and CPU time per run, series B (descriptive)

| base | d | laplace | gauss | airy | logistic | square | t3 | cauchy |
|---|---|---|---|---|---|---|---|---|
| historical | 5 | AUC 0.173 · 0.03 s | AUC 0.169 · 0.04 s | AUC 0.168 · 0.04 s | AUC 0.161 · 0.03 s | AUC 0.164 · 0.04 s | AUC 0.167 · 0.04 s | AUC 0.174 · 0.03 s |
| historical | 20 | AUC 0.110 · 0.43 s | AUC 0.098 · 0.64 s | AUC 0.096 · 0.63 s | AUC 0.110 · 0.49 s | AUC 0.078 · 0.62 s | AUC 0.111 · 0.65 s | AUC 0.113 · 0.47 s |
| noqpso | 5 | AUC 0.246 · 0.04 s | AUC 0.244 · 0.05 s | AUC 0.216 · 0.05 s | AUC 0.205 · 0.05 s | AUC 0.224 · 0.05 s | AUC 0.248 · 0.05 s | AUC 0.226 · 0.05 s |
| noqpso | 20 | AUC 0.136 · 0.65 s | AUC 0.145 · 0.81 s | AUC 0.136 · 0.83 s | AUC 0.165 · 0.65 s | AUC 0.151 · 0.75 s | AUC 0.165 · 0.78 s | AUC 0.152 · 0.66 s |

Runs used: 37440; scientific digest `0480f92b5bfdb52ef8d1eff05ab44261fb4495af7b6af4332abf12ee5150e791`. Computational identity of the run keys: freeze.json (SHA-256 `41e5a86569e74443e805f36334c185d08ca917d8944ffc979b9649f1f738da6a`).

Figures: `ecdf_series_B.png`, `effects_series_B.png`.
